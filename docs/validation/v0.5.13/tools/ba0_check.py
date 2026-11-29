"""BA0 (#218): check that the maintainer's approval comment for charter amendment 8 is on #218 and
that the commit and SHA-256 it names are amendment 8's in git. Read only.

    ba0_check.py <comments.json>

``comments.json`` is the output of ``gh api repos/klucilla/refute/issues/comments?since=...``
(a meter run's stdout). The check keeps the comments of issue 218 by the repository owner
(``klucilla``, association ``OWNER``) whose first line starts with the approval token. In such a
comment it reads every ``SHA-256 <64 hex>`` (or a bare 64-hex value) and every 40-hex commit id.
It requires at least one of each; every SHA-256 value must equal the SHA-256 of the amendment's
blob at each named commit and at HEAD, and each named commit must be the last commit that touched
the amendment's file (``git log -1 -- <file>``). The comment must be unedited. Prints one JSON
line. Offline except for git.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
TOKEN = "APPROVE-BA-AMENDMENT-8"
HEX64 = re.compile(r"\b([0-9a-f]{64})\b")
COMMIT = re.compile(r"\b([0-9a-f]{40})\b")
AMENDMENT = "docs/plans/v0.5.13-charter-amendment-8-download-ceiling.md"


def _git(*args: str) -> bytes:
    return subprocess.run(  # noqa: S603
        ["git", *args],  # noqa: S607
        cwd=ROOT,
        capture_output=True,
        check=True,
    ).stdout


def _sha_at(rev: str) -> str:
    return hashlib.sha256(_git("show", f"{rev}:{AMENDMENT}")).hexdigest()


def main() -> int:
    comments = json.loads((ROOT / sys.argv[1]).read_text(encoding="utf-8"))
    head = _sha_at("HEAD")
    last = _git("log", "-1", "--format=%H", "--", AMENDMENT).decode().strip()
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
        shas = HEX64.findall(body)
        commits = COMMIT.findall(body)
        row = {"id": c["id"], "url": c["html_url"], "created_at": c["created_at"],
               "updated_at": c["updated_at"], "first_line": lines[0][:200],
               "sha256_values": shas, "commits": commits,
               "unedited": c["created_at"] == c["updated_at"]}  # fmt: skip
        row["sha256_equal_head"] = bool(shas) and all(s == head for s in shas)
        row["sha256_at_commits"] = {k: _sha_at(k) for k in commits}
        row["commits_equal"] = bool(commits) and all(
            v == head for v in row["sha256_at_commits"].values()
        )
        row["commits_are_last_touch"] = bool(commits) and all(k == last for k in commits)
        found.append(row)
    keys = ("unedited", "sha256_equal_head", "commits_equal", "commits_are_last_touch")
    ok = len(found) == 1 and all(r[k] for r in found for k in keys)
    print(json.dumps({"amendment": AMENDMENT, "sha256_at_head": head, "last_commit": last,
                      "matches": found, "ok": ok}))  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
