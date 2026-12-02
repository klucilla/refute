"""v0.5.18 (#218, block CX): the oracle of F1 correction 5 (``docs/validation/v0.5.18/tools/
f1c5.py``), on synthetic arrays only (no network, no light curve). Identities only: the trend's
reproduction, F1's contrast and weights, h against finite differences, Sigma_hat's estimator and
quadratic form, the geometry of the binding sector, and the not_assessed paths. No test draws a
binding stream or counts rejections."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pytest

TOOLS = Path(__file__).resolve().parents[1] / "docs" / "validation" / "v0.5.18" / "tools"
sys.path.insert(0, str(TOOLS))

import f1c5 as c5  # noqa: E402

from refute.packs.tess.detrend import detrend_parts  # noqa: E402
from refute.packs.tess.params import DetrendParams  # noqa: E402
from refute.packs.tess.screen_d5 import f1_box  # noqa: E402
from refute.packs.tess.synthetic import sector_times  # noqa: E402
from refute.packs.tess.types import LightCurveData  # noqa: E402

BOX = 2.5 / 24.0
SIGMA0 = 600e-6
P, T0 = 2.3, 2000.7


def sector() -> np.ndarray:
    return sector_times(2000.0, 2.0, 13.2)


def toy_curve(t: np.ndarray, seed: int = 7, variability: float = 2e-3) -> tuple:
    """A deterministic toy: slow variability plus white and smoothed noise (a unit-test seed, not a
    binding stream)."""
    rng = np.random.default_rng(seed)
    white = SIGMA0 * rng.standard_normal(t.size)
    red = np.convolve(rng.standard_normal(t.size), np.ones(60) / 60.0, mode="same") * 4e-3
    flux = 1.0 + variability * np.sin(2.0 * np.pi * (t - 2000.0) / 3.1) + white + red
    err = np.full(t.size, SIGMA0)
    return flux, err


# --- the AM2 trend and its fit state ------------------------------------------------------------


def test_fit_state_reproduces_detrend_parts_everywhere():
    t = sector()
    flux, err = toy_curve(t)
    mask = c5.am2_mask(t, P, T0, BOX)
    lc = LightCurveData(t, flux, err, np.ones(t.size, dtype=int), np.zeros(t.size, dtype=int))
    _, trend, _keep = detrend_parts(lc, DetrendParams(), mask)
    state = c5.fit_state(t, flux, mask)
    assert not state["fallback"].any() and not state["replaced"].any()
    assert np.max(np.abs(state["trend"] - trend) / trend) <= 1e-12
    for kd in state["knots"]:
        assert kd["rank"] == 3
        # The oracle's own absolute tolerance (c5.PINV_ATOL, the blind review's B1): at 1e-15 this
        # failed on CI's Windows runner, where pinv and lstsq differ by about 1e-14.
        assert np.allclose(kd["pinv"] @ flux[kd["idx"]], kd["coef"], rtol=1e-10, atol=c5.PINV_ATOL)
    idx = np.nonzero(c5.window_mask(t, P, T0, BOX / 2.0))[0]
    assert np.allclose(c5.trend_at(state, t, flux, idx), trend[idx], rtol=1e-11, atol=0.0)


def test_am2_mask_is_s3_panels_width():
    t = sector()
    m = c5.am2_mask(t, P, T0, BOX)
    k = np.floor((t - T0) / P + 0.5)
    assert np.array_equal(m, np.abs(t - (T0 + k * P)) <= BOX)


# --- F1's quantities and the mode without detrend -----------------------------------------------


@pytest.mark.parametrize("mode", ["none", "am2"])
def test_contrast_and_white_floor_are_f1s(mode):
    t = sector()
    flux, err = toy_curve(t, seed=11, variability=0.0 if mode == "none" else 2e-3)
    parts: dict = {}
    r = c5.f1c5(t, flux, err, P, T0, BOX, mode=mode, parts=parts)
    assert r["state"] in ("pass", "fail"), r["reason"]
    m, b = r["metrics"], r["baseline"]["metrics"]
    assert math.isclose(m["contrast"], b["delta_even"] - b["delta_odd"], rel_tol=1e-9)
    want = b["s2"] / b["weight_odd"] + b["s2"] / b["weight_even"]
    assert math.isclose(m["v_white"], want, rel_tol=1e-12)
    assert m["v"] == max(m["v_white"], m["v_cov"])
    assert r["state"] == ("fail" if m["oe5"] > 3.0 else "pass")
    assert r["coverage"] == r["baseline"]["coverage"]
    assert r["labels"] == ["exploratory", "method_status: not_validated"]


def test_without_detrend_h_is_q_and_q_is_the_box_contrast():
    t = sector()
    flux, err = toy_curve(t, seed=3, variability=0.0)
    parts: dict = {}
    r = c5.f1c5(t, flux, err, P, T0, BOX, mode="none", parts=parts)
    assert r["state"] in ("pass", "fail")
    h, q = parts["h"], parts["q"]
    assert np.array_equal(h, q)
    k = np.floor((t - T0) / P + 0.5)
    sel = np.abs(t - (T0 + k * P)) <= BOX / 2.0
    odd, even = sel & (np.mod(k, 2) == 1), sel & (np.mod(k, 2) == 0)
    want = np.zeros(t.size)
    want[odd], want[even] = 1.0 / odd.sum(), -1.0 / even.sum()
    assert np.allclose(q, want, rtol=1e-12, atol=0.0)
    assert math.isclose(float(q @ flux), r["metrics"]["contrast"], rel_tol=1e-9)


# --- h against finite differences ---------------------------------------------------------------


def _probe_cadences(parts: dict, t: np.ndarray) -> dict:
    """One in-transit cadence, one out-of-window fit sample with h != 0, one far cadence (h = 0)."""
    h, idx, state = parts["h"], parts["idx"], parts["state"]
    used = {kn for i in idx for kn in c5.used_knots(state, int(i))}
    samples = np.unique(np.concatenate([state["knots"][kn]["idx"] for kn in used]))
    samples = samples[np.abs(h[samples]) > 0]
    far = np.nonzero(h == 0.0)[0]
    return {"in_transit": int(idx[len(idx) // 3]), "fit_sample": int(samples[len(samples) // 2]),
            "far": int(far[len(far) // 2])}  # fmt: skip


def test_h_matches_central_differences_with_the_fit_fixed():
    t = sector()
    flux, err = toy_curve(t, seed=5)
    parts: dict = {}
    r = c5.f1c5(t, flux, err, P, T0, BOX, mode="am2", parts=parts)
    assert r["state"] in ("pass", "fail"), r["reason"]
    h, state = parts["h"], parts["state"]
    base = c5.contrast_fixed_fit(state, t, flux, err, P, T0, BOX)
    assert math.isclose(base, r["metrics"]["contrast"], rel_tol=1e-9, abs_tol=1e-14)
    eps = 1e-4
    probes = _probe_cadences(parts, t)
    for name, j in probes.items():
        fp, fm = flux.copy(), flux.copy()
        fp[j] += eps
        fm[j] -= eps
        fd = (c5.contrast_fixed_fit(state, t, fp, err, P, T0, BOX)
              - c5.contrast_fixed_fit(state, t, fm, err, P, T0, BOX)) / (2 * eps)  # fmt: skip
        assert abs(fd - h[j]) <= 1e-6 * max(abs(h[j]), 1e-6) + 1e-10, (name, fd, h[j])
    assert h[probes["far"]] == 0.0
    # many fit samples at once: a random direction
    rng = np.random.default_rng(1)
    d = np.zeros(t.size)
    d[parts["idx"]] = rng.standard_normal(parts["idx"].size)
    sample_pool = np.nonzero(np.abs(h) > 0)[0]
    d[sample_pool] += rng.standard_normal(sample_pool.size)
    up = c5.contrast_fixed_fit(state, t, flux + eps * d, err, P, T0, BOX)
    down = c5.contrast_fixed_fit(state, t, flux - eps * d, err, P, T0, BOX)
    fd = (up - down) / (2 * eps)
    assert math.isclose(fd, float(h @ d), rel_tol=1e-6, abs_tol=1e-10)


def test_h_matches_the_real_pipeline_where_no_clip_flips():
    """End to end: detrend_parts and f1_box themselves, at cadences whose small change leaves every
    knot's kept samples unchanged."""
    t = sector()
    flux, err = toy_curve(t, seed=9)
    parts: dict = {}
    r = c5.f1c5(t, flux, err, P, T0, BOX, mode="am2", parts=parts)
    assert r["state"] in ("pass", "fail")
    h = parts["h"]
    mask = c5.am2_mask(t, P, T0, BOX)
    eps = 1e-7

    def pipeline_contrast(f):
        lc = LightCurveData(t, f, err, np.ones(t.size, dtype=int), np.zeros(t.size, dtype=int))
        _, trend, _ = detrend_parts(lc, DetrendParams(), mask)
        res = f1_box(t, f / trend, err / trend, P, T0, BOX)
        m = res["metrics"]
        return m["delta_even"] - m["delta_odd"]

    def same_fit(f) -> bool:
        a, b = c5.fit_state(t, flux, mask), c5.fit_state(t, f, mask)
        return all(np.array_equal(x["idx"], y["idx"]) for x, y in zip(a["knots"], b["knots"],
                                                                      strict=True))  # fmt: skip

    probes = _probe_cadences(parts, t)
    for name in ("in_transit", "fit_sample"):
        j = probes[name]
        fp, fm = flux.copy(), flux.copy()
        fp[j] += eps
        fm[j] -= eps
        assert same_fit(fp) and same_fit(fm), name
        fd = (pipeline_contrast(fp) - pipeline_contrast(fm)) / (2 * eps)
        assert abs(fd - h[j]) <= 1e-4 * abs(h[j]) + 1e-8, (name, fd, h[j])


