"""The v0.5.14 run log (the charter, section 5; Process diet 2, item 4). Not a meter: it measures
no CPU or bytes and enforces no cap.

    run.py "<question and choices>" -- <command> [args...]

Before the command, it appends one ``before`` line to ``docs/validation/v0.5.14/run-log.jsonl``
(machine UTC timestamp, a sequence number, the question, the command, ``HEAD`` and this tool's
SHA-256); after it, one ``after`` line (timestamp, exit code, wall time, the SHA-256 and size of
the captured output). Output goes to ``.cache/v0514/runs/<seq>/stdout.txt`` and ``stderr.txt``.
``{python}`` as the first word is replaced by this interpreter. The child runs at BelowNormal
priority on Windows. An interrupted run leaves its ``before`` line without an ``after`` line,
which the report counts as an abandoned attempt.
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
LOG = ROOT / "docs/validation/v0.5.14/run-log.jsonl"
RUNS = ROOT / ".cache/v0514/runs"
BELOW_NORMAL = 0x00004000


def _now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _append(entry: dict) -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(entry, sort_keys=True) + "\n")


def _seq() -> int:
    if not LOG.exists():
        return 1
    n = 0
    for line in LOG.read_text(encoding="utf-8").splitlines():
        if line.strip() and json.loads(line).get("event") == "before":
            n += 1
    return n + 1


def main() -> int:
    args = sys.argv[1:]
    if len(args) < 3 or args[1] != "--":
        print('usage: run.py "<question>" -- <command> [args...]', file=sys.stderr)
        return 2
    question, cmd = args[0], args[2:]
    if cmd[0] == "{python}":
        cmd = [sys.executable, *cmd[1:]]
    head = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=False
    ).stdout.strip()
    seq = _seq()
    out_dir = RUNS / f"{seq:04d}"
    out_dir.mkdir(parents=True, exist_ok=True)
    tool_sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    _append({"event": "before", "seq": seq, "utc": _now(), "question": question,
             "argv": cmd, "head": head, "tool_sha256": tool_sha})  # fmt: skip
    flags = BELOW_NORMAL if os.name == "nt" else 0
    t0 = time.monotonic()
    with (out_dir / "stdout.txt").open("wb") as so, (out_dir / "stderr.txt").open("wb") as se:
        code = subprocess.run(cmd, cwd=ROOT, stdout=so, stderr=se, creationflags=flags).returncode  # noqa: S603
    out = (out_dir / "stdout.txt").read_bytes()
    _append({"event": "after", "seq": seq, "utc": _now(), "exit_code": code,
             "wall_s": round(time.monotonic() - t0, 3), "stdout_bytes": len(out),
             "stdout_sha256": hashlib.sha256(out).hexdigest()})  # fmt: skip
    print(json.dumps({"seq": seq, "exit_code": code, "out": out_dir.relative_to(ROOT).as_posix()}))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
