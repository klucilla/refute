"""v0.5.17: the model check, the derivation and the verification of #224's real-noise gates (the
charter, sections 3 and 4; the D1 record ``docs/validation/v0.5.17/d1/d1-record.md``, revision 2,
fixes every choice).

    sim17.py selftest <label>                       # toy sizes, self-test streams; writes no record
    sim17.py check <check.json>                     # pool, model checks, S1's calibration
    sim17.py timing <label> <check.json>            # one batch per G and run type; the forecast
    sim17.py derive <check.json> <derive.json>      # balanced thresholds on v0517-derive
    sim17.py verify <check.json> <derive.json> <verify.json>  # verification, control, heterogeneity

Labels: exploratory, method_status: not_validated, and the two carried labels. Synthetic only.
Outputs are created exclusively (an existing output refuses the run). Geometry, contrasts,
covariances and the d2f checks are v0.5.16's (``docs/validation/v0.5.16/tools/d2_sim.py``,
imported); every executed source file's SHA-256, the interpreter and the numpy and scipy versions
are recorded (``provenance()``).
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
S1_TARGET, S1_TOL = 4.0, 0.01
S1_KNOTS = (2001, 8001, 32001, 128001)  # the table of |r| in [0, 1], refined in this order
S1_SCAN = 100  # lambda = 0, 0.01, ..., 0.99, then bisection inside the first bracket
S1_TABLE_TOL = 1e-14  # monotonicity tolerance of the table; each bound widened by it
T_I, T_N1 = 3.0, 3.0 / math.sqrt(1.5)
DERIVE_REPS, VERIFY_REPS = 10_000, 20_000
DECISION_CELLS = ("white", "6h", "6h-S1", "6h-S2")
CORE = [
    "docs/validation/v0.5.17/tools/sim17.py",
    "docs/validation/v0.5.17/tools/seeds17.py",
    "docs/validation/v0.5.16/tools/d2_sim.py",
    "docs/validation/v0.5.16/tools/seeds.py",
    "src/refute/packs/tess/screen_d5.py",
    "src/refute/packs/tess/synthetic.py",
]


def sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def provenance() -> dict:
    """The core files' SHA-256, every loaded module file of the repository (outside .venv), the
    interpreter and the numpy and scipy versions."""
    import refute.packs.tess.screen_d5  # noqa: F401, PLC0415
    import refute.packs.tess.synthetic  # noqa: F401, PLC0415

    venv = ROOT / ".venv"
    mods = {}
    for mod in list(sys.modules.values()):
        f = getattr(mod, "__file__", None)
        if not f:
            continue
        p = Path(f).resolve()
        if p.suffix == ".py" and p.is_relative_to(ROOT) and not p.is_relative_to(venv):
            mods[p.relative_to(ROOT).as_posix()] = sha_file(p)
    return {"core": {c: sha_file(ROOT / c) for c in CORE}, "modules": dict(sorted(mods.items())),
            "python": sys.version, "numpy": np.__version__, "scipy": scipy.__version__}  # fmt: skip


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


# --- S1: the calibration of the common factor (D1 revision 2, section 2) ------------------------


def p11_table(t: float, n: int) -> dict:
    """P(|X| > t, |Y| > t) for a standard bivariate normal with correlation r, at |r| = n equally
    spaced knots of [0, 1] (the probability is even in r and nondecreasing in |r|, Sidak 1968).
    Ends exact: p^2 at 0, p at 1. Interior knots by scipy's deterministic bivariate path."""
    p = 2.0 * float(stats.norm.sf(t))
    knots = np.linspace(0.0, 1.0, n)
    tab = np.empty(n)
    tab[0], tab[-1] = p * p, p

    def at(r: float) -> float:
        mvn = stats.multivariate_normal(mean=[0.0, 0.0], cov=[[1.0, r], [r, 1.0]])
        same = mvn.cdf([np.inf, np.inf], lower_limit=[t, t])
        cross = mvn.cdf([np.inf, -t], lower_limit=[t, -np.inf])
        return 2.0 * float(same + cross)

    for i in range(1, n - 1):
        tab[i] = at(float(knots[i]))
    zero_err = abs(at(0.0) - p * p)
    monotone = bool(np.all(np.diff(tab) >= -S1_TABLE_TOL))
    return {"t": t, "p": p, "knots": knots, "tab": tab, "zero_err": zero_err,
            "monotone": monotone}  # fmt: skip


