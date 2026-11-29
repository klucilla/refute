"""AV1 (#218): the exploratory check of rule 2 of specification correction 3, revision 2, before its
blind review. Labels: exploratory, post hoc, method_status: not_validated. It replaces and reruns
no recorded result, and it decides nothing. No parameter (K, the cap, any threshold) changes
because of its result.

    av1_check.py run    # writes av1-check.json and av1-check-cases.json

**The question** (logged in the unit before it runs): with rules 1 and 2 implemented outside
``src/`` from the text of revision 2 (``av1_rules.py``), how many of 3,000 U nulls does F1 reject,
and how many of 300 U red controls, in four cell types: AR(1) RMS 1e-3 at tau 1 h and at 6 h,
aligned blocks and anchored blocks (RMS 1e-3), with how many ``not_assessed``, and what are the
median ``sigma_r`` of the current ``src/`` F1 and of rule 2?

**The cases:** Part S's construction (``s3_synth``: the M1 white recipe of U from
``default_rng([seed, 222])``, the red noise from ``default_rng([seed, 224, 1])``, Part S's block
labels and red-control depth ``5 sqrt(1/W_odd + 1/W_even + Var_red)``), family U only. A red
control is the red arm of one background seed; no white arm is built.

**The seeds:** null ``227,000,000 + 10,000 c + i`` (i < 3,000), red control
``227,005,000 + 10,000 c + j`` (j < 300), c = 0..3 in the order of ``CELLS``. Before any F1 call
the run refuses unless the range 227,000,000 to 227,035,299 is disjoint from every seed range of
``s3_synth.PRIOR``, from manifest S's ranges, from Part S's (224,000,000 to 224,095,299), from
AU3's (226,000,000 to 226,002,999) and from the range reserved to S2 (225,000,000 to
225,095,299). Each chunk builds its inputs and refuses, before its first F1 call, if an input's
SHA-256 equals a 64-hex value of those records, one of manifest S's 36,000 input hashes or one of
AU3's 6,000.

**Per case:** seed, input SHA-256; the current ``src/`` F1's state, ``sigma_r``, ``s2`` and
``oe_box``; rule 2's (``av1_rules.f1``) state, reason when ``not_assessed``, ``sigma_r``, ``s2``,
``oe_box``, ``baseline_points_capped``, ``red_r0``, ``red_shift_mean`` and ``red_bins``.
**Per cell:** for the nulls and the red controls, rejections and ``not_assessed`` of each F1, the
Wilson intervals (z = 1.959963984540054), the median (10th, 90th percentiles) of both
``sigma_r``; Part S's limits for reference (null at most 19 of 3,000, red control at least 281 of
300, both with 0 ``not_assessed``) and whether rule 2 is inside them. Workers:
``s3_synth.workers()``. Offline.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "docs" / "validation" / "v0.5.13" / "tools"))
import av1_rules as rules  # noqa: E402
import s3_synth as s3  # noqa: E402

mc = s3.mc
BASE = 227_000_000
STRIDE = 10_000
PAIR_OFFSET = 5_000
N_NULL = 3_000
N_RED = 300
CHUNK = 250
CELLS = [
    {"id": "U-ar1-0.001-1h", "family": "U", "kind": "ar1", "rms": 1e-3, "tau_h": 1},
    {"id": "U-ar1-0.001-6h", "family": "U", "kind": "ar1", "rms": 1e-3, "tau_h": 6},
    {"id": "U-blocks-aligned-0.001", "family": "U", "kind": "aligned", "rms": 1e-3},
    {"id": "U-blocks-anchored-0.001", "family": "U", "kind": "anchored", "rms": 1e-3},
]
RESERVED = {
    "part_s": [224_000_000, 224_095_299],
    "s2_reserved": [225_000_000, 225_095_299],
    "au3": [226_000_000, 226_002_999],
}
MANIFEST_S = "docs/validation/v0.5.13/manifests/s3-manifest-s.json"
AU3_CASES = "docs/validation/v0.5.13/step3/au3-diagnostic-cases.json"
CODE = [
    "docs/validation/v0.5.13/tools/av1_check.py",
    "docs/validation/v0.5.13/tools/av1_rules.py",
    *s3.CODE,
]
SPEC_R2 = "docs/plans/v0.5.13-spec-correction-3-r2.md"
_CATALOGUE: set[str] | None = None


def seed(c: int, role: str, i: int) -> int:
    return BASE + STRIDE * c + (PAIR_OFFSET if role == "red" else 0) + i


def seed_range() -> tuple[int, int]:
    return BASE, seed(len(CELLS) - 1, "red", N_RED - 1)


def overlapping(lo: int, hi: int, ranges: list[list[int]]) -> list[list[int]]:
    return [r for r in ranges if not (r[1] < lo or r[0] > hi)]


def catalogue() -> tuple[set[str], list[list[int]]]:
    hexes, ranges = s3.prior_values()
    man_s = json.loads((ROOT / MANIFEST_S).read_text(encoding="utf-8"))
    hexes |= {h for c in man_s["cells"] for r in c["roles"].values() for h in r["input_sha256"]}
    ranges += [r["seeds"] for c in man_s["cells"] for r in c["roles"].values()]
    hexes |= set(s3.HEX64.findall((ROOT / AU3_CASES).read_text(encoding="utf-8")))
    return hexes, ranges + list(RESERVED.values())


def build(g, cell, labels, depths, role, sd):
    bg = s3.background(g, cell, labels, sd)
    return bg if role == "null" else s3.arm(g, bg, depths, "red")


def chunk_job(args) -> dict:
    global _CATALOGUE
    from refute.packs.tess.screen_d5 import f1_box  # noqa: PLC0415

    c, role, start = args
    if _CATALOGUE is None:
        _CATALOGUE = catalogue()[0]
    cell = CELLS[c]
    g = mc.geometry()
    labels = s3.labels_for(g, cell["kind"])
    depths = s3.control_depths(g, cell, labels)
    n = N_NULL if role == "null" else N_RED
    cases = []
    for i in range(start, min(start + CHUNK, n)):
        sd = seed(c, role, i)
        t, f, s = build(g, cell, labels, depths, role, sd)
        h = mc.input_sha256(t, f, s)
        if h in _CATALOGUE:
            return {"refused": f"input hash of seed {sd} is in the catalogue (no F1 call)"}
        cases.append((sd, h, t, f, s))
    rows = []
    for sd, h, t, f, s in cases:
        cur = f1_box(t, f, s, mc.P, mc.T0, mc.T)
        new = rules.f1(t, f, s, mc.P, mc.T0, mc.T)
        cm, nm = cur.get("metrics") or {}, new.get("metrics") or {}
        rows.append({
            "seed": sd, "input_sha256": h,
            "cur_state": cur["state"], "cur_sigma_r": cm.get("sigma_r"),
            "cur_s2": cm.get("s2"), "cur_oe_box": cm.get("oe_box"),
            "state": new["state"],
            "reason": new["reason"] if new["state"] == "not_assessed" else None,
            "detail": new.get("detail"),
            "sigma_r": nm.get("sigma_r"), "s2": nm.get("s2"), "oe_box": nm.get("oe_box"),
            "baseline_points_capped": nm.get("baseline_points_capped"),
            "red_r0": nm.get("red_r0"), "red_shift_mean": nm.get("red_shift_mean"),
            "red_bins": nm.get("red_bins"),
        })  # fmt: skip
    return {"c": c, "role": role, "start": start, "rows": rows, "depths": depths}


def quantiles(values) -> dict:
    v = np.array([x for x in values if x is not None], dtype=float)
    if v.size == 0:
        return {"n": 0}
    return {"n": int(v.size), "p10": float(np.percentile(v, 10)),
            "median": float(np.median(v)), "p90": float(np.percentile(v, 90))}  # fmt: skip


def role_summary(rows: list[dict]) -> dict:
    n = len(rows)
    fail = sum(r["state"] == "fail" for r in rows)
    na = sum(r["state"] == "not_assessed" for r in rows)
    cur_fail = sum(r["cur_state"] == "fail" for r in rows)
    cur_na = sum(r["cur_state"] == "not_assessed" for r in rows)
    assessed = [r for r in rows if r["state"] != "not_assessed" and r["cur_sigma_r"] is not None]
    rel = [abs(max(0.0, r["red_r0"]) - r["cur_sigma_r"] ** 2) / max(r["cur_sigma_r"] ** 2, 1e-300)
           for r in assessed if r["cur_sigma_r"] > 0]  # fmt: skip
    return {
        "n": n,
        "rule2": {"fail": fail, "not_assessed": na, "wilson_95": s3.wilson(fail, n),
                  "sigma_r": quantiles(r["sigma_r"] for r in rows),
                  "s2": quantiles(r["s2"] for r in rows)},
        "current_src": {"fail": cur_fail, "not_assessed": cur_na,
                        "wilson_95": s3.wilson(cur_fail, n),
                        "sigma_r": quantiles(r["cur_sigma_r"] for r in rows)},
        "shift_mean_above_r0": sum(r["red_shift_mean"] is not None
                                   and r["red_shift_mean"] > r["red_r0"] for r in rows),
        "current_pass_rule2_fail": sum(r["cur_state"] == "pass" and r["state"] == "fail"
                                       for r in rows),
        "baseline_points_capped_total": sum(r["baseline_points_capped"] or 0 for r in rows),
        "oracle_grid0_vs_src_sigma_r2_max_rel": max(rel) if rel else None,
        "oracle_s2_vs_src_max_rel": max((abs(r["s2"] - r["cur_s2"]) / r["cur_s2"]
                                         for r in assessed), default=None),
    }  # fmt: skip


def run() -> int:
    lo, hi = seed_range()
    hexes, ranges = catalogue()
    overlap = overlapping(lo, hi, ranges)
    if overlap:
        print(json.dumps({"refused": "the seed range overlaps", "overlap": overlap}))
        return 3
    jobs = [(c, role, start) for c in range(len(CELLS))
            for role, n in (("null", N_NULL), ("red", N_RED))
            for start in range(0, n, CHUNK)]  # fmt: skip
    n_workers = s3.workers()
    with ProcessPoolExecutor(max_workers=n_workers) as pool:
        got = list(pool.map(chunk_job, jobs))
    refused = [g for g in got if "refused" in g]
    if refused:
        print(json.dumps({"refused": refused[:5]}))
        return 3
    by = {cell["id"]: {"null": [], "red": []} for cell in CELLS}
    depths = {}
    for g in got:
        by[CELLS[g["c"]]["id"]][g["role"]].extend(g["rows"])
        depths[CELLS[g["c"]]["id"]] = g["depths"]
    mine = [r["input_sha256"] for cell in by.values() for rows in cell.values() for r in rows]
    dup = len(mine) - len(set(mine))
    if dup:
        print(json.dumps({"refused": "duplicate inputs", "dup": dup}))
        return 3
    cells = []
    for cell in CELLS:
        rows = by[cell["id"]]
        null, red = role_summary(rows["null"]), role_summary(rows["red"])
        within = (null["rule2"]["fail"] <= s3.NULL_MAX_FAIL and null["rule2"]["not_assessed"] == 0
                  and red["rule2"]["fail"] >= s3.RED_MIN_FAIL
                  and red["rule2"]["not_assessed"] == 0)  # fmt: skip
        cells.append({"cell": cell, "red_depth": depths[cell["id"]]["red"], "null": null,
                      "red": red, "rule2_within_limits": within})  # fmt: skip
    cols = ["seed", "input_sha256", "cur_state", "cur_sigma_r", "cur_s2", "cur_oe_box", "state",
            "reason", "detail", "sigma_r", "s2", "oe_box", "baseline_points_capped", "red_r0",
            "red_shift_mean", "red_bins"]  # fmt: skip
    cases_doc = {
        "schema": "refute-v0513-av1-check-cases-1",
        "labels": ["exploratory", "post hoc", "method_status: not_validated"],
        "columns": cols,
        "cells": {cid: {role: [[r[k] for k in cols] for r in rs] for role, rs in roles.items()}
                  for cid, roles in by.items()},
    }  # fmt: skip
    out = Path(os.environ["REFUTE_RUN_OUT"])
    cases_text = json.dumps(cases_doc, separators=(",", ":")) + "\n"
    (out / "av1-check-cases.json").write_text(cases_text, encoding="utf-8", newline="\n")
    g = mc.geometry()
    doc = {
        "schema": "refute-v0513-av1-check-1",
        "labels": ["exploratory", "post hoc", "method_status: not_validated"],
        "decision": "AV1 (#218): the exploratory check of rule 2, before the blind review",
        "replaces": "nothing: no recorded result is replaced or rerun; it decides nothing",
        "question": "U null rejections of 3,000 and red-control rejections of 300, not_assessed, "
        "and the median sigma_r of the current src/ F1 and of rule 2 (rules 1 and 2 outside "
        "src/), in AR(1) 1e-3 at 1 h and 6 h, aligned blocks and anchored blocks (RMS 1e-3)",
        "spec": {"file": SPEC_R2, "sha256": s3.sha_file(SPEC_R2)},
        "code_sha256": {rel: s3.sha_file(rel) for rel in CODE},
        "numpy": np.__version__,
        "geometry": {"cadences": int(g["t"].size), "P": mc.P, "T0": mc.T0, "T": mc.T},
        "seeds": {
            "null": f"{BASE} + {STRIDE} c + i, i < {N_NULL}",
            "red_control": f"{BASE + PAIR_OFFSET} + {STRIDE} c + j, j < {N_RED}",
            "range": [lo, hi],
            "white_stream": "default_rng([seed, 222])",
            "red_stream": "default_rng([seed, 224, 1])",
        },
        "identity_check": {
            "seed_ranges_checked": len(ranges),
            "reserved": RESERVED,
            "overlapping": overlap,
            "catalogue_hashes": len(hexes),
            "collisions": 0,
            "duplicates_within": dup,
        },  # fmt: skip
        "limits_reference": "Part S's frozen rule, for reference only: null at most 19 of 3,000 "
        "and red control at least 281 of 300, each with 0 not_assessed",
        "cells": cells,
        "all_cells_within_limits": all(c["rule2_within_limits"] for c in cells),
        "cases_file_sha256": hashlib.sha256(cases_text.encode("utf-8")).hexdigest(),
        "workers": n_workers,
    }
    (out / "av1-check.json").write_text(
        json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n"
    )
    print(json.dumps({c["cell"]["id"]: {"null": c["null"]["rule2"]["fail"],
                      "null_na": c["null"]["rule2"]["not_assessed"],
                      "red": c["red"]["rule2"]["fail"],
                      "red_na": c["red"]["rule2"]["not_assessed"],
                      "within": c["rule2_within_limits"]} for c in cells}))  # fmt: skip
    return 0


def main() -> int:
    if len(sys.argv) == 2 and sys.argv[1] == "run":
        return run()
    sys.stderr.write(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
