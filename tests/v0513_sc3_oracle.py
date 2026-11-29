"""The independent, test-only oracle of specification correction 3, revision 4 (adopted, #218
comment 7250204519; ``docs/plans/v0.5.13-spec-correction-3-r4.md``, SHA-256 72fa6ab6...9481), with
its dated correction of 2026-11-29. Exploratory, ``method_status: not_validated``.

**Written from the texts.** It imports nothing from ``src/`` and does not read
``docs/validation/v0.5.13/tools/av1_rules.py``; ``tests/test_v0513_sc3.py`` checks its imports.
The texts:
- F1 as frozen (``docs/plans/v0.5.11-spec.md`` section 6, correction 1's input rule): the valid
  points, sigma in [1e-12, 1e3], at least 20 valid points, the epochs
  ``k = floor((t - t0)/P + 0.5)``, the in-transit set ``|t - (t0 + kP)| <= T/2``, at least 3
  in-transit points in an epoch, ``OE_box > 3``;
- correction 2, revision 1, section 4: the baseline ``d(t, 0) > T`` with at least 10 points;
  ``m_b`` and ``s2`` over it; bins of width T, a bin counted with at least 2 points, at least 3
  bins; ``mu_k``, ``W_k``, ``B``, ``mu_bar``, ``Q0``, ``C`` (a positive prefix sum); ``W_par,e``,
  ``W_par``, ``N_eff,par`` and ``sigma_par^2 = s2/W_par + sigma_r^2/N_eff,par``;
- correction 3, revision 4, section 4: rule 1 (``w~ = min(w, 100 * median_b(w))``, the median as
  ``numpy.median`` computes it, the capped weights in ``m_b``, ``s2`` and every grid's bins),
  rule 2 (grids j = 0..3, ``floor((t - (t_min + j*T/4)) / T)`` with ``t_min`` the minimum of the
  valid times; ``R_j = (Q0_j - s2 (M_j - 1)) / C_j``; ``sigma_r^2 = max(0, max(R_0, mean_j R_j))``
  clipped once), its guards and reasons (an invalid bin index, fewer than 3 bins in any grid,
  ``C_j <= 0`` or non-finite arithmetic give "noise unavailable (baseline or bins)"), and the
  recorded metrics.

**The record's form** is the one the corrected ``screen_d5.f1_box`` returns: ``state``,
``reason``, ``coverage``, ``coverage_unit``, ``metrics`` and ``threshold``. A ``not_assessed``
record holds ``dropped`` and ``valid`` only (and empty metrics for a numerical failure).
"""

from __future__ import annotations

import math

import numpy as np

KAPPA = 100.0
K = 4
THRESHOLD = 3.0
SIGMA_MIN, SIGMA_MAX = 1e-12, 1e3
INT_EXACT = float(2**53)
UNIT = "parity epochs with data"
NOISE_REASON = "noise unavailable (baseline or bins)"


class _NumericalFailureError(Exception):
    pass


def _record(state, reason, coverage=0, metrics=None) -> dict:
    return {"state": state, "reason": reason, "coverage": int(coverage), "coverage_unit": UNIT,
            "metrics": dict(metrics or {}), "threshold": THRESHOLD}  # fmt: skip


def _finite(*v) -> bool:
    return all(x is not None and math.isfinite(x) for x in v)


def phase_distance(t, period, t0):
    return np.abs(np.mod(t - t0 + period / 2.0, period) - period / 2.0)


def cap(wb: np.ndarray) -> tuple[np.ndarray, float, int]:
    """Rule 1: (capped weights, the cap, how many were capped)."""
    c = KAPPA * float(np.median(wb))
    return np.minimum(wb, c), c, int(np.sum(wb > c))


def kish(w: np.ndarray) -> float:
    return float(np.sum(w)) ** 2 / float(np.sum(w * w))


