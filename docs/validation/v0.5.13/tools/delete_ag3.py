"""Delete, by literal path, the five untracked files the maintainer approved in AG3 (#218, block
AG, 2026-11-28). Nothing else.

    delete_ag3.py

Checks, before anything is deleted (nothing is deleted if one fails):
- every path is a literal below, resolves inside the project folder (prefix guard), and is a
  regular file;
- ``git ls-files --error-unmatch`` fails for each (it is not tracked), and ``git status
  --porcelain`` lists it as untracked (``??``).

Then it lists each file's size and SHA-256, deletes it, and checks after that it no longer exists
(the equivalent of ``Test-Path``). Prints one JSON line. Offline.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PATHS = [
    "docs/validation/v0.5.13/step2/manifest.json",
    "docs/validation/v0.5.13/step2/manifest-README.md",
    "docs/validation/v0.5.13/step2/codex/manifest-r1-events-usage.txt",
    "docs/validation/v0.5.13/step2/codex/manifest-r2-events-usage.txt",
    "docs/validation/v0.5.13/step2/codex/manifest-r3-events-usage.txt",
]


def main() -> int:
    root = ROOT.resolve()
    before, bad = [], []
    for rel in PATHS:
        p = (ROOT / rel).resolve()
        if not p.is_relative_to(root) or p == root:
            bad.append(f"{rel}: outside the project")
            continue
        if not p.is_file():
            bad.append(f"{rel}: not a regular file")
            continue
        tracked = subprocess.run(  # noqa: S603
            ["git", "ls-files", "--error-unmatch", rel],  # noqa: S607
            cwd=ROOT, capture_output=True, check=False,
        ).returncode == 0  # fmt: skip
        status = subprocess.run(  # noqa: S603
            ["git", "status", "--porcelain", "--untracked-files=all", "--", rel],  # noqa: S607
            cwd=ROOT, capture_output=True, text=True, check=False,
        ).stdout.strip()  # fmt: skip
        if tracked or status != f"?? {rel}":
            bad.append(f"{rel}: tracked, or not listed as untracked")
            continue
        data = p.read_bytes()
        before.append({"path": rel, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
    if bad:
        print(json.dumps({"refused": bad, "deleted": []}))
        return 1
    after = []
    for item in before:
        p = ROOT / item["path"]
        p.unlink()
        after.append({"path": item["path"], "exists_after": p.exists()})
    ok = not any(a["exists_after"] for a in after)
    print(json.dumps({"listed_before": before, "after": after, "all_deleted": ok}))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
