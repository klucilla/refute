"""v0.5.19 block DF (#218, #224): the sources record of the two MAST CAOM fields the eligibility
rule uses (``t_obs_release``, ``dataRights``), from MAST's field page: URL, UTC retrieval time,
SHA-256 of the bytes, and short literal excerpts (the rows of the two fields). Documentation only;
no observation is queried. Labels: ``exploratory``, ``method_status: not_validated``.

    python caom_fields.py <out.json>
"""

from __future__ import annotations

import datetime as dt
import hashlib
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

URL = "https://mast.stsci.edu/api/v0/_c_a_o_mfields.html"
FIELDS = ("t_obs_release", "dataRights")


def row_text(page: str, field: str) -> str | None:
    """The text of the table row whose first cell is ``field`` (tags removed, spaces folded)."""
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", page, flags=re.S | re.I):
        raw = re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, flags=re.S | re.I)
        text = [html.unescape(re.sub(r"<[^>]+>", " ", c)) for c in raw]
        cells = [re.sub(r"\s+", " ", c).strip() for c in text]
        if cells and cells[0] == field:
            return " | ".join(cells)
    return None


def main() -> int:
    out = Path(sys.argv[1])
    t = dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    req = urllib.request.Request(URL, headers={"User-Agent": "refute-capture"})
    with urllib.request.urlopen(req, timeout=120) as r:  # noqa: S310
        data, status = r.read(), int(r.status)
    page = data.decode("utf-8", "replace")
    rows = {f: row_text(page, f) for f in FIELDS}
    rec = {"schema": "refute-v0519-source-1",
           "labels": ["exploratory", "method_status: not_validated"],
           "url": URL, "retrieved_utc": t, "status": status, "bytes": len(data),
           "sha256": hashlib.sha256(data).hexdigest(), "excerpts": rows,
           "use": "the eligibility rule counts public SPOC 2-minute timeseries by t_obs_release "
                  "windows (runner19.caom_request)"}  # fmt: skip
    out.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(status, rec["sha256"], json.dumps(rows))
    return 0 if all(rows.values()) else 2


if __name__ == "__main__":
    raise SystemExit(main())
