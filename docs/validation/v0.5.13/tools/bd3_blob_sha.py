"""BD3 (#218): the SHA-256 of named files read from their blobs at one commit (``git show
<commit>:<path>``), and whether the working-tree bytes are equal. Read only; runs nothing else.

    bd3_blob_sha.py <commit> <path> [<path> ...]

Prints one JSON line: the full commit id (``git rev-parse <commit>^{commit}``), and for each path
the blob's SHA-256, the working tree's SHA-256 and their equality.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]


def _git(*args: str) -> bytes:
    return subprocess.run(  # noqa: S603
        ["git", *args],  # noqa: S607
        cwd=ROOT,
        capture_output=True,
        check=True,
    ).stdout


def main() -> int:
    if len(sys.argv) < 3:
        sys.stderr.write(__doc__)
        return 2
    commit = _git("rev-parse", f"{sys.argv[1]}^{{commit}}").decode().strip()
    files = {}
    for rel in sys.argv[2:]:
        blob = hashlib.sha256(_git("show", f"{commit}:{rel}")).hexdigest()
        tree = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
        files[rel] = {"blob_sha256": blob, "tree_sha256": tree, "equal": blob == tree}
    ok = all(f["equal"] for f in files.values())
    print(json.dumps({"commit": commit, "files": files, "ok": ok}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
