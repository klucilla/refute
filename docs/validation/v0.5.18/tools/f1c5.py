"""v0.5.18 (#218): the oracle of F1 correction 5 (red-noise-aware), as specified in
``docs/plans/v0.5.18-f1-correction-5.md``. Outside ``src/`` (the charter, §6 step 1; block CX).

Labels: ``exploratory``, ``method_status: not_validated``. Nothing here reads a light curve, draws a
random number or decides a gate; it scores the arrays it is given.

    result = f1c5(t, flux, flux_err, period, t0, duration, mode="none" | "am2")

- ``mode="none"``: F1's input is the raw normalized flux itself (the binding cells, §4 of the
  charter); the trend is g = 1 and h = q.
- ``mode="am2"``: AM2's detrend (``detrend_parts`` with the default ``DetrendParams``, the windows
  ± ``transit_mask_half_width_durations`` × the duration masked, flux and errors divided by the
  trend at every cadence); h goes through the trend with the fit's kept samples held fixed.

F1 (``screen_d5.f1_box``, unchanged since 774ce6e8) is called first; its result is the baseline and
its contrast, weights and s2 are reused. The decision: OE5 = |c| / sqrt(V), V = max(V_white,
h^T Sigma_hat h), fail if OE5 > 3.
"""

from __future__ import annotations

import math

import numpy as np

from refute.packs.tess import screen_d5 as f1
from refute.packs.tess.detrend import detrend_parts, robust_sigma, segment_slices
from refute.packs.tess.params import DetrendParams
from refute.packs.tess.types import LightCurveData

LABELS = ["exploratory", "method_status: not_validated"]
THRESHOLD = f1.F1_THRESHOLD  # 3, unchanged
MODES = ("none", "am2")
SEGMENT_GAP_DAYS = DetrendParams().segment_gap_days  # 0.5 d, the detrend's segments
MAP_TOLERANCE = 0.25  # a cadence within 0.25 of its grid step from its grid time
MIN_PAIRS = 100  # every lag 0..K needs at least this many sample pairs
REPRO_RTOL = 1e-9  # the fit state must reproduce detrend_parts' trend to this relative error
PINV_RTOL = 1e-9  # the stored pseudo-inverse must reproduce the fitted coefficients
PINV_ATOL = 1e-12  # absolute: the flux is about 1; pinv and lstsq differ by about 1e-14
UNIT = f1.F1_UNIT


class NotAssessed(Exception):  # noqa: N818 (the record's state name)
    """A correction 5 reason for ``not_assessed`` (the specification, §7)."""


# --- the AM2 trend and its fit state (the specification, §4) -----------------------------------


def window_mask(t: np.ndarray, period: float, t0: float, half: float) -> np.ndarray:
    k = np.floor((t - t0) / period + 0.5)
    return np.abs(t - (t0 + k * period)) <= half


def am2_mask(t, period, t0, duration) -> np.ndarray:
    """AM2's mask: ± ``transit_mask_half_width_durations`` durations about each epoch centre."""
    half = DetrendParams().transit_mask_half_width_durations * duration
    return window_mask(t, period, t0, half)


def _fit_record(x: np.ndarray, y: np.ndarray, params: DetrendParams):
    """``detrend._fit_quadratic`` step for step, also returning the samples of the last least
    squares (``used``) and its rank."""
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


def fit_state(t: np.ndarray, flux: np.ndarray, mask: np.ndarray) -> dict:
    """The trend of ``detrend_parts`` rebuilt with its fit state: per knot the global indices of
    the samples of its last least squares, their pseudo-inverse (coefficients = P @ flux[idx]) and
    the rank; per cadence its left and right knot (global knot numbers) and blend weight, or a
    fallback flag (no unmasked point, no knot fitted)."""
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
            coef, used, rank = _fit_record(x, good_f[lo:hi], params)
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


def _phi(x: float) -> np.ndarray:
    return np.array([1.0, x, x * x])


