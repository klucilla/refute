"""v0.5.17: the model check, the derivation and the verification of #224's real-noise gates (the
charter, sections 3 and 4; the D1 record ``docs/validation/v0.5.17/d1/d1-record.md``, revision 6,
fixes every choice).

    sim17.py selftest <label>                       # toy sizes, self-test streams; a gate (exit 1)
    sim17.py check <check.json>                     # pool, model checks, S1's calibration
    sim17.py timing <label> <check.json>            # one batch per G and run type; the forecast
    sim17.py derive <check.json> <derive.json>      # balanced thresholds on v0517-derive
    sim17.py verify <check.json> <derive.json> <verify.json>  # verification, control, heterogeneity

Labels: exploratory, method_status: not_validated, and the two carried labels. Synthetic only.
Outputs are created exclusively (an existing output refuses the run). Geometry, contrasts,
covariances and the d2f checks are v0.5.16's (``docs/validation/v0.5.16/tools/d2_sim.py``,
imported); every executed source file's SHA-256 and path, the interpreter and the numpy and scipy
versions are recorded and checked (``provenance()``).
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import scipy
from scipy import stats

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "docs/validation/v0.5.16/tools"))
import d2_sim as v16  # noqa: E402
import seeds17 as sd  # noqa: E402

LABELS = [
    "exploratory",
    "method_status: not_validated",
    "v0.5.13: closed with declared limits (gate REFUTED: criteria 3 to 6 not met; #224 not met: "
    "F1 fails the real-curve null gate and the zero not_assessed requirement; criterion 6: X8 and "
    "X2-r21 recorded late; steps 4 and 5 not run)",
    "v0.5.16: closed with declared limits (gate REFUTED: criterion 1 not met: no gate design in V "
    "was certified under the declared model; criterion 2 not run)",
]
GS = {20: 100, 40: 50, 60: 33, 100: 20}
SCEN = {"white": None, "6h": (1e-3, 6.0 / 24.0)}
D_GRID = tuple(round(2.0 + 0.25 * i, 2) for i in range(10))
EPS = 0.05 / 6
DEFECT = 0.05
K = 48
ALPHA = 0.05 / K
LOSS_P = (0.95, 0.025, 0.025)
POOL_FILE = ROOT / ".cache/v0517/pool.npz"
WORKERS = 8
T_I, T_N1 = 3.0, 3.0 / math.sqrt(1.5)
DERIVE_REPS, VERIFY_REPS = 10_000, 20_000
DECISION_CELLS = ("white", "6h", "6h-S1", "6h-S2")
# S1 (D1 revision 6, section 2)
S1_TARGET, S1_TOL = 4.0, 0.01
S1_SEGMENTS = 2**20  # the u-grid of the enclosure on [0, pi/2]
# The floating-point error budget (D1 revision 6, section 2), each term an outward widening.
# sin and exp are enclosed by alternating Taylor sums in IEEE double arithmetic (+, -, *, /, each
# correctly rounded), never by the platform's sin or exp:
S1_ULP = 2.3e-16  # one rounding, relative (2^-52)
S1_SIN_ABS = 1e-13  # absolute, of each sine bracket (its rounding, <= 1.4e-14)
S1_EXP_N = 1152  # exp(x) = exp(x / 1152)^1152 for x in [-1152, 0]; below, exp(x) < 1e-300
S1_EXP_ABS = 3e-14  # absolute, of each exp(y) bracket for y in [-1, 0] (its rounding, <= 2e-14)
S1_EXP_REL = 1e-9  # relative, of each exp(x) bracket after the 1152th power (<= 1e-10)
S1_TINY = 1e-300  # absolute, added to each upper exp bracket (subnormal or zero values)
S1_END = 1e-17  # absolute, added to q(1)'s upper value: the integral from fl(pi/2) to pi/2
S1_REL = 1e-9  # relative, of the cumulative sums (<= 1.2e-10 for 2^20 terms) and of the means
#                over pairs with the division by q(1) (<= 2.3e-10 for 2^21 pairs)
S1_R_IN = 1e-12  # the stored correlation's enclosure; |r| above 1 + it is an invalid input
S1_DELTA_R = 1e-12  # of the transformed correlation, for the knot lookup (<= 3e-15 needed)
S1_ABS = 1e-12  # absolute, of each final ratio (its divisions and products, <= 1e-13)
S1_SCAN = 100  # lambda = 0.01, ..., 1.00 (1 exact)
S1_BISECT = 50
S1_SCIPY_R = (0.1, 0.3, 0.5, 0.7, 0.9)
S1_SCIPY_TOL = 1e-12
CORE = [
    "docs/validation/v0.5.17/tools/sim17.py",
    "docs/validation/v0.5.17/tools/seeds17.py",
    "docs/validation/v0.5.16/tools/d2_sim.py",
    "docs/validation/v0.5.16/tools/seeds.py",
    "src/refute/packs/tess/screen_d5.py",
    "src/refute/packs/tess/synthetic.py",
]
LOADED_FROM = {
    "d2_sim": "docs/validation/v0.5.16/tools/d2_sim.py",
    "seeds": "docs/validation/v0.5.16/tools/seeds.py",
    "seeds17": "docs/validation/v0.5.17/tools/seeds17.py",
    "refute.packs.tess.screen_d5": "src/refute/packs/tess/screen_d5.py",
    "refute.packs.tess.synthetic": "src/refute/packs/tess/synthetic.py",
}


def sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def provenance() -> dict:
    """The core files' SHA-256, the check that the imported modules are the checkout's files,
    every loaded module file of the repository (outside .venv), the interpreter and the numpy and
    scipy versions."""
    import refute.packs.tess.screen_d5  # noqa: F401, PLC0415
    import refute.packs.tess.synthetic  # noqa: F401, PLC0415

    for name, rel in LOADED_FROM.items():
        mod = sys.modules.get(name)
        if mod is None or Path(mod.__file__).resolve() != (ROOT / rel).resolve():
            raise SystemExit(f"refused: module {name} is not loaded from {rel}")
    venv = ROOT / ".venv"
    mods = {}
    for mod in list(sys.modules.values()):
        f = getattr(mod, "__file__", None)
        if not f:
            continue
        p = Path(f).resolve()
        if p.suffix == ".py" and p.is_relative_to(ROOT) and not p.is_relative_to(venv):
            mods[p.relative_to(ROOT).as_posix()] = sha_file(p)
    return {"core": {c: sha_file(ROOT / c) for c in CORE}, "loaded_from": LOADED_FROM,
            "modules": dict(sorted(mods.items())), "python": sys.version,
            "numpy": np.__version__, "scipy": scipy.__version__}  # fmt: skip


def _same_core(rec: dict, what: str) -> None:
    if rec.get("provenance", {}).get("core") != provenance()["core"]:
        raise SystemExit(f"refused: the {what}'s core files differ from the files run now")


# --- the pool --------------------------------------------------------------------------------


def build_star(args: tuple) -> dict:
    t_cpu = time.process_time()
    idx, seed, n_slots = args
    t = v16.times()
    slots = v16.draw_slots(t, np.random.Generator(np.random.PCG64(seed)), n_slots)
    exhausted = np.array([s is None for s in slots])
    q = v16.q_matrix(t, slots)
    white = v16.SIGMA0**2 * (q @ q.T)
    rms, tau = SCEN["6h"]
    c6 = white + rms**2 * (q @ v16.k_times(t, q.T.copy(), tau))
    rw, _ = v16.cholesky_of_corr(white, exhausted)
    r6, _ = v16.cholesky_of_corr(c6, exhausted)
    return {"idx": idx, "slots": slots, "exhausted": exhausted, "white": rw, "6h": r6,
            "cpu": time.process_time() - t_cpu}  # fmt: skip


def build_pool(seeds: list[int], n_slots: int, ex) -> tuple[dict, list]:
    pool = list(ex.map(build_star, [(i, s, n_slots) for i, s in enumerate(seeds)]))
    arrays = {
        "white": np.stack([p["white"] for p in pool]),
        "6h": np.stack([p["6h"] for p in pool]),
        "exhausted": np.stack([p["exhausted"] for p in pool]),
    }
    return arrays, pool


def save_pool(path: Path, arrays: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as fh:  # exclusive creation
        np.savez(fh, **arrays)


# --- S1: the two-point mixture of the common factor (D1 revision 6, section 2) -----------------


def _scipy_p11(t: float, r: float) -> float:
    mvn = stats.multivariate_normal(mean=[0.0, 0.0], cov=[[1.0, r], [r, 1.0]])
    same = mvn.cdf([np.inf, np.inf], lower_limit=[t, t])
    cross = mvn.cdf([np.inf, -t], lower_limit=[t, -np.inf])
    return 2.0 * float(same + cross)


def _sin_bracket(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """sin x for x in [0, pi/2] (x exact): the partial sums of the alternating series with 13 and
    14 terms bracket it (terms decrease since x^2 / (2k (2k + 1)) < 1), widened by S1_SIN_ABS."""
    x2 = x * x
    term, total, prev = x.copy(), x.copy(), None
    for k in range(1, 14):
        term = -term * x2 / ((2 * k) * (2 * k + 1))
        prev, total = total, total + term
    lo = np.clip(np.minimum(prev, total) - S1_SIN_ABS, 0.0, 1.0)
    hi = np.clip(np.maximum(prev, total) + S1_SIN_ABS, 0.0, 1.0)
    return lo, hi


def _exp_bracket(x: np.ndarray, upper: bool) -> np.ndarray:
    """A lower (upper=False) or upper bound of exp(x) for x <= 0: below -S1_EXP_N, [0, S1_TINY];
    otherwise y = x / S1_EXP_N in [-1, 0] (its rounding widened outward), exp(y) bracketed by the
    alternating partial sums with 21 and 22 terms widened by S1_EXP_ABS, raised to the 1152th power
    by squaring (z^1024 z^128), widened by S1_EXP_REL, plus S1_TINY for an upper bound."""
    deep = x < -S1_EXP_N
    xs = np.where(deep, 0.0, x)
    y = xs / S1_EXP_N
    y = y + np.abs(y) * 2 * S1_ULP if upper else y - np.abs(y) * 2 * S1_ULP
    y = np.clip(y, -1.0, 0.0)
    term, total, prev = np.ones_like(y), np.ones_like(y), None
    for k in range(1, 22):
        term = term * y / k
        prev, total = total, total + term
    z = np.maximum(prev, total) + S1_EXP_ABS if upper else np.minimum(prev, total) - S1_EXP_ABS
    z = np.clip(z, 0.0, 1.0)
    p128 = None
    for i in range(1, 11):
        z = z * z
        if i == 7:
            p128 = z
    out = z * p128
    if upper:
        return np.where(deep, S1_TINY, out * (1.0 + S1_EXP_REL) + S1_TINY)
    lower = out * (1.0 - S1_EXP_REL)
    return np.where(deep | (lower < np.finfo(np.float64).tiny), 0.0, lower)  # subnormal: 0


def tail_enclosure(t: float) -> dict:
    """Validated enclosures of q(r) = P(|X| > t, |Y| > t) - p^2 at the knots r_k = sin(u_k).
    By Plackett's identity and r = sin u, q(sin v) = (1/pi) int_0^v h(u) du with h = A - B,
    A = exp(-t^2/(1 + sin u)) increasing and B = exp(-t^2/(1 - sin u)) decreasing in u, so h is
    nondecreasing on [0, pi/2]. With sin u_k in [s_lo, s_hi] (``_sin_bracket``), each knot's h is
    enclosed by [A(s_lo)_lo - B(s_lo)_hi, A(s_hi)_hi - B(s_hi)_lo] (``_exp_bracket``, arguments
    enclosed outward), each segment by its end enclosures, each cumulative sum widened by S1_REL
    (the budget of D1 revision 6, section 2). The segments are the floating-point u_k (exact
    differences by Sterbenz's lemma); the last knot is r = 1, its upper value raised by S1_END for
    fl(pi/2) to pi/2. Lookup knots: the running maximum of s_hi (at or above sin u_k) and the
    running minimum from the right of s_lo (at or below). Valid only if the values are finite and,
    as cross-checks, the total encloses p - p^2 from scipy's normal tail and scipy's bivariate
    values at S1_SCIPY_R lie inside (within S1_SCIPY_TOL)."""
    p = 2.0 * float(stats.norm.sf(t))
    u = np.linspace(0.0, math.pi / 2.0, S1_SEGMENTS + 1)
    s_lo, s_hi = _sin_bracket(u)
    s_lo[-1] = s_hi[-1] = 1.0
    t2 = t * t
    t2_lo, t2_hi = t2 * (1.0 - S1_ULP), t2 * (1.0 + S1_ULP)
    # A's argument -t^2/(1 + s): lowest at s_lo, highest at s_hi
    xa_lo = -t2_hi / ((1.0 + s_lo) * (1.0 - S1_ULP)) * (1.0 + S1_ULP)
    xa_hi = -t2_lo / ((1.0 + s_hi) * (1.0 + S1_ULP)) * (1.0 - S1_ULP)
    a_lo, a_hi = _exp_bracket(xa_lo, False), _exp_bracket(xa_hi, True)
    # B's argument -t^2/(1 - s): highest at s_lo, lowest at s_hi; 1 - s <= 0 means s = 1, B = 0
    om_lo = (1.0 - s_hi) * (1.0 - S1_ULP)
    om_hi = (1.0 - s_lo) * (1.0 + S1_ULP)
    xb_hi = np.where(om_hi > 0, -t2_lo / np.where(om_hi > 0, om_hi, 1.0) * (1.0 - S1_ULP), -np.inf)
    xb_lo = np.where(om_lo > 0, -t2_hi / np.where(om_lo > 0, om_lo, 1.0) * (1.0 + S1_ULP), -np.inf)
    b_hi, b_lo = _exp_bracket(xb_hi, True), _exp_bracket(xb_lo, False)
    h_lo, h_hi = a_lo - b_hi, a_hi - b_lo
    du = np.diff(u)
    seg_lo = np.maximum(np.minimum(h_lo[:-1], h_lo[1:]), 0.0) * du
    seg_hi = np.maximum(h_hi[:-1], h_hi[1:]) * du
    lo = np.concatenate(([0.0], np.cumsum(seg_lo))) / math.pi * (1.0 - S1_REL)
    hi = np.concatenate(([0.0], np.cumsum(seg_hi))) / math.pi * (1.0 + S1_REL)
    hi[-1] += S1_END
    knots_hi = np.maximum.accumulate(s_hi)
    knots_lo = np.minimum.accumulate(s_lo[::-1])[::-1]
    total = p - p * p
    total_ok = bool(lo[-1] <= total <= hi[-1])
    checks = []
    for r in S1_SCIPY_R:
        v = _scipy_p11(t, r) - p * p
        j_lo = int(np.searchsorted(knots_hi, r, side="right") - 1)
        j_hi = int(np.searchsorted(knots_lo, r, side="left"))
        inside = bool(lo[j_lo] - S1_SCIPY_TOL <= v <= hi[j_hi] + S1_SCIPY_TOL)
        checks.append({"r": r, "scipy": v, "lo": float(lo[j_lo]), "hi": float(hi[j_hi]),
                       "inside": inside})  # fmt: skip
    finite = bool(np.all(np.isfinite(lo)) and np.all(np.isfinite(hi)))
    return {"t": t, "p": p, "knots_lo": knots_lo, "knots_hi": knots_hi, "lo": lo, "hi": hi,
            "total": total, "total_lo": float(lo[-1]), "total_hi": float(hi[-1]),
            "total_ok": total_ok, "scipy_checks": checks,
            "max_sin_bracket": float(np.max(s_hi - s_lo)),
            "valid": total_ok and finite and all(c["inside"] for c in checks)}  # fmt: skip


def rho_enclosure(rr: tuple, lam: float, tb: dict) -> tuple[float, float, float]:
    """(lower, midpoint, upper) of the mean null-indicator correlation over the pairs, each pair's
    stored correlation enclosed by rr = (r_lo, r_hi), when its Gaussian correlation is
    (1 - lam) r + lam; exact 1 at lam = 1. The transformed interval's absolute value is
    [a_lo, a_hi]; the lower value is read at the last knot at or below a_lo - S1_DELTA_R, the
    upper at the first knot at or above a_hi + S1_DELTA_R. rho = q / q(1), the lower divided by
    q(1)'s upper value and the upper by its lower value."""
    if lam == 1.0:
        return 1.0, 1.0, 1.0
    t1 = (1.0 - lam) * rr[0] + lam
    t2 = (1.0 - lam) * rr[1] + lam
    a_lo = np.where(t1 > 0, t1, np.where(t2 < 0, -t2, 0.0))
    a_hi = np.maximum(np.abs(t1), np.abs(t2))
    j_lo = np.searchsorted(tb["knots_hi"], np.clip(a_lo - S1_DELTA_R, 0.0, 1.0), side="right") - 1
    j_hi = np.searchsorted(tb["knots_lo"], np.clip(a_hi + S1_DELTA_R, 0.0, 1.0), side="left")
    j_lo = np.clip(j_lo, 0, S1_SEGMENTS)
    j_hi = np.clip(j_hi, 0, S1_SEGMENTS)
    lo = float(np.mean(tb["lo"][j_lo])) / tb["total_hi"] * (1.0 - S1_REL)
    hi = float(np.mean(tb["hi"][j_hi])) / tb["total_lo"] * (1.0 + S1_REL)
    return lo, 0.5 * (lo + hi), hi


def _calibrate_one(r: np.ndarray, ti: dict, tn: dict) -> dict:
    """The declared solver: g_s(lam) = rho_s(lam) / rho_s(0); the first upward crossing of
    g_I - g_N1 on the scan, bisection; pi = 3 / (g - 1); attained iff both ratio enclosures
    1 + pi (g_s - 1) lie inside [3.99, 4.01]."""
    if not (np.all(np.isfinite(r)) and np.all(np.abs(r) <= 1.0 + S1_R_IN)):
        return {"attained": False, "reason": "invalid input: a correlation outside [-1, 1]"}
    r = (np.maximum(r - S1_R_IN, -1.0), np.minimum(r + S1_R_IN, 1.0))
    if not (ti["valid"] and tn["valid"]):
        return {"attained": False, "reason": "the tail enclosure failed its validation"}
    b_i, b_n = rho_enclosure(r, 0.0, ti), rho_enclosure(r, 0.0, tn)
    row = {"rho_I_base": b_i, "rho_N1_base": b_n}
    if min(b_i[0], b_n[0]) <= 0:
        return {**row, "attained": False, "reason": "the base rho is not established positive"}

    def g(lam: float) -> dict:
        ri, rn = rho_enclosure(r, lam, ti), rho_enclosure(r, lam, tn)
        return {"I": (ri[0] / b_i[2], ri[1] / b_i[1], ri[2] / b_i[0]),
                "N1": (rn[0] / b_n[2], rn[1] / b_n[1], rn[2] / b_n[0])}  # fmt: skip

    def diff(lam: float) -> float:
        x = g(lam)
        return x["I"][1] - x["N1"][1]

    lams = [k / S1_SCAN for k in range(1, S1_SCAN + 1)]
    scan = [diff(x) for x in lams]
    row["scan_diff_first_last"] = (scan[0], scan[-1])
    k = next((i for i in range(1, len(scan)) if scan[i - 1] < 0 <= scan[i]), None)
    if k is None:
        return {**row, "attained": False,
                "reason": "attainment not established: no upward crossing on the scan"}  # fmt: skip
    lo, hi = lams[k - 1], lams[k]
    for _ in range(S1_BISECT):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if diff(mid) < 0 else (lo, mid)
    lam = 0.5 * (lo + hi)
    x = g(lam)
    gm = 0.5 * (x["I"][1] + x["N1"][1])
    pi_ = 3.0 / (gm - 1.0) if gm > 1.0 else math.inf
    row.update({"lambda": lam, "g_I": x["I"], "g_N1": x["N1"], "pi": pi_})
    if not 0.0 < pi_ <= 1.0:
        return {**row, "attained": False,
                "reason": "attainment not established: pi outside (0, 1]"}  # fmt: skip
    rat = {s: (1 + pi_ * (x[s][0] - 1) - S1_ABS, 1 + pi_ * (x[s][1] - 1),
               1 + pi_ * (x[s][2] - 1) + S1_ABS) for s in ("I", "N1")}  # fmt: skip
    ok = all(S1_TARGET - S1_TOL <= rat[s][0] and rat[s][2] <= S1_TARGET + S1_TOL for s in rat)
    return {**row, "ratio_I": rat["I"], "ratio_N1": rat["N1"], "attained": ok,
            "reason": None if ok else "attainment not established by the enclosures"}  # fmt: skip


def calibrate_s1(corr6: np.ndarray, exhausted: np.ndarray) -> dict:
    """Per G: (pi, lambda) of the two-point mixture with both ratios in [3.99, 4.01]."""
    ti, tn = tail_enclosure(T_I), tail_enclosure(T_N1)
    out = {}
    for g, m in GS.items():
        iu = np.triu_indices(m, 1)
        keep = ~(exhausted[:, :m][:, iu[0]] | exhausted[:, :m][:, iu[1]])
        r = corr6[:, :m, :m][:, iu[0], iu[1]][keep]
        res = _calibrate_one(r, ti, tn)
        out[str(g)] = {"m": m, "pairs": int(r.size), **res,
                       "s1": [res["pi"], res["lambda"]] if res["attained"] else None}  # fmt: skip
    out["enclosure"] = {
        name: {
            k: tb[k]
            for k in (
                "t",
                "p",
                "total",
                "total_lo",
                "total_hi",
                "total_ok",
                "scipy_checks",
                "max_sin_bracket",
                "valid",
            )
        }  # fmt: skip
        for name, tb in (("I", ti), ("N1", tn))
    }
    return out


# --- the simulation ----------------------------------------------------------------------------

_POOL: dict = {}


def _load_pool(path: str) -> None:
    with np.load(path) as z:
        for k in ("white", "6h", "exhausted"):
            _POOL[k] = z[k]


def losses(rng, b: int, n_star: int, m: int, exhausted: np.ndarray) -> np.ndarray:
    sizes = np.array([0, math.ceil(0.04 * m), math.ceil(0.42 * m)])
    cat = np.minimum(np.searchsorted(np.cumsum(LOSS_P), rng.random((b, n_star)), side="right"), 2)
    rank = np.argsort(np.argsort(rng.random((b, n_star, m)), axis=2), axis=2)
    return (rank < sizes[cat][:, :, None]) | exhausted


def _rho(total: int, same: float, rows: float, pairs: float) -> float | None:
    if not rows or not pairs:
        return None
    p, p11 = total / rows, same / pairs
    return (p11 - p * p) / (p * (1 - p)) if 0 < p < 1 else None


RHO_BASIS = {
    "planned": "rows planned (a lost row counts as a non-rejection)",
    "assessed": "pairs of assessed rows within a star",
    "design_effect": "1 + (m - 1) rho: an approximation (assessed cluster sizes vary)",
}


def simulate(args: tuple) -> dict:
    """One run type for one G: counts per class (mode 'derive') or gate tallies ('verify').
    s1 is None or (pi, lambda): per star and replicate, with probability pi the star's contrasts
    are sqrt(1 - lambda) Z + sqrt(lambda) U, U shared by its slots and arms."""
    t_cpu = time.process_time()
    g, scen, identity, s1, het_sd, seed, reps, mode, thr, batch = args
    m = GS[g]
    n_star = 2 * g
    rng = np.random.default_rng(seed)
    corr = _POOL[scen]
    exh_all = _POOL["exhausted"][:, :m]
    fac = None
    if not identity:
        fac = np.stack([v16.factor(corr[i, :m, :m])[0] for i in range(corr.shape[0])])
    orient = np.where(np.arange(m) % 2 == 0, -1.0, 1.0)
    keys = ("ideal_all", "n1_null", "r1_red", "ideal_null", "ideal_red", "ideal_cov")
    tally = dict.fromkeys(keys, 0)
    counts = {"null_I": [], "null_N1": [], "lost": [], "assessed": [],
              "red_I": [], "red_R1": []}  # fmt: skip
    null_sum, pair_same, pair_n1, null_n1_sum = 0, 0.0, 0.0, 0
    ass_rows, ass_pairs = 0, 0
    done = 0
    while done < reps:
        b = min(batch, reps - done)
        star = rng.integers(0, corr.shape[0], size=(b, n_star))
        lost = losses(rng, b, n_star, m, exh_all[star])
        e = rng.standard_normal((b, n_star, m))
        if identity:
            z = e
        else:
            z = np.empty_like(e)
            for s in range(n_star):
                z[:, s] = np.einsum("bij,bj->bi", fac[star[:, s]], e[:, s])
        if s1 is not None:
            pi_, lam = s1
            u = rng.standard_normal((b, n_star, 1))
            hit = rng.random((b, n_star, 1)) < pi_
            z = np.where(hit, math.sqrt(1.0 - lam) * z + math.sqrt(lam) * u, z)
        sk = np.ones((b, n_star, 1))
        if het_sd:
            sk = np.exp(0.5 * rng.normal(0.0, het_sd, size=(b, n_star)))[:, :, None]
        ok = ~lost
        null_i = (np.abs(z) > T_I * sk) & ok
        null_n1 = (np.abs(z) > T_N1 * sk) & ok
        zo = z * orient

        def per_class(x: np.ndarray) -> np.ndarray:
            return x.reshape(x.shape[0], 2, g, m).sum(axis=(2, 3))

        def red(d: float, zo=zo, sk=sk, ok=ok) -> tuple[np.ndarray, np.ndarray]:
            ri = ((zo + d / 1.5 > 3.0 * sk) | (zo < -3.0 * sk - d)) & ok
            r1 = ((zo + d > 4.5 * sk) | (zo < -4.5 * sk - d / 1.5)) & ok
            return per_class(ri), per_class(r1)

        n_null, n_null1 = per_class(null_i), per_class(null_n1)
        n_lost, n_ok = per_class(lost), per_class(ok)
        si = null_i.sum(axis=2).astype(float)
        sn = null_n1.sum(axis=2).astype(float)
        kk = ok.sum(axis=2).astype(np.int64)
        null_sum += int(si.sum())
        null_n1_sum += int(sn.sum())
        pair_same += float((si * (si - 1)).sum())
        pair_n1 += float((sn * (sn - 1)).sum())
        ass_rows += int(kk.sum())
        ass_pairs += int((kk * (kk - 1)).sum())
        if mode == "derive":
            counts["null_I"].append(n_null.ravel())
            counts["null_N1"].append(n_null1.ravel())
            counts["lost"].append(n_lost.ravel())
            counts["assessed"].append(n_ok.ravel())
            rr = [red(d) for d in D_GRID]
            counts["red_I"].append(np.stack([x[0].ravel() for x in rr]))
            counts["red_R1"].append(np.stack([x[1].ravel() for x in rr]))
        else:
            ri, r1 = red(thr["D"])
            g_null = (n_null <= thr["c_N"]) & (n_ok > 0)
            g_red = ri >= thr["c_R"]
            g_cov = n_lost <= thr["c_L"]
            tally["ideal_all"] += int(np.all(g_null & g_red & g_cov, axis=1).sum())
            tally["ideal_null"] += int(g_null.all(axis=1).sum())
            tally["ideal_red"] += int(g_red.all(axis=1).sum())
            tally["ideal_cov"] += int(g_cov.all(axis=1).sum())
            tally["n1_null"] += int(((n_null1[:, 0] <= thr["c_N"]) & (n_ok[:, 0] > 0)).sum())
            tally["r1_red"] += int((r1[:, 0] >= thr["c_R"]).sum())
        done += b
    rows = reps * n_star * m
    pairs = reps * n_star * m * (m - 1)
    rho = {
        "planned_I": _rho(null_sum, pair_same, rows, pairs),
        "planned_N1": _rho(null_n1_sum, pair_n1, rows, pairs),
        "assessed_I": _rho(null_sum, pair_same, ass_rows, ass_pairs),
        "assessed_N1": _rho(null_n1_sum, pair_n1, ass_rows, ass_pairs),
    }
    deff = {k: (1 + (m - 1) * v if v is not None else None) for k, v in rho.items()}
    out = {"g": g, "seed": seed, "scen": scen, "identity": identity, "s1": s1, "het_sd": het_sd,
           "reps": reps, "rho": rho, "design_effect": deff, "rho_basis": RHO_BASIS,
           "cpu": time.process_time() - t_cpu}  # fmt: skip
    if mode == "derive":
        out["counts"] = {k: np.concatenate(v, axis=-1) for k, v in counts.items()}
    else:
        out["tally"] = tally
    return out


# --- the balanced thresholds (the charter, section 3) -------------------------------------------


def balance(counts: dict, n_rows: int) -> dict:
    """Maximize min(P_I - (1 - eps), 0.05 - P_defect) over the finite search; ties as written:
    null by the smaller c_N; red by the smaller D, then the larger c_R. Class samples pooled."""
    ok = counts["assessed"] > 0
    ni, nn1 = counts["null_I"], counts["null_N1"]
    best_n = None
    for c in range(n_rows + 1):
        p_i = float(np.mean((ni <= c) & ok))
        p_d = float(np.mean((nn1 <= c) & ok))
        mg = min(p_i - (1 - EPS), DEFECT - p_d)
        if best_n is None or mg > best_n["margin"]:
            best_n = {"c_N": c, "margin": mg, "P_I": p_i, "P_N1": p_d}
    best_r = None
    for j, d in enumerate(D_GRID):
        ri, r1 = counts["red_I"][j], counts["red_R1"][j]
        hist_i = np.bincount(ri, minlength=n_rows + 2)
        hist_1 = np.bincount(r1, minlength=n_rows + 2)
        ge_i = np.cumsum(hist_i[::-1])[::-1] / ri.size  # P(count >= c)
        ge_1 = np.cumsum(hist_1[::-1])[::-1] / r1.size
        for c in range(1, n_rows + 1):
            mg = min(float(ge_i[c]) - (1 - EPS), DEFECT - float(ge_1[c]))
            cand = {"D": d, "c_R": c, "margin": mg, "P_I": float(ge_i[c]), "P_R1": float(ge_1[c])}
            if (
                best_r is None
                or mg > best_r["margin"]
                or (mg == best_r["margin"] and (d, -c) < (best_r["D"], -best_r["c_R"]))
            ):
                best_r = cand
    return {"null": best_n, "red": best_r, "c_L": math.ceil(0.10 * n_rows) - 1,
            "class_samples": int(ni.size)}  # fmt: skip


# --- driver ------------------------------------------------------------------------------------


def cp_lower(x: int, n: int) -> float:
    return 0.0 if x == 0 else float(stats.beta.ppf(ALPHA, x, n - x + 1))


def cp_upper(x: int, n: int) -> float:
    return 1.0 if x == n else float(stats.beta.ppf(1 - ALPHA, x + 1, n - x))


def write_out(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(obj, indent=1, default=str) + "\n")


def run_check(out: Path | None, label: str | None) -> tuple[dict, dict]:
    t_cpu = time.process_time()
    toy = label is not None
    n_pool, n_slots = (sd.TOY_POOL, 100) if toy else (sd.POOL, 100)
    if toy:
        seeds = [sd.selftest_seed(label, f"pool/{i}") for i in range(n_pool)]
    else:
        seeds = [sd.seed("v0517-derive", f"pool/{i}") for i in range(n_pool)]
    child = 0.0
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        arrays, pool = build_pool(seeds, n_slots, ex)
        child += sum(p["cpu"] for p in pool)
        stars = [{"idx": p["idx"], "slots": p["slots"]} for p in pool[:10]]
        names = {"white": "white", "6h": "ar1-0.001-6h"}

        def cs(k: str, sc: str) -> int:
            if toy:
                return sd.selftest_seed(label, f"check/{k}/{sc}")
            return sd.seed("v0517-derive", f"check/{k}/{sc}")

        fa = list(ex.map(v16.d2f_contrast, [(stars, names[s], cs("contrast", s)) for s in SCEN]))
        reps = 200 if toy else 2000
        fb = list(ex.map(v16.d2f_covariance,
                         [(stars, names[s], cs("covariance", s), reps) for s in SCEN]))  # fmt: skip
        child += sum(x["cpu"] for x in fa + fb)
    s1 = calibrate_s1(arrays["6h"], arrays["exhausted"])
    d2f_ok = all(x["ok"] for x in fa) and all(x["ok"] for x in fb) and len(fa) == len(fb) == 2
    res = {"schema": "refute-v0517-check-3", "labels": LABELS, "selftest": label,
           "provenance": provenance(),
           "pool": {"stars": n_pool, "slots": n_slots,
                    "exhausted": int(arrays["exhausted"].sum())},  # fmt: skip
           "d2f": {"contrast": fa, "covariance": fb, "ok": d2f_ok}, "s1": s1,
           "check_ok": d2f_ok}  # fmt: skip
    if not toy:
        save_pool(POOL_FILE, arrays)
        res["pool_file"] = POOL_FILE.relative_to(ROOT).as_posix()
        res["pool_sha256"] = sha_file(POOL_FILE)
    res["cpu_seconds_parent_plus_workers"] = time.process_time() - t_cpu + child
    if out is not None:
        write_out(out, res)
    return res, arrays


def _pool_checked(check: dict) -> None:
    if sha_file(POOL_FILE) != check["pool_sha256"]:
        raise SystemExit("refused: the pool file differs from the check's record")


def designs_from(results: list[dict]) -> dict:
    """The balanced thresholds of each derivation result (pure; the toy exercises it)."""
    designs = {}
    for r in results:
        g = r["g"]
        n_rows = g * GS[g]
        bal = balance(r["counts"], n_rows)
        designs[str(g)] = {"G": g, "m": GS[g], "N": n_rows, "c_N": bal["null"]["c_N"],
                           "c_R": bal["red"]["c_R"], "D": bal["red"]["D"], "c_L": bal["c_L"],
                           "null": bal["null"], "red": bal["red"],
                           "class_samples": bal["class_samples"],
                           "rho": r["rho"], "design_effect": r["design_effect"]}  # fmt: skip
    return designs


def run_derive(check_path: Path, out: Path) -> dict:
    t_cpu = time.process_time()
    check = json.loads(check_path.read_text("utf-8"))
    _same_core(check, "check")
    _pool_checked(check)
    tasks = [(g, "6h", False, None, 0.0, sd.seed("v0517-derive", f"derive/{g}"), DERIVE_REPS,
              "derive", None, 1000) for g in GS]  # fmt: skip
    with ProcessPoolExecutor(max_workers=WORKERS, initializer=_load_pool,
                             initargs=(str(POOL_FILE),)) as ex:  # fmt: skip
        results = list(ex.map(simulate, tasks))
    child = sum(r["cpu"] for r in results)
    res = {"schema": "refute-v0517-derive-3", "labels": LABELS, "provenance": provenance(),
           "check_sha256": sha_file(check_path), "reps_per_G": DERIVE_REPS, "eps": EPS,
           "designs": designs_from(results),
           "cpu_seconds_parent_plus_workers": time.process_time() - t_cpu + child}  # fmt: skip
    write_out(out, res)
    return res


def _row(g: int, name: str, r: dict) -> dict:
    n, tl = r["reps"], r["tally"]
    row = {"G": g, "cell": name, "seed": r["seed"], "reps": n, "s1": r["s1"],
           "het_sd": r["het_sd"], "tally": tl,
           "ideal_all": tl["ideal_all"] / n, "ideal_all_lower": cp_lower(tl["ideal_all"], n),
           "n1_null": tl["n1_null"] / n, "n1_null_upper": cp_upper(tl["n1_null"], n),
           "r1_red": tl["r1_red"] / n, "r1_red_upper": cp_upper(tl["r1_red"], n),
           "ideal_null": tl["ideal_null"] / n, "ideal_red": tl["ideal_red"] / n,
           "ideal_cov": tl["ideal_cov"] / n,
           "rho": r["rho"], "design_effect": r["design_effect"],
           "rho_basis": r["rho_basis"]}  # fmt: skip
    row["margins"] = {"ideal_all_lower_minus_0.95": row["ideal_all_lower"] - 0.95,
                      "0.05_minus_n1_null_upper": DEFECT - row["n1_null_upper"],
                      "0.05_minus_r1_red_upper": DEFECT - row["r1_red_upper"]}  # fmt: skip
    row["holds"] = all(v >= 0 for v in row["margins"].values())
    return row


def plan_verify(check: dict, derive: dict) -> tuple[list, list]:
    """The verification, control and heterogeneity tasks and their cells, in order (pure);
    each cell carries its task's seed, so that a result is matched to its cell."""
    tasks, meta = [], []
    for g in GS:
        thr = {k: derive["designs"][str(g)][k] for k in ("c_N", "c_R", "D", "c_L")}
        s1 = check["s1"][str(g)]
        s1p = tuple(s1["s1"]) if s1["attained"] else None
        cells = [("white", "white", None, 0.0, False), ("6h", "6h", None, 0.0, False),
                 ("6h-S1", "6h", s1p, 0.0, True), ("6h-S2", "6h", None, 0.2, False)]  # fmt: skip
        for name, scen, stress, het, needs_s1 in cells:
            if needs_s1 and stress is None:
                meta.append((g, name, f"unresolved: S1 not attained ({s1['reason']})", None))
                continue
            seed = sd.seed("v0517-verify", f"verify/{g}/{name}")
            tasks.append((g, scen, False, stress, het, seed, VERIFY_REPS, "verify", thr, 1000))
            meta.append((g, name, None, seed))
        seed = sd.seed("v0517-control", f"control/{g}")
        tasks.append((g, "6h", True, None, 0.0, seed, VERIFY_REPS, "verify", thr, 1000))
        meta.append((g, "control", None, seed))
        seed = sd.seed("v0517-het", f"het/{g}")
        tasks.append((g, "6h", False, None, 0.1, seed, VERIFY_REPS, "verify", thr, 1000))
        meta.append((g, "het-0.1", None, seed))
    return tasks, meta


def assemble_verify(meta: list, results: list[dict], check_ok: bool) -> dict:
    """Rows, dispositions, the grid's completeness and the selection (pure; the toy exercises
    it). Each result must carry its cell's G and seed."""
    it = iter(results)
    rows = []
    for g, name, why, seed in meta:
        if why:
            rows.append({"G": g, "cell": name, "status": why})
            continue
        r = next(it, None)
        if r is None or r["g"] != g or r["seed"] != seed:
            raise SystemExit("internal: results and cells misaligned")
        rows.append(_row(g, name, r))
    if next(it, None) is not None:
        raise SystemExit("internal: results and cells misaligned")
    decided = [(x["G"], x["cell"]) for x in rows if x["cell"] in DECISION_CELLS and "holds" in x]
    expected = [(g, c) for g in GS for c in DECISION_CELLS]
    complete = sorted(decided) == sorted(expected)
    disposition = {}
    for g in GS:
        dec = [x for x in rows if x["G"] == g and x["cell"] in DECISION_CELLS]
        if len(dec) != len(DECISION_CELLS) or any("status" in x for x in dec):
            disposition[str(g)] = "unresolved (S1 not attained)"
        elif all(x["holds"] for x in dec):
            disposition[str(g)] = "certified"
        else:
            disposition[str(g)] = "not certified"
    certified = [g for g in GS if disposition[str(g)] == "certified"]
    if not check_ok:
        selected, why = None, "unresolved: the model checks failed"
    elif not complete:
        selected, why = None, "unresolved: the grid is incomplete (an S1 cell is unresolved)"
    else:
        selected = min(certified) if certified else None
        why = None if selected else "no design certified"
    return {"rows": rows, "disposition": disposition, "grid_complete": complete,
            "check_ok": check_ok, "selected_G": selected,
            "criterion_1": "met" if selected else "not met",
            "criterion_1_reason": why}  # fmt: skip


def run_verify(check_path: Path, derive_path: Path, out: Path) -> dict:
    t_cpu = time.process_time()
    check = json.loads(check_path.read_text("utf-8"))
    derive = json.loads(derive_path.read_text("utf-8"))
    if derive["check_sha256"] != sha_file(check_path):
        raise SystemExit("refused: the derivation was not made from this check")
    _same_core(check, "check")
    _same_core(derive, "derivation")
    _pool_checked(check)
    tasks, meta = plan_verify(check, derive)
    with ProcessPoolExecutor(max_workers=WORKERS, initializer=_load_pool,
                             initargs=(str(POOL_FILE),)) as ex:  # fmt: skip
        results = list(ex.map(simulate, tasks))
    child = sum(r["cpu"] for r in results)
    res = {"schema": "refute-v0517-verify-3", "labels": LABELS, "provenance": provenance(),
           "check_sha256": sha_file(check_path), "derive_sha256": sha_file(derive_path),
           "K": K, "alpha_per_decision": ALPHA,
           **assemble_verify(meta, results, check["check_ok"]),
           "cpu_seconds_parent_plus_workers": time.process_time() - t_cpu + child}  # fmt: skip
    write_out(out, res)
    return res


def _fake_result(g: int, seed: int, passing: bool) -> dict:
    n = VERIFY_REPS
    tally = {"ideal_all": n if passing else 0, "n1_null": 0, "r1_red": 0, "ideal_null": n,
             "ideal_red": n, "ideal_cov": n}  # fmt: skip
    rho = dict.fromkeys(("planned_I", "planned_N1", "assessed_I", "assessed_N1"))
    return {"g": g, "seed": seed, "reps": n, "s1": None, "het_sd": 0.0, "tally": tally,
            "rho": rho, "design_effect": dict(rho), "rho_basis": RHO_BASIS}  # fmt: skip


def _toy_assembly(label: str) -> dict:
    """The verification's assembly on fabricated inputs with deterministic tallies (G = 20 fails,
    the other G pass): (a) complete grid, valid checks: G = 40 selected; (b) G = 60's S1
    unresolved: nobody selected although G = 40 is certified; (c) complete grid, failed checks:
    nobody selected; (d) a misaligned result list is refused. Each case's JSON round trip is
    compared in full. Writes and removes temporary files under .cache/v0517."""
    thr = {"c_N": 0, "c_R": 1, "D": 2.0, "c_L": 0}
    fake_derive = {"designs": {str(g): thr for g in GS}}
    expect = {"a": (True, 40, True), "b": (False, None, True), "c": (True, None, False)}
    out, ok = {}, True
    for case, (complete, selected, check_ok) in expect.items():
        s1 = {str(g): {"attained": True, "s1": [0.2, 0.5], "reason": None} for g in GS}
        if case == "b":
            s1["60"] = {"attained": False, "s1": None, "reason": "fabricated for the toy"}
        tasks, meta = plan_verify({"s1": s1}, fake_derive)
        results = [_fake_result(t[0], t[5], t[0] != 20) for t in tasks]
        asm = assemble_verify(meta, results, check_ok)
        path = ROOT / f".cache/v0517/selftest-{label}-assembly-{case}.json"
        write_out(path, asm)
        try:
            back = json.loads(path.read_text("utf-8"))
        finally:
            path.unlink()
        canon = json.loads(json.dumps(asm, default=str))
        good = (asm["grid_complete"] is complete and asm["selected_G"] == selected
                and asm["disposition"]["40"] == "certified"
                and asm["disposition"]["20"] == "not certified" and back == canon)  # fmt: skip
        ok = ok and good
        out[case] = {"tasks": len(tasks), "cells": len(meta), "grid_complete": asm["grid_complete"],
                     "selected_G": asm["selected_G"], "disposition": asm["disposition"],
                     "reason": asm["criterion_1_reason"], "round_trip": back == canon,
                     "as_expected": good}  # fmt: skip
    s1 = {str(g): {"attained": True, "s1": [0.2, 0.5], "reason": None} for g in GS}
    tasks, meta = plan_verify({"s1": s1}, fake_derive)
    results = [_fake_result(t[0], t[5], True) for t in tasks]
    results[0], results[1] = results[1], results[0]
    try:
        assemble_verify(meta, results, True)
        refused = False
    except SystemExit:
        refused = True
    out["d"] = {"misaligned_refused": refused}
    return {"cases": out, "ok": ok and refused}


def run_toy(label: str) -> dict:
    """Toy sizes on the self-test streams: the check (12 stars) with S1 at all four G, a derive
    (G = 20 at 200 replicates) through designs_from, a verify cell with S1 and S2, and the
    assembly on fabricated inputs. The toy pool is a temporary file, removed at the end. A gate:
    ``ok`` is false (exit 1) unless the model checks pass, S1 is attained at every G and the
    assembly behaves as expected."""
    t_cpu = time.process_time()
    sd.selftest_parts(label)  # refuses an undeclared or used label
    chk, arrays = run_check(None, label)
    pool_path = ROOT / f".cache/v0517/selftest-{label}.npz"
    save_pool(pool_path, arrays)
    s1_ok = all(chk["s1"][str(g)]["attained"] for g in GS)
    try:
        _load_pool(str(pool_path))
        der = simulate((20, "6h", False, None, 0.0, sd.selftest_seed(label, "mc/derive"), 200,
                        "derive", None, 100))  # fmt: skip
        designs = designs_from([der])
        thr = {k: designs["20"][k] for k in ("c_N", "c_R", "D", "c_L")}
        stress = tuple(chk["s1"]["20"]["s1"]) if s1_ok else (0.2, 0.5)
        ver = simulate((20, "6h", False, stress, 0.2, sd.selftest_seed(label, "mc/verify"), 200,
                        "verify", thr, 100))  # fmt: skip
    finally:
        pool_path.unlink()
    asm = _toy_assembly(label)
    gate = {"check_ok": chk["check_ok"], "s1_attained_all_G": s1_ok, "assembly_ok": asm["ok"]}
    return {"ok": all(gate.values()), "gate": gate, "d2f": chk["d2f"], "s1": chk["s1"],
            "toy_design": designs["20"], "toy_verify": _row(20, "toy", ver), "assembly": asm,
            "cpu_seconds_parent_plus_workers": time.process_time() - t_cpu
            + chk["cpu_seconds_parent_plus_workers"] + der["cpu"] + ver["cpu"]}  # fmt: skip


def run_timing(label: str, check_path: Path) -> dict:
    """One batch of 1,000 replicates per G and run type (derive; verify cell with the S1 mixture
    and S2; identity control) on the self-test streams, and balance() on each derive batch; the
    binding derive and verify CPU is projected from them (D1 revision 6, section 6)."""
    t_cpu = time.process_time()
    sd.selftest_parts(label)
    check = json.loads(check_path.read_text("utf-8"))
    _same_core(check, "check")
    _pool_checked(check)
    tasks = []
    for g, m in GS.items():
        thr = {"c_N": 10, "c_R": 50, "D": 2.5, "c_L": math.ceil(0.10 * g * m) - 1}
        kinds = ("derive", "verify", "control")
        ts = {k: sd.selftest_seed(label, f"timing/{g}/{k}") for k in kinds}
        tasks.append((g, "6h", False, None, 0.0, ts["derive"], 1000, "derive", None, 1000))
        tasks.append((g, "6h", False, (0.2, 0.5), 0.2, ts["verify"], 1000, "verify", thr, 1000))
        tasks.append((g, "6h", True, None, 0.0, ts["control"], 1000, "verify", thr, 1000))
    with ProcessPoolExecutor(max_workers=WORKERS, initializer=_load_pool,
                             initargs=(str(POOL_FILE),)) as ex:  # fmt: skip
        res = list(ex.map(simulate, tasks))
    per, bal_cpu = {}, {}
    for r, tk in zip(res, tasks, strict=True):
        kind = "derive" if tk[7] == "derive" else ("control" if tk[2] else "verify")
        per[f"{r['g']}/{kind}"] = r["cpu"]
        if kind == "derive":
            t0 = time.process_time()
            balance(r["counts"], r["g"] * GS[r["g"]])
            bal_cpu[str(r["g"])] = time.process_time() - t0
    scale_d, scale_v = DERIVE_REPS / 1000, VERIFY_REPS / 1000
    derive_worker = sum(per[f"{g}/derive"] for g in GS) * scale_d
    derive_balance = sum(bal_cpu.values()) * scale_d
    verify_worker = sum(5 * per[f"{g}/verify"] + per[f"{g}/control"] for g in GS) * scale_v
    parent = time.process_time() - t_cpu
    return {"per_batch_cpu": per, "balance_cpu": bal_cpu,
            "derive_worker_projection_s": derive_worker,
            "derive_balance_projection_s": derive_balance,
            "verify_worker_projection_s": verify_worker,
            "parent_cpu_s": parent}  # fmt: skip


def main() -> int:
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "selftest":
        r = run_toy(a[1])
        print(json.dumps(r, default=str))
        return 0 if r["ok"] else 1
    if len(a) == 2 and a[0] == "check":
        r, _ = run_check(Path(a[1]), None)
        s1 = {g: {k: v.get(k) for k in ("attained", "s1", "reason")}
              for g, v in r["s1"].items() if g != "enclosure"}  # fmt: skip
        print(json.dumps({"check_ok": r["check_ok"], "s1": s1}))
        return 0
    if len(a) == 3 and a[0] == "timing":
        print(json.dumps(run_timing(a[1], Path(a[2]))))
        return 0
    if len(a) == 3 and a[0] == "derive":
        r = run_derive(Path(a[1]), Path(a[2]))
        print(json.dumps({"designs": {g: {k: d[k] for k in ("c_N", "c_R", "D", "c_L")}
                                      for g, d in r["designs"].items()}}))  # fmt: skip
        return 0
    if len(a) == 4 and a[0] == "verify":
        r = run_verify(Path(a[1]), Path(a[2]), Path(a[3]))
        print(json.dumps({"disposition": r["disposition"], "selected_G": r["selected_G"],
                          "criterion_1_reason": r["criterion_1_reason"]}))  # fmt: skip
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
