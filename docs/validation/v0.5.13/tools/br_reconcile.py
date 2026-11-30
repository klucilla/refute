"""A read-only recount of v0.5.13's journal against its caps ledger (block BR, item 3, #218):
verification, not a rerun. It runs no case, reads no curve and writes only its report.

    unit br-reconcile:  {python} -I -B docs/validation/v0.5.13/tools/br_reconcile.py

**The cursor** is this unit's own ``before`` entry (found by the run folder the meter gives it in
``REFUTE_RUN_OUT``): every journal entry before it is recounted, and the ledger on disk is the
one the meter wrote at the previous ``after``.

**The recount**, independently of the meter's code, by the ledger's own charging rule:
- for each ``before`` entry: its measured use when an ``after`` with complete telemetry closes
  it, otherwise the larger of its reservation and any measured use, the disk bound then being
  ``o_start`` plus the reserved disk;
- plus the conservative estimates of every ``exception-open`` line of ``exceptions.jsonl``.

**The checks:** the recounted totals equal the ledger's ``charged`` and this unit's
``charged_before``; the ledger has one row per ``before`` entry, in order, and each settled row
carries its ``after`` entry's values; every ``after`` and ``abandoned`` entry has a ``before``;
every ``before`` with a retry names its class or an approval. It also reports, without judging,
what the criterion needs a person to read: the open (unsettled) entries, the exceptions marked
as recorded late, and the last reconciliation of the standing exception X2.

Exit 0 when every check holds, 1 when one fails (the report lists it), 2 on a usage error.
Exploratory, method_status: not_validated.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PHASE = ROOT / "docs" / "validation" / "v0.5.13"
LOG = PHASE / "log.jsonl"
LEDGER = PHASE / "caps-ledger.json"
EXCEPTIONS = PHASE / "exceptions.jsonl"
UNIT_NAME = "br-reconcile"
ROW_KEYS = ("status", "cpu_s", "download_bytes", "write_bytes", "disk_bound_bytes",
            "case_outputs", "telemetry_complete")  # fmt: skip


def read_jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def cursor(entries: list[dict], run_out: str | None) -> int | None:
    """The index of this unit's own ``before`` entry, by its run folder's attempt prefix."""
    if not run_out:
        return None
    folder = Path(run_out).parent.name
    if not folder.startswith(UNIT_NAME + "__"):
        return None
    prefix = folder.split("__", 1)[1]
    hits = [
        i
        for i, e in enumerate(entries)
        if e.get("event") == "before"
        and e.get("unit") == UNIT_NAME
        and e.get("attempt_id", "").startswith(prefix)
    ]
    return hits[0] if len(hits) == 1 else None


def recount(entries: list[dict], exceptions: list[dict]) -> dict:
    afters = {e["attempt_id"]: e for e in entries if e["event"] == "after"}
    cpu, down, peak = 0.0, 0, 0
    measured_cpu, reserved_extra = 0.0, 0.0
    for b in (e for e in entries if e["event"] == "before"):
        a = afters.get(b["attempt_id"])
        res = b["reserve"]
        if a is not None and a.get("telemetry_complete"):
            cpu += a["cpu_s"]
            measured_cpu += a["cpu_s"]
            down += a.get("download_bytes", 0)
            peak = max(peak, a["disk_bound_bytes"])
        else:
            c = max(res["cpu_s"], (a or {}).get("cpu_s", 0.0))
            cpu += c
            reserved_extra += c
            down += max(res.get("download_bytes", 0), (a or {}).get("download_bytes", 0))
            peak = max(peak, b["o_start"] + res["disk_bytes"])
    exc_cpu, exc_down = 0.0, 0
    for x in exceptions:
        if x.get("event") == "exception-open":
            est = x.get("estimate", {})
            cpu += float(est.get("cpu_s", 0.0))
            exc_cpu += float(est.get("cpu_s", 0.0))
            down += int(est.get("download_bytes", 0))
            exc_down += int(est.get("download_bytes", 0))
            peak = max(peak, int(est.get("disk_peak_bytes", 0)))
    return {
        "charged": {"cpu_s": round(cpu, 3), "download_bytes": int(down),
                    "disk_peak_bytes": int(peak)},
        "parts": {"settled_measured_cpu_s": round(measured_cpu, 3),
                  "unsettled_charged_cpu_s": round(reserved_extra, 3),
                  "exceptions_cpu_s": round(exc_cpu, 3), "exceptions_download_bytes": exc_down},
    }  # fmt: skip


def row_problems(entries: list[dict], ledger: dict) -> list[str]:
    afters = {e["attempt_id"]: e for e in entries if e["event"] == "after"}
    befores = [e for e in entries if e["event"] == "before"]
    rows = ledger.get("rows", [])
    bad = []
    if len(rows) != len(befores):
        bad.append(f"the ledger has {len(rows)} rows for {len(befores)} before entries")
    for b, r in zip(befores, rows, strict=False):
        if r.get("attempt") != b["attempt_id"] or r.get("unit") != b["unit"]:
            bad.append(f"row order differs at attempt {b['attempt_id']}")
            break
        a = afters.get(b["attempt_id"])
        if a is not None and any(r.get(k) != a.get(k) for k in ROW_KEYS):
            bad.append(f"row values differ from the after entry of {b['attempt_id']}")
    return bad


def run() -> int:
    if len(sys.argv) != 1:
        sys.stderr.write(__doc__)
        return 2
    all_entries = read_jsonl(LOG)
    i = cursor(all_entries, os.environ.get("REFUTE_RUN_OUT"))
    if i is None:
        print(json.dumps({"refused": "not this unit's metered launch (no cursor)"}))
        return 1
    own = all_entries[i]
    entries = all_entries[:i]
    ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
    exceptions = read_jsonl(EXCEPTIONS)
    rc = recount(entries, exceptions)
    befores = {e["attempt_id"] for e in entries if e["event"] == "before"}
    afters = [e for e in entries if e["event"] == "after"]
    abandoned = [e for e in entries if e["event"] == "abandoned"]
    closed = {e["attempt_id"] for e in afters} | {e["attempt_id"] for e in abandoned}
    retries = [e for e in entries if e["event"] == "before" and e.get("retry")]
    bad = []
    if rc["charged"] != ledger.get("charged"):
        bad.append("the recount differs from the ledger's charged totals")
    if rc["charged"] != own.get("charged_before"):
        bad.append("the recount differs from this unit's charged_before")
    bad += row_problems(entries, ledger)
    orphans = sorted(closed - befores)
    if orphans:
        bad.append(f"{len(orphans)} after or abandoned entries have no before entry")
    for e in retries:
        r = e["retry"]
        if not (isinstance(r, dict) and (r.get("kind") or r.get("class") or r.get("approval"))):
            bad.append(f"the retry of {e['attempt_id']} names neither a class nor an approval")
    caps = ledger.get("caps", {})
    x2 = [x["id"] for x in exceptions if str(x.get("id", "")).startswith("X2-r")]
    report = {
        "schema": "refute-v0513-br-reconcile-1",
        "labels": ["exploratory", "verification, not a rerun", "method_status: not_validated"],
        "cursor": {"line": i + 1, "attempt_id": own["attempt_id"], "utc": own.get("utc")},
        "journal": {"lines": i, "before": len(befores), "after": len(afters),
                    "abandoned": len(abandoned),
                    "open_before_cursor": sorted(befores - closed)},
        "recount": rc,
        "ledger_charged": ledger.get("charged"),
        "charged_before_of_this_unit": own.get("charged_before"),
        "caps": caps,
        "within_caps": all(rc["charged"][k] <= caps.get(c, 0) for k, c in
                           (("cpu_s", "cpu_s"), ("download_bytes", "download_bytes"),
                            ("disk_peak_bytes", "disk_bytes"))),
        "retries": [{"attempt_id": e["attempt_id"], "unit": e["unit"], "retry": e["retry"]}
                    for e in retries],
        "exceptions": {
            "open_lines": sum(1 for x in exceptions if x.get("event") == "exception-open"),
            "marked_recorded_late": [x["id"] for x in exceptions
                                     if "recorded late" in str(x.get("reason", "")).lower()],
            "x2_reconciliations": x2,
            "last_x2_reconciliation": x2[-1] if x2 else None,
        },
        "telemetry_complete_in_ledger": ledger.get("telemetry_complete"),
        "problems": bad,
        "closes": not bad,
    }  # fmt: skip
    out = Path(os.environ["REFUTE_RUN_OUT"])
    text = json.dumps(report, indent=1) + "\n"
    (out / "br-reconcile.json").write_text(text, encoding="utf-8", newline="\n")
    print(json.dumps({"closes": not bad, "problems": bad}))
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(run())
