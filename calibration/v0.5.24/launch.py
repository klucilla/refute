"""The launcher of v0.5.24 (charter, section 4; lock-spec, section 7). Standard library only.

    python -I -B launch.py --step STEP --id ID --question TEXT [--input PATH ...]
                           [--copy NAME=DEST ...] -- [entry arguments ...]

Every scientific execution of the phase starts here and nowhere else. ``STEP`` names one of the
tool's entry points (``ENTRY_POINTS``); the launcher runs it as exactly
``<repo>\\.venv\\Scripts\\python.exe -I -B <entry> <entry arguments>`` (R3-8), in the fresh folder
``.cache/v0524/ID/``, inside a Windows Job Object that the operating system enforces:

- ``JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE``: the job ends when its last handle closes, so a launcher
  that dies takes the job with it; no breakaway is allowed (neither breakaway flag is set);
- ``JOB_OBJECT_LIMIT_JOB_TIME``: the job's user-mode time is capped at the step's limit (5 minutes
  for a check, 15 for a run); the system terminates every process of the job past it;
- ``JOB_OBJECT_LIMIT_JOB_MEMORY``: the job's committed memory is capped (``MEMORY_LIMIT``);
- ``JOB_OBJECT_LIMIT_AFFINITY``: one CPU (``CPU``), so user plus kernel time is at most wall time.

The process starts suspended at BelowNormal priority and is resumed only once it is in the job.
The launcher also ends the job at the same limit of wall time (``TerminateJobObject``), and it
counts each execution as the wall time from its start to its own check that no process of the job
is left, or the full limit if that is larger. The child's environment has ``TEMP``/``TMP`` in its
folder, every proxy variable on a closed local port, and git with ``protocol.allow=never`` and
``GIT_NO_LAZY_FETCH=1``.

Before a start, the launcher refuses (exit code 3, nothing run, nothing appended):
- a run log that is not whole (a torn or invalid line is kept byte for byte, R3-4);
- a before-entry with no after-entry (the previous execution is not counted yet);
- a cap that the step's reservation would pass (``CAPS``: 6 checks, 2 runs, 1 CPU-h, 1 GB of disk,
  each execution reserving its full time limit and ``DISK_RESERVE`` bytes);
- an input, or a git object path (``objects/info/alternates`` included), that is not on a local
  fixed drive (R3-7);
- less free space on the project's drive than ``DISK_RESERVE`` (the reservation must exist);
- an execution folder that already exists.

``--recover ID`` counts an execution whose launcher was lost (killed, or the machine restarted)
before its after-entry: once the process recorded in ``ID/job.pid`` is not alive, it appends an
after-entry with the cause ``launcher_lost``, counted at the full reservation of time and disk
(the job died with its last handle, ``KILL_ON_JOB_CLOSE``). It starts nothing.

After the job, the launcher performs the declared copies (``--copy``), then records, in the after-
entry, the exit code, the cause, the job's user and kernel time, its peak memory, the counted wall
time, the folder's bytes (with the copies) and the SHA-256 of every file it holds. A run's after-
entry is sealed (charter, section 10): it is written to ``.cache/v0524/sealed/ID/after.json`` and
the run log receives only its SHA-256. An execution that wrote more than its reservation, or whose
job could not be verified gone, is a stop: every later start is refused.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUNDLE = Path(__file__).resolve().parent
PHASE = ROOT / ".cache" / "v0524"
RUN_LOG = ROOT / "docs" / "validation" / "v0.5.24" / "run-log.jsonl"
HEX64 = re.compile(r"[0-9a-f]{64}")
PYTHON = ROOT / ".venv" / "Scripts" / "python.exe"

# step -> (entry point relative to the bundle, kind, reserved seconds); each execution is ended
# at its reservation minus ``MARGIN_S``, by the launcher and by the operating system, because the
# system checks its user-time limit only periodically (lock-spec, section 7)
ENTRY_POINTS = {
    "inputs-check": ("inputs.py", "check", 300),
    "revalidation": ("revalidation/revalidate.py", "check", 300),
    "run": ("compare/run_c1.py", "run", 900),
}
MARGIN_S = 60
RECORDS_BOUND = 64 * 1024
CAPS = {"check": 6, "run": 2, "cpu_seconds": 3600, "disk_bytes": 10**9}
DISK_RESERVE = 50 * 10**6
MEMORY_LIMIT = 1 << 30
CPU = 8
CLOSED_PROXY = "http://127.0.0.1:9"
POLL = 0.1
GONE_GRACE = 30.0
FREE_FLOOR = 1 << 20  # below this many free bytes after a failed job, the cause is disk_full

KILL_ON_JOB_CLOSE = 0x2000
LIMIT_JOB_TIME = 0x4
LIMIT_JOB_MEMORY = 0x200
LIMIT_AFFINITY = 0x10
CREATE_SUSPENDED = 0x4
BELOW_NORMAL = 0x4000
DRIVE_FIXED = 3


class RefusedError(Exception):
    """A start refused before anything runs. ``args[0]`` is a fixed token."""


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


def append(log: Path, entry: dict) -> None:
    line = json.dumps(entry, sort_keys=True, ensure_ascii=False) + "\n"
    with open(log, "ab") as f:
        f.write(line.encode("utf-8"))
        f.flush()
        os.fsync(f.fileno())


def rel(text: str) -> str:
    """A path inside the project, written relative to it (no machine-specific prefix)."""
    try:
        return Path(text).resolve().relative_to(ROOT).as_posix()
    except (ValueError, OSError):
        return text


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sealed_after(phase: Path, entry: dict) -> dict:
    """A sealed after-entry, read back and checked against the hash in the public log."""
    path = phase / "sealed" / entry["id"] / "after.json"
    if not path.is_file() or sha256(path) != entry.get("sealed_sha256"):
        raise RefusedError("sealed_record_mismatch")
    return json.loads(path.read_text(encoding="utf-8"))


def usage(entries: list[dict], phase: Path) -> dict:
    """What the log has used: executions by kind, and the CPU seconds and disk bytes counted,
    each execution at no less than its reservation, its wall time to the verification that its
    job is gone, and the job's user plus kernel time (B10)."""
    used = {"check": 0, "run": 0, "cpu_seconds": 0.0, "disk_bytes": 0}
    afters = {e["id"]: e for e in entries if e.get("kind") == "after"}
    for e in entries:
        if e.get("kind") != "before":
            continue
        used[e["step_kind"]] += 1
        after = afters.get(e["id"])
        if after is None:
            raise RefusedError("previous_not_counted")
        if "sealed_sha256" in after:
            after = sealed_after(phase, after)
        if after.get("stop"):
            raise RefusedError("stop_recorded")
        cpu = float(after["job_user_s"]) + float(after["job_kernel_s"])
        used["cpu_seconds"] += max(float(e["limit_s"]), float(after["counted_wall_s"]), cpu)
        used["disk_bytes"] += max(int(e["reserve_bytes"]), int(after["folder_bytes"]))
    return used


