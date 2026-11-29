"""Correction 3, revision 4 (adopted, #218 comment 7250204519; with its correction of 2026-11-29):
the tests of its section 8, written and pushed before the ``src/`` change (AX4). Exploratory,
``method_status: not_validated``.

**The oracle** is ``tests/v0513_sc3_oracle.py``: independent, written from the texts, importing
nothing from ``src/`` and not reading ``av1_rules.py`` (checked below).

**The contract on ``refute.packs.tess.screen_d5``** that the corrected code must meet (decided
here, before the code):
- ``_noise_f1(t, f, w, period, t0, duration)`` returns ``None`` or a tuple whose first three items
  are ``(s2, sigma_r2, m_b)`` under rules 1 and 2, and whose fourth item is a dict with
  ``baseline_weight_cap``, ``baseline_points_capped``, ``baseline_kish_n``,
  ``baseline_kish_n_capped``, ``red_r0``, ``red_shift_mean`` and ``red_bins``;
- ``_red_grid(tb, fb, wt, s2, t_min, duration, j)`` returns ``None`` or grid j's quantities, a dict
  with ``mu`` and ``W`` (arrays, the retained bins in index order), ``B``, ``mu_bar``, ``Q0``,
  ``C``, ``M`` and ``R``, given the baseline's times, fluxes and capped weights;
- ``f1_box``'s assessed records carry the seven metrics above; its ``not_assessed`` records keep
  ``dropped`` and ``valid`` only (empty metrics on a contained numerical failure, as now).

**The tolerances** (stated before the code): a value against the oracle, relative 1e-9 with an
absolute floor of 1e-20 (variances, in flux squared) or 1e-12 (``oe_box``); bit identity where
section 8 asks for it (test 1, ``float.hex``); exact equality where the inputs to a computation
are equal (tests 3 and 6). Test 6's block fixtures check "about half" and "about 0.6875" of the
block variance within 25 % (about 3.5 times the spread of AV1's 3,000 cases).

**The seeds** are in ``tests/v0513_sc3_seeds.py`` (228,000,000 to 228,003,999), disjoint from
every recorded range and from S2's (checked below). Test 1's values were captured from ``src/``
before the change (``tests/v0513_sc3_golden.json``); B4's clipping seeds were found with the
oracle only (``tests/v0513_sc3_clip_seeds.json``).
"""

from __future__ import annotations

import ast
import functools
import hashlib
import importlib
import inspect
import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "docs" / "validation" / "v0.5.13" / "tools"))
import s3_synth as s3  # noqa: E402

import v0512_oracles as oc2  # noqa: E402
import v0513_sc3_oracle as oracle  # noqa: E402
import v0513_sc3_seeds as seeds  # noqa: E402

mc = s3.mc
GOLDEN = json.loads((ROOT / "tests" / "v0513_sc3_golden.json").read_text(encoding="utf-8"))
CLIP = json.loads((ROOT / "tests" / "v0513_sc3_clip_seeds.json").read_text(encoding="utf-8"))
GOLDENS_LIST = ROOT / "tests" / "v0513_sc3_goldens.json"
REL, ABS_VAR, ABS_OE = 1e-9, 1e-20, 1e-12
NEW = ("baseline_weight_cap", "baseline_points_capped", "baseline_kish_n",
       "baseline_kish_n_capped", "red_r0", "red_shift_mean", "red_bins")  # fmt: skip
NOISE_REASON = "noise unavailable (baseline or bins)"
FINAL = ("sigma_r", "sigma_odd", "sigma_even", "oe_box")
TAU2 = 1e-6  # the block cells' variance (RMS 1e-3)


def screen():
    return importlib.import_module("refute.packs.tess.screen_d5")


@functools.cache
def geometry():
    return mc.geometry()


def close(a, b, abs_tol=ABS_VAR) -> bool:
    return math.isclose(a, b, rel_tol=REL, abs_tol=abs_tol)


