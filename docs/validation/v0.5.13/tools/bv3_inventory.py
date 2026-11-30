"""BV3 (#218, block BV, item 3): a read-only inventory of ``.cache`` for the end-of-phase cleanup.

    bv3_inventory.py

It lists, with file counts and bytes:
- every top-level entry of ``.cache``;
- the children of every top-level directory whose name starts with ``v0513``;
- every directory under ``.cache`` (to depth 4) that is a git worktree (it holds a ``.git`` file)
  or a Python environment (it holds ``pyvenv.cfg``).

It follows no link or junction and changes nothing. Paths are relative to the repository root.
Prints one JSON object. Offline.
"""

from __future__ import annotations

import json
import os
import stat
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
CACHE = ROOT / ".cache"
MARKER_DEPTH = 4


def _is_link(p: Path) -> bool:
    try:
        st = os.lstat(p)
    except OSError:
        return False
    if stat.S_ISLNK(st.st_mode):
        return True
    attrs = getattr(st, "st_file_attributes", 0)
    return bool(attrs & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))


def _measure(p: Path) -> dict:
    files = 0
    size = 0
    newest = 0.0
    errors = 0
    if _is_link(p):
        return {"files": 0, "bytes": 0, "newest_utc": None, "link": True, "errors": 0}
    if p.is_file():
        st = os.lstat(p)
        return {"files": 1, "bytes": st.st_size,
                "newest_utc": _utc(st.st_mtime), "link": False, "errors": 0}  # fmt: skip
    for dirpath, dirnames, filenames in os.walk(p, followlinks=False, onerror=lambda e: None):
        keep = []
        for d in dirnames:
            if _is_link(Path(dirpath) / d):
                continue
            keep.append(d)
        dirnames[:] = keep
        for f in filenames:
            fp = Path(dirpath) / f
            try:
                st = os.lstat(fp)
            except OSError:
                errors += 1
                continue
            files += 1
            size += st.st_size
            newest = max(newest, st.st_mtime)
    return {"files": files, "bytes": size, "newest_utc": _utc(newest) if newest else None,
            "link": False, "errors": errors}  # fmt: skip


def _utc(t: float) -> str:
    return datetime.fromtimestamp(t, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def _row(p: Path) -> dict:
    row = {"path": _rel(p), "kind": "dir" if p.is_dir() else "file"}
    row.update(_measure(p))
    if p.is_dir() and not row["link"]:
        row["worktree"] = (p / ".git").is_file()
        row["venv"] = (p / "pyvenv.cfg").is_file()
    return row


def _markers() -> list[dict]:
    found = []
    base_depth = len(CACHE.parts)
    for dirpath, dirnames, filenames in os.walk(CACHE, followlinks=False, onerror=lambda e: None):
        here = Path(dirpath)
        depth = len(here.parts) - base_depth
        dirnames[:] = [d for d in dirnames if not _is_link(here / d)]
        if depth >= MARKER_DEPTH:
            dirnames[:] = []
        kind = None
        if ".git" in filenames:
            kind = "worktree"
        elif "pyvenv.cfg" in filenames:
            kind = "venv"
        if kind:
            row = {"path": _rel(here), "marker": kind}
            row.update(_measure(here))
            found.append(row)
            dirnames[:] = []
    return found


def main() -> int:
    top = sorted(CACHE.iterdir(), key=lambda x: x.name.lower())
    top_rows = [_row(p) for p in top]
    v0513 = []
    for p in top:
        if p.is_dir() and p.name.lower().startswith("v0513") and not _is_link(p):
            for c in sorted(p.iterdir(), key=lambda x: x.name.lower()):
                v0513.append(_row(c))
    out = {"cache_top": top_rows, "v0513_children": v0513, "markers": _markers()}
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
