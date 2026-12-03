"""v0.5.19 (#218, #224, block DD): the port of F1 correction 5 into ``screen_d5`` (``f1_c5``)
against its oracle (``docs/validation/v0.5.18/tools/f1c5.py``, frozen at 341eec55), on synthetic
arrays only (no network, no light curve, no binding stream).

Equivalence is record-value equivalence under the frozen runtime bindings (the default
``DetrendParams``, ``F1_THRESHOLD`` and ``F1_UNIT`` as committed): the port is a
statement-for-statement copy, so on the same input both return the same record, float for float,
with one mapped difference: the oracle's self-check reasons start
"oracle self-check:" where the port's start "self-check:". The public parameters are the oracle's,
by name and order. Departures that change no record value (Codex round 1, item 1): the oracle's
``parts`` argument, its ``trend_at`` and ``contrast_fixed_fit`` are test aids and are not ported;
the port returns a fresh copy of ``LABELS`` where the oracle returns its shared list; private
helpers are renamed ``_c5_*``; the port imports ``detrend``, ``params`` and ``types`` inside its
helpers where the oracle imports them at load time; the port reads ``F1_THRESHOLD`` and ``F1_UNIT``
live from its module where the oracle binds them at import (a test that patches a constant patches
both); ``_c5_cadence_grid`` reads ``DetrendParams().segment_gap_days`` at call time where the
oracle binds its ``SEGMENT_GAP_DAYS`` at import.

This file travels with the uncommitted ``src/`` patch (charter section 6.2): nothing committed
imports ``f1_c5`` before the maintainer approves the first commit in ``src/``."""

from __future__ import annotations

import hashlib
import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "docs" / "validation" / "v0.5.18" / "tools"
sys.path.insert(0, str(TOOLS))

import f1c5 as c5  # noqa: E402

from refute.packs.tess import screen_d5 as port  # noqa: E402
from refute.packs.tess.params import DetrendParams  # noqa: E402
from refute.packs.tess.synthetic import sector_times  # noqa: E402

BOX = 2.5 / 24.0
SIGMA0 = 600e-6
SPEC = ROOT / "docs" / "plans" / "v0.5.18-f1-correction-5.md"
ORACLE = TOOLS / "f1c5.py"


def sector() -> np.ndarray:
    return sector_times(2000.0, 2.0, 13.2)


def toy_curve(t: np.ndarray, seed: int = 7, variability: float = 2e-3, red: float = 4e-3):
    """Slow variability plus white and smoothed noise (a unit-test seed, not a binding stream)."""
    rng = np.random.default_rng(seed)
    white = SIGMA0 * rng.standard_normal(t.size)
    smooth = np.convolve(rng.standard_normal(t.size), np.ones(60) / 60.0, mode="same") * red
    flux = 1.0 + variability * np.sin(2.0 * np.pi * (t - 2000.0) / 3.1) + white + smooth
    return flux, np.full(t.size, SIGMA0)


def with_parity(t, flux, period, t0, depth, extra):
    """A box of ``depth`` at every epoch and ``extra`` more at the odd ones (multiplicative)."""
    k = np.floor((t - t0) / period + 0.5)
    inside = np.abs(t - (t0 + k * period)) <= BOX / 2.0
    d = np.where(inside, depth + np.where(np.mod(k, 2) == 1, extra, 0.0), 0.0)
    return flux * (1.0 - d)


def mapped(reason: str) -> str:
    prefix = "oracle self-check:"
    return "self-check:" + reason[len(prefix) :] if reason.startswith(prefix) else reason


def same(a, b, path: str = "record") -> None:
    """Exact equality, recursively; NaN equals NaN; the oracle's self-check prefix is mapped."""
    if isinstance(a, dict):
        assert isinstance(b, dict) and list(a) == list(b), f"{path}: keys {list(a)} != {list(b)}"
        for key in a:
            same(a[key], b[key], f"{path}.{key}")
    elif isinstance(a, list | tuple):
        assert type(a) is type(b) and len(a) == len(b), f"{path}: {a!r} != {b!r}"
        for i, (x, y) in enumerate(zip(a, b, strict=True)):
            same(x, y, f"{path}[{i}]")
    elif isinstance(a, np.ndarray):
        assert isinstance(b, np.ndarray) and np.array_equal(a, b, equal_nan=True), path
    elif isinstance(a, str):
        assert isinstance(b, str) and mapped(a) == b, f"{path}: {a!r} != {b!r}"
    elif isinstance(a, float) and math.isnan(a):
        assert isinstance(b, float) and math.isnan(b), f"{path}: {a!r} != {b!r}"
    else:
        assert type(a) is type(b) and a == b, f"{path}: {a!r} != {b!r}"


