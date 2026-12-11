"""The launcher of v0.5.24 (charter, section 4; lock-spec, section 7). Standard library only.

    python -I -B launch.py --step STEP --id ID --question TEXT [--input PATH ...]
                           [--copy NAME=DEST ...] [--prior ID] -- [entry arguments ...]
    python -I -B launch.py --close ID --drive DIR     (a run: its effective outcome, Drive copy)
    python -I -B launch.py --recover ID               (an execution whose launcher was lost)

Every scientific execution of the phase starts here and nowhere else. ``STEP`` names one of the
tool's entry points (``ENTRY_POINTS``); the launcher runs it as exactly
``<repo>\\.venv\\Scripts\\python.exe -I -B <entry> <entry arguments>`` (R3-8), in the fresh folder
``.cache/v0524/ID/``, inside a named Windows Job Object that the operating system enforces:
``KILL_ON_JOB_CLOSE`` (no breakaway flag), ``JOB_TIME`` (user-mode time), ``JOB_MEMORY`` and
``AFFINITY`` (one CPU, so the job's user plus kernel time is at most its wall time).

**Time** (lock-spec, section 7, B1). Each step *reserves* its full time against the CPU cap before
the start (300 s for a check, 900 s for a run). Within it, three cutoffs end the job: the
launcher's wall-clock kill and the system's user-time limit at the reservation minus
``KILL_MARGIN_S`` (60 s), and a **guard**, a second process started before the job with its own
handle to it, at the reservation minus ``TERMINATION_S`` (30 s), whatever the launcher does. The
guard also ends the job at once if the launcher's process ends. So the job's wall time, and with it
its CPU time, is at most the reservation: the guard's deadline plus ``TERMINATION_S`` for the
termination.

**Disk** (B2; DECIDE-V0524-R1, item 1 (a)). Each execution reserves ``DISK_RESERVE`` bytes and is
counted at the largest of that reservation, its bytes on disk (its folder, the copies, its records)
and the bytes the job wrote as the operating system counts them (temporary files included). Any
excess is a stop. The entry points write only named files of bounded size (a static test). The
launcher refuses a copy larger than what is left of the reservation or than the free space of its
destination, before writing it, and never overwrites a file.

**One at a time** (B3). An exclusive lock on ``.cache/v0524/launcher.lock``, held by the operating
system for the life of the process, covers a start from the reading of the log to its last write,
a run's close and a recovery. A run's reservation is held until ``--close`` has written its
effective outcome and its Drive copy with a checked manifest.

Before a start, the launcher refuses (exit code 3, nothing run, nothing appended): another launcher
active; a run log that is not whole (a torn or invalid line is kept byte for byte, R3-4); an
execution not yet counted, or a run not yet closed; a cap that the step's reservation would pass;
an entry-point path, or a repository's object store, that is not local, or a repository with an
alternates file, a ``commondir`` or a ``.git`` that is not a folder (R3-7, B4); less free space on
the project's drive than ``DISK_RESERVE``; an execution folder that already exists; a second run
without ``--prior`` naming the first, closed and eligible for the rerun (B7). The child's
environment has no inherited ``GIT_*`` variable, ``TEMP``/``TMP`` in its folder, every proxy
variable on a closed local port, and git with ``protocol.allow=never`` and ``GIT_NO_LAZY_FETCH=1``.

**Causes** (B7), each from evidence the launcher holds: ``exited`` (the job ended by itself);
``wall_limit`` (the launcher ended it, and its process's exit code is the launcher's);
``guard_limit`` (the guard reports that it ended it, with its exit code); ``os_time_limit`` (exit
code ``ERROR_NOT_ENOUGH_QUOTA`` with the user time at the limit); ``disk_full`` (a non-zero exit,
the drive below ``FREE_FLOOR`` and the job's last error line ``No space left on device``);
``start_failed`` (the process was never resumed: nothing ran); ``not_gone`` (a stop). ``started``
records whether the process was resumed (``started.json``, written once it was).
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import threading
import time
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUNDLE = Path(__file__).resolve().parent
PHASE = ROOT / ".cache" / "v0524"
RUN_LOG = ROOT / "docs" / "validation" / "v0.5.24" / "run-log.jsonl"
PYTHON = ROOT / ".venv" / "Scripts" / "python.exe"

# step -> (entry point relative to the bundle, kind, reserved seconds)
ENTRY_POINTS = {
    "inputs-check": ("inputs.py", "check", 300),
    "revalidation": ("revalidation/revalidate.py", "check", 300),
    "run": ("compare/run_c1.py", "run", 900),
}
KILL_MARGIN_S = 60  # the launcher's kill and the system's user-time limit, before the reservation
TERMINATION_S = 30  # the guard's deadline is this much before the reservation
RECORDS_BOUND = 64 * 1024  # the launcher's log lines for one execution
BEFORE_BOUND = 32 * 1024  # a before-entry's line, checked before it is appended (R2-B3)
AFTER_BOUND = RECORDS_BOUND - BEFORE_BOUND - 1024  # an after-entry; 1 KiB for the closed line
STREAM_CAP = 1 << 20  # each of the job's two output streams is kept to this many bytes (R2-B2)
READY_S = 60  # the guard resumes the job only within this time of being ready (R2-B1)
CAPS = {"check": 6, "run": 2, "cpu_seconds": 3600, "disk_bytes": 10**9}
DISK_RESERVE = 50 * 10**6
MEMORY_LIMIT = 1 << 30
CPU = 8
CLOSED_PROXY = "http://127.0.0.1:9"
POLL = 0.1
FREE_FLOOR = 1 << 20  # below this many free bytes after a failed job, disk_full may be the cause
LOCK_FILE = BUNDLE / "claim.lock.json"  # a run starts only with the claim locked (R2-B7)
PATH_OPTIONS = frozenset({"--pins", "--repo", "--pdf", "--manifest", "--config", "--fixed"})
HEX_OPTIONS = frozenset({"--pages-sha256"})
HEX64 = re.compile(r"[0-9a-f]{64}")
NO_SPACE = re.compile(r"(No space left on device|There is not enough space on the disk)")

LAUNCHER_CODE = 97  # the exit code TerminateJobObject gives when the launcher ends a job
GUARD_CODE = 98  # ... when the guard ends it
# the system's end of a job at its time limit: ERROR_NOT_ENOUGH_QUOTA as documented, and
# STATUS_QUOTA_EXCEEDED (0xC0000044) as observed on this machine (block IF)
OS_LIMIT_CODES = frozenset({1816, 0xC0000044})

KILL_ON_JOB_CLOSE = 0x2000
LIMIT_JOB_TIME = 0x4
LIMIT_JOB_MEMORY = 0x200
LIMIT_AFFINITY = 0x10
CREATE_SUSPENDED = 0x4
BELOW_NORMAL = 0x4000
DRIVE_FIXED = 3
FILE_ATTRIBUTE_REPARSE_POINT = 0x400
PROCESS_SUSPEND_RESUME = 0x800
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
ERROR_ALREADY_EXISTS = 183
ERROR_FILE_NOT_FOUND = 2
JOB_QUERY_TERMINATE = 0x4 | 0x8
SYNCHRONIZE = 0x100000
WAIT_TIMEOUT = 0x102


class RefusedError(Exception):
    """A start refused before anything runs. ``args[0]`` is a fixed token."""


# ------------------------------------------------------------------ one launcher at a time (B3)


class PhaseLock:
    """An exclusive lock on ``phase/launcher.lock``, released when the process ends."""

    def __init__(self, phase: Path):
        phase.mkdir(parents=True, exist_ok=True)
        self.file = open(phase / "launcher.lock", "ab")  # noqa: SIM115 (held for the lock's life)
        self.fd = self.file.fileno()
        try:
            if os.name == "nt":
                import msvcrt

                msvcrt.locking(self.fd, msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            self.file.close()
            raise RefusedError("launcher_busy") from None

    def release(self) -> None:
        self.file.close()


# ------------------------------------------------------------------ the run log


def read_log(log: Path) -> list[dict]:
    """The run log's entries, only if the file is whole: every line a JSON object and the last
    line ended. A torn or invalid log refuses every start and is never written to."""
    if not log.exists():
        return []
    data = log.read_bytes()
    if data and not data.endswith(b"\n"):
        raise RefusedError("run_log_torn")
    entries = []
    for line in data.split(b"\n")[:-1]:
        try:
            entry = json.loads(line)
        except ValueError:
            raise RefusedError("run_log_invalid") from None
        if not isinstance(entry, dict):
            raise RefusedError("run_log_invalid")
        entries.append(entry)
    return entries


def log_line(entry: dict) -> bytes:
    return (json.dumps(entry, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")


def append(log: Path, entry: dict) -> bytes:
    line = log_line(entry)
    with open(log, "ab") as f:
        f.write(line)
        f.flush()
        os.fsync(f.fileno())
    return line


def entry_line(log: Path, kind: str, exec_id: str) -> bytes:
    """The exact bytes of an entry's line in the log (the public link of a rerun, B7)."""
    for line in log.read_bytes().split(b"\n")[:-1]:
        entry = json.loads(line)
        if entry.get("kind") == kind and entry.get("id") == exec_id:
            return line + b"\n"
    raise RefusedError("prior_not_found")


