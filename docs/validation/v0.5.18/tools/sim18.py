"""v0.5.18 synthetic harness (the charter, section 4; the D1 record): the geometry check, the
timing self-test and the panel replicate of the binding cells.

    sim18.py geometry <out.json>                  # deterministic: slots, sigma_true, S1's lift
    sim18.py timing <label> <workers> <out.json>  # self-test streams; CPU seconds and counts

Labels: exploratory, method_status: not_validated. Synthetic data only; nothing real is read. The
binding measurement (``replicate``) is defined here and tested on toy sizes; no command runs it in
this block (AMEND-V0518-1, item 3: the maintainer decides whether it runs).

The model (the D1 record, sections 1 to 4), in short:
- **Geometry:** v0.5.17's fixed pool (400 stars, seeds ``v0517-derive/pool/<i>``, v0.5.16's
  ``draw_slots`` on ``sector_times(2000.0, 2.0, 13.2)``), the first m = 20 slots of each star.
- **Star occurrence:** one fresh noise realization, shared by the star's slots and both arms:
  white 600 ppm (W), plus a stationary AR(1) of RMS 1e-3 and tau 6 h (R6); flux = 1 + noise, error
  600 ppm. S1 (R6): the stressed standardized contrasts of v0.5.17's law at G = 100, and the raw
  noise lifted to them from the base Gaussian (conditional draw). S2 (R6): one k, ln k ~ N(0,
  0.2^2), multiplying every denominator variance of the occurrence.
- **Arms:** sigma_true^2 = q' C q (the generating covariance C, no F1); sigma_ref = sigma_true / a;
  common depth b = target(slot) sigma_ref (manifest R's bands: 12.5 for slots 0-16, 22.5 for
  17-19); the null arm b on both parities; the red arm b + D sigma_ref on the deeper parity (odd for
  an even slot), D = 2.00, a = 1.5; multiplicative injection (manifest R's ``inject``); a depth
  outside (0, 0.20] is a lost row (invalid sizing). The oracle runs on the null and the red arm
  (mode none); the R1 arm (a = 1) is scored by the linear identity c = q' F of mode none, checked
  on the red arm.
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

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "docs/validation/v0.5.16/tools"))
sys.path.insert(0, str(ROOT / "docs/validation/v0.5.13/tools"))
import d2_sim as v16  # noqa: E402
import f1c5 as c5  # noqa: E402
import seeds18 as sd  # noqa: E402

LABELS = ["exploratory", "method_status: not_validated"]
G, M = 100, 20  # stars per class, slots per star (the charter, section 4)
CLASSES = 2
D_SHIFT = 2.00
A_JOINT, A_R1 = 1.5, 1.0
C_N, C_R, C_L = 17, 61, 199
SIGMA0 = v16.SIGMA0  # 600 ppm
BOX = v16.BOX  # 2.5 h
RMS, TAU = 1e-3, 6.0 / 24.0  # R6
S2_SD = 0.2
DEPTH_MAX = 0.20
TARGETS = (12.5,) * 17 + (22.5,) * 3  # manifest R's band targets of slots 0..19
LOSS_P = (0.95, 0.025, 0.025)
V0517_CHECK = "docs/validation/v0.5.17/results/check.json"
POOL_STARS = sd.POOL_STARS


def s1_parameters() -> tuple[float, float]:
    """(pi, lambda) of v0.5.17's S1 law at G = 100, from its committed check (D1, section 2)."""
    s1 = json.loads((ROOT / V0517_CHECK).read_text("utf-8"))["s1"]["100"]
    if not s1["attained"] or s1["m"] != M:
        raise SystemExit("refused: v0.5.17's S1 is not attained at G = 100, m = 20")
    return float(s1["s1"][0]), float(s1["s1"][1])


# --- the geometry ------------------------------------------------------------------------------