# ------------------------------------------------------------------ local paths (R3-7)


def is_local(path: Path) -> bool:
    text = str(path)
    if text.startswith(("\\\\", "//")):
        return False
    resolved = path.resolve()
    if str(resolved).startswith(("\\\\", "//")):
        return False
    if os.name != "nt":
        return True
    import ctypes

    root = resolved.anchor
    return ctypes.windll.kernel32.GetDriveTypeW(ctypes.c_wchar_p(root)) == DRIVE_FIXED


def object_paths(repo: Path) -> list[Path]:
    """A git input's object folders: its own and every alternate it names."""
    git_dir = repo / ".git" if (repo / ".git").is_dir() else repo
    objects = git_dir / "objects"
    paths = [objects]
    alternates = objects / "info" / "alternates"
    if alternates.is_file():
        for line in alternates.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                p = Path(line)
                paths.append(p if p.is_absolute() else objects / p)
    return paths


def check_inputs(inputs: list[Path]) -> None:
    for path in inputs:
        if not is_local(path):
            raise RefusedError("input_not_local")
        if path.is_dir():
            for p in object_paths(path):
                if not is_local(p):
                    raise RefusedError("object_path_not_local")


# ------------------------------------------------------------------ the job


def command(step: str, entry_args: list[str]) -> list[str]:
    """The exact inner command (R3-8)."""
    entry = ENTRY_POINTS[step][0]
    return [str(PYTHON), "-I", "-B", str(BUNDLE / entry), *entry_args]


