"""BK3 (#218): check, by script, the single approval text prepared for the maintainer: it holds
every term the tools require (s3_screen.CHAIN_TERMS), the two approval lines the tools read
(APPROVE-S3-SCREEN2 and APPROVE-S3-CHAIN2, each followed by the screening manifest's SHA-256
read from its committed blob) each alone on a line, and no other approval line. Read only.

    bk3_text_check.py <text file> <manifest path>

Prints one JSON line. Offline except git. Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parents[3]
sys.path.insert(0, str(TOOLS))


def main() -> int:
    import s3_gate  # noqa: PLC0415
    import s3_screen as sc  # noqa: PLC0415

    text = (ROOT / sys.argv[1]).read_text(encoding="utf-8")
    man_rel = sys.argv[2]
    blob = subprocess.run(  # noqa: S603
        ["git", "show", f"HEAD:{man_rel}"],  # noqa: S607
        cwd=ROOT, capture_output=True, check=False,
    ).stdout  # fmt: skip
    sha = hashlib.sha256(blob).hexdigest()
    lines = [x.strip() for x in text.replace("\r\n", "\n").split("\n")]
    want = [s3_gate.approval_line(k, sha) for k in (sc.SCREEN_KIND, sc.CHAIN_KIND)]
    approve_lines = [x for x in lines if re.match(r"^APPROVE-", x)]
    missing = [t for t in sc.CHAIN_TERMS if t not in text]
    doc = {
        "manifest": man_rel,
        "manifest_blob_sha256": sha,
        "approval_lines": want,
        "approval_lines_alone": {w: w in lines for w in want},
        "other_approval_lines": [x for x in approve_lines if x not in want],
        "chain_terms": list(sc.CHAIN_TERMS),
        "missing_terms": missing,
        "text_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
    }
    doc["ok"] = (
        all(doc["approval_lines_alone"].values())
        and not doc["other_approval_lines"]
        and not missing
        and bool(blob)
    )
    print(json.dumps(doc))
    return 0


if __name__ == "__main__":
    sys.exit(main())
