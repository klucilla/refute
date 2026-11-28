"""Step 2 (#227), unit ``m227-approval``: checks the maintainer's approval of the probe at its
source, before the probe is launched (the AH3 review, round 1, finding 2; threat model AH1:
a misread approval, an old or wrong comment).

    m227_approval.py <the #218 approval comment URL> [check-<digits>]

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

Writes ``.cache/v0513/approvals/<comment id>.json``, REPLACING any earlier record (atomic
replace; the folder is ignored by git, so the clean-tree rule is unaffected): the check time,
this run's folder, the URL, the comment id, the author, the creation time, the SHA-256 of the
body, the binding's SHA-256, the receipt's CI run time, each check and ``passed``. A failed
check (an API failure included) replaces an earlier pass. ``launch_v6.py`` reads it once, under
its lock (``m227_launch_check.approval_snapshot``), and accepts it only if it comes from the
journal's LAST ``m227-approval`` run, for this URL, ended ``ok``, at most 15 minutes old.
A re-check of the same URL takes a second argument ``check-<digits>`` (identical arguments are
refused by the launcher). Exit 0 if it passed, 3 otherwise. Network: one GitHub API read.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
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
    # The optional second argument, ``check-<digits>``, only distinguishes a later re-check of
    # the same URL for the launcher (identical arguments are refused); it changes nothing.
    args = sys.argv[1:]
    ok_args = len(args) == 1 or (len(args) == 2 and re.fullmatch(r"check-[0-9]{1,6}", args[1]))
    url = args[0] if args and ok_args else ""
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
    c = json.loads(res.stdout) if res.returncode == 0 else {}
    body = c.get("body") or ""
    lines = [ln.strip() for ln in body.replace("\r\n", "\n").split("\n")]
    checks = {
        "api_read": res.returncode == 0,
        "html_url": c.get("html_url") == url,
        "issue_218": str(c.get("issue_url", "")).endswith("/repos/klucilla/refute/issues/218"),
        "author": (c.get("user") or {}).get("login") == chk.MAINTAINER,
        "approval_line": chk.approval_line(bsha) in lines,
        "after_order_proof": str(c.get("created_at", "")) > str(receipt["ci_run_created_at"]),
    }
    out = Path(os.environ.get("REFUTE_RUN_OUT", chk.APPROVALS))
    rec = {
        "schema": "refute-v0513-m227-approval-2",
        "checked_at": dt.datetime.now(dt.UTC).isoformat(),
        "run": out.parent.name,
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
    # Each run REPLACES the record (AH3 review, round 2, finding 2): a later failed check
    # invalidates an earlier pass. Written to a temporary file, then replaced atomically.
    chk.APPROVALS.mkdir(parents=True, exist_ok=True)
    text = json.dumps(rec, indent=1) + "\n"
    tmp = chk.APPROVALS / f"{cid}.json.tmp"
    tmp.write_text(text, encoding="utf-8", newline="\n")
    os.replace(tmp, chk.APPROVALS / f"{cid}.json")
    (out / "approval.json").write_text(text, encoding="utf-8", newline="\n")
    print(json.dumps({"passed": rec["passed"], "checks": checks}))
    return 0 if rec["passed"] else 3


if __name__ == "__main__":
    raise SystemExit(main())
