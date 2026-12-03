"""v0.5.19 block DF (#218, #224): a check of the eligibility rule's CAOM evidence on two sectors
already public (107 and 108), sector-level metadata only: the number of public TESS SPOC 2-minute
timeseries per sector whose ``t_obs_release`` (MJD) is in a window (``runner19.caom_request``;
one integer each, no identifier). Labels: ``exploratory``, ``method_status: not_validated``.

    python caom_release_check.py <out.json>
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import runner19 as r  # noqa: E402

WINDOWS = [(0.0, 61350.0), (61350.0, 61400.0)]  # MJD 61350 = 2026-11-06, 61400 = 2026-12-26


def main() -> int:
    rec = {"schema": "refute-v0519-caom-release-check-1", "labels": r.LABELS,
           "started_utc": r.utc_text(r.utc_now()), "counts": []}  # fmt: skip
    for s in (107, 108):
        for lo, hi in WINDOWS:
            n, q = r.caom_count(s, lo, hi)
            rec["counts"].append({"sector": s, "mjd_min": lo, "mjd_max": hi, "count": n,
                                  "response_sha256": q["sha256"]})  # fmt: skip
    rec["finished_utc"] = r.utc_text(r.utc_now())
    Path(sys.argv[1]).write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    for c in rec["counts"]:
        print(c["sector"], c["mjd_min"], c["mjd_max"], c["count"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
