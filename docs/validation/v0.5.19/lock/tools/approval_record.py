"""v0.5.19 block DK (#218, #224): store one of the maintainer's decisions verbatim, read through
the GitHub API, as an approval record in ``lock/sources/`` (the schema the earlier records use).

It refuses unless the comment is on #218, by the approver, unedited, with the expected first line.
No scientific data is read. Labels: ``exploratory``, ``method_status: not_validated``.

    python approval_record.py <comment id> "<expected first line>" <output name>
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

LOCK = Path(__file__).resolve().parents[1]
ROOT = LOCK.parents[3]
sys.path.insert(0, str(ROOT / "docs" / "validation" / "v0.5.19" / "tools"))

import runner19 as r  # noqa: E402


def main() -> int:
    cid, first, name = sys.argv[1], sys.argv[2], sys.argv[3]
    c = r.github_json(f"https://api.github.com/repos/{r.REPOSITORY}/issues/comments/{int(cid)}")
    body = c["body"]
    if (c["user"]["login"] != r.APPROVER or c["created_at"] != c["updated_at"]
            or not c["issue_url"].endswith(f"/issues/{r.ISSUE}")
            or body.splitlines()[0] != first):  # fmt: skip
        raise SystemExit("refused: not the maintainer's unedited comment with that first line")
    appr = {"schema": "refute-v0519-approval-record-1", "url": c["html_url"], "api_url": c["url"],
            "id": c["id"], "author": c["user"]["login"], "created_at": c["created_at"],
            "updated_at": c["updated_at"], "issue_url": c["issue_url"],
            "retrieved_utc": r.utc_text(r.utc_now()).split(".")[0] + "Z", "body": body,
            "body_sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
            "first_line": body.splitlines()[0]}  # fmt: skip
    out = LOCK / "sources" / name
    if out.exists():
        raise SystemExit(f"refused: {out.name} exists")
    out.write_text(json.dumps(appr, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(out.name, appr["body_sha256"], hashlib.sha256(out.read_bytes()).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
