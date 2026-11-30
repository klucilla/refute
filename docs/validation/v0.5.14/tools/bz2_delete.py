"""BZ2 (#218, block BZ, item 2 (a)): delete the source of the two-lanes blind review from ``.cache``
after it was stored, by literal path with a prefix guard.

    bz2_delete.py check | delete

The file ``.cache/v0514/two-lanes-blind-review/answer.md`` is deleted only if it is byte-equal to
the copy committed at ``HEAD`` as ``docs/plans/two-lanes-blind-review/answer.md``; its folder is
then removed if empty. Guards: inside ``.cache`` (resolved), not ``.cache`` itself, not a link or
junction, not tracked by git. ``check`` deletes nothing. Prints one JSON object. Offline.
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
TARGET = ".cache/v0514/two-lanes-blind-review/answer.md"
STORED = "docs/plans/two-lanes-blind-review/answer.md"


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=False)  # noqa: S603,S607


def _is_link(p: Path) -> bool:
    try:
        st = os.lstat(p)
    except OSError:
        return False
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st, "st_file_attributes", 0) & 0x400)


def _problem() -> str | None:
    p = ROOT / TARGET
    if _is_link(p) or _is_link(p.parent):
        return "a link or junction"
    if CACHE not in p.resolve().parents:
        return "outside .cache"
    if _git("ls-files", "--", TARGET).stdout.strip():
        return "tracked by git"
    if not p.is_file():
        return "not a file"
    blob = _git("show", f"HEAD:{STORED}")
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    if blob.returncode != 0 or hashlib.sha256(blob.stdout).hexdigest() != sha:
        return "not byte-equal to the stored copy at HEAD"
    return None


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) == 2 else ""
    if mode not in ("check", "delete"):
        print(json.dumps({"ok": False, "error": "usage: bz2_delete.py check|delete"}))
        return 2
    why = _problem()
    out = {"mode": mode, "path": TARGET, "reason_kept": why, "deleted": False}
    if why is None:
        p = ROOT / TARGET
        out["bytes"] = p.stat().st_size
        out["sha256"] = hashlib.sha256(p.read_bytes()).hexdigest()
        if mode == "delete":
            p.unlink()
            out["deleted"] = True
            folder = p.parent
            if not any(folder.iterdir()) and CACHE in folder.resolve().parents:
                folder.rmdir()
                out["folder_removed"] = folder.relative_to(ROOT).as_posix()
    out["head"] = _git("rev-parse", "HEAD").stdout.decode().strip()
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
