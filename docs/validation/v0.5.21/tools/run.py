"""The v0.5.21 run log (the charter, sections 6 and 7; Process diet 2, item 4), adapted from
``docs/validation/v0.5.15/tools/run.py``. It enforces no cap; it records what a cap is checked
against.

    run.py "<question and choices>" <out folder> -- <command> [args...]   # {out} once in args

The command names its output folder as the argument ``{out}``, exactly once; it is replaced by
``<out folder>``, so the folder the evidence is read from is the one the command wrote.

For a standalone phase run of ``refute demo``. Before the command it appends one ``before`` line
to ``docs/validation/v0.5.21/run-log.jsonl``: a machine UTC timestamp, a sequence number, the
question and choices, the command, and the provenance: ``HEAD``, the SHA-256 and size of the
uncommitted change to ``src/`` and ``tests/`` (``git diff --cached --full-index --binary HEAD --
src tests`` on a new index file in the run's folder holding ``HEAD`` plus those two folders as
they are on disk, new files included; the main index is not touched), and this tool's SHA-256.
After it, one ``after`` line: timestamp, exit code, wall time, CPU time, the SHA-256 and size of
the captured output, every outcome the command printed (``  <scenario>: <class>`` lines), the
coverage of the report it wrote (per scenario, the number of tests and of tests with zero or no
coverage), the SHA-256 of ``report.md``, ``run.json`` and the four pages, and the size of the out
folder.

CPU time: on Windows this process puts itself in a new job object before the command starts, so
the command and every process it starts (the demo's workers) are in the job; the job's total user
and kernel time is read after the command ends. It includes this process's own time (a few tenths
of a second at most). Elsewhere CPU time is not measured (``null``). On Windows this process also
pins itself to CPUs 8 to 31 and runs the child at BelowNormal priority (both inherited).

Disk: the out folder's size after the run, every file counted, and the captured output's size.

Output goes to ``.cache/v0521/runs/<seq>/stdout.txt`` and ``stderr.txt``. ``{python}`` as the
first word is replaced by this interpreter. The out folder must not exist; otherwise nothing is
launched or logged. A launch error or an interruption that this process sees is logged as an
``after`` line with ``failure``; a run killed with this process leaves its ``before`` line alone:
an abandoned attempt.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
LOG = ROOT / "docs/validation/v0.5.21/run-log.jsonl"
RUNS = ROOT / ".cache/v0521/runs"
BELOW_NORMAL = 0x00004000
CPUS = range(8, 32)
OUTCOME = re.compile(r"^  ([a-z_]+): ([A-Z_]+)\b")
HASHED = (
    "report.md",
    "run.json",
    "report.html",
    "animation.html",
    "report.pt-BR.html",
    "animation.pt-BR.html",
)


def _now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _append(entry: dict) -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(entry, sort_keys=True) + "\n")


def _seq() -> int:
    n = 0
    if LOG.exists():
        for line in LOG.read_text(encoding="utf-8").splitlines():
            if line.strip() and json.loads(line).get("event") == "before":
                n += 1
    return n + 1


class _Job:
    """A Windows job object holding this process and, by inheritance, its children."""

    def __init__(self) -> None:
        import ctypes

        self.ctypes = ctypes
        k = ctypes.WinDLL("kernel32", use_last_error=True)
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.CreateJobObjectW.restype = ctypes.c_void_p
        k.CreateJobObjectW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p]
        k.AssignProcessToJobObject.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
        k.QueryInformationJobObject.argtypes = [
            ctypes.c_void_p,
            ctypes.c_int,
            ctypes.c_void_p,
            ctypes.c_uint32,
            ctypes.c_void_p,
        ]
        k.SetProcessAffinityMask.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
        self.k = k
        self.handle = k.CreateJobObjectW(None, None)
        if not self.handle:
            raise OSError(ctypes.get_last_error(), "CreateJobObjectW failed")
        if not k.AssignProcessToJobObject(self.handle, k.GetCurrentProcess()):
            raise OSError(ctypes.get_last_error(), "AssignProcessToJobObject failed")

    def pin(self) -> str:
        mask = sum(1 << c for c in CPUS)
        if not self.k.SetProcessAffinityMask(self.k.GetCurrentProcess(), mask):
            raise OSError(self.ctypes.get_last_error(), "SetProcessAffinityMask failed")
        return f"CPUs {CPUS.start} to {CPUS.stop - 1}"

    def accounting(self) -> dict:
        ct = self.ctypes

        class Info(ct.Structure):  # JOBOBJECT_BASIC_ACCOUNTING_INFORMATION
            _fields_ = [
                ("user", ct.c_int64),
                ("kernel", ct.c_int64),
                ("period_user", ct.c_int64),
                ("period_kernel", ct.c_int64),
                ("page_faults", ct.c_uint32),
                ("processes", ct.c_uint32),
                ("active", ct.c_uint32),
                ("terminated", ct.c_uint32),
            ]

        info = Info()
        if not self.k.QueryInformationJobObject(
            self.handle, 1, ct.byref(info), ct.sizeof(info), None
        ):
            raise OSError(ct.get_last_error(), "QueryInformationJobObject failed")
        return {
            "cpu_s": round((info.user + info.kernel) / 1e7, 3),
            "cpu_user_s": round(info.user / 1e7, 3),
            "cpu_kernel_s": round(info.kernel / 1e7, 3),
            "job_processes": info.processes,
        }


def _git(*args: str, env: dict | None = None) -> bytes:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True, env=env).stdout


def src_patch(index: Path) -> bytes:
    """The uncommitted change to ``src/`` and ``tests/``, new files included, as a patch that
    ``git apply`` takes on ``HEAD``; built on the index file ``index`` (new, kept afterwards),
    so the main index is untouched."""
    if index.exists():
        raise FileExistsError(index)
    env = {**os.environ, "GIT_INDEX_FILE": str(index)}
    _git("read-tree", "HEAD", env=env)
    _git("add", "-A", "--", "src", "tests", env=env)
    return _git("diff", "--cached", "--full-index", "--binary", "HEAD", "--", "src", "tests",
                env=env)  # fmt: skip


def _coverage(report: Path) -> dict:
    if not report.is_file():
        return {}
    out: dict[str, dict[str, int]] = {}
    current = None
    for line in report.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            out[current] = {"tests": 0, "zero_or_no_coverage": 0}
        elif current and line.startswith("| ") and not line.startswith("| test"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) < 4:  # a row cut short (a report written in part)
                out[current]["incomplete_rows"] = out[current].get("incomplete_rows", 0) + 1
                continue
            out[current]["tests"] += 1
            if cells[3] == "none declared" or cells[3].split(" ")[0] == "0":
                out[current]["zero_or_no_coverage"] += 1
    return out


def _sha(path: Path) -> str | None:
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


def _size(folder: Path) -> dict:
    files = [p for p in folder.rglob("*") if p.is_file()] if folder.is_dir() else []
    return {"out_bytes": sum(p.stat().st_size for p in files), "out_files": len(files)}


def _results(run_dir: Path, out_folder: Path) -> dict:
    """What the run wrote so far (empty or partial for an interrupted run). Never raises: an
    error reading the evidence is recorded in its place, so the ``after`` line is always
    written."""
    try:
        return _read_results(run_dir, out_folder)
    except Exception as error:  # noqa: BLE001 - recorded, never lost
        return {"results_error": f"{type(error).__name__}: {error}"}


def _read_results(run_dir: Path, out_folder: Path) -> dict:
    path = run_dir / "stdout.txt"
    out = path.read_bytes() if path.is_file() else b""
    err = run_dir / "stderr.txt"
    text = out.decode("utf-8", "replace")
    return {
        "stdout_bytes": len(out),
        "stdout_sha256": hashlib.sha256(out).hexdigest(),
        "stderr_bytes": err.stat().st_size if err.is_file() else 0,
        "outcomes": dict(m.groups() for m in map(OUTCOME.match, text.splitlines()) if m),
        "status_lines": [
            ln for ln in text.splitlines() if ln.startswith(("DEMO ", "expectations not"))
        ],
        "coverage": _coverage(out_folder / "report.md"),
        "sha256": {name: _sha(out_folder / name) for name in HASHED},
        **_size(out_folder),
    }


def _cpu(job: _Job | None) -> dict:
    if job is None:
        return {"cpu_s": None}
    try:
        return job.accounting()
    except OSError as error:
        return {"cpu_s": None, "cpu_error": str(error)}


def main() -> int:
    args = sys.argv[1:]
    if len(args) < 4 or args[2] != "--":
        print('usage: run.py "<question>" <out folder> -- <command> [args...]', file=sys.stderr)
        return 2
    question, out_folder, cmd = args[0], ROOT / args[1], args[3:]
    if out_folder.exists():
        # an earlier run's reports must never be read as this run's evidence; nothing is launched
        print(f"the out folder exists: {args[1]}; use a new one", file=sys.stderr)
        return 2
    if cmd.count("{out}") != 1:
        print("the command must name the out folder exactly once, as {out}", file=sys.stderr)
        return 2
    cmd = [args[1] if a == "{out}" else a for a in cmd]
    if cmd[0] == "{python}":
        cmd = [sys.executable, *cmd[1:]]
    job = _Job() if os.name == "nt" else None
    pinned = job.pin() if job else "not pinned (not Windows)"
    seq = _seq()
    run_dir = RUNS / f"{seq:04d}"
    run_dir.mkdir(parents=True, exist_ok=True)
    head = _git("rev-parse", "HEAD").decode().strip()
    patch = src_patch(run_dir / "patch-index")
    _append({"event": "before", "seq": seq, "utc": _now(), "question": question,
             "argv": [Path(cmd[0]).name, *cmd[1:]], "head": head,
             "patch_scope": "src tests", "patch_sha256": hashlib.sha256(patch).hexdigest(),
             "patch_bytes": len(patch), "pinned": pinned, "priority": "BelowNormal",
             "labels": ["exploratory", "method_status: not_validated"],
             "tool_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()})  # fmt: skip
    flags = BELOW_NORMAL if os.name == "nt" else 0
    t0 = time.monotonic()
    try:
        with (run_dir / "stdout.txt").open("wb") as so, (run_dir / "stderr.txt").open("wb") as se:
            code = subprocess.run(
                cmd, cwd=ROOT, stdout=so, stderr=se, creationflags=flags
            ).returncode  # noqa: S603
    except BaseException as error:  # recorded with whatever the run had written, then raised
        _append({"event": "after", "seq": seq, "utc": _now(), "exit_code": None,
                 "wall_s": round(time.monotonic() - t0, 3),
                 "failure": f"{type(error).__name__}: {error}", **_cpu(job),
                 **_results(run_dir, out_folder)})  # fmt: skip
        raise
    wall = round(time.monotonic() - t0, 3)
    _append({"event": "after", "seq": seq, "utc": _now(), "exit_code": code, "wall_s": wall,
             **_cpu(job), **_results(run_dir, out_folder)})  # fmt: skip
    print(json.dumps({"seq": seq, "exit_code": code, "wall_s": wall,
                      "out": run_dir.relative_to(ROOT).as_posix()}))  # fmt: skip
    return code


if __name__ == "__main__":
    raise SystemExit(main())
