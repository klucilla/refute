"""The v0.5.16 run log (the charter, section 10; Process diet 2, item 4). Not a meter: the cap
check uses the CPU seconds each tool reports for itself and its workers.

    runlog.py "<question and choices>" <output file or folder> -- <command> [args...]

Before the command it appends one ``before`` line to ``docs/validation/v0.5.16/run-log.jsonl``: a
machine UTC timestamp, a sequence number, the question and choices, the command, the provenance
(``HEAD``, the SHA-256 of ``git diff HEAD --binary``, this tool's SHA-256) and the CPU seconds the
phase's earlier ``after`` lines record. After it, one ``after`` line: timestamp, exit code, wall
time, the SHA-256 and size of the captured stdout, the last JSON object the command printed (its
summary, with ``cpu_seconds``), and the SHA-256 of the output file (or of each file of the output
folder). ``{python}`` as the first word is this interpreter. Output goes to
``.cache/v0516/runs/<seq>/``. On Windows this process pins itself to CPUs 8 to 31 before the
command starts (the child and its workers inherit it) and runs the child at BelowNormal priority.
A launch error or an interruption that this process sees is logged as an ``after`` line with
``failure``; a run killed with this process leaves its ``before`` line alone: an abandoned
attempt. The output path must not exist before the run.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
LOG = ROOT / "docs/validation/v0.5.16/run-log.jsonl"
RUNS = ROOT / ".cache/v0516/runs"
BELOW_NORMAL = 0x00004000
CPUS = range(8, 32)


def _now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _entries() -> list[dict]:
    if not LOG.exists():
        return []
    return [json.loads(x) for x in LOG.read_text(encoding="utf-8").splitlines() if x.strip()]


def _append(entry: dict) -> None:
    with LOG.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(entry, sort_keys=True) + "\n")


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


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _summary(run_dir: Path, output: Path) -> dict:
    """What the run wrote. Never raises: an error is recorded in its place."""
    try:
        raw = (run_dir / "stdout.txt").read_bytes() if (run_dir / "stdout.txt").is_file() else b""
        last = None
        for line in raw.decode("utf-8", "replace").splitlines():
            if line.startswith("{"):
                try:
                    last = json.loads(line)
                except ValueError:
                    pass
        files = {}
        if output.is_file():
            files[output.relative_to(ROOT).as_posix()] = _sha(output)
        elif output.is_dir():
            for p in sorted(output.rglob("*")):
                if p.is_file():
                    files[p.relative_to(ROOT).as_posix()] = _sha(p)
        return {"stdout_bytes": len(raw), "stdout_sha256": hashlib.sha256(raw).hexdigest(),
                "summary": last, "outputs": files}  # fmt: skip
    except Exception as error:  # noqa: BLE001 - recorded, never lost
        return {"results_error": f"{type(error).__name__}: {error}"}


def main() -> int:
    args = sys.argv[1:]
    if len(args) < 4 or args[2] != "--":
        print('usage: runlog.py "<question>" <output> -- <command> [args...]', file=sys.stderr)
        return 2
    question, output, cmd = args[0], ROOT / args[1], args[3:]
    if output.exists():
        print(f"the output exists: {output}", file=sys.stderr)
        return 2
    if cmd[0] == "{python}":
        cmd = [sys.executable, *cmd[1:]]
    entries = _entries()
    seq = sum(1 for e in entries if e.get("event") == "before") + 1
    cpu_before = sum(
        float((e.get("summary") or {}).get("cpu_seconds") or 0.0)
        for e in entries
        if e.get("event") == "after"
    )
    pinned = _pin()
    run_dir = RUNS / f"{seq:04d}"
    run_dir.mkdir(parents=True, exist_ok=False)
    patch = _git("diff", "HEAD", "--binary")
    _append({"event": "before", "seq": seq, "utc": _now(), "question": question, "argv": cmd,
             "output": output.relative_to(ROOT).as_posix(),
             "head": _git("rev-parse", "HEAD").decode().strip(),
             "patch_sha256": hashlib.sha256(patch).hexdigest(), "patch_bytes": len(patch),
             "pinned": pinned, "tool_sha256": _sha(Path(__file__)),
             "phase_cpu_seconds_before": round(cpu_before, 3)})  # fmt: skip
    flags = BELOW_NORMAL if os.name == "nt" else 0
    t0 = time.monotonic()
    try:
        with (run_dir / "stdout.txt").open("wb") as so, (run_dir / "stderr.txt").open("wb") as se:
            code = subprocess.run(
                cmd, cwd=ROOT, stdout=so, stderr=se, creationflags=flags
            ).returncode  # noqa: S603
    except BaseException as error:
        _append({"event": "after", "seq": seq, "utc": _now(), "exit_code": None,
                 "wall_s": round(time.monotonic() - t0, 3),
                 "failure": f"{type(error).__name__}: {error}",
                 **_summary(run_dir, output)})  # fmt: skip
        raise
    wall = round(time.monotonic() - t0, 3)
    _append({"event": "after", "seq": seq, "utc": _now(), "exit_code": code, "wall_s": wall,
             **_summary(run_dir, output)})  # fmt: skip
    print(json.dumps({"seq": seq, "exit_code": code, "wall_s": wall,
                      "out": run_dir.relative_to(ROOT).as_posix()}))  # fmt: skip
    return code


if __name__ == "__main__":
    raise SystemExit(main())
