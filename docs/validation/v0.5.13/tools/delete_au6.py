"""Delete, by literal path, the one empty untracked file the maintainer approved in AU6 (#218,
block AU, 2026-11-28): ``tests/test_v0513_s3_screen.err.txt``. Nothing else.

    delete_au6.py

The rule of ``delete_ag3.py``. Checks, before anything is deleted (nothing is deleted if one fails):
- the path is a literal below, resolves inside the project folder (prefix guard), and is a regular
  file of 0 bytes;
- ``git ls-files --error-unmatch`` fails for it (it is not tracked), and ``git status --porcelain``
  lists it as untracked (``??``).

Then it lists its size and SHA-256, deletes it, and checks after that it no longer exists (the
equivalent of ``Test-Path``). Prints one JSON line. Offline.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PATH = "tests/test_v0513_s3_screen.err.txt"


def main() -> int:
    root = ROOT.resolve()
    p = (ROOT / PATH).resolve()
    bad = []
    if not p.is_relative_to(root) or p == root:
        bad.append("outside the project")
    elif not p.is_file():
        bad.append("not a regular file")
    elif p.stat().st_size != 0:
        bad.append("not empty")
    tracked = subprocess.run(  # noqa: S603
        ["git", "ls-files", "--error-unmatch", PATH],  # noqa: S607
        cwd=ROOT, capture_output=True, check=False,
    ).returncode == 0  # fmt: skip
    status = subprocess.run(  # noqa: S603
        ["git", "status", "--porcelain", "--untracked-files=all", "--", PATH],  # noqa: S607
        cwd=ROOT, capture_output=True, text=True, check=False,
    ).stdout.strip()  # fmt: skip
    if tracked or status != f"?? {PATH}":
        bad.append("tracked, or not listed as untracked")
    if bad:
        print(json.dumps({"path": PATH, "refused": bad, "git_status": status, "deleted": False}))
        return 1
    data = p.read_bytes()
    before = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "git_status": status}
    p.unlink()
    exists_after = (ROOT / PATH).exists()
    print(json.dumps({"path": PATH, "before": before, "exists_after": exists_after}))
    return 0 if not exists_after else 1


if __name__ == "__main__":
    sys.exit(main())