def both(t, flux, err, period, t0, mode, duration=BOX, sector_id=1):
    want = c5.f1c5(t, flux, err, period, t0, duration, mode=mode, sector=sector_id)
    got = port.f1_c5(t, flux, err, period, t0, duration, mode=mode, sector=sector_id)
    same(want, got)
    return got


# --- the frozen inputs and constants ------------------------------------------------------------


def test_the_cited_hashes_are_the_frozen_files():
    assert hashlib.sha256(SPEC.read_bytes()).hexdigest() == port.CORRECTION_5_SHA256
    assert hashlib.sha256(ORACLE.read_bytes()).hexdigest() == port.CORRECTION_5_ORACLE_SHA256


def test_constants_are_the_oracles():
    assert port.C5_MODES == c5.MODES
    assert port.C5_MAP_TOLERANCE == c5.MAP_TOLERANCE
    assert port.C5_MIN_PAIRS == c5.MIN_PAIRS
    assert port.C5_REPRO_RTOL == c5.REPRO_RTOL
    assert port.C5_PINV_RTOL == c5.PINV_RTOL
    assert port.C5_PINV_ATOL == c5.PINV_ATOL
    assert port.F1_THRESHOLD == c5.THRESHOLD and port.F1_UNIT == c5.UNIT
    assert port.LABELS == c5.LABELS
    assert DetrendParams().segment_gap_days == c5.SEGMENT_GAP_DAYS


def test_f1_box_is_untouched_and_the_oracles():
    """The oracle calls ``screen_d5.f1_box``: the port adds a function and changes none."""
    assert c5.f1 is port


# --- the record, case by case -------------------------------------------------------------------

CASES = [
    # (name, period, t0, seed, variability, red, depth, extra)
    ("white-quiet", 2.3, 2000.7, 3, 0.0, 0.0, 0.0, 0.0),
    ("white-depth", 2.3, 2000.7, 5, 0.0, 0.0, 2e-3, 0.0),
    ("red", 2.3, 2000.7, 7, 2e-3, 4e-3, 0.0, 0.0),
    ("red-depth", 1.37, 2000.9, 11, 2e-3, 4e-3, 2e-3, 0.0),
    ("parity-white", 2.3, 2000.7, 13, 0.0, 0.0, 2e-3, 3e-3),
    ("parity-red", 1.37, 2000.9, 17, 2e-3, 4e-3, 2e-3, 3e-3),
    ("binding-p1", 1.0, 2000.3, 19, 1e-3, 2e-3, 1e-3, 0.0),
    ("binding-p6", 6.0, 2001.1, 23, 1e-3, 2e-3, 1e-3, 0.0),
    ("binding-p6-parity", 6.0, 2001.1, 29, 1e-3, 2e-3, 1e-3, 4e-3),
    ("blue", 2.3, 2000.7, 31, 0.0, 0.0, 1e-3, 0.0),
    ("blue-p1", 1.0, 2000.3, 37, 0.0, 0.0, 1e-3, 0.0),
]


def _case(name, period, t0, seed, variability, red, depth, extra):
    t = sector()
    flux, err = toy_curve(t, seed=seed, variability=variability, red=red)
    if name.startswith("blue"):
        # differenced white noise: little power at the box's low frequencies, so V_white wins
        e = SIGMA0 * np.random.default_rng(seed).standard_normal(t.size + 1)
        flux = 1.0 + (e[1:] - e[:-1]) / math.sqrt(2.0)
    return t, with_parity(t, flux, period, t0, depth, extra), err


@pytest.mark.parametrize("mode", ["none", "am2"])
@pytest.mark.parametrize("case", CASES, ids=[c[0] for c in CASES])
def test_the_port_returns_the_oracles_record(case, mode):
    t, flux, err = _case(*case)
    got = both(t, flux, err, case[1], case[2], mode)
    assert got["state"] in ("pass", "fail"), got["reason"]


@pytest.mark.parametrize("mode", ["none", "am2"])
def test_the_cases_reach_pass_fail_and_both_floors(mode):
    """The case list exercises both decisions and both branches of V = max(V_white, V_cov)."""
    states, floors = set(), set()
    for case in CASES:
        t, flux, err = _case(*case)
        r = port.f1_c5(t, flux, err, case[1], case[2], BOX, mode=mode)
        states.add(r["state"])
        floors.add(r["metrics"]["floor_used"])
    assert states == {"pass", "fail"}
    assert floors == {True, False}


