"""v0.5.18 D1 sizing (the charter, sections 4 and 9; OPEN-V0518, items 3 and 4; AMEND-V0518-1,
item 3): the replicate count, the R6-dt subset and the cost projection, frozen before NR-R5.

    size18.py freeze <out.json>   # reads the committed timing record and the run log; no science

Labels: exploratory, method_status: not_validated. This reads records only (the timing self-test's
CPU seconds, the run log's job-object CPU and v0.5.17's committed ideal tallies); it draws nothing,
reads no data and emits no case value.

**The replicate count** (the D1 record, section 3): the smallest n >= 107 at which the joint exact
binomial power reaches 0.80, the joint power being the product over the four binding cells of
P(the one-sided Clopper-Pearson lower bound at alpha = 0.05/6 is >= 0.95), each at the cell's
reference rate: the ideal F1's joint-pass tally in v0.5.17's ``verify.json`` at G = 100 (white,
6h, 6h-S1, 6h-S2 for W, R6, R6-S1, R6-S2). Labelled "power if correction 5 behaved as the ideal".

**The projection** (the D1 record, section 7): per cell, one star occurrence costs its timed mean
plus two standard errors; the job-object factor phi is timing-1's job CPU over the CPU its jobs and
parent measured; the geometry cache is charged once per worker and pool star. Reported work
(R6-dt's subset and reference) is trimmed first; the binding part is never trimmed.
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

from scipy import stats

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))
import runlog18  # noqa: E402
import seeds18 as sd  # noqa: E402

LABELS = ["exploratory", "method_status: not_validated"]
VERIFY_17 = "docs/validation/v0.5.17/results/verify.json"
TIMING = "docs/validation/v0.5.18/d1/timing-1.json"
CELL_OF_17 = {"W": "white", "R6": "6h", "R6-S1": "6h-S1", "R6-S2": "6h-S2"}
ALPHA = 0.05 / 6  # OPEN-V0518, item 3
TARGET_P = 0.95
POWER_MIN = 0.80
N_MIN = 107
N_MAX = sd.MAX_REPLICATES
OCCURRENCES = 200  # 2 classes x 100 star occurrences per replicate
SLOTS = 20
POOL = 400
WORKERS_BINDING = 20  # outside business hours (OPEN-V0518, item 4)
CAP_S = runlog18.PHASE_CAP_S
SHARE = 0.80  # the charter, section 9: above 80 %, trim reported work or stop
RESERVE = 0.10  # of the projected total, added before the comparison
DT_REPLICATES = 20  # R6-dt: the first R6 replicates (their curves and injections), at most
DT_REFERENCE_K = 50  # reference realizations per reference star (pool stars 0..19), at most
NRR5_STARS, NRR5_CASES = 40, 100  # 50 slots x 2 arms per star
NRR5_WALL_MAX_S = 1500.0  # 25 minutes, below the launcher's 30-minute timeout


def x_min(n: int, alpha: float = ALPHA) -> int:
    """The fewest joint passes out of n whose one-sided CP lower bound is >= 0.95."""
    for x in range(n, -1, -1):
        lo = 0.0 if x == 0 else float(stats.beta.ppf(alpha, x, n - x + 1))
        if lo < TARGET_P:
            return x + 1
    return 0


def power(n: int, p: float) -> float:
    x = x_min(n)
    return 1.0 if x == 0 else float(stats.binom.sf(x - 1, n, p))


def reference_rates() -> tuple[dict, str]:
    raw = (ROOT / VERIFY_17).read_bytes()
    rows = json.loads(raw)["rows"]
    rates = {}
    for cell, name in CELL_OF_17.items():
        (r,) = [r for r in rows if r["G"] == 100 and r["cell"] == name]
        rates[cell] = {"passes": r["tally"]["ideal_all"], "reps": r["reps"]}
        rates[cell]["rate"] = r["tally"]["ideal_all"] / r["reps"]
    return rates, hashlib.sha256(raw).hexdigest()


def replicate_count(rates: dict) -> dict:
    for n in range(N_MIN, N_MAX + 1):
        per = {c: power(n, v["rate"]) for c, v in rates.items()}
        joint = math.prod(per.values())
        if joint >= POWER_MIN:
            return {"n": n, "x_min": x_min(n), "power_per_cell": per, "power_joint": joint}
    return {"n": None}


def _upper(st: dict) -> float:
    """Mean plus two standard errors of a timed quantity."""
    return st["mean"] + 2.0 * st["sd"] / math.sqrt(max(st["n"], 1))


def projection(timing: dict, job_cpu_s: float, n: int, used_s: float) -> dict:
    measured = (
        sum(c["occurrence"]["sum"] + c["geometry"]["sum"] for c in timing["by_cell"].values())
        + timing["dt"]["occurrence"]["sum"]
        + timing["dt_reference"]["sum"]
        + timing["parent_cpu_s"]
    )
    phi = max(1.0, job_cpu_s / measured)
    geo_star = max(c["geometry"]["mean"] for c in timing["by_cell"].values())
    geometry = WORKERS_BINDING * POOL * geo_star
    binding = {
        c: phi * n * OCCURRENCES * _upper(v["occurrence"]) for c, v in timing["by_cell"].items()
    }
    binding_s = sum(binding.values()) + phi * geometry
    dt_occ = phi * OCCURRENCES * _upper(timing["dt"]["occurrence"])
    ref_unit = phi * SLOTS * _upper(timing["dt_reference"])  # one realization, every slot
    per_call = timing["dt"]["oracle"]["sum"] / max(timing["dt"]["oracle_calls"], 1)
    case_s = _upper(timing["dt_reference"]) + per_call  # stage A's AM2 + F1, stage B's call
    nrr5_s = phi * NRR5_STARS * NRR5_CASES * case_s
    nrr5_wall = math.ceil(NRR5_STARS / WORKERS_BINDING) * NRR5_CASES * case_s
    budget = SHARE * CAP_S - used_s - nrr5_s  # the charter's 80 % applies to the total spend
    n_dt, k_ref = DT_REPLICATES, DT_REFERENCE_K

    def total(nd: int, kr: int) -> float:
        return (1.0 + RESERVE) * (binding_s + nd * dt_occ + sd.DT_REFERENCE_STARS * kr * ref_unit)

    while total(n_dt, k_ref) > budget and (n_dt > 0 or k_ref > 0):
        if k_ref > 0:
            k_ref = max(0, k_ref - 10)
        else:
            n_dt -= 1
    fits = total(n_dt, k_ref) <= budget
    return {
        "phi": phi,
        "measured_cpu_s": measured,
        "timing_job_cpu_s": job_cpu_s,
        "geometry_cpu_s": geometry,
        "binding_cpu_s_by_cell": binding,
        "binding_cpu_s": binding_s,
        "dt_cpu_s_per_replicate": dt_occ,
        "dt_reference_cpu_s_per_realization": ref_unit,
        "dt_replicates": n_dt,
        "dt_reference_k": k_ref,
        "dt_delivered_shift_run": k_ref >= 2,  # fewer than two reference draws: unrun
        "nrr5_cpu_s": nrr5_s,
        "nrr5_wall_s": nrr5_wall,
        "nrr5_fits_one_batch": nrr5_wall <= NRR5_WALL_MAX_S,
        "used_cpu_s_before": used_s,
        "budget_cpu_s": budget,
        "projected_total_cpu_s": total(n_dt, k_ref),
        "fits": fits,
        "binding_above_cap": (1.0 + RESERVE) * binding_s + used_s + nrr5_s > CAP_S,
    }


def freeze() -> dict:
    rates, verify_sha = reference_rates()
    size = replicate_count(rates)
    timing_raw = (ROOT / TIMING).read_bytes()
    timing = json.loads(timing_raw)
    log = runlog18.entries()
    before, after = runlog18.succeeded(log, "timing-1")
    if after is None:
        raise SystemExit("refused: timing-1 has no single successful launch")
    # only the committed timing output whose SHA-256 matches the 20-worker launch's receipt
    if after.get("outputs", {}).get(TIMING) != hashlib.sha256(timing_raw).hexdigest():
        raise SystemExit("refused: the timing output differs from its launch receipt")
    if before.get("workers") != WORKERS_BINDING or timing.get("workers") != WORKERS_BINDING:
        raise SystemExit("refused: timing-1 did not run with 20 workers")
    if runlog18._git("show", f"HEAD:{TIMING}") != timing_raw:
        raise SystemExit("refused: the timing output is not the committed blob at HEAD")
    used, unknown = runlog18.cpu_used(log)
    if unknown:
        raise SystemExit(f"refused: {unknown}")
    proj = projection(timing, float(after["job_cpu_s"]), size["n"], used) if size["n"] else None
    return {
        "schema": "refute-v0518-frozen-1",
        "labels": LABELS,
        "alpha_per_bound": ALPHA,
        "target_lower_bound": TARGET_P,
        "binding_cells": list(sd.CELLS),
        "reference": {
            "source": VERIFY_17,
            "sha256": verify_sha,
            "rates": rates,
            "label": "power if correction 5 behaved as the ideal (v0.5.17, G = 100, a = 1.5); "
            "AMEND-V0518-1 records the forecast that R6 + S2 may do worse",
        },
        "replicates": size,
        "replicate_seeds": "v0518-measure/rep/<cell>/<r>, r = 0..n-1",
        "dt": {
            "subset": "the R6 cell's replicates 0..dt_replicates-1, mode am2",
            "reference_stars": sd.DT_REFERENCE_STARS,
        },
        "timing_sha256": hashlib.sha256(timing_raw).hexdigest(),
        "projection": proj,
    }


def main() -> int:
    if len(sys.argv) != 3 or sys.argv[1] != "freeze":
        print(__doc__)
        return 2
    out = Path(sys.argv[2])
    if out.exists():
        raise SystemExit(f"refused: {out} exists")
    doc = freeze()
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("x", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(doc, indent=1, allow_nan=False) + "\n")
    p = doc["projection"] or {}
    print(
        json.dumps(
            {
                "n": doc["replicates"]["n"],
                "power_joint": doc["replicates"].get("power_joint"),
                "projected_cpu_h": (p.get("projected_total_cpu_s") or 0) / 3600,
                "fits": p.get("fits"),
                "nrr5_wall_s": p.get("nrr5_wall_s"),
            }
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
