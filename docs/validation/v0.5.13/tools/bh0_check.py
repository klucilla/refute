"""BH0 (#218): check that the maintainer's adoption of amendment 9 is on #218, unedited, and that
the commit and the SHA-256 it names are the amendment's blob at that commit, at HEAD and in the
working tree. Read only.

    bh0_check.py <comments.json>

``comments.json`` is the output of ``gh api repos/klucilla/refute/issues/218/comments?...``. The
check keeps the owner's comments of issue 218 whose first line starts with the approval token.
In such a comment it reads every 40-hex commit id and every 64-hex value. It requires exactly
one such comment, unedited, and among the commits it names exactly one whose blob of the
amendment has a SHA-256 the comment names; that commit must be the last commit that touched the
amendment, whose blob at HEAD and working-tree bytes must have the same SHA-256 (the file
clean). It prints the comment's body too. Prints one JSON line. Offline except for git.
Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
TOKEN = "APPROVE-BH-AMENDMENT-9"
AMENDMENT = "docs/plans/v0.5.13-charter-amendment-9-cpu-download.md"
HEX64 = re.compile(r"\b([0-9a-f]{64})\b")
COMMIT = re.compile(r"\b([0-9a-f]{40})\b")


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=False)  # noqa: S603, S607


def _blob(rev: str, rel: str) -> str | None:
    out = _git("show", f"{rev}:{rel}")
    return hashlib.sha256(out.stdout).hexdigest() if out.returncode == 0 else None


def main() -> int:
    comments = json.loads((ROOT / sys.argv[1]).read_text(encoding="utf-8"))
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
        commits = sorted(set(COMMIT.findall(body)))
        shas = sorted(set(HEX64.findall(body)))
        matching = [k for k in commits if _blob(k, AMENDMENT) in shas]
        row = {"id": c["id"], "url": c["html_url"], "created_at": c["created_at"],
               "updated_at": c["updated_at"], "unedited": c["created_at"] == c["updated_at"],
               "body": body, "commits_named": commits, "sha256_named": shas,
               "matching_commits": matching}  # fmt: skip
        if len(matching) == 1:
            k = matching[0]
            last = _git("log", "-1", "--format=%H", "--", AMENDMENT).stdout.decode().strip()
            status = _git("status", "--porcelain", "--", AMENDMENT).stdout.decode().strip()
            tree = hashlib.sha256((ROOT / AMENDMENT).read_bytes()).hexdigest()
            row["file"] = {"path": AMENDMENT, "sha256_at_commit": _blob(k, AMENDMENT),
                           "sha256_at_head": _blob("HEAD", AMENDMENT), "sha256_in_tree": tree,
                           "last_commit": last, "clean": status == ""}  # fmt: skip
            f = row["file"]
            row["ok"] = (
                row["unedited"]
                and f["sha256_at_commit"] == f["sha256_at_head"] == tree
                and last == k
                and status == ""
            )
        else:
            row["ok"] = False
        found.append(row)
    head = _git("rev-parse", "HEAD").stdout.decode().strip()
    ok = len(found) == 1 and found[0]["ok"]
    print(json.dumps({"token": TOKEN, "head": head, "matches": found, "ok": ok}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
