"""v0.5.19 block DF (#218, #224): does CAOM's ``dataRights`` filter of ``runner19.caom_request``
("PUBLIC") match MAST's documented value ("public")? One count per spelling for the historical
Sector 107 (public and exposed), with no release window: sector-level metadata only. Labels:
``exploratory``, ``method_status: not_validated``.

    python caom_rights_case.py <out.json>
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import runner19 as r  # noqa: E402

SECTOR = 107


def main() -> int:
    out = {}
    orig = r.caom_request
    for value in ("PUBLIC", "public"):

        def req(sector, lo, hi, _v=value):
            q = orig(sector, lo, hi)
            for f in q["params"]["filters"]:
                if f["paramName"] == "dataRights":
                    f["values"] = [_v]
            return q

        r.caom_request = req
        try:
            out[value] = r.caom_count(SECTOR, None, None)
        finally:
            r.caom_request = orig
    rec = {"schema": "refute-v0519-source-1",
           "labels": ["exploratory", "method_status: not_validated"],
           "question": "is the CAOM dataRights filter case-insensitive?", "sector": SECTOR,
           "counts": out}  # fmt: skip
    Path(sys.argv[1]).write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v["count"] for k, v in out.items()}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
