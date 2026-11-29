"""AV1 (#218): F1 under specification correction 3, revision 2 (rule 1, the weight cap; rule 2, the
red term averaged over four bin shifts with grid 0 as a floor), implemented OUTSIDE ``src/`` from
the texts, for the exploratory check of rule 2. Labels: exploratory, post hoc, method_status:
not_validated. It decides nothing.

**Sources** (the texts, not the code):
- ``docs/plans/v0.5.13-spec-correction-3-r2.md``, section 4 (rules 1 and 2, the guards, the
  recorded metrics, what stays unchanged);
- ``docs/plans/v0.5.12-spec-correction-2-r1.md``, section 4 (s2, the bins, B, mu_bar, Q0, C with a
  positive prefix sum, W_par, N_eff,par, sigma_par^2) and the frozen F1 of
  ``docs/plans/v0.5.11-spec.md`` with correction 1 (the valid points, sigma in [1e-12, 1e3], the
  epochs, the in-transit window, OE_box > 3).

``src/`` is not imported here. The bins are computed by ``numpy.bincount`` over the grid's sorted
distinct indices; each grid keeps the bins with at least 2 points, in index order.
"""

from __future__ import annotations

import math

import numpy as np

KAPPA = 100.0  # rule 1
K = 4  # rule 2: grids j = 0..3, shifted by j T / 4
THRESHOLD = 3.0
MIN_VALID = 20
MIN_IN_PER_EPOCH = 3
MIN_BASELINE = 10
MIN_BINS = 3
SIGMA_MIN, SIGMA_MAX = 1e-12, 1e3
INT_EXACT = float(2**53)
NOISE_NA = "noise unavailable (baseline or bins)"


def _na(reason: str, coverage: int = 0, extra: dict | None = None) -> dict:
    return {"state": "not_assessed", "reason": reason, "coverage": int(coverage),
            "metrics": dict(extra or {})}  # fmt: skip


def _fin(*v) -> bool:
    return all(x is not None and math.isfinite(x) for x in v)


def grid_red(tb, fb, wt, s2: float, t_min: float, duration: float, j: int):
    """One grid's (R_j, bins), or a reason string when the grid is invalid."""
    x = np.floor((tb - (t_min + j * duration / K)) / duration)
    if x.size and (not np.all(np.isfinite(x)) or float(np.max(np.abs(x))) >= INT_EXACT):
        return "index"
    keys, inv = np.unique(x.astype(np.int64), return_inverse=True)
    inv = inv.ravel()
    n = np.bincount(inv, minlength=keys.size)
    sw = np.bincount(inv, weights=wt, minlength=keys.size)
    swf = np.bincount(inv, weights=wt * fb, minlength=keys.size)
    keep = n >= 2
    m = int(keep.sum())
    if m < MIN_BINS:
        return "bins"
    wk = sw[keep]
    mu = swf[keep] / wk
    big_b = float(np.sum(wk))
    mu_bar = float(np.sum(wk * mu) / big_b)
    q0 = float(np.sum(wk * (mu - mu_bar) ** 2))
    prefix = np.concatenate(([0.0], np.cumsum(wk)[:-1]))
    c = float(2.0 * np.sum(wk * (prefix / big_b)))
    if not _fin(big_b, mu_bar, q0, c) or not np.all(np.isfinite(mu)) or c <= 0:
        return "arithmetic"
    r = (q0 - s2 * (m - 1)) / c
    return ("arithmetic", m) if not math.isfinite(r) else (r, m)


def noise(t, f, w, period, t0, duration):
    """(s2, sigma_r2, m_b, metrics) under rules 1 and 2, or (None, why, None, metrics)."""
    base = np.abs(np.mod(t - t0 + period / 2.0, period) - period / 2.0) > duration
    tb, fb, wb = t[base], f[base], w[base]
    n_b = int(tb.size)
    if n_b < MIN_BASELINE:
        return None, "baseline", None, {}
    cap = KAPPA * float(np.median(wb))
    wt = np.minimum(wb, cap)
    met = {
        "baseline_weight_cap": cap,
        "baseline_points_capped": int(np.sum(wb > cap)),
        "baseline_kish_n": float(np.sum(wb)) ** 2 / float(np.sum(wb * wb)),
        "baseline_kish_n_capped": float(np.sum(wt)) ** 2 / float(np.sum(wt * wt)),
    }
    m_b = float(np.sum(wt * fb) / np.sum(wt))
    if not math.isfinite(m_b):
        return None, "m_b", None, met
    s2 = float(np.sum(wt * (fb - m_b) ** 2) / (n_b - 1))
    if not math.isfinite(s2) or s2 <= 0:
        return None, "s2", None, met
    t_min = float(t.min())
    rs, bins = [], []
    for j in range(K):
        got = grid_red(tb, fb, wt, s2, t_min, duration, j)
        if isinstance(got, str) or isinstance(got[0], str):
            return None, f"grid {j}: {got if isinstance(got, str) else got[0]}", None, met
        rs.append(got[0])
        bins.append(got[1])
    mean = sum(rs) / K
    if not math.isfinite(mean):
        return None, "mean", None, met
    met |= {"red_r0": rs[0], "red_shift_mean": mean, "red_bins": bins}
    return s2, max(0.0, max(rs[0], mean)), m_b, met


