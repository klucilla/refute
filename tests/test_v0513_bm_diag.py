"""Block BM (#218): the pure helpers of the exploratory panel diagnostic, on synthetic data only."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pytest

TOOLS = Path(__file__).resolve().parents[1] / "docs" / "validation" / "v0.5.13" / "tools"
sys.path.insert(0, str(TOOLS))

import bm_diag as bd  # noqa: E402


def _grid(days=20.0, step=2.0 / 1440.0):
    return np.arange(0.0, days, step)


def test_parity_delta_recovers_an_injected_difference():
    t = _grid()
    f = np.ones_like(t)
    w = np.full_like(t, 1e6)
    k = np.floor((t - 1.0) / 2.0 + 0.5)
    box = np.abs(t - (1.0 + k * 2.0)) <= bd.sp.BOX_DAYS / 2.0
    f[box & (np.mod(k, 2) == 1)] -= 0.002
    f[box & (np.mod(k, 2) == 0)] -= 0.001
    assert bd.parity_delta(t, f, w, 2.0, 1.0, bd.sp.BOX_DAYS) == pytest.approx(-0.001)


def test_parity_delta_without_one_parity_is_nan():
    t = np.linspace(0.0, 0.5, 300)
    assert math.isnan(bd.parity_delta(t, np.ones_like(t), np.ones_like(t), 5.0, 0.25, 0.1))


def test_reduced_chi2_of_white_noise_is_near_one():
    rng = np.random.default_rng(1)
    sig = 0.01
    x = rng.normal(0.0, sig, 20000)
    w = np.full(x.size, 1.0 / sig**2)
    assert bd.reduced_chi2(x, w) == pytest.approx(1.0, abs=0.05)
    assert bd.point_chi2(x, w) == pytest.approx(1.0, abs=0.05)


def test_window_and_bins_chi2_see_white_noise_as_one():
    rng = np.random.default_rng(2)
    t = _grid(60.0)
    sig = 1e-3
    f = 1.0 + rng.normal(0.0, sig, t.size)
    w = np.full(t.size, 1.0 / sig**2)
    assert bd.window_chi2(t, f, w, 1.7, 0.3, bd.sp.BOX_DAYS) == pytest.approx(1.0, abs=0.6)
    base = bd.baseline_mask(t, 1.7, 0.3, bd.sp.BOX_DAYS)
    assert bd.bins_chi2(t[base], f[base], w[base], bd.sp.BOX_DAYS) == pytest.approx(1.0, abs=0.2)


def test_window_chi2_sees_correlated_noise():
    rng = np.random.default_rng(3)
    t = _grid(60.0)
    sig = 1e-3
    f = 1.0 + rng.normal(0.0, sig, t.size)
    f += 5e-4 * np.sin(2 * np.pi * t / 0.37)  # a coherent wiggle on the window scale
    w = np.full(t.size, 1.0 / sig**2)
    assert bd.window_chi2(t, f, w, 1.7, 0.3, bd.sp.BOX_DAYS) > 3.0


def test_gap_edges_and_min_distance():
    t = np.concatenate([np.arange(0.0, 1.0, 0.01), np.arange(2.0, 3.0, 0.01)])
    edges = bd.gap_edges(t, 0.5)
    assert edges.size == 2
    assert edges[0] == pytest.approx(0.99)
    assert edges[1] == pytest.approx(2.0)
    assert bd.min_distance(np.array([2.5]), edges) == pytest.approx(0.5)
    assert bd.min_distance(np.zeros(0), edges) is None
    assert bd.gap_edges(np.arange(0.0, 1.0, 0.01), 0.5).size == 0


def test_mask_edges_cover_the_span():
    t = np.arange(0.0, 10.0, 0.01)
    m = [{"period_days": 3.0, "epoch_btjd": 1.0, "half_width_days": 0.1}]
    e = bd.mask_edges(t, m)
    assert np.any(np.isclose(e, 0.9))
    assert np.any(np.isclose(e, 4.1))
    assert bd.mask_edges(t, []).size == 0


def test_flares_near_counts_only_near_high_points():
    rng = np.random.default_rng(4)
    t = _grid(20.0)
    f = 1.0 + rng.normal(0.0, 1e-3, t.size)
    period, t0 = 2.0, 1.0
    near = np.argmin(np.abs(t - (t0 + bd.sp.BOX_DAYS)))  # one box width from the centre
    far = np.argmin(np.abs(t - (t0 + 1.0)))
    f[near] += 0.05
    f[far] += 0.05
    assert bd.flares_near(t, f, period, t0, bd.sp.BOX_DAYS) == 1


def test_wilson_and_binomial():
    lo, hi = bd.wilson(0, 50)
    assert lo == pytest.approx(0.0, abs=1e-12)
    assert hi == pytest.approx(0.0713, abs=1e-3)
    assert bd.wilson(0, 0) is None
    assert bd.binom_tail_at_least(10, 0.5, 0) == 1.0
    assert bd.binom_tail_at_least(10, 0.5, 10) == pytest.approx(0.5**10)
    assert bd.binom_tail_at_least(4, 0.5, 2) == pytest.approx(11 / 16)


def test_half_normal_tail():
    assert bd.half_normal_tail(3.0) == pytest.approx(0.0026998, rel=1e-4)


def test_clean_removes_non_finite_numbers():
    doc = {"a": float("nan"), "b": [np.float64("inf"), 1.5, np.int64(3)], "c": "x"}
    assert bd.clean(doc) == {"a": None, "b": [None, 1.5, 3], "c": "x"}


def test_depth_values_flag_the_arm_above_the_ceiling():
    ref = {"w_odd": 1e6, "w_even": 1e6, "sigma_r2": 0.02, "n_eff": 4.0, "n_eff_odd": 2.0,
           "n_eff_even": 2.0, "se_common": math.sqrt(2e-6 + 0.02 / 4.0)}  # fmt: skip
    out = bd.depth_values(ref, 12.5, "odd")
    assert out["depths"]["null"] == pytest.approx(12.5 * ref["se_common"])
    assert "red_deep" in out["over_0_20"]
    assert 0.0 < out["red_share_of_se2"] <= 1.0


def test_half_count_and_group_rate():
    assert bd.half_count([10, 1, 1, 1, 1, 1]) == 1
    assert bd.half_count([2, 2, 2, 2]) == 2
    assert bd.half_count([0, 0]) == 0
    rows = [
        {"d_dump": 0.1, "recorded_state": "fail"},
        {"d_dump": 0.2, "recorded_state": "pass"},
        {"d_dump": 3.0, "recorded_state": "pass"},
        {"d_dump": None, "recorded_state": "fail"},
    ]
    g = bd.group_rate(rows, "d_dump")
    assert (g["near"]["n"], g["near"]["fail"]) == (2, 1)
    assert (g["far"]["n"], g["far"]["fail"]) == (2, 1)


def test_robust_sd_of_normal_draws():
    rng = np.random.default_rng(5)
    assert bd.robust_sd(rng.normal(0.0, 2.0, 50000)) == pytest.approx(2.0, rel=0.03)
    assert bd.robust_sd(np.array([1.0])) is None
