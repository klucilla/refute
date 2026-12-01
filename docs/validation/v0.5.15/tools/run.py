"""The v0.5.15 run log (the charter, section 10; Process diet 2, item 4). Not a meter: it measures
no CPU or bytes and enforces no cap.

    run.py "<question and choices>" <out folder> -- <command> [args...]   # {out} once in args

The command names its output folder as the argument ``{out}``, exactly once; it is replaced by
``<out folder>``, so the folder the evidence is read from is the one the command wrote (seq 1 was
logged before this rule, with the same folder given twice by hand).

For a standalone phase run that emits case outcomes (a run of ``refute demo``). Before the command
it appends one ``before`` line to ``docs/validation/v0.5.15/run-log.jsonl``: a machine UTC
timestamp, a sequence number, the question and choices, the command, the provenance (``HEAD``, the
SHA-256 of ``git diff HEAD --binary``, which covers files added with ``git add -N``, and this
tool's SHA-256). After it, one ``after`` line: timestamp, exit code, wall time, the SHA-256 and
size of the captured output, every outcome the command printed (``  <scenario>: <class>`` lines)
and the coverage of the report it wrote (``<out folder>/report.md``: per scenario, the number of
tests and of tests with zero or no coverage), and the SHA-256 of both reports. Output goes to
``.cache/v0515/runs/<seq>/stdout.txt`` and ``stderr.txt``. ``{python}`` as the first word is
replaced by this interpreter. On Windows this process pins itself to CPUs 8 to 31 before the
command starts (the child inherits it) and runs the child at BelowNormal priority. The out folder
must not exist (an earlier run's reports are never read as this run's); otherwise nothing is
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
LOG = ROOT / "docs/validation/v0.5.15/run-log.jsonl"
RUNS = ROOT / ".cache/v0515/runs"
BELOW_NORMAL = 0x00004000
CPUS = range(8, 32)
OUTCOME = re.compile(r"^  ([a-z_]+): ([A-Z_]+)\b")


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


def _pin() -> str:
    if os.name != "nt":
        return "not pinned (not Windows)"
    import ctypes

    mask = sum(1 << c for c in CPUS)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.GetCurrentProcess.restype = ctypes.c_void_p
    kernel32.SetProcessAffinityMask.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
    if not kernel32.SetProcessAffinityMask(kernel32.GetCurrentProcess(), mask):
        raise OSError(ctypes.get_last_error(), "SetProcessAffinityMask failed")
    return f"CPUs {CPUS.start} to {CPUS.stop - 1}"


def _git(*args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True).stdout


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
    text = out.decode("utf-8", "replace")
    return {
        "stdout_bytes": len(out),
        "stdout_sha256": hashlib.sha256(out).hexdigest(),
        "outcomes": dict(m.groups() for m in map(OUTCOME.match, text.splitlines()) if m),
        "status_lines": [
            ln for ln in text.splitlines() if ln.startswith(("DEMO ", "expectations not"))
        ],
        "coverage": _coverage(out_folder / "report.md"),
        "report_md_sha256": _sha(out_folder / "report.md"),
        "report_html_sha256": _sha(out_folder / "report.html"),
    }


def main() -> int:
    args = sys.argv[1:]
    if len(args) < 4 or args[2] != "--":
        print('usage: run.py "<question>" <out folder> -- <command> [args...]', file=sys.stderr)
        return 2
    question, out_folder, cmd = args[0], ROOT / args[1], args[3:]
    if out_folder.exists():
        # an earlier run's reports must never be read as this run's evidence; nothing is launched
        print(f"the out folder exists: {out_folder}; use a new one", file=sys.stderr)
        return 2
    if cmd.count("{out}") != 1:
        # one path for the command and the evidence: the command gets the folder read afterwards
        print("the command must name the out folder exactly once, as {out}", file=sys.stderr)
        return 2
    cmd = [str(out_folder) if a == "{out}" else a for a in cmd]
    if cmd[0] == "{python}":
        cmd = [sys.executable, *cmd[1:]]
    pinned = _pin()
    seq = _seq()
    run_dir = RUNS / f"{seq:04d}"
    run_dir.mkdir(parents=True, exist_ok=True)
    head = _git("rev-parse", "HEAD").decode().strip()
    patch = _git("diff", "HEAD", "--binary")
    _append({"event": "before", "seq": seq, "utc": _now(), "question": question, "argv": cmd,
             "head": head, "patch_sha256": hashlib.sha256(patch).hexdigest(),
             "patch_bytes": len(patch), "pinned": pinned,
             "tool_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()})  # fmt: skip
    flags = BELOW_NORMAL if os.name == "nt" else 0
    t0 = time.monotonic()
    try:
        with (run_dir / "stdout.txt").open("wb") as so, (run_dir / "stderr.txt").open("wb") as se:
            code = subprocess.run(
                cmd, cwd=ROOT, stdout=so, stderr=se, creationflags=flags
            ).returncode  # noqa: S603
    except BaseException as error:  # a launch error or an interruption: recorded with whatever
        # the run had already written (partial outcomes, coverage, reports), then raised
        _append({"event": "after", "seq": seq, "utc": _now(), "exit_code": None,
                 "wall_s": round(time.monotonic() - t0, 3),
                 "failure": f"{type(error).__name__}: {error}",
                 **_results(run_dir, out_folder)})  # fmt: skip
        raise
    wall = round(time.monotonic() - t0, 3)
    _append({"event": "after", "seq": seq, "utc": _now(), "exit_code": code, "wall_s": wall,
             **_results(run_dir, out_folder)})  # fmt: skip
    print(json.dumps({"seq": seq, "exit_code": code, "wall_s": wall,
                      "out": run_dir.relative_to(ROOT).as_posix()}))  # fmt: skip
    return code


if __name__ == "__main__":
    raise SystemExit(main())