def test_h_annihilates_a_constant_offset_to_first_order_in_the_depth():
    """S reproduces constants, so 1^T h = sum_i q_i (1 + y_i - 2 mu_p) / g_i, small near y = mu."""
    t = sector()
    flux, err = toy_curve(t, seed=13)
    parts: dict = {}
    c5.f1c5(t, flux, err, P, T0, BOX, mode="am2", parts=parts)
    h, q, idx = parts["h"], parts["q"], parts["idx"]
    assert abs(float(np.sum(h))) < 1e-2 * float(np.sum(np.abs(q[idx])))


# --- Sigma_hat --------------------------------------------------------------------------------


def _toy_grid():
    t = np.concatenate([2000.0 + np.arange(400) * 0.01, 2010.0 + np.arange(300) * 0.01])
    valid = np.ones(t.size, dtype=bool)
    return t, valid


def test_gamma_hat_is_the_pairwise_mean_within_segments():
    t, valid = _toy_grid()
    rng = np.random.default_rng(2)
    x = rng.standard_normal(t.size)
    sample = rng.random(t.size) < 0.8
    seg_of, grid, lengths = c5.cadence_grid(t, valid)
    gamma, pairs = c5.gamma_hat(x, sample, seg_of, grid, lengths, 12)
    for k in range(13):
        num, cnt = 0.0, 0
        for i in range(t.size):
            for j in range(t.size):
                if seg_of[i] == seg_of[j] and grid[j] - grid[i] == k and sample[i] and sample[j]:
                    num += x[i] * x[j]
                    cnt += 1
        assert pairs[k] == cnt
        assert math.isclose(gamma[k], num / cnt, rel_tol=1e-12, abs_tol=1e-15)


