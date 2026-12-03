"""CONSULT-224 diagnostic recount (DECIDE-224, item 3; #218, comment 7366993321).

    diag224.py selftest          # synthetic fixture only; reads no record
    diag224.py run <out.json>    # once, after the plan commit

Labels: exploratory, method_status: not_validated, post hoc, NR-R5 (reported only), diagnostic
(Process diet 2, item 4: a new diagnostic, not a rerun). It yields quantities no recorded run
yielded, re-scores nothing and replaces no recorded result. The question, quantities, cases and
confirmation rule are in ``plan.md`` beside this file, committed before the run.

**What ``run`` reads, and nothing else:**
- ``docs/validation/v0.5.18/nrr5/run-0005-manifest.json`` (integrity: path, bytes, SHA-256);
- the 80 per-star records ``nrr5-stars/star-NN-<TIC>.a.json`` and ``.b.json`` under
  ``docs/validation/v0.5.18/nrr5/runs-0005/``, each checked against that manifest before parsing;
- ``docs/validation/v0.5.13/manifests/s3-manifest-r.json``: only each star's ``tic`` and ``class``
  (identifiers, to give each star its activity class);
- ``docs/validation/v0.5.18/nrr5/nrr5-recount.json``: only ``report`` and
  ``inputs_sha256`` (to reconcile totals and manifest R's SHA-256; never to score).
Standard library only; it imports none of ``nrr5``, ``f1c5`` or Panel R's harness.
"""

from __future__ import annotations

import hashlib
import json
import math
import statistics
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]

LABELS = [
    "exploratory",
    "method_status: not_validated",
    "post hoc",
    "NR-R5 (reported only)",
    "diagnostic (Process diet 2, item 4; not a rerun)",
]
RUN_MANIFEST = "docs/validation/v0.5.18/nrr5/run-0005-manifest.json"
RECORDS = "docs/validation/v0.5.18/nrr5/runs-0005"
MANIFEST_R = "docs/validation/v0.5.13/manifests/s3-manifest-r.json"
RECOUNT = "docs/validation/v0.5.18/nrr5/nrr5-recount.json"
SLOTS = 50
ARMS = ("null", "red")
CLASSES = ("quiet", "active")
HARNESS = "a depth outside (0, 0.20]"
FORBIDDEN_MODULES = ("nrr5", "f1c5", "s3_panel", "s3_screen", "m227_sc3_probe_v2")

