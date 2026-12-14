# ruff: noqa: E501
"""The dossier of the run, and its reproduction with one command (v0.5.25 conditions, C-37).

    python -I -B dossier.py build --commit K --lock-sha256 D --results DIR --log FILE --after FILE --out NEW
        [--stop-approval COMMENT]
    python -I -B dossier.py reproduce --commit K --lock-sha256 D --repo R --out NEW

It needs the project's environment (``refute.core.dossier``). Both run from a clean clone of ``K``.

- ``build`` makes the experimental core from the records of the run, and evaluates nothing. It
  refuses a run that did not start or whose start is not settled: those have no dossier. A run that
  is a stop (``effective.py``: it was interrupted, or its use is not known) has one only with the
  number of the maintainer's word on it, which ``stop.json`` keeps. Then ``refute seal NEW`` seals it.
- ``reproduce`` is the one command for a third party with the author's repository at the pinned
  commit: it runs the locked comparator again and writes a dossier of that run. ``refute
  check-dossier NEW --against ORIGINAL`` then compares the two: verdict, the 54 row statuses, their
  values and the SHA-256 of the inputs. **For Refute itself it is a rerun, which needs its own
  approval.**

The outputs are read once: what is verified, what is copied and what ``verdict.json`` says are the
same bytes. What an interrupted run left in ``results.partial`` goes to ``partial/``.

**An incomplete run is never certified as the same as another:** ``verdict.json`` then holds a value
of its own (``incomplete_run``), which no other run repeats, and ``data/manifest.json`` lists only the
inputs that the run's own provenance says it verified.

``verdict.json`` is the verdict that takes effect (``compare/effective.py``), never the packaged
one. Until the release the dossier stays in ``.cache/v0525/``; what is printed here does not depend
on the result.
"""

from __future__ import annotations

import secrets
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for _folder in (HERE / "compare", HERE):
    if str(_folder) not in sys.path:
        sys.path.insert(0, str(_folder))

import bundle  # noqa: E402
import effective  # noqa: E402
import inputs  # noqa: E402
import run_c1  # noqa: E402
import verdict  # noqa: E402

README = """# Dossier of claim C1 (v0.5.25)

- `verdict.json`: **the authoritative verdict**, with coverage and the status of each row.
- `effective.json`: how it was obtained from the records, and any problem found with them.
- `results/`: the four files the comparator wrote. The verdict packaged there has no effect by itself.
  `partial/`, if there: what a run that did not finish had written.
- `claim/`: the locked bundle, with `claim.lock.json`.
- `data/manifest.json`: by SHA-256, the inputs that the run verified (`files`) and those fixed before the lock (`expected_files`).
- `logs/`: the run log and the run's after-record (absent in a reproduction). `environment/`: the lockfile.
- `stop.json`, if there: why the work stopped, and the number of the maintainer's word on it.
- No plot: every check is a number, and there is nothing to draw. No data file of the author's is copied.

Reproduce, from a clean clone of commit `{commit}` with the author's repository at `{author}`:

    python -I -B calibration/v0.5.25/dossier.py reproduce --commit {commit} --lock-sha256 {lock} \\
        --repo AUTHOR_REPOSITORY --out NEW
    refute check-dossier NEW --against THIS_FOLDER

That comparison allows a relative difference of 1e-6 between two numbers. A run that is not complete is never
the same as another one.

"{disclosure}". {not_blind}

Limits carried from the earlier attempts:

{limits}
"""


def verdict_record(record: dict, rows: list[dict], fixed: dict[str, str], own: str) -> dict:
    """``verdict.json``, in the fields that ``refute check-dossier --against`` compares. ``own``: a
    value that only this run has, given if it is not complete."""
    rebuilt = record["verdict"] or {}
    counts = {name: rebuilt.get(name) for name in ("expected", "completed", "failed")}
    counts |= {f"inputs_{k}": v for k, v in (rebuilt.get("integrity") or {}).items()}
    complete = record["criterion_4_met"]
    counts |= {} if complete else {"incomplete_run": own}
    return {
        "claim": "C1",
        "verdict": record["outcome"],
        "status": "complete" if complete else "incomplete",
        "coverage": f"{counts['completed']}/{counts['expected']}" if complete else None,
        "inputs_checked": f"{counts['inputs_checked']} of {counts['inputs_total']}"
        if complete
        else None,
        "tests": [{"name": r["id"], "status": r["status"].upper()} for r in rows],
        "key_values": counts | {r["id"]: r["value"] for r in rows},
        "disclosure": verdict.DISCLOSURE,
        "not_blind": verdict.NOT_BLIND,
        "limits": verdict.LIMITS,
        "inputs_fixed_before_the_lock": len(fixed),
    }


def verified_inputs(*folders: dict[str, bytes]) -> dict[str, str]:
    """The inputs that the run's provenance says it read and verified; none if it left none."""
    for made in folders:
        try:
            read = bundle.strict_json(made["provenance.json"])["files_read"]
            if all(isinstance(x, str) for x in read.values()):
                return dict(read)
        except (KeyError, ValueError, TypeError, AttributeError):
            continue
    return {}


