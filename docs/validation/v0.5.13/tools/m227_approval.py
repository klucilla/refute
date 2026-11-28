"""Step 2 (#227), unit ``m227-approval``: an OPTIONAL preview of the approval check, before the
probe's launch. It has no effect on the lock (AI1, item 2): the check that counts is made by
``launch_v6.py`` under its lock, just before the consumption is written, with the same function
(``m227_launch_check.approval_query``).

    m227_approval.py <the #218 approval comment URL> [check-<digits>]

It reads the comment once through the GitHub API and reports whether it would pass:
- the URL is exactly ``https://github.com/klucilla/refute/issues/218#issuecomment-<digits>``,
  and the API's ``html_url`` is that same URL, on issue #218;
- the author is the maintainer's account (``klucilla``);
- the body holds, alone on a line, ``APPROVE-PROBE m227 <binding SHA-256>`` for the committed
  binding ``manifests/m227-binding.json``;
- the comment was created after the order proof's CI run;
- it was never edited (``updated_at`` equal to ``created_at``).

Note: the agent posts on #218 through the same account, so the author check alone does not tell
the maintainer from the agent; the approval line, which names the binding, does. The agent never
writes that line, completed and alone on a line, in its own comments.

The optional second argument only distinguishes a later re-check of the same URL (the launcher
refuses identical arguments). Writes ``$REFUTE_RUN_OUT/approval.json`` (no body text: its
SHA-256). Exit 0 if it would pass, 3 otherwise. Network: one GitHub API read.
"""

from __future__ import annotations

import json
import os
import re
import sys
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
chk = types.ModuleType("m227_launch_check")
chk.__file__ = str(HERE / "m227_launch_check.py")
exec(compile(Path(chk.__file__).read_text(encoding="utf-8"), chk.__file__, "exec"), chk.__dict__)  # noqa: S102


def main() -> int:
    args = sys.argv[1:]
    ok_args = len(args) == 1 or (len(args) == 2 and re.fullmatch(r"check-[0-9]{1,6}", args[1]))
    url = args[0] if args and ok_args else ""
    try:
        _, bsha = chk.binding_snapshot()
        _, _, receipt = chk.receipt_snapshot(bsha)
        snap = chk.approval_query(url, bsha, receipt)
    except (OSError, ValueError) as exc:
        print(json.dumps({"passed": False, "why": str(exc)}))
        return 3
    out = Path(os.environ["REFUTE_RUN_OUT"])
    (out / "approval.json").write_text(json.dumps(snap, indent=1) + "\n", encoding="utf-8",
                                       newline="\n")  # fmt: skip
    print(json.dumps({"passed": snap["passed"], "checks": snap["checks"]}))
    return 0 if snap["passed"] else 3


if __name__ == "__main__":
    raise SystemExit(main())
