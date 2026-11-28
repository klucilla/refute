"""Step 3 (#224), unit ``s3-kic-positions``: the positions of the 9 Kepler certified FPs without a
TIC (AQ2, #218), read from MAST's Kepler Input Catalog (version 10), by the KIC IDs recorded in
``docs/validation/v0.5.13/step3/census-rows.json``. Nothing else is downloaded; the positions
are used only when the screening manifest is rebuilt.

One GET per KIC, sequential, to the documented search interface (the Kepler archive manual,
https://archive.stsci.edu/kepler/manuals/archive_manual.htm, read 2026-11-28; ``kic_degree_ra``
is the right ascension in decimal degrees, J2000, and ``kic_dec`` the declination):

    https://archive.stsci.edu/kepler/kic10/search.php?action=Search&kic_kepler_id=<KIC>
        &selectedColumnsCsv=kic_kepler_id,kic_degree_ra,kic_dec&outputformat=CSV&max_records=5

For each response: the URL, the UTC time, the byte count, the SHA-256 and the raw text are
recorded; the position is the row whose first field is the KIC. A response with no such row, or
with several, gives no position. The inbound bytes are written to ``transfer.json``. Output:
``kic-positions.json``. Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import os
import sys
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
ROWS = "docs/validation/v0.5.13/step3/census-rows.json"
BASE = "https://archive.stsci.edu/kepler/kic10/search.php"
COLUMNS = "kic_kepler_id,kic_degree_ra,kic_dec"


def url_for(kic: int) -> str:
    q = {
        "action": "Search",
        "kic_kepler_id": str(kic),
        "selectedColumnsCsv": COLUMNS,
        "outputformat": "CSV",
        "max_records": "5",
    }
    return BASE + "?" + urllib.parse.urlencode(q)


def parse(text: str, kic: int) -> tuple[list[float] | None, str]:
    hits = []
    for row in csv.reader(io.StringIO(text)):
        if row and row[0].strip() == str(kic) and len(row) >= 3:
            try:
                ra, dec = float(row[1]), float(row[2])
            except ValueError:
                continue
            if math.isfinite(ra) and math.isfinite(dec):
                hits.append([ra, dec])
    if len(hits) == 1:
        return hits[0], "one row for the KIC"
    return None, f"{len(hits)} rows for the KIC"


def main() -> int:
    rows = json.loads((ROOT / ROWS).read_text(encoding="utf-8"))["rows"]
    targets = [(r["id"], int(r["kepid"])) for r in rows if r.get("arm") == "certified_fp"]
    if len(targets) != 9:
        print(json.dumps({"refused": f"{len(targets)} Kepler rows, not 9"}))
        return 3
    out, inbound = [], 0
    for koi, kic in targets:
        url = url_for(kic)
        utc = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
        try:
            with urllib.request.urlopen(url, timeout=120) as resp:  # noqa: S310
                raw = resp.read()
                status = resp.status
        except OSError as exc:
            out.append({"koi": koi, "kic": kic, "url": url, "utc": utc,
                        "error": type(exc).__name__, "position": None})  # fmt: skip
            continue
        inbound += len(raw)
        text = raw.decode("utf-8", errors="replace")
        pos, why = parse(text, kic)
        out.append({"koi": koi, "kic": kic, "url": url, "utc": utc, "http_status": status,
                    "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
                    "position_deg_j2000": pos, "parse": why, "response": text})  # fmt: skip
    run_out = Path(os.environ["REFUTE_RUN_OUT"])
    (run_out / "transfer.json").write_text(json.dumps({"inbound_bytes": inbound}) + "\n",
                                           encoding="utf-8")  # fmt: skip
    doc = {
        "schema": "refute-v0513-s3-kic-positions-1",
        "mode": "exploratory",
        "method_status": "not_validated",
        "decision": "AQ2 (#218)",
        "source": "MAST Kepler Input Catalog, version 10 (kic10/search.php)",
        "documentation": "https://archive.stsci.edu/kepler/manuals/archive_manual.htm (read "
        "2026-11-28)",
        "rows": ROWS,
        "results": out,
    }
    (run_out / "kic-positions.json").write_text(
        json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n"
    )
    brief = [{k: r.get(k) for k in ("koi", "kic", "position_deg_j2000", "sha256", "bytes",
                                    "utc", "error")} for r in out]  # fmt: skip
    sys.stdout.write(json.dumps({"inbound_bytes": inbound, "results": brief}, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
