"""The step launcher and the phase caps of v0.5.23 (charter, section 4; lock-spec, section 7).
Standard library only.

    python -I -B budget.py --phase DIR --step NAME --work DIR [--input PATH ...]
                           [--reserve-bytes N] -- COMMAND ...

It runs one step of a run (``fetch.py fetch`` or ``compare/run_c1.py``) as a child process and
measures it from outside, so that an interrupted step still counts. Everything goes to the phase
ledger ``DIR/ledger.jsonl`` (append-only, flushed and synced line by line):

- ``start`` before the child starts, with the reserved bytes;
- ``progress`` every 5 seconds: the step's CPU seconds so far and its disk high-water;
- ``end``: the exit code, CPU seconds, disk high-water, bytes received and whether it was stopped.

Measures:

- **CPU:** on Windows the child is created suspended, put in a Job Object and resumed, so the job's
  accounting covers it and every process it starts (``git cat-file``). Elsewhere, the children's
  times after the wait.
- **Disk:** the bytes under ``DIR`` plus the ``--input`` paths read in place, polled every
  0.5 seconds; the high-water is kept.
- **Bytes received:** ``bytes_received`` of ``WORK/fetch.json``. If that record is missing, the
  reserved bound ``--reserve-bytes`` is counted (the download is capped at the pinned size).

**The stop:**

- **Before a step:** it refuses to start (exit code 3, nothing run) when the totals of the ledger,
  plus the step's reservation, reach 80% of a cap, or, for a ``fetch`` (each execution starts with
  one), when the ledger already holds ``MAX_EXECUTIONS`` fetch attempts.
- **During a step:** on Windows the job is terminated when its CPU or the disk reaches the
  allowance left (``stopped``). The job is created with kill-on-close, so a launcher that is killed
  takes the step with it.
- **A ``start`` with no ``end``** (a launcher killed, a machine restart): counted at its last
  ``progress`` figures plus a bound of two progress intervals on every CPU allowed. Nothing in the
  ledger is ever unknown.
- **Bytes received:** the larger of the recorded figure and the reservation.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

CAPS = {"cpu_seconds": 3600.0, "bytes_received": 200_000_000, "disk_bytes": 1_000_000_000}
STOP_FRACTION = 0.8
MAX_EXECUTIONS = 2
LEDGER = "ledger.jsonl"
POLL = 0.5
PROGRESS_EVERY = 5.0
CREATE_SUSPENDED = 0x00000004
KILL_ON_JOB_CLOSE = 0x00002000


def cpus_allowed() -> int:
    try:
        return len(os.sched_getaffinity(0))
    except AttributeError:
        return os.cpu_count() or 1


def tree_bytes(root: Path) -> int:
    if not root.exists():
        return 0
    if root.is_file():
        return root.stat().st_size
    total = 0
    for dirpath, _dirs, names in os.walk(root):
        for name in names:
            try:
                total += os.lstat(Path(dirpath) / name).st_size
            except OSError:
                pass
    return total


def disk_now(phase: Path, inputs: list[Path]) -> int:
    return tree_bytes(phase) + sum(tree_bytes(p) for p in inputs)


def append(phase: Path, entry: dict) -> None:
    phase.mkdir(parents=True, exist_ok=True)
    with open(phase / LEDGER, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, sort_keys=True) + "\n")
        f.flush()
        os.fsync(f.fileno())


def bound() -> float:
    """The CPU seconds an attempt may have used since its last ledger line."""
    return 2 * PROGRESS_EVERY * cpus_allowed()


def entries(phase: Path) -> list[dict]:
    path = phase / LEDGER
    out = []
    for line in path.read_text(encoding="utf-8").splitlines() if path.is_file() else []:
        try:
            out.append(json.loads(line))
        except ValueError:
            continue  # a line cut by a restart; its attempt is bounded in usage()
    return out


def usage(phase: Path, inputs: list[Path] = ()) -> dict:
    """The phase totals from the ledger; an attempt with no ``end`` is counted at its last
    ``progress`` plus ``bound()``."""
    attempts: dict[str, dict] = {}
    for e in entries(phase):
        a = attempts.setdefault(str(e.get("attempt")), {"cpu": 0.0, "disk": 0, "bytes": 0})
        if e.get("kind") == "start":
            a["bytes"] = int(e.get("reserve_bytes", 0))
            a["cpu"] = bound()
        elif e.get("kind") == "progress":
            a["cpu"] = float(e["cpu_seconds"]) + bound()
            a["disk"] = max(a["disk"], int(e["disk_peak"]))
        elif e.get("kind") == "end":
            a["cpu"] = float(e["cpu_seconds"])
            a["disk"] = max(a["disk"], int(e["disk_peak"]))
            a["bytes"] = int(e["bytes_received"])
            a["ended"] = True
    disk = max([disk_now(phase, list(inputs))] + [a["disk"] for a in attempts.values()])
    return {
        "cpu_seconds": round(sum(a["cpu"] for a in attempts.values()), 3),
        "bytes_received": sum(a["bytes"] for a in attempts.values()),
        "disk_bytes": disk,
    }


def refusal(
    phase: Path, inputs: list[Path] = (), reserve_bytes: int = 0, step: str = ""
) -> str | None:
    """None if a step may start; else the token of the first cap reached (``cap_<name>``)."""
    if step == "fetch":
        fetches = [
            e for e in entries(phase) if e.get("kind") == "start" and e.get("step") == "fetch"
        ]
        if len(fetches) >= MAX_EXECUTIONS:
            return "cap_executions"
    used = usage(phase, inputs)
    used["bytes_received"] += reserve_bytes
    for name, cap in CAPS.items():
        if used[name] >= STOP_FRACTION * cap:
            return "cap_" + name
    return None


class _Job:
    """A Windows Job Object holding the child and every process it starts."""

    def __init__(self):
        import ctypes
        from ctypes import wintypes

        self.ctypes, self.wintypes = ctypes, wintypes
        self.k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        self.k32.CreateJobObjectW.restype = wintypes.HANDLE
        self.handle = self.k32.CreateJobObjectW(None, None)
        if not self.handle:
            raise OSError("CreateJobObjectW")
        c = ctypes

        class Basic(c.Structure):
            _fields_ = [
                ("per_process_user_time", c.c_int64),
                ("per_job_user_time", c.c_int64),
                ("limit_flags", c.c_uint32),
                ("min_working_set", c.c_size_t),
                ("max_working_set", c.c_size_t),
                ("active_process_limit", c.c_uint32),
                ("affinity", c.c_size_t),
                ("priority_class", c.c_uint32),
                ("scheduling_class", c.c_uint32),
            ]

        class Extended(c.Structure):
            _fields_ = [
                ("basic", Basic),
                ("io", c.c_uint64 * 6),
                ("process_memory_limit", c.c_size_t),
                ("job_memory_limit", c.c_size_t),
                ("peak_process_memory", c.c_size_t),
                ("peak_job_memory", c.c_size_t),
            ]

        info = Extended()
        info.basic.limit_flags = KILL_ON_JOB_CLOSE
        if not self.k32.SetInformationJobObject(
            wintypes.HANDLE(self.handle), 9, c.byref(info), c.sizeof(info)
        ):
            raise OSError("SetInformationJobObject")

    def start(self, cmd: list[str]) -> subprocess.Popen:
        proc = subprocess.Popen(cmd, creationflags=CREATE_SUSPENDED)
        h = self.wintypes.HANDLE(int(proc._handle))
        if not self.k32.AssignProcessToJobObject(self.wintypes.HANDLE(self.handle), h):
            proc.kill()
            raise OSError("AssignProcessToJobObject")
        if self.ctypes.WinDLL("ntdll").NtResumeProcess(h) != 0:
            proc.kill()
            raise OSError("NtResumeProcess")
        return proc

    def cpu_seconds(self) -> float:
        c = self.ctypes

        class Info(c.Structure):
            _fields_ = [
                ("user", c.c_int64),
                ("kernel", c.c_int64),
                ("period_user", c.c_int64),
                ("period_kernel", c.c_int64),
                ("faults", c.c_uint32),
                ("total", c.c_uint32),
                ("active", c.c_uint32),
                ("terminated", c.c_uint32),
            ]

        info = Info()
        ok = self.k32.QueryInformationJobObject(
            self.wintypes.HANDLE(self.handle), 1, c.byref(info), c.sizeof(info), None
        )
        if not ok:
            raise OSError("QueryInformationJobObject")
        return (info.user + info.kernel) / 1e7

    def terminate(self) -> None:
        self.k32.TerminateJobObject(self.wintypes.HANDLE(self.handle), 97)


def run_step(phase: Path, step: str, work: Path, inputs: list[Path], reserve: int, cmd) -> int:
    refused = refusal(phase, inputs, reserve, step)
    if refused:
        print(f"{step}: refused, {refused}")
        return 3
    used = usage(phase, inputs)
    cpu_allow = STOP_FRACTION * CAPS["cpu_seconds"] - used["cpu_seconds"]
    disk_allow = STOP_FRACTION * CAPS["disk_bytes"]
    attempt = f"{step}-{time.time_ns()}"
    append(phase, {"kind": "start", "attempt": attempt, "step": step, "reserve_bytes": reserve})
    job = _Job() if os.name == "nt" else None
    before = os.times()
    proc = job.start(cmd) if job else subprocess.Popen(cmd)
    peak, stopped, last = disk_now(phase, inputs), False, time.monotonic()
    while proc.poll() is None:
        time.sleep(POLL)
        peak = max(peak, disk_now(phase, inputs))
        cpu = job.cpu_seconds() if job else 0.0
        if job and (cpu >= cpu_allow or peak >= disk_allow):
            job.terminate()
            stopped = True
        if time.monotonic() - last >= PROGRESS_EVERY:
            append(phase, {"kind": "progress", "attempt": attempt, "cpu_seconds": cpu,
                           "disk_peak": peak})  # fmt: skip
            last = time.monotonic()
    code = proc.wait()
    peak = max(peak, disk_now(phase, inputs))
    if job:
        cpu = job.cpu_seconds()
    else:
        after = os.times()
        cpu = (after.children_user - before.children_user) + (
            after.children_system - before.children_system
        )
    try:
        recorded = int(json.loads((work / "fetch.json").read_text(encoding="utf-8"))
                       ["bytes_received"])  # fmt: skip
    except (OSError, ValueError, KeyError, TypeError):
        recorded = 0
    received = max(recorded, reserve)
    append(
        phase,
        {
            "kind": "end",
            "attempt": attempt,
            "exit_code": code,
            "cpu_seconds": round(cpu, 3),
            "disk_peak": peak,
            "bytes_received": received,
            "stopped": stopped,
        },
    )
    print(f"{step}: exit {code}" + (", stopped at a cap" if stopped else ""))
    return code


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    cut = args.index("--")
    opts: dict[str, list[str]] = {}
    for key, value in zip(args[:cut:2], args[1:cut:2], strict=True):
        opts.setdefault(key, []).append(value)
    return run_step(
        Path(opts["--phase"][0]),
        opts["--step"][0],
        Path(opts["--work"][0]),
        [Path(p) for p in opts.get("--input", [])],
        int(opts.get("--reserve-bytes", ["0"])[0]),
        args[cut + 1 :],
    )


if __name__ == "__main__":
    sys.exit(main())
