"""Delete, by literal path, the two .cache folders the maintainer approved in AW1 (#218, block AW,
2026-11-29), already incorporated: ``.cache/v0513/blind-review-sc3-r3/`` and
``.cache/v0513/litrev-sc3-r2/``. Nothing else.

    delete_aw1.py

Checks, before anything is deleted (nothing is deleted if one fails):
- every path is a literal below and resolves inside ``.cache/v0513/`` of the project folder
  (prefix guard);
- the two folders hold exactly the literal files below, and no other file or folder;
- each of the six files of ``blind-review-sc3-r3`` is byte-identical (SHA-256) to its stored copy
  under ``docs/plans/v0.5.13-spec-correction-3-r3-blind-review/``, which git tracks.

Then it lists each file's size and SHA-256 (and, for ``litrev-sc3-r2/answer.md``, whether it equals
the stored ``package/external/literature-review.md``), deletes each file by its literal path, then
each folder from the deepest, with ``rmdir`` (never a recursive delete), and checks after that
nothing listed exists. Prints one JSON line. Offline.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
GUARD = ".cache/v0513/"
STORED = "docs/plans/v0.5.13-spec-correction-3-r3-blind-review/"
BR = ".cache/v0513/blind-review-sc3-r3/"
LR = ".cache/v0513/litrev-sc3-r2/"
BR_FILES = [
    "package/MANIFEST.md",
    "package/PROMPT.md",
    "package/records/maintainer-decisions-AV.md",
    "package/records/maintainer-decisions-AS-AT.md",
    "package/external/literature-review.md",
    "result/answer.md",
]
FILES = [BR + f for f in BR_FILES] + [LR + "answer.md"]
DIRS = [
    BR + "package/records",
    BR + "package/external",
    BR + "package",
    BR + "result",
    BR.rstrip("/"),
    LR.rstrip("/"),
]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    guard = (ROOT / GUARD).resolve()
    bad = []
    for rel in FILES + DIRS:
        p = (ROOT / rel).resolve()
        if not p.is_relative_to(guard) or p == guard:
            bad.append(f"{rel}: outside {GUARD}")
    for rel in FILES:
        if not (ROOT / rel).is_file():
            bad.append(f"{rel}: not a regular file")
    present = sorted(
        str(p.relative_to(ROOT)).replace("\\", "/")
        for base in (BR, LR)
        for p in (ROOT / base).rglob("*")
    )
    expected = sorted(FILES + [d for d in DIRS if d not in (BR.rstrip("/"), LR.rstrip("/"))])
    if present != expected:
        bad.append("the folders hold other entries than the literal list")
    for f in BR_FILES:
        stored = ROOT / STORED / f
        tracked = subprocess.run(  # noqa: S603
            ["git", "ls-files", "--error-unmatch", STORED + f],  # noqa: S607
            cwd=ROOT, capture_output=True, check=False,
        ).returncode == 0  # fmt: skip
        if not tracked or not stored.is_file() or sha(stored) != sha(ROOT / BR / f):
            bad.append(f"{f}: no tracked identical stored copy")
    if bad:
        print(json.dumps({"refused": bad, "present": present, "deleted": False}))
        return 1
    listed = [{"path": rel, "bytes": (ROOT / rel).stat().st_size, "sha256": sha(ROOT / rel)}
              for rel in FILES]  # fmt: skip
    lit_equal = sha(ROOT / LR / "answer.md") == sha(
        ROOT / STORED / "package/external/literature-review.md"
    )
    for rel in FILES:
        os.remove(ROOT / rel)
    for rel in DIRS:
        os.rmdir(ROOT / rel)
    after = [rel for rel in FILES + DIRS if (ROOT / rel).exists()]
    print(json.dumps({"deleted_files": listed, "deleted_folders": DIRS,
                      "litrev_answer_equals_stored_literature_review": lit_equal,
                      "exist_after": after}))  # fmt: skip
    return 0 if not after else 1


if __name__ == "__main__":
    sys.exit(main())
