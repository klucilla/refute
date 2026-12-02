"""Planning arithmetic for the v0.5.18 charter draft (block CW, #218). Not a scientific execution.

Labels: ``exploratory``, ``method_status: not_validated``. It reads no curve and no data; it
evaluates closed-form binomial and Gaussian expressions under stated assumptions, to size the
synthetic measurement of F1 correction 5 against v0.5.17's proposed gates (G = 100, m = 20,
N = 2,000, c_N = 17, D = 2.00, c_R = 61, c_L = 199; ``docs/plans/v0.5.17-gates-spec.md``, §5).

Assumptions (planning only; D1 of the phase replaces every one of them):
- rows are independent, or correlated through a design effect ``DEFF`` applied as N / DEFF;
- F1's contrast is Gaussian; ``b = sigma_F1 / sigma_true`` is the ratio of the standard deviation
  F1 uses to the true one; with Z standard normal in true-sigma units, a row rejects iff |Z| > 3 b
  under the null and |Z + 2.00 / a| > 3 b under R-a red;
- ``a = sigma_real / sigma_ref``; the red injection is 2.00 sigma_ref, so 2.00 / a in true sigma;
- no losses (the coverage gate is sized separately from a loss rate; its region value is for
  independent rows);
- the cost overhead ``OVERHEAD`` (correction 5 and the baseline F1 on each case) is a guess that
  D1's timing self-test replaces; reported cells are taken at 5,000 rows per arm;
- cost per case from the recorded meters in ``docs/plans/v0.5.14-charter-prep/cost-basis-r2.json``:
  ``s3-synth2-run`` 6,226.391 CPU-s for 36,000 synthetic cases (no detrend; the count from
  ``docs/plans/v0.5.13-spec-correction-4-blind-review/result/answer.md``, item 11) and
  ``s3-panel-run`` 988.719 CPU-s for one panel pass of 2,000 detrended cases.

    projection.py [--out PATH]    # prints JSON; with --out, also writes it
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

N, C_N, C_R, C_L, D, T = 2000, 17, 61, 199, 2.00, 3.0
EPS = 0.05 / 6
DEFF = (1.0, 1.10, 1.40)  # none; v0.5.17 base 6 h N1; S1 N1 (the spec, section 4)
A_GRID = (1.0, 1.25, 1.5, 1.75, 2.0)
CPU_NO_DETREND = 6226.391 / 36000
CPU_DETRENDED = 988.719 / 2000


def phi(x: float) -> float:
    return 0.5 * math.erfc(-x / math.sqrt(2.0))


def binom_cdf(k: int, n: int, p: float) -> float:
    """P(X <= k), X ~ Bin(n, p), by summing log-space terms."""
    if k < 0:
        return 0.0
    if k >= n or p <= 0.0:
        return 1.0
    if p >= 1.0:
        return 0.0
    lp, lq = math.log(p), math.log1p(-p)
    s = 0.0
    for i in range(k + 1):
        s += math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * lp
                      + (n - i) * lq)  # fmt: skip
    return min(1.0, s)


def null_rate(b: float) -> float:
    return 2.0 * phi(-T * b)


def red_rate(b: float, a: float) -> float:
    s = D / a
    return phi(-T * b + s) + phi(-T * b - s)


def n_eff(deff: float) -> int:
    return max(1, round(N / deff))


def null_pass(p: float, deff: float = 1.0) -> float:
    n = n_eff(deff)
    return binom_cdf(round(C_N * n / N), n, p)


def red_pass(p: float, deff: float = 1.0) -> float:
    n = n_eff(deff)
    return 1.0 - binom_cdf(math.ceil(C_R * n / N) - 1, n, p)


def bisect(f, lo: float, hi: float, it: int = 80) -> float:
    """Root of a monotone f on [lo, hi] (f(lo) and f(hi) of opposite signs)."""
    flo = f(lo)
    for _ in range(it):
        mid = 0.5 * (lo + hi)
        if (f(mid) > 0) == (flo > 0):
            lo, flo = mid, f(mid)
        else:
            hi = mid
    return 0.5 * (lo + hi)


def cp_upper(x: int, n: int, alpha: float) -> float:
    return 1.0 if x >= n else bisect(lambda p: binom_cdf(x, n, p) - alpha, 1e-12, 1 - 1e-12)


def cp_lower(x: int, n: int, alpha: float) -> float:
    return 0.0 if x <= 0 else bisect(lambda p: 1 - binom_cdf(x - 1, n, p) - alpha, 1e-12, 1 - 1e-12)


def rows_needed(p_true: float, p_star: float, upper: bool, alpha: float) -> int | None:
    """Smallest n (grid of 1,000) at which the expected count's one-sided CP bound is inside."""
    for n in range(1000, 400001, 1000):
        x = round(p_true * n)
        if upper and cp_upper(x, n, alpha) < p_star:
            return n
        if not upper and cp_lower(x, n, alpha) > p_star:
            return n
    return None


