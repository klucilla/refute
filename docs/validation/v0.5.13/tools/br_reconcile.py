"""A read-only recount of v0.5.13's journal against its caps ledger (block BR, item 3, #218):
verification, not a rerun. It runs no case, reads no curve and writes only its report.

    unit br-reconcile:  {python} -I -B docs/validation/v0.5.13/tools/br_reconcile.py

**The cursor** is this unit's own ``before`` entry: the run folder the meter gives it in
``REFUTE_RUN_OUT`` is ``br-reconcile__<the attempt's first 12 hex characters>``. Every journal
entry before it is recounted, by its physical line number, and the ledger on disk is the one the
meter wrote at the previous ``after``. The SHA-256 of the journal prefix, the ledger and the
exceptions file as read are recorded.

**The recount**, independently of the meter's code, by the ledger's own charging rule:
- for each ``before`` entry: its measured use when an ``after`` with complete telemetry closes
  it, otherwise the larger of its reservation and any measured use, the disk bound then being
  ``o_start`` plus the reserved disk;
- plus the conservative estimates of every ``exception-open`` line of ``exceptions.jsonl``.

**The checks** (Codex BR round 1 made them stricter):
- **events, in journal order:** one ``before`` per attempt; at most one terminal event (``after``
  or ``abandoned``) per attempt, after its ``before`` and of the same unit;
- **the totals:** the recount equals the ledger's ``charged`` and this unit's ``charged_before``,
  and stays within the ledger's caps;
- **the ledger:** one row per ``before`` entry, in order. Each row carries the entry's start,
  reservation and retry, and its status (``abandoned (reservation charged)``, ``unsettled``, or
  the ``after`` entry's values);
- **the retries:** each names an allowed class with its original attempt (kind ``class``) or a
  non-empty approval (kind ``approved``);
- **the exceptions:** unique IDs, and an explicit, finite, non-negative estimate of CPU,
  downloads and disk for each; the count and the telemetry summary equal the ledger's.

It also reports, without judging, the exceptions marked as recorded late and the last
reconciliation of the standing exception X2.

Exit 0 when every check holds, 1 when one fails (the report lists it), 2 on a usage error.
Exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PHASE = ROOT / "docs" / "validation" / "v0.5.13"
LOG = PHASE / "log.jsonl"
LEDGER = PHASE / "caps-ledger.json"
EXCEPTIONS = PHASE / "exceptions.jsonl"
UNIT_NAME = "br-reconcile"
RETRY_CLASSES = {"checker", "formatter", "infra"}
ROW_KEYS = ("status", "cpu_s", "download_bytes", "write_bytes", "disk_bound_bytes",
            "case_outputs", "telemetry_complete")  # fmt: skip
CAP_KEYS = (("cpu_s", "cpu_s"), ("download_bytes", "download_bytes"),
            ("disk_peak_bytes", "disk_bytes"))  # fmt: skip


def numbered(data: bytes) -> list[tuple[int, dict]]:
    """Every non-blank line with its physical (1-based) line number."""
    out = []
    for n, line in enumerate(data.decode("utf-8").split("\n"), start=1):
        if line.strip():
            out.append((n, json.loads(line)))
    return out


def cursor(entries: list[tuple[int, dict]], run_out: str | None) -> int | None:
    """The position in ``entries`` of this unit's own ``before`` entry."""
    if not run_out:
        return None
    m = re.fullmatch(re.escape(UNIT_NAME) + r"__([0-9a-f]{12})", Path(run_out).parent.name)
    if not m:
        return None
    hits = [
        k
        for k, (_, e) in enumerate(entries)
        if e.get("event") == "before"
        and e.get("unit") == UNIT_NAME
        and str(e.get("attempt_id", "")).startswith(m.group(1))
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


def event_problems(entries: list[tuple[int, dict]]) -> list[str]:
    """One ``before`` per attempt; at most one later terminal event of the same unit."""
    bad, seen, closed = [], {}, set()
    for n, e in entries:
        ev, aid = e.get("event"), e.get("attempt_id")
        if ev == "before":
            if aid in seen:
                bad.append(f"line {n}: a second before entry for attempt {aid}")
            seen[aid] = e.get("unit")
        elif ev in ("after", "abandoned"):
            if aid not in seen:
                bad.append(f"line {n}: a {ev} entry before (or without) its before entry")
            elif seen[aid] != e.get("unit"):
                bad.append(f"line {n}: the {ev} entry names another unit than its before")
            if aid in closed:
                bad.append(f"line {n}: a second terminal entry for attempt {aid}")
            closed.add(aid)
    return bad


def row_problems(entries: list[dict], ledger: dict) -> list[str]:
    afters = {e["attempt_id"]: e for e in entries if e["event"] == "after"}
    abandoned = {e["attempt_id"] for e in entries if e["event"] == "abandoned"}
    befores = [e for e in entries if e["event"] == "before"]
    rows = ledger.get("rows", [])
    bad = []
    if len(rows) != len(befores):
        bad.append(f"the ledger has {len(rows)} rows for {len(befores)} before entries")
    for b, r in zip(befores, rows, strict=False):
        aid = b["attempt_id"]
        if r.get("attempt") != aid or r.get("unit") != b["unit"]:
            bad.append(f"row order differs at attempt {aid}")
            break
        if (r.get("start"), r.get("reserve"), r.get("retry")) != (
            b.get("utc"),
            b.get("reserve"),
            b.get("retry"),
        ):
            bad.append(f"row start, reservation or retry differs for {aid}")
        a = afters.get(aid)
        if a is None:
            want = "abandoned (reservation charged)" if aid in abandoned else "unsettled"
            if r.get("status") != want:
                bad.append(f"row status of {aid} is not {want!r}")
        elif any(r.get(k) != a.get(k) for k in ROW_KEYS):
            bad.append(f"row values differ from the after entry of {aid}")
    return bad


def retry_problems(entries: list[dict]) -> list[str]:
    bad = []
    for e in entries:
        r = e.get("retry") if e.get("event") == "before" else None
        if not r:
            continue
        ok = isinstance(r, dict) and (
            (r.get("kind") == "class" and r.get("class") in RETRY_CLASSES and r.get("original"))
            or (r.get("kind") == "approved" and str(r.get("approval") or "").strip())
        )
        if not ok:
            bad.append(f"the retry of {e['attempt_id']} names no allowed class or approval")
    return bad


def exception_problems(exceptions: list[dict], ledger: dict) -> list[str]:
    opens = [x for x in exceptions if x.get("event") == "exception-open"]
    bad, ids = [], [x.get("id") for x in opens]
    if len(set(ids)) != len(ids) or any(not i for i in ids):
        bad.append("exception IDs are missing or not unique")
    for x in opens:
        est = x.get("estimate")
        vals = (
            [est.get(k) for k in ("cpu_s", "download_bytes", "disk_peak_bytes")]
            if isinstance(est, dict)
            else [None]
        )
        if any(not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0 for v in vals):
            bad.append(f"exception {x.get('id')} lacks an explicit, finite, non-negative estimate")
    if len(opens) != ledger.get("exceptions_outside_meter"):
        bad.append("the exception count differs from the ledger's")
    return bad


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def run() -> int:
    if len(sys.argv) != 1:
        sys.stderr.write(__doc__)
        return 2
    run_out = os.environ.get("REFUTE_RUN_OUT")
    log_bytes, ledger_bytes, exc_bytes = (p.read_bytes() for p in (LOG, LEDGER, EXCEPTIONS))
    all_entries = numbered(log_bytes)
    k = cursor(all_entries, run_out)
    if k is None or not run_out:
        print(json.dumps({"refused": "not this unit's metered launch (no cursor)"}))
        return 1
    line, own = all_entries[k]
    prefix_bytes = b"\n".join(log_bytes.split(b"\n")[: line - 1]) + b"\n"
    pairs = all_entries[:k]
    entries = [e for _, e in pairs]
    ledger = json.loads(ledger_bytes.decode("utf-8"))
    exceptions = [e for _, e in numbered(exc_bytes)]
    rc = recount(entries, exceptions)
    befores = {e["attempt_id"] for e in entries if e["event"] == "before"}
    afters = [e for e in entries if e["event"] == "after"]
    abandoned = [e for e in entries if e["event"] == "abandoned"]
    closed = {e["attempt_id"] for e in afters} | {e["attempt_id"] for e in abandoned}
    caps = ledger.get("caps", {})
    bad = event_problems(pairs)
    if rc["charged"] != ledger.get("charged"):
        bad.append("the recount differs from the ledger's charged totals")
    if rc["charged"] != own.get("charged_before"):
        bad.append("the recount differs from this unit's charged_before")
    within = all(rc["charged"][a] <= caps.get(c, -1) for a, c in CAP_KEYS)
    if not within or ledger.get("within_caps_so_far") is not True:
        bad.append("the charged totals are not within the caps")
    bad += row_problems(entries, ledger)
    bad += retry_problems(entries)
    bad += exception_problems(exceptions, ledger)
    complete = all(
        any(a["attempt_id"] == b and a.get("telemetry_complete") for a in afters) for b in befores
    )
    if complete != ledger.get("telemetry_complete"):
        bad.append("the telemetry summary differs from the ledger's")
    x2 = [x["id"] for x in exceptions if str(x.get("id", "")).startswith("X2-r")]
    report = {
        "schema": "refute-v0513-br-reconcile-2",
        "labels": ["exploratory", "verification, not a rerun", "method_status: not_validated"],
        "cursor": {"line": line, "attempt_id": own["attempt_id"], "utc": own.get("utc"),
                   "recounted": f"journal lines 1 to {line - 1}"},
        "inputs_sha256": {"journal_prefix": sha(prefix_bytes), "ledger": sha(ledger_bytes),
                          "exceptions": sha(exc_bytes)},
        "journal": {"entries": len(entries), "before": len(befores), "after": len(afters),
                    "abandoned": len(abandoned),
                    "abandoned_attempts": [e["attempt_id"] for e in abandoned],
                    "open_before_cursor": sorted(befores - closed)},
        "recount": rc,
        "ledger_charged": ledger.get("charged"),
        "charged_before_of_this_unit": own.get("charged_before"),
        "caps": caps,
        "within_caps": within,
        "retries": [{"attempt_id": e["attempt_id"], "unit": e["unit"], "retry": e["retry"]}
                    for e in entries if e["event"] == "before" and e.get("retry")],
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
    text = json.dumps(report, indent=1) + "\n"
    (Path(run_out) / "br-reconcile.json").write_text(text, encoding="utf-8", newline="\n")
    print(json.dumps({"closes": not bad, "problems": bad}))
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(run())
