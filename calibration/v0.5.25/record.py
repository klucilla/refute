"""Run one named execution once, between a before-entry and an after-entry of the run log.

    python -I -B record.py E1b|E2b|E3b --main MAIN --approval COMMENT

``MAIN`` is the working checkout: it holds the cached inputs and the run log. This file runs from
the bundle of a clean clone of the approved commit, which must be on ``origin/main`` (conditions,
"Named executions"), and is the source of every script. ``COMMENT`` is the number of the
maintainer's approval in #218, for the log. The commands are fixed here, so that an execution cannot
differ from its definition; an execution that has an entry in the log is refused.

E1b, E2b and E3b are the second attempt of E1, E2 and E3. The first attempt's entries stay as they
are, and count for the CPU time used and for nothing else.

It records and measures; it confines nothing. The affinity (CPUs 8 to 31) and the priority
(BelowNormal) are set on this process and inherited. The CPU time is that of the whole process tree,
this recorder included, read from a Windows job object that sets no limit and is made before
anything is read. Windows only.

The before-entry holds the SHA-256 of the bundle and of what the execution reads, the disk bound
with the parts it is made of, and the admission: the CPU time used so far and what is left. A
failure to read an input or to measure an output is an entry too, with ``interrupted`` set: the
execution counts, and no later one may start. What may fail and reads no input comes before the
first reading, and so does opening the log to write. Only a write to it that fails after that, or a
stop from outside, can leave a reading with no entry.

Each execution's own record gives the SHA-256 of the bytes it used. The after-entry holds them
(``inputs_used_sha256``), and an input that is not the one of the before-entry is named and sets
``interrupted`` (conditions, C-36).

What an execution used is ``known``, ``unknown`` or ``interrupted`` (``consumption``). Only a known
use is added up: an absent or null number is never zero, a folder that cannot be read whole has no
size, and a use that is unknown or interrupted stops the next execution (conditions, C-26). A known
use over a declared limit is another thing: it is written down, and stops nothing by itself.

Two things are the operator's to check, and the log shows them: that the clone is at the commit the
approval cites, and that the parts of the disk bound fit it (``within_bound``).
"""

from __future__ import annotations

import ctypes
import hashlib
import json
import math
import os
import platform
import stat
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import inputs  # noqa: E402

PHASE_FOLDER = ".cache/v0525"  # every clone and copy of the phase
FIXED_INPUTS = ".cache/v0522/inputs"
LOG = "docs/validation/v0.5.25/run-log.jsonl"
REPO = ".cache/v0522/inputs/repo"
PDF = ".cache/v0522/inputs/pdf/tyc7188.pdf"
MASK = 0xFFFFFF00
SECONDS = 600
FOLDER_BYTES = 100_000_000
OUTPUT_BYTES = 4 << 20
CPU_HOURS = 0.5
PEAK_DISK_CAP = 2_000_000_000  # OPEN-V0525, item 10
PEAK_DISK_BOUND = 1_000_000_000  # fixed beforehand; its parts are measured before the start

PINS = ["--pins", "pins.json"]
MANIFEST = ["--manifest", "c1_manifest.csv"]
EXECUTIONS = {
    "E1b": (["audit_b/audit_checks.py", *PINS, "--repo", "{R}", *MANIFEST, "--out", "e1"], "e1"),
    "E2b": (["inputs.py", *PINS, "--repo", "{R}", "--pdf", "{F}", *MANIFEST], "inputs.json"),
    "E3b": (
        ["revalidation/page_check.py", *PINS, "--pdf", "{F}", *MANIFEST, "--out", "e3"],
        "e3",
    ),
}
REQUIRED = {  # what each one has written when its exit code is 0; the last is its own record
    "E1b": ["e1/table.csv", "e1/summary.json"],
    "E2b": ["inputs.json"],
    "E3b": ["e3/events.jsonl", "e3/transcription.jsonl", "e3/rows.csv", "e3/summary.json"],
}
USED = {  # the fields of that record, and the before-entry's name of the same input
    "pins_sha256": "pins.json",
    "manifest_sha256": "c1_manifest.csv",
    "tokens_sha256": "revalidation/tokens.csv",
    "script_sha256": f"{REPO} check_paper_numbers.py",
    "pdf_sha256": PDF,
}
FIELDS = {
    "E1b": ["pins_sha256", "manifest_sha256", "tokens_sha256", "script_sha256"],
    "E2b": ["pins_sha256", "manifest_sha256", "pdf_sha256"],
    "E3b": ["pins_sha256", "manifest_sha256", "tokens_sha256", "pdf_sha256"],
}
DISK_PARTS = ("outputs_and_temporary_files", "phase_folder_now", "fixed_inputs")
GIT_ENV = {
    "GIT_NO_LAZY_FETCH": "1",
    "GIT_CONFIG_COUNT": "1",
    "GIT_CONFIG_KEY_0": "protocol.allow",
    "GIT_CONFIG_VALUE_0": "never",
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_OPTIONAL_LOCKS": "0",
}


