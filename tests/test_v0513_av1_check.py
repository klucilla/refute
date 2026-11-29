"""AV1's check of rule 2: the oracle outside src/ (rules 1 and 2 of correction 3, revision 2)
and the run's seed range. Exploratory, post hoc, method_status: not_validated. The fixtures use
seeds far from every recorded range (31,337 and 31,338)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "docs" / "validation" / "v0.5.13" / "tools"
sys.path.insert(0, str(TOOLS))
_spec = importlib.util.spec_from_file_location("av1_check", TOOLS / "av1_check.py")
av1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(av1)
rules = av1.rules
s3 = av1.s3
mc = av1.mc


def _case(kind: str, family: str = "U", seed: int = 31_337):
    cell = {"id": "t", "family": family, "kind": kind, "rms": 1e-3, "tau_h": 1}
    g = mc.geometry()
    labels = s3.labels_for(g, kind)
    return s3.background(g, cell, labels, seed)


def test_the_seed_range_is_disjoint_from_every_recorded_and_reserved_range():
    lo, hi = av1.seed_range()
    assert (lo, hi) == (227_000_000, 227_035_299)
    _, ranges = av1.catalogue()
    assert av1.overlapping(lo, hi, ranges) == []
    assert [226_000_000, 226_002_999] in ranges and [225_000_000, 225_095_299] in ranges
    assert av1.overlapping(lo, hi, [[hi, hi + 1]]) == [[hi, hi + 1]]


def test_grid_zero_of_the_oracle_is_the_current_estimator_on_u():
    from refute.packs.tess.screen_d5 import f1_box

    t, f, s = _case("ar1")
    cur = f1_box(t, f, s, mc.P, mc.T0, mc.T)
    new = rules.f1(t, f, s, mc.P, mc.T0, mc.T)
    assert cur["state"] != "not_assessed" and new["state"] != "not_assessed"
    cm, nm = cur["metrics"], new["metrics"]
    assert nm["baseline_points_capped"] == 0
    assert abs(nm["s2"] - cm["s2"]) <= 1e-12 * cm["s2"]
    assert abs(max(0.0, nm["red_r0"]) - cm["sigma_r"] ** 2) <= 1e-9 * cm["sigma_r"] ** 2
    assert abs(nm["delta_odd"] - cm["delta_odd"]) <= 1e-12
    assert len(nm["red_bins"]) == 4
    # the floor: rule 2's sigma_r is never below the current grid's
    assert nm["sigma_r"] >= cm["sigma_r"] * (1 - 1e-12)
    if nm["red_shift_mean"] <= nm["red_r0"]:
        assert new["state"] == cur["state"]
        assert abs(nm["oe_box"] - cm["oe_box"]) <= 1e-9 * cm["oe_box"]


def test_the_floor_holds_on_anchored_blocks():
    from refute.packs.tess.screen_d5 import f1_box

    t, f, s = _case("anchored", seed=31_338)
    cur = f1_box(t, f, s, mc.P, mc.T0, mc.T)
    new = rules.f1(t, f, s, mc.P, mc.T0, mc.T)
    assert new["metrics"]["sigma_r"] >= cur["metrics"]["sigma_r"] * (1 - 1e-12)
    assert new["metrics"]["oe_box"] <= cur["metrics"]["oe_box"] * (1 + 1e-12)


def test_the_cap_acts_on_b6_only():
    t, f, s = _case("ar1", family="B6")
    new = rules.f1(t, f, s, mc.P, mc.T0, mc.T)
    assert new["state"] != "not_assessed"
    assert new["metrics"]["baseline_points_capped"] == 1
    w = 1.0 / s**2
    assert np.isclose(new["metrics"]["baseline_weight_cap"], 100.0 * np.median(w[w < w.max()]),
                      rtol=1e-6)  # fmt: skip


def test_a_shifted_grid_with_two_bins_is_invalid():
    tb = np.array([0.0, 0.3, 1.0, 1.3, 2.0, 2.3])
    fb = np.array([0.1, -0.2, 0.3, 0.0, -0.1, 0.2])
    wt = np.ones(6)
    r0 = rules.grid_red(tb, fb, wt, 1.0, 0.0, 1.0, 0)
    assert isinstance(r0, tuple) and r0[1] == 3
    assert rules.grid_red(tb, fb, wt, 1.0, 0.0, 1.0, 1) == "bins"


def test_an_invalid_bin_index_is_not_assessed_with_the_declared_reason():
    t = np.linspace(0.0, 1e7, 200)
    f = np.zeros(200) + np.sin(np.arange(200))
    s = np.ones(200)
    res = rules.f1(t, f, s, 1.37, 0.1, 1e-10)
    assert res["state"] == "not_assessed"
    assert res["reason"] == "noise unavailable (baseline or bins)"
    assert res["detail"] == "grid 0: index"
