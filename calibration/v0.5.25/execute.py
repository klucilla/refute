"""Run E4 or C1 once, between a before-entry and an after-entry of the run log.

    python -I -B execute.py E4|C1 --main MAIN --approval COMMENT --commit K --lock-sha256 D

The recorder of what comes after the lock. It uses ``record.py``'s parts (the job object that
measures, the log, the disk count, the environment) and adds what E4 and the run need:

- **the lock.** This file runs from a clean clone of the lock commit ``K``, which must be pushed,
  and the bundle must be the locked one (``compare/bundle.py``). ``K`` and ``D`` come from the
  receipt of ``check_bundle.py``, which ties them to the frozen commit that the approval names;
- **E4** is E2's command, in that clone. It passes only if its ``inputs.json`` has the bytes of the
  locked ``expected_inputs.json``;
- **C1** starts only after such an E4 under the same lock;
- **the inputs** are read once, by the execution itself (conditions, C-19), and never by this file.
  The before-entry names each one with the SHA-256 fixed before the lock
  (``inputs_expected_sha256``), the after-entry with the SHA-256 of the bytes used
  (``inputs_used_sha256``), and a difference is named;
- **the admission.** Nothing starts, and nothing is logged, if the log is torn or does not hold
  whole pairs of entries (``bundle.log_entries``), if the output or the temporary folder is there
  already, if the author's repository is not a plain local one (``bundle.local_repository``), or if
  the disk cannot be measured or passes its cap with what
  is there, the fixed inputs and the folder allowed to the execution (C-25);
- **the embargo** (charter, section 11). C1's after-record is written to
  ``.cache/v0525/run-record/`` and the public log gets its SHA-256 alone. It holds a random number,
  so that nobody can find the result by hashing guesses. What this file prints, and its exit code,
  do not depend on the result;
- **the start** (conditions, C-24) is the comparator's own: the creation of its output folder, its
  first act after its checks. The folder is there when the process has ended: it started. It is
  not there: it did not, whatever the exit code. It cannot be examined: the start is unknown
  (``started`` is null), and that is unresolved. So is a crash of this recorder, which leaves a
  before-entry alone. Both stop further work.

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
import record  # noqa: E402
import run_c1  # noqa: E402

RUN_RECORD = ".cache/v0525/run-record"  # private until the release
C1 = "calibration/v0.5.25/compare/run_c1.py"
EXECUTIONS = {
    # the command, its working folder from the top of the clone, and its output there
    "E4": (record.EXECUTIONS["E2b"][0], "calibration/v0.5.25", "inputs.json"),
    "C1": (
        [C1, "--commit", "{K}", "--lock-sha256", "{D}", "--repo", "{R}", "--out", "run"],
        "",
        "run",
    ),
}
REQUIRED = {
    "E4": ["inputs.json"],
    "C1": [f"run/results/{n}" for n in (*run_c1.OUTPUTS, "provenance.json")],
}


def refusal(which: str, past: list[dict], commit: str, lock_sha256: str) -> str | None:
    """Why the execution may not start, from the log alone; ``None`` if it may."""
    if any(e.get("id") == which for e in past):
        return f"{which} is in the log already; another start needs its own approval"
    for name, state in record.consumption(past).items():
        if state != "known":
            return f"what {name} used is {state}; that is a stop (C-26), not zero"
    done = {e["id"]: e for e in past if e.get("kind") == "after"}
    needed = done.get("E3b" if which == "E4" else "E4", {})
    if needed.get("exit_code") != 0 or needed.get("interrupted"):
        return "the execution before it has not completed with exit code 0"
    if which == "C1":
        if needed.get("equals_locked") is not True:
            return "E4 did not give the locked inputs"
        if (needed.get("commit"), needed.get("lock_sha256")) != (commit, lock_sha256):
            return "E4 ran under another lock"
    if record.cpu_used(past) + record.SECONDS > record.CPU_HOURS * 3600:
        return "the remaining CPU-h do not cover it"
    return None


def expected(which: str, snapshot: bundle.Snapshot) -> dict[str, str]:
    """The SHA-256 that each input must have, from the locked list. No input is read here."""
    fixed = bundle.strict_json(snapshot.files["expected_inputs.json"])
    out = {f"{record.REPO} {name}": x for name, x in fixed["c1_inputs"].items()}
    return out | ({record.PDF: fixed["pdf_sha256"]} if which == "E4" else {})


def places_refusal(which: str, main: Path) -> str | None:
    """Why the cached inputs may not be opened, found before ``git`` runs on them."""
    try:
        bundle.local_repository(main / record.REPO)
        if which == "E4":
            bundle.local_path(main / record.PDF)
    except (bundle.inputs.InputError, OSError) as exc:
        return f"the cached inputs are not plain local files ({type(exc).__name__}: {exc.args[0]})"
    return None


def disk_parts(main: Path) -> dict[str, int]:
    return {
        "outputs_and_temporary_files": record.FOLDER_BYTES,
        "phase_folder_now": record.folder_bytes(main / record.PHASE_FOLDER),
        "fixed_inputs": record.folder_bytes(main / record.FIXED_INPUTS),
    }


def made_output(made: Path) -> bool | None:
    """Whether the output folder is there; ``None`` if that cannot be found out."""
    try:
        os.lstat(made)
    except FileNotFoundError:
        return False
    except OSError:
        return None
    return True


def used_by(which: str, outputs: dict[str, bytes]) -> dict[str, str | None]:
    """The SHA-256 of each input the execution used, from its own record."""
    if which == "E4":
        return record.inputs_used("E2b", outputs)
    own = bundle.strict_json(outputs[REQUIRED["C1"][-1]])
    read = {f"{record.REPO} {name}": x for name, x in own["files_read"].items()}
    return dict(own["bundle_sha256"]) | read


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


def run(
    which: str, main: Path, approval: str, commit: str, lock_sha256: str, here: Path = HERE
) -> int:
    earlier, began = time.process_time(), time.monotonic()
    job = record.Job()
    log, top = main / record.LOG, here.parents[1]
    try:
        past = bundle.log_entries(log.read_bytes())
    except (OSError, ValueError) as exc:
        print(f"refused: the run log is torn or not readable ({type(exc).__name__})")
        return 3
    reason = refusal(which, past, commit, lock_sha256)
    if not reason and record.git(top, "rev-parse", "HEAD").decode().strip() != commit:
        reason = "the clone is not at the lock commit"
    if not reason and (
        main == top or record.git(top, "status", "--porcelain", "--ignored").strip()
    ):
        reason = "the clone is not clean"
    if not reason and not record.pushed(main, commit):
        reason = "the lock commit is not on origin/main"
    if not reason:
        try:
            snapshot = bundle.load(top, commit, lock_sha256)
        except bundle.BundleError as exc:
            reason = f"the bundle is not the locked one ({exc.args[0]})"
    kept = main / RUN_RECORD
    if not reason and which == "C1" and os.path.lexists(kept):
        reason = f"{RUN_RECORD} is there already"
    command, where, output = EXECUTIONS[which]
    place, temporary = top / where, top / "tmp"
    if not reason and any(made_output(p) is not False for p in (place / output, temporary)):
        reason = "an output or a temporary folder is there already"  # git does not show empty ones
    reason = reason or places_refusal(which, main)
    if not reason:
        try:
            parts = disk_parts(main)
        except OSError as exc:
            reason = f"the disk cannot be measured ({type(exc).__name__})"
        else:
            disk = sum(parts.values())
            if disk > record.PEAK_DISK_CAP:
                reason = f"the disk could reach {disk} bytes, over its cap"
    if reason:
        print(f"refused: {reason}")
        return 3
    paths = {"{R}": main / record.REPO, "{F}": main / record.PDF, "{K}": commit, "{D}": lock_sha256}
    shown = {"{R}": record.REPO, "{F}": record.PDF, "{K}": commit, "{D}": lock_sha256}
    args = [str(paths.get(a, a)) for a in command]
    pins = bundle.strict_json(snapshot.files["pins.json"])
    hashes = snapshot.digests()
    version = record.git(top, "--version").decode().strip()
    temporary.mkdir()
    env, state = record.child_environment(temporary), job.state()
    if which == "C1":
        kept.mkdir(parents=True)
    with open(log, "ab"):  # it can be written to
        pass
    fixed, used = expected(which, snapshot), record.cpu_used(past)
    same = {"id": which, "attempt": 1, "commit": commit, "lock_sha256": lock_sha256}
    record.append(
        log,
        {
            **same,
            "kind": "before",
            "approval": approval,
            "machine_time": record.now(),
            "command": [
                ".venv/Scripts/python.exe",
                "-I",
                "-B",
                *(shown.get(a, a) for a in command),
            ],
            "working_folder": place.relative_to(main).as_posix(),
            "bundle_sha256": hashes,
            "inputs_expected_sha256": fixed,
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
                "cpu_seconds_allowed_here": record.SECONDS,
                "cap_cpu_seconds": record.CPU_HOURS * 3600,
                "cpu_seconds_left": round(record.CPU_HOURS * 3600 - used, 3),
            },
            "disk": {
                "made_of_bytes": parts,
                "sum_bytes": disk,
                "within_bound": disk <= record.PEAK_DISK_BOUND,
                "bound_bytes": record.PEAK_DISK_BOUND,
                "cap_bytes": record.PEAK_DISK_CAP,
            },
            "bounds": {
                "peak_disk_bytes": record.PEAK_DISK_BOUND,
                "seconds": record.SECONDS,
                "folder_bytes": record.FOLDER_BYTES,
                "output_bytes": record.OUTPUT_BYTES,
                "downloads_bytes": 0,
            },
            "author_code_executed": False,
            "manifest_expressions_evaluated": which == "C1",
        },
    )
    started = time.monotonic()
    done = start(args, place, env)
    elapsed, code, interrupted = time.monotonic() - started, done["code"], done["interrupted"]
    made = place / output
    there = made_output(made)
    missing: list[str] = []

    def measure(what: str, how):
        try:
            return how()
        except (OSError, ValueError, KeyError, AttributeError, TypeError) as exc:
            missing.append(f"{what}: {type(exc).__name__}")
            return None

    outputs = measure("the outputs", lambda: record.output_files(made))
    sizes = None if outputs is None else {n: len(data) for n, data in outputs.items()}
    if code == 0 and outputs is not None:
        absent = [n for n in REQUIRED[which] if n not in outputs]
        missing += [f"{n}: not there after exit code 0" for n in absent]
    taken = (
        measure("the execution's own record", lambda: used_by(which, outputs))
        if code == 0
        else None
    )
    given = hashes | fixed
    if taken is not None:
        missing += [f"{n}: its record does not say" for n, x in taken.items() if x is None]
    other = sorted(n for n, x in (taken or {}).items() if x is not None and x != given.get(n))
    scratch = measure("the temporary files", lambda: record.folder_bytes(temporary))
    total = None if None in (sizes, scratch) else sum(sizes.values()) + scratch
    phase = measure("the phase folder", lambda: record.folder_bytes(main / record.PHASE_FOLDER))
    cpu = measure("the CPU time", lambda: round(job.cpu_seconds(), 3))  # last: it counts the rest
    equal = None
    if which == "E4":
        # what C1 needs; for C1 itself the same failures are problems of ``effective.py``
        equal = (outputs or {}).get("inputs.json") == snapshot.files["expected_inputs.json"]
        if missing:
            interrupted = interrupted or f"measuring {missing[0]}"
        if other:
            interrupted = interrupted or "an input used is not the one fixed before the lock"
        if code == 0 and not equal:
            interrupted = interrupted or "inputs.json is not the locked one"
    over = [n for n, size in (sizes or {}).items() if size > record.OUTPUT_BYTES]
    over += ["folder"] if total is not None and total > record.FOLDER_BYTES else []
    over += ["time"] if interrupted == "time" else []
    after = {
        **same,
        "kind": "after",
        "machine_time": record.now(),
        "exit_code": code,
        "interrupted": interrupted,
        "stdout": done["out"].decode("utf-8", "replace").strip()[:500],
        "stderr_bytes": len(done["err"]),
        "stderr_last_line": done["err"]
        .decode("utf-8", "replace")
        .strip()
        .rsplit("\n", 1)[-1][:200],
        "outputs_sha256": None
        if outputs is None
        else {n: record.sha(d) for n, d in outputs.items()},
        "outputs_bytes": sizes,
        "inputs_used_sha256": taken,
        "inputs_not_as_recorded": other,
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
    }
    if which == "E4":
        record.append(log, after | {"equals_locked": equal})
        passed = code == 0 and not interrupted and equal
        print(f"E4: exit code {code}, interrupted {interrupted}, the locked inputs: {equal}")
        return 0 if passed else 1
    after |= {"started": there, "nonce": secrets.token_hex(32)}
    data = (json.dumps(after, sort_keys=True, indent=1, ensure_ascii=False) + "\n").encode("utf-8")
    with open(kept / "after.json", "xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    record.append(log, {"id": "C1", "kind": "after", "record_sha256": record.sha(data)})
    print("C1: recorded")  # and nothing else: the result is under embargo
    return 0


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    names = ["--main", "--approval", "--commit", "--lock-sha256"]
    if len(argv) != 9 or argv[0] not in EXECUTIONS or argv[1::2] != names or not argv[4].isdigit():
        print("usage: execute.py E4|C1 --main MAIN --approval COMMENT --commit K --lock-sha256 D")
        return 2
    return run(argv[0], Path(argv[2]).resolve(), argv[4], argv[6], argv[8])


if __name__ == "__main__":
    sys.exit(main())
