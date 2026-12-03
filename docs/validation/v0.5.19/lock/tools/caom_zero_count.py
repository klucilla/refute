"""v0.5.19 block DG (#218, #224; LOCKPREP-V0519, item 2): the pre-lock count-only query of the
candidate sectors. For each sector, two MAST CAOM counts of SPOC 2-minute timeseries
(``obs_collection`` TESS, ``dataproduct_type`` timeseries, ``provenance_name`` SPOC,
``t_exptime`` 119 to 121 s, the sector's ``sequence_number``): one with ``dataRights`` public, one
with no rights filter. Each record keeps the exact request, the URL, the UTC time before the
request and after the response body was read (full precision), the HTTP status, the raw response
text and its SHA-256, and the parsed count: one integer per query, no identifier, sector-level
metadata only. Labels: ``exploratory``, ``method_status: not_validated``.

The record is committed before the lock; ``runner19.zero_count_ok`` re-derives each count from the
stored response bytes and checks the request against ``runner19.caom_request``.

    python caom_zero_count.py <out.json>
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

URL = "https://mast.stsci.edu/api/v0/invoke"
UA = {"User-Agent": "refute-capture"}
SECTORS = (109, 110, 111)


def request(sector: int, rights: str | None) -> dict:
    filters = [
        {"paramName": "obs_collection", "values": ["TESS"]},
        {"paramName": "dataproduct_type", "values": ["timeseries"]},
        {"paramName": "provenance_name", "values": ["SPOC"]},
    ]
    if rights is not None:
        filters.append({"paramName": "dataRights", "values": [rights]})
    filters += [
        {"paramName": "sequence_number", "values": [int(sector)]},
        {"paramName": "t_exptime", "values": [{"min": 119, "max": 121}]},
    ]
    return {"service": "Mast.Caom.Filtered", "format": "json",
            "params": {"columns": "COUNT_BIG(*)", "filters": filters}}  # fmt: skip


def now() -> str:
    return dt.datetime.now(dt.UTC).isoformat(timespec="microseconds").replace("+00:00", "Z")


def count_of(raw: bytes) -> int | None:
    try:
        d = json.loads(raw.decode("utf-8"))
        rows = d.get("data") or []
        n = (
            next(iter(rows[0].values()))
            if d.get("status") == "COMPLETE" and len(rows) == 1
            else None
        )
    except (ValueError, AttributeError, StopIteration, IndexError):
        return None
    return n if isinstance(n, int) and not isinstance(n, bool) and n >= 0 else None


def query(sector: int, rights: str | None) -> dict:
    req = request(sector, rights)
    body = urllib.parse.urlencode({"request": json.dumps(req, sort_keys=True)}).encode()
    form = {"Content-Type": "application/x-www-form-urlencoded"}
    t0 = now()
    r = urllib.request.Request(URL, data=body, headers=UA | form)
    with urllib.request.urlopen(r, timeout=120) as resp:  # noqa: S310
        status, raw = int(resp.status), resp.read()
    t1 = now()  # after the body was read
    return {"sector": sector, "rights": rights or "any", "request": req, "url": URL,
            "requested_utc": t0, "completed_utc": t1, "status": status,
            "response_text": raw.decode("utf-8"),
            "response_sha256": hashlib.sha256(raw).hexdigest(), "count": count_of(raw)}  # fmt: skip


def main() -> int:
    rec = {"schema": "refute-v0519-caom-zero-count-1",
           "labels": ["exploratory", "method_status: not_validated"],
           "authority": "LOCKPREP-V0519, item 2 (#218, comment 7388615839)",
           "started_utc": now(), "queries": []}  # fmt: skip
    for s in SECTORS:
        for rights in ("PUBLIC", None):
            rec["queries"].append(query(s, rights))
    rec["finished_utc"] = now()
    Path(sys.argv[1]).write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    for q in rec["queries"]:
        print(q["sector"], q["rights"], q["status"], q["count"], q["completed_utc"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
