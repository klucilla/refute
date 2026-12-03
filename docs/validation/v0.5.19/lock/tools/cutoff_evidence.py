"""v0.5.19 block DF (#218, #224): sector-level evidence for the lock draft's release cutoff.

Labels: ``exploratory``, ``method_status: not_validated``. Sector metadata only (ADOPT-V0519 item 4,
the pool rule section 2): no light curve, target list or product index is opened. It reads
- the TSSC sector table (observation start and stop dates per sector),
- MAST's "TESS Holdings Available by MAST Service" page (its "Next TESS Data Expected" lines),
- MAST's release-note index (DRN number and sector per row, and its "Last Modified" line),
- HTTP HEAD of MAST's per-sector bulk download scripts ``tesscurl_sector_<S>_lc.sh`` (headers
  only: status, Last-Modified, Content-Length; the body, a product index, is never read),
- the MAST CAOM count of public TESS SPOC 2-minute timeseries observations per sector
  (``COUNT_BIG(*)``: one integer, no identifier),
and writes one JSON record with each source's URL, UTC retrieval time and SHA-256 of the bytes
received (for a HEAD, of its status line and headers as received). The lag table is the bulk
script's Last-Modified minus the sector's stop date.

    python cutoff_evidence.py <out.json>
"""

from __future__ import annotations

import datetime as dt
import hashlib
import html
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

UA = {"User-Agent": "refute-metadata"}
TSSC = "https://heasarc.gsfc.nasa.gov/docs/tess/sector.html"
HOLDINGS = "https://outerspace.stsci.edu/spaces/TESS/pages/35094700/TESS+Holdings+Available+by+MAST+Service"
DRN = "https://archive.stsci.edu/tess/tess_drn.html"
SCRIPTS = "https://archive.stsci.edu/missions/tess/download_scripts/sector/"
CAOM = "https://mast.stsci.edu/api/v0/invoke"
HISTORY = [*range(70, 76), *range(84, 90), *range(96, 109)]
CANDIDATES = [109, 110, 111, 112]
LAST_MODIFIED = r"Last Modified: [A-Z][a-z]{2} \d{1,2}, \d{4} \d{2}:\d{2}"
MONTHS = {
    m: i
    for i, m in enumerate(
        ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1
    )
}


def now() -> str:
    return dt.datetime.now(dt.UTC).isoformat(timespec="seconds")


def get(url: str) -> dict:
    t = now()
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        data = r.read()
        status = r.status
    return {"url": url, "retrieved_utc": t, "status": status, "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(), "_data": data}  # fmt: skip


def head(url: str) -> dict:
    t = now()
    req = urllib.request.Request(url, method="HEAD", headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            status, headers = r.status, r.headers
    except urllib.error.HTTPError as exc:
        status, headers = exc.code, exc.headers
    block = f"HTTP {status}\n" + "".join(f"{k}: {v}\n" for k, v in headers.items())
    return {"url": url, "retrieved_utc": t, "status": status,
            "last_modified": headers.get("Last-Modified"),
            "content_length": headers.get("Content-Length"),
            "headers_sha256": hashlib.sha256(block.encode("utf-8")).hexdigest()}  # fmt: skip


def caom_count(sector: int) -> dict:
    req = {"service": "Mast.Caom.Filtered", "format": "json", "params": {
        "columns": "COUNT_BIG(*)", "filters": [
            {"paramName": "obs_collection", "values": ["TESS"]},
            {"paramName": "dataproduct_type", "values": ["timeseries"]},
            {"paramName": "provenance_name", "values": ["SPOC"]},
            {"paramName": "sequence_number", "values": [sector]},
            {"paramName": "t_exptime", "values": [{"min": 119, "max": 121}]}]}}  # fmt: skip
    body = urllib.parse.urlencode({"request": json.dumps(req, sort_keys=True)}).encode()
    t = now()
    r = urllib.request.Request(CAOM, data=body, headers=UA | {
        "Content-Type": "application/x-www-form-urlencoded"})  # fmt: skip
    with urllib.request.urlopen(r, timeout=120) as resp:
        data = resp.read()
    d = json.loads(data.decode("utf-8"))
    rows = d.get("data") or []
    n = next(iter(rows[0].values())) if rows else None
    return {"url": CAOM, "request": req, "retrieved_utc": t, "status": d.get("status"),
            "count": n, "sha256": hashlib.sha256(data).hexdigest()}  # fmt: skip


def text_of(data: bytes) -> str:
    s = re.sub(r"(?is)<(script|style).*?</\1>", " ", data.decode("utf-8", "replace"))
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s))


