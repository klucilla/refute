"""Block CQ: remove the working files of blocks CP and CQ once their records are stored.

    cq_cleanup.py [--run]   # dry run by default

Every path is a literal one inside ``.cache`` and goes through ``scripts/cache_guard.py`` (no
link, junction or reparse point on any component, exact case, no 8.3 name). The Codex
review checkout is removed with ``git worktree remove --force``. Kept: ``.cache/v0516/runs`` (each
run's captured output, whose SHA-256 the run log records; the phase is open) and anything not
listed (``.cache/v0516/pd4-review`` is not this session's and is not touched). Prints one JSON line
per path.
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
spec = importlib.util.spec_from_file_location("cache_guard", ROOT / "scripts/cache_guard.py")
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)

WORKTREE = ".cache/v0516/codex-round-checkout"
CP_FILES = (
    "blob_sha.py", "codex-answer.md", "codex-events-copy.jsonl", "codex-events.jsonl",
    "codex-prompt.md", "cp-record.md", "fetch_comments.py", "i224.md", "issue_md.py",
    "json_shape.py", "junit-links.out.err.txt", "junit-links.out.txt", "junit-links.xml",
    "junit-links2.out.err.txt", "junit-links2.out.txt", "junit-links2.xml", "msg-draft.txt",
    "msg-r1.txt",
)  # fmt: skip
V0516_FILES = (
    "c218.json", "codex-d1-answer.md", "codex-d1-events-copy.jsonl", "codex-d1-events.jsonl",
    "codex-d1-prompt.md", "codex-round-answer.md", "codex-round-events.jsonl",
    "codex-round-events-copy.jsonl", "codex-round-prompt.md", "cq-record.md", "json_get.py",
    "junit-cq.out.err.txt", "junit-cq.out.txt", "junit-cq.xml", "junit-open.out.err.txt",
    "junit-open.out.txt", "junit-open.xml", "msg-d1r2.txt", "msg-d1rec.txt", "msg-d1run.txt",
    "msg-header.txt", "msg-open.txt", "msg-report.txt", "msg-spec.txt", "msg-round.txt",
    "open-v0516.md",
)  # fmt: skip


def emit(**kw) -> None:
    print(json.dumps(kw), flush=True)


def main() -> int:
    run = "--run" in sys.argv[1:]
    wt = guard.check(WORKTREE, inside=".cache/v0516")
    if wt.exists():
        if run:
            r = subprocess.run(["git", "worktree", "remove", "--force", WORKTREE], cwd=ROOT,
                               capture_output=True, text=True)  # fmt: skip
            emit(path=WORKTREE, action="git worktree remove", exit=r.returncode,
                 gone=not wt.exists())  # fmt: skip
        else:
            emit(path=WORKTREE, action="would git worktree remove")
    for base, names in ((".cache/cp", CP_FILES), (".cache/v0516", V0516_FILES)):
        for name in names:
            rel = f"{base}/{name}"
            p = guard.check(rel, inside=base)
            if not p.exists():
                emit(path=rel, action="absent")
                continue
            if not p.is_file() or guard.is_link(p):
                emit(path=rel, action="refused", reason="not a plain file")
                continue
            if run:
                p.unlink()
            emit(path=rel, action="unlink" if run else "would unlink", gone=not p.exists())
    cp = guard.check(".cache/cp", inside=".cache")
    if cp.exists() and not any(cp.iterdir()):
        if run:
            cp.rmdir()
        emit(path=".cache/cp", action="rmdir" if run else "would rmdir", gone=not cp.exists())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
