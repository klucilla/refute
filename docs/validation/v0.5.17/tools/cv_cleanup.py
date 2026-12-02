"""Block CV, step 6 (#218): archive Codex's event log of the revision-3 check, then remove
``.cache/v0517gate`` and ``.cache/v0517cv`` (``.cache/v0517`` is already gone, block CU).

    cv_cleanup.py archive          # the event log to the Drive, with its manifest
    cv_cleanup.py remove [--run]   # the worktree first (git worktree remove), then every entry

``archive`` refuses a destination that exists and records the length of the bytes read back (not
``stat()``, which the Drive reported wrongly for ``pool.npz`` in block CU: the gate's finding B2).
The event log has CRLF line endings, which git would normalize, so it goes to the Drive. ``remove``
refuses unless every stored copy in the repository and the archived copy still match their
sources; it removes the Codex checkout with ``git worktree remove``, then deletes each top-level
entry of the two folders by its literal path through ``scripts/cache_guard.py`` (a folder after a
walk that finds no link), then each empty folder. One JSON line per path.

The other files are not records: the gate's answer and prompt and Codex's prompt and answer are
stored byte for byte in the repository (checked here); the rest are the agent's working files
(comment drafts, commit messages, JUnit outputs, helper scripts, the fetched close comment, which
is on GitHub).
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
spec = importlib.util.spec_from_file_location("cache_guard", ROOT / "scripts/cache_guard.py")
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)

BASES = [".cache/v0517gate", ".cache/v0517cv"]
DOCS = "docs/validation/v0.5.17"
DRIVE = Path("K:/Meu Drive/Pessoal/Projetos/refute/v0517-cache-2026-12-02")
MANIFEST = f"{DOCS}/drive-archive-manifest-cv.json"
WORKTREE = ".cache/v0517cv/codex-check-checkout"
ARCHIVE = [(".cache/v0517cv/codex-check-events.jsonl", "codex-events/codex-cv-events.jsonl")]
STORED = [
    (".cache/v0517gate/answer.md", "docs/gates/v0.5.17-review.md"),
    (".cache/v0517cv/prompt.md", "docs/gates/v0.5.17-review-prompt.md"),
    (".cache/v0517cv/codex-check-prompt.md", f"{DOCS}/codex-cv/prompt.md"),
    (".cache/v0517cv/codex-check-answer.md", f"{DOCS}/codex-cv/answer.md"),
]


def emit(**kw) -> None:
    print(json.dumps(kw), flush=True)


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def src(rel: str) -> Path:
    base = next(b for b in BASES if rel.startswith(b + "/"))
    return guard.check(rel, inside=base)


def archive() -> int:
    rows = []
    for rel, name in ARCHIVE:
        a, b = src(rel), DRIVE / name
        if not DRIVE.is_dir() or b.exists():
            raise SystemExit(f"refused: {DRIVE} missing, or {b} exists already")
        before = sha(a)
        b.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(a, b)
        data = b.read_bytes()
        row = {"source": rel, "destination": str(b), "bytes": len(data),
               "sha256": hashlib.sha256(data).hexdigest()}  # fmt: skip
        row["match"] = before == sha(a) == row["sha256"]
        rows.append(row)
        emit(**row)
    out = ROOT / MANIFEST
    if out.exists():
        raise SystemExit(f"refused: {out} exists")
    out.write_text(json.dumps({"drive_folder": str(DRIVE), "files": rows}, indent=1) + "\n",
                   encoding="utf-8", newline="\n")  # fmt: skip
    return 0 if all(r["match"] for r in rows) else 1


def intact() -> bool:
    ok = True
    for rel, dest in STORED:
        good = (ROOT / dest).is_file() and sha(ROOT / dest) == sha(src(rel))
        emit(check=rel, stored=dest, match=good)
        ok &= good
    for rel, name in ARCHIVE:
        good = (DRIVE / name).is_file() and sha(DRIVE / name) == sha(src(rel))
        emit(check=rel, archived=str(DRIVE / name), match=good)
        ok &= good
    return ok


def links_under(folder: Path) -> list[Path]:
    found, stack = [], [folder]
    while stack:
        with os.scandir(stack.pop()) as it:
            for entry in it:
                p = Path(entry.path)
                if guard.is_link(p):
                    found.append(p)
                elif stat.S_ISDIR(os.lstat(p).st_mode):
                    stack.append(p)
    return found


def remove(run: bool) -> int:
    if not intact():
        emit(action="refused", reason="a stored or archived copy is missing or differs")
        return 1
    wt = guard.check(WORKTREE, inside=".cache/v0517cv")
    if wt.exists():
        if run:
            subprocess.run(["git", "worktree", "remove", str(wt)], cwd=ROOT, check=True)
        emit(path=WORKTREE, action="git worktree remove" if run else "would git worktree remove",
             gone=not wt.exists())  # fmt: skip
    for base in BASES:
        folder = guard.check(base, inside=".cache")
        for entry in sorted(folder.iterdir(), key=lambda q: q.name):
            rel = f"{base}/{entry.name}"
            if rel == WORKTREE:  # still present only in a dry run
                continue
            p = guard.check(rel, inside=base)
            if p.is_file() and not guard.is_link(p):
                if run:
                    p.unlink()
                emit(path=rel, action="unlink" if run else "would unlink", gone=not p.exists())
                continue
            if links_under(p):
                emit(path=rel, action="refused", reason="a link inside")
                return 1
            inside = sorted(q.relative_to(ROOT).as_posix() for q in p.rglob("*") if q.is_file())
            if run:
                shutil.rmtree(p)
            emit(path=rel, action="rmtree" if run else "would rmtree", files=inside,
                 gone=not p.exists())  # fmt: skip
        if run:
            folder.rmdir()
        emit(path=base, action="rmdir" if run else "would rmdir", gone=not folder.exists())
    return 0


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "archive":
        return archive()
    if mode == "remove":
        return remove("--run" in sys.argv[2:])
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