def child_env(folder: Path) -> dict:
    tmp = folder / "tmp"
    env = dict(os.environ)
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
            "GIT_NO_LAZY_FETCH": "1",
            "GIT_TERMINAL_PROMPT": "0",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_COUNT": "1",
            "GIT_CONFIG_KEY_0": "protocol.allow",
            "GIT_CONFIG_VALUE_0": "never",
        }
    )
    return env


class Job:
    """A Windows Job Object with the limits of the module's docstring."""

    def __init__(self, limit_s: float, memory: int = MEMORY_LIMIT, cpu: int = CPU):
        import ctypes
        from ctypes import wintypes

        self.c, self.w = ctypes, wintypes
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

        self.Extended = Extended
        info = Extended()
        flags = KILL_ON_JOB_CLOSE | LIMIT_JOB_TIME | LIMIT_JOB_MEMORY | LIMIT_AFFINITY
        info.basic.limit_flags = flags
        info.basic.per_job_user_time = int(limit_s * 1e7)
        info.basic.affinity = 1 << cpu
        info.job_memory_limit = memory
        if not self.k32.SetInformationJobObject(
            wintypes.HANDLE(self.handle), 9, c.byref(info), c.sizeof(info)
        ):
            raise OSError("SetInformationJobObject")

    def start(self, cmd: list[str], cwd: Path, env: dict, out, err) -> subprocess.Popen:
        proc = subprocess.Popen(
            cmd,
            cwd=cwd,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=out,
            stderr=err,
            creationflags=CREATE_SUSPENDED | BELOW_NORMAL,
        )
        h = self.w.HANDLE(int(proc._handle))
        if not self.k32.AssignProcessToJobObject(self.w.HANDLE(self.handle), h):
            proc.kill()
            raise OSError("AssignProcessToJobObject")
        if self.c.WinDLL("ntdll").NtResumeProcess(h) != 0:
            self.terminate()
            raise OSError("NtResumeProcess")
        return proc

    def accounting(self) -> dict:
        c = self.c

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
        if not self.k32.QueryInformationJobObject(
            self.w.HANDLE(self.handle), 1, c.byref(info), c.sizeof(info), None
        ):
            raise OSError("QueryInformationJobObject")
        ext = self.Extended()
        if not self.k32.QueryInformationJobObject(
            self.w.HANDLE(self.handle), 9, c.byref(ext), c.sizeof(ext), None
        ):
            raise OSError("QueryInformationJobObject")
        return {
            "user_s": info.user / 1e7,
            "kernel_s": info.kernel / 1e7,
            "active": info.active,
            "total_processes": info.total,
            "peak_job_memory": ext.peak_job_memory,
        }

    def terminate(self) -> None:
        self.k32.TerminateJobObject(self.w.HANDLE(self.handle), 97)

    def close(self) -> None:
        self.k32.CloseHandle(self.w.HANDLE(self.handle))


def wait_gone(job: Job, limit_s: float, started: float, kill: bool = True) -> tuple[str, float]:
    """Waits until no process of the job is left. At the wall-time limit the launcher ends the
    job (``kill``); the operating system's user-time limit acts on its own in any case. Returns
    the cause and the wall time from ``started`` to the check that the job is gone."""
    cause = "exited"
    deadline = started + limit_s
    while job.accounting()["active"]:
        if kill and time.monotonic() >= deadline and cause == "exited":
            job.terminate()
            cause = "wall_limit"
        if time.monotonic() >= deadline + GONE_GRACE and cause == "wall_limit":
            return "not_gone", time.monotonic() - started
        time.sleep(POLL)
    return cause, time.monotonic() - started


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
    out = subprocess.run(
        ["git", "-C", str(path), "rev-parse", "--verify", "HEAD"],
        capture_output=True,
        env={**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull},
    )
    head = out.stdout.decode("ascii", "replace").strip() if out.returncode == 0 else None
    return {"path": rel(str(path)), "git_head": head}