@pytest.mark.parametrize("mode", ["none", "am2"])
def test_a_sector_argument_and_a_wider_box_are_passed_through(mode):
    t = sector()
    flux, err = toy_curve(t, seed=31)
    both(t, flux, err, 2.3, 2000.7, mode, duration=1.5 * BOX, sector_id=27)


def test_decide_is_the_oracles():
    for contrast, variance, k in ((3e-4, 1e-8, 1.0), (-3.1e-4, 1e-8, 1.0), (2e-4, 1e-9, 2.5)):
        assert port.f1_c5_decide(contrast, variance, k) == c5.decide(contrast, variance, k)


# --- the not_assessed paths ---------------------------------------------------------------------


@pytest.mark.parametrize("mode", ["none", "am2"])
def test_f1_not_assessed_propagates(mode):
    t = sector()[:15]
    got = both(t, np.ones(t.size), np.full(t.size, SIGMA0), 2.3, 2000.7, mode)
    assert got["state"] == "not_assessed" and got["reason"].startswith("F1: ")


@pytest.mark.parametrize("mode", ["none", "am2"])
def test_off_grid_cadence(mode):
    t = sector().copy()
    flux, err = toy_curve(t, seed=17, variability=0.0)
    t[5000] += 0.4 * 2.0 / 1440.0
    got = both(t, flux, err, 2.3, 2000.7, mode)
    assert got["state"] == "not_assessed" and got["reason"].startswith("cadence map")


@pytest.mark.parametrize("mode", ["none", "am2"])
def test_too_few_pairs(monkeypatch, mode):
    t = sector()
    flux, err = toy_curve(t, seed=19, variability=0.0)
    monkeypatch.setattr(c5, "MIN_PAIRS", 10**9)
    monkeypatch.setattr(port, "C5_MIN_PAIRS", 10**9)
    got = both(t, flux, err, 2.3, 2000.7, mode)
    assert got["state"] == "not_assessed" and got["reason"].startswith("Sigma_hat: fewer than")


def test_detrend_fallback_at_an_in_transit_cadence():
    t = sector()
    period, t0 = 2.3, 2000.7
    k_last = math.floor((t[-1] - t0) / period) + 3
    extra = t0 + k_last * period + (np.arange(40) - 20) * (2.0 / 1440.0)
    tt = np.concatenate([t, extra])
    flux, err = toy_curve(tt, seed=23)
    got = both(tt, flux, err, period, t0, "am2")
    assert got["reason"] == "detrend fallback at an in-transit cadence"


def test_out_of_window_fallback_cadences():
    t = sector()
    period, t0 = 2.3, 2000.7
    k_last = math.floor((t[-1] - t0) / period) + 3
    extra = t0 + (k_last + 0.5) * period + (np.arange(20) - 10) * (2.0 / 1440.0)
    tt = np.concatenate([t, extra])
    flux, err = toy_curve(tt, seed=29)
    got = both(tt, flux, err, period, t0, "am2")
    assert got["state"] in ("pass", "fail"), got["reason"]


def test_an_influence_cadence_outside_the_cadence_map(monkeypatch):
    t = sector()
    flux, err = toy_curve(t, seed=41)
    period, t0 = 2.3, 2000.7
    k = np.floor((t - t0) / period + 0.5)
    i = int(np.argmin(np.abs(t - (t0 + k * period) - 1.3 * BOX)))

    def unmapping(real):
        def unmapped(tt, valid):
            seg_of, grid, lengths = real(tt, valid)
            seg_of, grid = seg_of.copy(), grid.copy()
            seg_of[i], grid[i] = -1, -1
            return seg_of, grid, lengths

        return unmapped

    monkeypatch.setattr(c5, "cadence_grid", unmapping(c5.cadence_grid))
    monkeypatch.setattr(port, "_c5_cadence_grid", unmapping(port._c5_cadence_grid))
    got = both(t, flux, err, period, t0, "am2")
    assert got["reason"] == "an influence cadence outside the cadence map"