def star_slots(t: np.ndarray, i: int) -> list[dict | None]:
    """Star i's first m slots: v0.5.17's draw (100 slots from one PCG64 stream; the draws are
    sequential, so the first 20 of a 20-slot draw are the same)."""
    return v16.draw_slots(t, np.random.Generator(np.random.PCG64(sd.pool_seed(i))), M)


def star_geometry(t: np.ndarray, i: int) -> dict:
    """Deterministic per star: q, sigma_true per slot (W and R6), the R6 contrast covariance over
    the active slots, its Cholesky factor (S1's lift; None if not positive definite)."""
    slots = star_slots(t, i)
    exhausted = np.array([s is None for s in slots])
    q = v16.q_matrix(t, slots)
    kq = v16.k_times(t, q.T.copy(), TAU)  # K Q' (n x m)
    cov_w = SIGMA0**2 * (q @ q.T)
    cov_r6 = cov_w + RMS**2 * (q @ kq)
    active = np.nonzero(~exhausted)[0]
    sub = cov_r6[np.ix_(active, active)]
    try:
        chol = np.linalg.cholesky(sub)
    except np.linalg.LinAlgError:
        chol = None
    sd_w = np.sqrt(np.where(exhausted, np.nan, np.diag(cov_w)))
    sd_r6 = np.sqrt(np.where(exhausted, np.nan, np.diag(cov_r6)))
    return {
        "idx": i,
        "slots": slots,
        "exhausted": exhausted,
        "active": active,
        "q": q,
        "sd": {"W": sd_w, "R6": sd_r6},
        "cov_r6_active": sub,
        "chol_r6_active": chol,
    }


def geometry_hash(geos: list[dict]) -> str:
    h = hashlib.sha256()
    for g in geos:
        for s in g["slots"]:
            h.update(b"none" if s is None else np.array([s["period"], s["t0"]], "<f8").tobytes())
    return h.hexdigest()


# --- one star occurrence -------------------------------------------------------------------------


def _noise(t: np.ndarray, cell: str, rng) -> np.ndarray:
    n = SIGMA0 * rng.standard_normal(t.size)
    if cell != "W":
        n = n + v16.ar1_batch(t, RMS, TAU, rng, 1)[0]
    return n


def s1_lift(t, geo: dict, noise: np.ndarray, rng, s1: tuple[float, float]) -> tuple:
    """S1 (D1, section 2): B ~ Bernoulli(pi), U ~ N(0, 1), Z_base ~ N(0, R) over the active
    slots; Z* = sqrt(1 - lam) Z_base + sqrt(lam) U if B, else Z_base; then the raw noise conditional
    on its contrasts Q n = sd * Z*: n + C Q' (Q C Q')^-1 (sd * Z* - Q n). Returns (noise, B)."""
    pi, lam = s1
    act = geo["active"]
    chol = geo["chol_r6_active"]
    b = bool(rng.random() < pi)
    u = float(rng.standard_normal())
    sdv = geo["sd"]["R6"][act]
    z_base = (chol @ rng.standard_normal(act.size)) / sdv
    z = math.sqrt(1.0 - lam) * z_base + math.sqrt(lam) * u if b else z_base
    q = geo["q"][act]
    cq = SIGMA0**2 * q.T + RMS**2 * v16.k_times(t, q.T.copy(), TAU)  # C Q' (n x m_a)
    resid = sdv * z - q @ noise
    sol = np.linalg.solve(geo["cov_r6_active"], resid)
    return noise + cq @ sol, b


def arm_depths(sd_true: float, slot: int, a: float) -> dict | None:
    """The null and red depths per parity at a; None if a depth is outside (0, 0.20]."""
    ref = sd_true / a
    b = TARGETS[slot] * ref
    deeper = "odd" if slot % 2 == 0 else "even"
    other = "even" if deeper == "odd" else "odd"
    arms = {"null": {"odd": b, "even": b}, "red": {deeper: b + D_SHIFT * ref, other: b}}
    vals = [v for arm in arms.values() for v in arm.values()]
    if not all(math.isfinite(v) and 0.0 < v <= DEPTH_MAX for v in vals):
        return None
    return arms