def rel(text: str) -> str:
    """A path inside the project, written relative to it (no machine-specific prefix)."""
    try:
        return Path(text).resolve().relative_to(ROOT).as_posix()
    except (ValueError, OSError):
        return text


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_new(path: Path, data: bytes) -> None:
    """Writes a new file whole (a partial name, then a rename); never replaces an existing file."""
    if path.exists():
        raise FileExistsError(str(path))
    part = path.with_name(path.name + ".partial")
    if part.exists():  # left by a writer that is gone: only one launcher runs at a time
        part.unlink()
    with open(part, "xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.rename(part, path)


def sealed_record(phase: Path, exec_id: str, name: str, digest: str | None) -> dict:
    """A sealed record, read back and checked against the hash in the public log."""
    path = phase / "sealed" / exec_id / name
    if not path.is_file() or sha256(path) != digest:
        raise RefusedError("sealed_record_mismatch")
    return json.loads(path.read_text(encoding="utf-8"))


def usage(entries: list[dict], phase: Path) -> dict:
    """What the log has used: executions by kind, and the CPU seconds and disk bytes counted, each
    execution at no less than its reservation (B1, B2)."""
    used = {"check": 0, "run": 0, "cpu_seconds": 0.0, "disk_bytes": 0}
    afters = {e["id"]: e for e in entries if e.get("kind") == "after"}
    closed = {e["id"]: e for e in entries if e.get("kind") == "closed"}
    for e in entries:
        if e.get("kind") != "before":
            continue
        used[e["step_kind"]] += 1
        after = afters.get(e["id"])
        if after is None:
            raise RefusedError("previous_not_counted")
        if "sealed_sha256" in after:
            after = sealed_record(phase, e["id"], "after.json", after["sealed_sha256"])
        if after.get("stop"):
            raise RefusedError("stop_recorded")
        disk = max(int(e["reserve_bytes"]), int(after["folder_bytes"]))
        disk = max(disk, int(after.get("job_write_bytes") or 0))
        if e["step_kind"] == "run":  # every run, a failed start included, is closed
            if e["id"] not in closed:
                raise RefusedError("previous_not_closed")
            close = sealed_record(phase, e["id"], "close.json", closed[e["id"]]["sealed_sha256"])
            if close.get("stop"):
                raise RefusedError("stop_recorded")
            disk = max(disk, int(close["bytes"]))
        cpu = float(after["job_user_s"] or 0) + float(after["job_kernel_s"] or 0)
        used["cpu_seconds"] += max(float(e["limit_s"]), float(after["counted_wall_s"]), cpu)
        used["disk_bytes"] += disk
    return used


# ------------------------------------------------------------------ local paths (R3-7, B4)


def _is_reparse(st: os.stat_result) -> bool:
    return stat.S_ISLNK(st.st_mode) or bool(
        getattr(st, "st_file_attributes", 0) & FILE_ATTRIBUTE_REPARSE_POINT
    )


def has_reparse_point(path: Path) -> bool:
    """True if a folder on the way to ``path``, or the path itself, is a symbolic link, a junction
    or a mount point. Checked with ``lstat`` from the root down, so nothing beyond such a point is
    ever probed."""
    probe = Path(path.parts[0])
    for part in path.parts[1:]:
        probe = probe / part
        try:
            st = os.lstat(probe)
        except FileNotFoundError:
            return False
        if _is_reparse(st):
            return True
    return False


def is_local(path: Path) -> bool:
    """R3-7, R2-B6: an absolute path on a local fixed drive with no reparse point on the way. A UNC
    or device path is refused from its text, and the drive's type is read from its letter, before
    any probe of the path itself."""
    text = str(path)
    if text.startswith(("\\\\", "//")) or not path.is_absolute() or ".." in path.parts:
        return False
    if os.name == "nt":
        import ctypes

        if ctypes.windll.kernel32.GetDriveTypeW(ctypes.c_wchar_p(path.anchor)) != DRIVE_FIXED:
            return False
    return not has_reparse_point(path)


def reparse_under(folder: Path) -> bool:
    """True if anything under ``folder`` is a reparse point (checked before it is entered)."""
    for dirpath, dirs, names in os.walk(folder):
        for name in [*dirs, *names]:
            if _is_reparse(os.lstat(Path(dirpath) / name)):
                return True
    return False


def check_repo(repo: Path) -> None:
    """B4, R2-B6: a repository's object store is its own folder, on a local drive: ``.git`` a folder
    (never a file pointing elsewhere), no ``commondir``, no alternates of any kind, and nothing
    under ``objects/`` (``pack/`` and ``info/`` included) a link, junction or mount point to
    elsewhere."""
    if not is_local(repo):
        raise RefusedError("input_not_local")
    if (repo / ".git").exists() and not (repo / ".git").is_dir():
        raise RefusedError("repo_gitfile")
    git_dir = repo / ".git" if (repo / ".git").is_dir() else repo
    objects = git_dir / "objects"
    if not is_local(objects) or not objects.is_dir() or reparse_under(objects):
        raise RefusedError("object_path_not_local")
    if (git_dir / "commondir").exists():
        raise RefusedError("repo_commondir")
    for name in ("alternates", "http-alternates"):
        if (objects / "info" / name).exists():
            raise RefusedError("repo_alternates")


def is_repo(path: Path) -> bool:
    return path.is_dir() and ((path / ".git").exists() or (path / "objects").is_dir())


def check_inputs(paths: list[Path], repos: list[Path] = ()) -> None:
    """Every input local; every repository among them (named by ``--repo`` or given as an input
    folder) self-contained (B4)."""
    for path in [*paths, *repos]:
        if not is_local(path):
            raise RefusedError("input_not_local")
    for repo in [*repos, *(p for p in paths if is_repo(p))]:
        check_repo(repo)


def entry_paths(entry_args: list[str]) -> tuple[list[Path], list[Path]] | None:
    """B4: the paths the entry point will use, derived from its own arguments (every value an
    absolute path that exists, or a 64-digit hexadecimal digest); ``None`` if any is not."""
    if len(entry_args) % 2:
        return None
    paths, repos = [], []
    for opt, value in zip(entry_args[::2], entry_args[1::2], strict=True):
        if opt in HEX_OPTIONS:
            if not HEX64.fullmatch(value):
                return None
        elif opt in PATH_OPTIONS:
            path = Path(value)
            # R2-B6: refused from its text or its drive before any probe of the path
            if not is_local(path) or not path.exists():
                return None
            (repos if opt == "--repo" else paths).append(path)
        else:
            return None
    return paths, repos


# ------------------------------------------------------------------ the job


def command(step: str, entry_args: list[str]) -> list[str]:
    """The exact inner command (R3-8)."""
    entry = ENTRY_POINTS[step][0]
    return [str(PYTHON), "-I", "-B", str(BUNDLE / entry), *entry_args]


def clean_env() -> dict:
    """The launcher's environment without any inherited ``GIT_*`` variable (B4)."""
    return {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}


GIT_ENV = {
    "GIT_NO_LAZY_FETCH": "1",
    "GIT_TERMINAL_PROMPT": "0",
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_COUNT": "1",
    "GIT_CONFIG_KEY_0": "protocol.allow",
    "GIT_CONFIG_VALUE_0": "never",
}


def child_env(folder: Path) -> dict:
    tmp = folder / "tmp"
    env = clean_env()
    for key in list(env):
        if key.lower().endswith("_proxy"):
            del env[key]
    env.update(
        {
            "TEMP": str(tmp),
            "TMP": str(tmp),
            "HTTP_PROXY": CLOSED_PROXY,
            "HTTPS_PROXY": CLOSED_PROXY,
            "ALL_PROXY": CLOSED_PROXY,
            "NO_PROXY": "",
            **GIT_ENV,
        }
    )
    return env


def job_name(phase: Path, exec_id: str) -> str:
    tag = hashlib.sha256(str(phase.resolve()).encode("utf-8")).hexdigest()[:16]
    return f"Local\\refute-v0524-{tag}-{exec_id}"


def _kernel32():
    import ctypes
    from ctypes import wintypes

    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateJobObjectW.restype = wintypes.HANDLE
    k32.OpenJobObjectW.restype = wintypes.HANDLE
    k32.OpenProcess.restype = wintypes.HANDLE
    return ctypes, wintypes, k32


def _structures(c):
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
            ("io_reserved", c.c_uint64 * 6),
            ("process_memory_limit", c.c_size_t),
            ("job_memory_limit", c.c_size_t),
            ("peak_process_memory", c.c_size_t),
            ("peak_job_memory", c.c_size_t),
        ]

    class Accounting(c.Structure):  # JOBOBJECT_BASIC_AND_IO_ACCOUNTING_INFORMATION
        _fields_ = [
            ("user", c.c_int64),
            ("kernel", c.c_int64),
            ("period_user", c.c_int64),
            ("period_kernel", c.c_int64),
            ("faults", c.c_uint32),
            ("total", c.c_uint32),
            ("active", c.c_uint32),
            ("terminated", c.c_uint32),
            ("io", c.c_uint64 * 6),  # IO_COUNTERS; [4] is WriteTransferCount
        ]

    return Extended, Accounting