def outputs(results: Path) -> tuple[dict[str, bytes] | None, dict[str, bytes]]:
    """What the run left, read once: its results (``None``: not readable) and what it had written
    of them if it did not finish, which is an error if it cannot be read."""
    partial = effective.outputs_of(results.with_name(run_c1.PARTIAL))
    if partial is None:
        raise OSError(f"{run_c1.PARTIAL} cannot be read")
    return effective.outputs_of(results), partial


def write(out: Path, snapshot, top: Path, left, record: dict, own: str, more: dict[str, bytes]):
    """``left``: the outputs, as ``outputs`` read them and ``record`` was made from them."""
    from refute.core.dossier import DossierWriter

    if out.exists():
        raise FileExistsError(out)
    made, partial = left[0] or {}, left[1]
    rows = bundle.strict_json(made["c1.json"])["rows"] if record["criterion_4_met"] else []
    fixed = bundle.strict_json(snapshot.files["expected_inputs.json"])["c1_inputs"]
    author = bundle.strict_json(snapshot.files["pins.json"])["author_commit"]
    writer = DossierWriter(out)
    for name, data in sorted(snapshot.files.items()):
        writer.write_bytes(f"claim/{name}", data)
    for name, data in sorted(made.items()):
        writer.write_bytes(f"results/{name}", data)
    for name, data in sorted(partial.items()):
        writer.write_bytes(f"partial/{name}", data)
    for name, data in more.items():
        writer.write_bytes(name, data)
    for name in ("uv.lock", "pyproject.toml"):
        writer.write_bytes(f"environment/{name}", (top / name).read_bytes())
    writer.write_bytes("effective.json", effective.dumps(record))
    writer.write_json("verdict.json", verdict_record(record, rows, fixed, own))
    listed = {"files": verified_inputs(made, partial), "expected_files": fixed}
    files = {k: [{"name": n, "sha256": x} for n, x in sorted(v.items())] for k, v in listed.items()}
    writer.write_json("data/manifest.json", {"author_commit": author} | files)
    text = README.format(
        commit=snapshot.commit,
        author=author,
        lock=snapshot.lock_sha256,
        disclosure=verdict.DISCLOSURE,
        not_blind=verdict.NOT_BLIND,
        limits="\n".join(f"- {name}: '{label}'" for name, label in verdict.LIMITS.items()),
    )
    writer.write_text("README.md", text)
    writer.finalize()


def build(opts: dict, snapshot, top: Path) -> int:
    log, after = Path(opts["--log"]).read_bytes(), Path(opts["--after"])
    kept = after.read_bytes() if after.is_file() else None
    left, word = outputs(Path(opts["--results"])), opts.get("--stop-approval")
    record = effective.effective(snapshot, left[0], log, kept)
    if record["state"] != "started":
        print(f"dossier: none; the run is {record['state']}")
        return 3
    more = {"logs/run-log.jsonl": log, "logs/after.json": kept}
    if record["stop"]:
        if not (word or "").isdigit():
            print("dossier: none; the run is a stop, and that needs the maintainer's word")
            return effective.STOPPED
        more["stop.json"] = effective.dumps({"stop": record["stop"], "approval": word})
    write(Path(opts["--out"]), snapshot, top, left, record, bundle.sha256(kept), more)
    return 0


def reproduce(opts: dict, snapshot, top: Path) -> int:
    out = Path(opts["--out"])
    run = out.with_name(out.name + ".run")
    names = ("--commit", "--lock-sha256", "--repo")
    argv = [x for n in names for x in (n, opts[n])]
    code = run_c1.main([*argv, "--out", str(run)], top)
    if code:
        return code
    left = outputs(run / run_c1.RESULTS)
    problems, rebuilt = effective.problems_of(snapshot, left[0], None)
    record = {
        "state": "reproduction",
        "commit": snapshot.commit,
        "lock_sha256": snapshot.lock_sha256,
        "outcome": "INCONCLUSIVE" if problems else rebuilt["verdict"],
        "criterion_4_met": not problems,
        "problems": problems,
        "verdict": rebuilt,
    }
    write(out, snapshot, top, left, record, secrets.token_hex(32), {})
    return 0


COMMANDS = {
    "build": (build, ("--commit", "--lock-sha256", "--results", "--log", "--after", "--out")),
    "reproduce": (reproduce, ("--commit", "--lock-sha256", "--repo", "--out")),
}


def main(argv=None, top: Path = bundle.TOP) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    function, names = COMMANDS.get(argv[0] if argv else "", (None, ()))
    opts = inputs.options(argv[1:], names) if function else None
    if opts is None and function is build:
        opts = inputs.options(argv[1:], (*names, "--stop-approval"))
    if opts is None:
        print("usage: dossier.py build|reproduce, with the options of the file's first lines")
        return 2
    if Path(opts["--out"]).exists():
        print("dossier: refused, the output folder is there")
        return 3
    try:
        snapshot = bundle.load(top, opts["--commit"], opts["--lock-sha256"])
    except bundle.BundleError as exc:
        print(f"dossier: refused, the bundle is not the locked one ({exc.args[0]})")
        return 3
    code = function(opts, snapshot, top)
    if code == 0:
        print("dossier: written")
    return code


if __name__ == "__main__":
    sys.exit(main())
