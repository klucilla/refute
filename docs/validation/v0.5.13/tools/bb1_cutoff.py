"""BB1 (#218): the totals charged just before and just after block AZ's record on #218, read from
the meter's journal and ledger, for the dated correction of charter amendment 8's section 3.
Read only.

    bb1_cutoff.py

**The record:** the ``gh2`` attempt whose argv is ``issue comment 218 --body-file
.cache/v0513/block-az.md``; it must be exactly one.

**Before:** its ``before`` event's ``charged_before``.

**Its own charge:** its ``after`` event's ``cpu_s``, ``download_bytes`` and ``disk_bound_bytes``.

**After:** the ``charged_before`` of the next ``before`` event in the journal (the meter runs one
unit at a time, so it is the total just after the record), checked against before plus the
record's own charge.

**The ledger:** the rows of ``caps-ledger.json`` for that attempt, shown as they are. Prints one
JSON line. Offline.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
LOG = ROOT / "docs" / "validation" / "v0.5.13" / "log.jsonl"
LEDGER = ROOT / "docs" / "validation" / "v0.5.13" / "caps-ledger.json"
ARGV_TAIL = ["issue", "comment", "218", "--body-file", ".cache/v0513/block-az.md"]


def main() -> int:
    events = [json.loads(x) for x in LOG.read_text(encoding="utf-8").splitlines() if x.strip()]
    befores = [(i, e) for i, e in enumerate(events) if e.get("event") == "before"]
    n = len(ARGV_TAIL)
    hits = [(i, e) for i, e in befores
            if e.get("unit") == "gh2" and e.get("argv", [])[-n:] == ARGV_TAIL]  # fmt: skip
    if len(hits) != 1:
        print(json.dumps({"ok": False, "why": f"{len(hits)} records of block AZ"}))
        return 3
    idx, rec = hits[0]
    aid = rec["attempt_id"]
    after = next((e for e in events if e.get("event") == "after" and e.get("attempt_id") == aid),
                 None)  # fmt: skip
    nxt = next((e for j, e in befores if j > idx), None)
    own = {
        k: (after or {}).get(k) for k in ("status", "cpu_s", "download_bytes", "disk_bound_bytes")
    }
    before_tot = rec["charged_before"]
    after_tot = (nxt or {}).get("charged_before")
    expect = {
        "cpu_s": round(before_tot["cpu_s"] + (own["cpu_s"] or 0), 3),
        "download_bytes": before_tot["download_bytes"] + (own["download_bytes"] or 0),
    }
    consistent = bool(after_tot) and (
        abs(after_tot["cpu_s"] - expect["cpu_s"]) < 0.01
        and after_tot["download_bytes"] == expect["download_bytes"]
    )
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    rows = [r for r in ledger.get("rows", []) if r.get("attempt") == aid]
    print(json.dumps({
        "record": {"attempt_id": aid, "utc": rec.get("utc"), "argv": rec.get("argv")},
        "before_the_record": before_tot,
        "the_record_own_charge": own,
        "just_after_the_record": after_tot,
        "next_attempt": {"attempt_id": (nxt or {}).get("attempt_id"),
                         "unit": (nxt or {}).get("unit"), "utc": (nxt or {}).get("utc")},
        "after_equals_before_plus_own": consistent,
        "ledger_rows": rows,
        "ok": consistent,
    }))  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
