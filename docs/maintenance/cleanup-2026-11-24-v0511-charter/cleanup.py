"""The cleanup of .cache/r1124e and .cache/v0511 (the maintainer's decision of 2026-11-24 received
at 19:33 local, #218 comment 7146372481, item 5).

- .cache/r1124e: the working folder of the stop on the site's approval (commit messages, comment
  drafts, the site checks' scripts, logs and JUnit files).
- .cache/v0511: the draft charter's review (charter-review/) and the round on the v0.5.11 charter
  (round2/). Their prompts, answers, draft and cover are stored unchanged in
  docs/plans/v0.5.11-consensus/; the event files, standard output and process id are not.

Run once from the project's virtual environment:

    .venv/Scripts/python.exe docs/maintenance/cleanup-2026-11-24-v0511-charter/cleanup.py

Every file is hashed, copied to the Drive
(K:/Meu Drive/Pessoal/Projetos/refute/cache-archive-2026-11-24-v0511-charter/<folder>/...) and
checked there. Only if every copy matches are the files deleted, by literal path, with the guard
of scripts/cache_guard.py (inside one of the two folders; no link, junction or reparse point on
any component from the root down; the resolved .cache inside the root; #59, finding 1); then the
empty folders are removed, each through the same guard.

Writes record.json here: the files with their SHA-256, the Drive copies and the deletions.
"""

import hashlib
import importlib.util
import json
import shutil
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CACHE = ROOT / ".cache"
FOLDERS = ("r1124e", "v0511")
BASES = tuple(f".cache/{f}" for f in FOLDERS)
DRIVE = Path("K:/Meu Drive/Pessoal/Projetos/refute/cache-archive-2026-11-24-v0511-charter")
OUT = Path(__file__).resolve().parent / "record.json"


def _load_cache_guard():
    spec = importlib.util.spec_from_file_location("cache_guard", ROOT / "scripts/cache_guard.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


cache_guard = _load_cache_guard()


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def guarded(p: Path, allow_base: bool = False) -> Path:
    try:
        return cache_guard.check(p, inside=BASES, allow_base=allow_base)
    except cache_guard.RefusedError as error:
        raise SystemExit(f"refused: {error}") from None


def main() -> int:
    if CACHE.is_symlink() or CACHE.is_junction():
        raise SystemExit("refused: .cache is a link or a junction")
    rows = []
    for f in FOLDERS:
        base = CACHE / f
        if base.is_symlink() or base.is_junction():
            raise SystemExit(f"refused: {base} is a link or a junction")
        for p in sorted(base.rglob("*")):
            if p.is_symlink() or p.is_junction():
                raise SystemExit(f"refused: a link or junction at {p}")
            if p.is_file():
                src = guarded(p)
                rel = src.relative_to(CACHE).as_posix()
                dst = DRIVE / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, dst)
                a, b = sha(src), sha(dst)
                rows.append(
                    {
                        "path": ".cache/" + rel,
                        "bytes": src.stat().st_size,
                        "sha256": a,
                        "destination_sha256": b,
                        "match": a == b,
                    }
                )
    if not rows:
        raise SystemExit("refused: no file found; nothing deleted")
    if not all(r["match"] for r in rows):
        raise SystemExit("refused: a Drive copy does not match; nothing deleted")
    for r in rows:
        p = guarded(ROOT / r["path"])
        if sha(p) != r["sha256"]:
            raise SystemExit(f"refused: {r['path']} changed")
        p.unlink()
        r["status"] = "deleted, archived"
    removed = []
    for f in FOLDERS:
        base = CACHE / f
        for d in sorted((d for d in base.rglob("*") if d.is_dir()), key=lambda d: -len(d.parts)):
            if not any(d.iterdir()):
                guarded(d).rmdir()
        if base.exists() and not any(base.iterdir()):
            guarded(base, allow_base=True).rmdir()
            removed.append(".cache/" + f + "/")
    doc = {
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "decision": "#218, comment 7146372481, item 5",
        "drive": DRIVE.as_posix(),
        "files": len(rows),
        "bytes": sum(r["bytes"] for r in rows),
        "all_match": all(r["match"] for r in rows),
        "folders_removed": removed,
        "rows": rows,
    }
    OUT.write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n")
    (DRIVE / "MANIFEST-sha256.json").write_text(json.dumps(doc, indent=1) + "\n", "utf-8")
    shutil.copyfile(Path(__file__), DRIVE / "cleanup.py")
    print(json.dumps({k: doc[k] for k in ("files", "bytes", "all_match", "folders_removed")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