@pytest.mark.parametrize("mode", ["none", "am2"])
def test_slow_component_is_the_pipelines_own(mode):
    """gamma(0) is the mean square of the sample after the pipeline's own slow component: AM2's
    trend under am2, the sample's per-segment mean without a detrend."""
    t = sector()
    flux, err = toy_curve(t, seed=13, variability=0.0 if mode == "none" else 2e-3)
    parts: dict = {}
    r = c5.f1c5(t, flux, err, P, T0, BOX, mode=mode, parts=parts)
    assert r["state"] in ("pass", "fail"), r["reason"]
    k = np.floor((t - T0) / P + 0.5)
    sample = np.abs(t - (T0 + k * P)) > BOX
    seg_of = parts["seg_of"]
    if mode == "am2":
        x = flux[sample] - parts["g"][sample]
    else:
        x = np.concatenate([flux[sample & (seg_of == s)] - np.mean(flux[sample & (seg_of == s)])
                            for s in np.unique(seg_of[sample])])  # fmt: skip
    assert parts["pairs"][0] == x.size == r["metrics"]["sample_size"]
    assert math.isclose(parts["gamma"][0], float(np.mean(x * x)), rel_tol=1e-12)


def _dense_from_spectrum(lam: np.ndarray, length: int) -> np.ndarray:
    col = np.fft.ifft(lam).real
    i = np.arange(length)
    return col[(i[None, :] - i[:, None]) % lam.size]


