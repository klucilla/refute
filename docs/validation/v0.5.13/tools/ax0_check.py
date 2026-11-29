"""AX0 (#218): check that the maintainer's adoption comment for correction 3, revision 4 is on #218
and that its SHA-256 is revision 4's in git. Read only.

    ax0_check.py <comments.json>

``comments.json`` is the output of ``gh api repos/klucilla/refute/issues/comments?since=...``
(a meter run's stdout). The check keeps the comments of issue 218 whose author is the repository
owner (``klucilla``) and whose body has a line that is exactly the approval token followed by one
64-hex value (surrounding spaces, backticks and a final period ignored). It compares that value
with the SHA-256 of ``git show HEAD:docs/plans/v0.5.13-spec-correction-3-r4.md``. Prints one
JSON line with each matching comment's id, URL, creation time and value. Offline except for git.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
TOKEN = "APPROVE-AX-ADOPT-SC3-R4"
LINE = re.compile(r"^\s*`?" + TOKEN + r"\s+`?([0-9a-f]{64})`?\.?\s*$")
# the maintainer's form (2026-11-29): the token starts the first line, and a later line names the
# document with "SHA-256 <64 hex>"
NAMED = re.compile(r"SHA-256 `?([0-9a-f]{64})`?")
REV4 = "docs/plans/v0.5.13-spec-correction-3-r4.md"


def main() -> int:
    comments = json.loads((ROOT / sys.argv[1]).read_text(encoding="utf-8"))
    blob = subprocess.run(  # noqa: S603
        ["git", "show", f"HEAD:{REV4}"],
        cwd=ROOT,
        capture_output=True,
        check=True,  # noqa: S607
    ).stdout
    want = hashlib.sha256(blob).hexdigest()
    found, lines_with_token = [], []
    for c in comments:
        if not c.get("issue_url", "").endswith("/issues/218"):
            continue
        if (c.get("user") or {}).get("login") != "klucilla":
            continue
        body_lines = (c.get("body") or "").splitlines()
        if body_lines and body_lines[0].lstrip().startswith(TOKEN):
            named = [m.group(1) for ln in body_lines[1:] for m in NAMED.finditer(ln)]
            if len(named) == 1:
                found.append({"id": c["id"], "url": c["html_url"], "created_at": c["created_at"],
                              "form": "token on the first line, SHA-256 named on a later line",
                              "value": named[0], "equals_rev4": named[0] == want})  # fmt: skip
        for line in body_lines:
            if TOKEN in line:
                row = {"id": c["id"], "url": c["html_url"], "created_at": c["created_at"]}
                lines_with_token.append(row | {"line": line[:300]})
            m = LINE.match(line)
            if m:
                found.append({"id": c["id"], "url": c["html_url"], "created_at": c["created_at"],
                              "value": m.group(1), "equals_rev4": m.group(1) == want})  # fmt: skip
    print(json.dumps({"rev4_sha256_in_git": want, "lines_with_token": lines_with_token,
                      "matches": found,
                      "ok": bool(found) and all(f["equals_rev4"] for f in found)}))  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
