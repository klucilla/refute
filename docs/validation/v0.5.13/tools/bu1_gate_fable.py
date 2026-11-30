"""Check, then delete, the Fable gate's files handed over in ``.cache/v0513/gate-fable/`` (v0.5.13;
the maintainer's block BU, item 1, recorded in #218 comment 7278600121).

    unit bu1-gate-fable-check:  {python} -I -B <this script> check
    unit bu1-gate-fable-delete: {python} -I -B <this script> delete

``check`` is read only: it compares each source file's size and SHA-256 with the values block BU
states, and, for a destination that exists already, the destination's bytes with the source's. It
exits 1 if any source differs from the block.

``delete`` removes only the three literal files below and then their folder. Every file must be
a regular, untracked file directly inside ``.cache/v0513/gate-fable/`` (prefix guard), match the
block's size and SHA-256, and be byte-equal to its stored copy in ``docs/gates/``; the folder must
hold nothing else. If any check fails, nothing is deleted.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
FOLDER_REL = ".cache/v0513/gate-fable"
FOLDER = (ROOT / FOLDER_REL).resolve()
# (source name, bytes, SHA-256 as block BU states them, stored copy)
FILES = (
    ("answer.md", 10647, "175bd8213a175ff2a3ae498fe9894b8ffd41951c6f60a21f3f96cd96878090b7",
     "docs/gates/v0.5.13-review.md"),
    ("PROMPT-as-sent.md", 5031, "413aa533e153ed5cc23fd3d1cda87f69f69334efc79df9de5b9744b137bd55dc",
     "docs/gates/v0.5.13-review-prompt.md"),
    ("RECORD.md", 1204, "53f617e3e9e30252fc2cb4a71e91b7413df788ff662e72b9d38fb08b1cc49a3c",
     "docs/gates/v0.5.13-review-record.md"),
)  # fmt: skip


def tracked(rel: str) -> bool:
    return (
        subprocess.run(  # noqa: S603
            ["git", "ls-files", "--error-unmatch", "--", rel],  # noqa: S607
            cwd=ROOT,
            capture_output=True,
        ).returncode
        == 0
    )


def inspect() -> list[dict]:
    rows = []
    for name, size, sha, stored in FILES:
        rel = f"{FOLDER_REL}/{name}"
        path = (ROOT / rel).resolve()
        row = {"path": rel, "inside_prefix": path.parent == FOLDER, "is_file": path.is_file(),
               "tracked": tracked(rel), "stored": stored}  # fmt: skip
        if row["is_file"]:
            data = path.read_bytes()
            got = hashlib.sha256(data).hexdigest()
            row.update(bytes=len(data), sha256=got, matches_block=len(data) == size and got == sha)
            dst = ROOT / stored
            row["stored_exists"] = dst.is_file()
            if row["stored_exists"]:
                row["stored_equal"] = dst.read_bytes() == data
        rows.append(row)
    return rows


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in ("check", "delete"):
        raise SystemExit("usage: bu1_gate_fable.py check|delete")
    rows = inspect()
    if sys.argv[1] == "check":
        ok = all(r["is_file"] and r.get("matches_block") for r in rows)
        print(json.dumps({"mode": "check", "all_match_block": ok, "files": rows}, indent=1))
        return 0 if ok else 1
    names = {name for name, *_ in FILES}
    present = list(FOLDER.iterdir()) if FOLDER.is_dir() else []
    extra = sorted(p.name for p in present if p.name not in names)
    ok = (
        not extra
        and all(r["inside_prefix"] and r["is_file"] and not r["tracked"] for r in rows)
        and all(r.get("matches_block") and r.get("stored_equal") for r in rows)
    )
    if not ok:
        print(json.dumps({"refused": rows, "extra": extra}, indent=1))
        return 2
    for r in rows:
        (ROOT / r["path"]).unlink()
        r["deleted"] = not (ROOT / r["path"]).exists()
    FOLDER.rmdir()
    out = {"mode": "delete", "files": rows, "folder_removed": not FOLDER.exists()}
    print(json.dumps(out, indent=1))
    return 0 if out["folder_removed"] and all(r["deleted"] for r in rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
