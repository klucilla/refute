"""v0.5.19 block DF (#218, #224): the eligibility rule's four CAOM counts (``runner19.caom_count``,
revision 3: public SPOC 2-minute timeseries, ``dataRights`` public) on two sectors already public
(107 and 108), with a past "lock" (2026-11-06) and "cutoff" (2026-12-26): one integer per count,
no identifier, sector-level metadata only. Also one population count without the ``dataRights``
filter per sector, to show what that filter does. It supersedes, for the current request,
``caom_release_check.py`` and its record, which used the request before ``dataRights`` was added
and stay as historical evidence. Labels: ``exploratory``, ``method_status: not_validated``.

    python caom_release_check2.py <out.json>
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import runner19 as r  # noqa: E402

LOCK_UTC, CUTOFF_UTC = "2026-11-06T00:00:00Z", "2026-12-26T00:00:00Z"
SECTORS = (107, 108)


def main() -> int:
    rec = {"schema": "refute-v0519-caom-release-check-2", "labels": r.LABELS,
           "runner_schema": r.SCHEMA, "lock_utc": LOCK_UTC, "cutoff_utc": CUTOFF_UTC,
           "started_utc": r.utc_text(r.utc_now()), "counts": []}  # fmt: skip
    orig = r.caom_request
    for s in SECTORS:
        for name, (lo, hi) in r.eligibility_queries(s, LOCK_UTC, CUTOFF_UTC).items():
            rec["counts"].append({"sector": s, "query": name} | r.caom_count(s, lo, hi))

        def no_rights(sector, lo, hi):
            q = orig(sector, lo, hi)
            q["params"]["filters"] = [f for f in q["params"]["filters"]
                                      if f["paramName"] != "dataRights"]  # fmt: skip
            return q

        r.caom_request = no_rights
        try:
            rec["counts"].append({"sector": s, "query": "population without dataRights"}
                                 | r.caom_count(s, None, None))  # fmt: skip
        finally:
            r.caom_request = orig
    rec["finished_utc"] = r.utc_text(r.utc_now())
    Path(sys.argv[1]).write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    for c in rec["counts"]:
        print(c["sector"], c["query"], c["count"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