def inject(t, f, period, t0, depths) -> np.ndarray:
    """Manifest R's multiplicative injection by parity, a box (s3_panel.inject, re-stated here so
    that importing the panel's module is not needed for synthetic runs; tested equal)."""
    k = np.floor((t - t0) / period + 0.5)
    prof = (np.abs(t - (t0 + k * period)) <= BOX / 2.0).astype(float)
    depth = np.where(np.mod(k, 2) == 1, depths["odd"], depths["even"])
    return f * (1.0 - depth * prof)


def cell_quadratic(t, geo: dict, qd: np.ndarray, cell: str, s1=None) -> np.ndarray:
    """q_d' C_cell q_d for each column of qd (n x c). C_cell: W s0^2 I; R6 and R6-S2
    C = s0^2 I + RMS^2 K; R6-S1 C + pi lam L (s s' - Q C Q') L', L = C Q' (Q C Q')^-1 and
    s = sqrt(diag(Q C Q')) over the active slots (Codex round 5, item 4)."""
    if cell == "W":
        return SIGMA0**2 * np.einsum("ij,ij->j", qd, qd)
    cqd = SIGMA0**2 * qd + RMS**2 * v16.k_times(t, qd.copy(), TAU)  # C q_d
    var = np.einsum("ij,ij->j", qd, cqd)
    if cell == "R6-S1":
        pi, lam = s1
        qa = geo["q"][geo["active"]]
        cov = geo["cov_r6_active"]
        w = np.linalg.solve(cov, qa @ cqd)  # L' q_d (m_a x c)
        s = np.sqrt(np.diag(cov))
        var = var + pi * lam * ((s @ w) ** 2 - np.einsum("ij,ij->j", w, cov @ w))
    return var


def arm_variances(t, geo: dict, j: int, period, t0, arms: dict, cell: str, s1=None) -> dict:
    """Each arm's true contrast variance q_d' C_cell q_d, q_d,i = q_i (1 - d_i), d the arm's
    injected depth at cadence i, C_cell the cell's generating raw-noise covariance (Codex rounds 4
    and 5)."""
    q = geo["q"][j]
    kk = np.floor((t - t0) / period + 0.5)
    prof = (np.abs(t - (t0 + kk * period)) <= BOX / 2.0).astype(float)
    odd = np.mod(kk, 2) == 1
    cols = []
    for arm in ("null", "red"):
        d = np.where(odd, arms[arm]["odd"], arms[arm]["even"]) * prof
        cols.append(q * (1.0 - d))
    var = cell_quadratic(t, geo, np.stack(cols, axis=1), cell, s1)
    return {"null": float(var[0]), "red": float(var[1])}


