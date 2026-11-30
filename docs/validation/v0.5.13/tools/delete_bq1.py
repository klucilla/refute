"""Delete block BO's leftover guard file, by literal path (v0.5.13; the maintainer's block BQ,
item 1, recorded in #218 comment 7265871903).

    unit delete-bq1:  {python} -I -B docs/validation/v0.5.13/tools/delete_bq1.py

It takes no arguments: the only path it may delete is the literal below.
- **Prefix guard:** it must resolve to a regular file directly inside ``.cache/v0513/`` of this
  repository.
- **Untracked:** ``git ls-files --error-unmatch`` must fail for it.
If any check fails, nothing is deleted. It prints the file's size and SHA-256 before deleting it.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
FOLDER = (ROOT / ".cache" / "v0513").resolve()
LEFTOVER = ".cache/v0513/bo-dummy-guard.txt"


def tracked(rel: str) -> bool:
    p = subprocess.run(
        ["git", "ls-files", "--error-unmatch", "--", rel], cwd=ROOT, capture_output=True
    )
    return p.returncode == 0


def main() -> int:
    if len(sys.argv) != 1:
        raise SystemExit("refused: this unit takes no arguments")
    path = (ROOT / LEFTOVER).resolve()
    entry = {"path": LEFTOVER, "inside_prefix": path.parent == FOLDER, "is_file": path.is_file()}
    entry["tracked"] = tracked(LEFTOVER)
    if entry["is_file"]:
        data = path.read_bytes()
        entry.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    if not entry["inside_prefix"] or not entry["is_file"] or entry["tracked"]:
        print(json.dumps({"refused": entry}, indent=1))
        return 2
    path.unlink()
    entry["deleted"] = not path.exists()
    print(json.dumps(entry, indent=1))
    return 0 if entry["deleted"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
