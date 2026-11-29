"""BJ1 (#218): the redirect chain of a MAST Download/file request (an exploratory diagnostic,
logged before it runs in step3/redirect/bj1-question.md).

    mast_redirect_probe.py

For each of the two public tutorial products below (whose TIC must be in neither frozen list):
the same request as s3_screen (GET https://mast.stsci.edu/api/v0.1/Download/file?uri=
mast:TESS/product/<file>), WITHOUT following redirects; the status and the Location header
(scheme, host, path; the query reduced to its parameter names, so that no signed token is
stored); then each https hop, one at a time, until a status that is not a redirect or 5 hops.
Every response is closed after its headers: no body byte is read and no product byte is stored.
Writes bj1-redirect-diagnostic.json and transfer.json (an upper estimate of the inbound bytes).
Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import http.client
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import parse_qs, urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[4]
MAST = "https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/"
PRODUCTS = (
    "tess2018206045859-s0001-0000000025155310-0120-s_lc.fits",
    "tess2018292075959-s0004-0000000025155310-0124-s_lc.fits",
)
SCREEN_MANIFEST = "docs/validation/v0.5.13/manifests/s3-screening-manifest-2.json"
POOLS = "docs/validation/v0.5.13/step3/pools-r3.json"
REDIRECTS = (301, 302, 303, 307, 308)
MAX_HOPS = 5
HEADER_BOUND = 65536  # an upper estimate of the bytes received per response (headers, buffer)
AGENT = "refute-redirect-probe/0.5.13"


def tic_of(file: str) -> int:
    m = re.match(r"^tess\d{13}-s\d{4}-(\d{16})-\d{4}-s_lc\.fits$", file)
    if not m:
        raise SystemExit(f"not a SPOC 2-minute product name: {file}")
    return int(m.group(1))


def frozen_tics() -> set[int]:
    man = json.loads((ROOT / SCREEN_MANIFEST).read_text(encoding="utf-8"))
    tics = {r["tic"] for p in ("DEV-H", "DEV-T") for r in man["lists"][p]}
    pools = json.loads((ROOT / POOLS).read_text(encoding="utf-8"))
    return tics | {r["tic"] for r in pools["stars"]}


def describe(location: str | None) -> dict | None:
    """The Location's scheme, host and path; the query reduced to its parameter names."""
    if location is None:
        return None
    p = urlsplit(location)
    return {"scheme": p.scheme, "host": p.hostname, "port": p.port, "path": p.path,
            "query_parameters": sorted(parse_qs(p.query, keep_blank_values=True))}  # fmt: skip


def one_hop(url: str) -> dict:
    p = urlsplit(url)
    conn = http.client.HTTPSConnection(p.hostname, p.port or 443, timeout=60)
    target = p.path + (f"?{p.query}" if p.query else "")
    try:
        conn.request("GET", target, headers={"User-Agent": AGENT})
        resp = conn.getresponse()
        status = resp.status
        location = resp.getheader("Location")
        resp.close()  # no body byte is read
    finally:
        conn.close()
    return {"status": status, "location": location}


def main() -> int:
    tics = frozen_tics()
    for file in PRODUCTS:
        if tic_of(file) in tics:
            print(json.dumps({"refused": f"{file}: its TIC is in a frozen list"}))
            return 2
    out_rows, responses = [], 0
    for file in PRODUCTS:
        url, hops = MAST + file, []
        for _ in range(MAX_HOPS + 1):
            host = urlsplit(url).hostname
            got = one_hop(url)
            responses += 1
            hops.append({"host": host, "status": got["status"],
                         "location": describe(got["location"])})  # fmt: skip
            if got["status"] not in REDIRECTS or not got["location"]:
                break
            nxt = urljoin(url, got["location"])
            if urlsplit(nxt).scheme != "https" or len(hops) > MAX_HOPS:
                break
            url = nxt
        out_rows.append({"product": file, "tic": tic_of(file), "hops": hops,
                         "final_status": hops[-1]["status"],
                         "hosts": [h["host"] for h in hops]})  # fmt: skip
    doc = {
        "schema": "refute-v0513-bj1-redirect-diagnostic-1",
        "labels": ["exploratory", "post hoc", "method_status: not_validated"],
        "question": "docs/validation/v0.5.13/step3/redirect/bj1-question.md",
        "request": MAST + "<file>",
        "rule": "GET without following redirects; each https hop followed one at a time, at most "
        f"{MAX_HOPS}; every response closed after its headers (no body byte read)",
        "products": out_rows,
        "hosts_seen": sorted(
            {h for r in out_rows for h in r["hosts"]}
            | {
                (h["location"] or {}).get("host")
                for r in out_rows
                for h in r["hops"]
                if h["location"]
            }
        ),  # fmt: skip
    }
    out = Path(os.environ["REFUTE_RUN_OUT"])
    (out / "bj1-redirect-diagnostic.json").write_text(
        json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n"
    )
    basis = f"an upper estimate: {HEADER_BOUND} bytes per response, headers only"
    transfer = {"inbound_bytes": responses * HEADER_BOUND, "basis": basis}
    (out / "transfer.json").write_text(json.dumps(transfer), encoding="utf-8")
    print(json.dumps({"products": len(out_rows), "responses": responses,
                      "hosts_seen": doc["hosts_seen"]}))  # fmt: skip
    return 0


if __name__ == "__main__":
    sys.exit(main())
