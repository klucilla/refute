"""Step 3 (#224), unit ``s3-approval``: the record of the maintainer's approval of a step 3
manifest, read from #218 (Codex's screening round 2, finding 5).

    s3_approval.py <screen|synth|synth2|chain|screen2|chain2> <manifest path> <comment URL>

The kinds ``screen2`` and ``chain2`` (block BJ, #218) are the approval of the new screening
measurement after BI2's attempt: the same rules as ``screen`` and ``chain``, recorded in their
own files, so that BI2's approval records stay as they are.

The kind ``synth2`` (S2, correction 3 revision 4, section 7: its own approval record and gate
kind) was added in AY3 (#218). The kind ``chain`` (block BH, Codex BF3 round 2, item 4) records
the maintainer's explicit approval of the chain after the screening (the MAST reads, the
selection log, manifest R, the panel once and the decision, with their checks): the line
``APPROVE-S3-CHAIN <screening manifest SHA-256>``, in the same comment as the screening
manifest's ``APPROVE-S3-SCREEN`` line. Nothing else changed.

It reads the comment through ``gh api`` (GET only) and writes
``prereg-approval-<kind>.json`` with: the comment's ID, URL, issue, author, ``created_at`` and
``updated_at``, the SHA-256 of its body, the manifest path and its SHA-256 now, and the approval
line ``APPROVE-S3-<KIND> <manifest SHA-256>`` (``s3_gate.approval_line``). It refuses (exit 3,
no record) unless the comment is on #218, by the maintainer, unedited, and holds that line alone
on a line. The record is committed before any run; ``s3_gate.check`` verifies it then.
Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s3_gate as gate  # noqa: E402

URL = re.compile(r"^https://github\.com/klucilla/refute/issues/(\d+)#issuecomment-(\d+)$")


def main() -> int:
    kinds = ("screen", "synth", "synth2", "chain", "screen2", "chain2")
    if len(sys.argv) != 4 or sys.argv[1] not in kinds:
        sys.stderr.write(__doc__)
        return 2
    kind, manifest_rel, url = sys.argv[1:]
    m = URL.match(url)
    if not m or int(m.group(1)) != gate.ISSUE:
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
    c = json.loads(out.stdout)
    sha = hashlib.sha256((gate.ROOT / manifest_rel).read_bytes()).hexdigest()
    line = gate.approval_line(kind, sha)
    body = str(c.get("body") or "")
    lines = [x.strip() for x in body.replace("\r\n", "\n").split("\n")]
    rec = {
        "schema": gate.SCHEMA,
        "kind": kind,
        "issue": gate.ISSUE,
        "comment_id": c.get("id"),
        "url": url,
        "issue_url": c.get("issue_url"),
        "author": (c.get("user") or {}).get("login"),
        "created_at": c.get("created_at"),
        "updated_at": c.get("updated_at"),
        "unedited": c.get("created_at") == c.get("updated_at"),
        "body_sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
        "manifest": manifest_rel,
        "manifest_sha256": sha,
        "line": line,
        "line_alone_on_a_line": line in lines,
    }
    if kind in ("chain", "chain2"):
        # the chain's checks are read from the comment itself (BF3 round 3, item 4)
        rec["body"] = body
    ok = (
        rec["author"] == gate.MAINTAINER
        and str(rec["issue_url"]).endswith(f"/issues/{gate.ISSUE}")
        and rec["unedited"]
        and rec["line_alone_on_a_line"]
    )
    if not ok:
        keys = ("author", "unedited", "line_alone_on_a_line")
        shown = {k: rec[k] for k in keys}
        print(json.dumps({"refused": "the comment does not approve this manifest", **shown}))
        return 3
    path = Path(os.environ["REFUTE_RUN_OUT"]) / f"prereg-approval-{kind}.json"
    path.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"recorded": kind, "manifest_sha256": sha}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