# The consult's printed claims (docs/plans/consult-224/answer.md, section 1), fixed before the run.
CLAIMS = {
    "R1": {
        "median_oe5": {"printed": "0.635", "decimals": 3},
        "frac_above_2_percent": {"printed": "5.5", "decimals": 1},
        "frac_above_3_percent": {"printed": "0.40", "decimals": 2},
    },
    "R2": {
        "total_fails": 27,
        "top4_sum": 19,
        "top4": [[400515645, 6], [464646604, 5], [348054109, 4], [230086768, 4]],
        "zero_fail_stars": 11,
        "star_400515645_fail_oe5_range": [10.0, 40.0],
        "star_400515645_median_oe5": {"printed": "0.17", "decimals": 2},
    },
    "R3": {
        "active_lost_per_arm": 24,
        "active_harness_per_arm": 21,
        "quiet_lost_per_arm": 4,
        "quiet_harness_per_arm": 2,
        "harness_stars_per_class": 1,
        "harness_rows_not_evaluable_in_a": True,
    },
}


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _finite(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def _rounds_to(value: float | None, printed: str, decimals: int) -> bool:
    """True iff ``value`` rounded half-even to ``decimals`` prints exactly as ``printed``."""
    return value is not None and f"{round(value, decimals):.{decimals}f}" == printed


def _rows_by_slot(rows: list[dict], arm: str) -> dict[int, dict]:
    return {r["slot"]: r for r in rows if r.get("arm") == arm}


def _assessed(row: dict | None) -> bool:
    return row is not None and row.get("state") in ("pass", "fail")


def reading_1(stars: list[dict]) -> dict:
    """Quiet class, null arm, correction 5 (``.b.json`` rows): OE5's median and upper tails."""
    oe5, assessed, planned, nonfinite = [], 0, 0, 0
    for s in stars:
        if s["class"] != "quiet":
            continue
        by = _rows_by_slot(s["b_rows"], "null")
        for k in range(SLOTS):
            planned += 1
            r = by.get(k)
            if not _assessed(r):
                continue
            assessed += 1
            if _finite(r.get("oe5")):
                oe5.append(float(r["oe5"]))
            else:
                nonfinite += 1
    n = len(oe5)
    a2 = sum(1 for x in oe5 if x > 2.0)
    a3 = sum(1 for x in oe5 if x > 3.0)
    med = statistics.median(oe5) if oe5 else None
    out = {
        "population": "quiet stars, null arm, correction 5 rows (.b.json)",
        "planned": planned,
        "assessed": assessed,
        "assessed_with_finite_oe5": n,
        "assessed_without_finite_oe5": nonfinite,
        "negative_oe5": sum(1 for x in oe5 if x < 0.0),
        "median_oe5": med,
        "above_2": a2,
        "above_3": a3,
        "frac_above_2_percent": {
            "primary_assessed_finite": 100.0 * a2 / n if n else None,
            "secondary_planned": 100.0 * a2 / planned if planned else None,
        },
        "frac_above_3_percent": {
            "primary_assessed_finite": 100.0 * a3 / n if n else None,
            "secondary_planned": 100.0 * a3 / planned if planned else None,
        },
        "half_normal_reference": {
            "median": statistics.NormalDist().inv_cdf(0.75),
            "above_2_percent": 100.0 * math.erfc(2.0 / math.sqrt(2.0)),
            "above_3_percent": 100.0 * math.erfc(3.0 / math.sqrt(2.0)),
        },
    }
    c = CLAIMS["R1"]
    checks = {
        "median_oe5": _rounds_to(med, **c["median_oe5"]),
        "frac_above_2_percent": _rounds_to(
            out["frac_above_2_percent"]["primary_assessed_finite"], **c["frac_above_2_percent"]
        ),
        "frac_above_3_percent": _rounds_to(
            out["frac_above_3_percent"]["primary_assessed_finite"], **c["frac_above_3_percent"]
        ),
    }
    info = {
        "frac_above_2_percent_secondary": _rounds_to(
            out["frac_above_2_percent"]["secondary_planned"], **c["frac_above_2_percent"]
        ),
        "frac_above_3_percent_secondary": _rounds_to(
            out["frac_above_3_percent"]["secondary_planned"], **c["frac_above_3_percent"]
        ),
    }
    out["claims"] = c
    out["checks"] = checks
    out["secondary_denominator_reproduces"] = info
    out["confirmed"] = all(checks.values())
    return out


def per_star_null(stars: list[dict], cls: str) -> list[dict]:
    """Per star of a class, null arm, correction 5: fails, assessed, lost, and OE5 summaries."""
    rows = []
    for s in stars:
        if s["class"] != cls:
            continue
        by = _rows_by_slot(s["b_rows"], "null")
        got = [by.get(k) for k in range(SLOTS)]
        fails = [r for r in got if r is not None and r.get("state") == "fail"]
        ass = [r for r in got if _assessed(r)]
        ass_oe5 = [float(r["oe5"]) for r in ass if _finite(r.get("oe5"))]
        fail_oe5 = [float(r["oe5"]) for r in fails if _finite(r.get("oe5"))]
        rows.append(
            {
                "star": s["star"],
                "tic": s["tic"],
                "fails": len(fails),
                "assessed": len(ass),
                "lost": SLOTS - len(ass),
                "median_oe5_assessed": statistics.median(ass_oe5) if ass_oe5 else None,
                "fail_oe5_min": min(fail_oe5) if fail_oe5 else None,
                "fail_oe5_max": max(fail_oe5) if fail_oe5 else None,
            }
        )
    return rows


def reading_2(stars: list[dict]) -> dict:
    """Active class, null arm, correction 5: concentration of the rejections by star."""
    per = per_star_null(stars, "active")
    ranked = sorted(per, key=lambda r: (-r["fails"], r["tic"]))
    top4 = [[r["tic"], r["fails"]] for r in ranked[:4]]
    total = sum(r["fails"] for r in per)
    zero = sum(1 for r in per if r["fails"] == 0)
    star = next((r for r in per if r["tic"] == 400515645), None)
    c = CLAIMS["R2"]
    lo, hi = c["star_400515645_fail_oe5_range"]
    checks = {
        "total_fails": total == c["total_fails"],
        "top4_sum": sum(f for _, f in top4) == c["top4_sum"],
        "top4": top4 == c["top4"],
        "zero_fail_stars": zero == c["zero_fail_stars"],
        "star_400515645_fail_oe5_range": star is not None
        and star["fail_oe5_min"] is not None
        and lo <= star["fail_oe5_min"]
        and star["fail_oe5_max"] <= hi,
        "star_400515645_median_oe5": star is not None
        and _rounds_to(star["median_oe5_assessed"], **c["star_400515645_median_oe5"]),
    }
    return {
        "population": "active stars, null arm, correction 5 rows (.b.json)",
        "stars": len(per),
        "total_fails": total,
        "stars_with_fails": sum(1 for r in per if r["fails"] > 0),
        "zero_fail_stars": zero,
        "top4_rule": "fails descending, then TIC ascending",
        "top4": top4,
        "top4_sum": sum(f for _, f in top4),
        "per_star": ranked,
        "quiet_per_star_context": sorted(
            per_star_null(stars, "quiet"), key=lambda r: (-r["fails"], r["tic"])
        ),
        "claims": c,
        "checks": checks,
        "confirmed": all(checks.values()),
    }


def lost_table(stars: list[dict]) -> dict:
    """Per class, arm and version: rows not assessed (a missing row included) by star and reason.
    Correction 5's reason is ``lost_reason``; the baseline's is Stage A's ``reason``."""
    out = {}
    for cls in CLASSES:
        out[cls] = {}
        for arm in ARMS:
            out[cls][arm] = {}
            for version, key, reason_key in (
                ("correction_5", "b_rows", "lost_reason"),
                ("baseline_f1_774ce6e8", "a_rows", "reason"),
            ):
                by_star, totals = [], {}
                for s in stars:
                    if s["class"] != cls:
                        continue
                    by = _rows_by_slot(s[key], arm)
                    reasons = {}
                    for k in range(SLOTS):
                        r = by.get(k)
                        if _assessed(r):
                            continue
                        why = "missing row" if r is None else (r.get(reason_key) or "unknown")
                        reasons[why] = reasons.get(why, 0) + 1
                    for why, n in reasons.items():
                        totals[why] = totals.get(why, 0) + n
                    if reasons:
                        by_star.append(
                            {
                                "star": s["star"],
                                "tic": s["tic"],
                                "reasons": dict(sorted(reasons.items())),
                            }
                        )
                out[cls][arm][version] = {
                    "lost": sum(totals.values()),
                    "by_reason": dict(sorted(totals.items())),
                    "by_star": by_star,
                }
    return out


def reading_3(stars: list[dict]) -> dict:
    """``not_assessed`` cases by star and reason, both classes and arms, both versions; harness
    losses checked against Stage A's ``evaluable``."""
    table = lost_table(stars)
    harness_not_evaluable = True
    harness_rows = 0
    for s in stars:
        a_by = {(r["slot"], r.get("arm")): r for r in s["a_rows"]}
        for r in s["b_rows"]:
            if r.get("lost_reason") == HARNESS:
                harness_rows += 1
                a = a_by.get((r["slot"], r.get("arm")))
                if a is None or a.get("evaluable") is not False:
                    harness_not_evaluable = False
    c = CLAIMS["R3"]

    def c5(cls, arm):
        return table[cls][arm]["correction_5"]

    def harness_stars(cls, arm):
        return {e["tic"] for e in c5(cls, arm)["by_star"] if e["reasons"].get(HARNESS, 0) > 0}

    checks = {
        "active_lost_per_arm": all(
            c5("active", a)["lost"] == c["active_lost_per_arm"] for a in ARMS
        ),
        "active_harness_per_arm": all(
            c5("active", a)["by_reason"].get(HARNESS, 0) == c["active_harness_per_arm"]
            for a in ARMS
        ),
        "quiet_lost_per_arm": all(c5("quiet", a)["lost"] == c["quiet_lost_per_arm"] for a in ARMS),
        "quiet_harness_per_arm": all(
            c5("quiet", a)["by_reason"].get(HARNESS, 0) == c["quiet_harness_per_arm"] for a in ARMS
        ),
        "harness_stars_per_class": all(
            len(harness_stars(cls, a)) == c["harness_stars_per_class"]
            for cls in CLASSES
            for a in ARMS
        ),
        "harness_rows_not_evaluable_in_a": harness_rows > 0
        and harness_not_evaluable == c["harness_rows_not_evaluable_in_a"],
    }
    return {
        "table": table,
        "harness_rows_correction_5": harness_rows,
        "harness_stars": {cls: {a: sorted(harness_stars(cls, a)) for a in ARMS} for cls in CLASSES},
        "claims": c,
        "checks": checks,
        "confirmed": all(checks.values()),
    }


def reconcile(stars: list[dict], report: dict) -> dict:
    """Totals per class, arm and version against ``nrr5-recount.json``'s report (rejected, lost,
    lost_by_reason). A mismatch is reported, never corrected."""
    table = lost_table(stars)
    diffs = []
    for cls in CLASSES:
        for arm in ARMS:
            for version, key in (("correction_5", "b_rows"), ("baseline_f1_774ce6e8", "a_rows")):
                rej = sum(
                    1
                    for s in stars
                    if s["class"] == cls
                    for k, r in _rows_by_slot(s[key], arm).items()
                    if k < SLOTS and r.get("state") == "fail"
                )
                want = report[cls][arm][version]
                got_lost = table[cls][arm][version]
                if rej != want["rejected"]:
                    diffs.append(f"{cls} {arm} {version}: rejected {rej} vs {want['rejected']}")
                if got_lost["lost"] != want["lost"]:
                    diffs.append(
                        f"{cls} {arm} {version}: lost {got_lost['lost']} vs {want['lost']}"
                    )
                if got_lost["by_reason"] != want["lost_by_reason"]:
                    diffs.append(f"{cls} {arm} {version}: lost_by_reason differs")
    return {"matches_nrr5_recount": not diffs, "differences": diffs}


def analyse(stars: list[dict], report: dict | None) -> dict:
    doc = {
        "reading_1_quiet_null_oe5_tails": reading_1(stars),
        "reading_2_active_null_rejections_by_star": reading_2(stars),
        "reading_3_not_assessed_by_star_and_reason": reading_3(stars),
    }
    if report is not None:
        doc["reconciliation"] = reconcile(stars, report)
    doc["all_three_confirmed"] = all(
        doc[k]["confirmed"]
        for k in (
            "reading_1_quiet_null_oe5_tails",
            "reading_2_active_null_rejections_by_star",
            "reading_3_not_assessed_by_star_and_reason",
        )
    )
    return doc


def load(root: Path) -> tuple[list[dict], dict, list[str]]:
    """The 80 records, each checked against the run manifest before parsing, with the class from
    manifest R; returns (stars, provenance, problems)."""
    problems = []
    rm_raw = (root / RUN_MANIFEST).read_bytes()
    rm = json.loads(rm_raw.decode("utf-8"))
    listed = {f["path"]: f for f in rm.get("files", [])}
    mr_raw = (root / MANIFEST_R).read_bytes()
    mr = json.loads(mr_raw.decode("utf-8"))
    ids = [(i, int(s["tic"]), str(s["class"])) for i, s in enumerate(mr["stars"])]
    stars, read = [], {}
    for i, tic, cls in ids:
        star = {"star": i, "tic": tic, "class": cls}
        for part, key in (("a", "a_rows"), ("b", "b_rows")):
            rel = f"nrr5-stars/star-{i:02d}-{tic}.{part}.json"
            p = root / RECORDS / rel
            f = listed.get(rel)
            raw = p.read_bytes() if p.is_file() else None
            if f is None or raw is None or len(raw) != f["bytes"] or _sha(raw) != f["sha256"]:
                problems.append(f"{rel}: missing, unlisted or differs from the run manifest")
                star[key] = []
                continue
            read[rel] = _sha(raw)
            star[key] = json.loads(raw.decode("utf-8"))["rows"]
        stars.append(star)
    prov = {
        "run_manifest_sha256": _sha(rm_raw),
        "manifest_r_sha256": _sha(mr_raw),
        "records_read": len(read),
        "records_sha256": read,
        "classes": {c: sum(1 for _, _, k in ids if k == c) for c in CLASSES},
    }
    return stars, prov, problems


def _git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=ROOT, capture_output=True, check=True, text=True
    ).stdout.strip()