def occurrence(
    t,
    geo: dict,
    cell: str,
    rng,
    lost_l: np.ndarray,
    s1,
    mode: str = "none",
    timer: dict | None = None,
) -> dict:
    """One star occurrence of a cell: its rows (one per slot), in the binding form. ``lost_l`` is
    L's loss of each slot (shared by the arms). The draws, in order: the white noise, the AR(1)
    noise (R6), S1's B, U, Z_base (R6-S1), S2's ln k (R6-S2)."""
    tm = timer if timer is not None else {}
    t_a = time.process_time()
    noise = _noise(t, cell, rng)
    b_s1 = None
    if cell == "R6-S1":
        if geo["chol_r6_active"] is None:
            raise RuntimeError("S1's lift is incompatible for this star")
        t_b = time.process_time()
        noise, b_s1 = s1_lift(t, geo, noise, rng, s1)
        tm["lift"] = tm.get("lift", 0.0) + time.process_time() - t_b
    k = float(math.exp(rng.normal(0.0, S2_SD))) if cell == "R6-S2" else 1.0
    tm["noise"] = tm.get("noise", 0.0) + time.process_time() - t_a
    flux = 1.0 + noise
    err = np.full(t.size, SIGMA0)
    scen = "W" if cell == "W" else "R6"
    rows = []
    for j in range(M):
        row = {"slot": j}
        if geo["exhausted"][j]:
            rows.append(row | {"lost": "exhausted"})
            continue
        if lost_l[j]:
            rows.append(row | {"lost": "L"})
            continue
        sdt = float(geo["sd"][scen][j])
        arms = arm_depths(sdt, j, A_JOINT)
        arms1 = arm_depths(sdt, j, A_R1)
        if arms is None or arms1 is None:
            rows.append(row | {"lost": "invalid sizing"})
            continue
        s = geo["slots"][j]
        p, t0 = s["period"], s["t0"]
        t_c = time.process_time()
        f_null = inject(t, flux, p, t0, arms["null"])
        f_red = inject(t, flux, p, t0, arms["red"])
        parts: dict = {}
        r0 = c5.f1c5(t, f_null, err, p, t0, BOX, mode=mode)
        r1 = c5.f1c5(t, f_red, err, p, t0, BOX, mode=mode, parts=parts)
        tm["oracle"] = tm.get("oracle", 0.0) + time.process_time() - t_c
        tm["calls"] = tm.get("calls", 0) + 2
        row |= {"var_true": sdt**2, "k": k, "null": _arm(r0, k, 1.5), "red": _arm(r1, k, 1.0)}
        row["var_true_arm"] = arm_variances(t, geo, j, p, t0, arms, cell, s1)
        row["invariant"] = _invariant(r0, r1)
        if mode == "none":
            # R1 (a = 1) by the mode-none identity c = q'F with the geometry's q, checked per
            # version on the red arm, each version on its own assessed rows (Codex round 4)
            gq = geo["q"][j]
            f_r1 = inject(t, flux, p, t0, arms1["red"])
            c_id = float(gq @ f_red)
            c_r1 = float(gq @ f_r1)
            if r1["state"] != "not_assessed":
                row["identity_ok"] = math.isclose(
                    c_id, r1["metrics"]["contrast"], rel_tol=1e-9, abs_tol=1e-13
                )
                v = r1["metrics"]["v"]
                row["r1_reject"] = abs(c_r1) / math.sqrt(k * v * 2.25) > c5.THRESHOLD
            base = r1.get("baseline") or {}
            if base.get("state") in ("pass", "fail"):
                bm = base["metrics"]
                row["identity_ok_baseline"] = math.isclose(
                    c_id, bm["delta_even"] - bm["delta_odd"], rel_tol=1e-9, abs_tol=1e-13
                )
                vb = bm["sigma_odd"] ** 2 + bm["sigma_even"] ** 2
                row["r1_reject_baseline"] = abs(c_r1) / math.sqrt(k * vb * 2.25) > c5.THRESHOLD
        rows.append(row)
    return {"rows": rows, "k": k, "s1_b": b_s1}


def _arm(r: dict, k: float, n1_div: float) -> dict:
    """One arm's scores: correction 5 (with S2's k), N1's re-score (V / 1.5) on the null arm, and
    the baseline (F1 at 774ce6e8, its variance times k)."""
    base = r.get("baseline") or {}
    out = {
        "state": r["state"],
        "reason": r["reason"] if r["state"] == "not_assessed" else None,
        "baseline_state": base.get("state"),
    }
    bm = base.get("metrics") or {}
    if base.get("state") in ("pass", "fail"):
        vb = bm["sigma_odd"] ** 2 + bm["sigma_even"] ** 2
        cb = bm["delta_even"] - bm["delta_odd"]
        out["baseline_reject"] = abs(cb) / math.sqrt(k * vb) > c5.THRESHOLD
        out["baseline_n1_reject"] = abs(cb) / math.sqrt(k * vb / n1_div) > c5.THRESHOLD
    if r["state"] == "not_assessed":
        return out
    m = r["metrics"]
    _, oe = c5.decide(m["contrast"], m["v"], k)
    out |= {
        "oe5": oe,
        "reject": oe > c5.THRESHOLD,
        "v": m["v"],
        "v_white": m["v_white"],
        "v_cov": m["v_cov"],
        "floor_used": m["floor_used"],
        "spectral_negative_fraction": m["spectral_negative_fraction"],
        "n1_reject": abs(m["contrast"]) / math.sqrt(k * m["v"] / n1_div) > c5.THRESHOLD,
    }
    return out


