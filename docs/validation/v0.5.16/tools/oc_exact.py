"""v0.5.16 D1 (the charter, section 4, step 1): exact operating characteristics of the three
real-noise gates under independent rows, and the exact selection of section 4, step 3.

    oc_exact.py selftest            # checks the OC code against a known value; writes nothing
    oc_exact.py run <out.json>      # the exact selection; the output must not exist

Labels: exploratory, method_status: not_validated. No data is read; nothing is random.

The model (the charter, section 3; the D1 record, docs/validation/v0.5.16/d1/d1-record.md):
- per class, 20 stars and m slots each, N = 20 m planned rows per gated arm;
- harness losses L, shared by the paired arms: each star independently loses 0, ceil(0.04 m) or
  ceil(0.42 m) slots with probabilities 0.95, 0.025, 0.025; the class total is the exact
  20-fold convolution;
- the null gate passes if the rejections among the N - l assessed rows are at most c_N; the ideal
  rejects a null row with p0 = 2 Phi(-3), N1 with p1 = 2 Phi(-3 / sqrt(1.5));
- the red gate passes if the rejections among the N rows are at least c_R (a lost row is not
  rejected); for every a in [1, 1.5] the ideal's rate is bounded below by the two-tail envelope
  r_I(D) = Phi(D / 1.5 - 3) + Phi(-3 - D), R1's above by r_1(D) = Phi(D - 4.5) +
  Phi(-4.5 - D / 1.5) (pathwise bounds, the D1 record);
- rows are independent here (design effect 1 + (m - 1) rho with rho = 0); D2 verifies with the
  correlated rows;
- the coverage gate passes if the lost count is at most c_L = ceil(0.10 N) - 1, so A1 (at least
  ceil(0.10 N) lost) fails it by logic.
The ideal's failure budget is split equally: eps = 0.05 / 6 per gate (two classes x three gates;
a union bound, valid under any dependence between gates). For each m in 1..100: c_N is the
smallest count with P_I(pass) >= 1 - eps; c_R, for each D of the grid, the largest count with
P_I(pass) >= 1 - eps; the coverage gate must have P_I(pass) >= 1 - eps. m meets the targets if N1's
null pass probability and R1's red pass probability (for some D) are both at most 0.05. The
selection is the smallest such m; at it, D is the grid value with the smallest R1 pass
probability (ties: the smaller D).
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from scipy import stats

STARS = 20
M_GRID = range(1, 101)
D_GRID = tuple(round(2.0 + 0.25 * i, 2) for i in range(10))  # 2.00 .. 4.25
EPS = 0.05 / 6
DEFECT_MAX = 0.05
LOSS_P = (0.95, 0.025, 0.025)
P0 = 2.0 * stats.norm.sf(3.0)
P1 = 2.0 * stats.norm.sf(3.0 / math.sqrt(1.5))


def loss_sizes(m: int) -> tuple[int, int, int]:
    return 0, math.ceil(0.04 * m), math.ceil(0.42 * m)


def loss_pmf(m: int) -> np.ndarray:
    """The exact pmf of the class's lost rows (20 independent stars)."""
    one = np.zeros(math.ceil(0.42 * m) + 1)
    for size, p in zip(loss_sizes(m), LOSS_P, strict=True):
        one[size] += p
    total = np.array([1.0])
    for _ in range(STARS):
        total = np.convolve(total, one)
    return total


def p_null_pass(n_rows: int, pmf: np.ndarray, c: int, p: float) -> float:
    """Zero assessed rows is INCONCLUSIVE and never a pass."""
    assessed = n_rows - np.arange(pmf.size)
    ok = assessed > 0
    return float(np.sum(pmf[ok] * stats.binom.cdf(c, assessed[ok], p)))


def p_red_pass(n_rows: int, pmf: np.ndarray, c: int, r: float) -> float:
    lost = np.arange(pmf.size)
    return float(np.sum(pmf * stats.binom.sf(c - 1, n_rows - lost, r)))