@pytest.mark.parametrize("mode", ["none", "am2"])
def test_a_self_check_failure_maps_its_prefix(monkeypatch, mode):
    """F1's record tampered by one weight: both refuse, with the mapped self-check reason."""
    real = port.f1_box

    def off(*args):
        res = real(*args)
        if res["state"] != "not_assessed":
            res = {
                **res,
                "metrics": {**res["metrics"], "weight_odd": res["metrics"]["weight_odd"] * 2},
            }
        return res

    monkeypatch.setattr(port, "f1_box", off)
    t = sector()
    flux, err = toy_curve(t, seed=43)
    got = both(t, flux, err, 2.3, 2000.7, mode)
    assert got["reason"] == "self-check: F1's contrast or weights are not reproduced"


@pytest.mark.parametrize("mode", ["none", "am2"])
def test_bad_inputs(mode):
    t = sector()
    flux, err = toy_curve(t, seed=31)
    for args in (
        (t, flux[:-1], err, 2.3, 2000.7),
        (t.reshape(-1, 1), flux.reshape(-1, 1), err.reshape(-1, 1), 2.3, 2000.7),
        (t, flux, err, "x", 2000.7),
    ):
        same(
            c5.f1c5(*args, BOX, mode=mode),
            port.f1_c5(*args, BOX, mode=mode),
        )


def test_nan_cadences_are_scored_alike():
    t = sector()
    flux, err = toy_curve(t, seed=47)
    flux[100:160] = np.nan
    err[7000] = 0.0
    for mode in ("none", "am2"):
        both(t, flux, err, 2.3, 2000.7, mode)


def test_bad_mode_is_refused_by_both():
    with pytest.raises(ValueError):
        c5.f1c5(np.zeros(3), np.zeros(3), np.ones(3), 1.0, 0.0, 0.1, mode="dt")
    with pytest.raises(ValueError):
        port.f1_c5(np.zeros(3), np.zeros(3), np.ones(3), 1.0, 0.0, 0.1, mode="dt")


def test_the_keyword_call_is_the_oracles():
    """The oracle's parameter names are the port's (``t``, not ``time``)."""
    t = sector()
    flux, err = toy_curve(t, seed=67)
    kw = {"t": t, "flux": flux, "flux_err": err, "period": 2.3, "t0": 2000.7, "duration": BOX,
          "mode": "am2", "sector": 3}  # fmt: skip
    same(c5.f1c5(**kw), port.f1_c5(**kw))


# --- more not_assessed paths, reached naturally (Codex round 1, item 3) -------------------------

STEP = 2.0 / 1440.0
P0, T00 = 2.3, 2000.7


def _beyond():
    """A sector, the first epoch number past its end plus two, and a time half a period after it:
    cadences placed there are outside every transit window."""
    t = sector()
    k_last = math.floor((t[-1] - T00) / P0) + 3
    return t, k_last, T00 + (k_last + 0.5) * P0


def test_gamma_zero_not_positive_on_a_flat_level_per_segment():
    t = sector()
    flux = np.where(np.arange(t.size) < np.searchsorted(t, 2013.7), 1.0, 1.5)
    got = both(t, flux, np.full(t.size, SIGMA0), P0, T00, "none")
    assert got["reason"] == "Sigma_hat: gamma(0) not positive or a lag not finite"


def test_a_numerical_failure_is_caught_alike():
    t = sector()
    flux, err = toy_curve(t, seed=7)
    got = both(t, flux, err, P0, T00, "am2", sector_id="x")
    assert got["reason"] == "numerical failure: ValueError"


def test_an_isolated_singleton_and_an_isolated_duplicate_pair():
    t, _k, far = _beyond()
    tt = np.concatenate([t, [far]])
    flux, err = toy_curve(tt, seed=7)
    got = both(tt, flux, err, P0, T00, "none")
    assert got["reason"] == "cadence map: a segment with fewer than 2 cadences"
    tt = np.concatenate([t, [far, far]])
    flux, err = toy_curve(tt, seed=7)
    got = both(tt, flux, err, P0, T00, "none")
    assert got["reason"] == "cadence map: the step is not positive"


def test_a_rank_deficient_knot_fit_at_an_in_transit_cadence():
    t, k_last, _far = _beyond()
    c = T00 + k_last * P0
    inbox = c + (np.arange(3) - 1) * STEP
    dup = np.concatenate([np.full(20, c - 0.2), np.full(20, c + 0.2)])
    tt = np.concatenate([t, inbox, dup])
    order = np.argsort(tt, kind="stable")
    flux, err = toy_curve(tt, seed=7)
    got = both(tt[order], flux[order], err[order], P0, T00, "am2")
    assert got["reason"] == "rank-deficient knot fit at an in-transit cadence"


