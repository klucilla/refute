# ruff: noqa: E501
"""The dossier of a complete C1, V1's annex, the recount and the reproduction (charter, 5.3 to 5.6; C-37).

    python -I -B dossier.py build --commit K --lock-sha256 D
    python -I -B dossier.py annex --commit K --lock-sha256 D
    python -I -B dossier.py recount --commit K --lock-sha256 D --core S --annex A --out FILE
    python -I -B dossier.py reproduce --commit K --lock-sha256 D --repo R --out NEW

It needs the project's environment (``refute.core``) and a clean clone of ``K``. It evaluates no
input, except ``reproduce``, which is the comparison itself.

- ``build``, from C1's clone, makes the experimental core of a **complete** C1 package (5.3): the
  locked claim, the four outputs, the run log as it stands after C1's after-entry, ``verdict.json``
  and the manifest. It checks the outputs against the inventory of C1's private after-record and
  ``package.problems_of``; anything else writes nothing and is a stop (exit 4). The operator then
  seals it at once (``refute seal``) and pushes the core's SHA-256 alone.
- ``annex``, from V1's clone, writes V1's annex (5.4, 5.5) only if V1 is complete and its four files
  equal those of the sealed core byte for byte, in both directions: V1's outputs, the run log as it
  stands after V1's after-entry and the equality receipt, added by ``refute.core.seal.add_annex`` as
  ``annexes/v1/`` with its ``ANNEX.json``, whose SHA-256 is pushed at once. Else a stop (exit 4).
- ``recount``, a separate read-only process after both hashes are pushed (5.6), checks the seal and
  the core's exact files against the pushed ``S``, makes the whole core again from the sealed
  records (verdict and coverage from the rows), and checks V1's annex against the pushed ``A``: its
  citation of ``S``, its files, the equality of the two packages and the whole receipt, its log
  holding the sealed one, and V1's before-entry naming ``S``, a pushed commit after ``K`` whose
  message holds ``S``, with C1's command and environment. It reads the log as verification
  (5.2): E4, C1 and V1 each began once, in that order, under ``K`` and ``D``, and ended complete
  (V1 equal), each after-entry citing its private after-record, whose inventory is checked. A
  receipt that failed gives no verdict.
- ``reproduce`` is the one command for a third party with the author's repository at the pinned
  commit: it runs the locked comparator again into ``NEW.run`` and writes a dossier of that run if
  its package is complete. **For Refute itself it is a rerun, which needs its own approval;** V1 is
  the approved one, and gives the reproduced outputs without another execution.

The environment's two files are those of ``K``, as the lock knows them, never the checkout's. The
outputs are read once: what is checked, copied and described are the same bytes. ``verdict.json``
is rebuilt from the rows, never copied from the packaged verdict. What is printed here does not
depend on the result.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for _folder in (HERE / "compare", HERE):
    if str(_folder) not in sys.path:
        sys.path.insert(0, str(_folder))

import bundle  # noqa: E402
import inputs  # noqa: E402
import logger  # noqa: E402
import package  # noqa: E402
import run_c1  # noqa: E402
import verdict  # noqa: E402

STOPPED = 4
LOG = "logs/run-log.jsonl"
EQUALITY = "equality.json"
README = """# Dossier of claim C1 (v0.5.27)

- `verdict.json`: **the authoritative verdict**, with coverage and the status of each row, rebuilt from the rows.
- `results/`: the four files the comparator wrote. The verdict packaged there has no effect by itself.
- `claim/`: the locked bundle, with `claim.lock.json`.
- `data/manifest.json`: by SHA-256, the inputs that the run verified (`files`) and those fixed before the lock (`expected_files`).
- `logs/run-log.jsonl`: the run log as it stood after C1's after-entry (absent in a reproduction). `environment/`: the lockfile.
- `annexes/v1/`: V1, the one verification rerun, equal to `results/` byte for byte, with its `ANNEX.json`.
- No plot: every check is a number, and there is nothing to draw. No data file of the author's is copied.

Reproduce, from a clean clone of commit `{commit}` with the author's repository at `{author}`:

    python -I -B calibration/v0.5.27/dossier.py reproduce --commit {commit} --lock-sha256 {lock} \\
        --repo AUTHOR_REPOSITORY --out NEW
    refute check-dossier NEW --against THIS_FOLDER

That comparison allows a relative difference of 1e-6 between two numbers; V1's equality allows none.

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