def folder_bytes(folder: Path) -> int:
    return sum((Path(d) / n).stat().st_size for d, _dirs, names in os.walk(folder) for n in names)


# ------------------------------------------------------------------ one execution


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
    kill: bool = True,
    cpu: int = CPU,
) -> int:
    """Returns 0 (the job exited 0), 1 (it exited otherwise or was ended), 3 (refused, nothing
    run) or 4 (a stop recorded after the job)."""
    _entry, kind, reserved = ENTRY_POINTS[step]
    limit = float(limit_s if limit_s is not None else reserved)
    if kill_s is None:
        kill_s = limit if limit_s is not None else limit - MARGIN_S
    kill_s = float(kill_s)
    folder = phase / exec_id
    try:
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
        if shutil.disk_usage(ROOT).free < DISK_RESERVE:
            raise RefusedError("disk_free")
        check_inputs(inputs)
    except RefusedError as exc:
        print(f"{step}: refused, {exc.args[0]}")
        return 3
    cmd = cmd or command(step, entry_args)
    bundle = {
        p.relative_to(BUNDLE).as_posix(): sha256(p)
        for p in sorted(BUNDLE.rglob("*"))
        if p.is_file() and "__pycache__" not in p.parts
    }
    append(
        log,
        {
            "kind": "before",
            "id": exec_id,
            "step": step,
            "step_kind": kind,
            "question": question,
            "command": [rel(x) for x in cmd],
            "bundle_sha256": bundle,
            "inputs": [input_record(p) for p in inputs],
            "limit_s": limit,
            "kill_s": kill_s,
            "reserve_bytes": DISK_RESERVE,
            "cpu": cpu,
            "machine_time": datetime.now(UTC).isoformat(timespec="seconds"),
        },
    )
    (folder / "tmp").mkdir(parents=True)
    job = Job(kill_s, cpu=cpu)
    with open(folder / "stdout.txt", "wb") as out, open(folder / "stderr.txt", "wb") as err:
        started = time.monotonic()
        proc = job.start(cmd, folder, child_env(folder), out, err)
        (folder / "job.pid").write_text(str(proc.pid), encoding="ascii", newline="\n")
        cause, wall = wait_gone(job, kill_s, started, kill=kill)
    acct = job.accounting()
    job.close()
    code = proc.wait(timeout=GONE_GRACE) if cause != "not_gone" else None
    if code is not None and acct["user_s"] >= kill_s * 0.99 and cause == "exited":
        cause = "os_time_limit"
    if code not in (0, None) and cause == "exited" and shutil.disk_usage(folder).free < FREE_FLOOR:
        cause = "disk_full"
    for name, dest in copies:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes((folder / name).read_bytes())
    # B11: the reservation covers the folder (temporary files included), the copies and the
    # launcher's own records (the log lines and a sealed record, bounded by RECORDS_BOUND)
    size = folder_bytes(folder) + sum(dest.stat().st_size for _n, dest in copies) + RECORDS_BOUND
    if kind == "run":
        size += folder_bytes(folder)  # its sealed copy to the Drive, made after the record
    after = {
        "kind": "after",
        "id": exec_id,
        "exit_code": code,
        "cause": cause,
        "counted_wall_s": round(wall, 3),
        "job_user_s": round(acct["user_s"], 3),
        "job_kernel_s": round(acct["kernel_s"], 3),
        "job_processes": acct["total_processes"],
        "peak_job_memory": acct["peak_job_memory"],
        "folder_bytes": size,
        "files_sha256": folder_files(folder),
        "copies": {name: rel(str(dest)) for name, dest in copies},
        "stop": cause == "not_gone"
        or size > DISK_RESERVE
        or wall > limit
        or acct["user_s"] + acct["kernel_s"] > limit,
        "machine_time": datetime.now(UTC).isoformat(timespec="seconds"),
    }
    record_after(log, phase, kind, after)
    print(f"{step}: {cause}, exit code {code}" + (", STOP" if after["stop"] else ""))
    if after["stop"]:
        return 4
    return 0 if code == 0 and cause == "exited" else 1