def unhex(x):
    if isinstance(x, str):
        try:
            return float.fromhex(x)
        except ValueError:
            return x
    if isinstance(x, dict):
        return {k: unhex(v) for k, v in x.items()}
    if isinstance(x, list):
        return [unhex(v) for v in x]
    return x


def golden_input(name: str, seed: int):
    g = geometry()
    if name == "U-ar1-0.001-1h":
        cell = {"id": name, "family": "U", "kind": "ar1", "rms": 1e-3, "tau_h": 1}
        return s3.background(g, cell, None, seed)
    return mc.curve(g, name.split("-")[0], seed)


def block_input(kind: str, seed: int):
    g = geometry()
    cell = {"id": kind, "family": "U", "kind": kind, "rms": 1e-3}
    return s3.background(g, cell, s3.labels_for(g, kind), seed)


def b6_red_input():
    cell = {"id": "B6-ar1", "family": "B6", "kind": "ar1", "rms": 1e-3, "tau_h": 1}
    return s3.background(geometry(), cell, None, seeds.TEST5_B6_AR1)


def base_mask(t, period=mc.P, t0=mc.T0, duration=mc.T):
    return oracle.phase_distance(t, period, t0) > duration


def all_baseline(counts, sigmas, seed_n):
    """Points that are all baseline (P huge, t0 far): bin b of width 1 holds counts[b] points at
    exact binary times b + (i + 1)/8, each with sigma sigmas[b]."""
    rng = np.random.default_rng([seeds.SMALL, seed_n])
    t, s = [], []
    for b, (n, sg) in enumerate(zip(counts, sigmas, strict=True)):
        t.extend(b + (np.arange(n) + 1) / 8)
        s.extend([sg] * n)
    t, s = np.asarray(t, float), np.asarray(s, float)
    f = 1.0 + 1e-3 * rng.standard_normal(t.size)
    return t, f, 1.0 / s**2, 1e6, -1e5, 1.0


def transition_input():
    """Grid 0 holds exactly 3 valid bins (6, 2 and 2 points) and a shifted grid holds 2."""
    base_t = [0.0, 0.6, 0.65, 0.7, 0.8, 0.9, 1.1, 1.6, 2.1, 2.6]
    tr = [c + x for c in (50.0, 150.0) for x in (-0.2, -0.1, 0.0, 0.1, 0.2)]
    rng = np.random.default_rng([seeds.SMALL, 1])
    t = np.array(base_t + tr)
    f = np.concatenate([1.0 + 1e-3 * rng.standard_normal(len(base_t)), np.ones(len(tr))])
    return t, f, np.full(t.size, 1e-3), 100.0, 50.0, 1.0


def invalid_index_input():
    """Valid epochs and parity coverage (two transits of 5 points); one baseline cadence at
    t = 2^54, whose grid-0 bin index is above 2^53 while its epoch index (about 1.8e15) is not."""
    p, t0, d = 10.0, 0.25, 1.0
    tr = [c + x for c in (10.25, 20.25) for x in (-0.2, -0.1, 0.0, 0.1, 0.2)]
    base = [2.0 + 0.5 * i for i in range(12)] + [2.0**54]
    t = np.array(sorted(tr + base))
    rng = np.random.default_rng([seeds.SMALL, 5])
    f = 1.0 + 1e-3 * rng.standard_normal(t.size)
    return t, f, np.full(t.size, 1e-3), p, t0, d


def index_input():
    """A full F1 input whose shifted grids hold negative indices: baseline cadences at exact
    binary times from t_min = 0, two transits (k = 0, even; k = 1, odd)."""
    p, t0, d = 10.0, 5.25, 1.0
    tr = [c + x for c in (5.25, 15.25) for x in (-0.25, -0.125, 0.0, 0.125, 0.25)]
    base = [i / 8 for i in range(0, 29)] + [7.5 + i / 8 for i in range(49)]
    base += [17.5 + i / 8 for i in range(17)]
    t = np.array(sorted(tr + base))
    rng = np.random.default_rng([seeds.SMALL, 6])
    f = 1.0 + 1e-3 * rng.standard_normal(t.size)
    return t, f, np.full(t.size, 1e-3), p, t0, d


