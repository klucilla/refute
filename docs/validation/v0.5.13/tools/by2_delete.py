"""BY2 (#218, block BY, item 2): delete the adviser's source folder of the three reviews from
``.cache`` after they were stored, by literal path with a prefix guard.

    by2_delete.py check | delete

The folder ``.cache/v0514/adviser-reviews-2026-11-30`` and its four files are literals below.
Each file is deleted only if it is byte-equal to the stored copy committed at ``HEAD`` under
``docs/plans/direction-2026-11-30/``; then the folder is removed if it is empty. Guards for every
path: inside ``.cache`` (resolved), not ``.cache`` itself, not inside ``.cache/v0513/runs``, not a
link or junction, and not tracked by git. ``check`` deletes nothing. Prints one JSON object.
Offline.
"""

from __future__ import annotations

import hashlib
import json
import os
import stat
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
CACHE = (ROOT / ".cache").resolve()
RUNS = (ROOT / ".cache/v0513/runs").resolve()
FOLDER = ".cache/v0514/adviser-reviews-2026-11-30"
STORED = "docs/plans/direction-2026-11-30"
NAMES = (
    "RECORD.md",
    "charter-review-answer.md",
    "strategy-review-answer.md",
    "gates-review-answer.md",
)


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=False)  # noqa: S603,S607


def _is_link(p: Path) -> bool:
    try:
        st = os.lstat(p)
    except OSError:
        return False
    attrs = getattr(st, "st_file_attributes", 0)
    return stat.S_ISLNK(st.st_mode) or bool(attrs & 0x400)


def _guard(rel: str) -> str | None:
    p = ROOT / rel
    if _is_link(p) or _is_link(p.parent):
        return "a link or junction"
    r = p.resolve()
    if CACHE not in r.parents:
        return "outside .cache"
    if r == RUNS or RUNS in r.parents:
        return "inside the meter's runs folder"
    if _git("ls-files", "--", rel).stdout.strip():
        return "tracked by git"
    if not p.is_file():
        return "not a file"
    return None


def _plan() -> list[dict]:
    rows = []
    for name in NAMES:
        rel = f"{FOLDER}/{name}"
        row = {"path": rel}
        why = _guard(rel)
        if why is None:
            data = (ROOT / rel).read_bytes()
            sha = hashlib.sha256(data).hexdigest()
            blob = _git("show", f"HEAD:{STORED}/{name}")
            row |= {"bytes": len(data), "sha256": sha}
            if blob.returncode != 0 or hashlib.sha256(blob.stdout).hexdigest() != sha:
                why = "not byte-equal to the stored copy at HEAD"
        row["reason_kept"] = why
        rows.append(row)
    return rows


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) == 2 else ""
    if mode not in ("check", "delete"):
        print(json.dumps({"ok": False, "error": "usage: by2_delete.py check|delete"}))
        return 2
    rows = _plan()
    deleted = 0
    folder_removed = False
    if mode == "delete":
        for row in rows:
            if row["reason_kept"] is not None or _guard(row["path"]) is not None:
                row["deleted"] = False
                continue
            (ROOT / row["path"]).unlink()
            deleted += row["bytes"]
            row["deleted"] = True
        folder = ROOT / FOLDER
        if (
            folder.is_dir()
            and not _is_link(folder)
            and CACHE in folder.resolve().parents
            and not any(folder.iterdir())
        ):
            folder.rmdir()
            folder_removed = True
    out = {
        "mode": mode,
        "targets": rows,
        "deleted_bytes": deleted,
        "folder_removed": folder_removed,
        "head": _git("rev-parse", "HEAD").stdout.decode().strip(),
        "ok": True,
    }
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