def accounting_of(handle) -> dict:
    c, w, k32 = _kernel32()
    extended, accounting = _structures(c)
    info, ext = accounting(), extended()
    if not k32.QueryInformationJobObject(w.HANDLE(handle), 8, c.byref(info), c.sizeof(info), None):
        raise OSError("QueryInformationJobObject")
    if not k32.QueryInformationJobObject(w.HANDLE(handle), 9, c.byref(ext), c.sizeof(ext), None):
        raise OSError("QueryInformationJobObject")
    return {
        "user_s": info.user / 1e7,
        "kernel_s": info.kernel / 1e7,
        "active": info.active,
        "total_processes": info.total,
        "peak_job_memory": ext.peak_job_memory,
        "write_bytes": int(info.io[4]),
    }


class Job:
    """A named Windows Job Object with the limits of the module's docstring."""

    def __init__(self, name: str, limit_s: float, memory: int = MEMORY_LIMIT, cpu: int = CPU):
        self.c, self.w, self.k32 = _kernel32()
        c = self.c
        self.handle = self.k32.CreateJobObjectW(None, name)
        if not self.handle:
            raise OSError("CreateJobObjectW")
        if c.get_last_error() == ERROR_ALREADY_EXISTS:
            self.k32.CloseHandle(self.w.HANDLE(self.handle))
            raise OSError("job_exists")
        extended, _ = _structures(c)
        info = extended()
        info.basic.limit_flags = (
            KILL_ON_JOB_CLOSE | LIMIT_JOB_TIME | LIMIT_JOB_MEMORY | LIMIT_AFFINITY
        )
        info.basic.per_job_user_time = int(limit_s * 1e7)
        info.basic.affinity = 1 << cpu
        info.job_memory_limit = memory
        if not self.k32.SetInformationJobObject(
            self.w.HANDLE(self.handle), 9, c.byref(info), c.sizeof(info)
        ):
            self.close()
            raise OSError("SetInformationJobObject")
        self.terminated = False

    def create(self, cmd: list[str], cwd: Path, env: dict) -> subprocess.Popen:
        """The process, created suspended and assigned to the job; only the guard resumes it."""
        proc = subprocess.Popen(
            cmd,
            cwd=cwd,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            creationflags=CREATE_SUSPENDED | BELOW_NORMAL,
        )
        h = self.w.HANDLE(int(proc._handle))
        if not self.k32.AssignProcessToJobObject(self.w.HANDLE(self.handle), h):
            proc.kill()  # never resumed: nothing ran
            proc.wait()
            raise OSError("AssignProcessToJobObject")
        return proc

    def accounting(self) -> dict:
        return accounting_of(self.handle)

    def terminate(self) -> None:
        self.terminated = True
        self.k32.TerminateJobObject(self.w.HANDLE(self.handle), LAUNCHER_CODE)

    def close(self) -> None:
        self.k32.CloseHandle(self.w.HANDLE(self.handle))


def job_exists(name: str) -> bool:
    if os.name != "nt":
        return False
    _c, w, k32 = _kernel32()
    handle = k32.OpenJobObjectW(JOB_QUERY_TERMINATE, False, name)
    if not handle:
        return _c.get_last_error() != ERROR_FILE_NOT_FOUND  # any other error: it may exist
    k32.CloseHandle(w.HANDLE(handle))
    return True


# ------------------------------------------------------------------ the guard (B1, R2-B1, R2-B4)


def _stdin_line(timeout: float) -> bytes | None:
    got: list[bytes] = []
    reader = threading.Thread(target=lambda: got.append(sys.stdin.buffer.readline()), daemon=True)
    reader.start()
    reader.join(timeout)
    return got[0] if got and got[0] else None


