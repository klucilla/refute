"""Verify a maintainer's decision comment in #218 by its token and the SHA it cites.

    verify_comment.py <comments.json> <TOKEN> <sha> <body-out.md>

Reads a JSON list of issue comments (the GitHub API's shape), selects every comment whose first
line starts with <TOKEN>, and checks: exactly one; author ``klucilla``; never edited
(``created_at == updated_at``); first line exactly ``<TOKEN> <sha>``. Writes that comment's body
to <body-out.md> (which must not exist) and prints one JSON object. (``verify_adopt.py`` is the
same check with the token and SHA of ADOPT-PD3 fixed.)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def first_line(body: str) -> str:
    lines = body.lstrip("﻿").splitlines()
    return lines[0].strip() if lines else ""


def main() -> int:
    if len(sys.argv) != 5:
        print(__doc__)
        return 2
    comments = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
    token, sha, out = sys.argv[2], sys.argv[3], Path(sys.argv[4])
    hits = [c for c in comments if first_line(c.get("body") or "").startswith(token)]
    report: dict[str, object] = {"token": token, "matching": len(hits)}
    ok = len(hits) == 1
    if hits:
        c = hits[0]
        line = first_line(c["body"])
        report.update(
            {
                "id": c["id"],
                "url": c["html_url"],
                "author": c["user"]["login"],
                "created_at": c["created_at"],
                "updated_at": c["updated_at"],
                "first_line": line,
                "author_ok": c["user"]["login"] == "klucilla",
                "unedited": c["created_at"] == c["updated_at"],
                "first_line_ok": line == f"{token} {sha}",
            }
        )
        ok = ok and all(report[k] for k in ("author_ok", "unedited", "first_line_ok"))
        if ok and not out.exists():
            out.write_text(c["body"], encoding="utf-8", newline="\n")
            report["body_written"] = str(out)
    report["ok"] = ok
    print(json.dumps(report, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
