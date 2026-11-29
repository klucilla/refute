"""BN3 (#218): check, by script, the single approval comment prepared for the maintainer (the
rerun ``bm-diag-v2`` and the adoption of amendment 10). Read only.

    bn3_text_check.py <text file>

Every SHA-256 and commit is read here from git (HEAD's blobs and log), never typed. It checks:
- the two approval lines, each alone on a line: ``APPROVE-BM-DIAG <plan v2 SHA-256>`` (the line
  ``bm_approval.py`` records and ``bm_diag_v2`` gates on) and ``APPROVE-BN-AMENDMENT-10
  <amendment 10 SHA-256>`` (the adoption token, as amendment 9's ``APPROVE-BH-AMENDMENT-9``), and
  no other line starting with ``APPROVE-``;
- the gate itself: a record built from the text by ``bm_approval.record`` (as an unedited
  comment by the maintainer) passes ``bm_diag_v2.approval_problems`` with the committed plan,
  tool, unit and procedure commit;
- the text names, as whole hexadecimal tokens: the plan's, tool's and unit's SHA-256 and their
  commit; the recorder's and its unit's SHA-256; amendment 10's SHA-256 and its commit; the
  panel result's SHA-256;
- the required terms (the reason, the procedure's limits and the labels).

Prints one JSON line. Offline except git. Labels: exploratory, post hoc,
method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parents[3]
sys.path.insert(0, str(TOOLS))

AMENDMENT_10 = "docs/plans/v0.5.13-charter-amendment-10-fresh-stars.md"
RECORDER = "docs/validation/v0.5.13/tools/bm_approval.py"
RECORDER_UNIT = "docs/validation/v0.5.13/units/bm-approval.json"
TERMS = (
    "rerun",
    "Process diet 2, item 4",
    "single use",
    "3,000 CPU-s",
    "no download",
    "exploratory",
    "post hoc",
    "method_status: not_validated",
    "panel_passes",
    "upper-clip",
    "amendment 10",
    "position 121",
    "10 GB",
)


def last_commit(sc, *rels: str) -> str:
    out = sc._git("log", "-1", "--format=%H", "HEAD", "--", *rels)  # noqa: SLF001
    return out.stdout.decode().strip() if out.returncode == 0 else ""


def main() -> int:
    import bm_approval as ba  # noqa: PLC0415
    import bm_diag_v2 as bd  # noqa: PLC0415
    import s3_screen as sc  # noqa: PLC0415

    text = (ROOT / sys.argv[1]).read_text(encoding="utf-8")
    plan, tool, unit = sc.blob_sha(bd.PLAN), sc.blob_sha(bd.TOOL), sc.blob_sha(bd.UNIT)
    commit = bd.procedure_commit()
    amend = sc.blob_sha(AMENDMENT_10)
    amend_commit = last_commit(sc, AMENDMENT_10)
    result = sc.blob_sha(bd.RESULT_R)
    tokens = {
        "plan_v2": plan,
        "tool": tool,
        "unit": unit,
        "procedure_commit": commit,
        "recorder": sc.blob_sha(RECORDER),
        "recorder_unit": sc.blob_sha(RECORDER_UNIT),
        "amendment_10": amend,
        "amendment_10_commit": amend_commit,
        "panel_result": result,
    }
    lines = [x.strip() for x in text.replace("\r\n", "\n").split("\n")]
    want = [ba.approval_line(plan or ""), f"APPROVE-BN-AMENDMENT-10 {amend}"]
    approve_lines = [x for x in lines if re.match(r"^APPROVE-", x)]
    comment = {
        "id": 0,
        "issue_url": "https://api.github.com/repos/klucilla/refute/issues/218",
        "user": {"login": ba.MAINTAINER},
        "created_at": "check",
        "updated_at": "check",
        "body": text,
    }
    rec = ba.record("check", comment, plan or "")
    gate = bd.approval_problems(rec, plan, tool, unit, commit)
    doc = {
        "tokens": tokens,
        "tokens_named": {k: bool(v) and bd.has_token(text, v) for k, v in tokens.items()},
        "approval_lines": want,
        "approval_lines_alone": {w: w in lines for w in want},
        "other_approval_lines": [x for x in approve_lines if x not in want],
        "recorder_accepts": ba.record_ok(rec),
        "gate_problems": gate,
        "missing_terms": [t for t in TERMS if t not in text],
        "text_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
    }
    doc["ok"] = (
        all(doc["tokens_named"].values())
        and all(doc["approval_lines_alone"].values())
        and not doc["other_approval_lines"]
        and doc["recorder_accepts"]
        and not gate
        and not doc["missing_terms"]
    )
    print(json.dumps(doc))
    return 0


if __name__ == "__main__":
    sys.exit(main())