def guard(
    name: str, seconds: float, launcher_pid: int, folder: Path, ready_s: float = READY_S
) -> int:
    """The guard holds its own handles to the job and to the launcher's process. It is the only
    process that resumes the job: the launcher sends the job's process ID on its standard input,
    and the guard resumes it only if it arrives within ``READY_S`` of the guard being ready and
    the process is in the job; a guard that has passed that point never resumes anything
    (R2-B1). From the resume, it ends the job at ``seconds``, or at once if the launcher's
    process ends, and keeps ending it until no process of the job is left or the launcher is
    gone. It then writes ``guard.json`` in the execution's folder, whole: whether it resumed the
    job, how the job ended (``exited``, ``terminated``, ``not_gone``, ``not_resumed``), the time
    from its termination call to no process left (``termination_s``), and the job's accounting
    at that moment, its written bytes included (R2-B4). It prints ``ready``, then ``resumed`` or
    ``not_resumed``, then ``done`` and the record."""
    c, w, k32 = _kernel32()
    handle = k32.OpenJobObjectW(JOB_QUERY_TERMINATE, False, name)
    launcher = k32.OpenProcess(SYNCHRONIZE, False, launcher_pid)
    if not handle or not launcher:
        print("no_handle", flush=True)
        return 3
    print("ready", flush=True)
    record: dict = {"resumed": False, "outcome": "not_resumed", "termination_s": None}
    line = _stdin_line(ready_s)
    proc = None
    if line is not None and line.strip().isdigit():
        access = PROCESS_SUSPEND_RESUME | PROCESS_QUERY_LIMITED_INFORMATION | SYNCHRONIZE
        proc = k32.OpenProcess(access, False, int(line))
    inside = w.BOOL(False)
    if (
        proc
        and k32.IsProcessInJob(w.HANDLE(proc), w.HANDLE(handle), c.byref(inside))
        and inside.value
        and c.WinDLL("ntdll").NtResumeProcess(w.HANDLE(proc)) == 0
    ):
        record["resumed"] = True
        print("resumed", flush=True)
        deadline = time.monotonic() + seconds
        record["outcome"] = "terminated"
        while time.monotonic() < deadline:
            if not accounting_of(handle)["active"]:
                record["outcome"] = "exited"
                break
            if k32.WaitForSingleObject(w.HANDLE(launcher), int(POLL * 1000)) == 0:
                break  # the launcher is gone
    else:
        print("not_resumed", flush=True)
    if proc:
        k32.CloseHandle(w.HANDLE(proc))
    if record["outcome"] != "exited":
        # ended until no process is left (a process never resumed included), or the launcher is
        # gone (its last handle closed, the system ends the job); never reported before that
        # bounded by TERMINATION_S; ``terminated`` only after a call the system accepted and with no
        # process of the job left, otherwise ``not_gone`` (R2-B1)
        t0 = time.monotonic()
        accepted = False
        while accounting_of(handle)["active"] and time.monotonic() - t0 < TERMINATION_S:
            accepted = bool(k32.TerminateJobObject(w.HANDLE(handle), GUARD_CODE)) or accepted
            if k32.WaitForSingleObject(w.HANDLE(launcher), int(POLL * 100)) == 0:
                break
        gone = not accounting_of(handle)["active"]
        record["terminate_accepted"] = accepted
        if record["resumed"]:
            record["outcome"] = "terminated" if gone and accepted else "not_gone"
            record["termination_s"] = round(time.monotonic() - t0, 3)
    acct = accounting_of(handle)
    record.update(
        user_s=acct["user_s"],
        kernel_s=acct["kernel_s"],
        write_bytes=acct["write_bytes"],
        total_processes=acct["total_processes"],
        active=acct["active"],
    )
    data = (json.dumps(record, sort_keys=True) + "\n").encode("utf-8")
    try:
        write_new(folder / "guard.json", data)
    except OSError:
        pass  # its absence keeps the execution stopped (recovery: accounting_missing)
    print("done " + data.decode("utf-8").strip(), flush=True)
    k32.CloseHandle(w.HANDLE(handle))
    return 0