def trend_at(state: dict, t: np.ndarray, flux: np.ndarray, idx: np.ndarray) -> np.ndarray:
    """g = S flux at the cadences ``idx``, through the frozen fit state (each knot's coefficients
    recomputed as P @ flux[samples]): the linear map whose transpose ``s_transpose`` applies."""
    knots = state["knots"]
    coef = {}
    out = np.empty(idx.size)
    for n, i in enumerate(idx):
        val = 0.0
        for kn, wt in ((state["left"][i], 1.0 - state["weight"][i]),
                       (state["right"][i], state["weight"][i])):  # fmt: skip
            if wt == 0.0:
                continue
            if kn not in coef:
                kd = knots[kn]
                coef[kn] = kd["pinv"] @ flux[kd["idx"]]
            val += wt * float(_phi(t[i] - knots[kn]["t"]) @ coef[kn])
        out[n] = val
    return out


def s_transpose(state: dict, t: np.ndarray, idx: np.ndarray, u: np.ndarray, n: int) -> np.ndarray:
    """S^T u for u supported on the cadences ``idx`` (a dense vector of length n)."""
    knots = state["knots"]
    acc: dict[int, np.ndarray] = {}
    for i, ui in zip(idx, u, strict=True):
        for kn, wt in ((state["left"][i], 1.0 - state["weight"][i]),
                       (state["right"][i], state["weight"][i])):  # fmt: skip
            if wt == 0.0:
                continue
            a = acc.setdefault(int(kn), np.zeros(3))
            a += ui * wt * _phi(t[i] - knots[kn]["t"])
    out = np.zeros(n)
    for kn, a in acc.items():
        kd = knots[kn]
        np.add.at(out, kd["idx"], kd["pinv"].T @ a)
    return out


def used_knots(state: dict, i: int) -> list[int]:
    out = []
    if state["left"][i] >= 0 and 1.0 - state["weight"][i] != 0.0:
        out.append(int(state["left"][i]))
    if state["right"][i] >= 0 and state["weight"][i] != 0.0:
        out.append(int(state["right"][i]))
    return out


def am2_trend(t, flux, flux_err, period, t0, duration, sector: int = 1):
    """AM2: the official trend (``detrend_parts``), its keep mask and the rebuilt fit state."""
    params = DetrendParams()
    mask = am2_mask(t, period, t0, duration)
    n = t.size
    lc = LightCurveData(t, flux, flux_err, np.full(n, int(sector)), np.zeros(n, dtype=int))
    _, trend, keep = detrend_parts(lc, params, mask)
    return trend, keep, fit_state(t, flux, mask)


# --- the cadence grid and Sigma_hat (the specification, §5) -------------------------------------


def cadence_grid(t: np.ndarray, valid: np.ndarray):
    """Per segment of the valid times (split at gaps > 0.5 d): the segment number and grid index
    of each valid cadence (-1 elsewhere) and each segment's grid length; NotAssessed when a
    segment has fewer than 2 cadences, a cadence is farther than 0.25 of the step from its grid
    time, or two cadences share an index."""
    n = t.size
    seg_of = np.full(n, -1, dtype=np.int64)
    grid = np.full(n, -1, dtype=np.int64)
    vi = np.nonzero(valid)[0]
    lengths = []
    for s, sl in enumerate(segment_slices(t[vi], SEGMENT_GAP_DAYS)):
        ii = vi[sl]
        if ii.size < 2:
            raise NotAssessed("cadence map: a segment with fewer than 2 cadences")
        ts = t[ii]
        step = float(np.median(np.diff(ts)))
        if not (math.isfinite(step) and step > 0):
            raise NotAssessed("cadence map: the step is not positive")
        j = np.round((ts - ts[0]) / step)
        if np.any(np.abs(ts - ts[0] - j * step) > MAP_TOLERANCE * step) or np.any(np.diff(j) <= 0):
            raise NotAssessed("cadence map: a cadence off its grid")
        seg_of[ii] = s
        grid[ii] = j.astype(np.int64)
        lengths.append(int(j[-1]) + 1)
    return seg_of, grid, lengths