def design(m: int) -> dict:
    n_rows = STARS * m
    pmf = loss_pmf(m)
    c_l = math.ceil(0.10 * n_rows) - 1
    cov_pass = float(np.sum(pmf[: c_l + 1]))
    c_n = next(c for c in range(n_rows + 1) if p_null_pass(n_rows, pmf, c, P0) >= 1 - EPS)
    out = {
        "m": m,
        "N": n_rows,
        "c_L": c_l,
        "cov_pass_I": cov_pass,
        "c_N": c_n,
        "null_pass_I": p_null_pass(n_rows, pmf, c_n, P0),
        "null_pass_N1": p_null_pass(n_rows, pmf, c_n, P1),
        "red": [],
    }
    for d in D_GRID:
        r_i = float(stats.norm.cdf(d / 1.5 - 3.0) + stats.norm.cdf(-3.0 - d))
        r_1 = float(stats.norm.cdf(d - 4.5) + stats.norm.cdf(-4.5 - d / 1.5))
        ok = [c for c in range(1, n_rows + 1) if p_red_pass(n_rows, pmf, c, r_i) >= 1 - EPS]
        c_r = max(ok) if ok else None
        row = {"D": d, "r_I_lower": r_i, "r_R1_upper": r_1, "c_R": c_r}
        if c_r is not None:
            row["red_pass_I"] = p_red_pass(n_rows, pmf, c_r, r_i)
            row["red_pass_R1"] = p_red_pass(n_rows, pmf, c_r, r_1)
        out["red"].append(row)
    good_red = [r for r in out["red"] if r["c_R"] is not None and r["red_pass_R1"] <= DEFECT_MAX]
    out["meets"] = bool(cov_pass >= 1 - EPS and out["null_pass_N1"] <= DEFECT_MAX and good_red)
    if good_red:
        best = min(good_red, key=lambda r: (r["red_pass_R1"], r["D"]))
        out["chosen_D"] = best["D"]
    return out


def selftest() -> dict:
    """The gates review's value: at most 3 of 1,000 at 0.27 % passes with probability 0.714."""
    v = float(stats.binom.cdf(3, 1000, P0))
    pmf = loss_pmf(50)
    checks = {
        "binom_3_of_1000": v,
        "binom_ok": abs(v - 0.714) < 0.0015,
        "loss_pmf_sums_to_1": abs(float(pmf.sum()) - 1.0) < 1e-12,
        "loss_mean_ok": abs(float(np.arange(pmf.size) @ pmf) - 20 * (0.025 * 2 + 0.025 * 21))
        < 1e-9,
        "p0": P0,
        "p1": P1,
    }
    checks["ok"] = checks["binom_ok"] and checks["loss_pmf_sums_to_1"] and checks["loss_mean_ok"]
    return checks


def main() -> int:
    t_cpu = time.process_time()
    if len(sys.argv) >= 2 and sys.argv[1] == "selftest":
        out = selftest()
        out["cpu_seconds"] = time.process_time() - t_cpu
        print(json.dumps(out))
        return 0 if out["ok"] else 1
    if len(sys.argv) != 3 or sys.argv[1] != "run":
        print(__doc__)
        return 2
    path = Path(sys.argv[2])
    if path.exists():
        raise SystemExit(f"refused: {path} exists")
    st = selftest()
    if not st["ok"]:
        raise SystemExit(f"self-test failed: {st}")
    rows = [design(m) for m in M_GRID]
    meeting = [r for r in rows if r["meets"]]
    sel = meeting[0] if meeting else None
    result = {
        "schema": "refute-v0516-d1-oc-1",
        "labels": ["exploratory", "method_status: not_validated"],
        "tool_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "selftest": st,
        "eps_per_gate": EPS,
        "defect_max": DEFECT_MAX,
        "d_grid": list(D_GRID),
        "selected": None
        if sel is None
        else {
            "m": sel["m"],
            "N": sel["N"],
            "c_N": sel["c_N"],
            "c_L": sel["c_L"],
            "D": sel["chosen_D"],
            "c_R": next(r["c_R"] for r in sel["red"] if r["D"] == sel["chosen_D"]),
        },
        "rows": rows,
        "cpu_seconds": time.process_time() - t_cpu,
    }
    path.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"selected": result["selected"], "cpu_seconds": result["cpu_seconds"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
