"""Run one named execution once, between a before-entry and an after-entry of the run log.

    python -I -B record.py E1|E2|E3 --main MAIN

``MAIN`` is the working checkout: it holds the cached inputs and the run log. This file runs from
the bundle of a clean clone of a pushed commit (conditions, "Named executions"), which is the source
of every script. The commands are fixed here, so that an execution cannot differ from its
definition; an execution that has an entry in the log is refused.

It records and measures; it confines nothing. The affinity (CPUs 8 to 31) and the priority
(BelowNormal) are set on this process and inherited. The CPU time is that of the whole process tree,
this recorder included, read from a Windows job object that sets no limit. Windows only.
"""

from __future__ import annotations

import ctypes
import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOG = "docs/validation/v0.5.25/run-log.jsonl"
REPO = ".cache/v0522/inputs/repo"
PDF = ".cache/v0522/inputs/pdf/tyc7188.pdf"
MASK = 0xFFFFFF00
SECONDS = 600
FOLDER_BYTES = 100_000_000
OUTPUT_BYTES = 4 << 20
CPU_HOURS = 0.5
PEAK_DISK_BOUND = 1_000_000_000  # the clone with its history, the outputs and the temporary files

PINS = ["--pins", "pins.json"]
MANIFEST = ["--manifest", "c1_manifest.csv"]
EXECUTIONS = {
    "E1": (["audit/audit_checks.py", *PINS, "--repo", "{R}", *MANIFEST, "--out", "e1"], "e1"),
    "E2": (["inputs.py", *PINS, "--repo", "{R}", "--pdf", "{F}", *MANIFEST], "inputs.json"),
    "E3": (
        ["revalidation/page_check.py", *PINS, "--pdf", "{F}", *MANIFEST, "--out", "e3"],
        "e3",
    ),
}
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
    done = {e["id"]: e for e in past if e.get("kind") == "after"}
    for earlier in sorted(EXECUTIONS)[: sorted(EXECUTIONS).index(which)]:
        if done.get(earlier, {}).get("exit_code") != 0:
            return f"{earlier} has not completed with exit code 0"
    used = sum(e.get("process_tree_cpu_seconds", 0.0) for e in done.values())
    if (used + SECONDS) / 3600 > CPU_HOURS:
        return "the remaining CPU-h do not cover it"
    return None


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
    if path.is_file():
        return {path.name: path.stat().st_size}
    return {
        f"{path.name}/{p.relative_to(path).as_posix()}": p.stat().st_size
        for p in sorted(path.rglob("*"))
        if p.is_file()
    }


def run(which: str, main: Path, bundle: Path = HERE) -> int:
    log = main / LOG
    reason = refusal(which, entries(log))
    command, output = EXECUTIONS[which]
    top = Path(git(bundle, "rev-parse", "--show-toplevel").decode().strip())
    commit = git(bundle, "rev-parse", "HEAD").decode().strip()
    if not reason and (main == top or git(top, "status", "--porcelain", "--ignored").strip()):
        reason = "the clone is not clean"
    if not reason and commit != git(main, "rev-parse", "origin/main").decode().strip():
        reason = "the clone is not at the pushed commit"
    if reason:
        print(f"refused: {reason}")
        return 3
    paths = {"{R}": main / REPO, "{F}": main / PDF}
    args = [str(paths.get(a, a)) for a in command]
    shown = [{"{R}": REPO, "{F}": PDF}.get(a, a) for a in command]
    pins = json.loads((bundle / "pins.json").read_text(encoding="utf-8"))
    tracked = git(bundle, "ls-files", "-z", ".").decode().split("\0")
    hashes = {name: sha((bundle / name).read_bytes()) for name in sorted(filter(None, tracked))}
    script = git(main / REPO, "cat-file", "blob", pins["check_script"]["blob"])
    folder = bundle / "tmp"
    folder.mkdir()
    env = child_environment(folder)
    job = Job()
    append(
        log,
        {
            "id": which,
            "kind": "before",
            "block": "HL",
            "machine_time": now(),
            "commit": commit,
            "command": [".venv/Scripts/python.exe", "-I", "-B", *shown],
            "working_folder": f"{top.relative_to(main).as_posix()}/calibration/v0.5.25",
            "bundle_sha256": hashes,
            "inputs_sha256": {
                PDF: sha((main / PDF).read_bytes()),
                f"{REPO} {pins['check_script']['path']}": sha(script),
            },
            "author_commit": pins["author_commit"],
            "python": platform.python_version(),
            "git": git(top, "--version").decode().strip(),
            "environment_names": sorted(env),
            "measured_by": "a job object with no limit, the recorder included",
            **job.state(),
            "bounds": {
                "peak_disk_bytes": PEAK_DISK_BOUND,
                "seconds": SECONDS,
                "folder_bytes": FOLDER_BYTES,
                "output_bytes": OUTPUT_BYTES,
                "downloads_bytes": 0,
            },
            "author_code_executed": False,
            "manifest_expressions_evaluated": False,
        },
    )
    started, interrupted = time.monotonic(), None
    try:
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
    except OSError as exc:
        code, out, err, interrupted = None, b"", b"", type(exc).__name__
    elapsed = time.monotonic() - started
    made = bundle / output
    sizes = files_under(made) if made.exists() else {}
    left = files_under(folder)
    over = [n for n, size in sizes.items() if size > OUTPUT_BYTES]
    base = made.parent
    append(
        log,
        {
            "id": which,
            "kind": "after",
            "block": "HL",
            "machine_time": now(),
            "commit": commit,
            "exit_code": code,
            "interrupted": interrupted,
            "stdout": out.decode("utf-8", "replace").strip()[:500],
            "stderr_bytes": len(err),
            "stderr_last_line": err.decode("utf-8", "replace").strip().rsplit("\n", 1)[-1][:200],
            "outputs_sha256": {n: sha((base / n).read_bytes()) for n in sizes},
            "outputs_bytes": sizes,
            "folder_bytes": sum(sizes.values()) + sum(left.values()),
            "over_a_declared_limit": over + (["folder"] if sum(sizes.values()) > 10**8 else []),
            "wall_seconds": round(elapsed, 3),
            "process_tree_cpu_seconds": round(job.cpu_seconds(), 3),
            "downloads_bytes": 0,
            **job.state(),
        },
    )
    print(f"{which}: exit code {code}")
    return 0 if code == 0 else 1


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 3 or argv[0] not in EXECUTIONS or argv[1] != "--main":
        print("usage: record.py E1|E2|E3 --main MAIN")
        return 2
    return run(argv[0], Path(argv[2]).resolve())


if __name__ == "__main__":
    sys.exit(main())