def now() -> str:
    return datetime.now(UTC).isoformat(timespec="milliseconds")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git(folder: Path, *args: str) -> bytes:
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")} | GIT_ENV
    return subprocess.run(
        ["git", "-C", str(folder), *args], check=True, capture_output=True, env=env
    ).stdout


def entries(log: Path) -> list[dict]:
    return [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines() if x]


def append(log: Path, entry: dict) -> None:
    line = json.dumps(entry, sort_keys=True, ensure_ascii=False) + "\n"
    with open(log, "ab") as f:
        f.write(line.encode("utf-8"))
        f.flush()
        os.fsync(f.fileno())


def refusal(which: str, past: list[dict]) -> str | None:
    """Why the execution may not start, from the log alone; ``None`` if it may."""
    mine = [e for e in past if e.get("id") == which]
    if mine:
        return f"{which} is in the log already; a second attempt needs its own approval"
    for name, state in consumption(past).items():
        if state != "known":
            return f"what {name} used is {state}; that is a stop (C-26), not zero"
    done = {e["id"]: e for e in past if e.get("kind") == "after"}
    order = list(EXECUTIONS)
    for earlier in order[: order.index(which)]:
        entry = done.get(earlier, {})
        if entry.get("exit_code") != 0 or entry.get("interrupted"):
            return f"{earlier} has not completed with exit code 0"
    if cpu_used(past) + SECONDS > CPU_HOURS * 3600:
        return "the remaining CPU-h do not cover it"
    return None


def measured(value) -> bool:
    """A number that a measurement can give: finite, not negative, and not a truth value."""
    number = isinstance(value, (int, float)) and not isinstance(value, bool)
    return number and math.isfinite(value) and value >= 0


def consumption(past: list[dict]) -> dict[str, str]:
    """What the log establishes about the use of each execution in it, the first attempt's included:
    ``known``, ``unknown`` (a number or an output is missing, or the entries are not one pair) or
    ``interrupted`` (it has no after-entry, or ``interrupted`` says why it does not count)."""
    pairs: dict[str, list[dict]] = {}
    for entry in past:
        if entry.get("kind") in ("before", "after"):
            pairs.setdefault(str(entry.get("id")), []).append(entry)
    return {name: state_of(name, mine) for name, mine in pairs.items()}


def state_of(which: str, mine: list[dict]) -> str:
    kinds = [e["kind"] for e in mine]
    if kinds == ["before"]:
        return "interrupted"
    if kinds != ["before", "after"]:
        return "unknown"
    after = mine[1]
    numbers = [after.get("process_tree_cpu_seconds"), after.get("folder_bytes")]
    if which in EXECUTIONS:  # the first attempt's recorder did not measure these
        parts = (mine[0].get("disk") or {}).get("made_of_bytes") or {}
        numbers += [parts.get(name) for name in DISK_PARTS]
        numbers.append((after.get("disk") or {}).get("phase_folder_bytes"))
    if after.get("not_measured") or not all(map(measured, numbers)):
        return "unknown"
    return "interrupted" if any(e.get("interrupted") for e in mine) else "known"


def cpu_used(past: list[dict]) -> float | None:
    """The CPU seconds of every execution in the log, the first attempt's included; ``None`` if one
    of them is not a measurement."""
    used = [e.get("process_tree_cpu_seconds") for e in past if e.get("kind") == "after"]
    return sum(used) if all(map(measured, used)) else None


def folder_bytes(path: Path) -> int:
    return sum(files_under(path).values())