def test_quadratic_form_equals_the_dense_banded_toeplitz_and_the_clipped_circulant():
    t, valid = _toy_grid()
    seg_of, grid, lengths = c5.cadence_grid(t, valid)
    rng = np.random.default_rng(4)
    h = np.zeros(t.size)
    h[50:80] = rng.standard_normal(30)
    h[420:440] = rng.standard_normal(20)
    for c in (np.array([1.0, 0.6, 0.3, 0.1]), np.array([1.0, 0.9, 0.9, 0.9, 0.9])):
        size = c5.circulant_size(lengths, c.size - 1)
        lam = c5.spectrum(c, size)
        # unclipped: the banded Toeplitz, segment blocks
        dense = 0.0
        for s, length in enumerate(lengths):
            toe = np.zeros((length, length))
            for k, ck in enumerate(c):
                toe += ck * (np.eye(length, k=k) + (np.eye(length, k=-k) if k else 0))
            hs = np.zeros(length)
            hs[grid[seg_of == s]] = h[seg_of == s]
            dense += float(hs @ toe @ hs)
        assert math.isclose(c5.quadratic_form(h, seg_of, grid, lengths, lam), dense, rel_tol=1e-10)
        # clipped: the principal block of the circulant with eigenvalues max(lam, 0)
        lam_p = np.maximum(lam, 0.0)
        clipped = 0.0
        for s, length in enumerate(lengths):
            sig = _dense_from_spectrum(lam_p, length)
            assert np.linalg.eigvalsh(sig).min() >= -1e-10
            hs = np.zeros(length)
            hs[grid[seg_of == s]] = h[seg_of == s]
            clipped += float(hs @ sig @ hs)
        got = c5.quadratic_form(h, seg_of, grid, lengths, lam_p)
        assert math.isclose(got, clipped, rel_tol=1e-9)
        assert got >= 0.0
    assert c5.spectrum(np.array([1.0, 0.9, 0.9, 0.9, 0.9]), 64).min() < 0  # the second c clips


def test_without_detrend_the_banded_form_is_the_sum_over_epochs():
    """K is below the first cross-epoch lag, so the banded (unclipped) form is sum_e h_e^T T h_e,
    the F1-weighted analogue of Pont et al. 2006, Eq. 5: no cross-epoch term enters it (spectral
    clipping can restore cross-epoch terms in the clipped form)."""
    t = sector()
    flux, err = toy_curve(t, seed=21, variability=0.0)
    parts: dict = {}
    r = c5.f1c5(t, flux, err, 1.0, 2000.3, BOX, mode="none", parts=parts)
    assert r["state"] in ("pass", "fail")
    c, h, seg_of, grid = parts["c"], parts["h"], parts["seg_of"], parts["grid"]
    k_max = c.size - 1
    assert k_max < round(1.0 / (2.0 / 1440.0)) - k_max  # below the first cross-epoch lag
    total = 0.0
    for members in parts["epoch_sets"]:
        g = grid[members]
        d = np.abs(g[:, None] - g[None, :])
        same = seg_of[members][:, None] == seg_of[members][None, :]
        cm = np.where(same & (d <= k_max), c[np.minimum(d, k_max)], 0.0)
        total += float(h[members] @ cm @ h[members])
    if r["metrics"]["spectral_negative_fraction"] == 0.0:
        assert math.isclose(r["metrics"]["v_cov"], total, rel_tol=1e-9)
    assert math.isclose(r["metrics"]["v_band_unclipped"], total, rel_tol=1e-9)


