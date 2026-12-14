"""Run E4 or C1 once, between a before-entry and an after-entry of the run log (charter, 5.2 and 7).

    python -I -B execute.py E4|C1 --approval COMMENT --commit K --lock-sha256 D

The recorder of what comes after the lock. It runs from the clean clone of the lock commit ``K`` at
its one place, and finds the log, the inputs and its private folder from there (``bundle.main_of``).
``K`` and ``D`` come from the receipt of ``check_bundle.py``.

- **The admission** is ``check_bundle.admission``. An attempt begins when this file is called: what
  is refused starts nothing and is an entry too, of the kind ``refused``, whenever the log is whole.
  No later call starts the same execution: another start needs its own approval and procedure.
- **E4** is E2b's command, in that clone. It passes only if its ``inputs.json`` has the bytes of the
  locked ``expected_inputs.json``, which hold the SHA-256 of every input. **C1** needs such an E4.
- **The inputs** are read once, by the execution itself (C-19), and never by this file. The
  before-entry names each one with the SHA-256 fixed before the lock.
- **The embargo.** C1's after-record is private (``record.AFTER``) and the public log gets its
  SHA-256 alone. It holds a random number, so that nobody can find the result by hashing guesses.
  What this file prints, and its exit code, do not depend on the result.
- **The start** (C-24) is the comparator's own: the creation of its output folder, its first act
  after its checks. The folder is there when the process has ended: it started. It is not there: it
  did not. It cannot be examined: ``started`` is null, and that is unresolved. So is a crash of this
  recorder, which leaves a before-entry alone.
- **The package** is judged here, once, when the process ends (charter, section 5.3): the
  after-record holds the SHA-256 of each file it left and what was wrong with them
  (``effective.problems_of``). A later change is then never taken for a run that did not finish.

It records and measures; it confines nothing. Windows only, like ``record.py``.
"""

from __future__ import annotations

import json
import os
import platform
import secrets
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
for _folder in (HERE / "compare", HERE):
    if str(_folder) not in sys.path:
        sys.path.insert(0, str(_folder))

import bundle  # noqa: E402
import check_bundle  # noqa: E402
import effective  # noqa: E402
import record  # noqa: E402

EXECUTIONS = {
    # the command, its working folder from the top of the clone, and its output there
    "E4": (
        ["inputs.py", "--pins", "pins.json", "--repo", "{R}", "--pdf", "{F}"]
        + ["--manifest", "c1_manifest.csv"],
        bundle.FOLDER,
        "inputs.json",
    ),
    "C1": (
        [f"{bundle.FOLDER}/compare/run_c1.py", "--commit", "{K}", "--lock-sha256", "{D}"]
        + ["--repo", "{R}", "--out", record.RUN],
        "",
        record.RUN,
    ),
}


def expected(which: str, snapshot: bundle.Snapshot) -> dict[str, str]:
    """The SHA-256 that each input must have, from the locked list. No input is read here."""
    fixed = bundle.strict_json(snapshot.files["expected_inputs.json"])
    out = {f"{record.REPO} {name}": x for name, x in fixed["c1_inputs"].items()}
    return out | ({record.PDF: fixed["pdf_sha256"]} if which == "E4" else {})