def run(out: Path) -> int:
    if out.exists():
        raise SystemExit(f"refused: {out} exists")
    head = _git("rev-parse", "HEAD")
    dirty = _git("status", "--porcelain", "--", str(HERE.relative_to(ROOT)))
    script_sha = _sha(Path(__file__).read_bytes())
    stars, prov, problems = load(ROOT)
    recount_raw = (ROOT / RECOUNT).read_bytes()
    recount = json.loads(recount_raw.decode("utf-8"))
    if recount.get("inputs_sha256", {}).get(MANIFEST_R) != prov["manifest_r_sha256"]:
        problems.append("manifest R's SHA-256 differs from the one nrr5-recount.json recorded")
    doc = {
        "schema": "refute-consult224-diagnostic-1",
        "labels": LABELS,
        "decision": "DECIDE-224, item 3 (#218, comment 7366993321)",
        "plan": "docs/validation/consult-224/diagnostic/plan.md",
        "head_at_run": head,
        "diagnostic_folder_clean_at_run": dirty == "",
        "script_sha256": script_sha,
        "recount_sha256": _sha(recount_raw),
        "provenance": prov,
        "problems": problems,
    }
    if problems:
        doc["stopped"] = "an input is missing or does not match; no quantity computed"
    else:
        doc |= analyse(stars, recount["report"])
    doc["modules_loaded"] = {m: m in sys.modules for m in FORBIDDEN_MODULES}
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("x", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(doc, indent=1, allow_nan=False) + "\n")
    print(
        json.dumps(
            {
                "stopped": doc.get("stopped"),
                "problems": len(problems),
                "all_three_confirmed": doc.get("all_three_confirmed"),
                "reconciles": doc.get("reconciliation", {}).get("matches_nrr5_recount"),
            }
        )
    )
    return 3 if doc.get("stopped") else 0


