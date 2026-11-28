"""Step 3 (#224), unit ``s3-census-rows``: the 11 route (d1) and Kepler census rows without a TIC,
identified line by line from the four census source tables (AP3, #218), and resolved against the
step 3 candidates. Used only for that.

Each table is read at the Drive path recorded in ``docs/validation/v0.5.10/cleanup/manifest.json``
and used only if its SHA-256 equals the recorded one; without a record it is not used:
``pscomppars-transiting.csv``, ``fpwg-rows.csv``, ``tic-by-kic.json``, ``koi-cumulative.csv``.

The rows, by the census's own rules (``docs/validation/v0.5.10/census_d1.py`` and
``census_kepler.py``, ``tic_of``):
- route (d1), planets not discovered by TESS: a ``pscomppars-transiting.csv`` row whose
  ``disc_facility`` does not contain "TESS" and whose ``tic_id`` gives no TIC;
- Kepler certified FPs: an ``fpwg-rows.csv`` row with a KOI (``K\\d{5}.\\d{2}`` in column 4),
  status "CERTIFIED FP" (column 6) and a numeric kepid (column 3), whose kepid has no TIC in
  ``tic-by-kic.json``.
Each row is written with its identifiers and every field of its source line. A position is taken
from the row itself if it has one; otherwise a route (d1) planet's position from the committed
PSCompPars snapshot (``calibration/v0.5/inputs/pscomppars.csv``, retrieved 2026-11-04) matched
by ``pl_name``. Then every step 3 candidate of ``step3/pools-r3.json`` with a position is tested:
within 60 arcsec of a row it is an overlap; a row with no position leaves every candidate
unresolved (fail closed). Output: ``census-rows.json``. Labels: exploratory, method_status:
not_validated.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
CLEANUP = "docs/validation/v0.5.10/cleanup/manifest.json"
POOLS = "docs/validation/v0.5.13/step3/pools-r3.json"
SNAPSHOT = "calibration/v0.5/inputs/pscomppars.csv"
TABLES = ("pscomppars-transiting.csv", "fpwg-rows.csv", "tic-by-kic.json", "koi-cumulative.csv")
KOI = re.compile(r"K\d{5}\.\d{2}")
MATCH_ARCSEC = 60.0


def tic_of(value) -> int | None:
    v = str(value or "").replace("TIC", "").strip()
    return int(v) if v.isdigit() else None


def num(x) -> float | None:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def sep(a, b) -> float:
    r1, d1, r2, d2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((d2 - d1) / 2) ** 2 + math.cos(d1) * math.cos(d2) * math.sin((r2 - r1) / 2) ** 2
    return math.degrees(2 * math.asin(min(1.0, math.sqrt(h)))) * 3600.0


def load_tables() -> tuple[dict, dict]:
    doc = json.loads((ROOT / CLEANUP).read_text(encoding="utf-8"))
    lists = [
        v
        for v in doc.values()
        if isinstance(v, list) and v and all(isinstance(x, dict) and "source" in x for x in v)
    ]
    rows = lists[0] if len(lists) == 1 else []
    report, data = {}, {}
    for name in TABLES:
        source = f".cache/v0510/census/{name}"
        hits = [r for r in rows if r.get("source") == source]
        entry = {"source": source, "record": CLEANUP}
        report[name] = entry
        if len(hits) != 1:
            entry.update(used=False, reason="no single record row")
            continue
        r = hits[0]
        recorded = {r.get("source_sha256"), r.get("destination_sha256")}
        entry.update(path=r.get("destination"), recorded_sha256=sorted(recorded))
        try:
            raw = Path(r["destination"]).read_bytes()
        except (OSError, KeyError) as exc:
            entry.update(used=False, reason=f"unreadable: {type(exc).__name__}")
            continue
        digest = hashlib.sha256(raw).hexdigest()
        entry.update(sha256=digest, bytes=len(raw))
        if len(recorded) != 1 or digest not in recorded:
            entry.update(used=False, reason="SHA-256 differs from the record")
            continue
        entry["used"] = True
        data[name] = raw.decode("utf-8")
    return report, data


def position_from(row: dict) -> list[float] | None:
    keys = {k.lower(): k for k in row}
    for ra_k, dec_k in (("ra", "dec"), ("ra_deg", "dec_deg"), ("ra (deg)", "dec (deg)")):
        if ra_k in keys and dec_k in keys:
            ra, dec = num(row[keys[ra_k]]), num(row[keys[dec_k]])
            if ra is not None and dec is not None:
                return [ra, dec]
    return None


def main() -> int:
    report, data = load_tables()
    out = {
        "schema": "refute-v0513-s3-census-rows-1",
        "mode": "exploratory",
        "method_status": "not_validated",
        "decision": "AP3 (#218)",
        "tables": report,
        "match_arcsec": MATCH_ARCSEC,
    }
    if len(data) != len(TABLES):
        out["resolved"] = False
        out["reason"] = "not every table is usable: the 11 rows stay unresolved (fail closed)"
        text = json.dumps(out, indent=1) + "\n"
        (Path(os.environ["REFUTE_RUN_OUT"]) / "census-rows.json").write_text(text, "utf-8")
        sys.stdout.write(json.dumps({"resolved": False, "tables": {
            k: v.get("used") for k, v in report.items()}}) + "\n")  # fmt: skip
        return 0

    snap = {}
    with (ROOT / SNAPSHOT).open(encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            snap.setdefault(r.get("pl_name"), position_from(r))

    d1 = []
    for r in csv.DictReader(io.StringIO(data["pscomppars-transiting.csv"])):
        if "TESS" in (r.get("disc_facility") or "") or tic_of(r.get("tic_id")) is not None:
            continue
        pos = position_from(r)
        source = "the row"
        if pos is None and snap.get(r.get("pl_name")):
            pos, source = snap[r.get("pl_name")], f"{SNAPSHOT} by pl_name"
        d1.append({"arm": "planets_not_tess", "id": r.get("pl_name"), "fields": r,
                   "position": pos, "position_source": source if pos else None})  # fmt: skip

    tic_by_kic = json.loads(data["tic-by-kic.json"])
    fp_lines = list(csv.reader(data["fpwg-rows.csv"].splitlines()))
    kep = []
    for r in fp_lines:
        if len(r) <= 5:
            continue
        koi = KOI.search(r[3])
        if not (koi and r[5] == "CERTIFIED FP" and r[2].isdigit()):
            continue
        if tic_by_kic.get(r[2]):
            continue
        kep.append({"arm": "certified_fp", "id": koi.group(0), "kepid": int(r[2]),
                    "fields": r, "position": None, "position_source": None})  # fmt: skip
    cum = {c.get("kepoi_name"): c for c in csv.DictReader(io.StringIO(data["koi-cumulative.csv"]))}
    for row in kep:
        c = cum.get(row["id"])
        row["cumulative"] = c
        pos = position_from(c) if c else None
        if pos:
            row["position"], row["position_source"] = pos, "koi-cumulative.csv"

    pools = json.loads((ROOT / POOLS).read_text(encoding="utf-8"))
    cands = [
        (s["tic"], s["pool"], s["position_deg"])
        for s in pools["stars"]
        if s.get("pool") and s.get("position_deg") and None not in s["position_deg"]
    ]
    rows = d1 + kep
    for row in rows:
        if row["position"] is None:
            row["overlap"] = "unresolved: no position"
            continue
        near = [
            {"tic": t, "pool": p, "arcsec": round(sep(row["position"], pos), 2)}
            for t, p, pos in cands
            if sep(row["position"], pos) <= MATCH_ARCSEC
        ]
        row["overlap"] = near
    out.update(
        resolved=all(r["position"] is not None for r in rows),
        counts={"d1_rows": len(d1), "kepler_rows": len(kep), "candidates_tested": len(cands)},
        rows=rows,
        candidates_within=sorted(
            {n["tic"] for r in rows if isinstance(r["overlap"], list) for n in r["overlap"]}
        ),  # fmt: skip
    )
    text = json.dumps(out, indent=1) + "\n"
    (Path(os.environ["REFUTE_RUN_OUT"]) / "census-rows.json").write_text(
        text, encoding="utf-8", newline="\n"
    )
    brief = {
        "tables": {k: v.get("used") for k, v in report.items()},
        "counts": out["counts"],
        "rows": [
            {
                "id": r["id"],
                "position": r["position"],
                "source": r["position_source"],
                "overlap": r["overlap"],
            }
            for r in rows
        ],  # fmt: skip
        "resolved": out["resolved"],
    }
    sys.stdout.write(json.dumps(brief, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