def start(args: list[str], place: Path, env: dict) -> dict:
    """The child, its end and its streams."""
    out = {"code": None, "out": b"", "err": b"", "interrupted": None}
    try:
        child = subprocess.Popen(
            [sys.executable, "-I", "-B", *args],
            cwd=place,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
    except OSError as exc:
        return out | {"interrupted": type(exc).__name__}
    with child:
        try:
            streams = child.communicate(timeout=record.SECONDS)
        except subprocess.TimeoutExpired:
            child.kill()  # this session's own child, by its handle
            streams = child.communicate()
            out["interrupted"] = "time"
    return out | {"code": child.returncode, "out": streams[0], "err": streams[1]}


def run(which: str, approval: str, commit: str, lock_sha256: str, top: Path = bundle.TOP) -> int:
    earlier, began = time.process_time(), time.monotonic()
    try:
        main = bundle.main_of(top)
        log = main / record.LOG
        past = bundle.log_entries(log.read_bytes())
    except (bundle.BundleError, OSError, ValueError) as exc:
        print(f"refused: the run log is torn, or not at its place ({type(exc).__name__})")
        return 3
    same = {"id": which, "attempt": 1, "commit": commit, "lock_sha256": lock_sha256}
    same |= {"approval": approval}
    found = check_bundle.admission(which, top, commit, lock_sha256, past)
    kept, temporary = main / record.AFTER, top / check_bundle.TEMPORARY
    if not found["reason"]:
        try:
            job = record.Job()
            state = job.state()
            version = record.git(top, "--version").decode().strip()
            temporary.mkdir()
            kept.parent.mkdir(parents=True, exist_ok=True)
        except (OSError, subprocess.CalledProcessError) as exc:
            found["reason"] = f"the recorder cannot prepare the start ({type(exc).__name__})"
    if found["reason"]:
        entry = {"kind": "refused", "machine_time": record.now(), "reason": found["reason"]}
        record.append(log, same | entry)
        print(f"refused: {found['reason']}")
        return 3
    snapshot, parts = found["snapshot"], found["disk"]
    command, where, output = EXECUTIONS[which]
    place = top / where
    paths = {"{R}": main / record.REPO, "{F}": main / record.PDF, "{K}": commit, "{D}": lock_sha256}
    shown = {"{R}": record.REPO, "{F}": record.PDF, "{K}": commit, "{D}": lock_sha256}
    pins = bundle.strict_json(snapshot.files["pins.json"])
    env, used = record.child_environment(temporary), record.cpu_used(past)
    before = {
        "kind": "before",
        "machine_time": record.now(),
        "command": [".venv/Scripts/python.exe", "-I", "-B", *(shown.get(a, a) for a in command)],
        "working_folder": place.relative_to(main).as_posix(),
        "bundle_sha256": snapshot.digests(),
        "inputs_expected_sha256": expected(which, snapshot),
        "author_commit": pins["author_commit"],
        "script_blob": pins["check_script"]["blob"],
        "python": platform.python_version(),
        "git": version,
        "environment_names": sorted(env),
        "measured_by": "a job object with no limit, the recorder included",
        **state,
        "admission": {
            "earlier_executions": record.consumption(past),
            "cpu_seconds_used": round(used, 3),
            "cap_cpu_seconds": record.CPU_HOURS * 3600,
            "cpu_seconds_left": round(record.CPU_HOURS * 3600 - used, 3),
        },
        "disk": {
            "made_of_bytes": parts,
            "sum_bytes": sum(parts.values()),
            "cap_bytes": record.PEAK_DISK_CAP,
        },
        "bounds": {
            "seconds": record.SECONDS,
            "folder_bytes": record.FOLDER_BYTES,
            "output_bytes": record.OUTPUT_BYTES,
            "downloads_bytes": 0,
        },
        "author_code_executed": False,
        "manifest_expressions_evaluated": which == "C1",
    }
    record.append(log, same | before)
    started = time.monotonic()
    done = start([str(paths.get(a, a)) for a in command], place, env)
    elapsed, code, interrupted = time.monotonic() - started, done["code"], done["interrupted"]
    made = place / output
    there = record.there(made)
    missing: list[str] = []

    def measure(what: str, how):
        try:
            return how()
        except (OSError, ValueError) as exc:
            missing.append(f"{what}: {type(exc).__name__}")
            return None

    outputs = measure("the outputs", lambda: record.output_files(made))
    sizes = None if outputs is None else {n: len(data) for n, data in outputs.items()}
    scratch = measure("the temporary files", lambda: record.folder_bytes(temporary))
    total = None if None in (sizes, scratch) else sum(sizes.values()) + scratch
    phase = measure("the phase folder", lambda: record.folder_bytes(main / record.PHASE_FOLDER))
    over = [n for n, size in (sizes or {}).items() if size > record.OUTPUT_BYTES]
    over += ["folder"] if total is not None and total > record.FOLDER_BYTES else []
    over += ["time"] if interrupted == "time" else []
    judged: dict = {}
    if which == "E4":
        wanted = snapshot.files["expected_inputs.json"]
        judged["equals_locked"] = outputs == {"inputs.json": wanted}
    else:
        judged |= {"started": there, "nonce": secrets.token_hex(32), "package_problems": None}
        if code == 0 and not interrupted and outputs is not None:
            files = {name.removeprefix(f"{record.RUN}/"): data for name, data in outputs.items()}
            judged["package_problems"] = effective.problems_of(snapshot, files, None)[0]
    cpu = measure("the CPU time", lambda: round(job.cpu_seconds(), 3))  # last: it counts the rest
    digests = None if outputs is None else {n: record.sha(d) for n, d in outputs.items()}
    errors = done["err"].decode("utf-8", "replace").strip()
    after = {
        **same,
        "kind": "after",
        "machine_time": record.now(),
        "exit_code": code,
        "interrupted": interrupted,
        "stdout": done["out"].decode("utf-8", "replace").strip()[:500],
        "stderr_bytes": len(done["err"]),
        "stderr_last_line": errors.rsplit("\n", 1)[-1][:200],
        "outputs_sha256": digests,
        "outputs_bytes": sizes,
        "folder_bytes": total,
        "over_a_declared_limit": over,
        "not_measured": missing,
        "wall_seconds": round(elapsed, 3),
        "wall_seconds_with_the_recorder": round(time.monotonic() - began, 3),
        "process_tree_cpu_seconds": cpu,
        "cpu_seconds_before_the_job_object": round(earlier, 3),
        "disk": {"phase_folder_bytes": phase},
        "downloads_bytes": 0,
        **job.state(),
        **judged,
    }
    if which == "E4":
        record.append(log, after)
        passed = code == 0 and not interrupted and judged["equals_locked"]
        print(f"E4: exit code {code}, interrupted {interrupted}, the locked inputs: {passed}")
        return 0 if passed else 1
    data = (json.dumps(after, sort_keys=True, indent=1, ensure_ascii=False) + "\n").encode("utf-8")
    with open(kept, "xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    record.append(log, {"id": "C1", "kind": "after", "record_sha256": record.sha(data)})
    print("C1: recorded")  # and nothing else: the result is under embargo
    return 0


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    names = ["--approval", "--commit", "--lock-sha256"]
    if len(argv) != 7 or argv[0] not in EXECUTIONS or argv[1::2] != names or not argv[2].isdigit():
        print("usage: execute.py E4|C1 --approval COMMENT --commit K --lock-sha256 D")
        return 2
    return run(argv[0], argv[2], argv[4], argv[6])


if __name__ == "__main__":
    sys.exit(main())