def _fixture() -> tuple[list[dict], dict]:
    """A synthetic panel: 2 quiet and 2 active stars, with a harness-lost row (no ``oe5`` key), an
    F1 ``not_assessed`` row (``oe5`` null) and a missing row; plus a matching report."""

    def star(i, tic, cls, fails, harness=(), f1_lost=(), missing=(), fail_oe5=12.0):
        a_rows, b_rows = [], []
        for k in range(SLOTS):
            for arm in ARMS:
                ev = k not in harness
                a_state = "pass" if ev else "not_assessed"
                a_rows.append(
                    {
                        "slot": k,
                        "arm": arm,
                        "state": a_state,
                        "reason": "OE_box 1.0 vs 3.0" if ev else HARNESS,
                        "oe_box": 1.0 if ev else None,
                        "evaluable": ev,
                    }
                )
                if k in missing and arm == "null":
                    continue
                if not ev:
                    b_rows.append(
                        {
                            "slot": k,
                            "arm": arm,
                            "state": "not_assessed",
                            "reason": HARNESS,
                            "lost_reason": HARNESS,
                        }
                    )
                elif k in f1_lost:
                    b_rows.append(
                        {
                            "slot": k,
                            "arm": arm,
                            "state": "not_assessed",
                            "reason": "detrend fallback",
                            "lost_reason": "detrend fallback",
                            "oe5": None,
                        }
                    )
                else:
                    is_fail = arm == "red" or k < fails
                    b_rows.append(
                        {
                            "slot": k,
                            "arm": arm,
                            "state": "fail" if is_fail else "pass",
                            "reason": "x",
                            "lost_reason": None,
                            "oe5": (fail_oe5 if arm == "null" else 5.0)
                            if is_fail
                            else 0.5 + k / 100,
                        }
                    )
        return {"star": i, "tic": tic, "class": cls, "a_rows": a_rows, "b_rows": b_rows}

    stars = [
        star(0, 11, "quiet", 1, harness=(3,), f1_lost=(4,)),
        star(1, 12, "quiet", 0, missing=(7,)),
        star(2, 400515645, "active", 2, harness=(5, 6)),
        star(3, 22, "active", 0),
    ]
    return stars, {}


