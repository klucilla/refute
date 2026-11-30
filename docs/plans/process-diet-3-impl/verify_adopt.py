"""Block CD, step 1: verify the ADOPT-PD3 comment in #218.

    verify_adopt.py <comments.json> <body-out.md>

Reads a JSON list of issue comments (the GitHub API's shape), selects every comment whose first
line starts with ``ADOPT-PD3``, and checks: exactly one; author ``klucilla``; never edited
(``created_at == updated_at``); first line exactly ``ADOPT-PD3 <EXPECTED_SHA>``. Writes that
comment's body to <body-out.md> (which must not exist) and prints one JSON object.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

TOKEN = "ADOPT-PD3"
EXPECTED_SHA = "905a839347ebb66b2c4c2487a7ab2b818bf925a4"


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    comments = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
    out = Path(sys.argv[2])
    hits = [
        c
        for c in comments
        if (c.get("body") or "").lstrip("﻿").splitlines()[:1]
        and c["body"].lstrip("﻿").splitlines()[0].strip().startswith(TOKEN)
    ]
    report: dict[str, object] = {"matching": len(hits)}
    ok = len(hits) == 1
    if hits:
        c = hits[0]
        first = c["body"].lstrip("﻿").splitlines()[0].strip()
        report.update(
            {
                "id": c["id"],
                "url": c["html_url"],
                "author": c["user"]["login"],
                "created_at": c["created_at"],
                "updated_at": c["updated_at"],
                "first_line": first,
                "author_ok": c["user"]["login"] == "klucilla",
                "unedited": c["created_at"] == c["updated_at"],
                "first_line_ok": first == f"{TOKEN} {EXPECTED_SHA}",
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