def clustered_input(per_bin: int, flux: str):
    """Baseline cadences in three clusters (offsets 0.45 to 0.6 in bins 0, 1 and 2), so that every
    grid holds 3 bins of ``per_bin`` points; two transits of 6 points (at least 20 valid points).
    ``flux``: "random", "flat" (s2 = 0) or "huge" (non-finite arithmetic)."""
    offs = [0.45, 0.5, 0.55, 0.6][:per_bin]
    base = [b + o for b in (0, 1, 2) for o in offs]
    tr = [c + x for c in (50.0, 150.0) for x in (-0.25, -0.15, -0.05, 0.05, 0.15, 0.25)]
    rng = np.random.default_rng([seeds.SMALL, 7])
    fb = {"random": 1.0 + 1e-3 * rng.standard_normal(len(base)),
          "flat": np.ones(len(base)),
          "huge": np.array([1e200, -1e200] * (len(base) // 2))}[flux]  # fmt: skip
    t = np.array(base + tr)
    f = np.concatenate([fb, np.ones(len(tr))])
    return t, f, np.full(t.size, 1e-3), 100.0, 50.0, 1.0


def few_baseline_input():
    """At least 20 valid points but only 9 baseline cadences, every grid holding 3 bins."""
    return clustered_input(3, "random")


def grids_hold_three_bins(t, period, t0, duration) -> bool:
    tb = t[oracle.phase_distance(t, period, t0) > duration]
    for j in range(4):
        idx = np.floor((tb - (float(t.min()) + j * duration / 4)) / duration)
        _, counts = np.unique(idx, return_counts=True)
        if int(np.sum(counts >= 2)) < 3:
            return False
    return True


def origin_input():
    """The earliest valid cadences are in transit (d(t, 0) <= T at t_min)."""
    p, t0, d = 10.0, 0.25, 1.0
    tr = [c + x for c in (0.25, 10.25) for x in (-0.2, -0.1, 0.0, 0.1, 0.2)]
    base = list(np.arange(1.5, 8.5, 0.37)) + list(np.arange(11.5, 18.5, 0.37))
    rng = np.random.default_rng([seeds.SMALL, 2])
    t = np.array(tr + base)
    order = np.argsort(t)
    f = np.concatenate([np.ones(len(tr)), 1.0 + 1e-3 * rng.standard_normal(len(base))])
    return t[order], f[order], np.full(t.size, 1e-3), p, t0, d


def clip_input(cls: str):
    return mc.curve(geometry(), "U", CLIP["classes"][cls]["seed"])


def src_noise(t, f, s, period=mc.P, t0=mc.T0, duration=mc.T, w=None):
    return screen()._noise_f1(t, f, 1.0 / s**2 if w is None else w, period, t0, duration)


# --- the oracle, the seeds and the listing (they pass before and after the code) -------------


def test_the_oracle_imports_nothing_from_src_or_av1_rules():
    tree = ast.parse((ROOT / "tests" / "v0513_sc3_oracle.py").read_text(encoding="utf-8"))
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            names.add(node.module or "")
    assert names == {"__future__", "math", "numpy"}  # so neither refute nor av1_rules


def test_the_oracle_grid_zero_is_correction_2s_estimator():
    for name, fx in GOLDEN["fixtures"].items():
        t, f, s = golden_input(name, fx["seed"])
        w = 1.0 / s**2
        mine = oracle.noise(t, f, w, mc.P, mc.T0, mc.T)
        theirs = oc2.corrected_noise(t, f, w, mc.P, mc.T0, mc.T)
        assert "why" not in mine and theirs is not None, name
        assert mine["metrics"]["baseline_points_capped"] == 0
        assert close(mine["s2"], theirs[0], abs_tol=0.0) and close(mine["m_b"], theirs[2], 0.0)
        assert close(max(0.0, mine["metrics"]["red_r0"]), theirs[1]), name


def test_the_seeds_are_disjoint_from_every_recorded_range_and_s2():
    import av1_check  # noqa: PLC0415

    _, ranges = av1_check.catalogue()
    ranges = ranges + [[227_000_000, 227_035_299]]  # AV1's own range
    assert [225_000_000, 225_095_299] in ranges and [226_000_000, 226_002_999] in ranges
    lo, hi = seeds.RANGE
    assert all(lo <= x <= hi for x in seeds.all_seeds())
    assert [r for r in ranges if not (r[1] < lo or r[0] > hi)] == []
    assert lo <= int(CLIP["classes"]["i"]["seed"]) <= hi


def test_the_goldens_listing_names_existing_tests():
    listing = json.loads(GOLDENS_LIST.read_text(encoding="utf-8"))
    assert len(listing["tests"]) == 8
    for item in listing["tests"]:
        path, _, rest = item["id"].partition("::")
        func = rest.split("[")[0]
        assert f"def {func}(" in (ROOT / path).read_text(encoding="utf-8"), item["id"]
        assert item["reason"] and item["replacement"]


# --- test 1: identity where the rules do not act ----------------------------------------------

UNCHANGED = ("dropped", "valid", "n_odd", "n_even", "epochs_odd", "epochs_even",
             "epochs_eff_odd", "epochs_eff_even", "weight_odd", "weight_even", "s2",
             "delta_odd", "delta_even")  # fmt: skip


@pytest.mark.parametrize("name", sorted(GOLDEN["fixtures"]))
def test_1_the_fields_no_rule_touches_are_bit_identical(name):
    fx = GOLDEN["fixtures"][name]
    t, f, s = golden_input(name, fx["seed"])
    assert mc.input_sha256(t, f, s) == fx["input_sha256"]
    rec, cur = screen().f1_box(t, f, s, mc.P, mc.T0, mc.T), fx["record"]
    assert rec["state"] != "not_assessed" and cur["state"] != "not_assessed"
    for key in ("coverage", "coverage_unit", "threshold"):
        assert rec[key] == unhex(cur[key]), key
    for key in UNCHANGED:
        assert rec["metrics"][key] == unhex(cur["metrics"][key]), key


@pytest.mark.parametrize("name", sorted(GOLDEN["fixtures"]))
def test_1_the_rules_reproduce_the_current_values_where_they_do_not_act(name):
    fx = GOLDEN["fixtures"][name]
    t, f, s = golden_input(name, fx["seed"])
    rec, cur = screen().f1_box(t, f, s, mc.P, mc.T0, mc.T), fx["record"]
    m = rec["metrics"]
    assert rec["state"] != "not_assessed"
    assert max(0.0, m["red_r0"]) == unhex(fx["noise_f1"][1])
    want = oracle.noise(t, f, 1.0 / s**2, mc.P, mc.T0, mc.T)["metrics"]
    assert m["baseline_points_capped"] == 0
    assert m["baseline_weight_cap"] == want["baseline_weight_cap"]
    assert m["baseline_kish_n"] == m["baseline_kish_n_capped"]
    assert close(m["red_r0"], want["red_r0"]) and close(m["red_shift_mean"], want["red_shift_mean"])
    if m["red_shift_mean"] <= m["red_r0"]:
        assert (rec["state"], rec["reason"]) == (cur["state"], cur["reason"])
        for key in FINAL:
            assert m[key] == unhex(cur["metrics"][key]), key


# --- tests 2 to 4: the cap ---------------------------------------------------------------------


def test_2_the_cap(record_property):
    t, f, s = b6_red_input()
    rec = screen().f1_box(t, f, s, mc.P, mc.T0, mc.T)
    w = 1.0 / s**2
    base = base_mask(t)
    cap = 100.0 * float(np.median(w[base]))
    assert rec["metrics"]["baseline_points_capped"] == 1
    assert rec["metrics"]["baseline_weight_cap"] == cap
    heavy = int(np.argmax(w * base))
    w_set = w.copy()
    w_set[heavy] = cap
    a, b = src_noise(t, f, s), src_noise(t, f, s, w=w_set)
    for x, y in zip(a[:3], b[:3], strict=True):
        assert close(x, y)
    nz = oracle.noise(t, f, w, mc.P, mc.T0, mc.T)
    record_property("n_b", int(base.sum()))
    record_property(
        "first_bin_cadences",
        int(
            np.sum(
                np.floor((t[base] - t.min()) / mc.T) == np.floor((t[base].min() - t.min()) / mc.T)
            )
        ),
    )
    assert nz["n_b"] == int(base.sum())


def test_3_a_weight_at_the_cap_is_kept_and_the_next_float_is_capped():
    t, f, s = b6_red_input()
    w = 1.0 / s**2
    base = base_mask(t)
    heavy = int(np.argmax(w * base))
    cap = 100.0 * float(np.median(w[base]))
    for value, capped in ((cap, 0), (float(np.nextafter(cap, np.inf)), 1)):
        w_set = w.copy()
        w_set[heavy] = value
        assert src_noise(t, f, s, w=w_set)[3]["baseline_points_capped"] == capped


def test_3_any_heavy_weight_from_the_cap_up_leaves_the_noise_and_oe_unchanged():
    t, f, s = b6_red_input()
    w = 1.0 / s**2
    base = base_mask(t)
    heavy = int(np.argmax(w * base))
    cap = 100.0 * float(np.median(w[base]))
    outs = []
    for value in (cap, 10.0 * cap, 1.0 / (mc.SIGMA0 / 1e6) ** 2):
        w_set = w.copy()
        w_set[heavy] = value
        outs.append(src_noise(t, f, s, w=w_set)[:2])
    assert outs[0] == outs[1] == outs[2]
    oes = []
    for sigma in (mc.SIGMA0 / 100.0, mc.SIGMA0 / 1e6):
        s_set = s.copy()
        s_set[heavy] = sigma
        oes.append(screen().f1_box(t, f, s_set, mc.P, mc.T0, mc.T)["metrics"]["oe_box"])
    assert oes[0] == oes[1]


def test_4_the_median_is_numpys_and_counts_an_isolated_baseline_cadence():
    s0 = 6e-4
    # bins 0, 1: 5 points at w0; bins 2 to 4: 3 points at 3 w0; bin 5: one isolated point at 3 w0
    counts = [5, 5, 3, 3, 3, 1]
    sig = [s0, s0, s0 / math.sqrt(3), s0 / math.sqrt(3), s0 / math.sqrt(3), s0 / math.sqrt(3)]
    t, f, w, p, t0, d = all_baseline(counts, sig, 3)
    assert w.size % 2 == 0
    srt = np.sort(w)
    assert srt[w.size // 2 - 1] != srt[w.size // 2]  # the two central weights differ
    out = screen()._noise_f1(t, f, w, p, t0, d)
    assert out[3]["baseline_weight_cap"] == 100.0 * float(np.median(w))
    assert out[3]["baseline_weight_cap"] != 100.0 * float(np.median(w[:-1]))


def test_4_the_median_is_the_baselines_not_all_cadences():
    p, t0, d, s0 = 10.0, 5.0, 3.0, 6e-4
    t = np.arange(0.0, 40.0, 0.05)
    base = oracle.phase_distance(t, p, t0) > d
    s = np.where(base, s0, s0 / 2.0)
    heavy = int(np.flatnonzero(base)[3])
    s[heavy] = s0 / math.sqrt(200.0)
    rng = np.random.default_rng([seeds.SMALL, 4])
    f = 1.0 + s * rng.standard_normal(t.size)
    w = 1.0 / s**2
    rec = screen().f1_box(t, f, s, p, t0, d)
    m = rec["metrics"]
    base_cap, all_cap = 100.0 * float(np.median(w[base])), 100.0 * float(np.median(w))
    assert base_cap != all_cap
    assert m["baseline_weight_cap"] == base_cap
    assert m["baseline_points_capped"] == int(np.sum(w[base] > base_cap)) == 1
    assert int(np.sum(w[base] > all_cap)) == 0  # the all-cadence reading would cap nothing


# --- test 5: the red term ---------------------------------------------------------------------


def test_5_each_grids_intermediates_equal_the_oracles():
    t, f, s = b6_red_input()
    nz = oracle.noise(t, f, 1.0 / s**2, mc.P, mc.T0, mc.T)
    assert nz["metrics"]["baseline_points_capped"] == 1 and nz["sigma_r2"] > 0
    base = base_mask(t)
    wt, _, _ = oracle.cap((1.0 / s**2)[base])
    for j in range(4):
        got = screen()._red_grid(t[base], f[base], wt, nz["s2"], nz["t_min"], mc.T, j)
        want = nz["grids"][j]
        assert got["M"] == want["M"]
        assert np.allclose(got["mu"], want["mu"], rtol=REL, atol=0.0)
        assert np.allclose(got["W"], want["W"], rtol=REL, atol=0.0)
        for key in ("B", "mu_bar", "Q0", "C", "R"):
            assert close(got[key], want[key]), (j, key)
    assert src_noise(t, f, s)[3]["red_bins"] == nz["metrics"]["red_bins"]


# --- test 6: rule 2's shifts --------------------------------------------------------------------


def test_6_anchored_blocks_half_and_about_0_6875():
    t, f, s = block_input("anchored", seeds.TEST6_ANCHORED_U)
    m = screen().f1_box(t, f, s, mc.P, mc.T0, mc.T)["metrics"]
    assert 0.375 <= m["red_r0"] / TAU2 <= 0.625
    assert 0.5156 <= m["red_shift_mean"] / TAU2 <= 0.8594
    assert m["red_shift_mean"] > m["red_r0"]
    assert m["sigma_r"] ** 2 == pytest.approx(m["red_shift_mean"], rel=1e-12)


def test_6_aligned_blocks_whole_variance_kept_by_the_floor():
    t, f, s = block_input("aligned", seeds.TEST6_ALIGNED_U)
    m = screen().f1_box(t, f, s, mc.P, mc.T0, mc.T)["metrics"]
    assert 0.75 <= m["red_r0"] / TAU2 <= 1.25
    assert m["red_shift_mean"] < m["red_r0"]
    assert m["sigma_r"] ** 2 == pytest.approx(m["red_r0"], rel=1e-12)


def test_6_the_grid_index_negative_indices_and_a_constant_shift():
    t, f, s, p, t0, d = index_input()
    w = 1.0 / s**2
    base = oracle.phase_distance(t, p, t0) > d
    nz = oracle.noise(t, f, w, p, t0, d)
    tb, fb, wb = t[base], f[base], w[base]
    t_min = float(t.min())
    assert np.floor((tb - (t_min + d / 4)) / d).min() < 0  # grid 1 holds negative indices
    for j in range(4):
        want = oracle.grid(tb, fb, wb, nz["s2"], t_min, d, j)
        for origin in (t_min, t_min - 5.0 * d, t_min + 5.0 * d):  # every index plus a constant
            got = screen()._red_grid(tb, fb, wb, nz["s2"], origin, d, j)
            assert got["M"] == want["M"] and close(got["R"], want["R"]), (j, origin)
            assert np.allclose(got["mu"], want["mu"], rtol=REL, atol=0.0)
    m = screen().f1_box(t, f, s, p, t0, d)["metrics"]
    assert m["red_bins"] == nz["metrics"]["red_bins"]
    assert close(m["red_r0"], nz["metrics"]["red_r0"])
    assert close(m["red_shift_mean"], nz["metrics"]["red_shift_mean"])


def test_6_the_transition_to_not_assessed():
    args = transition_input()
    assert oc2.f1_corrected(*args)["state"] == "pass"
    rec = screen().f1_box(*args)
    assert (rec["state"], rec["reason"]) == ("not_assessed", NOISE_REASON)
    assert set(rec["metrics"]) == {"dropped", "valid"}
    assert rec == oracle.f1(*args)


def test_6_an_invalid_bin_index():
    args = invalid_index_input()
    t, _, _, p, t0, d = args
    assert bool((oracle.phase_distance(t, p, t0) > d)[-1])  # the far cadence is a baseline one
    assert oc2.f1_corrected(*args)["reason"] == "numerical failure: ValueError"
    rec = screen().f1_box(*args)
    assert (rec["state"], rec["reason"]) == ("not_assessed", NOISE_REASON)
    assert rec["coverage"] == 2
    assert rec["metrics"] == {"dropped": 0, "valid": int(t.size)}
    assert rec == oracle.f1(*args)


def test_6_the_origin_is_the_minimum_of_the_valid_times():
    t, f, s, p, t0, d = origin_input()
    base = oracle.phase_distance(t, p, t0) > d
    assert not base[0]  # the earliest valid cadence is not a baseline cadence
    nz = oracle.noise(t, f, 1.0 / s**2, p, t0, d)
    wt, _, _ = oracle.cap((1.0 / s**2)[base])
    other = oracle.grid(t[base], f[base], wt, nz["s2"], float(t[base].min()), d, 0)
    assert not close(other["R"], nz["metrics"]["red_r0"])
    m = screen().f1_box(t, f, s, p, t0, d)["metrics"]
    assert close(m["red_r0"], nz["metrics"]["red_r0"])
    assert close(m["red_shift_mean"], nz["metrics"]["red_shift_mean"])
    assert close(m["sigma_r"] ** 2, nz["sigma_r2"])
    assert m["red_bins"] == nz["metrics"]["red_bins"]


@pytest.mark.parametrize("cls", ["i", "ii", "iii"])
def test_6_the_clipping(cls):
    t, f, s = clip_input(cls)
    rs = [float.fromhex(x) for x in CLIP["classes"][cls]["R"]]
    mean = sum(rs) / 4
    m = screen().f1_box(t, f, s, mc.P, mc.T0, mc.T)["metrics"]
    assert close(m["red_r0"], rs[0]) and close(m["red_shift_mean"], mean)
    want = max(0.0, max(rs[0], mean))
    assert close(m["sigma_r"] ** 2, want)
    if cls == "ii":
        clipped_mean = sum(max(0.0, r) for r in rs) / 4
        assert not close(clipped_mean, want)  # a mean of clipped R_j fails this fixture


def final_fixtures():
    yield "B6-ar1", (*b6_red_input(), mc.P, mc.T0, mc.T)
    yield "anchored", (*block_input("anchored", seeds.TEST6_ANCHORED_U), mc.P, mc.T0, mc.T)
    yield "aligned", (*block_input("aligned", seeds.TEST6_ALIGNED_U), mc.P, mc.T0, mc.T)
    yield "transition", transition_input()
    yield "invalid-index", invalid_index_input()
    yield "index", index_input()
    yield "origin", origin_input()
    for cls in ("i", "ii", "iii"):
        yield f"clip-{cls}", (*clip_input(cls), mc.P, mc.T0, mc.T)


def test_6_the_final_values_equal_the_oracles():
    for name, args in final_fixtures():
        got, want = screen().f1_box(*args), oracle.f1(*args)
        assert got["state"] == want["state"], name
        if want["state"] == "not_assessed":
            assert not set(FINAL) & set(got["metrics"]), name
            continue
        for key in FINAL:
            tol = ABS_OE if key == "oe_box" else math.sqrt(ABS_VAR)
            assert math.isclose(got["metrics"][key], want["metrics"][key], rel_tol=REL,
                                abs_tol=tol), (name, key)  # fmt: skip
        assert got["metrics"]["red_bins"] == want["metrics"]["red_bins"], name


# --- tests 7 and 8 ---------------------------------------------------------------------------


@pytest.mark.parametrize("name", ["T2-white", "T6-white"])
def test_7_in_transit_untouched(name):
    fx = GOLDEN["fixtures"][name]
    t, f, s = golden_input(name, fx["seed"])
    m, cur = screen().f1_box(t, f, s, mc.P, mc.T0, mc.T)["metrics"], fx["record"]["metrics"]
    assert m["baseline_points_capped"] == 0
    for key in ("weight_odd", "weight_even", "epochs_eff_odd", "epochs_eff_even",
                "delta_odd", "delta_even"):  # fmt: skip
        assert m[key] == unhex(cur[key]), key


def kish(w):
    return float(np.sum(w)) ** 2 / float(np.sum(w * w))


def test_8_kish():
    fx = GOLDEN["fixtures"]["U-white"]
    t, f, s = golden_input("U-white", fx["seed"])
    m = screen().f1_box(t, f, s, mc.P, mc.T0, mc.T)["metrics"]
    wb = (1.0 / s**2)[base_mask(t)]
    assert close(m["baseline_kish_n"], kish(wb), 0.0)
    assert m["baseline_kish_n_capped"] == m["baseline_kish_n"]
    assert close(m["baseline_kish_n"], float(wb.size), 0.0)
    # unequal weights and a capped cadence: the two values differ, each from its own weights
    t, f, s = b6_red_input()
    m = screen().f1_box(t, f, s, mc.P, mc.T0, mc.T)["metrics"]
    wb = (1.0 / s**2)[base_mask(t)]
    wt, _, _ = oracle.cap(wb)
    assert close(m["baseline_kish_n"], kish(wb), 0.0)
    assert close(m["baseline_kish_n_capped"], kish(wt), 0.0)
    assert not close(m["baseline_kish_n"], m["baseline_kish_n_capped"], 0.0)


# --- test 9: the guards (they pass before and after the code) ----------------------------------


def guard_inputs():
    fx = GOLDEN["fixtures"]["U-white"]
    t, f, s = golden_input("U-white", fx["seed"])
    s_bad = s.copy()
    s_bad[0] = 1e-13
    yield "invalid_uncertainty", (t, f, s_bad, mc.P, mc.T0, mc.T)
    yield "fewer than 10 baseline points", few_baseline_input()
    yield "s2 = 0", clustered_input(4, "flat")
    yield "non-finite arithmetic", clustered_input(4, "huge")


@pytest.mark.parametrize("case", ["invalid_uncertainty", "fewer than 10 baseline points",
                                  "s2 = 0", "non-finite arithmetic"])  # fmt: skip
def test_9_the_guards_keep_their_reasons_and_carry_no_new_metric(case):
    args = dict(guard_inputs())[case]
    rec, ref = screen().f1_box(*args), oc2.f1_corrected(*args)
    assert rec["state"] == ref["state"] == "not_assessed"
    assert rec["reason"] == ref["reason"]
    assert rec["reason"] == ("invalid_uncertainty" if case == "invalid_uncertainty"
                             else NOISE_REASON)  # fmt: skip
    if case != "invalid_uncertainty":  # the guard is the noise's, after 20 valid points, and
        assert int(np.asarray(args[0]).size) >= 20  # no grid's bin guard could give the reason
        assert grids_hold_three_bins(*[args[i] for i in (0, 3, 4, 5)])
    assert set(rec["metrics"]) <= {"dropped", "valid"}


# --- test 10: the callers ----------------------------------------------------------------------


def test_10_noise_f1_has_one_caller_and_noise_is_unchanged():
    src = Path(inspect.getsourcefile(screen()))
    tree = ast.parse(src.read_text(encoding="utf-8"))
    callers = []
    for fn in ast.walk(tree):
        if isinstance(fn, ast.FunctionDef):
            for node in ast.walk(fn):
                if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                        and node.func.id == "_noise_f1"):  # fmt: skip
                    callers.append(fn.name)
    assert callers == ["_f1_box"]
    text = inspect.getsource(screen()._noise)
    assert hashlib.sha256(text.encode()).hexdigest() == GOLDEN["noise_source_sha256"]