def rho_bounds(r: np.ndarray, lam: float, tb: dict) -> tuple[float, float, float]:
    """(lower, interpolated, upper) of the mean null-indicator correlation over the pairs r after
    the factor lambda; the bounds take the neighbouring knots (monotone in |r|)."""
    a = np.clip(np.abs((1.0 - lam) * r + lam), 0.0, 1.0)
    knots, tab, p = tb["knots"], tb["tab"], tb["p"]
    j = np.clip(np.searchsorted(knots, a, side="right") - 1, 0, knots.size - 2)
    lo = float(np.mean(tab[j])) - S1_TABLE_TOL
    hi = float(np.mean(tab[j + 1])) + S1_TABLE_TOL
    mid = float(np.mean(np.interp(a, knots, tab)))
    den = p * (1.0 - p)
    return (lo - p * p) / den, (mid - p * p) / den, (hi - p * p) / den


def _calibrate_one(r: np.ndarray, ti: dict, tn: dict) -> dict:
    b_i, b_n = rho_bounds(r, 0.0, ti), rho_bounds(r, 0.0, tn)
    row = {"rho_I_base": b_i, "rho_N1_base": b_n}
    if not (ti["monotone"] and tn["monotone"]):
        return {**row, "attained": False, "reason": "the tail table is not monotone"}
    if min(b_i[0], b_n[0]) <= 0:
        return {**row, "attained": False, "reason": "the base rho is not positive"}

    def ratios(lam: float) -> dict:
        ri, rn = rho_bounds(r, lam, ti), rho_bounds(r, lam, tn)
        return {"I": (ri[0] / b_i[2], ri[1] / b_i[1], ri[2] / b_i[0]),
                "N1": (rn[0] / b_n[2], rn[1] / b_n[1], rn[2] / b_n[0])}  # fmt: skip

    def f(lam: float) -> float:
        x = ratios(lam)
        return min(x["I"][1], x["N1"][1])

    scan = [f(k / S1_SCAN) for k in range(S1_SCAN)]
    row["scan_monotone"] = bool(all(b >= a for a, b in zip(scan, scan[1:], strict=False)))
    first = next((k for k, v in enumerate(scan) if v >= S1_TARGET), None)
    if first is None:
        return {**row, "attained": False, "reason": "4x not reached for lambda < 1"}
    lo, hi = (first - 1) / S1_SCAN, first / S1_SCAN
    if first > 0:
        for _ in range(40):
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if f(mid) < S1_TARGET else (lo, mid)
    lam = hi
    x = ratios(lam)
    floor_ok = min(x["I"][0], x["N1"][0]) >= S1_TARGET - S1_TOL
    weak_ok = min(x["I"][2], x["N1"][2]) <= S1_TARGET + S1_TOL
    ok = bool(floor_ok and weak_ok)
    return {**row, "lambda": lam, "ratio_I": x["I"], "ratio_N1": x["N1"], "attained": ok,
            "reason": None if ok else "the bounds do not establish attainment"}  # fmt: skip