def date_of(text: str) -> str:
    y, mon, d = text.split()
    return dt.date(int(y), MONTHS[mon[:3]], int(d)).isoformat()


def tssc_rows(data: bytes) -> dict[int, list[dict]]:
    """Every (start, stop) row per sector; a sector may have more than one row (s099)."""
    out: dict[int, list[dict]] = {}
    pat = re.compile(r"\bs0*(\d{2,4})\b(?:(?!\bs0*\d{2,4}\b).){0,200}?"
                     r"(\d{4} [A-Z][a-z]{2} \d{2}) (\d{4} [A-Z][a-z]{2} \d{2})")  # fmt: skip
    for m in pat.finditer(text_of(data)):
        row = {"start": date_of(m.group(2)), "stop": date_of(m.group(3))}
        rows = out.setdefault(int(m.group(1)), [])
        if row not in rows:
            rows.append(row)
    return out


def main() -> int:
    out_path = sys.argv[1]
    rec: dict = {"schema": "refute-v0519-cutoff-evidence-1",
                 "labels": ["exploratory", "method_status: not_validated"],
                 "scope": "sector-level metadata only; no light curve, target list or product "
                 "index opened (ADOPT-V0519 item 4; the pool rule, section 2)",
                 "started_utc": now()}  # fmt: skip
    t = get(TSSC)
    rows = tssc_rows(t.pop("_data"))
    rec["tssc_sector_table"] = t | {"rows": {str(k): v for k, v in sorted(rows.items())}}
    h = get(HOLDINGS)
    txt = text_of(h.pop("_data"))
    rec["mast_holdings_page"] = h | {
        "statements": re.findall(
            r"(Next TESS [^:]{0,80}: .{0,120}?Likely Date[^:]{0,40}: \d{2} [A-Z][a-z]{2} \d{4})",
            txt,
        )
    }
    d = get(DRN)
    txt = text_of(d.pop("_data"))
    rec["mast_release_note_index"] = d | {
        "rows": [{"drn": int(a), "sector": int(b)} for a, b in
                 re.findall(r"DRN (\d+) Sector (\d+)\b", txt)],
        "last_modified_line": (re.findall(LAST_MODIFIED, txt) or [None])[-1]}  # fmt: skip
    rec["bulk_lc_scripts_head"] = {
        str(s): head(f"{SCRIPTS}tesscurl_sector_{s}_lc.sh") for s in [*HISTORY, *CANDIDATES]
    }
    rec["caom_spoc_2min_counts"] = {str(s): caom_count(s) for s in [107, 108, *CANDIDATES]}
    lags = []
    for s in HISTORY:
        lm = rec["bulk_lc_scripts_head"][str(s)]["last_modified"]
        stops = rows.get(s)
        if not lm or not stops:
            lags.append({"sector": s, "lag_days": None, "why": "no date"})
            continue
        released = dt.datetime.strptime(lm, "%a, %d %b %Y %H:%M:%S GMT").date()
        stop = max(dt.date.fromisoformat(r["stop"]) for r in stops)
        lags.append({"sector": s, "stop": stop.isoformat(), "lc_script_last_modified": lm,
                     "lag_days": (released - stop).days})  # fmt: skip
    rec["lags"] = lags
    rec["finished_utc"] = now()
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
    for x in lags:
        print(x)
    print({s: v["status"] for s, v in rec["bulk_lc_scripts_head"].items() if int(s) >= 107})
    print({s: v["count"] for s, v in rec["caom_spoc_2min_counts"].items()})
    print(rec["mast_holdings_page"]["statements"])
    print(
        rec["mast_release_note_index"]["rows"][:3],
        rec["mast_release_note_index"]["last_modified_line"],
    )
    print({k: v for k, v in rows.items() if k >= 107})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