TARGETS = (("1-eps", 1 - EPS), ("0.95", 0.95))
ALPHA = 0.05 / 9
DEFF_REGION = 1.10
ROWS_GRID = (10000, 15000, 20000, 25000, 30000, 40000, 60000)
B_GRID = (0.96, 0.98, 1.0, 1.01, 1.02)
OVERHEAD = 2.0  # correction 5 plus the baseline F1 on each case, against the recorded F1 cost


def int_search(ok, lo: int, hi: int) -> int:
    """Smallest x in [lo, hi] with ok(x) true (ok monotone, false then true); hi + 1 if none."""
    if not ok(hi):
        return hi + 1
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


def power_null(n: int, p_star_n: float, p: float) -> float:
    """P(one-sided CP upper bound < p_star_n), X ~ Bin(n, p)."""
    top = int(p_star_n * n) + 1
    first_bad = int_search(lambda x: cp_upper(x, n, ALPHA) >= p_star_n, 0, top)
    return binom_cdf(first_bad - 1, n, p)


def power_red(n: int, p_star_r: float, p: float) -> float:
    """P(one-sided CP lower bound > p_star_r), X ~ Bin(n, p)."""
    lo = int(p_star_r * n)
    x_min = int_search(lambda x: cp_lower(x, n, ALPHA) > p_star_r, lo, n)
    return 1.0 - binom_cdf(x_min - 1, n, p)


def power_table(reg: dict) -> dict:
    table: dict = {"alpha": ALPHA, "deff": DEFF_REGION, "a": 1.5, "rows": {}}
    chosen = None
    for rows in ROWS_GRID:
        n = round(rows / DEFF_REGION)
        per_b = {}
        for b in B_GRID:
            pn = power_null(n, reg["p_N_star"], null_rate(b))
            pr = power_red(n, reg["p_R_star"], red_rate(b, 1.5))
            per_b[f"b_{b}"] = {"null": pn, "red": pr, "joint_3_cells": (pn * pr) ** 3}
        table["rows"][str(rows)] = per_b
        if chosen is None and per_b["b_1.0"]["joint_3_cells"] >= 0.80:
            chosen = rows
    table["rows_for_joint_0.80_at_b_1"] = chosen
    return table


VERIFY = Path(__file__).resolve().parents[2] / "validation/v0.5.17/results/verify.json"
PANEL_ALPHA = 0.05 / 12
PANEL_GRID = (107, 150, 200, 300, 500, 750, 1000, 1500, 2000)
CASES_PER_PANEL = 2 * 2 * N  # two classes, null and red arms at a = 1.5
CASES_A1_ARM = 2 * N  # the red arm at a = 1, needed only if the R1 bound binds
BINDING_CELLS = ("white", "6h", "6h-S1", "6h-S2")  # v0.5.17's certified cells
CURVE_CELLS = 3  # W, R6, R6 + S1