def _invariant(r0: dict, r1: dict) -> bool:
    """The box shifts leave the assessment and the denominator unchanged (charter, section 4)."""
    if (r0["state"] == "not_assessed") != (r1["state"] == "not_assessed"):
        return False
    if r0["state"] == "not_assessed":
        return True
    keys = ("v", "v_white", "v_cov", "lag_support_k", "sample_size")
    return all(r0["metrics"][x] == r1["metrics"][x] for x in keys)


# --- the panel replicate (binding form; not run in block CY) ----------------------------------


def losses(rng, n_star: int) -> np.ndarray:
    """(n_star, m) L losses: v0.5.17's law (0, ceil(0.04 m), ceil(0.42 m) slots with probabilities
    0.95, 0.025, 0.025), the lost slots chosen uniformly; shared by the arms."""
    sizes = np.array([0, math.ceil(0.04 * M), math.ceil(0.42 * M)])
    cat = np.minimum(np.searchsorted(np.cumsum(LOSS_P), rng.random(n_star), side="right"), 2)
    rank = np.argsort(np.argsort(rng.random((n_star, M)), axis=1), axis=1)
    return rank < sizes[cat][:, None]


def replicate(t, geos: list[dict], cell: str, seed: int, s1, mode: str = "none") -> dict:
    """One two-class panel replicate: 2 x 100 star occurrences drawn with replacement from the
    pool, then each occurrence in order (D1, section 3)."""
    rng = np.random.Generator(np.random.PCG64(seed))
    stars = rng.integers(0, len(geos), size=CLASSES * G)
    lost = losses(rng, CLASSES * G)
    occ = [occurrence(t, geos[int(s)], cell, rng, lost[i], s1, mode) for i, s in enumerate(stars)]
    return {"cell": cell, "seed": seed, "stars": stars.tolist(), "occurrences": occ}


def tally(rep: dict) -> dict:
    """Per class: the six gates of correction 5 and of the baseline, and the defects' counts."""
    out = {}
    for version in ("c5", "baseline"):
        classes = []
        for c in range(CLASSES):
            rows = [r for o in rep["occurrences"][c * G : (c + 1) * G] for r in o["rows"]]
            nk = "reject" if version == "c5" else "baseline_reject"
            n1k = "n1_reject" if version == "c5" else "baseline_n1_reject"
            r1k = "r1_reject" if version == "c5" else "r1_reject_baseline"

            def assessed(r, arm, v=version):
                if "lost" in r:
                    return False
                st = r[arm]["state"] if v == "c5" else r[arm]["baseline_state"]
                return st in ("pass", "fail")

            n_ok = sum(assessed(r, "null") for r in rows)
            lost_null = len(rows) - n_ok
            lost_red = len(rows) - sum(assessed(r, "red") for r in rows)
            null_rej = sum(bool(r["null"].get(nk)) for r in rows if assessed(r, "null"))
            red_rej = sum(bool(r["red"].get(nk)) for r in rows if assessed(r, "red"))
            n1 = sum(bool(r["null"].get(n1k)) for r in rows if assessed(r, "null"))
            r1 = sum(bool(r.get(r1k)) for r in rows if assessed(r, "red"))
            gates = {
                "null": null_rej <= C_N and n_ok > 0,
                "red": red_rej >= C_R,
                "cov_null": lost_null <= C_L,
                "cov_red": lost_red <= C_L,
            }
            classes.append(
                {
                    "rows": len(rows),
                    "assessed_null": n_ok,
                    "lost_null": lost_null,
                    "lost_red": lost_red,
                    "null_rejections": null_rej,
                    "red_rejections": red_rej,
                    "n1_rejections": n1,
                    "r1_rejections": r1,
                    "gates": gates,
                    "n1_null_pass": n1 <= C_N and n_ok > 0,
                    "r1_red_pass": r1 >= C_R,
                }
            )
        idk = "identity_ok" if version == "c5" else "identity_ok_baseline"
        id_fail = sum(
            1
            for o in rep["occurrences"]
            for r in o["rows"]
            if "lost" not in r and r.get(idk) is False
        )
        if id_fail:
            # a failed mode-none identity makes this version's R1 unresolved (Codex round 5)
            for c in classes:
                c["r1_red_pass"] = None
        out[version] = {
            "classes": classes,
            "joint_pass": all(all(c["gates"].values()) for c in classes),
            "r1_identity_failures": id_fail,
        }
    # any failed invariance makes the cell's envelope unresolved (the charter, section 4): the
    # joint pass is None, propagated as `unresolved` in the cell's result (Codex round 5)
    inv_fail = sum(
        1 for o in rep["occurrences"] for r in o["rows"] if "lost" not in r and not r["invariant"]
    )
    out["invariance_failures"] = inv_fail
    if inv_fail:
        for version in ("c5", "baseline"):
            out[version]["joint_pass"] = None
    return out


