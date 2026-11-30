"""Delete the gate's temporary Codex answer, by literal path (v0.5.13; the maintainer's block BT,
item 3, recorded in #218 comment 7267928623).

    unit delete-bt3:  {python} -I -B docs/validation/v0.5.13/tools/delete_bt3.py

It takes no arguments: the only path it may delete is the literal below. It must be a regular,
untracked file directly inside ``.cache/v0513/`` (prefix guard), and its bytes must equal the stored
copy ``docs/gates/v0.5.13-review-codex.md``, so that nothing of value is lost. If any check fails,
nothing is deleted. It prints the file's size and SHA-256 before deleting it.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
FOLDER = (ROOT / ".cache" / "v0513").resolve()
TEMP = ".cache/v0513/gate-codex-answer.md"
STORED = "docs/gates/v0.5.13-review-codex.md"


def main() -> int:
    if len(sys.argv) != 1:
        raise SystemExit("refused: this unit takes no arguments")
    path = (ROOT / TEMP).resolve()
    tracked = (
        subprocess.run(  # noqa: S603
            ["git", "ls-files", "--error-unmatch", "--", TEMP],  # noqa: S607
            cwd=ROOT,
            capture_output=True,
        ).returncode
        == 0
    )
    entry = {"path": TEMP, "inside_prefix": path.parent == FOLDER, "is_file": path.is_file(),
             "tracked": tracked}  # fmt: skip
    stored = (ROOT / STORED).read_bytes() if (ROOT / STORED).is_file() else None
    if entry["is_file"]:
        data = path.read_bytes()
        entry.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(),
                     equals_stored=stored == data)  # fmt: skip
    ok = entry["inside_prefix"] and entry["is_file"] and not tracked and entry.get("equals_stored")
    if not ok:
        print(json.dumps({"refused": entry}, indent=1))
        return 2
    path.unlink()
    entry["deleted"] = not path.exists()
    print(json.dumps(entry, indent=1))
    return 0 if entry["deleted"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