def read_inputs(which: str, main: Path, files: dict[str, bytes], pins: dict, out: dict) -> None:
    """Into ``out``, as each one is read: the SHA-256 of the author's script, of the preprint and,
    for E2b, of ``SHA256SUMS`` and the files the manifest's expressions name. ``None``: not in the
    commit, which is E2b's to say."""
    names = [pins["check_script"]["path"]]
    if which == "E2b":
        names += ["SHA256SUMS", *inputs.c1_files(files["c1_manifest.csv"])]
    for name in sorted(set(names)):
        commit = pins["author_commit"]
        there = git(main / REPO, "ls-tree", "-z", "--full-tree", commit, "--", name)
        blob = git(main / REPO, "cat-file", "blob", f"{commit}:{name}") if there else None
        out[f"{REPO} {name}"] = None if blob is None else sha(blob)
    out[PDF] = sha((main / PDF).read_bytes())


class Job:
    """A job object with no limit: it only counts the CPU time of this process and its children."""

    def __init__(self):
        self.k = ctypes.WinDLL("kernel32", use_last_error=True)
        for name, result, args in (
            ("CreateJobObjectW", ctypes.c_void_p, [ctypes.c_void_p, ctypes.c_wchar_p]),
            ("GetCurrentProcess", ctypes.c_void_p, []),
            ("AssignProcessToJobObject", ctypes.c_int, [ctypes.c_void_p, ctypes.c_void_p]),
            ("SetProcessAffinityMask", ctypes.c_int, [ctypes.c_void_p, ctypes.c_size_t]),
            ("SetPriorityClass", ctypes.c_int, [ctypes.c_void_p, ctypes.c_uint32]),
            ("GetPriorityClass", ctypes.c_uint32, [ctypes.c_void_p]),
        ):
            f = getattr(self.k, name)
            f.restype, f.argtypes = result, args
        me = self.k.GetCurrentProcess()
        self.handle = self.k.CreateJobObjectW(None, None)
        if not self.handle or not self.k.AssignProcessToJobObject(self.handle, me):
            raise OSError("job object")
        if not self.k.SetProcessAffinityMask(me, MASK) or not self.k.SetPriorityClass(me, 0x4000):
            raise OSError("affinity or priority")

    def state(self) -> dict:
        own, system = ctypes.c_size_t(), ctypes.c_size_t()
        self.k.GetProcessAffinityMask(
            ctypes.c_void_p(self.k.GetCurrentProcess()), ctypes.byref(own), ctypes.byref(system)
        )
        priority = self.k.GetPriorityClass(self.k.GetCurrentProcess())
        return {
            "affinity_mask": hex(own.value),
            "priority": {0x4000: "BelowNormal"}.get(priority, hex(priority)),
        }

    def cpu_seconds(self) -> float:
        info = (ctypes.c_int64 * 6)()  # JOBOBJECT_BASIC_ACCOUNTING_INFORMATION, 48 bytes
        ok = self.k.QueryInformationJobObject(
            ctypes.c_void_p(self.handle), 1, ctypes.byref(info), ctypes.sizeof(info), None
        )
        if not ok:
            raise OSError("job accounting")
        return (info[0] + info[1]) / 1e7


