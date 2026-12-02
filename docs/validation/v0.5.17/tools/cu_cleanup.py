"""Block CU, step 6 (#218): archive the records left in .cache/v0517, then remove the whole folder.

    cu_cleanup.py archive          # the pool, the run captures and Codex's event logs to the Drive
    cu_cleanup.py remove [--run]   # the worktree first (git worktree remove), then every entry

``archive`` refuses a destination that exists; it checks the pool's SHA-256 against
``results/check.json`` and each run capture's against the ``stdout_sha256`` of its run log
``after`` line, and writes the manifest into the repository. The pool (64 MB) is above the 5 MB
limit for git; the captures have CRLF line endings, which git would normalize (CLAUDE.md, "Raw
outputs" and "Project folder hygiene"). ``remove`` refuses unless every archived copy and every
copy already stored in the repository still match their sources; it removes the Codex checkout
with ``git worktree remove``, then deletes each top-level entry of ``.cache/v0517`` by its literal
path through ``scripts/cache_guard.py`` (a folder after a walk that finds no link), then the empty
folder (inside ``.cache``). One JSON line per path.

The other files are not records: Codex's prompts and answers are stored in the repository byte for
byte (checked here); the posted texts (block records), the commit messages, the comment dump, the
JUnit files of committed test runs and a small helper are regenerable or already published.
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

BASE = ".cache/v0517"
DOCS = "docs/validation/v0.5.17"
DRIVE = Path("K:/Meu Drive/Pessoal/Projetos/refute/v0517-cache-2026-12-02")
MANIFEST = f"{DOCS}/drive-archive-manifest.json"
WORKTREE = f"{BASE}/codex-cu-checkout"
ARCHIVE = [("pool.npz", "pool.npz")]
ARCHIVE += [(f"runs/{s:04d}/{n}", f"runs/{s:04d}/{n}") for s in range(1, 9)
            for n in ("stdout.txt", "stderr.txt")]  # fmt: skip
EVENTS = ["codex-d1", "codex-d1-r2", "codex-d1-r3", "codex-d1-r4", "codex-d1-r5", "codex-d1-r6",
          "codex-pool", "codex-final", "codex-cu"]  # fmt: skip
ARCHIVE += [(f"{e}-events.jsonl", f"codex-events/{e}-events.jsonl") for e in EVENTS]
STORED = []
_D1 = {"codex-d1": "codex-r1", "codex-d1-r2": "codex-r2", "codex-d1-r3": "codex-r3",
       "codex-d1-r4": "codex-r4", "codex-d1-r5": "codex-r5", "codex-d1-r6": "codex-r6"}  # fmt: skip
for _src, _dst in _D1.items():
    STORED += [(f"{_src}-{k}.md", f"{DOCS}/d1/{_dst}/{k}.md") for k in ("prompt", "answer")]
STORED += [(f"codex-final-{k}.md", f"{DOCS}/codex-final/{k}.md") for k in ("prompt", "answer")]
STORED += [(f"codex-pool-{k}.md", f"docs/plans/v0.5.17-pool-rule-codex-r1/{k}.md")
           for k in ("prompt", "answer")]  # fmt: skip
STORED += [(f"codex-cu-{k}.md", f"{DOCS}/codex-cu/{k}.md") for k in ("prompt", "answer")]


def emit(**kw) -> None:
    print(json.dumps(kw), flush=True)


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def src(rel: str) -> Path:
    return guard.check(f"{BASE}/{rel}", inside=BASE)


def copy(a: Path, b: Path) -> dict:
    if b.exists():
        raise SystemExit(f"refused: {b} exists already")
    before = sha(a)
    b.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(a, b)
    return {"bytes": b.stat().st_size, "sha256": sha(b), "match": before == sha(a) == sha(b)}


def logged_stdout() -> dict[int, str]:
    lines = (ROOT / DOCS / "run-log.jsonl").read_text("utf-8").splitlines()
    entries = [json.loads(x) for x in lines if x.strip()]
    return {e["seq"]: e.get("stdout_sha256") for e in entries if e.get("event") == "after"}


def archive() -> int:
    if not DRIVE.parent.is_dir() or DRIVE.exists():
        raise SystemExit(f"refused: {DRIVE.parent} missing, or {DRIVE} exists already")
    logged = logged_stdout()
    pool_want = json.loads((ROOT / DOCS / "results/check.json").read_text("utf-8"))["pool_sha256"]
    rows = []
    for rel, name in ARCHIVE:
        r = copy(src(rel), DRIVE / name)
        row = {"source": f"{BASE}/{rel}", "destination": str(DRIVE / name), **r}
        if rel == "pool.npz":
            row["check_json_pool_sha256"] = pool_want
            row["matches_check_json"] = pool_want == r["sha256"]
        if rel.startswith("runs/") and rel.endswith("stdout.txt"):
            seq = int(rel.split("/")[1])
            row["run_log_stdout_sha256"] = logged.get(seq)
            row["matches_run_log"] = logged.get(seq) == r["sha256"]
        rows.append(row)
        emit(**row)
    out = ROOT / MANIFEST
    if out.exists():
        raise SystemExit(f"refused: {out} exists")
    out.write_text(json.dumps({"drive_folder": str(DRIVE), "files": rows}, indent=1) + "\n",
                   encoding="utf-8", newline="\n")  # fmt: skip
    ok = all(r["match"] for r in rows)
    ok = ok and all(r.get("matches_run_log", True) and r.get("matches_check_json", True)
                    for r in rows)  # fmt: skip
    return 0 if ok else 1


def intact() -> bool:
    ok = True
    for rel, dest in STORED:
        good = (ROOT / dest).is_file() and sha(ROOT / dest) == sha(src(rel))
        if not good:
            emit(check=rel, stored=dest, match=False)
        ok &= good
    for rel, name in ARCHIVE:
        good = (DRIVE / name).is_file() and sha(DRIVE / name) == sha(src(rel))
        if not good:
            emit(check=rel, archived=str(DRIVE / name), match=False)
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
    wt = guard.check(WORKTREE, inside=BASE)
    if wt.exists():
        if run:
            subprocess.run(["git", "worktree", "remove", str(wt)], cwd=ROOT, check=True)
        emit(path=WORKTREE, action="git worktree remove" if run else "would git worktree remove",
             gone=not wt.exists())  # fmt: skip
    folder = guard.check(BASE, inside=".cache")
    for entry in sorted(folder.iterdir(), key=lambda q: q.name):
        rel = f"{BASE}/{entry.name}"
        if rel == WORKTREE:  # still present only in a dry run
            continue
        p = guard.check(rel, inside=BASE)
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
    emit(path=BASE, action="rmdir" if run else "would rmdir", gone=not folder.exists())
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
