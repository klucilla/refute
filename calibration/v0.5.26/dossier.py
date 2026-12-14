# ruff: noqa: E501
"""The dossier of a complete run, its recount, and its reproduction (charter, sections 5.3 and 5.5; C-37).

    python -I -B dossier.py build --commit K --lock-sha256 D
    python -I -B dossier.py recount --commit K --lock-sha256 D --core S --out FILE
    python -I -B dossier.py reproduce --commit K --lock-sha256 D --repo R --out NEW

It needs the project's environment (``refute.core``) and a clean clone of ``K``. The first two run in
the clone of the run and take the records, the outputs and the dossier from their fixed places.

- ``build`` makes the experimental core from the records of the run, and evaluates nothing. Only a
  complete package has a dossier (``effective.py``); for anything else it writes nothing. Exit code 4
  is a stop. With "written", it comes after the seal: what the run used is not known (C-26).
- ``recount`` is a separate, read-only process on the sealed dossier, after its seal ``S`` is pushed.
  It checks the files of the core against the seal, and makes the whole core again from the sealed
  log, after-record and outputs: the verdict and the coverage come from the recorded rows. A file
  that is missing, added or other than the one made again fails it, and the receipt of a recount
  that failed gives no verdict.
- ``reproduce`` is the one command for a third party with the author's repository at the pinned
  commit: it runs the locked comparator again, in the folder ``NEW.run``, and writes a dossier of that
  run. If the package is not complete it writes no dossier. ``refute check-dossier NEW --against
  ORIGINAL`` then compares the two: verdict, the 54 row statuses, their values and the SHA-256 of the
  inputs. **For Refute itself it is a rerun, which needs its own approval.**

The environment's two files are those of ``K``, as the lock knows them, never the checkout's
(``bundle.load``). The outputs are read once: what is verified, what is copied and what
``verdict.json`` and ``data/manifest.json`` say are the same bytes. ``verdict.json`` is the verdict
that takes effect, never the packaged one. What is printed here does not depend on the result.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for _folder in (HERE / "compare", HERE):
    if str(_folder) not in sys.path:
        sys.path.insert(0, str(_folder))

import bundle  # noqa: E402
import effective  # noqa: E402
import inputs  # noqa: E402
import record  # noqa: E402
import run_c1  # noqa: E402
import verdict  # noqa: E402

LOG, AFTER = "logs/run-log.jsonl", "logs/after.json"
README = """# Dossier of claim C1 (v0.5.26)

- `verdict.json`: **the authoritative verdict**, with coverage and the status of each row.
- `effective.json`: how it was obtained from the records.
- `results/`: the four files the comparator wrote. The verdict packaged there has no effect by itself.
- `claim/`: the locked bundle, with `claim.lock.json`.
- `data/manifest.json`: by SHA-256, the inputs that the run verified (`files`) and those fixed before the lock (`expected_files`).
- `logs/`: the run log and the run's after-record (absent in a reproduction). `environment/`: the lockfile.
- No plot: every check is a number, and there is nothing to draw. No data file of the author's is copied.

Reproduce, from a clean clone of commit `{commit}` with the author's repository at `{author}`:

    python -I -B calibration/v0.5.26/dossier.py reproduce --commit {commit} --lock-sha256 {lock} \\
        --repo AUTHOR_REPOSITORY --out NEW
    refute check-dossier NEW --against THIS_FOLDER

That comparison allows a relative difference of 1e-6 between two numbers.

"{disclosure}". {not_blind}

Limits carried from the earlier attempts:

