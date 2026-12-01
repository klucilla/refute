"""Block CO, step 4 (#218): store the records left in .cache/v0515, archive what git cannot hold,
then delete .cache/v0515.

    co_cleanup.py store     # copies the records into the repository, byte for byte, hash-checked
    co_cleanup.py archive   # copies the full CI logs, the logged run's stdout and stderr and the
                            # session's helper scripts to the Drive, hash-checked; writes the
                            # manifest into the repository
    co_cleanup.py remove    # dry run: lists what would be deleted
    co_cleanup.py remove --run

``store`` and ``archive`` refuse a destination that exists. ``remove`` refuses to run unless every
stored and archived copy still matches its source's SHA-256. Every path it deletes goes through
``scripts/cache_guard.py`` (inside ".cache/v0515": no link, junction or reparse point on any
component, exact case, no 8.3 name): each top-level entry by its literal path (a file with unlink;
a folder after a walk that finds no link, with shutil.rmtree), then the empty folder itself
(inside ".cache"). It prints one JSON line per path.

The full CI logs cannot be committed (they hold the privacy check's own test ids, which
``scripts/commit_checked.py`` refuses), and the run's stdout has CRLF line endings, which git
would normalize (``.gitattributes``: ``* text=auto eol=lf``), changing its bytes; the helper
scripts are not lint-clean, and the commit check would refuse them as they are; those go to the
Drive, as CLAUDE.md, "Project folder hygiene", says for what has value and stays out of git.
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

BASE = ".cache/v0515"
DOCS = "docs/validation/v0.5.15"
DRIVE = Path("K:/Meu Drive/Pessoal/Projetos/refute/v0515-cache-2026-12-01")
MANIFEST = f"{DOCS}/drive-archive-manifest.json"

# (source in .cache/v0515, destination in the repository)
STORE = [
    ("demo-run-1/report.md", f"{DOCS}/demo-run-1/report.md"),
    ("demo-run-1/report.html", f"{DOCS}/demo-run-1/report.html"),
    *[
        (f"demo-run-1/{s}/plots/odd_even.png", f"{DOCS}/demo-run-1/{s}/plots/odd_even.png")
        for s in ("planet", "eb_secondary", "eb_odd_even", "blend", "noise")
    ],
    ("end-v0515.md", f"{DOCS}/approvals/END-V0515.md"),
    ("close-v0515.md", f"{DOCS}/approvals/CLOSE-V0515.md"),
]
# The session's small helper scripts (CI listing, log reading, hashing): not lint-clean, so they
# cannot enter git byte for byte; archived.
HELPERS = (
    "blob_sha.py",
    "ci_demo_time.py",
    "ci_list.py",
    "ci_state.py",
    "eol.py",
    "fetch_comments.py",
    "file_sha.py",
    "job_log.py",
    "junit_skips.py",
    "wait_rest.ps1",
    "wait_rest.py",
)
# (source in .cache/v0515, name in the Drive folder)
ARCHIVE = [
    ("job-142825011284.log", "job-142825011284.log"),
    ("job-142800966391.log", "job-142800966391.log"),
    ("runs/0001/stdout.txt", "run-0001-stdout.txt"),
    ("runs/0001/stderr.txt", "run-0001-stderr.txt"),
    *[(name, f"helpers/{name}") for name in HELPERS],
]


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
    after_a, after_b = sha(a), sha(b)
    return {"bytes": b.stat().st_size, "sha256": after_b, "match": before == after_a == after_b}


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
    rows = []
    for rel, name in ARCHIVE:
        r = copy(src(rel), DRIVE / name)
        rows.append({"source": f"{BASE}/{rel}", "destination": str(DRIVE / name), **r})
        emit(**rows[-1])
    out = ROOT / MANIFEST
    if out.exists():
        raise SystemExit(f"refused: {out} exists already")
    out.write_text(json.dumps({"drive_folder": str(DRIVE), "files": rows}, indent=1) + "\n",
                   encoding="utf-8", newline="\n")  # fmt: skip
    return 0 if all(r["match"] for r in rows) else 1


def copies_intact() -> bool:
    ok = True
    for rel, dest in STORE:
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
    if not copies_intact():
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
        links = links_under(p)
        if links:
            emit(path=rel, action="refused", links=[str(q) for q in links])
            return 1
        if run:
            shutil.rmtree(p)
        emit(path=rel, action="rmtree" if run else "would rmtree", gone=not p.exists())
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
