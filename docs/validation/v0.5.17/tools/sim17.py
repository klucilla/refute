"""v0.5.17: the model check, the derivation and the verification of #224's real-noise gates (the
charter, sections 3 and 4; the D1 record ``docs/validation/v0.5.17/d1/d1-record.md`` fixes every
choice).

    sim17.py selftest <label>                       # toy sizes, self-test streams; writes nothing
    sim17.py check <check.json>                     # pool, model checks, S1's calibration
    sim17.py timing <label> <check.json>            # one batch per G and run type; writes nothing
    sim17.py derive <check.json> <derive.json>      # balanced thresholds on v0517-derive
    sim17.py verify <check.json> <derive.json> <verify.json>  # verification, control, heterogeneity

Labels: exploratory, method_status: not_validated, and the two carried labels. Synthetic only.
Outputs are created exclusively (an existing output refuses the run). Geometry, contrasts,
covariances and the d2f checks are v0.5.16's (``docs/validation/v0.5.16/tools/d2_sim.py``,
imported, its SHA-256 recorded).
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
T_I, T_N1 = 3.0, 3.0 / math.sqrt(1.5)
DERIVE_REPS, VERIFY_REPS = 10_000, 20_000


def sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def tool_shas() -> dict:
    files = [HERE / "sim17.py", HERE / "seeds17.py", Path(v16.__file__)]
    return {f.relative_to(ROOT).as_posix(): sha_file(f) for f in files}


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


# --- S1: the exact calibration of the common factor --------------------------------------------


def p11_grid(t: float, grid: np.ndarray) -> np.ndarray:
    out = np.empty(grid.size)
    for i, r in enumerate(grid):
        mvn = stats.multivariate_normal(mean=[0.0, 0.0], cov=[[1.0, r], [r, 1.0]])
        same = mvn.cdf([np.inf, np.inf], lower_limit=[t, t])
        cross = mvn.cdf([np.inf, -t], lower_limit=[t, -np.inf])
        out[i] = 2.0 * (same + cross)
    return out


def indicator_rho(r: np.ndarray, lam: float, t: float, grid, table) -> float:
    p = 2.0 * float(stats.norm.sf(t))
    rr = (1.0 - lam) * r + lam
    p11 = float(np.mean(np.interp(rr, grid, table)))
    return (p11 - p * p) / (p * (1.0 - p))


def calibrate_s1(corr6: np.ndarray, exhausted: np.ndarray) -> dict:
    """Per G: lambda with min(rho_I ratio, rho_N1 ratio) = 4 (tolerance 0.01), by bisection on
    the exact bivariate tail probability averaged over the pool's within-star pairs."""
    grid = np.linspace(-0.999, 0.999, 2001)
    tab_i, tab_n1 = p11_grid(T_I, grid), p11_grid(T_N1, grid)
    out = {}
    for g, m in GS.items():
        iu = np.triu_indices(m, 1)
        keep = ~(exhausted[:, :m][:, iu[0]] | exhausted[:, :m][:, iu[1]])
        r = corr6[:, :m, :m][:, iu[0], iu[1]][keep]
        b_i, b_n1 = (
            indicator_rho(r, 0.0, T_I, grid, tab_i),
            indicator_rho(r, 0.0, T_N1, grid, tab_n1),
        )
        row = {"m": m, "pairs": int(r.size), "rho_I_base": b_i, "rho_N1_base": b_n1}
        if b_i <= 0 or b_n1 <= 0:
            out[str(g)] = {**row, "attained": False, "reason": "base rho not positive"}
            continue

        def ratio(lam: float) -> float:
            ri = indicator_rho(r, lam, T_I, grid, tab_i) / b_i  # noqa: B023
            rn = indicator_rho(r, lam, T_N1, grid, tab_n1) / b_n1  # noqa: B023
            return min(ri, rn)

        lo, hi = 0.0, 0.9
        if ratio(hi) < S1_TARGET:
            out[str(g)] = {**row, "attained": False, "reason": "4x not reached at lambda 0.9"}
            continue
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if ratio(mid) < S1_TARGET else (lo, mid)
        lam = hi
        ri = indicator_rho(r, lam, T_I, grid, tab_i) / b_i
        rn = indicator_rho(r, lam, T_N1, grid, tab_n1) / b_n1
        ok = abs(min(ri, rn) - S1_TARGET) <= S1_TOL
        out[str(g)] = {**row, "lambda": lam, "ratio_I": ri, "ratio_N1": rn, "attained": ok}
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
        null_sum += int(si.sum())
        null_n1_sum += int(sn.sum())
        pair_same += float((si * (si - 1)).sum())
        pair_n1 += float((sn * (sn - 1)).sum())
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

    def rho(total: int, same: float) -> float | None:
        p = total / rows
        p11 = same / pairs if pairs else None
        return (p11 - p * p) / (p * (1 - p)) if p11 is not None and 0 < p < 1 else None

    out = {"g": g, "scen": scen, "identity": identity, "lam": lam, "het_sd": het_sd, "reps": reps,
           "rho_I": rho(null_sum, pair_same), "rho_N1": rho(null_n1_sum, pair_n1),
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


def run_check(out: Path | None, label: str | None) -> dict:
    t_cpu = time.process_time()
    toy = label is not None
    n_pool, n_slots = (12, 100) if toy else (sd.POOL, 100)
    if toy:
        seeds = [sd.seed("v0517-selftest", f"selftest/{label}/pool") + i for i in range(n_pool)]
    else:
        seeds = [sd.seed("v0517-derive", f"pool/{i}") for i in range(n_pool)]
    child = 0.0
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        arrays, pool = build_pool(seeds, n_slots, ex)
        child += sum(p["cpu"] for p in pool)
        stars = [{"idx": p["idx"], "slots": p["slots"]} for p in pool[:10]]
        names = {"white": "white", "6h": "ar1-0.001-6h"}
        cs = (lambda k, sc: sd.seed("v0517-selftest", f"selftest/{label}/check") + len(k) + len(sc)
              ) if toy else (lambda k, sc: sd.seed("v0517-derive", f"check/{k}/{sc}"))  # fmt: skip
        fa = list(ex.map(v16.d2f_contrast, [(stars, names[s], cs("contrast", s)) for s in SCEN]))
        reps = 200 if toy else 2000
        fb = list(ex.map(v16.d2f_covariance,
                         [(stars, names[s], cs("covariance", s), reps) for s in SCEN]))  # fmt: skip
        child += sum(x["cpu"] for x in fa + fb)
    s1 = calibrate_s1(arrays["6h"], arrays["exhausted"])
    d2f_ok = all(x["ok"] for x in fa) and all(x["ok"] for x in fb) and len(fa) == len(fb) == 2
    res = {"schema": "refute-v0517-check-1", "labels": LABELS, "selftest": label,
           "tool_sha256": tool_shas(),
           "pool": {"stars": n_pool, "slots": n_slots,
                    "exhausted": int(arrays["exhausted"].sum())},  # fmt: skip
           "d2f": {"contrast": fa, "covariance": fb, "ok": d2f_ok}, "s1": s1,
           "check_ok": d2f_ok}  # fmt: skip
    if not toy:
        POOL_FILE.parent.mkdir(parents=True, exist_ok=True)
        if POOL_FILE.exists():
            raise SystemExit(f"refused: {POOL_FILE} exists")
        np.savez(POOL_FILE, **arrays)
        res["pool_file"] = POOL_FILE.relative_to(ROOT).as_posix()
        res["pool_sha256"] = sha_file(POOL_FILE)
    res["cpu_seconds"] = time.process_time() - t_cpu + child
    if out is not None:
        write_out(out, res)
    return res


def _pool_checked(check: dict) -> None:
    if sha_file(POOL_FILE) != check["pool_sha256"]:
        raise SystemExit("refused: the pool file differs from the check's record")


def run_derive(check_path: Path, out: Path) -> dict:
    t_cpu = time.process_time()
    check = json.loads(check_path.read_text("utf-8"))
    _pool_checked(check)
    tasks = [(g, "6h", False, 0.0, 0.0, sd.seed("v0517-derive", f"derive/{g}"), DERIVE_REPS,
              "derive", None, 1000) for g in GS]  # fmt: skip
    with ProcessPoolExecutor(max_workers=WORKERS, initializer=_load_pool,
                             initargs=(str(POOL_FILE),)) as ex:  # fmt: skip
        results = list(ex.map(simulate, tasks))
    child = sum(r["cpu"] for r in results)
    designs = {}
    for r in results:
        g = r["g"]
        n_rows = g * GS[g]
        bal = balance(r["counts"], n_rows)
        designs[str(g)] = {"G": g, "m": GS[g], "N": n_rows, "c_N": bal["null"]["c_N"],
                           "c_R": bal["red"]["c_R"], "D": bal["red"]["D"], "c_L": bal["c_L"],
                           "null": bal["null"], "red": bal["red"],
                           "class_samples": bal["class_samples"],
                           "rho_I": r["rho_I"], "rho_N1": r["rho_N1"]}  # fmt: skip
    res = {"schema": "refute-v0517-derive-1", "labels": LABELS, "tool_sha256": tool_shas(),
           "check_sha256": sha_file(check_path), "reps_per_G": DERIVE_REPS, "eps": EPS,
           "designs": designs,
           "cpu_seconds": time.process_time() - t_cpu + child}  # fmt: skip
    write_out(out, res)
    return res


def run_verify(check_path: Path, derive_path: Path, out: Path) -> dict:
    t_cpu = time.process_time()
    check = json.loads(check_path.read_text("utf-8"))
    _pool_checked(check)
    derive = json.loads(derive_path.read_text("utf-8"))
    tasks, meta = [], []
    for g in GS:
        thr = {k: derive["designs"][str(g)][k] for k in ("c_N", "c_R", "D", "c_L")}
        s1 = check["s1"][str(g)]
        lam = s1.get("lambda", 0.0) if s1.get("attained") else None
        cells = [("white", "white", False, 0.0, 0.0), ("6h", "6h", False, 0.0, 0.0),
                 ("6h-S1", "6h", False, lam, 0.0), ("6h-S2", "6h", False, 0.0, 0.2)]  # fmt: skip
        for name, scen, ident, lm, het in cells:
            if lm is None:
                meta.append((g, name, "unresolved: S1 not attained"))
                continue
            tasks.append((g, scen, ident, lm, het, sd.seed("v0517-verify", f"verify/{g}/{name}"),
                          VERIFY_REPS, "verify", thr, 1000))  # fmt: skip
            meta.append((g, name, None))
        tasks.append((g, "6h", True, 0.0, 0.0, sd.seed("v0517-control", f"control/{g}"),
                      VERIFY_REPS, "verify", thr, 1000))  # fmt: skip
        meta.append((g, "control", None))
        tasks.append((g, "6h", False, 0.0, 0.1, sd.seed("v0517-het", f"het/{g}"),
                      VERIFY_REPS, "verify", thr, 1000))  # fmt: skip
        meta.append((g, "het-0.1", None))
    with ProcessPoolExecutor(max_workers=WORKERS, initializer=_load_pool,
                             initargs=(str(POOL_FILE),)) as ex:  # fmt: skip
        results = list(ex.map(simulate, tasks))
    child = sum(r["cpu"] for r in results)
    it = iter(results)
    rows = []
    for g, name, why in meta:
        if why:
            rows.append({"G": g, "cell": name, "status": why})
            continue
        r = next(it)
        n, tl = r["reps"], r["tally"]
        row = {"G": g, "cell": name, "reps": n, "lam": r["lam"], "het_sd": r["het_sd"],
               "ideal_all": tl["ideal_all"] / n, "ideal_all_lower": cp_lower(tl["ideal_all"], n),
               "n1_null": tl["n1_null"] / n, "n1_null_upper": cp_upper(tl["n1_null"], n),
               "r1_red": tl["r1_red"] / n, "r1_red_upper": cp_upper(tl["r1_red"], n),
               "ideal_null": tl["ideal_null"] / n, "ideal_red": tl["ideal_red"] / n,
               "ideal_cov": tl["ideal_cov"] / n,
               "rho_I": r["rho_I"], "rho_N1": r["rho_N1"]}  # fmt: skip
        row["holds"] = (row["ideal_all_lower"] >= 0.95 and row["n1_null_upper"] <= DEFECT
                        and row["r1_red_upper"] <= DEFECT)  # fmt: skip
        row["decision"] = name in ("white", "6h", "6h-S1", "6h-S2")
        rows.append(row)
    disposition = {}
    for g in GS:
        dec = [x for x in rows if x["G"] == g and x["cell"] in ("white", "6h", "6h-S1", "6h-S2")]
        if any("status" in x for x in dec):
            disposition[str(g)] = "unresolved (S1 not attained)"
        elif all(x["holds"] for x in dec):
            disposition[str(g)] = "certified"
        else:
            disposition[str(g)] = "not certified"
    certified = [g for g in GS if disposition[str(g)] == "certified"]
    selected = min(certified) if certified and check["check_ok"] else None
    res = {"schema": "refute-v0517-verify-1", "labels": LABELS, "tool_sha256": tool_shas(),
           "check_sha256": sha_file(check_path), "derive_sha256": sha_file(derive_path),
           "K": K, "alpha_per_decision": ALPHA, "rows": rows, "disposition": disposition,
           "check_ok": check["check_ok"], "selected_G": selected,
           "criterion_1": "met" if selected else "not met",
           "cpu_seconds": time.process_time() - t_cpu + child}  # fmt: skip
    write_out(out, res)
    return res


def run_toy(label: str) -> dict:
    """Toy sizes on the self-test streams: the check (12 stars), a derive (G = 20 at 200
    replicates) and a verify cell; writes nothing."""
    t_cpu = time.process_time()
    chk = run_check(None, label)
    pool_path = ROOT / f".cache/v0517/selftest-{label}.npz"
    with ProcessPoolExecutor(max_workers=2) as ex:
        arrays, _ = build_pool([sd.seed("v0517-selftest", f"selftest/{label}/pool") + i
                                for i in range(12)], 100, ex)  # fmt: skip
    np.savez(pool_path, **arrays)
    try:
        _load_pool(str(pool_path))
        mc = sd.seed("v0517-selftest", f"selftest/{label}/mc")
        der = simulate((20, "6h", False, 0.0, 0.0, mc, 200, "derive", None, 100))
        bal = balance(der["counts"], 2000)
        thr = {"c_N": bal["null"]["c_N"], "c_R": bal["red"]["c_R"], "D": bal["red"]["D"],
               "c_L": bal["c_L"]}  # fmt: skip
        ver = simulate((20, "6h", False, chk["s1"]["20"].get("lambda", 0.0), 0.2, mc + 1, 200,
                        "verify", thr, 100))  # fmt: skip
    finally:
        pool_path.unlink()
    return {"check_ok": chk["check_ok"], "d2f": chk["d2f"], "s1": chk["s1"], "toy_thr": thr,
            "toy_null": bal["null"], "toy_red": bal["red"], "toy_verify": ver["tally"],
            "cpu_seconds": time.process_time() - t_cpu + chk["cpu_seconds"] + der["cpu"]
            + ver["cpu"]}  # fmt: skip


def run_timing(label: str, check_path: Path) -> dict:
    """One batch of 1,000 replicates per G and run type (derive; verify cell; identity control),
    on the self-test stream; projects the binding derive and verify CPU from them."""
    t_cpu = time.process_time()
    check = json.loads(check_path.read_text("utf-8"))
    _pool_checked(check)
    base = sd.seed("v0517-selftest", f"selftest/{label}/mc")
    thr = {"c_N": 10, "c_R": 50, "D": 2.5, "c_L": 199}
    tasks = []
    for i, g in enumerate(GS):
        tasks.append((g, "6h", False, 0.0, 0.0, base + 10 * i, 1000, "derive", None, 1000))
        tasks.append((g, "6h", False, 0.05, 0.2, base + 10 * i + 1, 1000, "verify", thr, 1000))
        tasks.append((g, "6h", True, 0.0, 0.0, base + 10 * i + 2, 1000, "verify", thr, 1000))
    with ProcessPoolExecutor(max_workers=WORKERS, initializer=_load_pool,
                             initargs=(str(POOL_FILE),)) as ex:  # fmt: skip
        res = list(ex.map(simulate, tasks))
    per = {}
    for r, tk in zip(res, tasks, strict=True):
        kind = "derive" if tk[7] == "derive" else ("control" if tk[2] else "verify")
        per[f"{r['g']}/{kind}"] = r["cpu"]
    derive_proj = sum(per[f"{g}/derive"] * DERIVE_REPS / 1000 for g in GS)
    verify_proj = sum((5 * per[f"{g}/verify"] + per[f"{g}/control"]) * VERIFY_REPS / 1000
                      for g in GS)  # fmt: skip
    return {"per_batch_cpu": per, "derive_projection_cpu_s": derive_proj,
            "verify_projection_cpu_s": verify_proj,
            "cpu_seconds": time.process_time() - t_cpu + sum(r["cpu"] for r in res)}  # fmt: skip


def main() -> int:
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "selftest":
        print(json.dumps(run_toy(a[1]), default=str))
        return 0
    if len(a) == 2 and a[0] == "check":
        r = run_check(Path(a[1]), None)
        print(
            json.dumps({"check_ok": r["check_ok"], "s1": r["s1"], "cpu_seconds": r["cpu_seconds"]})
        )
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
                          "cpu_seconds": r["cpu_seconds"]}))  # fmt: skip
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