@pytest.mark.parametrize("period", [1.0, 6.0])
def test_binding_sector_geometry_is_assessable(period):
    """The binding cells' sector (sector_times(2000, 2, 13.2)) at the shortest and longest period:
    the cadence map holds, every lag has >= 100 pairs, K is the box span, below the first
    cross-epoch lag. A deterministic flux (no draw)."""
    t = sector()
    flux = 1.0 + 1e-3 * np.sin(2.0 * np.pi * (t - 2000.0) / 0.37) + 4e-4 * np.cos(t * 977.0)
    err = np.full(t.size, SIGMA0)
    r = c5.f1c5(t, flux, err, period, 2000.4, BOX, mode="none")
    assert r["state"] in ("pass", "fail"), r["reason"]
    m = r["metrics"]
    assert m["min_pairs"] >= 100
    assert m["lag_support_k"] <= 75
    assert m["lag_support_k"] < round(period * 720) - 75


# --- the decision and the not_assessed paths ------------------------------------------------------


def test_decide_and_s2_factor():
    assert c5.decide(3.0, 1.0) == ("pass", 3.0)
    state, oe = c5.decide(3.0 + 1e-9, 1.0)
    assert state == "fail" and oe > 3.0
    state, oe = c5.decide(4.0, 1.0, k=2.0)
    assert state == "pass" and math.isclose(oe, 4.0 / math.sqrt(2.0))


def test_f1_not_assessed_propagates():
    t = sector()[:15]
    r = c5.f1c5(t, np.ones(t.size), np.full(t.size, SIGMA0), P, T0, BOX)
    assert r["state"] == "not_assessed" and r["reason"].startswith("F1: ")


def test_off_grid_cadence_is_not_assessed():
    t = sector().copy()
    flux, err = toy_curve(t, seed=17, variability=0.0)
    t[5000] += 0.4 * 2.0 / 1440.0
    r = c5.f1c5(t, flux, err, P, T0, BOX)
    assert r["state"] == "not_assessed" and r["reason"].startswith("cadence map")


def test_too_few_pairs_is_not_assessed(monkeypatch):
    t = sector()
    flux, err = toy_curve(t, seed=19, variability=0.0)
    monkeypatch.setattr(c5, "MIN_PAIRS", 10**9)
    r = c5.f1c5(t, flux, err, P, T0, BOX)
    assert r["state"] == "not_assessed" and r["reason"].startswith("Sigma_hat: fewer than")


def test_detrend_fallback_at_an_in_transit_cadence_is_not_assessed():
    """A short segment entirely inside one AM2 mask: its trend is the median fallback."""
    t = sector()
    period, t0 = 2.3, 2000.7
    k_last = math.floor((t[-1] - t0) / period) + 3
    centre = t0 + k_last * period
    extra = centre + (np.arange(40) - 20) * (2.0 / 1440.0)
    tt = np.concatenate([t, extra])
    flux, err = toy_curve(tt, seed=23)
    r = c5.f1c5(tt, flux, err, period, t0, BOX, mode="am2")
    assert r["state"] == "not_assessed"
    assert r["reason"] == "detrend fallback at an in-transit cadence"


