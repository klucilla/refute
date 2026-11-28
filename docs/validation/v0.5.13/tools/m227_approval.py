"""Step 2 (#227), unit ``m227-approval``: checks the maintainer's approval of the probe at its
source, before the probe is launched (the AH3 review, round 1, finding 2; threat model AH1:
a misread approval, an old or wrong comment).

    m227_approval.py <the #218 approval comment URL>

It reads the comment once through the GitHub API (``gh api
repos/klucilla/refute/issues/comments/<id>``) and passes only if:
- the URL is exactly ``https://github.com/klucilla/refute/issues/218#issuecomment-<digits>``,
  and the API's ``html_url`` is that same URL, on issue #218;
- the author is the maintainer's account (``klucilla``);
- the body holds, alone on a line, ``APPROVE-PROBE m227 <binding SHA-256>`` for the committed
  binding ``manifests/m227-binding.json`` (so an old approval, or one of another binding,
  cannot pass);
- the comment was created after the order proof's CI run (the receipt's ``ci_run_created_at``).

Note: the agent posts on #218 through the same account, so the author check alone does not tell
the maintainer from the agent; the approval line, which names the binding, does. The agent never
writes that line, completed, in its own comments.

Writes ``.cache/v0513/approvals/<comment id>.json`` (exclusive creation; the folder is ignored by
git, so the clean-tree rule is unaffected): the URL, the comment id, the author, the creation
time, the SHA-256 of the body, the binding's SHA-256, the receipt's CI run time and ``passed``.
``launch_v6.py`` and ``m227_probe.py`` read it once (``m227_launch_check.approval_snapshot``).
Exit 0 if it passed, 3 otherwise. Network: one GitHub API read.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
chk = types.ModuleType("m227_launch_check")
chk.__file__ = str(HERE / "m227_launch_check.py")
exec(compile(Path(chk.__file__).read_text(encoding="utf-8"), chk.__file__, "exec"), chk.__dict__)  # noqa: S102


def main() -> int:
    url = sys.argv[1] if len(sys.argv) == 2 else ""
    if not chk.approval_ok(url):
        print(json.dumps({"passed": False, "why": "not exactly a #218 comment URL"}))
        return 3
    cid = url.rsplit("-", 1)[1]
    bdata, bsha = chk.binding_snapshot()
    _, _, receipt = chk.receipt_snapshot(bsha)
    res = subprocess.run(  # noqa: S603
        ["gh", "api", f"repos/klucilla/refute/issues/comments/{cid}"],  # noqa: S607
        cwd=ROOT, capture_output=True, check=False,
    )  # fmt: skip
    if res.returncode != 0:
        print(json.dumps({"passed": False, "why": "the API read failed"}))
        return 3
    c = json.loads(res.stdout)
    body = c.get("body") or ""
    lines = [ln.strip() for ln in body.replace("\r\n", "\n").split("\n")]
    checks = {
        "html_url": c.get("html_url") == url,
        "issue_218": str(c.get("issue_url", "")).endswith("/repos/klucilla/refute/issues/218"),
        "author": (c.get("user") or {}).get("login") == chk.MAINTAINER,
        "approval_line": chk.approval_line(bsha) in lines,
        "after_order_proof": str(c.get("created_at", "")) > str(receipt["ci_run_created_at"]),
    }
    rec = {
        "schema": "refute-v0513-m227-approval-1",
        "url": url,
        "comment_id": cid,
        "author": (c.get("user") or {}).get("login"),
        "created_at": c.get("created_at"),
        "body_sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
        "binding_sha256": bsha,
        "order_proof_ci_run_created_at": receipt["ci_run_created_at"],
        "checks": checks,
        "passed": all(checks.values()),
    }
    chk.APPROVALS.mkdir(parents=True, exist_ok=True)
    with open(chk.APPROVALS / f"{cid}.json", "x", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(rec, indent=1) + "\n")
    out = Path(os.environ.get("REFUTE_RUN_OUT", chk.APPROVALS))
    (out / "approval.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"passed": rec["passed"], "checks": checks}))
    return 0 if rec["passed"] else 3


if __name__ == "__main__":
    raise SystemExit(main())
