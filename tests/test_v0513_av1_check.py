"""AV1's check of rule 2: the oracle outside src/ (rules 1 and 2 of correction 3, revision 2)
and the run's seed range. Exploratory, post hoc, method_status: not_validated. The fixtures use
seeds far from every recorded range (31,337 and 31,338). One test is replaced under correction 3
revision 4 (AX4, #218): see tests/v0513_sc3_goldens.json."""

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
    # Correction 3 revision 4 (AX4, #218; tests/v0513_sc3_goldens.json): src/'s F1 becomes rule
    # 2's, so its expected value was the old estimator's. The same fixture now asserts src/
    # against the independent correction-3 oracle (tests/v0513_sc3_oracle.py), and AV1's oracle
    # against src/.
    import math  # noqa: PLC0415

    from refute.packs.tess.screen_d5 import f1_box  # noqa: PLC0415

    sys.path.insert(0, str(ROOT / "tests"))
    import v0513_sc3_oracle as sc3  # noqa: PLC0415

    t, f, s = _case("ar1")
    cur = f1_box(t, f, s, mc.P, mc.T0, mc.T)
    ref = sc3.f1(t, f, s, mc.P, mc.T0, mc.T)
    new = rules.f1(t, f, s, mc.P, mc.T0, mc.T)
    assert cur["state"] == ref["state"] == new["state"] != "not_assessed"
    cm, rm, nm = cur["metrics"], ref["metrics"], new["metrics"]
    for key in ("sigma_r", "s2", "oe_box", "red_r0", "red_shift_mean"):
        assert math.isclose(cm[key], rm[key], rel_tol=1e-9, abs_tol=1e-20), key
    for key in ("sigma_r", "red_r0", "red_shift_mean"):
        assert math.isclose(nm[key], cm[key], rel_tol=1e-9, abs_tol=1e-20), key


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