def f1(time, flux, flux_err, period, t0, duration) -> dict:
    """F1 under correction 3, revision 2: pass, fail or not_assessed."""
    with np.errstate(all="ignore"):
        try:
            return _f1(time, flux, flux_err, period, t0, duration)
        except (ArithmeticError, ValueError, TypeError) as exc:
            return _na(f"numerical failure: {type(exc).__name__}")


def _f1(time, flux, flux_err, period, t0, duration) -> dict:
    if not (_fin(period, t0, duration) and period > 0 and duration > 0):
        return _na("candidate not finite or not positive")
    t, f, s = (np.asarray(x, dtype=float) for x in (time, flux, flux_err))
    ok = np.isfinite(t) & np.isfinite(f) & np.isfinite(s) & (s > 0)
    counts = {"dropped": int((~ok).sum()), "valid": int(ok.sum())}
    sm = s[np.isfinite(t) & np.isfinite(f)]
    if not np.all(np.isfinite(sm) & (sm >= SIGMA_MIN) & (sm <= SIGMA_MAX)):
        return _na("invalid_uncertainty", 0, counts)
    t, f, s = t[ok], f[ok], s[ok]
    if t.size < MIN_VALID:
        return _na("fewer than 20 valid points", 0, counts)
    w = 1.0 / s**2
    kf = np.floor((t - t0) / period + 0.5)
    if kf.size and (not np.all(np.isfinite(kf)) or float(np.max(np.abs(kf))) >= INT_EXACT):
        raise ValueError("epoch index")
    k = kf.astype(np.int64)
    in_tr = np.abs(t - (t0 + k * period)) <= duration / 2.0
    par = {}
    for parity, name in ((1, "odd"), (0, "even")):
        sel = in_tr & (np.mod(k, 2) == parity)
        ks, n_in = np.unique(k[sel], return_counts=True)
        par[name] = (sel, ks, int((n_in >= MIN_IN_PER_EPOCH).sum()))
    coverage = par["odd"][2] + par["even"][2]
    s2, sigma_r2, m_b, met = noise(t, f, w, period, t0, duration)
    if s2 is None:  # sigma_r2 holds which guard (a diagnostic field, outside the record's form)
        return _na(NOISE_NA, coverage, counts) | {"detail": sigma_r2, "noise_metrics": met}
    out = {}
    for name in ("odd", "even"):
        sel, ks, good = par[name]
        n = int(sel.sum())
        if good == 0 or n < MIN_IN_PER_EPOCH:
            return _na(f"too few in-transit points for the {name} parity", coverage, counts)
        m_in = float(np.sum(w[sel] * f[sel]) / np.sum(w[sel]))
        w_e = np.bincount(np.searchsorted(ks, k[sel]), weights=w[sel])
        w_par = float(np.sum(w_e))
        n_eff = w_par**2 / float(np.sum(w_e**2))
        var = s2 / w_par + sigma_r2 / n_eff
        if not _fin(m_in, var) or var <= 0:
            reason = f"depth or pink noise unavailable for the {name} parity"
            return _na(reason, coverage, counts)
        out[name] = (m_in, var, n_eff, w_par)
    (m_odd, v_odd, e_odd, w_odd), (m_even, v_even, e_even, w_even) = out["odd"], out["even"]
    denom = math.sqrt(v_odd + v_even)
    if not math.isfinite(denom) or denom <= 0:
        return _na("denominator not positive", coverage, counts)
    oe = abs(m_odd - m_even) / denom
    if not math.isfinite(oe):
        return _na("OE_box not finite", coverage, counts)
    metrics = {**counts, **met, "oe_box": oe, "delta_odd": m_b - m_odd,
               "delta_even": m_b - m_even, "sigma_odd": math.sqrt(v_odd),
               "sigma_even": math.sqrt(v_even), "epochs_eff_odd": e_odd,
               "epochs_eff_even": e_even, "weight_odd": w_odd, "weight_even": w_even,
               "s2": s2, "sigma_r": math.sqrt(sigma_r2)}  # fmt: skip
    state = "fail" if oe > THRESHOLD else "pass"
    return {"state": state, "reason": f"OE_box {oe:.3f} vs {THRESHOLD}", "coverage": coverage,
            "metrics": metrics}  # fmt: skip