def test_a_rank_deficient_knot_fit_at_a_sample_cadence():
    t, _k, far = _beyond()
    tt = np.concatenate([t, far + np.arange(32) * 1e-10])
    flux, err = toy_curve(tt, seed=7)
    got = both(tt, flux, err, P0, T00, "am2")
    assert got["reason"] == "rank-deficient knot fit at a sample cadence"


@pytest.mark.parametrize(("n", "pairs"), [(509, 99), (510, 100)])
def test_the_real_100_pair_limit_on_a_short_regular_curve(n, pairs):
    """509 cadences leave 99 pairs at the sparsest lag (refused), 510 leave 100 (assessed): the
    limit itself, not a curve with no pair at all (Codex round 2, item 3)."""
    ts = 2000.0 + np.arange(n) * STEP
    flux, err = toy_curve(ts, seed=7, variability=0.0, red=0.0)
    got = both(ts, flux, err, 0.4, 2000.05, "none")
    if pairs < port.C5_MIN_PAIRS:
        assert got["reason"] == "Sigma_hat: fewer than 100 pairs at a lag"
    else:
        assert got["state"] in ("pass", "fail"), got["reason"]


# --- the two fit-state self-checks, by fault injection ------------------------------------------


def _inject(monkeypatch, how):
    """Perturb the fit state the same way in the oracle and in the port."""
    for module, name in ((c5, "fit_state"), (port, "_c5_fit_state")):
        real = getattr(module, name)

        def wrapped(*args, real=real, **kwargs):
            return how(real(*args, **kwargs))

        monkeypatch.setattr(module, name, wrapped)


def test_the_trend_self_check(monkeypatch):
    _inject(monkeypatch, lambda s: {**s, "trend": s["trend"] * (1.0 + 1e-6)})
    t = sector()
    flux, err = toy_curve(t, seed=61)
    got = both(t, flux, err, P0, T00, "am2")
    assert got["reason"] == "self-check: the fit state does not reproduce the trend"


def test_the_pseudo_inverse_self_check(monkeypatch):
    def bend(s):
        return {**s, "knots": [{**k, "pinv": k["pinv"] * (1.0 + 1e-6)} for k in s["knots"]]}

    _inject(monkeypatch, bend)
    t = sector()
    flux, err = toy_curve(t, seed=61)
    got = both(t, flux, err, P0, T00, "am2")
    assert got["reason"] == "self-check: a pseudo-inverse does not reproduce its fit"


# --- the helpers, one by one --------------------------------------------------------------------


def test_fit_state_and_trend_are_the_oracles():
    t = sector()
    flux, err = toy_curve(t, seed=53)
    period, t0 = 2.3, 2000.7
    same(c5.am2_mask(t, period, t0, BOX), port._c5_am2_mask(t, period, t0, BOX))
    want = c5.am2_trend(t, flux, err, period, t0, BOX)
    got = port._c5_am2_trend(t, flux, err, period, t0, BOX)
    same(want[0], got[0])
    same(want[1], got[1])
    same(want[2], got[2])


def test_cadence_grid_and_sigma_hat_are_the_oracles():
    t = sector()
    flux, _err = toy_curve(t, seed=59)
    valid = np.ones(t.size, dtype=bool)
    valid[200:260] = False
    want = c5.cadence_grid(t, valid)
    got = port._c5_cadence_grid(t, valid)
    for a, b in zip(want, got, strict=True):
        same(a, b)
    seg_of, grid, lengths = got
    x = flux - 1.0
    sample = valid.copy()
    same(c5.gamma_hat(x, sample, seg_of, grid, lengths, 40),
         port._c5_gamma_hat(x, sample, seg_of, grid, lengths, 40))  # fmt: skip
    size = c5.circulant_size(lengths, 40)
    assert port._c5_circulant_size(lengths, 40) == size
    gamma, _pairs = c5.gamma_hat(x, sample, seg_of, grid, lengths, 40)
    lam = c5.spectrum(gamma, size)
    same(lam, port._c5_spectrum(gamma, size))
    h = np.zeros(t.size)
    h[1000:1100] = 1.0 / 100.0
    h[3000:3100] = -1.0 / 100.0
    assert c5.quadratic_form(h, seg_of, grid, lengths, lam) == port._c5_quadratic_form(
        h, seg_of, grid, lengths, lam
    )
