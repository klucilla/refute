"""Block CR, step 7 (#218): store or archive every record left in .cache/v0516, then remove the
whole folder.

    cr_cleanup.py store      # the CLOSE-V0516 text into the repository, byte for byte
    cr_cleanup.py archive    # the run captures and the CQ cleanup capture to the Drive, checked
    cr_cleanup.py remove [--run]

``store`` and ``archive`` refuse a destination that exists. ``archive`` checks each run capture's
SHA-256 against the ``stdout_sha256`` its run log ``after`` line records (the captures have CRLF
line endings, which git would normalize, so they go to the Drive as CLAUDE.md, "Project folder
hygiene", says) and writes the manifest into the repository. ``remove`` refuses unless every
stored and archived copy still matches its source; then it deletes each top-level entry of
``.cache/v0516`` by its literal path through ``scripts/cache_guard.py`` (a folder after a walk that
finds no link), then the empty folder (inside ``.cache``). One JSON line per path.

The other files are not records: the gate's and the Process diet 4 files are already stored in
the repository byte for byte (checked again here); the posted texts (block record, #59 comment,
stop), the commit message, the comment dump, the JUnit files of committed test runs and the small
helper scripts are regenerable or already published.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import stat
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
spec = importlib.util.spec_from_file_location("cache_guard", ROOT / "scripts/cache_guard.py")
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)

BASE = ".cache/v0516"
DOCS = "docs/validation/v0.5.16"
DRIVE = Path("K:/Meu Drive/Pessoal/Projetos/refute/v0516-cache-2026-12-01")
MANIFEST = f"{DOCS}/drive-archive-manifest.json"
STORE = [("close-v0516.md", f"{DOCS}/approvals/CLOSE-V0516.md")]
ALREADY_STORED = [
    ("gate/answer.md", "docs/gates/v0.5.16-review.md"),
    ("gate/prompt.md", "docs/gates/v0.5.16-review-prompt.md"),
    ("pd4-review/process-diet-4-autoclose-draft.md",
     "docs/plans/process-diet-4-draft/process-diet-4-autoclose-draft.md"),
    ("pd4-review/review-answer.md", "docs/plans/process-diet-4-draft/review-answer.md"),
]  # fmt: skip
ARCHIVE = [(f"runs/{s:04d}/{n}", f"runs/{s:04d}/{n}") for s in range(1, 8)
           for n in ("stdout.txt", "stderr.txt")]  # fmt: skip
ARCHIVE.append(("cq-cleanup.jsonl", "cq-cleanup-original-capture.jsonl"))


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


def store() -> int:
    ok = True
    for rel, dest in STORE:
        r = copy(src(rel), ROOT / dest)
        ok &= r["match"]
        emit(source=f"{BASE}/{rel}", stored=dest, **r)
    return 0 if ok else 1


def archive() -> int:
    if not DRIVE.parent.is_dir() or DRIVE.exists():
        raise SystemExit(f"refused: {DRIVE.parent} missing, or {DRIVE} exists already")
    logged = logged_stdout()
    rows = []
    for rel, name in ARCHIVE:
        r = copy(src(rel), DRIVE / name)
        row = {"source": f"{BASE}/{rel}", "destination": str(DRIVE / name), **r}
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
    ok = all(r["match"] for r in rows) and all(r.get("matches_run_log", True) for r in rows)
    return 0 if ok else 1


def intact() -> bool:
    ok = True
    for rel, dest in STORE + ALREADY_STORED:
        ok &= (ROOT / dest).is_file() and sha(ROOT / dest) == sha(src(rel))
    for rel, name in ARCHIVE:
        ok &= (DRIVE / name).is_file() and sha(DRIVE / name) == sha(src(rel))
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
    folder = guard.check(BASE, inside=".cache")
    for entry in sorted(folder.iterdir(), key=lambda q: q.name):
        rel = f"{BASE}/{entry.name}"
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
    if mode == "store":
        return store()
    if mode == "archive":
        return archive()
    if mode == "remove":
        return remove("--run" in sys.argv[2:])
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