# --- the timing self-test ---------------------------------------------------------------------


def _init(seed_label: str) -> None:
    global _T, _GEOS, _S1  # noqa: PLW0603
    _T = v16.times()
    _GEOS = {}
    _S1 = s1_parameters()


def _geo(i: int) -> dict:
    if i not in _GEOS:
        _GEOS[i] = star_geometry(_T, i)
    return _GEOS[i]


def _timing_job(args: tuple) -> dict:
    """One timed star occurrence on its own self-test stream: CPU seconds and counts only."""
    label, part, star, cell, mode = args
    rng = np.random.Generator(np.random.PCG64(sd.selftest_seed(label, part)))
    t_g = time.process_time()
    geo = _geo(star)
    geo_cpu = time.process_time() - t_g
    timer: dict = {}
    t0 = time.process_time()
    occurrence(_T, geo, cell, rng, np.zeros(M, dtype=bool), _S1, mode, timer)
    total = time.process_time() - t0
    return {
        "part": part,
        "star": star,
        "cell": cell,
        "mode": mode,
        "cpu_s": total,
        "geometry_cpu_s": geo_cpu,
        "oracle_calls": timer.get("calls", 0),
        "oracle_cpu_s": timer.get("oracle", 0.0),
        "noise_cpu_s": timer.get("noise", 0.0),
        "lift_cpu_s": timer.get("lift", 0.0),
    }


def _dtref_job(args: tuple) -> dict:
    """R6-dt's reference: one R6 realization, AM2 at one slot, F1's contrast; CPU seconds only."""
    label, part, star, slot = args
    from refute.packs.tess.screen_d5 import f1_box  # noqa: PLC0415

    rng = np.random.Generator(np.random.PCG64(sd.selftest_seed(label, part)))
    geo = _geo(star)
    t0c = time.process_time()
    flux = 1.0 + _noise(_T, "R6", rng)
    err = np.full(_T.size, SIGMA0)
    s = geo["slots"][slot]
    trend, _keep, _state = c5.am2_trend(_T, flux, err, s["period"], s["t0"], BOX, 1)
    f1_box(_T, flux / trend, err / trend, s["period"], s["t0"], BOX)
    return {"part": part, "cpu_s": time.process_time() - t0c}