def record_after(log: Path, phase: Path, kind: str, after: dict) -> None:
    """A check's after-entry goes to the run log; a run's is sealed and the log gets its hash."""
    if kind == "run":
        sealed = phase / "sealed" / after["id"]
        sealed.mkdir(parents=True)
        path = sealed / "after.json"
        path.write_text(
            json.dumps(after, sort_keys=True, indent=1) + "\n", encoding="utf-8", newline="\n"
        )
        append(log, {"kind": "after", "id": after["id"], "sealed_sha256": sha256(path)})
    else:
        append(log, after)


def pid_alive(pid: int) -> bool:
    import ctypes

    k32 = ctypes.windll.kernel32
    handle = k32.OpenProcess(0x100000, False, pid)  # SYNCHRONIZE
    if not handle:
        return False
    try:
        return k32.WaitForSingleObject(ctypes.c_void_p(handle), 0) != 0
    finally:
        k32.CloseHandle(ctypes.c_void_p(handle))


def recover(exec_id: str, log: Path = RUN_LOG, phase: Path = PHASE) -> int:
    """Counts an execution whose launcher was lost (0), or refuses (3). Starts nothing."""
    try:
        entries = read_log(log)
        befores = [e for e in entries if e.get("kind") == "before" and e.get("id") == exec_id]
        if len(befores) != 1 or any(
            e.get("kind") == "after" and e.get("id") == exec_id for e in entries
        ):
            raise RefusedError("nothing_to_recover")
        folder = phase / exec_id
        pidfile = folder / "job.pid"
        if pidfile.is_file() and pid_alive(int(pidfile.read_text(encoding="ascii"))):
            raise RefusedError("job_may_be_alive")
    except RefusedError as exc:
        print(f"recover: refused, {exc.args[0]}")
        return 3
    before = befores[0]
    size = (folder_bytes(folder) if folder.is_dir() else 0) + RECORDS_BOUND
    if before["step_kind"] == "run":
        size += folder_bytes(folder) if folder.is_dir() else 0
    after = {
        "kind": "after",
        "id": exec_id,
        "exit_code": None,
        "cause": "launcher_lost",
        "recovered": True,
        "counted_wall_s": float(before["limit_s"]),
        "job_user_s": 0.0,
        "job_kernel_s": 0.0,
        "job_processes": None,
        "peak_job_memory": None,
        "folder_bytes": max(size, int(before["reserve_bytes"])),
        "files_sha256": folder_files(folder) if folder.is_dir() else {},
        "copies": {},
        "stop": False,
        "machine_time": datetime.now(UTC).isoformat(timespec="seconds"),
    }
    record_after(log, phase, before["step_kind"], after)
    print("recover: counted, launcher_lost")
    return 0


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) == 2 and args[0] == "--recover":
        return recover(args[1])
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
    inputs = [Path(v) for k, v in pairs if k == "--input"]
    copies = []
    for k, v in pairs:
        if k == "--copy":
            name, _, dest = v.partition("=")
            copies.append((name, Path(dest)))
    if one.get("--step") not in ENTRY_POINTS or not one.get("--id") or not one.get("--question"):
        print("usage: --step, --id and --question are required")
        return 2
    # the child runs in its execution folder: a relative path would name a file there, so every
    # value given to the entry point is an absolute path that exists (refused before any entry)
    # the one value that is not a path: check-3's pinned page text, a 64-digit SHA-256
    # (DECIDE-V0524-R1, item 2)
    values = [
        a
        for k, a in zip(entry_args, entry_args[1:], strict=False)
        if not a.startswith("--") and not (k == "--pages-sha256" and HEX64.fullmatch(a))
    ]
    if entry_args and not entry_args[0].startswith("--"):
        values.insert(0, entry_args[0])
    relative = [a for a in values if not Path(a).is_absolute()]
    absent = [a for a in values if not Path(a).exists()]
    if relative or absent:
        print(f"usage: entry-point paths must be absolute and exist: {relative + absent}")
        return 2
    return launch(one["--step"], one["--id"], one["--question"], inputs, entry_args, copies)


if __name__ == "__main__":
    sys.exit(main())