def calibrate_s1(corr6: np.ndarray, exhausted: np.ndarray) -> dict:
    """Per G: one lambda (D1 revision 2, the floor reading): both ratios at least 4 and the weaker
    within 0.01 of 4, established by the interpolation bounds; the table refined while not."""
    out, tables = {}, {}
    pairs = {}
    for g, m in GS.items():
        iu = np.triu_indices(m, 1)
        keep = ~(exhausted[:, :m][:, iu[0]] | exhausted[:, :m][:, iu[1]])
        pairs[g] = corr6[:, :m, :m][:, iu[0], iu[1]][keep]
    for g, m in GS.items():
        tries = []
        for n in S1_KNOTS:
            if n not in tables:
                tables[n] = (p11_table(T_I, n), p11_table(T_N1, n))
            ti, tn = tables[n]
            res = _calibrate_one(pairs[g], ti, tn)
            tries.append({"knots": n, **res})
            if res["attained"] or res.get("reason") in (
                "the base rho is not positive",
                "4x not reached for lambda < 1",
            ):
                break
        last = tries[-1]
        out[str(g)] = {"m": m, "pairs": int(pairs[g].size), "attained": last["attained"],
                       "lambda": last.get("lambda") if last["attained"] else None,
                       "reason": last.get("reason"), "tries": tries}  # fmt: skip
    out["tables"] = {str(n): {"zero_err_I": tables[n][0]["zero_err"],
                              "zero_err_N1": tables[n][1]["zero_err"],
                              "monotone_I": tables[n][0]["monotone"],
                              "monotone_N1": tables[n][1]["monotone"]}
                     for n in tables}  # fmt: skip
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