def power_lower(n: int, p: float, floor: float) -> float:
    """P(one-sided CP lower bound >= floor) for X ~ Bin(n, p)."""
    x_min = int_search(lambda x: cp_lower(x, n, PANEL_ALPHA) >= floor, 0, n)
    return 1.0 - binom_cdf(x_min - 1, n, p)


def power_upper(n: int, p: float, ceiling: float) -> float:
    """P(one-sided CP upper bound <= ceiling) for X ~ Bin(n, p)."""
    first_bad = int_search(lambda x: cp_upper(x, n, PANEL_ALPHA) > ceiling, 0, n)
    return binom_cdf(first_bad - 1, n, p)


def panel_sizing() -> dict:
    rows = json.loads(VERIFY.read_text(encoding="utf-8"))["rows"]
    cells = {r["cell"]: r for r in rows if r["G"] == 100 and r["cell"] in BINDING_CELLS}
    out: dict = {
        "alpha": PANEL_ALPHA,
        "source": "docs/validation/v0.5.17/results/verify.json, rows G = 100 (planning rates)",
        "zero_failure_floor": math.ceil(math.log(PANEL_ALPHA) / math.log(0.95)),
        "rates": {
            c: {"ideal_all": r["ideal_all"], "n1_null": r["n1_null"]} for c, r in cells.items()
        },
        "power": {},
    }
    chosen = {}
    for n in PANEL_GRID:
        per = {}
        for c, r in cells.items():
            pj = power_lower(n, r["ideal_all"], 0.95)
            pn = power_upper(n, r["n1_null"], 0.05)
            per[c] = {"joint": pj, "n1": pn}
        both = math.prod(v["joint"] * v["n1"] for v in per.values())
        only_joint = math.prod(v["joint"] for v in per.values())
        out["power"][str(n)] = {"cells": per, "all_bounds": both, "joint_only": only_joint}
        for key, val in (("all_bounds", both), ("joint_only", only_joint)):
            if key not in chosen and val >= 0.80:
                chosen[key] = n
    out["replicates_for_0.80"] = chosen
    per_case = CPU_NO_DETREND * OVERHEAD / 3600
    rep = CASES_PER_PANEL * per_case
    out["cpu_h_per_replicate_upper_planning"] = {
        "null_and_red_a_1.5": rep,
        "plus_red_a_1": (CASES_PER_PANEL + CASES_A1_ARM) * per_case,
        "basis": "one curve per case at the recorded 0.173 CPU-s, overhead 2; shared star curves "
        "may cost far less (D1 times it)",
    }
    # S2, N1 and R1 re-score the same curves; W, R6 and R6 + S1 each need their own curves.
    out["cpu_h_total_upper_planning"] = {
        k: CURVE_CELLS * n * rep for k, n in chosen.items()
    }  # fmt: skip
    return out


def cost(rows: int | None) -> dict:
    out = {
        "cpu_s_per_case_no_detrend": CPU_NO_DETREND,
        "cpu_s_per_case_detrended": CPU_DETRENDED,
        "overhead_factor": OVERHEAD,
        "rows_per_arm": rows,
    }
    if rows is None:
        return out
    binding = (2 * 2 * rows * CPU_NO_DETREND + 2 * rows * CPU_DETRENDED) * OVERHEAD
    # the a = 1 red arm in the three cells, and the per-star-scale cell's two arms (no detrend)
    reported = (5000 * (2 * CPU_NO_DETREND + CPU_DETRENDED) + 2 * 5000 * CPU_NO_DETREND) * OVERHEAD
    nr_r5 = 2 * 2 * 2000 * CPU_DETRENDED * OVERHEAD
    out.update({
        "binding_cpu_h": binding / 3600,
        "reported_cpu_h_5000_rows": reported / 3600,
        "nr_r5_cpu_h": nr_r5 / 3600,
        "total_cpu_h": (binding + reported + nr_r5) / 3600,
    })  # fmt: skip
    return out