class Guard:
    """The launcher's side of the guard: its process, and its output lines read as they come."""

    def __init__(self, name: str, seconds: float, folder: Path):
        self.proc = subprocess.Popen(
            [sys.executable, "-I", "-B", str(Path(__file__).resolve()), "--guard", name]
            + [str(seconds), str(os.getpid()), str(folder), str(READY_S)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            env=clean_env(),
            creationflags=BELOW_NORMAL if os.name == "nt" else 0,  # the machine rule
        )
        self.lines: list[str] = []
        self.event = threading.Condition()
        threading.Thread(target=self._read, daemon=True).start()
        if self.wait_for(("ready", "no_handle"), READY_S) != "ready":
            self.kill()
            raise OSError("guard_not_ready")

    def _read(self) -> None:
        for raw in self.proc.stdout:
            with self.event:
                self.lines.append(raw.decode("utf-8", "replace").strip())
                self.event.notify_all()
        with self.event:
            self.lines.append("eof")
            self.event.notify_all()

    def wait_for(self, words: tuple[str, ...], timeout: float) -> str | None:
        """The first line that starts with one of ``words`` (``eof`` always ends the wait)."""
        end = time.monotonic() + timeout
        with self.event:
            while True:
                for line in self.lines:
                    if line.split(" ", 1)[0] in (*words, "eof"):
                        return line
                left = end - time.monotonic()
                if left <= 0:
                    return None
                self.event.wait(left)

    def resume(self, pid: int) -> str | None:
        self.proc.stdin.write(f"{pid}\n".encode("ascii"))
        self.proc.stdin.flush()
        return self.wait_for(("resumed", "not_resumed"), READY_S)

    def record(self, timeout: float) -> dict | None:
        line = self.wait_for(("done",), timeout)
        if line is None or not line.startswith("done "):
            return None
        return json.loads(line[5:])

    def kill(self) -> None:
        self.proc.kill()  # this launcher's own guard, by its handle
        self.proc.wait()


def _drain(pipe, path: Path, counts: dict) -> None:
    """R2-B2: keeps at most ``STREAM_CAP`` bytes of a job's stream; the rest is counted only."""
    kept = dropped = 0
    with open(path, "xb") as f:
        while chunk := pipe.read1(65536):
            take = max(0, min(len(chunk), STREAM_CAP - kept))
            f.write(chunk[:take])
            kept += take
            dropped += len(chunk) - take
    counts[path.name] = dropped


def wait_gone(job: Job, kill_s: float, started: float, kill: bool = True) -> tuple[bool, float]:
    """Waits until no process of the job is left; at ``kill_s`` the launcher ends the job
    (``kill``). Returns whether processes are gone and the wall time from ``started`` to that check.
    The guard and the system's limit act on their own in any case."""
    deadline = started + kill_s
    while job.accounting()["active"]:
        if kill and not job.terminated and time.monotonic() >= deadline:
            job.terminate()
        if time.monotonic() >= started + kill_s + KILL_MARGIN_S:
            return False, time.monotonic() - started
        time.sleep(POLL)
    return True, time.monotonic() - started


def folder_files(folder: Path) -> dict[str, str]:
    out = {}
    for dirpath, _dirs, names in os.walk(folder):
        for name in names:
            p = Path(dirpath) / name
            out[p.relative_to(folder).as_posix()] = sha256(p)
    return out


def input_record(path: Path) -> dict:
    """An input as the before-entry names it: a file by its SHA-256 and size; a git repository by
    the commit its HEAD resolves to (the pinned commit is checked by the entry point itself)."""
    if path.is_file():
        return {"path": rel(str(path)), "sha256": sha256(path), "bytes": path.stat().st_size}
    if not path.is_dir() or not ((path / ".git").is_dir() or (path / "objects").is_dir()):
        return {"path": rel(str(path)), "folder": True}
    out = subprocess.run(
        ["git", "-C", str(path), "rev-parse", "--verify", "HEAD"],
        capture_output=True,
        env={**clean_env(), **GIT_ENV},
    )
    head = out.stdout.decode("ascii", "replace").strip() if out.returncode == 0 else None
    return {"path": rel(str(path)), "git_head": head}


def folder_bytes(folder: Path) -> int:
    return sum((Path(d) / n).stat().st_size for d, _dirs, names in os.walk(folder) for n in names)


def free_bytes(path: Path) -> int:
    probe = path
    while not probe.exists():
        probe = probe.parent
    return shutil.disk_usage(probe).free


def disk_full_evidence(folder: Path) -> bool:
    """B7: the job's last error line says the disk is full, and the drive is below the floor."""
    err = folder / "stderr.txt"
    lines = err.read_text(encoding="utf-8", errors="replace").splitlines() if err.is_file() else []
    last = next((x for x in reversed(lines) if x.strip()), "")
    return bool(NO_SPACE.search(last)) and free_bytes(folder) < FREE_FLOOR


def cause_of(code, gone: bool, job: Job, guard_said: str, acct: dict, kill_s: float, folder) -> str:
    if not gone or guard_said == "not_gone":  # R2-B1: the guard could not end the job
        return "not_gone"
    if job.terminated and code == LAUNCHER_CODE:
        return "wall_limit"
    if guard_said == "terminated" and code == GUARD_CODE:
        return "guard_limit"
    if code in OS_LIMIT_CODES and acct["user_s"] >= kill_s:
        return "os_time_limit"
    if code not in (0, None) and disk_full_evidence(folder):
        return "disk_full"
    return "exited"


# ------------------------------------------------------------------ one execution


def admit(step, exec_id, prior, log, phase, limit, folder) -> list[dict]:
    """The checks before a start (refused: ``RefusedError``). Returns the log's entries."""
    _entry, kind, _reserved = ENTRY_POINTS[step]
    entries = read_log(log)
    used = usage(entries, phase)
    if any(e.get("id") == exec_id for e in entries) or folder.exists():
        raise RefusedError("execution_exists")
    if used[kind] + 1 > CAPS[kind]:
        raise RefusedError("cap_" + kind)
    if used["cpu_seconds"] + limit > CAPS["cpu_seconds"]:
        raise RefusedError("cap_cpu_seconds")
    if used["disk_bytes"] + DISK_RESERVE > CAPS["disk_bytes"]:
        raise RefusedError("cap_disk_bytes")
    if free_bytes(ROOT) < DISK_RESERVE or free_bytes(phase) < DISK_RESERVE:
        raise RefusedError("disk_free")
    runs = [e["id"] for e in entries if e.get("kind") == "before" and e.get("step_kind") == "run"]
    if kind == "run" and runs:
        # B7: a second run is the one rerun (b3), only on the first's sealed trigger
        if prior != runs[-1]:
            raise RefusedError("prior_required")
        closed = [e for e in entries if e.get("kind") == "closed" and e.get("id") == prior]
        if len(closed) != 1:
            raise RefusedError("prior_not_closed")
        close = sealed_record(phase, prior, "close.json", closed[0]["sealed_sha256"])
        outcome = close["effective"]
        # a start that never resumed is not run (R3-3): the next start is allowed under the same
        # approval; otherwise only the named rerun on a sealed eligible trigger (charter, section 8)
        if not (outcome.get("rerun_eligible") or outcome.get("outcome") == "not_run"):
            raise RefusedError("prior_not_eligible")
    elif prior is not None:
        raise RefusedError("prior_unexpected")
    return entries


def launch(
    step: str,
    exec_id: str,
    question: str,
    inputs: list[Path],
    entry_args: list[str],
    copies: list[tuple[str, Path]] = (),
    log: Path = RUN_LOG,
    phase: Path = PHASE,
    cmd: list[str] | None = None,
    limit_s: float | None = None,
    kill_s: float | None = None,
    guard_s: float | None = None,
    kill: bool = True,
    cpu: int = CPU,
    repos: list[Path] = (),
    prior: str | None = None,
) -> int:
    """Returns 0 (the job exited 0), 1 (it exited otherwise or was ended), 3 (refused, nothing
    run) or 4 (a stop recorded after the job)."""
    _entry, kind, reserved = ENTRY_POINTS[step]
    limit = float(limit_s if limit_s is not None else reserved)
    # a step's own reservation keeps the margins; a test that sets its own limit sets the cutoffs
    # at that limit unless it names them
    short = limit_s is not None
    kill_s = float(kill_s if kill_s is not None else limit if short else limit - KILL_MARGIN_S)
    guard_s = float(
        guard_s if guard_s is not None else limit * 0.75 if short else limit - TERMINATION_S
    )
    folder = phase / exec_id
    try:
        lock = PhaseLock(phase)
    except RefusedError as exc:
        print(f"{step}: refused, {exc.args[0]}")
        return 3
    try:
        return _launch(
            step, exec_id, question, inputs, entry_args, copies, log, phase, cmd, limit, kill_s,
            guard_s, kill, cpu, repos, prior, kind, folder,
        )  # fmt: skip
    finally:
        lock.release()


def _launch(
    step, exec_id, question, inputs, entry_args, copies, log, phase, cmd, limit, kill_s, guard_s,
    kill, cpu, repos, prior, kind, folder,
) -> int:  # fmt: skip
    try:
        entries = admit(step, exec_id, prior, log, phase, limit, folder)
        check_inputs(list(inputs), list(repos))
        if kind == "run" and not LOCK_FILE.is_file():
            raise RefusedError("not_locked")  # R2-B7: a run only on a locked claim
    except RefusedError as exc:
        print(f"{step}: refused, {exc.args[0]}")
        return 3
    cmd = cmd or command(step, entry_args)
    name = job_name(phase, exec_id)
    bundle = {
        p.relative_to(BUNDLE).as_posix(): sha256(p)
        for p in sorted(BUNDLE.rglob("*"))
        if p.is_file() and "__pycache__" not in p.parts
    }
    before = {
        "kind": "before",
        "id": exec_id,
        "step": step,
        "step_kind": kind,
        "question": question,
        "command": [rel(x) for x in cmd],
        "bundle_sha256": bundle,
        "inputs": [input_record(p) for p in [*inputs, *repos]],
        "limit_s": limit,
        "kill_s": kill_s,
        "guard_s": guard_s,
        "reserve_bytes": DISK_RESERVE,
        "cpu": cpu,
        "job_name": name,
        "machine_time": datetime.now(UTC).isoformat(timespec="seconds"),
    }
    if kind == "run":
        before["lock_sha256"] = sha256(LOCK_FILE)
    if prior is not None:  # B7: the public link to the first attempt, its trigger sealed
        before["prior"] = {
            "id": prior,
            "after_line_sha256": hashlib.sha256(entry_line(log, "after", prior)).hexdigest(),
            "closed_line_sha256": hashlib.sha256(entry_line(log, "closed", prior)).hexdigest(),
        }
        # R2-B7: the rerun uses the same lock, bundle, inputs and command as the first attempt
        first = [e for e in entries if e.get("kind") == "before" and e.get("id") == prior][0]
        for key in ("lock_sha256", "bundle_sha256", "inputs", "command"):
            if first.get(key) != before.get(key):
                print(f"{step}: refused, rerun_differs_{key}")
                return 3
    before_line = log_line(before)
    if len(before_line) > BEFORE_BOUND:  # R2-B3: the allowance checked before the write
        print(f"{step}: refused, records_over_allowance")
        return 3
    append(log, before)
    (folder / "tmp").mkdir(parents=True)
    job = guard = proc = None
    started, code, gone, wall = False, None, True, 0.0
    acct = {"user_s": 0.0, "kernel_s": 0.0, "total_processes": 0, "peak_job_memory": 0}
    acct["write_bytes"] = 0
    start_error = None
    streams: dict = {}
    drains = []
    guard_record = None
    try:
        job = Job(name, kill_s, cpu=cpu)
        guard = Guard(name, guard_s, folder)
        proc = job.create(cmd, folder, child_env(folder))
        for pipe, fname in ((proc.stdout, "stdout.txt"), (proc.stderr, "stderr.txt")):
            t = threading.Thread(target=_drain, args=(pipe, folder / fname, streams), daemon=True)
            t.start()
            drains.append(t)
        # R2-B4: the intent is on disk before the guard may resume the process
        write_new(folder / "resuming.json", _json_line({"pid": proc.pid, "job_name": name}))
        said = guard.resume(proc.pid)
        if said == "resumed":
            started = True
            t0 = time.monotonic()
            write_new(folder / "started.json", _json_line({"pid": proc.pid, "job_name": name}))
            gone, wall = wait_gone(job, kill_s, t0, kill=kill)
        elif said == "not_resumed":
            raise OSError("not_resumed")
        else:  # no answer: the guard may have resumed it; never counted as not run
            started = None
            job.terminate()
            gone, wall = wait_gone(job, 0, time.monotonic(), kill=True)
            start_error = "resume_unconfirmed"
    except OSError as exc:
        start_error = exc.args[0] if exc.args else type(exc).__name__
        if guard is not None and proc is None:
            guard.kill()  # it was sent nothing, so it resumed nothing
            guard = None
        if job is not None:
            job.terminate()
            gone, wall = wait_gone(job, 0, time.monotonic(), kill=True)
    if job is not None:
        acct = job.accounting()
        gone = gone and not acct["active"]
    if not gone:
        # R2-B5: processes of the job are left: no inventory, no after-entry; the guard ends the
        # job (or the system does, when the last handle closes); --recover records it as a stop
        write_new(folder / "pending.json", _json_line({"cause": "not_gone", "id": exec_id}))
        job.close()  # this handle only; the job ends when the guard's handle closes too
        print(f"{step}: not_gone, STOP; recover with --recover {exec_id} once the job is gone")
        return 4
    if proc is not None:
        code = proc.wait(timeout=TERMINATION_S)
    for t in drains:
        t.join(TERMINATION_S)
    if guard is not None:
        guard_record = guard.record(TERMINATION_S + 5)
        if guard_record is None:
            guard.kill()
    if job is not None:
        job.close()
    guard_said = (guard_record or {}).get("outcome", "")
    acct["write_bytes"] = max(
        int(acct["write_bytes"]), int((guard_record or {}).get("write_bytes") or 0)
    )
    acct["guard_termination_s"] = (guard_record or {}).get("termination_s")
    acct["streams_dropped"] = streams
    if started is None:
        cause = "start_unconfirmed"
    elif not started:
        cause = "start_failed"
    else:
        cause = cause_of(code, gone, job, guard_said, acct, kill_s, folder)
    return _record(
        step, exec_id, kind, log, phase, folder, copies, limit, before_line, started, cause,
        code, wall, acct, start_error,
    )  # fmt: skip


def _json_line(data: dict) -> bytes:
    return (json.dumps(data, sort_keys=True) + "\n").encode("utf-8")


def _record(
    step, exec_id, kind, log, phase, folder, copies, limit, before_line, started, cause, code,
    wall, acct, start_error,
) -> int:  # fmt: skip
    stop_reasons = []
    copied = {}
    used = folder_bytes(folder)
    for name, dest in copies:  # B2: refused by size before any byte is written
        src = folder / name
        if not src.is_file():
            stop_reasons.append("copy_missing")
            continue
        size = src.stat().st_size
        if used + size + RECORDS_BOUND > DISK_RESERVE:
            stop_reasons.append("copy_over_reservation")
            continue
        if free_bytes(dest.parent) < size + FREE_FLOOR:
            stop_reasons.append("copy_destination_full")
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        try:
            write_new(dest, src.read_bytes())
        except FileExistsError:
            stop_reasons.append("copy_destination_exists")
            continue
        used += size
        copied[name] = rel(str(dest))
    size = used + RECORDS_BOUND
    if kind == "run":
        size += folder_bytes(folder)  # its Drive copy, made at the close
    over_time = wall > limit or acct["user_s"] + acct["kernel_s"] > limit
    after = {
        "kind": "after",
        "id": exec_id,
        "started": started,
        "start_error": start_error,
        "exit_code": code,
        "cause": cause,
        "counted_wall_s": round(max(wall, 0.0), 3),
        "job_user_s": round(acct["user_s"], 3),
        "job_kernel_s": round(acct["kernel_s"], 3),
        "job_processes": acct["total_processes"],
        "peak_job_memory": acct["peak_job_memory"],
        "job_write_bytes": acct["write_bytes"],
        "guard_termination_s": acct.get("guard_termination_s"),
        "folder_bytes": size,
        "files_sha256": folder_files(folder),
        "copies": copied,
        "machine_time": datetime.now(UTC).isoformat(timespec="seconds"),
    }
    if cause in ("not_gone", "start_unconfirmed"):
        stop_reasons.append(cause)
    if acct.get("streams_dropped") and any(acct["streams_dropped"].values()):
        after["streams_dropped"] = acct["streams_dropped"]
    if size > DISK_RESERVE or acct["write_bytes"] > DISK_RESERVE:
        stop_reasons.append("disk_over_reservation")
    if over_time:
        stop_reasons.append("time_over_reservation")
    after["stop"] = sorted(set(stop_reasons))
    if len(log_line(after)) > AFTER_BOUND:  # R2-B3: never written past its allowance
        inventory = json.dumps(after["files_sha256"], sort_keys=True).encode("utf-8")
        after["files_sha256"] = {
            "omitted_count": len(after["files_sha256"]),
            "sha256": hashlib.sha256(inventory).hexdigest(),
        }
        after["stop"] = sorted({*after["stop"], "records_over_allowance"})
    record_after(log, phase, kind, after)
    print(f"{step}: {cause}, exit code {code}" + (", STOP" if after["stop"] else ""))
    if after["stop"]:
        return 4
    return 0 if code == 0 and cause == "exited" else 1


def record_after(log: Path, phase: Path, kind: str, after: dict) -> None:
    """A check's after-entry goes to the run log; a run's is sealed (written whole, then renamed)
    and the log gets its hash."""
    if kind == "run":
        sealed = phase / "sealed" / after["id"]
        sealed.mkdir(parents=True, exist_ok=True)
        path = sealed / "after.json"
        write_new(path, (json.dumps(after, sort_keys=True, indent=1) + "\n").encode("utf-8"))
        append(log, {"kind": "after", "id": after["id"], "sealed_sha256": sha256(path)})
    else:
        append(log, after)


# ------------------------------------------------------------------ a run's close (B2, B5, B7)


def close(exec_id: str, drive: Path, log: Path = RUN_LOG, phase: Path = PHASE) -> int:
    """For a launched run: its effective outcome (``compare/effective.py``) sealed next to its
    after-entry, then a copy of its folder and sealed records to ``drive/ID/`` with a SHA-256
    manifest, checked; only then is its reservation released. 0 done, 3 refused, 4 a stop."""
    try:
        lock = PhaseLock(phase)
    except RefusedError as exc:
        print(f"close: refused, {exc.args[0]}")
        return 3
    try:
        return _close(exec_id, drive, log, phase)
    finally:
        lock.release()


def _close(exec_id: str, drive: Path, log: Path, phase: Path) -> int:
    """Resumable (R2-B3): the close's plan, its Drive folder and the SHA-256 and size of every file
    it copies, is measured against the reservation and sealed as ``close-plan.json`` before any
    write; a close cut short is completed by the next ``--close`` with the same plan (another Drive
    folder is refused), every source and copy checked against it, never rewritten."""
    sys.path.insert(0, str(BUNDLE / "compare"))
    import effective  # noqa: E402  (standard library; verification, not an execution)

    sealed = phase / "sealed" / exec_id
    try:
        entries = read_log(log)
        kinds = {e.get("kind") for e in entries if e.get("id") == exec_id}
        before = [e for e in entries if e.get("kind") == "before" and e.get("id") == exec_id]
        if kinds != {"before", "after"} or before[0]["step_kind"] != "run":
            raise RefusedError("nothing_to_close")
        if before[0].get("job_name") and job_exists(before[0]["job_name"]):
            raise RefusedError("job_may_be_alive")  # R2-B5: never an inventory of a live job
        after = [e for e in entries if e.get("kind") == "after" and e.get("id") == exec_id][0]
        if sealed_record(phase, exec_id, "after.json", after["sealed_sha256"]).get("stop"):
            raise RefusedError("stop_recorded")
    except RefusedError as exc:
        print(f"close: refused, {exc.args[0]}")
        return 3
    path = sealed / "close.json"
    if path.is_file():  # written whole, its hash not yet appended
        append(log, {"kind": "closed", "id": exec_id, "sealed_sha256": sha256(path)})
        print("close: sealed record completed")
        return 0
    dest = drive / exec_id
    plan_path = sealed / "close-plan.json"
    stop = []
    if plan_path.is_file():
        plan = json.loads(plan_path.read_text(encoding="utf-8"))
        if plan["drive"] != str(dest):
            print("close: refused, drive_differs")
            return 3
        record = plan["effective"]
    else:
        try:
            record = effective.effective(BUNDLE, phase, log, exec_id)
        except effective.RecordError as exc:
            print(f"close: refused, {exc.args[0]}")
            return 3
        plan = _close_plan(exec_id, dest, phase, record)
        if plan["need_bytes"] > DISK_RESERVE or free_bytes(phase) < plan["local_bytes"]:
            stop.append("disk_over_reservation")
        if free_bytes(drive) < plan["copy_bytes"] + FREE_FLOOR:
            stop.append("drive_full")
        if not stop:
            write_new(plan_path, _json_line(plan))
    if not stop:
        data = _record_bytes(record)
        eff = sealed / "effective.json"
        if not eff.is_file():
            write_new(eff, data)
        elif eff.read_bytes() != data:
            stop.append("effective_changed")
        for name, digest, _size in plan["files"]:
            src = (phase / exec_id if name.startswith("run/") else sealed) / name.split("/", 1)[1]
            target = dest / name
            if not src.is_file() or sha256(src) != digest:
                stop.append("source_changed")
                continue
            if not target.is_file():
                target.parent.mkdir(parents=True, exist_ok=True)
                write_new(target, src.read_bytes())
            if sha256(target) != digest:
                stop.append("drive_copy_mismatch")
        manifest = "".join(f"{d}  {n}\n" for n, d, _s in plan["files"]).encode("utf-8")
        sums = dest / "SHA256SUMS"
        if not sums.is_file():
            write_new(sums, manifest)
        if sums.read_bytes() != manifest:
            stop.append("drive_copy_mismatch")
    used = folder_bytes(phase / exec_id) + folder_bytes(sealed) + RECORDS_BOUND
    used += folder_bytes(dest) if dest.is_dir() else 0
    if used > DISK_RESERVE:
        stop.append("disk_over_reservation")
    close_record = {
        "kind": "close",
        "id": exec_id,
        "effective": record,
        "effective_sha256": hashlib.sha256(_record_bytes(record)).hexdigest(),
        "drive_manifest_sha256": None if stop else sha256(dest / "SHA256SUMS"),
        "planned_bytes": plan["need_bytes"],
        "bytes": max(used, plan["need_bytes"]),
        "stop": sorted(set(stop)),
        "machine_time": datetime.now(UTC).isoformat(timespec="seconds"),
    }
    write_new(path, (json.dumps(close_record, sort_keys=True, indent=1) + "\n").encode("utf-8"))
    append(log, {"kind": "closed", "id": exec_id, "sealed_sha256": sha256(path)})
    print("close: done" + (", STOP" if close_record["stop"] else ""))
    return 4 if close_record["stop"] else 0


def _record_bytes(record: dict) -> bytes:
    return (json.dumps(record, sort_keys=True, indent=1) + "\n").encode("utf-8")


def _close_plan(exec_id: str, dest: Path, phase: Path, record: dict) -> dict:
    """Every byte the close will write, measured before the first: the effective outcome, the
    plan itself, the copy of the run's folder and sealed records (the outcome included), the
    manifest, the close record and its log line (R2-B3)."""
    sealed = phase / "sealed" / exec_id
    data = _record_bytes(record)
    files = [
        (f"{tag}/{(Path(d) / n).relative_to(src).as_posix()}", Path(d) / n)
        for src, tag in ((phase / exec_id, "run"), (sealed, "sealed"))
        if src.is_dir()
        for d, _dirs, names in os.walk(src)
        for n in names
        if not n.endswith(".partial") and n != "close-plan.json"
    ]
    listed = sorted([n, sha256(p), p.stat().st_size] for n, p in files)
    listed = sorted(
        [*listed, ["sealed/effective.json", hashlib.sha256(data).hexdigest(), len(data)]]
    )
    manifest = sum(len(f"{d}  {n}\n".encode()) for n, d, _s in listed)
    copy = sum(size for _n, _d, size in listed) + manifest
    close_bound = len(data) + 4096
    plan = {"drive": str(dest), "files": listed, "effective": record}
    plan_bytes = len(_json_line(plan)) + 256  # its own size fields included
    local = len(data) + plan_bytes + close_bound
    on_disk = folder_bytes(phase / exec_id) + folder_bytes(sealed)
    plan.update(
        copy_bytes=copy,
        local_bytes=local,
        need_bytes=on_disk + local + copy + RECORDS_BOUND,
    )
    return plan


# ------------------------------------------------------------------ a lost launcher (B3)


def recorded_pids(folder: Path) -> list[int]:
    """The process IDs the execution's folder records (``started.json``; ``job.pid`` of the
    launcher before block IF)."""
    pids = []
    for name in ("started.json", "resuming.json"):  # R2-B4: the intent names the process too
        try:
            pids.append(int(json.loads((folder / name).read_text(encoding="utf-8"))["pid"]))
        except (OSError, ValueError, KeyError, TypeError):
            pass
    try:
        pids.append(int((folder / "job.pid").read_text(encoding="ascii").strip()))
    except (OSError, ValueError):
        pass
    return pids


def pid_alive(pid: int) -> bool:
    if os.name != "nt":
        try:
            os.kill(pid, 0)
        except OSError:
            return False
        return True
    _c, w, k32 = _kernel32()
    handle = k32.OpenProcess(SYNCHRONIZE, False, pid)
    if not handle:
        return False
    try:
        return k32.WaitForSingleObject(w.HANDLE(handle), 0) == WAIT_TIMEOUT
    finally:
        k32.CloseHandle(w.HANDLE(handle))


def recover(exec_id: str, log: Path = RUN_LOG, phase: Path = PHASE) -> int:
    """Counts an execution whose launcher was lost (0), or refuses (3). Starts nothing. It runs
    only when no launcher holds the lock (so the writer is gone) and the job's name no longer
    opens (so every handle to it, the guard's included, is closed and its processes ended)."""
    try:
        lock = PhaseLock(phase)
    except RefusedError as exc:
        print(f"recover: refused, {exc.args[0]}")
        return 3
    try:
        return _recover(exec_id, log, phase)
    finally:
        lock.release()


def _recover(exec_id: str, log: Path, phase: Path) -> int:
    try:
        entries = read_log(log)
        befores = [e for e in entries if e.get("kind") == "before" and e.get("id") == exec_id]
        if len(befores) != 1 or any(
            e.get("kind") == "after" and e.get("id") == exec_id for e in entries
        ):
            raise RefusedError("nothing_to_recover")
        before = befores[0]
        if before.get("job_name") and job_exists(before["job_name"]):
            raise RefusedError("job_may_be_alive")
        if any(pid_alive(pid) for pid in recorded_pids(phase / exec_id)):
            raise RefusedError("process_alive")
    except RefusedError as exc:
        print(f"recover: refused, {exc.args[0]}")
        return 3
    sealed = phase / "sealed" / exec_id / "after.json"
    if before["step_kind"] == "run" and sealed.is_file():
        # written whole and renamed before its hash was appended: the record is complete
        try:
            record = json.loads(sealed.read_text(encoding="utf-8"))
        except ValueError:
            record = {}
        if record.get("id") == exec_id and record.get("kind") == "after":
            append(log, {"kind": "after", "id": exec_id, "sealed_sha256": sha256(sealed)})
            print("recover: sealed record completed")
            return 0
        print("recover: refused, sealed_record_invalid")
        return 3
    folder = phase / exec_id
    stop = []
    try:
        record = json.loads((folder / "guard.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        record = None
    if (folder / "pending.json").is_file():  # R2-B5: the job was left running; now it is gone
        cause, started = "not_gone", True
        stop.append("not_gone")
    elif not (folder / "resuming.json").is_file():
        # R2-B4: the intent is written before any resume, so without it nothing was resumed
        cause, started = "launcher_lost_unstarted", False
    elif record is not None and record.get("resumed") is False:
        cause, started = "launcher_lost_unstarted", False
    else:
        cause, started = "launcher_lost", True
    if started and record is None:
        stop.append("accounting_missing")  # R2-B4: the job's written bytes are unknown
    size = (folder_bytes(folder) if folder.is_dir() else 0) + RECORDS_BOUND
    if before["step_kind"] == "run":
        size += folder_bytes(folder) if folder.is_dir() else 0
    written = int((record or {}).get("write_bytes") or 0)
    if max(size, written) > int(before["reserve_bytes"]):
        stop.append("disk_over_reservation")
    after = {
        "kind": "after",
        "id": exec_id,
        "started": started,
        "start_error": None,
        "exit_code": None,
        "cause": cause,
        "recovered": True,
        "counted_wall_s": float(before["limit_s"]),
        "job_user_s": None if record is None else record.get("user_s"),
        "job_kernel_s": None if record is None else record.get("kernel_s"),
        "job_processes": None if record is None else record.get("total_processes"),
        "peak_job_memory": None,
        "job_write_bytes": None if record is None else written,
        "guard_termination_s": None if record is None else record.get("termination_s"),
        "folder_bytes": max(size, int(before["reserve_bytes"])),
        "files_sha256": folder_files(folder) if folder.is_dir() else {},
        "copies": {},
        "stop": sorted(set(stop)),
        "machine_time": datetime.now(UTC).isoformat(timespec="seconds"),
    }
    record_after(log, phase, before["step_kind"], after)
    print(f"recover: counted, {cause}" + (", STOP" if after["stop"] else ""))
    return 0


# ------------------------------------------------------------------ the command line


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) == 6 and args[0] == "--guard":
        return guard(args[1], float(args[2]), int(args[3]), Path(args[4]), float(args[5]))
    if len(args) == 2 and args[0] == "--recover":
        return recover(args[1])
    if len(args) == 4 and args[0] == "--close" and args[2] == "--drive":
        return close(args[1], Path(args[3]))
    if "--" not in args:
        print("usage: launch.py --step STEP --id ID --question TEXT [...] -- [entry args]")
        return 2
    i = args.index("--")
    opts, entry_args = args[:i], args[i + 1 :]
    if len(opts) % 2:
        print("usage: options come in pairs")
        return 2
    pairs = list(zip(opts[::2], opts[1::2], strict=True))
    one = dict(pairs)
    known = {"--step", "--id", "--question", "--input", "--copy", "--prior"}
    if any(k not in known for k, _v in pairs):
        print("usage: unknown option")
        return 2
    inputs = [Path(v) if Path(v).is_absolute() else ROOT / v for k, v in pairs if k == "--input"]
    copies = []
    for k, v in pairs:
        if k == "--copy":
            name, _, dest = v.partition("=")
            copies.append((name, Path(dest) if Path(dest).is_absolute() else ROOT / dest))
    if one.get("--step") not in ENTRY_POINTS or not one.get("--id") or not one.get("--question"):
        print("usage: --step, --id and --question are required")
        return 2
    # the child runs in its execution folder: every path given to the entry point is absolute and
    # exists; the checked inputs are those paths, the repository's object store included (B4)
    derived = entry_paths(entry_args)
    if derived is None:
        print("usage: entry-point values must be absolute paths that exist, or a digest")
        return 2
    paths, repos = derived
    files = [*inputs, *(p for p in paths if p not in inputs)]
    return launch(
        one["--step"],
        one["--id"],
        one["--question"],
        [p for p in files if p not in repos],
        entry_args,
        copies,
        repos=repos,
        prior=one.get("--prior"),
    )


if __name__ == "__main__":
    sys.exit(main())