def simulate(args: tuple) -> dict:
    """One run type for one G: counts per class (mode 'derive') or gate tallies ('verify')."""
    t_cpu = time.process_time()
    g, scen, identity, lam, het_sd, seed, reps, mode, thr, batch = args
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
        if lam:
            u = rng.standard_normal((b, n_star, 1))
            z = math.sqrt(1.0 - lam) * z + math.sqrt(lam) * u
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
    out = {"g": g, "scen": scen, "identity": identity, "lam": lam, "het_sd": het_sd, "reps": reps,
           "rho": rho, "design_effect": deff,
           "rho_basis": {"planned": "rows planned (a lost row counts as a non-rejection)",
                         "assessed": "pairs of assessed rows within a star"},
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
    res = {"schema": "refute-v0517-check-2", "labels": LABELS, "selftest": label,
           "provenance": provenance(),
           "pool": {"stars": n_pool, "slots": n_slots,
                    "exhausted": int(arrays["exhausted"].sum())},  # fmt: skip
           "d2f": {"contrast": fa, "covariance": fb, "ok": d2f_ok}, "s1": s1,
           "check_ok": d2f_ok}  # fmt: skip
    if not toy:
        save_pool(POOL_FILE, arrays)
        res["pool_file"] = POOL_FILE.relative_to(ROOT).as_posix()
        res["pool_sha256"] = sha_file(POOL_FILE)
    res["cpu_seconds"] = time.process_time() - t_cpu + child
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
    tasks = [(g, "6h", False, 0.0, 0.0, sd.seed("v0517-derive", f"derive/{g}"), DERIVE_REPS,
              "derive", None, 1000) for g in GS]  # fmt: skip
    with ProcessPoolExecutor(max_workers=WORKERS, initializer=_load_pool,
                             initargs=(str(POOL_FILE),)) as ex:  # fmt: skip
        results = list(ex.map(simulate, tasks))
    child = sum(r["cpu"] for r in results)
    res = {"schema": "refute-v0517-derive-2", "labels": LABELS, "provenance": provenance(),
           "check_sha256": sha_file(check_path), "reps_per_G": DERIVE_REPS, "eps": EPS,
           "designs": designs_from(results),
           "cpu_seconds": time.process_time() - t_cpu + child}  # fmt: skip
    write_out(out, res)
    return res


def _row(g: int, name: str, r: dict) -> dict:
    n, tl = r["reps"], r["tally"]
    row = {"G": g, "cell": name, "reps": n, "lam": r["lam"], "het_sd": r["het_sd"], "tally": tl,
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
    """The verification, control and heterogeneity tasks and their cells, in order (pure)."""
    tasks, meta = [], []
    for g in GS:
        thr = {k: derive["designs"][str(g)][k] for k in ("c_N", "c_R", "D", "c_L")}
        s1 = check["s1"][str(g)]
        lam = s1["lambda"] if s1["attained"] else None
        cells = [("white", "white", 0.0, 0.0), ("6h", "6h", 0.0, 0.0),
                 ("6h-S1", "6h", lam, 0.0), ("6h-S2", "6h", 0.0, 0.2)]  # fmt: skip
        for name, scen, lm, het in cells:
            if lm is None:
                meta.append((g, name, f"unresolved: S1 not attained ({s1['reason']})"))
                continue
            tasks.append((g, scen, False, lm, het, sd.seed("v0517-verify", f"verify/{g}/{name}"),
                          VERIFY_REPS, "verify", thr, 1000))  # fmt: skip
            meta.append((g, name, None))
        tasks.append((g, "6h", True, 0.0, 0.0, sd.seed("v0517-control", f"control/{g}"),
                      VERIFY_REPS, "verify", thr, 1000))  # fmt: skip
        meta.append((g, "control", None))
        tasks.append((g, "6h", False, 0.0, 0.1, sd.seed("v0517-het", f"het/{g}"),
                      VERIFY_REPS, "verify", thr, 1000))  # fmt: skip
        meta.append((g, "het-0.1", None))
    return tasks, meta


def assemble_verify(meta: list, results: list[dict], check_ok: bool) -> dict:
    """Rows, dispositions, the grid's completeness and the selection (pure; the toy exercises
    it with an unresolved cell)."""
    it = iter(results)
    rows = []
    for g, name, why in meta:
        if why:
            rows.append({"G": g, "cell": name, "status": why})
            continue
        r = next(it, None)
        if r is None or r["g"] != g:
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
    res = {"schema": "refute-v0517-verify-2", "labels": LABELS, "provenance": provenance(),
           "check_sha256": sha_file(check_path), "derive_sha256": sha_file(derive_path),
           "K": K, "alpha_per_decision": ALPHA,
           **assemble_verify(meta, results, check["check_ok"]),
           "cpu_seconds": time.process_time() - t_cpu + child}  # fmt: skip
    write_out(out, res)
    return res


def _toy_assembly(label: str, chk: dict, der: dict, ver: dict) -> dict:
    """Exercise the derivation's and the verification's assembly and the JSON round trip on
    fabricated inputs (every task answered by the one toy verify result, relabelled per G):
    once with every S1 attained, once with G = 60's S1 unresolved. Writes and removes two
    temporary files under .cache/v0517."""
    designs = designs_from([der])
    fake_derive = {"designs": {str(g): designs["20"] for g in GS}}
    out = {}
    for case, bad in (("all-attained", None), ("g60-unresolved", "60")):
        s1 = {str(g): {"attained": True, "lambda": chk["s1"]["20"]["lambda"] or 0.0,
                       "reason": None} for g in GS}  # fmt: skip
        if bad:
            s1[bad] = {"attained": False, "lambda": None, "reason": "fabricated for the toy"}
        tasks, meta = plan_verify({"s1": s1}, fake_derive)
        results = [{**ver, "g": t[0]} for t in tasks]
        asm = assemble_verify(meta, results, True)
        path = ROOT / f".cache/v0517/selftest-{label}-{case}.json"
        write_out(path, {"designs": designs, **asm})
        try:
            back = json.loads(path.read_text("utf-8"))
        finally:
            path.unlink()
        out[case] = {"tasks": len(tasks), "cells": len(meta), "rows": len(back["rows"]),
                     "grid_complete": back["grid_complete"], "selected_G": back["selected_G"],
                     "disposition": back["disposition"],
                     "criterion_1_reason": back["criterion_1_reason"],
                     "round_trip": back["disposition"] == asm["disposition"]
                     and back["selected_G"] == asm["selected_G"]}  # fmt: skip
    return out


def run_toy(label: str) -> dict:
    """Toy sizes on the self-test streams: the check (12 stars), a derive (G = 20 at 200
    replicates), a verify cell and the assembly on fabricated inputs; the toy pool is a
    temporary file, removed at the end."""
    t_cpu = time.process_time()
    sd.selftest_parts(label)  # refuses an undeclared or used label
    chk, arrays = run_check(None, label)
    pool_path = ROOT / f".cache/v0517/selftest-{label}.npz"
    save_pool(pool_path, arrays)
    try:
        _load_pool(str(pool_path))
        der = simulate((20, "6h", False, 0.0, 0.0, sd.selftest_seed(label, "mc/derive"), 200,
                        "derive", None, 100))  # fmt: skip
        bal = balance(der["counts"], 2000)
        thr = {"c_N": bal["null"]["c_N"], "c_R": bal["red"]["c_R"], "D": bal["red"]["D"],
               "c_L": bal["c_L"]}  # fmt: skip
        lam = chk["s1"]["20"]["lambda"] or 0.0
        ver = simulate((20, "6h", False, lam, 0.2, sd.selftest_seed(label, "mc/verify"), 200,
                        "verify", thr, 100))  # fmt: skip
    finally:
        pool_path.unlink()
    return {"check_ok": chk["check_ok"], "d2f": chk["d2f"], "s1": chk["s1"], "toy_thr": thr,
            "toy_null": bal["null"], "toy_red": bal["red"], "toy_verify": _row(20, "toy", ver),
            "assembly": _toy_assembly(label, chk, der, ver),
            "cpu_seconds": time.process_time() - t_cpu + chk["cpu_seconds"] + der["cpu"]
            + ver["cpu"]}  # fmt: skip


def run_timing(label: str, check_path: Path) -> dict:
    """One batch of 1,000 replicates per G and run type (derive; verify cell with S1 and S2;
    identity control) on the self-test streams, and balance() on each derive batch; the binding
    derive and verify CPU is projected from them (D1 revision 2, section 6)."""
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
        tasks.append((g, "6h", False, 0.0, 0.0, ts["derive"], 1000, "derive", None, 1000))
        tasks.append((g, "6h", False, 0.05, 0.2, ts["verify"], 1000, "verify", thr, 1000))
        tasks.append((g, "6h", True, 0.0, 0.0, ts["control"], 1000, "verify", thr, 1000))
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
            "parent_cpu_s": parent,
            "reported_cpu_s": parent + sum(r["cpu"] for r in res)}  # fmt: skip


def main() -> int:
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "selftest":
        print(json.dumps(run_toy(a[1]), default=str))
        return 0
    if len(a) == 2 and a[0] == "check":
        r, _ = run_check(Path(a[1]), None)
        s1 = {g: {k: v.get(k) for k in ("attained", "lambda", "reason")}
              for g, v in r["s1"].items() if g != "tables"}  # fmt: skip
        print(json.dumps({"check_ok": r["check_ok"], "s1": s1, "cpu_seconds": r["cpu_seconds"]}))
        return 0
    if len(a) == 3 and a[0] == "timing":
        print(json.dumps(run_timing(a[1], Path(a[2]))))
        return 0
    if len(a) == 3 and a[0] == "derive":
        r = run_derive(Path(a[1]), Path(a[2]))
        print(json.dumps({"designs": {g: {k: d[k] for k in ("c_N", "c_R", "D", "c_L")}
                                      for g, d in r["designs"].items()},
                          "cpu_seconds": r["cpu_seconds"]}))  # fmt: skip
        return 0
    if len(a) == 4 and a[0] == "verify":
        r = run_verify(Path(a[1]), Path(a[2]), Path(a[3]))
        print(json.dumps({"disposition": r["disposition"], "selected_G": r["selected_G"],
                          "criterion_1_reason": r["criterion_1_reason"],
                          "cpu_seconds": r["cpu_seconds"]}))  # fmt: skip
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
