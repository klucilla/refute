"""Block BN (#218), unit ``bm-approval``: the record of the maintainer's approval of the rerun
``bm-diag-v2`` (the exploratory diagnostic of Part R's failed panel, version 2), read from #218.

    bm_approval.py <comment URL>

It reads the comment through ``gh api`` (GET only) and writes ``rerun-approval.json`` with: the
comment's ID, URL, issue, author, ``created_at`` and ``updated_at``, its body and the body's
SHA-256, the plan version 2's path and its SHA-256 now, and the approval line
``APPROVE-BM-DIAG <plan v2 SHA-256>``. It refuses (exit 3, no record) unless the comment is on
#218, by the maintainer, unedited, and holds that line alone on a line. The record is committed
before the rerun; ``bm_diag_v2.approval_problems`` verifies it then (and that the body names the
tool's and the unit's SHA-256). The approval line is written only by the maintainer; the agent
never writes it. Labels: exploratory, post hoc, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PLAN_V2 = "docs/validation/v0.5.13/step3/bm/plan-v2.md"
SCHEMA = "refute-v0513-bm-rerun-approval-1"
MAINTAINER = "klucilla"
ISSUE = 218
URL = re.compile(r"^https://github\.com/klucilla/refute/issues/(\d+)#issuecomment-(\d+)$")


def approval_line(plan_sha: str) -> str:
    return f"APPROVE-BM-DIAG {plan_sha}"


def record(url: str, comment: dict, plan_sha: str) -> dict:
    """The record of one comment (pure: no file or network access)."""
    body = str(comment.get("body") or "")
    lines = [x.strip() for x in body.replace("\r\n", "\n").split("\n")]
    line = approval_line(plan_sha)
    return {
        "schema": SCHEMA,
        "issue": ISSUE,
        "comment_id": comment.get("id"),
        "url": url,
        "issue_url": comment.get("issue_url"),
        "author": (comment.get("user") or {}).get("login"),
        "created_at": comment.get("created_at"),
        "updated_at": comment.get("updated_at"),
        "unedited": comment.get("created_at") == comment.get("updated_at"),
        "body": body,
        "body_sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
        "plan": PLAN_V2,
        "plan_sha256": plan_sha,
        "line": line,
        "line_alone_on_a_line": line in lines,
    }


def record_ok(rec: dict) -> bool:
    """The maintainer's unedited #218 comment with the line alone; both timestamps must be
    present (BN1 round 1, item 4: two missing timestamps compare equal)."""
    created = rec["created_at"]
    return (
        rec["author"] == MAINTAINER
        and str(rec["issue_url"]).endswith(f"/issues/{ISSUE}")
        and isinstance(created, str)
        and bool(created)
        and rec["unedited"] is True
        and rec["line_alone_on_a_line"] is True
    )


def main() -> int:
    if len(sys.argv) != 2:
        sys.stderr.write(__doc__)
        return 2
    url = sys.argv[1]
    m = URL.match(url)
    if not m or int(m.group(1)) != ISSUE:
        print(json.dumps({"refused": "not a #218 comment URL"}))
        return 3
    out = subprocess.run(
        ["gh", "api", f"repos/klucilla/refute/issues/comments/{m.group(2)}"],
        capture_output=True,
        text=True,
        check=False,
    )
    if out.returncode != 0:
        print(json.dumps({"refused": "gh api failed"}))
        return 3
    plan_sha = hashlib.sha256((ROOT / PLAN_V2).read_bytes()).hexdigest()
    rec = record(url, json.loads(out.stdout), plan_sha)
    if not record_ok(rec):
        keys = ("author", "unedited", "line_alone_on_a_line")
        print(json.dumps({"refused": "the comment does not approve this rerun",
                          **{k: rec[k] for k in keys}}))  # fmt: skip
        return 3
    path = Path(os.environ["REFUTE_RUN_OUT"]) / "rerun-approval.json"
    path.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"recorded": "bm-diag-v2", "plan_sha256": plan_sha}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