def grid(tb, fb, wt, s2: float, t_min: float, duration: float, j: int):
    """Grid j's quantities (a dict), or the guard that fails (a string): "index", "bins" or
    "arithmetic"."""
    x = np.floor((tb - (t_min + j * duration / K)) / duration)
    if x.size and (not np.all(np.isfinite(x)) or float(np.max(np.abs(x))) >= INT_EXACT):
        return "index"
    idx = x.astype(np.int64)
    keys = sorted(set(idx.tolist()))
    mus, ws = [], []
    for key in keys:  # bins in index order
        sel = idx == key
        if int(sel.sum()) < 2:
            continue
        wk = float(np.sum(wt[sel]))
        mus.append(float(np.sum(wt[sel] * fb[sel])) / wk)
        ws.append(wk)
    if len(mus) < 3:
        return "bins"
    mu, wk = np.array(mus), np.array(ws)
    big_b = float(np.sum(wk))
    mu_bar = float(np.sum(wk * mu) / big_b)
    q0 = float(np.sum(wk * (mu - mu_bar) ** 2))
    before = np.concatenate(([0.0], np.cumsum(wk)[:-1]))
    c = float(2.0 * np.sum(wk * (before / big_b)))
    if not _finite(big_b, mu_bar, q0, c) or not np.all(np.isfinite(mu)) or c <= 0:
        return "arithmetic"
    r = (q0 - s2 * (mu.size - 1)) / c
    if not math.isfinite(r):
        return "arithmetic"
    return {"mu": mu, "W": wk, "B": big_b, "mu_bar": mu_bar, "Q0": q0, "C": c,
            "M": int(mu.size), "R": r}  # fmt: skip


def noise(t, f, w, period, t0, duration):
    """F1's noise under rules 1 and 2: a dict (``s2``, ``sigma_r2``, ``m_b``, the report metrics
    and the four grids), or a dict with ``why`` when unavailable."""
    base = phase_distance(t, period, t0) > duration
    tb, fb, wb = t[base], f[base], w[base]
    n_b = int(tb.size)
    if n_b < 10:
        return {"why": "baseline"}
    wt, c, n_capped = cap(wb)
    sw = float(np.sum(wt))
    if not math.isfinite(sw) or sw <= 0:
        return {"why": "m_b"}
    m_b = float(np.sum(wt * fb) / sw)
    if not math.isfinite(m_b):
        return {"why": "m_b"}
    s2 = float(np.sum(wt * (fb - m_b) ** 2) / (n_b - 1))
    if not math.isfinite(s2) or s2 <= 0:
        return {"why": "s2"}
    t_min = float(t.min())
    grids = []
    for j in range(K):
        g = grid(tb, fb, wt, s2, t_min, duration, j)
        if isinstance(g, str):
            return {"why": f"grid {j}: {g}"}
        grids.append(g)
    mean = sum(g["R"] for g in grids) / K
    if not math.isfinite(mean):
        return {"why": "mean"}
    r0 = grids[0]["R"]
    metrics = {
        "baseline_weight_cap": c,
        "baseline_points_capped": n_capped,
        "baseline_kish_n": kish(wb),
        "baseline_kish_n_capped": kish(wt),
        "red_r0": r0,
        "red_shift_mean": mean,
        "red_bins": [g["M"] for g in grids],
    }
    return {"s2": s2, "sigma_r2": max(0.0, max(r0, mean)), "m_b": m_b, "metrics": metrics,
            "grids": grids, "n_b": n_b, "t_min": t_min}  # fmt: skip


def f1(time, flux, flux_err, period, t0, duration) -> dict:
    """F1 under correction 3, revision 4: the corrected record."""
    try:
        with np.errstate(all="ignore"):
            return _f1(time, flux, flux_err, period, t0, duration)
    except _NumericalFailureError as exc:
        return _record("not_assessed", f"numerical failure: {exc}")
    except (ArithmeticError, ValueError, TypeError) as exc:  # the frozen containment (section 6)
        return _record("not_assessed", f"numerical failure: {type(exc).__name__}")


def _epochs(t, period, t0):
    x = np.floor((t - t0) / period + 0.5)
    if x.size and (not np.all(np.isfinite(x)) or float(np.max(np.abs(x))) >= INT_EXACT):
        raise _NumericalFailureError("ValueError")
    return x.astype(np.int64)


