"""v0.5.16 D2 (the charter, section 4, step 2): the synthetic verification of D1's exact designs
with correlated rows, losses and pairing; and the d2f check of the synthetic model against F1.

    d2_sim.py selftest                     # small, on the self-test streams; writes nothing
    d2_sim.py run <d1-oc.json> <out.json>  # the binding run, single-use; the output must not exist

Labels: exploratory, method_status: not_validated. Synthetic data only; nothing real is read.
The design, every parameter and every decision rule are fixed in the D1 record
(``docs/validation/v0.5.16/d1/d1-record.md``), committed before this run. In short:

- **Synthetic sector:** ``refute.packs.tess.synthetic.sector_times(2000.0, 2.0, 13.2)``: two
  13.2-day orbits at 2-minute cadence and a 1-day gap (27.4 days). Constant flux error
  ``SIGMA0 = 600 ppm`` (S2's white recipe); red noise, when present, a stationary AR(1) of RMS
  ``rms`` and time constant ``tau`` (S2's cell definitions), covariance ``rms^2 exp(-|dt|/tau)``.
- **Geometry pool:** 400 synthetic stars, 100 slots each, drawn by manifest R's rule (period
  log-uniform over 1 to 6 days, epoch uniform over one period from the first time, 2.5-hour
  boxes, a good epoch has at least 60 in-box cadences, at least 2 good epochs per parity, at most
  128 draws; an exhausted slot is a loss). Each slot's signed contrast is ``q . flux`` with
  ``q = +1/n_odd`` on its odd in-box cadences and ``-1/n_even`` on its even ones, F1's
  ``m_odd - m_even`` under equal weights.
- **Rows:** per star, the slots' standardized contrasts ``Z`` are jointly Gaussian with the
  exact correlation of ``sigma0^2 Q Q' + rms^2 Q K Q'``. A replicate draws 2 classes x 20 stars
  from the pool (with replacement), the first m slots of each, and the losses L (shared by the
  paired arms; exhausted slots added).
- **Counts:** the ideal's null rejects ``|Z| > 3``; N1 ``|Z| > 3 / sqrt(1.5)``; with ``Zo`` the
  contrast oriented to the red shift (manifest R's deeper parity alternates by slot), the
  ideal's red is bounded below by ``Zo + D / 1.5 > 3 or Zo < -3 - D`` and R1's above by
  ``Zo + D > 4.5 or Zo < -4.5 - D / 1.5`` (both tails, for every a in [1, 1.5]); a lost row is
  never a rejection. A singular correlation (duplicate contrasts) is factored by its
  eigendecomposition instead of Cholesky, and counted. Gates per class: null at most ``c_N`` among
  assessed rows (and at least one assessed), red at least ``c_R``, lost at most ``c_L``.
- **Decisions** at each m of the verification grid V (from D1's selected m*) and each of the five
  noise scenarios: (i) the ideal passes all six gates; (ii) N1 passes the null gate of one class;
  (iii) R1 passes the red gate of one class. 20,000 replicates each, one stream per (scenario, m).
  A decision holds when its one-sided Clopper-Pearson bound at level 0.05 / 75 (K = 75 decisions:
  5 values of m x 5 scenarios x 3) is on the target's side: (i) lower bound >= 0.95; (ii) and
  (iii) upper bound <= 0.05. The selected m is the first of V whose 15 decisions all hold; none:
  unresolved.
- **d2f:** (a) on 10 pool stars x 5 slots x 5 scenarios, one realization each, F1's signed
  contrast (``delta_even - delta_odd`` of ``f1_box``) equals ``q . flux`` within 1e-12, and F1
  returns no ``not_assessed``; (b) on 10 stars x their first 10 slots x 5 scenarios, 2,000
  realizations each, every entry of the empirical contrast covariance is within 5 standard errors
  of the model's (SE^2 = (C_jj C_kk + C_jk^2) / (n - 1)). Expected, checked and exhausted slots
  and entries are recorded; non-finite differences or standard errors, or an incomplete fixed
  sample, fail the check. A failure of (a) or (b) makes the model unchecked: criterion 1 is then
  recorded unresolved, and the decisions are reported only.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import seeds as sd  # noqa: E402

SIGMA0 = 600e-6
BOX = 2.5 / 24.0
P_MIN, P_MAX, MAX_DRAWS, MIN_PER_EPOCH, MIN_GOOD = 1.0, 6.0, 128, 60, 2
SLOTS = 100
STARS = 20
SCENARIOS = {
    "white": None,
    "ar1-0.0003-1h": (3e-4, 1.0 / 24.0),
    "ar1-0.0003-6h": (3e-4, 6.0 / 24.0),
    "ar1-0.001-1h": (1e-3, 1.0 / 24.0),
    "ar1-0.001-6h": (1e-3, 6.0 / 24.0),
}
REPS, BATCH = 20_000, 1_000
K_DECISIONS = 75
ALPHA = 0.05 / K_DECISIONS
LOSS_P = (0.95, 0.025, 0.025)
WORKERS = 8


def times() -> np.ndarray:
    from refute.packs.tess.synthetic import sector_times  # noqa: PLC0415

    return sector_times(2000.0, 2.0, 13.2)


# --- geometry and covariance -------------------------------------------------------------------


def draw_slots(t: np.ndarray, rng: np.random.Generator, n_slots: int) -> list[dict | None]:
    out = []
    for _ in range(n_slots):
        found = None
        for _draw in range(MAX_DRAWS):
            period = math.exp(rng.uniform(math.log(P_MIN), math.log(P_MAX)))
            t0 = float(t[0] + rng.uniform(0.0, period))
            k = np.floor((t - t0) / period + 0.5)
            sel = np.abs(t - (t0 + k * period)) <= BOX / 2.0
            ks, counts = np.unique(k[sel], return_counts=True)
            good = ks[counts >= MIN_PER_EPOCH]
            if (np.mod(good, 2) == 1).sum() >= MIN_GOOD and (
                np.mod(good, 2) == 0
            ).sum() >= MIN_GOOD:
                found = {"period": period, "t0": t0}
                break
        out.append(found)
    return out


def q_matrix(t: np.ndarray, slots: list[dict | None]) -> np.ndarray:
    q = np.zeros((len(slots), t.size))
    for j, s in enumerate(slots):
        if s is None:
            continue
        k = np.floor((t - s["t0"]) / s["period"] + 0.5)
        sel = np.abs(t - (s["t0"] + k * s["period"])) <= BOX / 2.0
        odd = sel & (np.mod(k, 2) == 1)
        even = sel & (np.mod(k, 2) == 0)
        q[j, odd] = 1.0 / odd.sum()
        q[j, even] = -1.0 / even.sum()
    return q


def k_times(t: np.ndarray, v: np.ndarray, tau: float) -> np.ndarray:
    """K v with K_ab = exp(-|t_a - t_b| / tau), t sorted, by a forward and a backward pass."""
    phi = np.exp(-np.diff(t) / tau)
    f = v.copy()
    for i in range(1, t.size):
        f[i] += phi[i - 1] * f[i - 1]
    b = v.copy()
    for i in range(t.size - 2, -1, -1):
        b[i] += phi[i] * b[i + 1]
    return f + b - v


def covariances(t: np.ndarray, q: np.ndarray) -> dict[str, np.ndarray]:
    white = SIGMA0**2 * (q @ q.T)
    out = {}
    for name, spec in SCENARIOS.items():
        if spec is None:
            out[name] = white
        else:
            rms, tau = spec
            out[name] = white + rms**2 * (q @ k_times(t, q.T.copy(), tau))
    return out


def cholesky_of_corr(c: np.ndarray, exhausted: np.ndarray) -> tuple[np.ndarray, dict]:
    d = np.sqrt(np.where(exhausted, 1.0, np.diag(c)))
    r = c / np.outer(d, d)
    r[exhausted, :] = 0.0
    r[:, exhausted] = 0.0
    r[exhausted, exhausted] = 1.0
    np.fill_diagonal(r, 1.0)
    off = r[~np.eye(r.shape[0], dtype=bool)]
    summary = {"mean_abs_r": float(np.mean(np.abs(off))), "max_abs_r": float(np.max(np.abs(off))),
               "mean_r": float(np.mean(off))}  # fmt: skip
    return r, summary


def factor(r: np.ndarray) -> tuple[np.ndarray, bool]:
    """F with F F' = r: Cholesky, or, if r is singular (duplicate contrasts), the PSD factor of
    its eigendecomposition (negative rounding eigenvalues set to 0). Returns (F, fallback)."""
    try:
        return np.linalg.cholesky(r), False
    except np.linalg.LinAlgError:
        w, v = np.linalg.eigh(r)
        return v * np.sqrt(np.clip(w, 0.0, None)), True


def build_star(args: tuple) -> dict:
    t_cpu = time.process_time()
    idx, seed, n_slots = args
    t = times()
    rng = np.random.Generator(np.random.PCG64(seed))
    slots = draw_slots(t, rng, n_slots)
    exhausted = np.array([s is None for s in slots])
    q = q_matrix(t, slots)
    corr, summ = {}, {}
    for name, c in covariances(t, q).items():
        corr[name], summ[name] = cholesky_of_corr(c, exhausted)
    return {"idx": idx, "slots": slots, "exhausted": exhausted, "corr_matrix": corr,
            "corr": summ, "cpu": time.process_time() - t_cpu}  # fmt: skip


# --- Monte Carlo -------------------------------------------------------------------------------


def losses(rng, b: int, m: int, exhausted: np.ndarray) -> np.ndarray:
    """(b, 40, m) lost rows: L's draw per star plus the star's exhausted slots."""
    sizes = np.array([0, math.ceil(0.04 * m), math.ceil(0.42 * m)])
    cat = np.searchsorted(np.cumsum(LOSS_P), rng.random((b, 2 * STARS)), side="right")
    cat = np.minimum(cat, 2)
    rank = np.argsort(np.argsort(rng.random((b, 2 * STARS, m)), axis=2), axis=2)
    return (rank < sizes[cat][:, :, None]) | exhausted


def mc_cell(args: tuple) -> dict:
    t_cpu = time.process_time()
    pool_corr, pool_exh, scenario, m, design, seed, reps, het_sd = args
    rng = np.random.default_rng(seed)
    factors = [factor(c[scenario][:m, :m]) for c in pool_corr]
    lm = np.stack([f for f, _ in factors])
    fallbacks = sum(1 for _, fb in factors if fb)
    exh = np.stack([e[:m] for e in pool_exh])
    # manifest R's deeper parity alternates by slot (odd for an even slot): the red shift's sign
    # on the contrast m_odd - m_even is -1 for an even slot and +1 for an odd one
    orient = np.where(np.arange(m) % 2 == 0, -1.0, 1.0)
    c_n, c_r, c_l, d = design["c_N"], design["c_R"], design["c_L"], design["D"]
    tally = {"ideal_all": 0, "n1_null": 0, "r1_red": 0, "ideal_null": 0, "ideal_red": 0,
             "ideal_cov": 0}  # fmt: skip
    pair_same, pair_n, null_total = 0.0, 0, 0
    done = 0
    while done < reps:
        b = min(BATCH, reps - done)
        star = rng.integers(0, len(pool_corr), size=(b, 2 * STARS))
        lost = losses(rng, b, m, exh[star])
        e = rng.standard_normal((b, 2 * STARS, m))
        z = np.empty_like(e)
        for s in range(2 * STARS):  # one star position at a time: (b, m, m), not (b, 40, m, m)
            z[:, s] = np.einsum("bij,bj->bi", lm[star[:, s]], e[:, s])
        if het_sd:
            z = z * np.exp(0.5 * rng.normal(0.0, het_sd, size=(b, 2 * STARS)))[:, :, None]
        ok = ~lost
        null_i = (np.abs(z) > 3.0) & ok
        zo = z * orient  # oriented so that the red shift is positive
        red_i = ((zo + d / 1.5 > 3.0) | (zo < -3.0 - d)) & ok

        def per_class(x: np.ndarray) -> np.ndarray:
            return x.reshape(x.shape[0], 2, STARS, x.shape[2]).sum(axis=(2, 3))

        n_null, n_red = per_class(null_i), per_class(red_i)
        n_lost, n_ok = per_class(lost), per_class(ok)
        g_null = (n_null <= c_n) & (n_ok > 0)
        g_red = n_red >= c_r
        g_cov = n_lost <= c_l
        tally["ideal_all"] += int(np.all(g_null & g_red & g_cov, axis=1).sum())
        tally["ideal_null"] += int(g_null.all(axis=1).sum())
        tally["ideal_red"] += int(g_red.all(axis=1).sum())
        tally["ideal_cov"] += int(g_cov.all(axis=1).sum())
        c0 = slice(0, STARS)
        n1 = ((np.abs(z[:, c0]) > 3.0 / math.sqrt(1.5)) & ok[:, c0]).sum(axis=(1, 2))
        tally["n1_null"] += int(((n1 <= c_n) & (ok[:, c0].sum(axis=(1, 2)) > 0)).sum())
        zc = zo[:, c0]
        r1 = (((zc + d > 4.5) | (zc < -4.5 - d / 1.5)) & ok[:, c0]).sum(axis=(1, 2))
        tally["r1_red"] += int((r1 >= c_r).sum())
        # within-star correlation of the ideal's null indicators, on the planned-row basis
        s_star = null_i.sum(axis=2).astype(float)
        null_total += int(s_star.sum())
        pair_same += float((s_star * (s_star - 1)).sum())
        pair_n += b * 2 * STARS * m * (m - 1)
        done += b
    p = null_total / (reps * 2 * STARS * m)
    p11 = pair_same / pair_n if pair_n else None
    rho = (p11 - p * p) / (p * (1 - p)) if p11 is not None and 0 < p < 1 else None
    return {"scenario": scenario, "m": m, "reps": reps, "het_sd": het_sd, "tally": tally,
            "null_row_rate": p, "null_pair_rate": p11, "null_indicator_rho": rho,
            "design_effect": 1 + (m - 1) * rho if rho is not None else None,
            "psd_fallbacks": fallbacks, "cpu": time.process_time() - t_cpu}  # fmt: skip


def cp_lower(x: int, n: int, a: float) -> float:
    return 0.0 if x == 0 else float(stats.beta.ppf(a, x, n - x + 1))


def cp_upper(x: int, n: int, a: float) -> float:
    return 1.0 if x == n else float(stats.beta.ppf(1 - a, x + 1, n - x))


# --- d2f ---------------------------------------------------------------------------------------


def ar1_batch(t: np.ndarray, rms: float, tau: float, rng, b: int) -> np.ndarray:
    """b stationary AR(1) series (the recursion of synthetic.ar1_series), vectorized over b."""
    x = np.empty((b, t.size))
    x[:, 0] = rng.normal(0.0, rms, b)
    phi = np.exp(-np.diff(t) / tau)
    scale = rms * np.sqrt(1.0 - phi**2)
    innov = rng.standard_normal((b, t.size))
    for i in range(1, t.size):
        x[:, i] = phi[i - 1] * x[:, i - 1] + scale[i - 1] * innov[:, i]
    return x


def d2f_contrast(args: tuple) -> dict:
    t_cpu = time.process_time()
    stars, scenario, seed = args
    from refute.packs.tess.screen_d5 import f1_box  # noqa: PLC0415

    t = times()
    rng = np.random.default_rng(seed)
    rows, worst, not_assessed, checked, exhausted, finite = [], 0.0, 0, 0, 0, True
    spec = SCENARIOS[scenario]
    for star in stars:
        slots = list(star["slots"][:5])
        noise = SIGMA0 * rng.standard_normal(t.size)
        if spec is not None:
            noise = noise + ar1_batch(t, spec[0], spec[1], rng, 1)[0]
        flux = 1.0 + noise
        err = np.full(t.size, SIGMA0)
        q = q_matrix(t, slots)
        for j, s in enumerate(slots):
            if s is None:
                exhausted += 1
                continue
            r = f1_box(t, flux, err, s["period"], s["t0"], BOX)
            if r["state"] == "not_assessed":
                not_assessed += 1
                rows.append({"star": star["idx"], "slot": j, "state": r["state"],
                             "reason": r["reason"]})  # fmt: skip
                continue
            c_f1 = r["metrics"]["delta_even"] - r["metrics"]["delta_odd"]
            c_model = float(q[j] @ flux)
            diff = abs(c_f1 - c_model)
            finite &= math.isfinite(diff)
            worst = max(worst, diff) if math.isfinite(diff) else worst
            checked += 1
    expected = 5 * len(stars)
    ok = (finite and worst <= 1e-12 and not_assessed == 0 and checked + exhausted == expected
          and checked > 0)  # fmt: skip
    return {"scenario": scenario, "expected": expected, "checked": checked,
            "exhausted": exhausted, "max_abs_diff": worst, "finite": finite,
            "not_assessed": not_assessed, "not_assessed_rows": rows, "ok": ok,
            "cpu": time.process_time() - t_cpu}  # fmt: skip


def d2f_covariance(args: tuple) -> dict:
    t_cpu = time.process_time()
    stars, scenario, seed, reps = args
    t = times()
    rng = np.random.default_rng(seed)
    spec = SCENARIOS[scenario]
    worst, entries, exhausted, finite = 0.0, 0, 0, True
    for star in stars:
        slots = star["slots"][:10]
        keep = [j for j, s in enumerate(slots) if s is not None]
        exhausted += len(slots) - len(keep)
        q = q_matrix(t, [slots[j] for j in keep])
        c_model = covariances(t, q)[scenario]
        samples = []
        done = 0
        while done < reps:
            b = min(250, reps - done)
            noise = SIGMA0 * rng.standard_normal((b, t.size))
            if spec is not None:
                noise = noise + ar1_batch(t, spec[0], spec[1], rng, b)
            samples.append(noise @ q.T)
            done += b
        x = np.concatenate(samples)
        c_emp = np.cov(x, rowvar=False)  # the sample covariance, divisor reps - 1
        dg = np.diag(c_model)
        se = np.sqrt((np.outer(dg, dg) + c_model**2) / (reps - 1))
        if not (np.all(np.isfinite(se)) and np.all(se > 0) and np.all(np.isfinite(c_emp))):
            finite = False
            continue
        worst = max(worst, float(np.max(np.abs(c_emp - c_model) / se)))
        entries += c_model.size
    expected = sum((10 - 0) ** 2 for _ in stars)
    ok = finite and worst <= 5.0 and entries > 0
    return {"scenario": scenario, "expected_entries_if_none_exhausted": expected,
            "entries": entries, "exhausted_slots": exhausted, "finite": finite,
            "max_abs_z": worst, "ok": ok, "cpu": time.process_time() - t_cpu}  # fmt: skip


# --- driver ------------------------------------------------------------------------------------


def verification_grid(m_star: int) -> list[int]:
    """Integer ceilings of 1.1, 1.25 and 1.5 times m*, and 100 (Codex D1 round, item 4)."""
    raw = [m_star, (11 * m_star + 9) // 10, (5 * m_star + 3) // 4, (3 * m_star + 1) // 2, 100]
    return sorted({m for m in raw if m_star <= m <= 100})


def design_at(d1: dict, m: int) -> dict | None:
    row = next(r for r in d1["rows"] if r["m"] == m)
    if not row["meets"]:
        return None
    red = next(r for r in row["red"] if r["D"] == row["chosen_D"])
    return {"m": m, "c_N": row["c_N"], "c_L": row["c_L"], "D": row["chosen_D"],
            "c_R": red["c_R"]}  # fmt: skip


def run(d1_path: Path, out: Path, selftest: bool) -> dict:
    t_cpu = time.process_time()
    workers = min(WORKERS, max(1, len(os.sched_getaffinity(0)) - 2)) if hasattr(
        os, "sched_getaffinity") else WORKERS  # fmt: skip
    if selftest:
        pool_n, n_slots, reps, scen = 10, 10, 200, ["white", "ar1-0.001-6h"]
        g_seeds = [sd.seed("v0516-d2", "selftest/geometry") + i for i in range(pool_n)]
    else:
        pool_n, n_slots, reps, scen = sd.POOL, SLOTS, REPS, list(SCENARIOS)
        g_seeds = [sd.seed("v0516-d2", f"geometry/{i}") for i in range(pool_n)]
    child_cpu = 0.0
    with ProcessPoolExecutor(max_workers=workers) as ex:
        pool = list(ex.map(build_star, [(i, g_seeds[i], n_slots) for i in range(pool_n)]))
        child_cpu += sum(p["cpu"] for p in pool)
        exh = [p["exhausted"] for p in pool]
        cm = [p["corr_matrix"] for p in pool]
        corr = {s: {k: float(np.mean([p["corr"][s][k] for p in pool]))
                    for k in ("mean_abs_r", "max_abs_r", "mean_r")} for s in SCENARIOS}  # fmt: skip
        for s in SCENARIOS:
            corr[s]["pool_max_abs_r"] = float(max(p["corr"][s]["max_abs_r"] for p in pool))
        # d2f
        f_stars = [{"idx": p["idx"], "slots": p["slots"]} for p in pool[:10]]
        if selftest:
            fa_args = [(f_stars[:2], s, sd.seed("v0516-d2", "selftest/d2f")) for s in scen]
            fb_args = [(f_stars[:2], s, sd.seed("v0516-d2", "selftest/d2f") + 1, 200) for s in scen]
        else:
            fa_args = [(f_stars, s, sd.seed("v0516-d2f", f"contrast/{s}")) for s in scen]
            fb_args = [(f_stars, s, sd.seed("v0516-d2f", f"covariance/{s}"), 2000) for s in scen]
        fa = list(ex.map(d2f_contrast, fa_args))
        fb = list(ex.map(d2f_covariance, fb_args))
        child_cpu += sum(x["cpu"] for x in fa + fb)
        # an incomplete fixed sample is unresolved: every scenario must be present and pass
        d2f_ok = (len(fa) == len(scen) and len(fb) == len(scen)
                  and all(x["ok"] for x in fa) and all(x["ok"] for x in fb))  # fmt: skip
        # the verification
        if selftest:
            grid = [5]
            designs = {5: {"m": 5, "c_N": 2, "c_L": 9, "D": 3.0, "c_R": 1}}
        else:
            d1 = json.loads(d1_path.read_text("utf-8"))
            if d1["selected"] is None:
                grid, designs = [], {}
            else:
                grid = verification_grid(d1["selected"]["m"])
                designs = {m: design_at(d1, m) for m in grid}
        cells = []
        for m in grid:
            if designs[m] is None:
                continue
            for s in scen:
                seed = (sd.seed("v0516-d2", "selftest/mc") if selftest
                        else sd.seed("v0516-d2", f"mc/{s}/{m}"))  # fmt: skip
                cells.append((cm, exh, s, m, designs[m], seed, reps, 0.0))
        results = list(ex.map(mc_cell, cells))
        child_cpu += sum(r["cpu"] for r in results)
    decisions, selected = [], None
    for m in grid:
        if designs[m] is None:
            decisions.append({"m": m, "holds": False, "reason": "D1's design does not meet at m"})
            continue
        rows = [r for r in results if r["m"] == m]
        all_hold = True
        for r in rows:
            n, tl = r["reps"], r["tally"]
            dec = {
                "m": m,
                "scenario": r["scenario"],
                "ideal_all": tl["ideal_all"] / n,
                "ideal_all_lower": cp_lower(tl["ideal_all"], n, ALPHA),
                "n1_null": tl["n1_null"] / n,
                "n1_null_upper": cp_upper(tl["n1_null"], n, ALPHA),
                "r1_red": tl["r1_red"] / n,
                "r1_red_upper": cp_upper(tl["r1_red"], n, ALPHA),
                "ideal_null": tl["ideal_null"] / n,
                "ideal_red": tl["ideal_red"] / n,
                "ideal_cov": tl["ideal_cov"] / n,
                "null_row_rate": r["null_row_rate"],
                "null_pair_rate": r["null_pair_rate"],
                "null_indicator_rho": r["null_indicator_rho"],
                "design_effect": r["design_effect"],
                "psd_fallbacks": r["psd_fallbacks"],
            }
            dec["holds"] = (dec["ideal_all_lower"] >= 0.95 and dec["n1_null_upper"] <= 0.05
                            and dec["r1_red_upper"] <= 0.05)  # fmt: skip
            all_hold &= dec["holds"]
            decisions.append(dec)
        if all_hold and len(rows) == len(scen) and selected is None:
            selected = designs[m]
    het = []
    if selected is not None and not selftest:
        with ProcessPoolExecutor(max_workers=workers) as ex:
            het_cells = [(cm, exh, "white", selected["m"], selected,
                          sd.seed("v0516-d2", f"heterogeneity/{h}"), REPS, float(h))
                         for h in ("0.1", "0.2")]  # fmt: skip
            for r in ex.map(mc_cell, het_cells):
                child_cpu += r["cpu"]
                het.append({"sd_log_variance_ratio": r["het_sd"],
                            "ideal_all": r["tally"]["ideal_all"] / r["reps"]})  # fmt: skip
    result = {
        "schema": "refute-v0516-d2-1",
        "labels": ["exploratory", "method_status: not_validated"],
        "selftest": selftest,
        "tool_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "seeds_tool_sha256": hashlib.sha256(
            (Path(__file__).parent / "seeds.py").read_bytes()
        ).hexdigest(),
        "pool": {
            "stars": pool_n,
            "slots": n_slots,
            "exhausted_slots": int(sum(int(e.sum()) for e in exh)),
        },  # fmt: skip
        "correlation_mean_over_pool": corr,
        "d2f": {"contrast": fa, "covariance": fb, "ok": d2f_ok},
        "verification_grid": grid,
        "designs": {str(m): designs[m] for m in grid},
        "alpha_per_decision": ALPHA,
        "decisions": decisions,
        "selected": selected if d2f_ok else None,
        "selected_if_model_checked": selected,
        "criterion_1": (
            "met"
            if selected is not None and d2f_ok
            else "unresolved (model check failed)"
            if not d2f_ok
            else "unresolved (no m of V holds every decision)"
        ),  # fmt: skip
        "heterogeneity_report_only": het,
        "cpu_seconds": time.process_time() - t_cpu + child_cpu,
    }
    if out is not None:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(result, indent=1, default=str) + "\n", encoding="utf-8",
                       newline="\n")  # fmt: skip
    return result


def main() -> int:
    if len(sys.argv) == 2 and sys.argv[1] == "selftest":
        r = run(None, None, True)
        print(json.dumps({"d2f_ok": r["d2f"]["ok"], "d2f": r["d2f"], "decisions": r["decisions"],
                          "correlation": r["correlation_mean_over_pool"],
                          "cpu_seconds": r["cpu_seconds"]}, default=str))  # fmt: skip
        return 0 if r["d2f"]["ok"] else 1
    if len(sys.argv) != 4 or sys.argv[1] != "run":
        print(__doc__)
        return 2
    d1, out = Path(sys.argv[2]), Path(sys.argv[3])
    if out.exists():
        raise SystemExit(f"refused: {out} exists (single-use)")
    r = run(d1, out, False)
    print(json.dumps({"selected": r["selected"], "criterion_1": r["criterion_1"],
                      "d2f_ok": r["d2f"]["ok"], "cpu_seconds": r["cpu_seconds"]}))  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
