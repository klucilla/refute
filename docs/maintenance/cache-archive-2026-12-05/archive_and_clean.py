"""v0.5.19 block DR (CLOSE-V0519, #218 comment 7429470983; block DR step 6; #224): the cleanup of
the v0.5.19 working folders .cache/v0519gate and .cache/v0519dq after the closing commit.

- ``archive <name> <folder>...``: every file of the named folders (each ``.cache/v0519<xx>``) is
  copied to the Drive (K:/Meu Drive/Pessoal/Projetos/refute/cache-archive-2026-12-05/<path below
  .cache>), with the SHA-256 of source and destination checked. One manifest per call goes to the
  Drive and to docs/maintenance/cache-archive-2026-12-05/manifest-<name>.json, and this script is
  copied next to it on the Drive.
- ``clean <name>``: only if every row of that manifest matches and the Drive copy of the manifest
  is identical; each archived file is hashed again (it must still be the archived bytes), then
  deleted by literal path, with a guard that it is inside one of the manifest's folders and that no
  component from .cache down is a link or a junction. Empty folders are then removed. Every deleted
  path is logged with its size and SHA-256 in
  docs/maintenance/cache-archive-2026-12-05/deleted-<name>.json.

Adapted from docs/maintenance/cache-archive-2026-12-04/archive_and_clean.py (block DQ); these two
folders hold no regenerable path, so everything is archived. No scientific data is read; the files
are copied and hashed as bytes. Labels: ``exploratory``, ``method_status: not_validated``.

    archive_and_clean.py archive <name> <folder>...
    archive_and_clean.py clean <name>
"""

import hashlib
import json
import os
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CACHE = ROOT / ".cache"
HERE = ROOT / "docs" / "maintenance" / "cache-archive-2026-12-05"
DRIVE = Path("K:/Meu Drive/Pessoal/Projetos/refute/cache-archive-2026-12-05")
ALLOWED = ("v0519gate", "v0519dq")


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def check_folder(f: str) -> Path:
    if f not in ALLOWED:
        raise SystemExit(f"refused: {f} is not one of {ALLOWED}")
    base = CACHE / f
    if not base.is_dir() or base.is_symlink() or base.is_junction():
        raise SystemExit(f"refused: {base} is not a plain folder")
    return base


def guarded(rel: str, folders: list[str]) -> Path:
    """The literal path, inside one of the folders, with no link or junction from .cache down."""
    p = Path(os.path.abspath(ROOT / rel))
    roots = [Path(os.path.abspath(CACHE / f)) for f in folders]
    if not any(r in p.parents for r in roots):
        raise SystemExit(f"refused: {rel} is not inside {folders}")
    q = p
    while q != CACHE:
        if q.is_symlink() or q.is_junction():
            raise SystemExit(f"refused: a link or junction on {rel}")
        q = q.parent
    return p


def listing(folders: list[str]) -> list[str]:
    out = []
    for f in folders:
        for p in check_folder(f).rglob("*"):
            rel = p.relative_to(ROOT).as_posix()
            if p.is_symlink() or p.is_junction():
                raise SystemExit(f"refused: a link or junction at {rel}")
            if p.is_file():
                out.append(rel)
    return sorted(out)


def archive(name: str, folders: list[str]) -> None:
    rows = []
    for rel in listing(folders):
        src = guarded(rel, folders)
        dst = DRIVE / rel.removeprefix(".cache/")
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        a, b = sha(src), sha(dst)
        rows.append(
            {
                "source": rel,
                "bytes": src.stat().st_size,
                "source_sha256": a,
                "destination": dst.as_posix(),
                "destination_sha256": b,
                "match": a == b,
            }
        )
    doc = {
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "decision": "CLOSE-V0519, #218 comment 7429470983; block DR step 6",
        "name": name,
        "folders": [f".cache/{f}" for f in folders],
        "files": len(rows),
        "bytes": sum(r["bytes"] for r in rows),
        "all_match": all(r["match"] for r in rows),
        "rows": rows,
    }
    text = json.dumps(doc, indent=1) + "\n"
    HERE.mkdir(parents=True, exist_ok=True)
    (HERE / f"manifest-{name}.json").write_text(text, "utf-8", newline="\n")
    DRIVE.mkdir(parents=True, exist_ok=True)
    (DRIVE / f"manifest-{name}.json").write_text(text, "utf-8", newline="\n")
    shutil.copyfile(Path(__file__), DRIVE / "archive_and_clean.py")
    print(json.dumps({k: doc[k] for k in ("name", "files", "bytes", "all_match")}))


def clean(name: str) -> None:
    m = json.loads((HERE / f"manifest-{name}.json").read_text("utf-8"))
    if not m["all_match"]:
        raise SystemExit("refused: the archive manifest does not match")
    if json.loads((DRIVE / f"manifest-{name}.json").read_text("utf-8")) != m:
        raise SystemExit("refused: the Drive manifest differs from the local one")
    folders = [f.removeprefix(".cache/") for f in m["folders"]]
    now = listing(folders)
    archived = {r["source"]: r for r in m["rows"]}
    extra = sorted(set(now) - set(archived))
    if extra:
        raise SystemExit(f"refused: {len(extra)} files are not in the archive, e.g. {extra[:3]}")
    entries, freed = [], 0
    for rel in now:
        p = guarded(rel, folders)
        r = archived[rel]
        digest = sha(p)
        if digest != r["source_sha256"] or digest != r["destination_sha256"]:
            raise SystemExit(f"refused: {rel} changed since it was archived")
        if sha(Path(r["destination"])) != digest:
            raise SystemExit(f"refused: the Drive copy of {rel} no longer matches")
        size = p.stat().st_size
        p.unlink()
        freed += size
        entries.append(
            {"path": rel, "bytes": size, "sha256": digest, "status": "deleted (archived)"}
        )
    removed = []
    for f in folders:
        base = CACHE / f
        dirs = sorted((d for d in base.rglob("*") if d.is_dir()), key=lambda d: -len(d.parts))
        for d in [*dirs, base]:
            if d.exists() and not any(d.iterdir()):
                d.rmdir()
                removed.append(d.relative_to(ROOT).as_posix() + "/")
    log = {
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "name": name,
        "files_deleted": len(entries),
        "bytes_deleted": freed,
        "folders_removed": removed,
        "entries": entries,
    }
    (HERE / f"deleted-{name}.json").write_text(
        json.dumps(log, indent=1) + "\n", "utf-8", newline="\n"
    )
    print(
        json.dumps(
            {"name": name, "entries": len(entries), "bytes": freed, "folders_removed": len(removed)}
        )
    )


if __name__ == "__main__":
    if sys.argv[1] == "archive":
        archive(sys.argv[2], sys.argv[3:])
    elif sys.argv[1] == "clean":
        clean(sys.argv[2])
    else:
        raise SystemExit("usage: archive <name> <folder>... | clean <name>")
