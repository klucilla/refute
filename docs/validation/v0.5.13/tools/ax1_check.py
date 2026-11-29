"""AX1 (#218): check, without copying, the inputs of the blind review's round 2 on correction 3,
revision 4 that were copies of git at 5759e26b, and the body of #218 comment 7249830163. Read only.

    ax1_check.py <comment.json>

For each path below, the SHA-256 and size of ``git show 5759e26b:<path>`` and of the file at HEAD.
For the comment (a gh2 run's stdout of ``gh api repos/.../issues/comments/7249830163``), the
SHA-256 of its body as UTF-8, with and without a final LF, compared with the maintainer's value.
Output: ``ax1-check.json`` and one JSON line. Offline except for git.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
COMMIT = "5759e26b7a884e4eaf4529238095c32f214dd319"
PATHS = [
    "docs/plans/v0.5.13-spec-correction-3-r4.md",
    "docs/plans/v0.5.13-spec-correction-3-r4/diff-from-r3.patch",
    "docs/validation/v0.5.13/step3/aw2-floor-bias.json",
    "docs/validation/v0.5.13/step3/aw2-m227-count.json",
]
COMMENT_SHA256 = "61cc28e2d03ad565c8949bdd45aacaf27a18eaf76b040da2cc9dda57c689aaf0"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main() -> int:
    rows = []
    for p in PATHS:
        blob = subprocess.run(  # noqa: S603
            ["git", "show", f"{COMMIT}:{p}"],  # noqa: S607
            cwd=ROOT, capture_output=True, check=True,
        ).stdout  # fmt: skip
        head = (ROOT / p).read_bytes()
        rows.append({"path": p, "bytes": len(blob), "sha256_at_5759e26b": sha(blob),
                     "equal_at_head": head == blob})  # fmt: skip
    c = json.loads((ROOT / sys.argv[1]).read_text(encoding="utf-8"))
    body = c["body"].encode("utf-8")
    got = {"as_returned": sha(body), "with_final_lf": sha(body + b"\n")}
    out = {"commit": COMMIT, "files": rows,
           "comment": {"id": c["id"], "author": c["user"]["login"], "sha256": got,
                       "expected": COMMENT_SHA256,
                       "equal": COMMENT_SHA256 in got.values()}}  # fmt: skip
    (Path(os.environ["REFUTE_RUN_OUT"]) / "ax1-check.json").write_text(
        json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n"
    )
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