def gamma_hat(x, sample, seg_of, grid, lengths, k_max: int):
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


def circulant_size(lengths, k_max: int) -> int:
    need = max(lengths) + k_max + 1
    return 1 << (need - 1).bit_length()


def spectrum(c: np.ndarray, size: int) -> np.ndarray:
    """The eigenvalues of the circulant of size ``size`` whose first column carries c(0..K) and
    its mirror: the real DFT of the symmetric sequence."""
    k_max = c.size - 1
    circ = np.zeros(size)
    circ[: k_max + 1] = c
    if k_max > 0:
        circ[size - k_max :] = c[1:][::-1]
    return np.fft.fft(circ).real


def quadratic_form(h, seg_of, grid, lengths, lam: np.ndarray) -> float:
    """sum over segments of h_s^T C h_s, C the circulant with eigenvalues lam (size lam.size):
    (1/M) sum_w lam_w |H_s(w)|^2."""
    size = lam.size
    total = 0.0
    for s, length in enumerate(lengths):
        if length + 0 > size:
            raise NotAssessed("circulant smaller than a segment")
        hs = np.zeros(size)
        sel = seg_of == s
        hs[grid[sel]] = h[sel]
        if not np.any(hs):
            continue
        p = np.abs(np.fft.fft(hs)) ** 2
        total += float(np.sum(lam * p)) / size
    return total


def lag_support(epoch_sets: list[np.ndarray], seg_of, grid) -> int:
    """K: the largest grid lag between two cadences of one epoch's influence set in one segment."""
    k_max = 0
    for members in epoch_sets:
        for s in np.unique(seg_of[members]):
            g = grid[members[seg_of[members] == s]]
            if g.size:
                k_max = max(k_max, int(g.max() - g.min()))
    return k_max


# --- the score (the specification, §§2, 3 and 6) ------------------------------------------------


def _na(reason: str, coverage: int, base: dict, metrics: dict | None = None) -> dict:
    return {"state": "not_assessed", "reason": reason, "coverage": int(coverage),
            "coverage_unit": UNIT, "threshold": THRESHOLD, "metrics": metrics or {},
            "baseline": base, "labels": LABELS}  # fmt: skip


def decide(contrast: float, variance: float, k: float = 1.0) -> tuple[str, float]:
    """OE5 = |c| / sqrt(k V) and the state (fail if OE5 > 3); k is S2's variance factor (1 when
    no stress)."""
    oe = abs(contrast) / math.sqrt(k * variance)
    return ("fail" if oe > THRESHOLD else "pass"), oe


def f1c5(t, flux, flux_err, period, t0, duration, mode: str = "none", sector: int = 1,
         parts: dict | None = None) -> dict:  # fmt: skip
    """F1 correction 5 on one case. Returns F1's record shape plus ``baseline`` (F1 at 774ce6e8 on
    the same input) and ``labels``. ``parts``, when given, receives h, q, the in-transit indices,
    the fit state and the Sigma_hat sequence (for tests and D1's checks)."""
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}")
    base: dict = {}
    parts = {} if parts is None else parts
    try:
        try:
            t = np.asarray(t, dtype=float)
            raw = np.asarray(flux, dtype=float)
            err = np.asarray(flux_err, dtype=float)
            period, t0, duration = float(period), float(t0), float(duration)
        except (TypeError, ValueError) as exc:
            raise NotAssessed(f"input conversion failed: {type(exc).__name__}") from exc
        if t.ndim != 1 or raw.shape != t.shape or err.shape != t.shape:
            raise NotAssessed("input arrays not one-dimensional of equal length")
        with np.errstate(all="ignore"):
            return _f1c5(t, raw, err, period, t0, duration, mode, sector, base, parts)
    except NotAssessed as exc:
        return _na(str(exc), base.get("coverage", 0), base)
    except f1.NUMERICAL as exc:
        return _na(f"numerical failure: {type(exc).__name__}", base.get("coverage", 0), base)