def core(snapshot, made: dict[str, bytes], rebuilt: dict, logs: dict[str, bytes]) -> dict:
    """Every file of the core but its manifest. ``made``: the outputs, as they were read and as
    ``rebuilt`` (``package.problems_of``) was made from them."""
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
        "verdict.json": package.dumps(verdict_record(rebuilt, rows, fixed)),
        "data/manifest.json": package.dumps({"author_commit": author} | listed),
        "README.md": text.encode("utf-8"),
    }


def write(out: Path, files: dict[str, bytes]) -> None:
    from refute.core.dossier import DossierWriter

    out.mkdir()  # never over another one
    writer = DossierWriter(out)
    for name, data in sorted(files.items()):
        writer.write_bytes(name, data)
    writer.finalize()


def entries_of(log: bytes) -> list:
    return [bundle.strict_json(x) for x in log.split(b"\n")[:-1]] if log.endswith(b"\n") else []


def log_problem(log: bytes, snapshot, which: str, record_sha256: str | None) -> bool:
    """Whether ``log`` does not end with this execution's before- and after-entries, under the lock,
    complete and, if ``record_sha256`` is given, citing that private after-record (5.3, 5.4)."""
    entries = entries_of(log)
    own = [e for e in entries if isinstance(e, dict) and e.get("id") == which][-2:]
    if [e.get("kind") for e in own] != ["before", "after"] or entries[-1] is not own[1]:
        return True
    before, after = own
    return (
        (before.get("commit"), before.get("lock_sha256")) != (snapshot.commit, snapshot.lock_sha256)
        or after.get("complete") is not True
        or record_sha256 not in (None, after.get("record_sha256"))
    )


def ended(main: Path, top: Path, snapshot, which: str):
    """``(outputs, rebuilt verdict, log bytes)`` of a complete execution, or a reason it is not."""
    raw = logger.after_path(main, which).read_bytes()
    record = bundle.strict_json(raw)
    made = package.outputs_of(top / "run")
    recorded = {n: x["sha256"] for n, x in record["outputs"].items()}
    problems, rebuilt = package.problems_of(snapshot, made, recorded)
    if record.get("complete") is not True or problems:
        return f"the package of {which} is not complete"
    log = (main / logger.LOG).read_bytes()
    if log_problem(log, snapshot, which, bundle.sha256(raw)):
        return f"the run log does not end with the entries of this {which}"
    return made, rebuilt, log


def build(opts: dict, snapshot, top: Path) -> int:
    main = bundle.main_of(top)
    found = ended(main, top, snapshot, "C1") if top.name == "c1" else "not C1's clone"
    if isinstance(found, str):
        print(f"dossier: none; {found}; a stop")
        return STOPPED
    made, rebuilt, log = found
    write(main / logger.DOSSIER, core(snapshot, made, rebuilt, {LOG: log}))
    print("dossier: written; seal it now")
    return 0


def receipt_of(core_sha: str, results: dict[str, bytes]) -> bytes:
    """V1's equality receipt, as ``annex`` writes it and the recount expects it."""
    return package.dumps(
        {
            "core_sha256": core_sha,
            "equal": True,
            "compared": "the four files, names in both directions, then raw bytes; no tolerance",
            "files": {n: bundle.sha256(d) for n, d in sorted(results.items())},
        }
    )


def sealed_results(dossier: Path) -> dict[str, bytes]:
    return {f"results/{n}": d for n, d in bundle.on_disk(dossier / "results").items()}


def annex(opts: dict, snapshot, top: Path) -> int:
    from refute.core import seal

    main = bundle.main_of(top)
    dossier = main / logger.DOSSIER
    found = ended(main, top, snapshot, "V1") if top.name == "v1" else "not V1's clone"
    if isinstance(found, str):
        print(f"annex: none; {found}; a stop")
        return STOPPED
    made, _, log = found
    if made != sealed_results(dossier) or seal.verify_seal(dossier):
        print("annex: none; V1 is not equal to the sealed core, or the core is not intact; a stop")
        return STOPPED
    staged = main / bundle.PHASE / "annex-v1"
    files = {**made, LOG: log, EQUALITY: receipt_of(seal.read_seal(dossier)["core_sha256"], made)}
    for name, data in sorted(files.items()):
        (staged / name).parent.mkdir(parents=True, exist_ok=True)
        with open(staged / name, "xb") as f:
            f.write(data)
    try:
        record = seal.add_annex(dossier, "v1", staged)
    except seal.SealError as exc:
        print(f"annex: none; {exc.args[0]}; a stop")
        return STOPPED
    manifest = (dossier / seal.ANNEX_DIR / "v1" / seal.ANNEX_MANIFEST).read_bytes()
    print(
        f"annex v1: written, {len(record['files'])} files; push this now: {bundle.sha256(manifest)}"
    )
    return 0