def child_environment(folder: Path) -> dict[str, str]:
    keep = {"SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "PATH", "COMSPEC", "PATHEXT"}
    env = {k: v for k, v in os.environ.items() if k.upper() in keep}
    return env | {"TEMP": str(folder), "TMP": str(folder)}


def files_under(path: Path) -> dict[str, int]:
    """Every file of ``path`` and its size. What cannot be listed or read is an error, never an
    absence (``Path.rglob`` passes over it in silence), and so is a ``path`` that is not there. A
    link counts as itself: what it points to is elsewhere."""
    status = os.lstat(path)
    junction = getattr(status, "st_reparse_tag", 0) == 0xA0000003  # IO_REPARSE_TAG_MOUNT_POINT
    if junction or not stat.S_ISDIR(status.st_mode):
        return {path.name: status.st_size}
    with os.scandir(path) as listed:
        names = sorted(entry.name for entry in listed)
    return {
        f"{path.name}/{rel}": size
        for name in names
        for rel, size in files_under(path / name).items()
    }


def output_files(made: Path) -> dict[str, bytes]:
    """The files of the execution's output, read once; none if it made no output."""
    try:
        os.lstat(made)
    except FileNotFoundError:
        return {}
    return {name: (made.parent / name).read_bytes() for name in files_under(made)}


def inputs_used(which: str, outputs: dict[str, bytes]) -> dict[str, str | None]:
    """From the execution's own record, the SHA-256 of each input it used, by the name that the
    input has in the before-entry. ``None``: the record does not say."""
    record = json.loads(outputs.get(REQUIRED[which][-1], b"{}"))
    used = {USED[field]: record.get(field) for field in FIELDS[which]}
    return used | {f"{REPO} {name}": x for name, x in (record.get("c1_inputs") or {}).items()}


def run(which: str, main: Path, approval: str, bundle: Path = HERE) -> int:
    earlier, began = time.process_time(), time.monotonic()  # the job object counts this too
    job = Job()
    log = main / LOG
    past = entries(log)
    reason = refusal(which, past)
    command, output = EXECUTIONS[which]
    top = Path(git(bundle, "rev-parse", "--show-toplevel").decode().strip())
    commit = git(bundle, "rev-parse", "HEAD").decode().strip()
    if not reason and (main == top or git(top, "status", "--porcelain", "--ignored").strip()):
        reason = "the clone is not clean"
    if not reason and not pushed(main, commit):
        reason = "the clone's commit is not on origin/main"
    if reason:
        print(f"refused: {reason}")
        return 3
    paths = {"{R}": main / REPO, "{F}": main / PDF}
    args = [str(paths.get(a, a)) for a in command]
    shown = [{"{R}": REPO, "{F}": PDF}.get(a, a) for a in command]
    tracked = git(bundle, "ls-files", "-z", ".").decode().split("\0")
    files = {name: (bundle / name).read_bytes() for name in sorted(filter(None, tracked))}
    hashes = {name: sha(data) for name, data in files.items()}
    pins = json.loads(files["pins.json"])
    author, where = pins["author_commit"], top.relative_to(main).as_posix()
    version = git(top, "--version").decode().strip()
    folder = bundle / "tmp"
    folder.mkdir()
    env, state = child_environment(folder), job.state()
    with open(log, "ab"):  # it can be written to
        pass
    interrupted, read = None, {}  # from here on, a failure is in the log
    parts: dict[str, int | None] = {"outputs_and_temporary_files": FOLDER_BYTES}
    for part, place in (("phase_folder_now", PHASE_FOLDER), ("fixed_inputs", FIXED_INPUTS)):
        try:
            parts[part] = folder_bytes(main / place)  # the first holds this clone and its history
        except OSError as exc:
            parts[part] = None
            interrupted = interrupted or f"measuring the disk: {type(exc).__name__}"
    disk = None if None in parts.values() else sum(parts.values())
    try:
        read_inputs(which, main, files, pins, read)
    except Exception as exc:
        interrupted = interrupted or f"reading the inputs: {type(exc).__name__}"
    used = cpu_used(past)  # known: ``refusal`` stops at anything else
    before = {
        "id": which,
        "kind": "before",
        "attempt": 2,
        "approval": approval,
        "machine_time": now(),
        "commit": commit,
        "command": [".venv/Scripts/python.exe", "-I", "-B", *shown],
        "arguments": args,
        "working_folder": f"{where}/calibration/v0.5.25",
        "bundle_sha256": hashes,
        "inputs_sha256": read,
        "interrupted": interrupted,
        "author_commit": author,
        "python": platform.python_version(),
        "git": version,
        "environment_names": sorted(env),
        "measured_by": "a job object with no limit, the recorder included",
        **state,
        "admission": {
            "earlier_executions": consumption(past),
            "cpu_seconds_used": round(used, 3),
            "cpu_seconds_allowed_here": SECONDS,  # one process at a time, for at most this time
            "cap_cpu_seconds": CPU_HOURS * 3600,
            "cpu_seconds_left": round(CPU_HOURS * 3600 - used, 3),
        },
        "disk": {
            "made_of_bytes": parts,
            "sum_bytes": disk,
            "within_bound": None if disk is None else disk <= PEAK_DISK_BOUND,
            "bound_bytes": PEAK_DISK_BOUND,
            "cap_bytes": PEAK_DISK_CAP,
        },
        "bounds": {
            "peak_disk_bytes": PEAK_DISK_BOUND,
            "seconds": SECONDS,
            "folder_bytes": FOLDER_BYTES,
            "output_bytes": OUTPUT_BYTES,
            "downloads_bytes": 0,
        },
        "author_code_executed": False,
        "manifest_expressions_evaluated": False,
    }
    append(log, before)
    started, code, out, err = time.monotonic(), None, b"", b""
    try:
        if interrupted:
            raise InterruptedError
        with subprocess.Popen(
            [sys.executable, "-I", "-B", *args],
            cwd=bundle,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        ) as child:
            try:
                out, err = child.communicate(timeout=SECONDS)
            except subprocess.TimeoutExpired:
                child.kill()  # this session's own child, by its handle
                out, err = child.communicate()
                interrupted = "time"
        code = child.returncode
    except InterruptedError:
        pass  # nothing was started: the inputs could not be read, or the disk not measured
    except OSError as exc:
        interrupted = type(exc).__name__
    elapsed = time.monotonic() - started
    missing: list[str] = []

    def measure(what: str, how):
        """What ``how`` gives, or ``None`` with the reason in ``not_measured``: never a part."""
        try:
            return how()
        except (OSError, ValueError, AttributeError) as exc:  # or a record of another shape
            missing.append(f"{what}: {type(exc).__name__}")
            return None

    made = bundle / output
    outputs = measure("the outputs", lambda: output_files(made))
    sizes = None if outputs is None else {n: len(data) for n, data in outputs.items()}
    hashed = None if outputs is None else {n: sha(data) for n, data in outputs.items()}
    absent = [n for n in REQUIRED[which] if outputs is not None and n not in outputs]
    if code == 0:
        missing += [f"{n}: not there after exit code 0" for n in absent]
    used = measure("the execution's own record", lambda: inputs_used(which, outputs or {}))
    given = hashes | read
    other = [n for n, x in (used or {}).items() if x is not None and x != given.get(n)]
    if code == 0 and outputs is not None:
        missing += [f"{n}: its record does not say" for n, x in (used or {}).items() if x is None]
    temporary = measure("the temporary files", lambda: folder_bytes(folder))
    total = None if None in (sizes, temporary) else sum(sizes.values()) + temporary
    phase = measure("the phase folder", lambda: folder_bytes(main / PHASE_FOLDER))
    cpu = measure("the CPU time", lambda: round(job.cpu_seconds(), 3))  # last: it counts the rest
    if missing:
        interrupted = interrupted or f"measuring {missing[0]}"
    if other:
        interrupted = interrupted or "an input used is not the one recorded before the start"
    over = [n for n, size in (sizes or {}).items() if size > OUTPUT_BYTES]
    over += ["folder"] if total is not None and total > FOLDER_BYTES else []
    over += ["time"] if interrupted == "time" else []
    after = {
        "id": which,
        "kind": "after",
        "attempt": 2,
        "machine_time": now(),
        "commit": commit,
        "exit_code": code,
        "interrupted": interrupted,
        "stdout": out.decode("utf-8", "replace").strip()[:500],
        "stderr_bytes": len(err),
        "stderr_last_line": err.decode("utf-8", "replace").strip().rsplit("\n", 1)[-1][:200],
        "outputs_sha256": hashed,
        "outputs_bytes": sizes,
        "inputs_used_sha256": used,
        "inputs_not_as_recorded": sorted(other),
        "folder_bytes": total,
        "over_a_declared_limit": over,  # of what was measured; the rest is in not_measured
        "not_measured": missing,
        "wall_seconds": round(elapsed, 3),
        "wall_seconds_with_the_recorder": round(time.monotonic() - began, 3),
        "process_tree_cpu_seconds": cpu,
        "cpu_seconds_before_the_job_object": round(earlier, 3),
        "disk": {"phase_folder_bytes": phase},
        "downloads_bytes": 0,
        **job.state(),
    }
    after["consumption"] = state_of(which, [before, after])
    append(log, after)
    print(f"{which}: exit code {code}, interrupted {interrupted}")
    return 0 if code == 0 and not interrupted else 1


def pushed(main: Path, commit: str) -> bool:
    """The commit is ``origin/main`` or one of its ancestors: a later commit, of a record or of the
    approval itself, does not change the tools that were approved."""
    try:
        git(main, "merge-base", "--is-ancestor", commit, "origin/main")
    except subprocess.CalledProcessError:
        return False
    return True


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    known = len(argv) == 5 and argv[0] in EXECUTIONS and argv[4].isdigit()
    if not known or (argv[1], argv[3]) != ("--main", "--approval"):
        print("usage: record.py E1b|E2b|E3b --main MAIN --approval COMMENT")
        return 2
    return run(argv[0], Path(argv[2]).resolve(), argv[4])


if __name__ == "__main__":
    sys.exit(main())