def _f1c5(t, raw, err, period, t0, duration, mode, sector, base: dict, parts: dict) -> dict:
    n = t.size
    if mode == "am2":
        trend, _keep, state = am2_trend(t, raw, err, period, t0, duration, sector)
        g = trend
    else:
        state = None
        g = np.ones(n)
    y, s = raw / g, err / g
    res = f1.f1_box(t, y, s, period, t0, duration)
    base.update(res)
    cov = int(res["coverage"])
    if res["state"] == "not_assessed":
        raise NotAssessed(f"F1: {res['reason']}")
    m = res["metrics"]

    # F1's quantities, recomputed on the full arrays and checked against its record (§2)
    valid = np.isfinite(t) & np.isfinite(y) & np.isfinite(s) & (s > 0)
    vi = np.nonzero(valid)[0]
    w = np.zeros(n)
    w[vi] = 1.0 / s[vi] ** 2
    k = np.zeros(n, dtype=np.int64)
    k[vi] = f1._epochs(t[vi], period, t0)  # noqa: SLF001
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
        raise NotAssessed("oracle self-check: F1's contrast or weights are not reproduced")
    v_white = m["s2"] / w_odd + m["s2"] / w_even
    q = np.zeros(n)
    q[odd] = w[odd] / w_odd
    q[even] = -w[even] / w_even
    mu = np.where(odd, mu_odd, np.where(even, mu_even, 0.0))
    idx = np.nonzero(in_tr)[0]

    # h (§3)
    if mode == "am2":
        if np.any(state["fallback"][idx]) or np.any(state["replaced"][idx]):
            raise NotAssessed("detrend fallback at an in-transit cadence")
        rel = np.abs(state["trend"][idx] - trend[idx]) / np.abs(trend[idx])
        if not np.all(rel <= REPRO_RTOL):
            raise NotAssessed("oracle self-check: the fit state does not reproduce the trend")
        for i in idx:
            for kn in used_knots(state, int(i)):
                kd = state["knots"][kn]
                if kd["rank"] < 3:
                    raise NotAssessed("rank-deficient knot fit at an in-transit cadence")
        knots_used = {kn for i in idx for kn in used_knots(state, int(i))}
        for kd in (state["knots"][kn] for kn in sorted(knots_used)):
            got = kd["pinv"] @ raw[kd["idx"]]
            if not np.allclose(got, kd["coef"], rtol=PINV_RTOL, atol=PINV_ATOL):
                raise NotAssessed("oracle self-check: a pseudo-inverse does not reproduce its fit")
        u = q[idx] * (y[idx] - 2.0 * mu[idx]) / g[idx]
        h = np.zeros(n)
        h[idx] = q[idx] / g[idx]
        h += s_transpose(state, t, idx, u, n)
    else:
        h = q.copy()
    parts.update({"h": h, "q": q, "idx": idx, "state": state, "g": g})
    if not np.all(np.isfinite(h)):
        raise NotAssessed("h not finite")

    # Sigma_hat (§5)
    seg_of, grid, lengths = cadence_grid(t, valid)
    epoch_sets = []
    for e in np.unique(k[idx]):
        members = idx[k[idx] == e]
        if mode == "am2":
            extra = [state["knots"][kn]["idx"] for i in members for kn in used_knots(state, int(i))]
            members = np.unique(np.concatenate([members, *extra])) if extra else members
        epoch_sets.append(members)
    support = np.nonzero(h)[0]
    if np.any(seg_of[support] < 0) or any(np.any(seg_of[mb] < 0) for mb in epoch_sets):
        raise NotAssessed("an influence cadence outside the cadence map")
    k_max = lag_support(epoch_sets, seg_of, grid)
    out_win = np.zeros(n, dtype=bool)
    out_win[vi] = f1._phase_distance(t[vi], period, t0, 0.0) > duration  # noqa: SLF001
    if mode == "am2":
        # a cadence whose trend is a fallback keeps the slow variability: not in the sample
        out_win &= ~(state["fallback"] | state["replaced"])
        for i in np.nonzero(out_win)[0]:
            if any(state["knots"][kn]["rank"] < 3 for kn in used_knots(state, int(i))):
                raise NotAssessed("rank-deficient knot fit at a sample cadence")
    # the slow component is the pipeline's own: AM2's trend, or the per-segment mean without one
    x = np.zeros(n)
    if mode == "am2":
        x[out_win] = raw[out_win] - g[out_win]
    else:
        for sg in range(len(lengths)):
            sel = out_win & (seg_of == sg)
            if np.any(sel):
                x[sel] = raw[sel] - float(np.mean(raw[sel]))
    gamma, pairs = gamma_hat(x, out_win, seg_of, grid, lengths, k_max)
    if int(pairs.min()) < MIN_PAIRS:
        raise NotAssessed(f"Sigma_hat: fewer than {MIN_PAIRS} pairs at a lag")
    if not (math.isfinite(gamma[0]) and gamma[0] > 0) or not np.all(np.isfinite(gamma)):
        raise NotAssessed("Sigma_hat: gamma(0) not positive or a lag not finite")
    n_a = int(out_win.sum())
    bandwidth = n_a
    c = np.maximum(0.0, 1.0 - np.arange(k_max + 1) / bandwidth) * gamma
    size = circulant_size(lengths, k_max)
    lam = spectrum(c, size)
    lam_plus = np.maximum(lam, 0.0)
    v_cov = quadratic_form(h, seg_of, grid, lengths, lam_plus)
    v_band = quadratic_form(h, seg_of, grid, lengths, lam)
    pos = float(np.sum(lam_plus))
    neg = float(-np.sum(np.minimum(lam, 0.0)))
    parts.update({"c": c, "gamma": gamma, "pairs": pairs, "seg_of": seg_of, "grid": grid,
                  "lengths": lengths, "epoch_sets": epoch_sets, "lam": lam})  # fmt: skip

    # V and the decision (§6)
    finite = all(math.isfinite(z) for z in (v_white, v_cov, v_band, pos, neg))
    if not (finite and pos > 0):
        raise NotAssessed("a variance or spectral sum not finite, or no positive spectrum")
    v = max(v_white, v_cov)
    if not (math.isfinite(v) and v > 0):
        raise NotAssessed("V not finite or not positive")
    state_, oe = decide(contrast, v)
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
    return {"state": state_, "reason": f"OE5 {oe:.3f} vs {THRESHOLD}", "coverage": cov,
            "coverage_unit": UNIT, "threshold": THRESHOLD, "metrics": metrics,
            "baseline": res, "labels": LABELS}  # fmt: skip


# --- for the tests and D1: the contrast with the fit held fixed ---------------------------------


def contrast_fixed_fit(state, t, flux, flux_err, period, t0, duration) -> float:
    """c(F) with every knot's kept samples frozen (g = S F at the in-transit cadences): the
    function whose gradient is h."""
    k = np.floor((t - t0) / period + 0.5)
    in_tr = np.abs(t - (t0 + k * period)) <= duration / 2.0
    idx = np.nonzero(in_tr)[0]
    g = trend_at(state, t, flux, idx)
    y = flux[idx] / g
    w = g**2 / flux_err[idx] ** 2
    par = np.mod(k[idx], 2)
    o, e = par == 1, par == 0
    return float(np.sum(w[o] * y[o]) / np.sum(w[o]) - np.sum(w[e] * y[e]) / np.sum(w[e]))