def selftest() -> int:
    stars, _ = _fixture()
    doc = analyse(stars, None)
    r1 = doc["reading_1_quiet_null_oe5_tails"]
    assert r1["planned"] == 100, r1["planned"]
    # star 0: slot 3 harness, slot 4 F1-lost; star 1: slot 7 missing -> 97 assessed
    assert r1["assessed"] == 97, r1["assessed"]
    assert r1["assessed_with_finite_oe5"] == 97
    assert r1["above_3"] == 1 and r1["above_2"] == 1, (r1["above_2"], r1["above_3"])
    r2 = doc["reading_2_active_null_rejections_by_star"]
    assert r2["total_fails"] == 2 and r2["zero_fail_stars"] == 1, r2
    assert r2["top4"][0] == [400515645, 2], r2["top4"]
    s = next(x for x in r2["per_star"] if x["tic"] == 400515645)
    assert s["lost"] == 2 and s["fail_oe5_min"] == 12.0 and s["fail_oe5_max"] == 12.0, s
    r3 = doc["reading_3_not_assessed_by_star_and_reason"]
    q = r3["table"]["quiet"]["null"]["correction_5"]
    assert q["lost"] == 3, q
    assert q["by_reason"] == {HARNESS: 1, "detrend fallback": 1, "missing row": 1}, q
    assert r3["table"]["quiet"]["red"]["correction_5"]["lost"] == 2
    assert r3["table"]["active"]["null"]["baseline_f1_774ce6e8"]["by_reason"] == {HARNESS: 2}
    assert r3["harness_stars"] == {
        "quiet": {"null": [11], "red": [11]},
        "active": {"null": [400515645], "red": [400515645]},
    }
    assert r3["checks"]["harness_rows_not_evaluable_in_a"] is True
    assert r3["checks"]["harness_stars_per_class"] is True
    assert _rounds_to(0.6349, "0.635", 3) and not _rounds_to(0.6344, "0.635", 3)
    assert not _rounds_to(None, "0.635", 3)
    assert doc["all_three_confirmed"] is False  # the fixture does not reproduce the consult
    print(
        json.dumps(
            {"selftest": "ok", "modules_loaded": [m for m in FORBIDDEN_MODULES if m in sys.modules]}
        )
    )
    return 0


def main() -> int:
    if len(sys.argv) == 2 and sys.argv[1] == "selftest":
        return selftest()
    if len(sys.argv) == 3 and sys.argv[1] == "run":
        return run(Path(sys.argv[2]))
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
