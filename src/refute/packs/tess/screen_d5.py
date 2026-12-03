"""The screen of battery version 5 (discovery version 5): level 1, never a verdict.

Implements the frozen specification docs/plans/v0.5.11-spec.md (commit ab828ce, SHA-256
``SPEC_SHA256``), v0.5.11, exploratory, ``method_status: not_validated``.

- **The core** is F1, decided by OE_box alone (K25 Eq. 11, threshold 3).
- **Report-only:** F1_trap, F2, F3, F4 and U1. Their paper thresholds are displayed, never
  applied.
- **Inputs:** the version-2 gauntlet's flattened curve and final candidate, plus the star record
  for F3. They are never written.
- **Separation:** nothing here enters ``aggregate`` or any legacy rule, and no random number is
  drawn.
- **Containment:** a numerical failure never leaves this module.
  - In F1 it gives ``not_assessed``.
  - In a report-only quantity it gives ``unavailable``, for that quantity and for those that
    depend on the same fit. The core, the other quantities and level 2 are unaffected.

Every [choice] of the specification is implemented as written. The equations' sources are in
docs/plans/sources/v0.5.11-screen-papers-2026-11-24.md. No GPL implementation was read.

**Correction 1** (docs/plans/v0.5.11-spec-correction-1.md, SHA-256 ``CORRECTION_SHA256``): every
sigma of the cadences with finite time and flux must be finite and in [1e-12, 1e3]. Otherwise F1
is ``not_assessed`` and each report-only quantity ``unavailable``, with the reason
``invalid_uncertainty``. The weight is the unscaled 1/sigma^2.

**Correction 2** (docs/plans/v0.5.12-spec-correction-2-r1.md, revision 1, adopted at SHA-256
``CORRECTION_2_SHA256``): F1's noise by parity. ``s2`` is the baseline's reduced chi-square, the
red variance is the inverse-variance weighted moment of the bin means with a positive prefix sum
for C, and each parity's variance is ``s2/W_par + sigma_r^2/N_eff,par``; the OE numerator is the
difference of the two in-transit weighted means. F2 and U1 keep ``_noise`` (a declared
report-only limit).

**Correction 3** (docs/plans/v0.5.13-spec-correction-3-r4.md, revision 4, adopted at SHA-256
``CORRECTION_3_SHA256``, with its dated correction of 2026-11-29), in F1's noise only:
- rule 1, every baseline weight capped at ``100 * median_b(w)`` (the median as ``numpy.median``
  computes it), the capped weights in ``m_b``, ``s2`` and every grid's bins;
- rule 2, the red term on four bin grids of width T shifted by T/4 from the minimum of the valid
  times, ``sigma_r^2 = max(0, max(R_0, mean_j R_j))``, clipped once; an invalid bin index, fewer
  than 3 bins in any grid, ``C_j <= 0`` or non-finite arithmetic gives "noise unavailable
  (baseline or bins)";
- the assessed record carries ``baseline_weight_cap``, ``baseline_points_capped``,
  ``baseline_kish_n``, ``baseline_kish_n_capped``, ``red_r0``, ``red_shift_mean`` and
  ``red_bins``. Grid 0 keeps the summation order of correction 2's bins.

**Correction 5** (docs/plans/v0.5.18-f1-correction-5.md, SHA-256 ``CORRECTION_5_SHA256``), ported
in v0.5.19 from its oracle as ``f1_c5``: OE5 = |c| / sqrt(max(V_white, h^T Sigma_hat h)), with F1
above as its baseline. It is not adopted: ``f1_box`` and ``compute_screen`` are unchanged and the
screen does not call it.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

SPEC_SHA256 = "d498a82ada2e31a5b47768d58d6af2e19af0a3c5e35364693f04886068612f15"
CORRECTION_SHA256 = "62a5532f01c498901dd2c1546ad428e33cb4669efa14caf3d80d57f9b19b6df7"
CORRECTION_2_SHA256 = "c24e7fd936929d713f53755b53233cc453e3e65a043f887b2f9e1511869873db"
CORRECTION_3_SHA256 = "72fa6ab6baafd2f87f82cab0e4ef9751b0ec82184a963324a0d5350259129481"
CAP_KAPPA = 100.0  # correction 3, rule 1: the cap on baseline weights, a multiple of the median
RED_GRIDS = 4  # correction 3, rule 2: the bin grids, shifted by T/4
SIGMA_MIN, SIGMA_MAX = 1e-12, 1e3  # correction 1: the input range of sigma, both ends included
INVALID_UNCERTAINTY = "invalid_uncertainty"
LABELS = ["exploratory", "method_status: not_validated"]
GATE_TEST = "snr"
F1_THRESHOLD = 3.0
MIN_VALID = 20
MIN_IN_PER_EPOCH = 3
MIN_BASELINE = 10
MIN_BINS = 3
MIN_CELL_IN = 3
MIN_CELL_REF = 10
MIN_FRED_CELLS = 10
N_TCE = 1
F2_MAX_DURATION_RATIO = 0.1
Q_IN_REDUCED = (0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4)
MAX_COND = 1e12
F1_UNIT = "parity epochs with data"
PAPER = {
    "F1_trap": {"OE_trap": 3.0, "OE_trap_T": 10.0},
    "F2": {"MS4": 0.0, "MS5": -1.0, "MS6": -1.0, "F_red_bypass": 1.8, "depth_ratio": 0.1},
    "F3": {"Rp_earth": 22.0},
    "F4": {"V": 1.5},
    "U1": {"MS1": 0.2, "MS2": 0.8, "MS3": 0.8},
}
UNITS = {
    "F1_trap": "fit cadences",
    "F2": "phase cells with data",
    "F3": "fit cadences",
    "F4": "fit cadences",
    "U1": "phase cells with data",
}
NUMERICAL = (ArithmeticError, ValueError, TypeError, np.linalg.LinAlgError)
F2_FLAGS = {"would_be_significant": None, "exception_first_condition": None}


# --- shared quantities (spec section 5) -------------------------------------------------------


def _finite(*values) -> bool:
    return all(v is not None and math.isfinite(v) for v in values)


def _wmean(x: np.ndarray, w: np.ndarray) -> float | None:
    if x.size == 0:
        return None
    sw = float(np.sum(w))
    if not math.isfinite(sw) or sw <= 0:
        return None
    m = float(np.sum(w * x) / sw)
    return m if math.isfinite(m) else None


def _wstd(x: np.ndarray, w: np.ndarray) -> float | None:
    m = _wmean(x, w)
    if m is None:
        return None
    v = float(np.sum(w * (x - m) ** 2) / np.sum(w))
    return math.sqrt(v) if math.isfinite(v) and v >= 0 else None


INT_EXACT = float(2**53)  # integers above this are not exact in a float64


def _as_index(x: np.ndarray) -> np.ndarray:
    """Floats that hold integers, cast to int64 only when finite and exactly representable;
    otherwise a ValueError, which the guards turn into not_assessed or unavailable."""
    if x.size and (not np.all(np.isfinite(x)) or float(np.max(np.abs(x))) >= INT_EXACT):
        raise ValueError("an epoch or bin index is not finite or not exactly representable")
    return x.astype(np.int64)


def _epochs(t: np.ndarray, period: float, t0: float) -> np.ndarray:
    return _as_index(np.floor((t - t0) / period + 0.5))


def _phase_distance(t: np.ndarray, period: float, t0: float, phi: float) -> np.ndarray:
    return np.abs(np.mod(t - t0 - phi * period + period / 2.0, period) - period / 2.0)


def _valid(time, flux, flux_err):
    """The valid points of the frozen predicate (t, f and sigma finite, sigma > 0) and the count
    dropped."""
    t, f, s = (np.asarray(x, dtype=float) for x in (time, flux, flux_err))
    ok = np.isfinite(t) & np.isfinite(f) & np.isfinite(s) & (s > 0)
    return t[ok], f[ok], s[ok], int((~ok).sum())


def _sigma_in_range(time, flux, flux_err) -> bool:
    """Correction 1: every sigma of the cadences with finite t and f is finite and in
    [SIGMA_MIN, SIGMA_MAX]."""
    t, f, s = (np.asarray(x, dtype=float) for x in (time, flux, flux_err))
    sm = s[np.isfinite(t) & np.isfinite(f)]
    with np.errstate(invalid="ignore"):
        return bool(np.all(np.isfinite(sm) & (sm >= SIGMA_MIN) & (sm <= SIGMA_MAX)))


def _weights(s: np.ndarray) -> np.ndarray:
    """The weights of the valid set: the unscaled 1/sigma^2 of section 5. Under correction 1
    every sigma is in [1e-12, 1e3], so every weight is in [1e-6, 1e24] and, for up to 1e7
    points, no sum or weighted mean can overflow (the correction's section 4)."""
    return 1.0 / s**2


def _candidate_ok(period, t0, duration) -> bool:
    return _finite(period, t0, duration) and period > 0 and duration > 0


def _noise(t, f, w, period, t0, duration):
    """(sigma_w, sigma_r, baseline mask), or (None, None, mask) when unavailable."""
    base = _phase_distance(t, period, t0, 0.0) > duration
    tb, fb, wb = t[base], f[base], w[base]
    if tb.size < MIN_BASELINE:
        return None, None, base
    sigma_w = _wstd(fb, wb)
    if sigma_w is None:
        return None, None, base
    t_first = float(t.min())
    idx = _as_index(np.floor((tb - t_first) / duration))
    means, weights, counts = [], [], []
    for m in np.unique(idx):
        sel = idx == m
        if int(sel.sum()) < 2:
            continue
        mean = _wmean(fb[sel], wb[sel])
        if mean is None:
            return None, None, base
        means.append(mean)
        weights.append(float(wb[sel].sum()))
        counts.append(int(sel.sum()))
    if len(means) < MIN_BINS:
        return None, None, base
    means_a, weights_a, counts_a = np.array(means), np.array(weights), np.array(counts)
    sigma_bin = _wstd(means_a, weights_a)
    if sigma_bin is None:
        return None, None, base
    expected = float(np.mean(sigma_w**2 / counts_a))
    sigma_r2 = max(0.0, sigma_bin**2 - expected)
    if not _finite(sigma_r2):
        return None, None, base
    return sigma_w, math.sqrt(sigma_r2), base


def _red_grid(tb, fb, wt, s2, t_min, duration, j):
    """Grid j of correction 3's rule 2: the baseline's bins of width T from ``t_min + j T/4``,
    each counted with at least 2 points, on the capped weights ``wt``. Returns a dict (``mu`` and
    ``W``, the retained bins in index order; ``B``, ``mu_bar``, ``Q0``, ``C``, ``M`` and the
    unclipped ``R = (Q0 - s2 (M - 1)) / C``), or None when the grid is unavailable (an index that
    is not finite or not exactly representable, fewer than 3 bins, ``C <= 0`` or non-finite
    arithmetic). Grid 0's arithmetic is correction 2's, in the same order."""
    x = np.floor((tb - (t_min + j * duration / RED_GRIDS)) / duration)
    if x.size and (not np.all(np.isfinite(x)) or float(np.max(np.abs(x))) >= INT_EXACT):
        return None
    idx = x.astype(np.int64)
    means, weights = [], []
    for m in np.unique(idx):
        sel = idx == m
        if int(sel.sum()) < 2:
            continue
        mean = _wmean(fb[sel], wt[sel])
        if mean is None:
            return None
        means.append(mean)
        weights.append(float(wt[sel].sum()))
    if len(means) < MIN_BINS:
        return None
    mu, wk = np.array(means), np.array(weights)
    big_b = float(np.sum(wk))
    mu_bar = float(np.sum(wk * mu) / big_b)
    q0 = float(np.sum(wk * (mu - mu_bar) ** 2))
    prefix = np.concatenate(([0.0], np.cumsum(wk)[:-1]))
    c = float(2.0 * np.sum(wk * (prefix / big_b)))
    if not _finite(big_b, mu_bar, q0, c) or c <= 0:
        return None
    r = (q0 - s2 * (mu.size - 1)) / c
    if not _finite(r):
        return None
    return {"mu": mu, "W": wk, "B": big_b, "mu_bar": mu_bar, "Q0": q0, "C": c,
            "M": int(mu.size), "R": r}  # fmt: skip


def _kish(w: np.ndarray) -> float:
    return float(np.sum(w)) ** 2 / float(np.sum(w * w))


def _noise_f1(t, f, w, period, t0, duration):
    """F1's noise (correction 2 revision 1, section 4, with correction 3's rules 1 and 2):
    (s2, sigma_r^2, m_b, metrics), or None when unavailable (fewer than 10 baseline points,
    non-finite arithmetic, s2 <= 0, or any grid unavailable). ``metrics`` holds the cap's and
    rule 2's report-only values."""
    base = _phase_distance(t, period, t0, 0.0) > duration
    tb, fb, wb = t[base], f[base], w[base]
    n_b = int(tb.size)
    if n_b < MIN_BASELINE:
        return None
    cap = CAP_KAPPA * float(np.median(wb))
    wt = np.minimum(wb, cap)
    m_b = _wmean(fb, wt)
    if m_b is None:
        return None
    s2 = float(np.sum(wt * (fb - m_b) ** 2) / (n_b - 1))
    if not math.isfinite(s2) or s2 <= 0:
        return None
    t_min = float(t.min())
    grids = [_red_grid(tb, fb, wt, s2, t_min, duration, j) for j in range(RED_GRIDS)]
    if any(g is None for g in grids):
        return None
    r0 = grids[0]["R"]
    shift_mean = sum(g["R"] for g in grids) / RED_GRIDS
    if not math.isfinite(shift_mean):
        return None
    metrics = {
        "baseline_weight_cap": cap,
        "baseline_points_capped": int(np.sum(wb > cap)),
        "baseline_kish_n": _kish(wb),
        "baseline_kish_n_capped": _kish(wt),
        "red_r0": r0,
        "red_shift_mean": shift_mean,
        "red_bins": [g["M"] for g in grids],
    }
    return s2, max(0.0, max(r0, shift_mean)), m_b, metrics


def _pink(sigma_w: float, sigma_r: float, n: int, n_epochs: int) -> float | None:
    if n <= 0 or n_epochs <= 0:
        return None
    v = math.sqrt(sigma_w**2 / n + sigma_r**2 / n_epochs)
    return v if math.isfinite(v) and v > 0 else None


def _core(state: str, reason: str, coverage: int = 0, metrics: dict | None = None) -> dict:
    return {
        "state": state,
        "reason": reason,
        "coverage": int(coverage),
        "coverage_unit": F1_UNIT,
        "metrics": metrics or {},
        "threshold": F1_THRESHOLD,
    }


# --- F1, the core (spec sections 4 and 6) -------------------------------------------------------


def f1_box(time, flux, flux_err, period, t0, duration) -> dict:
    """F1 by OE_box (K25 Eq. 11): pass, fail or not_assessed. A numerical failure gives
    not_assessed."""
    try:
        with np.errstate(all="ignore"):
            return _f1_box(time, flux, flux_err, period, t0, duration)
    except NUMERICAL as exc:
        return _core("not_assessed", f"numerical failure: {type(exc).__name__}")


def _f1_box(time, flux, flux_err, period, t0, duration) -> dict:
    if not _candidate_ok(period, t0, duration):
        return _core("not_assessed", "candidate not finite or not positive")
    t, f, s, dropped = _valid(time, flux, flux_err)
    counts = {"dropped": dropped, "valid": int(t.size)}
    if not _sigma_in_range(time, flux, flux_err):
        return _core("not_assessed", INVALID_UNCERTAINTY, 0, counts)
    if t.size < MIN_VALID:
        return _core("not_assessed", "fewer than 20 valid points", 0, counts)
    w = _weights(s)
    k = _epochs(t, period, t0)
    in_tr = np.abs(t - (t0 + k * period)) <= duration / 2.0
    sel_by, good_by = {}, {}
    for parity, name in ((1, "odd"), (0, "even")):
        sel = in_tr & (np.mod(k, 2) == parity)
        ks, n_in = np.unique(k[sel], return_counts=True)
        sel_by[name] = (sel, ks)
        good_by[name] = int((n_in >= MIN_IN_PER_EPOCH).sum())
    coverage = good_by["odd"] + good_by["even"]
    noise = _noise_f1(t, f, w, period, t0, duration)
    if noise is None:
        return _core("not_assessed", "noise unavailable (baseline or bins)", coverage, counts)
    s2, sigma_r2, base_mean, noise_metrics = noise
    out = {}
    for name in ("odd", "even"):
        sel, ks = sel_by[name]
        n = int(sel.sum())
        if good_by[name] == 0 or n < MIN_IN_PER_EPOCH:
            reason = f"too few in-transit points for the {name} parity"
            return _core("not_assessed", reason, coverage, counts)
        m_in = _wmean(f[sel], w[sel])
        w_e = np.bincount(np.searchsorted(ks, k[sel]), weights=w[sel])
        w_par = float(np.sum(w_e))
        n_eff = w_par**2 / float(np.sum(w_e**2))
        var = s2 / w_par + sigma_r2 / n_eff
        if m_in is None or not _finite(var):
            reason = f"depth or pink noise unavailable for the {name} parity"
            return _core("not_assessed", reason, coverage, counts)
        out[name] = (m_in, var, n, int(ks.size), n_eff, w_par)
    m_odd, v_odd, n_odd, e_odd, eff_odd, w_odd = out["odd"]
    m_even, v_even, n_even, e_even, eff_even, w_even = out["even"]
    denom = math.sqrt(v_odd + v_even)
    if not math.isfinite(denom) or denom <= 0:
        return _core("not_assessed", "denominator not positive", coverage, counts)
    for name, var in (("odd", v_odd), ("even", v_even)):
        if var <= 0.0:
            reason = f"depth or pink noise unavailable for the {name} parity"
            return _core("not_assessed", reason, coverage, counts)
    oe = abs(m_odd - m_even) / denom
    if not math.isfinite(oe):
        return _core("not_assessed", "OE_box not finite", coverage, counts)
    metrics = {
        **counts,
        "oe_box": oe,
        "delta_odd": base_mean - m_odd,
        "delta_even": base_mean - m_even,
        "sigma_odd": math.sqrt(v_odd),
        "sigma_even": math.sqrt(v_even),
        "n_odd": n_odd,
        "n_even": n_even,
        "epochs_odd": e_odd,
        "epochs_even": e_even,
        "epochs_eff_odd": eff_odd,
        "epochs_eff_even": eff_even,
        "s2": s2,
        "weight_odd": w_odd,
        "weight_even": w_even,
        "sigma_r": math.sqrt(sigma_r2),
        **noise_metrics,
    }
    state = "fail" if oe > F1_THRESHOLD else "pass"
    return _core(state, f"OE_box {oe:.3f} vs {F1_THRESHOLD}", coverage, metrics)


# --- F1 correction 5 (red-noise-aware), ported from its oracle ----------------------------------
#
# docs/plans/v0.5.18-f1-correction-5.md (SHA-256 ``CORRECTION_5_SHA256``) and its oracle
# docs/validation/v0.5.18/tools/f1c5.py (SHA-256 ``CORRECTION_5_ORACLE_SHA256``), statement for
# statement, for v0.5.19 (#224's third round; its charter, section 3). Not adopted by this port:
# ``f1_box`` and ``compute_screen`` are unchanged, and nothing here is called by the screen. The
# public parameters are the oracle's, by name and order. Equivalence is of record values under the
# frozen runtime bindings (the default ``DetrendParams``, ``F1_THRESHOLD`` and ``F1_UNIT`` as
# committed). Departures that change no record value under them:
# the prefix of the three self-check reasons ("self-check:" instead of "oracle self-check:"); no
# ``parts`` argument, ``trend_at`` or ``contrast_fixed_fit`` (the oracle's test aids); a fresh copy
# of ``LABELS`` in each record where the oracle returns its shared list; private helpers named
# ``_c5_*``; ``detrend``, ``params`` and ``types`` imported inside the helpers where the oracle
# imports them at load time; ``F1_THRESHOLD`` and ``F1_UNIT`` read live from this module where the
# oracle binds them at import; ``_c5_cadence_grid`` reads ``DetrendParams().segment_gap_days`` at
# call time where the oracle binds its ``SEGMENT_GAP_DAYS`` at import.

CORRECTION_5_SHA256 = "b15f25603c9fbb99b553d0fcfd75605b2ece7db401d8d7a3561c977a8969ab0d"
CORRECTION_5_ORACLE_SHA256 = "0d465988175f546258876c3a8921685cbd9453b5bff03a42d69a6fd6edb8469c"
C5_MODES = ("none", "am2")
C5_MAP_TOLERANCE = 0.25  # a cadence within 0.25 of its grid step from its grid time
C5_MIN_PAIRS = 100  # every lag 0..K needs at least this many sample pairs
C5_REPRO_RTOL = 1e-9  # the fit state must reproduce detrend_parts' trend to this relative error
C5_PINV_RTOL = 1e-9  # the stored pseudo-inverse must reproduce the fitted coefficients
C5_PINV_ATOL = 1e-12  # absolute: the flux is about 1; pinv and lstsq differ by about 1e-14


class _C5NotAssessed(Exception):  # noqa: N818 (the record's state name)
    """A correction 5 reason for ``not_assessed`` (the specification, section 7)."""


def _c5_window_mask(t: np.ndarray, period: float, t0: float, half: float) -> np.ndarray:
    k = np.floor((t - t0) / period + 0.5)
    return np.abs(t - (t0 + k * period)) <= half


def _c5_am2_mask(t, period, t0, duration) -> np.ndarray:
    """AM2's mask: +/- ``transit_mask_half_width_durations`` durations about each epoch centre."""
    from refute.packs.tess.params import DetrendParams

    half = DetrendParams().transit_mask_half_width_durations * duration
    return _c5_window_mask(t, period, t0, half)


def _c5_fit_record(x: np.ndarray, y: np.ndarray, params):
    """``detrend._fit_quadratic`` step for step, also returning the samples of the last least
    squares (``used``) and its rank."""
    from refute.packs.tess.detrend import robust_sigma

    keep = np.ones(x.size, dtype=bool)
    coef = used = rank = None
    for _ in range(params.clip_iterations + 1):
        if keep.sum() < max(params.min_points_per_knot, 3):
            return coef, used, rank
        design = np.column_stack([np.ones(keep.sum()), x[keep], x[keep] ** 2])
        coef, _res, rank, _sv = np.linalg.lstsq(design, y[keep], rcond=None)
        used = keep.copy()
        resid = y - (coef[0] + coef[1] * x + coef[2] * x * x)
        sigma = robust_sigma(resid[keep])
        if not np.isfinite(sigma) or sigma <= 0:
            break
        new_keep = keep & (np.abs(resid) <= params.clip_sigma * sigma)
        if np.array_equal(new_keep, keep):
            break
        keep = new_keep
    return coef, used, rank


def _c5_fit_state(t: np.ndarray, flux: np.ndarray, mask: np.ndarray) -> dict:
    """The trend of ``detrend_parts`` rebuilt with its fit state: per knot the global indices of
    the samples of its last least squares, their pseudo-inverse (coefficients = P @ flux[idx]) and
    the rank; per cadence its left and right knot (global knot numbers) and blend weight, or a
    fallback flag (no unmasked point, no knot fitted)."""
    from refute.packs.tess.detrend import segment_slices
    from refute.packs.tess.params import DetrendParams

    params = DetrendParams()
    n = t.size
    knots: list[dict] = []
    left = np.full(n, -1, dtype=np.int64)
    right = np.full(n, -1, dtype=np.int64)
    weight = np.zeros(n)
    fallback = np.zeros(n, dtype=bool)
    trend = np.empty(n)
    for seg in segment_slices(t, params.segment_gap_days):
        ts, fs, ks = t[seg], flux[seg], ~mask[seg]
        offset = seg.start
        good = np.nonzero(ks)[0]
        if good.size == 0:
            trend[seg] = float(np.median(fs)) if fs.size else 1.0
            fallback[seg] = True
            continue
        good_t, good_f = ts[good], fs[good]
        half = params.window_days / 2.0
        grid = np.arange(ts[0], ts[-1] + params.knot_spacing_days, params.knot_spacing_days)
        lo_idx = np.searchsorted(good_t, grid - half, side="left")
        hi_idx = np.searchsorted(good_t, grid + half, side="right")
        seg_knots = []
        for knot, lo, hi in zip(grid, lo_idx, hi_idx, strict=True):
            if hi - lo < params.min_points_per_knot:
                continue
            x = good_t[lo:hi] - knot
            coef, used, rank = _c5_fit_record(x, good_f[lo:hi], params)
            if coef is None:
                continue
            xu = x[used]
            design = np.column_stack([np.ones(xu.size), xu, xu**2])
            pinv = np.linalg.pinv(design)
            idx = offset + good[lo:hi][used]
            seg_knots.append({"t": float(knot), "coef": coef, "idx": idx, "pinv": pinv,
                              "rank": int(rank)})  # fmt: skip
        if not seg_knots:
            trend[seg] = float(np.median(good_f))
            fallback[seg] = True
            continue
        base = len(knots)
        knots.extend(seg_knots)
        kt = np.array([k["t"] for k in seg_knots])
        cf = np.array([k["coef"] for k in seg_knots])

        def evaluate(index: np.ndarray, kt=kt, cf=cf, ts=ts) -> np.ndarray:
            x = ts - kt[index]
            return cf[index, 0] + cf[index, 1] * x + cf[index, 2] * x * x

        if kt.size == 1:
            zero = np.zeros(ts.size, dtype=int)
            trend[seg] = evaluate(zero)
            left[seg], right[seg], weight[seg] = base, base, 0.0
            continue
        r = np.clip(np.searchsorted(kt, ts, side="right"), 1, kt.size - 1)
        lf = r - 1
        wg = np.clip((ts - kt[lf]) / (kt[r] - kt[lf]), 0.0, 1.0)
        trend[seg] = (1.0 - wg) * evaluate(lf) + wg * evaluate(r)
        left[seg], right[seg], weight[seg] = base + lf, base + r, wg
    replaced = ~(np.isfinite(trend) & (trend > 0))
    trend = np.where(replaced, 1.0, trend)
    return {"knots": knots, "left": left, "right": right, "weight": weight,
            "fallback": fallback, "replaced": replaced, "trend": trend}  # fmt: skip


def _c5_phi(x: float) -> np.ndarray:
    return np.array([1.0, x, x * x])


def _c5_s_transpose(state: dict, t: np.ndarray, idx: np.ndarray, u: np.ndarray, n: int):
    """S^T u for u supported on the cadences ``idx`` (a dense vector of length n)."""
    knots = state["knots"]
    acc: dict[int, np.ndarray] = {}
    for i, ui in zip(idx, u, strict=True):
        for kn, wt in ((state["left"][i], 1.0 - state["weight"][i]),
                       (state["right"][i], state["weight"][i])):  # fmt: skip
            if wt == 0.0:
                continue
            a = acc.setdefault(int(kn), np.zeros(3))
            a += ui * wt * _c5_phi(t[i] - knots[kn]["t"])
    out = np.zeros(n)
    for kn, a in acc.items():
        kd = knots[kn]
        np.add.at(out, kd["idx"], kd["pinv"].T @ a)
    return out


def _c5_used_knots(state: dict, i: int) -> list[int]:
    out = []
    if state["left"][i] >= 0 and 1.0 - state["weight"][i] != 0.0:
        out.append(int(state["left"][i]))
    if state["right"][i] >= 0 and state["weight"][i] != 0.0:
        out.append(int(state["right"][i]))
    return out


def _c5_am2_trend(t, flux, flux_err, period, t0, duration, sector: int = 1):
    """AM2: the official trend (``detrend_parts``), its keep mask and the rebuilt fit state."""
    from refute.packs.tess.detrend import detrend_parts
    from refute.packs.tess.params import DetrendParams
    from refute.packs.tess.types import LightCurveData

    params = DetrendParams()
    mask = _c5_am2_mask(t, period, t0, duration)
    n = t.size
    lc = LightCurveData(t, flux, flux_err, np.full(n, int(sector)), np.zeros(n, dtype=int))
    _, trend, keep = detrend_parts(lc, params, mask)
    return trend, keep, _c5_fit_state(t, flux, mask)


def _c5_cadence_grid(t: np.ndarray, valid: np.ndarray):
    """Per segment of the valid times (split at gaps > 0.5 d): the segment number and grid index
    of each valid cadence (-1 elsewhere) and each segment's grid length; not assessed when a
    segment has fewer than 2 cadences, a cadence is farther than 0.25 of the step from its grid
    time, or two cadences share an index."""
    from refute.packs.tess.detrend import segment_slices
    from refute.packs.tess.params import DetrendParams

    gap_days = DetrendParams().segment_gap_days  # 0.5 d, the detrend's segments
    n = t.size
    seg_of = np.full(n, -1, dtype=np.int64)
    grid = np.full(n, -1, dtype=np.int64)
    vi = np.nonzero(valid)[0]
    lengths = []
    for s, sl in enumerate(segment_slices(t[vi], gap_days)):
        ii = vi[sl]
        if ii.size < 2:
            raise _C5NotAssessed("cadence map: a segment with fewer than 2 cadences")
        ts = t[ii]
        step = float(np.median(np.diff(ts)))
        if not (math.isfinite(step) and step > 0):
            raise _C5NotAssessed("cadence map: the step is not positive")
        j = np.round((ts - ts[0]) / step)
        off = np.abs(ts - ts[0] - j * step) > C5_MAP_TOLERANCE * step
        if np.any(off) or np.any(np.diff(j) <= 0):
            raise _C5NotAssessed("cadence map: a cadence off its grid")
        seg_of[ii] = s
        grid[ii] = j.astype(np.int64)
        lengths.append(int(j[-1]) + 1)
    return seg_of, grid, lengths


def _c5_gamma_hat(x, sample, seg_of, grid, lengths, k_max: int):
    """The pairwise autocovariance of x on the sample, pairs within a segment only:
    gamma(k) = sum of x_i x_j over sample pairs at grid lag k / M(k), k = 0..k_max."""
    num = np.zeros(k_max + 1)
    pairs = np.zeros(k_max + 1, dtype=np.int64)
    for s, length in enumerate(lengths):
        z = np.zeros(length)
        a = np.zeros(length, dtype=np.int64)
        sel = sample & (seg_of == s)
        z[grid[sel]] = x[sel]
        a[grid[sel]] = 1
        for k in range(min(k_max, length - 1) + 1):
            num[k] += float(np.dot(z[: length - k], z[k:]))
            pairs[k] += int(np.dot(a[: length - k], a[k:]))
    with np.errstate(divide="ignore", invalid="ignore"):
        gamma = np.where(pairs > 0, num / np.maximum(pairs, 1), np.nan)
    return gamma, pairs


def _c5_circulant_size(lengths, k_max: int) -> int:
    need = max(lengths) + k_max + 1
    return 1 << (need - 1).bit_length()


def _c5_spectrum(c: np.ndarray, size: int) -> np.ndarray:
    """The eigenvalues of the circulant of size ``size`` whose first column carries c(0..K) and
    its mirror: the real DFT of the symmetric sequence."""
    k_max = c.size - 1
    circ = np.zeros(size)
    circ[: k_max + 1] = c
    if k_max > 0:
        circ[size - k_max :] = c[1:][::-1]
    return np.fft.fft(circ).real


def _c5_quadratic_form(h, seg_of, grid, lengths, lam: np.ndarray) -> float:
    """sum over segments of h_s^T C h_s, C the circulant with eigenvalues lam (size lam.size):
    (1/M) sum_w lam_w |H_s(w)|^2."""
    size = lam.size
    total = 0.0
    for s, length in enumerate(lengths):
        if length > size:
            raise _C5NotAssessed("circulant smaller than a segment")
        hs = np.zeros(size)
        sel = seg_of == s
        hs[grid[sel]] = h[sel]
        if not np.any(hs):
            continue
        p = np.abs(np.fft.fft(hs)) ** 2
        total += float(np.sum(lam * p)) / size
    return total


def _c5_lag_support(epoch_sets: list[np.ndarray], seg_of, grid) -> int:
    """K: the largest grid lag between two cadences of one epoch's influence set in one segment."""
    k_max = 0
    for members in epoch_sets:
        for s in np.unique(seg_of[members]):
            g = grid[members[seg_of[members] == s]]
            if g.size:
                k_max = max(k_max, int(g.max() - g.min()))
    return k_max


def _c5_na(reason: str, coverage: int, base: dict) -> dict:
    return {"state": "not_assessed", "reason": reason, "coverage": int(coverage),
            "coverage_unit": F1_UNIT, "threshold": F1_THRESHOLD, "metrics": {},
            "baseline": base, "labels": list(LABELS)}  # fmt: skip


def f1_c5_decide(contrast: float, variance: float, k: float = 1.0) -> tuple[str, float]:
    """OE5 = |c| / sqrt(k V) and the state (fail if OE5 > 3); k is S2's variance factor (1 when
    no stress)."""
    oe = abs(contrast) / math.sqrt(k * variance)
    return ("fail" if oe > F1_THRESHOLD else "pass"), oe


def f1_c5(t, flux, flux_err, period, t0, duration, mode: str = "none", sector: int = 1) -> dict:
    """F1 correction 5 on one case: OE5 = |c| / sqrt(V), V = max(V_white, h^T Sigma_hat h), fail
    if OE5 > 3. ``mode="none"``: F1's input is the flux itself (g = 1, h = q). ``mode="am2"``:
    AM2's detrend (``detrend_parts``, default ``DetrendParams``, the windows +/- one duration
    masked; flux and errors divided by the trend), h through the trend with the fit's kept samples
    held fixed. Returns F1's record shape plus ``baseline`` (``f1_box`` on the same input) and
    ``labels`` (a fresh copy per record). An unknown mode raises ``ValueError``; every other failure
    is ``not_assessed``. The parameters are the oracle's, by name and order; the departures from
    the oracle are listed in this section's comment above."""
    if mode not in C5_MODES:
        raise ValueError(f"mode must be one of {C5_MODES}")
    base: dict = {}
    try:
        try:
            t = np.asarray(t, dtype=float)
            raw = np.asarray(flux, dtype=float)
            err = np.asarray(flux_err, dtype=float)
            period, t0, duration = float(period), float(t0), float(duration)
        except (TypeError, ValueError) as exc:
            raise _C5NotAssessed(f"input conversion failed: {type(exc).__name__}") from exc
        if t.ndim != 1 or raw.shape != t.shape or err.shape != t.shape:
            raise _C5NotAssessed("input arrays not one-dimensional of equal length")
        with np.errstate(all="ignore"):
            return _f1_c5(t, raw, err, period, t0, duration, mode, sector, base)
    except _C5NotAssessed as exc:
        return _c5_na(str(exc), base.get("coverage", 0), base)
    except NUMERICAL as exc:
        return _c5_na(f"numerical failure: {type(exc).__name__}", base.get("coverage", 0), base)


def _f1_c5(t, raw, err, period, t0, duration, mode, sector, base: dict) -> dict:
    n = t.size
    if mode == "am2":
        trend, _keep, state = _c5_am2_trend(t, raw, err, period, t0, duration, sector)
        g = trend
    else:
        state = None
        g = np.ones(n)
    y, s = raw / g, err / g
    res = f1_box(t, y, s, period, t0, duration)
    base.update(res)
    cov = int(res["coverage"])
    if res["state"] == "not_assessed":
        raise _C5NotAssessed(f"F1: {res['reason']}")
    m = res["metrics"]

    # F1's quantities, recomputed on the full arrays and checked against its record (section 2)
    valid = np.isfinite(t) & np.isfinite(y) & np.isfinite(s) & (s > 0)
    vi = np.nonzero(valid)[0]
    w = np.zeros(n)
    w[vi] = 1.0 / s[vi] ** 2
    k = np.zeros(n, dtype=np.int64)
    k[vi] = _epochs(t[vi], period, t0)
    in_tr = np.zeros(n, dtype=bool)
    in_tr[vi] = np.abs(t[vi] - (t0 + k[vi] * period)) <= duration / 2.0
    odd = in_tr & (np.mod(k, 2) == 1)
    even = in_tr & (np.mod(k, 2) == 0)
    w_odd, w_even = float(np.sum(w[odd])), float(np.sum(w[even]))
    mu_odd = float(np.sum(w[odd] * y[odd]) / w_odd)
    mu_even = float(np.sum(w[even] * y[even]) / w_even)
    contrast = mu_odd - mu_even
    c_f1 = m["delta_even"] - m["delta_odd"]
    if not (math.isclose(contrast, c_f1, rel_tol=1e-9, abs_tol=1e-13)
            and math.isclose(w_odd, m["weight_odd"], rel_tol=1e-12)
            and math.isclose(w_even, m["weight_even"], rel_tol=1e-12)):  # fmt: skip
        raise _C5NotAssessed("self-check: F1's contrast or weights are not reproduced")
    v_white = m["s2"] / w_odd + m["s2"] / w_even
    q = np.zeros(n)
    q[odd] = w[odd] / w_odd
    q[even] = -w[even] / w_even
    mu = np.where(odd, mu_odd, np.where(even, mu_even, 0.0))
    idx = np.nonzero(in_tr)[0]

    # h (section 3)
    if mode == "am2":
        if np.any(state["fallback"][idx]) or np.any(state["replaced"][idx]):
            raise _C5NotAssessed("detrend fallback at an in-transit cadence")
        rel = np.abs(state["trend"][idx] - trend[idx]) / np.abs(trend[idx])
        if not np.all(rel <= C5_REPRO_RTOL):
            raise _C5NotAssessed("self-check: the fit state does not reproduce the trend")
        for i in idx:
            for kn in _c5_used_knots(state, int(i)):
                kd = state["knots"][kn]
                if kd["rank"] < 3:
                    raise _C5NotAssessed("rank-deficient knot fit at an in-transit cadence")
        knots_used = {kn for i in idx for kn in _c5_used_knots(state, int(i))}
        for kd in (state["knots"][kn] for kn in sorted(knots_used)):
            got = kd["pinv"] @ raw[kd["idx"]]
            if not np.allclose(got, kd["coef"], rtol=C5_PINV_RTOL, atol=C5_PINV_ATOL):
                raise _C5NotAssessed("self-check: a pseudo-inverse does not reproduce its fit")
        u = q[idx] * (y[idx] - 2.0 * mu[idx]) / g[idx]
        h = np.zeros(n)
        h[idx] = q[idx] / g[idx]
        h += _c5_s_transpose(state, t, idx, u, n)
    else:
        h = q.copy()
    if not np.all(np.isfinite(h)):
        raise _C5NotAssessed("h not finite")

    # Sigma_hat (section 5)
    seg_of, grid, lengths = _c5_cadence_grid(t, valid)
    epoch_sets = []
    for e in np.unique(k[idx]):
        members = idx[k[idx] == e]
        if mode == "am2":
            extra = [
                state["knots"][kn]["idx"] for i in members for kn in _c5_used_knots(state, int(i))
            ]
            members = np.unique(np.concatenate([members, *extra])) if extra else members
        epoch_sets.append(members)
    support = np.nonzero(h)[0]
    if np.any(seg_of[support] < 0) or any(np.any(seg_of[mb] < 0) for mb in epoch_sets):
        raise _C5NotAssessed("an influence cadence outside the cadence map")
    k_max = _c5_lag_support(epoch_sets, seg_of, grid)
    out_win = np.zeros(n, dtype=bool)
    out_win[vi] = _phase_distance(t[vi], period, t0, 0.0) > duration
    if mode == "am2":
        # a cadence whose trend is a fallback keeps the slow variability: not in the sample
        out_win &= ~(state["fallback"] | state["replaced"])
        for i in np.nonzero(out_win)[0]:
            if any(state["knots"][kn]["rank"] < 3 for kn in _c5_used_knots(state, int(i))):
                raise _C5NotAssessed("rank-deficient knot fit at a sample cadence")
    # the slow component is the pipeline's own: AM2's trend, or the per-segment mean without one
    x = np.zeros(n)
    if mode == "am2":
        x[out_win] = raw[out_win] - g[out_win]
    else:
        for sg in range(len(lengths)):
            sel = out_win & (seg_of == sg)
            if np.any(sel):
                x[sel] = raw[sel] - float(np.mean(raw[sel]))
    gamma, pairs = _c5_gamma_hat(x, out_win, seg_of, grid, lengths, k_max)
    if int(pairs.min()) < C5_MIN_PAIRS:
        raise _C5NotAssessed(f"Sigma_hat: fewer than {C5_MIN_PAIRS} pairs at a lag")
    if not (math.isfinite(gamma[0]) and gamma[0] > 0) or not np.all(np.isfinite(gamma)):
        raise _C5NotAssessed("Sigma_hat: gamma(0) not positive or a lag not finite")
    n_a = int(out_win.sum())
    bandwidth = n_a
    c = np.maximum(0.0, 1.0 - np.arange(k_max + 1) / bandwidth) * gamma
    size = _c5_circulant_size(lengths, k_max)
    lam = _c5_spectrum(c, size)
    lam_plus = np.maximum(lam, 0.0)
    v_cov = _c5_quadratic_form(h, seg_of, grid, lengths, lam_plus)
    v_band = _c5_quadratic_form(h, seg_of, grid, lengths, lam)
    pos = float(np.sum(lam_plus))
    neg = float(-np.sum(np.minimum(lam, 0.0)))

    # V and the decision (section 6)
    finite = all(math.isfinite(z) for z in (v_white, v_cov, v_band, pos, neg))
    if not (finite and pos > 0):
        raise _C5NotAssessed("a variance or spectral sum not finite, or no positive spectrum")
    v = max(v_white, v_cov)
    if not (math.isfinite(v) and v > 0):
        raise _C5NotAssessed("V not finite or not positive")
    state_, oe = f1_c5_decide(contrast, v)
    v_f1 = m["sigma_odd"] ** 2 + m["sigma_even"] ** 2
    metrics = {
        "oe5": oe,
        "contrast": contrast,
        "v": v,
        "v_white": v_white,
        "v_cov": v_cov,
        "v_band_unclipped": v_band,
        "floor_used": bool(v_white >= v_cov),
        "spectral_negative_fraction": neg / pos if pos > 0 else math.inf,
        "lag_support_k": k_max,
        "taper_bandwidth": bandwidth,
        "sample_size": n_a,
        "min_pairs": int(pairs.min()),
        "gamma0": float(gamma[0]),
        "circulant_size": size,
        "v_f1": v_f1,
        "v_over_v_f1": v / v_f1,
        "baseline_state": res["state"],
        "baseline_oe_box": m["oe_box"],
        "mode": mode,
    }
    return {"state": state_, "reason": f"OE5 {oe:.3f} vs {F1_THRESHOLD}", "coverage": cov,
            "coverage_unit": F1_UNIT, "threshold": F1_THRESHOLD, "metrics": metrics,
            "baseline": res, "labels": list(LABELS)}  # fmt: skip


# --- report-only (spec sections 5 and 6) --------------------------------------------------------


def _ro(name: str, state: str, reason: str, coverage: int, metrics=None) -> dict:
    return {
        "state": state,
        "reason": reason,
        "coverage": int(coverage),
        "coverage_unit": UNITS[name],
        "metrics": metrics or {},
        "paper_thresholds": dict(PAPER[name]),
    }


def _unavailable(name: str, reason: str, coverage: int = 0, metrics=None) -> dict:
    if name == "F2":
        metrics = {**F2_FLAGS, **(metrics or {})}
    return _ro(name, "unavailable", reason, coverage, metrics)


def _mes(t, f, w, period, t0, duration, sigma_w, sigma_r, base):
    """The MES grid: a list of (j, phi, mes, depth) for cells with a finite value; None when the
    grid is unavailable."""
    ratio = 4.0 * period / duration
    if not math.isfinite(ratio) or ratio > t.size:
        return None
    cells = []
    for j in range(int(math.ceil(ratio))):
        phi = j * (duration / 4.0) / period
        d = _phase_distance(t, period, t0, phi)
        inn = d <= duration / 2.0
        ref = base & (d > duration)
        n = int(inn.sum())
        if n < MIN_CELL_IN or int(ref.sum()) < MIN_CELL_REF:
            continue
        m_ref, m_in = _wmean(f[ref], w[ref]), _wmean(f[inn], w[inn])
        if m_ref is None or m_in is None:
            continue
        depth = m_ref - m_in
        idx = _as_index(np.floor((t[inn] - t0 - phi * period) / period + 0.5))
        n_epochs = int(np.unique(idx).size)
        sigma = _pink(sigma_w, sigma_r, n, n_epochs)
        if sigma is None or not math.isfinite(depth):
            continue
        mes = depth / sigma
        if math.isfinite(mes):
            cells.append((j, phi, mes, depth))
    return cells


def _cell_distance(phi_a: float, phi_b: float, period: float) -> float:
    x = (phi_a - phi_b) * period
    return abs(((x + period / 2.0) % period) - period / 2.0)


def _pick(cells, keep, value):
    """The first cell (smallest j) with the largest value among those kept."""
    best = None
    for c in cells:
        if not keep(c):
            continue
        if best is None or value(c) > value(best):
            best = c
    return best


def _events(cells, period, duration):
    pri = _pick(cells, lambda c: True, lambda c: c[2])
    if pri is None:
        return None

    def far(c, others, sep):
        return all(_cell_distance(c[1], o[1], period) >= sep * duration for o in others)

    sec = _pick(cells, lambda c: far(c, [pri], 2), lambda c: c[2])
    if sec is None:
        return pri, None, None, None, None
    ter = _pick(cells, lambda c: far(c, [pri, sec], 2), lambda c: c[2])
    pos = _pick(cells, lambda c: far(c, [pri, sec], 3), lambda c: -c[2])
    rest = [c[2] for c in cells if far(c, [pri, sec], 2)]
    fred = float(np.std(np.array(rest))) if len(rest) >= MIN_FRED_CELLS else None
    if fred is not None and not math.isfinite(fred):
        fred = None
    return pri, sec, ter, pos, fred


def _num(x):
    """A finite float, or None."""
    return float(x) if x is not None and math.isfinite(x) else None


def _f2_u1(t, f, w, period, t0, duration, sigma_w, sigma_r, base):
    from scipy.special import erfcinv

    def both(reason: str, cov: int):
        return _unavailable("F2", reason, cov), _unavailable("U1", reason, cov)

    if sigma_w is None:
        return both("noise unavailable", 0)
    cells = _mes(t, f, w, period, t0, duration, sigma_w, sigma_r, base)
    if cells is None:
        return both("the MES grid exceeds the number of valid cadences", 0)
    ev = _events(cells, period, duration)
    cov = len(cells)
    if ev is None or ev[1] is None or ev[2] is None or ev[3] is None:
        return both("an event (pri, sec, ter or pos) has no candidate cell", cov)
    pri, sec, ter, pos, fred = ev
    fa1 = _num(math.sqrt(2.0) * erfcinv(duration / (period * N_TCE)))
    fa2 = _num(math.sqrt(2.0) * erfcinv(duration / period))
    if fa1 is None or fa2 is None:
        return both("FA1 or FA2 not finite", cov)
    mes_pos = -pos[2]
    fred_ok = fred is not None and fred > 0
    ms1 = _num(pri[2] / fred - fa1) if fred_ok else None
    ms2 = _num((pri[2] - ter[2]) - fa2)
    ms3 = _num((pri[2] - mes_pos) - fa2)
    ms4 = _num(sec[2] / fred - fa1) if fred_ok else None
    ms5 = _num((sec[2] - ter[2]) - fa2)
    ms6 = _num((sec[2] - mes_pos) - fa2)
    events = {
        "MES_pri": pri[2],
        "phase_pri": pri[1],
        "MES_sec": sec[2],
        "phase_sec": sec[1],
        "MES_ter": ter[2],
        "phase_ter": ter[1],
        "MES_pos": mes_pos,
        "phase_pos": pos[1],
        "F_red": fred,
        "FA1": fa1,
        "FA2": fa2,
    }
    u1 = _ro("U1", "computed", "model shift MS1 to MS3", cov,
             {**events, "MS1": ms1, "MS2": ms2, "MS3": ms3})  # fmt: skip
    if duration / period > F2_MAX_DURATION_RATIO:
        return _unavailable("F2", "T/P above 0.1", cov, events), u1
    d_pri, d_sec = pri[3], sec[3]
    # K25 IV.3: MS4 > 0 is ignored when F_red > 1.8; null when a needed input is unavailable
    if fred is None:
        first = None
    elif fred > 1.8:
        first = True
    elif ms4 is None:
        first = None
    else:
        first = ms4 > 0
    if first is None or ms5 is None or ms6 is None:
        significant = None
    else:
        significant = bool(ms5 > -1 and ms6 > -1 and first)
    if _finite(d_pri, d_sec) and d_pri > 0:
        first_condition = bool(d_sec < 0.1 * d_pri)
    else:
        first_condition = None
    metrics = {
        **events,
        "delta_pri": d_pri,
        "delta_sec": d_sec,
        "MS4": ms4,
        "MS5": ms5,
        "MS6": ms6,
        "would_be_significant": significant,
        "exception_first_condition": first_condition,
    }
    return _ro("F2", "computed", "model shift MS4 to MS6", cov, metrics), u1


def _trap_model(t, t0, depth, q, q_in, f0, period):
    dt = np.mod(t - t0 + period / 2.0, period) - period / 2.0
    total = q * period
    tau = q_in * total
    half = total / 2.0
    ad = np.abs(dt)
    ramp = (half - ad) / tau if tau > 0 else np.zeros_like(ad)
    shape = np.where(ad <= half - tau, 1.0, np.where(ad < half, ramp, 0.0))
    return f0 - depth * shape


def _fit(fun, x0, lower, upper):
    """``least_squares`` with the frozen settings, or None when the bounds collapse, the start is
    not finite or outside its bounds, or the solver fails."""
    from scipy.optimize import least_squares

    x0, lo, hi = (np.asarray(v, dtype=float) for v in (x0, lower, upper))
    if not (np.all(np.isfinite(x0)) and np.all(np.isfinite(lo)) and np.all(np.isfinite(hi))):
        return None
    if np.any(lo >= hi) or np.any(x0 < lo) or np.any(x0 > hi):
        return None
    try:
        fit = least_squares(
            fun,
            x0,
            bounds=(lo, hi),
            method="trf",
            x_scale="jac",
            ftol=1e-10,
            xtol=1e-10,
            gtol=1e-10,
            max_nfev=2000,
        )
    except NUMERICAL:
        return None
    if fit.status <= 0 or not np.all(np.isfinite(fit.x)) or not np.all(np.isfinite(fit.fun)):
        return None
    return fit


def _uncertainties(fit, n_pts: int) -> np.ndarray | None:
    k = fit.x.size
    if n_pts - k < 1 or np.any(fit.active_mask != 0):
        return None
    jtj = fit.jac.T @ fit.jac
    if not np.all(np.isfinite(jtj)):
        return None
    try:
        if np.linalg.cond(jtj) > MAX_COND:
            return None
        cov = np.linalg.inv(jtj) * float(np.sum(fit.fun**2) / (n_pts - k))
    except np.linalg.LinAlgError:
        return None
    var = np.diag(cov)
    if not np.all(np.isfinite(var)) or np.any(var <= 0):
        return None
    return np.sqrt(var)


def _trapezoid(t, f, s, period, t0c, duration, depth0):
    """The overall fit: (params dict, fit cadences) or (None, cadences)."""
    k = _epochs(t, period, t0c)
    sel = np.abs(t - (t0c + k * period)) <= 2.0 * duration
    tt, ff, ss = t[sel], f[sel], s[sel]
    n = int(tt.size)
    if n < 6:
        return None, n
    q_lo = duration / (10.0 * period)
    q0 = min(max(duration / period, q_lo), 0.5)
    d0 = min(max(depth0, 0.0), 1.0)
    lo = [t0c - duration / 2.0, 0.0, q_lo, 0.5]
    hi = [t0c + duration / 2.0, 1.0, 0.5, 1.5]
    best = None
    for q_in in Q_IN_REDUCED:

        def res(x, q_in=q_in):
            return (ff - _trap_model(tt, x[0], x[1], x[2], q_in, x[3], period)) / ss

        fit = _fit(res, [t0c, d0, q0, 1.0], lo, hi)
        if fit is None:
            continue
        chi2 = float(np.sum(fit.fun**2))
        if best is None or chi2 < best[0]:
            best = (chi2, q_in, fit.x)
    if best is None:
        return None, n
    _, q_in0, x = best

    def res5(y):
        return (ff - _trap_model(tt, y[0], y[1], y[2], y[3], y[4], period)) / ss

    start = [x[0], x[1], x[2], q_in0, x[3]]
    fit = _fit(res5, start, lo[:3] + [0.0, 0.5], hi[:3] + [0.5, 1.5])
    if fit is None:
        return None, n
    t0, depth, q, q_in, f0 = (float(v) for v in fit.x)
    return {"t0": t0, "depth": depth, "q": q, "q_in": q_in, "f0": f0}, n


def _parity_fit(t, f, s, period, t0c, duration, overall, parity):
    k = _epochs(t, period, t0c)
    sel = (np.abs(t - (t0c + k * period)) <= 2.0 * duration) & (np.mod(k, 2) == parity)
    tt, ff, ss = t[sel], f[sel], s[sel]
    n = int(tt.size)
    if n < 4:
        return None, n
    q, q_in, f0 = overall["q"], overall["q_in"], overall["f0"]

    def res(x):
        return (ff - _trap_model(tt, x[0], x[1], q, q_in, f0, period)) / ss

    lo, hi = [t0c - duration / 2.0, 0.0], [t0c + duration / 2.0, 1.0]
    x0 = [min(max(overall["t0"], lo[0]), hi[0]), min(max(overall["depth"], 0.0), 1.0)]
    fit = _fit(res, x0, lo, hi)
    if fit is None:
        return None, n
    err = _uncertainties(fit, n)
    if err is None:
        return None, n
    return (float(fit.x[0]), float(fit.x[1]), float(err[0]), float(err[1])), n


def _f1_trap(t, f, s, period, t0, duration, overall):
    if overall is None:
        return _unavailable("F1_trap", "the overall trapezoid did not converge")
    odd, n_odd = _parity_fit(t, f, s, period, t0, duration, overall, 1)
    even, n_even = _parity_fit(t, f, s, period, t0, duration, overall, 0)
    counts = {"fit_cadences_odd": n_odd, "fit_cadences_even": n_even}
    cov = n_odd + n_even
    if odd is None or even is None:
        return _unavailable("F1_trap", "a parity fit or its uncertainties were refused", cov,
                            counts)  # fmt: skip
    (to, do, sto, sdo), (te, de, ste, sde) = odd, even
    den_d, den_t = math.sqrt(sdo**2 + sde**2), math.sqrt(sto**2 + ste**2)
    if not (den_d > 0 and den_t > 0):
        return _unavailable("F1_trap", "a denominator is not positive", cov, counts)
    oe_d, oe_t = _num(abs(do - de) / den_d), _num(abs(to - te) / den_t)
    if oe_d is None or oe_t is None:
        return _unavailable("F1_trap", "a statistic is not finite", cov, counts)
    metrics = {**counts, "OE_trap": oe_d, "OE_trap_T": oe_t}
    return _ro("F1_trap", "computed", "odd and even trapezoid fits", cov, metrics)


def _reliable_radius(star, plausibility) -> float | None:
    """The stellar radius under the legacy plausibility rule (gauntlet.check_plausibility)."""
    if star is None:
        return None
    unreliable = {d.upper() for d in plausibility.unreliable_tic_dispositions}
    if star.disposition and star.disposition.upper() in unreliable:
        return None
    r, e = star.radius_rsun, star.radius_err_rsun
    if not (_finite(r) and r > 0 and _finite(e) and e > 0):
        return None
    if e / r > plausibility.max_stellar_radius_rel_err:
        return None
    return float(r)


def _delta_f(overall) -> float | None:
    if overall is None or not _finite(overall["f0"]) or overall["f0"] <= 0:
        return None
    df = overall["depth"] / overall["f0"]
    return df if math.isfinite(df) and 0 < df < 1 else None


def _f3(overall, n, star, plausibility):
    from astropy import units as u

    df = _delta_f(overall)
    if df is None:
        return _unavailable("F3", "no converged trapezoid with 0 < dF < 1", n)
    r = _reliable_radius(star, plausibility)
    if r is None:
        return _unavailable("F3", "no reliable stellar radius (legacy rule)", n)
    rp = _num(float((r * math.sqrt(df) * u.R_sun).to(u.R_earth).value))
    if rp is None:
        return _unavailable("F3", "Rp not finite", n)
    return _ro("F3", "computed", "Rp = R* sqrt(dF) (SM03 Eq. 6)", n,
               {"dF": df, "R_star_rsun": r, "Rp_earth": rp})  # fmt: skip


def _f4(t, period, overall, n):
    df = _delta_f(overall)
    if df is None:
        return _unavailable("F4", "no converged trapezoid with 0 < dF < 1", n)
    q, q_in, t0 = overall["q"], overall["q_in"], overall["t0"]
    if not q_in < 0.5:
        return _unavailable("F4", "no flat bottom (q_in = 0.5)", n)
    t_t, t_f = q * period, q * period * (1.0 - 2.0 * q_in)
    dt = np.abs(np.mod(t - t0 + period / 2.0, period) - period / 2.0)
    if not np.any(dt < t_f / 2.0):
        return _unavailable("F4", "no cadence inside the flat interval", n)
    s_t = math.sin(t_t * math.pi / period) ** 2
    if not (math.isfinite(s_t) and s_t > 0):
        return _unavailable("F4", "Eq. 7 ratio undefined", n)
    ratio = math.sin(t_f * math.pi / period) ** 2 / s_t
    denom = 1.0 - ratio
    if not (math.isfinite(denom) and denom > 0):
        return _unavailable("F4", "Eq. 7 denominator not positive", n)
    bracket = ((1 - math.sqrt(df)) ** 2 - ratio * (1 + math.sqrt(df)) ** 2) / denom
    if not (math.isfinite(bracket) and bracket >= 0):
        return _unavailable("F4", "Eq. 7 bracket negative", n)
    b = math.sqrt(bracket)
    return _ro("F4", "computed", "V = sqrt(dF) + b (SM03 Eqs. 6, 7)", n,
               {"dF": df, "b": b, "V": math.sqrt(df) + b})  # fmt: skip


def _guard(names, fn):
    """Run ``fn``; a numerical failure makes every quantity in ``names`` unavailable."""
    try:
        with np.errstate(all="ignore"):
            return fn()
    except NUMERICAL as exc:
        why = f"numerical failure: {type(exc).__name__}"
        out = tuple(_unavailable(n, why) for n in names)
        return out if len(out) > 1 else out[0]


def report_only(flattened, candidate, star, plausibility=None) -> dict:
    """F1_trap, F2, F3, F4 and U1: computed or unavailable; no effect on the screen."""
    from refute.packs.tess.params import PlausibilityParams

    plausibility = plausibility or PlausibilityParams()
    period, t0, duration = candidate.period, candidate.t0, candidate.duration
    names = ("F1_trap", "F2", "F3", "F4", "U1")
    t, f, s, _ = _valid(flattened.time, flattened.flux, flattened.flux_err)
    if not _candidate_ok(period, t0, duration):
        return {n: _unavailable(n, "candidate or curve not usable") for n in names}
    if not _sigma_in_range(flattened.time, flattened.flux, flattened.flux_err):
        return {n: _unavailable(n, INVALID_UNCERTAINTY) for n in names}
    if t.size < MIN_VALID:
        return {n: _unavailable(n, "candidate or curve not usable") for n in names}
    w = _weights(s)

    def noise():
        return _noise(t, f, w, period, t0, duration)

    noise_out = _guard(("F2", "U1"), noise)
    if isinstance(noise_out, tuple) and len(noise_out) == 2:
        f2, u1 = noise_out
        sigma_w = sigma_r = None
        base = _phase_distance(t, period, t0, 0.0) > duration
    else:
        sigma_w, sigma_r, base = noise_out
        f2, u1 = _guard(
            ("F2", "U1"), lambda: _f2_u1(t, f, w, period, t0, duration, sigma_w, sigma_r, base)
        )

    def overall_fit():
        # the start needs only the box depth, not the noise (spec section 5)
        inn = _phase_distance(t, period, t0, 0.0) <= duration / 2.0
        m_base, m_in = _wmean(f[base], w[base]), _wmean(f[inn], w[inn])
        if m_base is None or m_in is None:
            return None, 0
        return _trapezoid(t, f, s, period, t0, duration, m_base - m_in)

    fitted = _guard(("F1_trap",), overall_fit)
    if isinstance(fitted, dict):  # the shared fit failed numerically: its dependents too
        why = fitted["reason"]
        return {
            "F1_trap": fitted,
            "F2": f2,
            "F3": _unavailable("F3", why),
            "F4": _unavailable("F4", why),
            "U1": u1,
        }
    overall, n = fitted
    return {
        "F1_trap": _guard(("F1_trap",), lambda: _f1_trap(t, f, s, period, t0, duration, overall)),
        "F2": f2,
        "F3": _guard(("F3",), lambda: _f3(overall, n, star, plausibility)),
        "F4": _guard(("F4",), lambda: _f4(t, period, overall, n)),
        "U1": u1,
    }


# --- the screen record (spec section 3) ---------------------------------------------------------


def _eligible(candidate, tests) -> tuple[bool, str]:
    gate = next((r for r in tests if r.name == GATE_TEST), None)
    if gate is None:
        return False, "no gate test in the final results"
    if gate.status.value != "PASS":
        return False, f"the gate test is {gate.status.value}"
    if candidate is None or not _candidate_ok(candidate.period, candidate.t0, candidate.duration):
        return False, "no final candidate with finite P > 0, t0 and T > 0"
    return True, "the gate passed and the candidate is finite"


def compute_screen(flattened, candidate, tests, star=None, plausibility=None) -> dict[str, Any]:
    """The screen record: never a verdict, never an input of the legacy aggregation."""
    eligible, why = _eligible(candidate, tests)
    record: dict[str, Any] = {
        "version": 5,
        "spec_sha256": SPEC_SHA256,
        "spec_correction_sha256": CORRECTION_SHA256,
        "spec_correction_2_sha256": CORRECTION_2_SHA256,
        "spec_correction_3_sha256": CORRECTION_3_SHA256,
        "entry": "search",
        "eligible": eligible,
        "outcome": None,
        "reason": why,
        "core": {},
        "report_only": {},
        "labels": list(LABELS),
    }
    if not eligible:
        return record
    if flattened is None:
        # Codex's second review of the step-2 diff, item 2: eligible, but no curve to measure
        why = "no flattened curve"
        record["core"] = {"F1": _core("not_assessed", why)}
        record["report_only"] = {n: _unavailable(n, why) for n in UNITS}
        record["outcome"], record["reason"] = "unassessed", "a core test was not assessed"
        return record
    f1 = f1_box(
        flattened.time,
        flattened.flux,
        flattened.flux_err,
        candidate.period,
        candidate.t0,
        candidate.duration,
    )
    record["core"] = {"F1": f1}
    try:
        record["report_only"] = report_only(flattened, candidate, star, plausibility)
    except NUMERICAL as exc:  # a last guard: the core and level 2 are never affected
        why = f"numerical failure: {type(exc).__name__}"
        record["report_only"] = {n: _unavailable(n, why) for n in UNITS}
    states = [c["state"] for c in record["core"].values()]
    if "fail" in states:
        record["outcome"], record["reason"] = "rejected", "a core test failed"
    elif "not_assessed" in states:
        record["outcome"], record["reason"] = "unassessed", "a core test was not assessed"
    else:
        record["outcome"], record["reason"] = "retained", "every core test was assessed and passed"
    return record