def p_star(gate, deff: float, target: float, lo: float, hi: float) -> float:
    return bisect(lambda p: gate(p, deff) - target, lo, hi)


def b_null(target: float, deff: float = 1.0) -> float:
    return bisect(lambda b: null_pass(null_rate(b), deff) - target, 0.5, 1.5)


def b_red(a: float, target: float, deff: float = 1.0) -> float:
    return bisect(lambda b: red_pass(red_rate(b, a), deff) - target, 0.3, 2.5)


def main() -> int:
    out: dict = {
        "labels": ["exploratory", "method_status: not_validated"],
        "gates": {"N": N, "c_N": C_N, "c_R": C_R, "c_L": C_L, "D": D, "eps": EPS},
    }
    # 1. Rates that pass one class's gate with probability 1 - eps, and 0.95 (independent / DEFF).
    region: dict = {}
    for deff in DEFF:
        region[f"deff_{deff}"] = {
            key: {
                "p_N_star": p_star(null_pass, deff, target, 1e-6, 0.05),
                "p_R_star": p_star(red_pass, deff, target, 1e-4, 0.2),
            }
            for key, target in TARGETS
        }
    lost = bisect(lambda p: binom_cdf(C_L, N, p) - (1 - EPS), 1e-4, 0.2)
    out["acceptance_region"] = region
    out["acceptance_region"]["p_L_star_independent_1-eps"] = lost
    # 2. The variance ratio b that the gates tolerate (independent rows).
    out["b_null_min"] = {k: b_null(t) for k, t in TARGETS}
    out["b_red_max"] = {f"a_{a}": {k: b_red(a, t) for k, t in TARGETS} for a in A_GRID}
    out["b_window_deff_1.1_1-eps_a_1.5"] = [b_null(1 - EPS, 1.10), b_red(1.5, 1 - EPS, 1.10)]
    out["ideal"] = {
        "null_rate": null_rate(1.0),
        "red_rate": {f"a_{a}": red_rate(1.0, a) for a in A_GRID},
        "red_pass_one_class": {f"a_{a}": red_pass(red_rate(1.0, a)) for a in A_GRID},
    }
    # 3. Superseded first sizing (kept for the record): the rows at which the EXPECTED count's
    # bound is inside the region; that is a coin flip, not a powered design (section 4 replaces it).
    reg = region["deff_1.1"]["1-eps"]
    alpha12 = 0.05 / 12
    need = {"null": rows_needed(null_rate(1.0), reg["p_N_star"], True, alpha12)}
    for a in (1.0, 1.5):
        need[f"red_a_{a}"] = rows_needed(red_rate(1.0, a), reg["p_R_star"], False, alpha12)
    out["rows_needed_ideal_deff_1.1"] = {"alpha": alpha12, "superseded": True, **need}
    # 4. Power: P(bound inside the region) for a test with variance ratio b, red at a = 1.5;
    # three binding cells x three bounds (null, red, loss), alpha = 0.05/9; effective rows =
    # rows / 1.10; joint power over the six null and red bounds taken as independent.
    out["power"] = power_table(reg)
    # 5. Cost at the powered size.
    rows = out["power"]["rows_for_joint_0.80_at_b_1"]
    out["cost"] = cost(rows)
    out["cost"]["panel_certification_60_replicates_cpu_h"] = 60 * 8000 * CPU_DETRENDED / 3600
    # 6. Panel-level sizing (after Codex r1): the joint pass of all six gates and the inherited
    # N1 and R1 bounds, on independent two-class panel replicates, at alpha 0.05/12.
    out["panel"] = panel_sizing()
    text = json.dumps(out, indent=1, sort_keys=True) + "\n"
    sys.stdout.write(text)
    if "--out" in sys.argv:
        Path(sys.argv[sys.argv.index("--out") + 1]).write_text(text, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