{limits}
"""


def verdict_record(rebuilt: dict, rows: list[dict], fixed: dict[str, str]) -> dict:
    """``verdict.json``, in the fields that ``refute check-dossier --against`` compares."""
    counts = {name: rebuilt[name] for name in ("expected", "completed", "failed")}
    counts |= {f"inputs_{k}": v for k, v in rebuilt["integrity"].items()}
    return {
        "claim": "C1",
        "verdict": rebuilt["verdict"],
        "status": "complete",
        "coverage": f"{counts['completed']}/{counts['expected']}",
        "inputs_checked": f"{counts['inputs_checked']} of {counts['inputs_total']}",
        "tests": [{"name": r["id"], "status": r["status"].upper()} for r in rows],
        "key_values": counts | {r["id"]: r["value"] for r in rows},
        **verdict.LABELS,
        "inputs_fixed_before_the_lock": len(fixed),
    }


def core(snapshot, made: dict[str, bytes], found: dict, logs: dict[str, bytes]) -> dict:
    """Every file of the core but its manifest. ``made``: the outputs, as they were read and as
    ``found`` (``effective.py``) was made from them."""
    rows = bundle.strict_json(made["results/c1.json"])["rows"]
    read = bundle.strict_json(made["results/provenance.json"])["files_read"]
    fixed = bundle.strict_json(snapshot.files["expected_inputs.json"])["c1_inputs"]
    author = bundle.strict_json(snapshot.files["pins.json"])["author_commit"]
    listed = {"files": read, "expected_files": fixed}
    listed = {
        k: [{"name": n, "sha256": x} for n, x in sorted(v.items())] for k, v in listed.items()
    }
    text = README.format(
        commit=snapshot.commit,
        author=author,
        lock=snapshot.lock_sha256,
        disclosure=verdict.DISCLOSURE,
        not_blind=verdict.NOT_BLIND,
        limits="\n".join(
            [f"- {name}: '{label}'" for name, label in verdict.LIMITS.items()]
            + [f"- {limit}" for limit in verdict.DECLARED]
        ),
    )
    return {
        **{f"claim/{name}": data for name, data in snapshot.files.items()},
        **made,
        **logs,
        **{f"environment/{name}": data for name, data in snapshot.environment.items()},
        "effective.json": effective.dumps(found),
        "verdict.json": effective.dumps(verdict_record(found["verdict"], rows, fixed)),
        "data/manifest.json": effective.dumps({"author_commit": author} | listed),
        "README.md": text.encode("utf-8"),
    }


def write(out: Path, files: dict[str, bytes]) -> None:
    from refute.core.dossier import DossierWriter

    out.mkdir()  # never over another one
    writer = DossierWriter(out)
    for name, data in sorted(files.items()):
        writer.write_bytes(name, data)
    writer.finalize()


def build(opts: dict, snapshot, top: Path) -> int:
    log, after, made, there = effective.evidence(top)
    found = effective.effective(snapshot, log, after, made, there)
    if found["state"] != "complete":
        print("dossier: none; the package of the run is not complete, and that is a stop")
        return effective.STOPPED
    out = bundle.main_of(top) / record.DOSSIER
    write(out, core(snapshot, made, found, {LOG: log, AFTER: after}))
    print("dossier: written" + ("; after its seal, a stop" if found["stop"] else ""))
    return effective.STOPPED if found["stop"] else 0


def recount_problems(snapshot, sealed: Path, pushed: str) -> tuple[list[str], dict]:
    from refute.core import seal
    from refute.core.dossier import MANIFEST_NAME

    files = {name: (sealed / name).read_bytes() for name in seal.core_files(sealed)}
    seal_record, out = seal.read_seal(sealed), seal.verify_seal(sealed)
    if seal_record["core_sha256"] != pushed:
        out.append("the seal is not the one that was pushed")
    listed = [{"path": name, "sha256": bundle.sha256(data)} for name, data in files.items()]
    if seal_record.get("files") != listed:
        out.append("the files of the core are not those of the seal")
    made = {name: data for name, data in files.items() if name.startswith(f"{run_c1.RESULTS}/")}
    found = effective.effective(snapshot, files.get(LOG), files.get(AFTER), made, True)
    if found["state"] != "complete":
        return [*out, "the sealed records are not those of a complete run"], {}
    again = core(snapshot, made, found, {LOG: files[LOG], AFTER: files[AFTER]})
    lines = [f"{bundle.sha256(data)}  {name}\n" for name, data in sorted(again.items())]
    again[MANIFEST_NAME] = "".join(lines).encode("utf-8")
    for name in sorted(set(files) | set(again)):
        if files.get(name) != again.get(name):
            out.append(f"not the file that the sealed records give: {name}")
    return out, bundle.strict_json(again["verdict.json"])


def recount(opts: dict, snapshot, top: Path) -> int:
    from refute.core.seal import SealError

    sealed, again = bundle.main_of(top) / record.DOSSIER, {}
    try:
        problems, again = recount_problems(snapshot, sealed, opts["--core"])
    except (SealError, bundle.BundleError, OSError, ValueError, KeyError, TypeError) as exc:
        problems = [f"the sealed dossier is not readable ({type(exc).__name__})"]
    receipt = {"core_sha256": opts["--core"], "problems": problems, "pass": not problems}
    told = {} if problems else again
    receipt |= {name: told.get(name) for name in ("verdict", "coverage", "inputs_checked")}
    receipt |= verdict.LABELS
    with open(opts["--out"], "xb") as f:
        f.write(effective.dumps(receipt))
    print(
        "recount: " + ("passed" if not problems else "FAILED; criterion 4 is unverifiable: a stop")
    )
    return 0 if not problems else effective.STOPPED


def reproduce(opts: dict, snapshot, top: Path) -> int:
    out = Path(opts["--out"])
    run = out.with_name(out.name + ".run")
    argv = [x for name in ("--commit", "--lock-sha256", "--repo") for x in (name, opts[name])]
    code = run_c1.main([*argv, "--out", str(run)], top)
    if code:
        return code
    made = effective.outputs_of(run)
    problems, rebuilt = effective.problems_of(snapshot, made, None)
    if problems:
        print("dossier: none; the package of this run is not complete")
        return effective.STOPPED
    found = {
        "state": "reproduction",
        "commit": snapshot.commit,
        "lock_sha256": snapshot.lock_sha256,
        "verdict": rebuilt,
    }
    write(out, core(snapshot, made, found, {}))
    print("dossier: written")
    return 0


LOCKED = ("--commit", "--lock-sha256")
COMMANDS = {
    "build": (build, LOCKED),
    "recount": (recount, (*LOCKED, "--core", "--out")),
    "reproduce": (reproduce, (*LOCKED, "--repo", "--out")),
}


def main(argv=None, top: Path = bundle.TOP) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    function, names = COMMANDS.get(argv[0] if argv else "", (None, ()))
    opts = inputs.options(argv[1:], names) if function else None
    if opts is None:
        print(
            "usage: dossier.py build|recount|reproduce, with the options of the file's first lines"
        )
        return 2
    try:
        snapshot = bundle.load(top, opts["--commit"], opts["--lock-sha256"])
        if function is not reproduce:
            bundle.main_of(top)
    except bundle.BundleError as exc:
        print(f"dossier: refused, the bundle is not the locked one in its place ({exc.args[0]})")
        return 3
    try:
        return function(opts, snapshot, top)
    except FileExistsError:
        print("dossier: refused, the output is there already")
        return 3


if __name__ == "__main__":
    sys.exit(main())