def _f1(time, flux, flux_err, period, t0, duration) -> dict:
    if not _finite(period, t0, duration) or period <= 0 or duration <= 0:
        return _record("not_assessed", "candidate not finite or not positive")
    t, f, s = (np.asarray(x, dtype=float) for x in (time, flux, flux_err))
    ok = np.isfinite(t) & np.isfinite(f) & np.isfinite(s) & (s > 0)
    counts = {"dropped": int((~ok).sum()), "valid": int(ok.sum())}
    sm = s[np.isfinite(t) & np.isfinite(f)]
    if not np.all(np.isfinite(sm) & (sm >= SIGMA_MIN) & (sm <= SIGMA_MAX)):
        return _record("not_assessed", "invalid_uncertainty", 0, counts)
    t, f, s = t[ok], f[ok], s[ok]
    if t.size < 20:
        return _record("not_assessed", "fewer than 20 valid points", 0, counts)
    w = 1.0 / s**2
    k = _epochs(t, period, t0)
    in_tr = np.abs(t - (t0 + k * period)) <= duration / 2.0
    par = {}
    for parity, name in ((1, "odd"), (0, "even")):
        sel = in_tr & (np.mod(k, 2) == parity)
        ks, n_in = np.unique(k[sel], return_counts=True)
        par[name] = (sel, ks, int((n_in >= 3).sum()))
    coverage = par["odd"][2] + par["even"][2]
    nz = noise(t, f, w, period, t0, duration)
    if "why" in nz:
        return _record("not_assessed", NOISE_REASON, coverage, counts)
    s2, sr2, m_b = nz["s2"], nz["sigma_r2"], nz["m_b"]
    out = {}
    for name in ("odd", "even"):
        sel, ks, good = par[name]
        n = int(sel.sum())
        if good == 0 or n < 3:
            return _record("not_assessed", f"too few in-transit points for the {name} parity",
                           coverage, counts)  # fmt: skip
        sw = float(np.sum(w[sel]))
        m_in = float(np.sum(w[sel] * f[sel]) / sw) if sw > 0 else math.nan
        w_e = np.bincount(np.searchsorted(ks, k[sel]), weights=w[sel])
        w_par = float(np.sum(w_e))
        n_eff = w_par**2 / float(np.sum(w_e**2))
        var = s2 / w_par + sr2 / n_eff
        if not _finite(m_in, var):
            return _record("not_assessed", f"depth or pink noise unavailable for the {name} "
                           "parity", coverage, counts)  # fmt: skip
        out[name] = (m_in, var, n, int(ks.size), n_eff, w_par)
    denom = math.sqrt(out["odd"][1] + out["even"][1])
    if not math.isfinite(denom) or denom <= 0:
        return _record("not_assessed", "denominator not positive", coverage, counts)
    for name in ("odd", "even"):
        if out[name][1] <= 0.0:
            return _record("not_assessed", f"depth or pink noise unavailable for the {name} "
                           "parity", coverage, counts)  # fmt: skip
    oe = abs(out["odd"][0] - out["even"][0]) / denom
    if not math.isfinite(oe):
        return _record("not_assessed", "OE_box not finite", coverage, counts)
    (mo, vo, no, eo, fo, wo), (me, ve, ne, ee, fe, we) = out["odd"], out["even"]
    metrics = {
        **counts,
        "oe_box": oe,
        "delta_odd": m_b - mo,
        "delta_even": m_b - me,
        "sigma_odd": math.sqrt(vo),
        "sigma_even": math.sqrt(ve),
        "n_odd": no,
        "n_even": ne,
        "epochs_odd": eo,
        "epochs_even": ee,
        "epochs_eff_odd": fo,
        "epochs_eff_even": fe,
        "s2": s2,
        "weight_odd": wo,
        "weight_even": we,
        "sigma_r": math.sqrt(sr2),
        **nz["metrics"],
    }
    state = "fail" if oe > THRESHOLD else "pass"
    return _record(state, f"OE_box {oe:.3f} vs {THRESHOLD}", coverage, metrics)