def test_out_of_window_fallback_cadences_leave_the_am2_sample():
    """A short segment far from every window: its trend is a fallback, so its cadences are not in
    Sigma_hat's sample, and the case is still assessed."""
    t = sector()
    period, t0 = 2.3, 2000.7
    k_last = math.floor((t[-1] - t0) / period) + 3
    centre = t0 + (k_last + 0.5) * period
    extra = centre + (np.arange(20) - 10) * (2.0 / 1440.0)
    tt = np.concatenate([t, extra])
    flux, err = toy_curve(tt, seed=29)
    parts: dict = {}
    r = c5.f1c5(tt, flux, err, period, t0, BOX, mode="am2", parts=parts)
    assert r["state"] in ("pass", "fail"), r["reason"]
    tail = np.arange(t.size, tt.size)
    assert np.all(parts["state"]["fallback"][tail] | parts["state"]["replaced"][tail])
    k = np.floor((t - t0) / period + 0.5)
    want = int(np.sum(np.abs(t - (t0 + k * period)) > BOX))
    assert r["metrics"]["sample_size"] == want == parts["pairs"][0]


def test_an_influence_cadence_outside_the_cadence_map_is_not_assessed(monkeypatch):
    """A defensive guard (F1 refuses invalid inputs before it): a fit sample next to a window, where
    h is nonzero under AM2, is taken off the cadence map by a wrapped map."""
    t = sector()
    flux, err = toy_curve(t, seed=41)
    k = np.floor((t - T0) / P + 0.5)
    i = int(np.argmin(np.abs(t - (T0 + k * P) - 1.3 * BOX)))
    real = c5.cadence_grid

    def unmapped(tt, valid):
        seg_of, grid, lengths = real(tt, valid)
        seg_of[i], grid[i] = -1, -1
        return seg_of, grid, lengths

    monkeypatch.setattr(c5, "cadence_grid", unmapped)
    r = c5.f1c5(t, flux, err, P, T0, BOX, mode="am2")
    assert r["state"] == "not_assessed"
    assert r["reason"] == "an influence cadence outside the cadence map"


@pytest.mark.parametrize("mode", ["none", "am2"])
def test_bad_input_shapes_are_not_assessed(mode):
    t = sector()
    flux, err = toy_curve(t, seed=31)
    r = c5.f1c5(t, flux[:-1], err, P, T0, BOX, mode=mode)
    assert r["state"] == "not_assessed" and r["reason"].startswith("input arrays")
    r = c5.f1c5(t.reshape(-1, 1), flux.reshape(-1, 1), err.reshape(-1, 1), P, T0, BOX, mode=mode)
    assert r["state"] == "not_assessed" and r["reason"].startswith("input arrays")
    r = c5.f1c5(t, flux, err, "x", T0, BOX, mode=mode)
    assert r["state"] == "not_assessed" and r["reason"].startswith("input conversion")


def test_taper_is_bartlett_at_the_sample_size():
    """c(k) = max(0, 1 - k/N_a) gamma(k), B = N_a reported as the taper bandwidth."""
    t = sector()
    flux, err = toy_curve(t, seed=37, variability=2e-3)
    parts: dict = {}
    r = c5.f1c5(t, flux, err, P, T0, BOX, mode="am2", parts=parts)
    m = r["metrics"]
    assert m["taper_bandwidth"] == m["sample_size"]
    k = np.arange(parts["c"].size)
    want = np.maximum(0.0, 1.0 - k / m["sample_size"]) * parts["gamma"]
    assert np.array_equal(parts["c"], want)


def test_bad_mode_is_refused():
    with pytest.raises(ValueError):
        c5.f1c5(np.zeros(3), np.zeros(3), np.ones(3), 1.0, 0.0, 0.1, mode="dt")


def test_pinv_self_check_passes_on_a_quiet_curve():
    """Near-zero fitted slopes and curvatures: pinv and lstsq differ by rounding only."""
    t = sector()
    flux = 1.0 + 6e-4 * math.sqrt(2.0 / 3.0) * (
        np.cos(t * 977.0) + np.cos(t * 1733.3 + 1.0) + np.cos(t * 2531.7 + 2.0)
    )
    err = np.full(t.size, SIGMA0)
    for period, t0 in ((1.0, 2000.3), (1.37, 2000.9)):
        r = c5.f1c5(t, flux, err, period, t0, BOX, mode="am2")
        assert r["state"] in ("pass", "fail"), r["reason"]