def recount_problems(snapshot, main: Path, core_sha: str, annex_sha: str) -> tuple[list, dict]:
    from refute.core import seal
    from refute.core.dossier import MANIFEST_NAME

    dossier = main / logger.DOSSIER
    files = {name: (dossier / name).read_bytes() for name in seal.core_files(dossier)}
    seal_record, out = seal.read_seal(dossier), seal.verify_seal(dossier)
    if seal_record["core_sha256"] != core_sha:
        out.append("the seal is not the one that was pushed")
    listed = [{"path": name, "sha256": bundle.sha256(data)} for name, data in files.items()]
    if seal_record.get("files") != listed:
        out.append("the files of the core are not those of the seal")
    made = {n: d for n, d in files.items() if n.startswith(f"{run_c1.RESULTS}/")}
    problems, rebuilt = package.problems_of(snapshot, made, None)
    if problems:
        return [*out, "the sealed outputs are not a complete package"], {}
    again = core(snapshot, made, rebuilt, {LOG: files.get(LOG, b"")})
    if log_problem(files.get(LOG, b""), snapshot, "C1", None):
        out.append("the sealed log does not end with this C1, complete")
    lines = [f"{bundle.sha256(data)}  {name}\n" for name, data in sorted(again.items())]
    again[MANIFEST_NAME] = "".join(lines).encode("utf-8")
    for name in sorted(set(files) | set(again)):
        if files.get(name) != again.get(name):
            out.append(f"not the file that the sealed records give: {name}")
    out += annex_problems(snapshot, main, files, core_sha, annex_sha)
    return out, bundle.strict_json(again["verdict.json"])


def pushed(main: Path, snapshot, commit, core_sha: str) -> bool:
    """Whether ``commit`` is on ``origin/main``, after ``K``, and its message holds the core's hash."""
    if not isinstance(commit, str) or not re.fullmatch("[0-9a-f]{40}", commit):
        return False
    try:
        bundle.git(main, "merge-base", "--is-ancestor", snapshot.commit, commit)
        bundle.git(main, "merge-base", "--is-ancestor", commit, "origin/main")
        return core_sha in bundle.git(main, "log", "-1", "--format=%B", commit).decode()
    except bundle.GIT_FAILED:
        return False


def history_problems(snapshot, main: Path, log: bytes, outputs: dict) -> list[str]:
    """5.2 and 5.6, the log read as verification only: E4, C1 and V1 each began once, in that
    order, under the lock, and ended complete (V1 equal), each after-entry citing its private
    after-record, whose inventory is ``outputs[which]``."""
    entries = [e for e in entries_of(log) if isinstance(e, dict)]
    began = [e.get("id") for e in entries if e.get("kind") == "before"]
    out = [] if began == list(outputs) else ["E4, C1 and V1 did not each begin once, in order"]
    for which, want in outputs.items():
        at = [k for k, e in enumerate(entries) if (e.get("id"), e.get("kind")) == (which, "before")]
        later = [e for e in entries[at[0] + 1 :] if e.get("id") == which] if at else []
        after = later[0] if later else {}
        try:
            raw = logger.after_path(main, which).read_bytes()
            listed = {n: x["sha256"] for n, x in bundle.strict_json(raw)["outputs"].items()}
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            raw, listed = b"", None
        if (
            not at
            or (entries[at[0]].get("commit"), entries[at[0]].get("lock_sha256"))
            != (snapshot.commit, snapshot.lock_sha256)
            or after.get("kind") != "after"
            or after.get("complete") is not True
            or (which == "V1" and after.get("equal") is not True)
            or after.get("record_sha256") != bundle.sha256(raw)
            or listed != want
        ):
            out.append(f"{which} is not one complete execution under the lock, with its record")
    return out


