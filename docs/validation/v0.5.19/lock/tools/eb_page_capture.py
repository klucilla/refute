"""v0.5.19 block DN (#218, #224; PREPLOCK-V0519 item 2 (d)): one capture of the TESS-EBs HLSP
page (not the catalogue), to record which v1.0 catalogue link it carries.

Labels: ``exploratory``, ``method_status: not_validated``. The page's text names the v1.0
catalogue ``hlsp_tess-ebs_tess_lcf_s0001-s0026_tess_v1.0_cat.csv`` while its download link may
read ``..._lcf-ffi_...``: the lock build resolves the one link that ``build_lock.EB_HREF`` matches.
Only the page is fetched (no catalogue row, no TIC); the record keeps its URL, UTC times, status,
SHA-256, the page as base64, and every catalogue name and link found in it.

    python eb_page_capture.py <out.json>
"""

from __future__ import annotations

import base64
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import build_lock as bl  # noqa: E402

NAME = re.compile(r"hlsp_tess-ebs_tess_[a-z-]+_s0001-s0026_tess_v1\.0_cat\.csv")


def main(argv: list[str] | None = None) -> int:
    out = Path((argv or sys.argv[1:])[0])
    data, rec = bl.fetch(bl.EB_PAGE)
    text = data.decode("utf-8", "replace")
    rec |= {
        "schema": "refute-v0519-eb-page-1",
        "labels": bl.LABELS,
        "names_in_page": sorted(set(NAME.findall(text))),
        "links_matching_eb_href": sorted(set(bl.EB_HREF.findall(text))),
        "page_base64": base64.b64encode(data).decode("ascii"),
    }
    out.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(rec["status"], rec["sha256"], rec["names_in_page"], rec["links_matching_eb_href"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
