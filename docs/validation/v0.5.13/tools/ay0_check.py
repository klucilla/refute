"""AY0 (#218): check that the maintainer's approval comment for the src/ diff of correction 3,
revision 4 is on #218 and that its two SHA-256 values (the patch and revision 4) are the ones in
git. Read only.

    ay0_check.py <comments.json>

``comments.json`` is the output of ``gh api repos/klucilla/refute/issues/comments?since=...``
(a meter run's stdout). The check keeps the comments of issue 218 whose author is the repository
owner (``klucilla``, association ``OWNER``) and whose first line starts with the approval token.
In such a comment it reads, in order, every ``SHA-256 <64 hex>`` and every 40-hex commit id. It
requires exactly two SHA-256 values: the first must equal the SHA-256 of
``git show HEAD:<patch>`` and of ``git show <named commit>:<patch>``, the second the SHA-256 of
``git show HEAD:<revision 4>``. Prints one JSON line. Offline except for git.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
TOKEN = "APPROVE-AY-SRC-SC3-R4"
NAMED = re.compile(r"SHA-256 `?([0-9a-f]{64})`?")
COMMIT = re.compile(r"\b([0-9a-f]{40})\b")
PATCH = "docs/plans/v0.5.13-spec-correction-3-r4/src-diff-proposed.patch"
REV4 = "docs/plans/v0.5.13-spec-correction-3-r4.md"


def _sha_at(rev: str, path: str) -> str:
    blob = subprocess.run(  # noqa: S603
        ["git", "show", f"{rev}:{path}"],  # noqa: S607
        cwd=ROOT,
        capture_output=True,
        check=True,
    ).stdout
    return hashlib.sha256(blob).hexdigest()


def main() -> int:
    comments = json.loads((ROOT / sys.argv[1]).read_text(encoding="utf-8"))
    patch_head = _sha_at("HEAD", PATCH)
    rev4_head = _sha_at("HEAD", REV4)
    found = []
    for c in comments:
        if not c.get("issue_url", "").endswith("/issues/218"):
            continue
        if (c.get("user") or {}).get("login") != "klucilla":
            continue
        if c.get("author_association") != "OWNER":
            continue
        body = c.get("body") or ""
        lines = body.splitlines()
        if not lines or not lines[0].lstrip().startswith(TOKEN):
            continue
        shas = NAMED.findall(body)
        commits = COMMIT.findall(body)
        row = {"id": c["id"], "url": c["html_url"], "created_at": c["created_at"],
               "updated_at": c["updated_at"], "first_line": lines[0][:200],
               "sha256_values": shas, "commits": commits}  # fmt: skip
        row["two_values"] = len(shas) == 2
        if len(shas) == 2:
            row["patch_equals_head"] = shas[0] == patch_head
            row["rev4_equals_head"] = shas[1] == rev4_head
        row["patch_at_named_commits"] = {k: _sha_at(k, PATCH) for k in commits}
        row["patch_equal_at_named_commits"] = bool(commits) and all(
            v == patch_head for v in row["patch_at_named_commits"].values()
        )
        found.append(row)
    ok = len(found) == 1 and all(
        r["two_values"] and r["patch_equals_head"] and r["rev4_equals_head"]
        and r["patch_equal_at_named_commits"] and r["created_at"] == r["updated_at"]
        for r in found
    )  # fmt: skip
    print(json.dumps({"patch_sha256_in_git": patch_head, "rev4_sha256_in_git": rev4_head,
                      "matches": found, "ok": ok}))  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