def annex_problems(snapshot, main: Path, files: dict, core_sha: str, annex_sha: str) -> list[str]:
    """V1's annex against its pushed ``ANNEX.json`` hash and against the sealed core."""
    from refute.core import seal

    dossier = main / logger.DOSSIER
    place = dossier / seal.ANNEX_DIR / "v1"
    out = seal.verify_annex(dossier, "v1")
    if bundle.sha256((place / seal.ANNEX_MANIFEST).read_bytes()) != annex_sha:
        out.append("the annex is not the one that was pushed")
    record = bundle.strict_json((place / seal.ANNEX_MANIFEST).read_bytes())
    got = {n: d for n, d in bundle.on_disk(place).items() if n != seal.ANNEX_MANIFEST}
    results = {n: d for n, d in got.items() if n.startswith(f"{run_c1.RESULTS}/")}
    core_results = {n: d for n, d in files.items() if n.startswith(f"{run_c1.RESULTS}/")}
    log = got.get(LOG, b"")
    entries = [e for e in entries_of(log) if isinstance(e, dict)]
    before = {e.get("id"): e for e in entries if e.get("kind") == "before"}
    v1, c1 = before.get("V1", {}), before.get("C1", {})
    for wrong, what in (
        (record.get("core_sha256") != core_sha, "it does not cite the sealed core"),
        (
            sorted(got) != sorted([*core_results, LOG, EQUALITY]),
            "its files are not the expected ones",
        ),
        (results != core_results, "V1's outputs are not those of the core"),
        (got.get(EQUALITY) != receipt_of(core_sha, core_results), "its receipt"),
        (not log.startswith(files.get(LOG, b"\0")), "its log does not hold the sealed one"),
        (log_problem(log, snapshot, "V1", None), "its log does not end with V1, complete"),
        (
            v1.get("core_sha256") != core_sha
            or not pushed(main, snapshot, v1.get("seal_commit"), core_sha),
            "V1 does not cite a pushed seal of the core",
        ),
        (
            v1.get("environment") != c1.get("environment")
            or v1.get("command") != c1.get("command"),
            "V1 did not run as C1 did",
        ),
    ):
        if wrong:
            out.append(f"the annex: {what}")
    fixed = {"inputs.json": bundle.sha256(snapshot.files["expected_inputs.json"])}
    digests = {n: bundle.sha256(d) for n, d in core_results.items()}
    return out + history_problems(snapshot, main, log, {"E4": fixed, "C1": digests, "V1": digests})


def recount(opts: dict, snapshot, top: Path) -> int:
    from refute.core.seal import SealError

    again = {}
    try:
        problems, again = recount_problems(
            snapshot, bundle.main_of(top), opts["--core"], opts["--annex"]
        )
    except (SealError, bundle.BundleError, OSError, ValueError, KeyError, TypeError) as exc:
        problems = [f"the sealed dossier is not readable ({type(exc).__name__})"]
    receipt = {"core_sha256": opts["--core"], "annex_sha256": opts["--annex"]}
    receipt |= {"problems": problems, "pass": not problems}
    told = {} if problems else again
    receipt |= {name: told.get(name) for name in ("verdict", "coverage", "inputs_checked")}
    receipt |= verdict.LABELS
    with open(opts["--out"], "xb") as f:
        f.write(package.dumps(receipt))
    print(
        "recount: " + ("passed" if not problems else "FAILED; criterion 4 is unverifiable: a stop")
    )
    return 0 if not problems else STOPPED


def reproduce(opts: dict, snapshot, top: Path) -> int:
    out = Path(opts["--out"])
    run = out.with_name(out.name + ".run")
    argv = [x for name in ("--commit", "--lock-sha256", "--repo") for x in (name, opts[name])]
    code = run_c1.main([*argv, "--out", str(run)], top)
    if code:
        return code
    made = package.outputs_of(run)
    problems, rebuilt = package.problems_of(snapshot, made, None)
    if problems:
        print("dossier: none; the package of this run is not complete")
        return STOPPED
    write(out, core(snapshot, made, rebuilt, {}))
    print("dossier: written")
    return 0


LOCKED = ("--commit", "--lock-sha256")
COMMANDS = {
    "build": (build, LOCKED),
    "annex": (annex, LOCKED),
    "recount": (recount, (*LOCKED, "--core", "--annex", "--out")),
    "reproduce": (reproduce, (*LOCKED, "--repo", "--out")),
}


def main(argv=None, top: Path = bundle.TOP) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    function, names = COMMANDS.get(argv[0] if argv else "", (None, ()))
    opts = inputs.options(argv[1:], names) if function else None
    if opts is None:
        print(
            "usage: dossier.py build|annex|recount|reproduce, with the options of its first lines"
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
    except (bundle.BundleError, OSError, ValueError, KeyError, TypeError) as exc:
        print(f"dossier: none; the records are not readable ({type(exc).__name__}); a stop")
        return STOPPED


if __name__ == "__main__":
    sys.exit(main())
