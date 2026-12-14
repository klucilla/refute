"""The parts that E4 and the run share: the fixed places, the caps, the log, the measurements
(v0.5.26 charter, sections 5.2, 7 and 9). ``execute.py`` runs them; this file runs nothing.

It records and measures; it confines nothing. The CPU time is that of the whole process tree, the
recorder included, read from a Windows job object that sets no limit. What an execution used is
``known``, ``unknown`` or ``interrupted`` (``consumption``): only a known use is added up, an absent
or null number is never zero, and a folder that cannot be read whole has no size (conditions, C-26).
A known use over a declared limit is written down, and stops nothing by itself.
"""

from __future__ import annotations

import ctypes
import hashlib
import json
import math
import os
import stat
import subprocess
from datetime import UTC, datetime
from pathlib import Path

PHASE_FOLDER = ".cache/v0526"  # every copy and private record of the phase
CLONE = f"{PHASE_FOLDER}/clone"  # the one clone of the lock commit, at its one place
RUN = "run"  # the run's output folder, in that clone
AFTER = f"{PHASE_FOLDER}/run-record/after.json"  # the run's after-record, private until the release
DOSSIER = f"{PHASE_FOLDER}/dossier"
LOG = "docs/validation/v0.5.26/run-log.jsonl"
FIXED_INPUTS = ".cache/v0522/inputs"
REPO = f"{FIXED_INPUTS}/repo"
PDF = f"{FIXED_INPUTS}/pdf/tyc7188.pdf"
MASK = 0xFFFFFF00
SECONDS = 600
FOLDER_BYTES = 100_000_000
OUTPUT_BYTES = 4 << 20
CPU_HOURS = 0.5
PEAK_DISK_CAP = 2_000_000_000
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


def pushed(main: Path, commit: str) -> bool:
    """The commit is ``origin/main`` or one of its ancestors."""
    try:
        git(main, "merge-base", "--is-ancestor", commit, "origin/main")
    except subprocess.CalledProcessError:
        return False
    return True


def append(log: Path, entry: dict) -> None:
    line = json.dumps(entry, sort_keys=True, ensure_ascii=False) + "\n"
    with open(log, "ab") as f:
        f.write(line.encode("utf-8"))
        f.flush()
        os.fsync(f.fileno())


def measured(value) -> bool:
    """A number that a measurement can give: finite, not negative, and not a truth value."""
    number = isinstance(value, (int, float)) and not isinstance(value, bool)
    return number and math.isfinite(value) and value >= 0


def consumption(past: list[dict]) -> dict[str, str]:
    """What the log establishes about the use of each execution that began: ``known``, ``unknown``
    (a number is missing, or the entries are not one pair) or ``interrupted``."""
    pairs: dict[str, list[dict]] = {}
    for entry in past:
        if entry["kind"] in ("before", "after"):
            pairs.setdefault(entry["id"], []).append(entry)
    return {name: state_of(mine) for name, mine in pairs.items()}


def state_of(mine: list[dict]) -> str:
    kinds = [e["kind"] for e in mine]
    if kinds == ["before"]:
        return "interrupted"
    if kinds != ["before", "after"]:
        return "unknown"
    after = mine[1]
    parts = (mine[0].get("disk") or {}).get("made_of_bytes") or {}
    numbers = [after.get("process_tree_cpu_seconds"), after.get("folder_bytes")]
    numbers += [parts.get(name) for name in DISK_PARTS]
    numbers.append((after.get("disk") or {}).get("phase_folder_bytes"))
    if after.get("not_measured") or not all(map(measured, numbers)):
        return "unknown"
    return "interrupted" if after.get("interrupted") else "known"


def cpu_used(past: list[dict]) -> float:
    """The CPU seconds of the executions in the log, all of them ``known`` (``consumption``)."""
    return sum(e["process_tree_cpu_seconds"] for e in past if e["kind"] == "after")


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


def there(path: Path) -> bool | None:
    """Whether ``path`` is there, as itself; ``None`` if that cannot be found out."""
    try:
        os.lstat(path)
    except FileNotFoundError:
        return False
    except OSError:
        return None
    return True


def folder_bytes(path: Path) -> int:
    return sum(files_under(path).values())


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
    if there(made) is False:
        return {}
    return {name: (made.parent / name).read_bytes() for name in files_under(made)}