def timing_plan(label: str, per_cell: int, dt_occ: int, dtref: int) -> list[tuple]:
    """Stars spread over the period range: the pool's stars sorted by their slots' mean period
    (no random draw), taken at evenly spaced ranks."""
    t = v16.times()
    means = []
    for i in range(POOL_STARS):
        sl = [s["period"] for s in star_slots(t, i) if s is not None]
        means.append((float(np.mean(sl)) if sl else 0.0, i))
    order = [i for _, i in sorted(means)]

    def pick(n: int, offset: int) -> list[int]:
        return [order[(offset + (k * POOL_STARS) // n) % POOL_STARS] for k in range(n)]

    jobs = [
        ("occ", (label, f"{cell}/{j}", star, cell, "none"))
        for ci, cell in enumerate(sd.CELLS)
        for j, star in enumerate(pick(per_cell, ci))
    ]
    jobs += [
        ("occ", (label, f"dt/{j}", star, "R6", "am2")) for j, star in enumerate(pick(dt_occ, 7))
    ]
    jobs += [
        ("ref", (label, f"dt/{dt_occ + j}", star, j % M)) for j, star in enumerate(pick(dtref, 11))
    ]
    return jobs


def run_timing(
    label: str, workers: int, out: Path, per_cell: int = 10, dt_occ: int = 4, dtref: int = 6
) -> dict:
    if out.exists():
        raise SystemExit(f"refused: {out} exists")
    t_cpu, t_wall = time.process_time(), time.perf_counter()
    jobs = timing_plan(label, per_cell, dt_occ, dtref)
    plan_cpu = time.process_time() - t_cpu
    with ProcessPoolExecutor(max_workers=workers, initializer=_init, initargs=(label,)) as ex:
        futs = [ex.submit(_timing_job if kind == "occ" else _dtref_job, a) for kind, a in jobs]
        results = [f.result() for f in futs]
    occ = [r for r in results if "cell" in r]
    ref = [r for r in results if "cell" not in r]

    def stats(rows: list[dict], key: str = "cpu_s") -> dict:
        v = np.array([r[key] for r in rows], dtype=float)
        return {
            "n": int(v.size),
            "mean": float(v.mean()),
            "sd": float(v.std(ddof=1)) if v.size > 1 else 0.0,
            "max": float(v.max()),
            "sum": float(v.sum()),
        }

    by_cell = {}
    for cell in sd.CELLS:
        rows = [r for r in occ if r["cell"] == cell and r["mode"] == "none"]
        by_cell[cell] = {
            "occurrence": stats(rows),
            "oracle": stats(rows, "oracle_cpu_s"),
            "noise": stats(rows, "noise_cpu_s"),
            "lift": stats(rows, "lift_cpu_s"),
            "geometry": stats(rows, "geometry_cpu_s"),
            "oracle_calls": int(sum(r["oracle_calls"] for r in rows)),
        }
    dt_rows = [r for r in occ if r["mode"] == "am2"]
    result = {
        "schema": "refute-v0518-timing-1",
        "labels": LABELS,
        "label": label,
        "workers": workers,
        "plan": {
            "per_cell": per_cell,
            "dt_occurrences": dt_occ,
            "dt_reference": dtref,
            "jobs": len(jobs),
        },
        "by_cell": by_cell,
        "dt": {
            "occurrence": stats(dt_rows),
            "oracle": stats(dt_rows, "oracle_cpu_s"),
            "oracle_calls": int(sum(r["oracle_calls"] for r in dt_rows)),
        },
        "dt_reference": stats(ref),
        "parent_cpu_s": time.process_time() - t_cpu,
        "plan_cpu_s": plan_cpu,
        "wall_s": time.perf_counter() - t_wall,
        "provenance": provenance(),
    }
    write_out(out, result)
    return result


# --- the geometry check -----------------------------------------------------------------------


def _geometry_job(i: int) -> dict:
    t = v16.times()
    g = star_geometry(t, i)
    rows = []
    for j in range(M):
        if g["exhausted"][j]:
            rows.append(None)
            continue
        sw, sr = float(g["sd"]["W"][j]), float(g["sd"]["R6"][j])
        rows.append(
            {
                "sd_w": sw,
                "sd_r6": sr,
                "valid_w": arm_depths(sw, j, A_R1) is not None
                and arm_depths(sw, j, A_JOINT) is not None,
                "valid_r6": arm_depths(sr, j, A_R1) is not None
                and arm_depths(sr, j, A_JOINT) is not None,
            }
        )
    ev = np.linalg.eigvalsh(g["cov_r6_active"]) if g["active"].size else np.array([np.nan])
    return {
        "star": i,
        "exhausted": int(g["exhausted"].sum()),
        "lift_pd": g["chol_r6_active"] is not None,
        "min_eig_r6": float(ev.min()),
        "slots": rows,
        "periods": [None if s is None else s["period"] for s in g["slots"]],
        "t0": [None if s is None else s["t0"] for s in g["slots"]],
    }


def run_geometry(out: Path, workers: int) -> dict:
    if out.exists():
        raise SystemExit(f"refused: {out} exists")
    t_cpu = time.process_time()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        stars = list(ex.map(_geometry_job, range(POOL_STARS)))
    t = v16.times()
    h = hashlib.sha256()
    for s in stars:
        for p, z in zip(s["periods"], s["t0"], strict=True):
            h.update(b"none" if p is None else np.array([p, z], "<f8").tobytes())
    sds = {k: np.array([r[k] for s in stars for r in s["slots"] if r]) for k in ("sd_w", "sd_r6")}
    result = {
        "schema": "refute-v0518-geometry-1",
        "labels": LABELS,
        "cadences": int(t.size),
        "stars": POOL_STARS,
        "slots_per_star": M,
        "geometry_sha256": h.hexdigest(),
        "exhausted_slots": int(sum(s["exhausted"] for s in stars)),
        "invalid_sizing_slots": {
            "W": int(sum(1 for s in stars for r in s["slots"] if r and not r["valid_w"])),
            "R6": int(sum(1 for s in stars for r in s["slots"] if r and not r["valid_r6"])),
        },
        "lift_incompatible_stars": [s["star"] for s in stars if not s["lift_pd"]],
        "min_eig_r6": float(min(s["min_eig_r6"] for s in stars)),
        "sigma_true_ppm": {
            k: {
                "min": float(v.min() * 1e6),
                "median": float(np.median(v) * 1e6),
                "max": float(v.max() * 1e6),
            }
            for k, v in sds.items()
        },
        "per_star": stars,
        "cpu_seconds_parent": time.process_time() - t_cpu,
        "provenance": provenance(),
    }
    write_out(out, result)
    return result


# --- records ------------------------------------------------------------------------------------


CORE = [
    "docs/validation/v0.5.18/tools/sim18.py",
    "docs/validation/v0.5.18/tools/seeds18.py",
    "docs/validation/v0.5.18/tools/f1c5.py",
    "docs/validation/v0.5.16/tools/d2_sim.py",
    "docs/validation/v0.5.17/tools/seeds17.py",
    "src/refute/packs/tess/screen_d5.py",
    "src/refute/packs/tess/detrend.py",
    "src/refute/packs/tess/synthetic.py",
    V0517_CHECK,
]


def provenance() -> dict:
    return {
        "core": {c: hashlib.sha256((ROOT / c).read_bytes()).hexdigest() for c in CORE},
        "python": sys.version,
        "numpy": np.__version__,
        "s1_pi_lambda": list(s1_parameters()),
    }


def write_out(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(obj, indent=1, allow_nan=False) + "\n")


def main() -> int:
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "geometry":
        r = run_geometry(Path(a[1]), int(os.environ.get("REFUTE_WORKERS", "10")))
        print(
            json.dumps(
                {
                    k: r[k]
                    for k in (
                        "geometry_sha256",
                        "exhausted_slots",
                        "invalid_sizing_slots",
                        "lift_incompatible_stars",
                        "cpu_seconds_parent",
                    )
                }
            )
        )
        return 0
    if len(a) == 4 and a[0] == "timing":
        r = run_timing(a[1], int(a[2]), Path(a[3]))
        print(
            json.dumps(
                {
                    "by_cell": {c: v["occurrence"]["mean"] for c, v in r["by_cell"].items()},
                    "dt": r["dt"]["occurrence"]["mean"],
                    "dt_reference": r["dt_reference"]["mean"],
                    "wall_s": r["wall_s"],
                }
            )
        )
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
