"""Part S of step 3 (#224): the AR(1) generator, the contrast variances against the dense
covariance, the anchored blocks, the seed ranges and the pairing. Synthetic, offline.
Exploratory, method_status: not_validated."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "docs" / "validation" / "v0.5.13" / "tools" / "s3_synth.py"
_spec = importlib.util.spec_from_file_location("s3_synth", TOOL)
ss = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ss)


def test_ar1_is_stationary_with_gaps():
    t = np.concatenate([np.arange(0, 20, 2 / 1440), np.arange(25, 45, 2 / 1440)])
    x = ss.ar1(t, 1e-3, 0.25, np.random.default_rng(1))
    assert abs(np.std(x) - 1e-3) < 1.5e-4
    lag = np.corrcoef(x[:-1], x[1:])[0, 1]
    assert abs(lag - np.exp(-(2 / 1440) / 0.25)) < 0.01


def test_contrast_variances_match_dense():
    rng = np.random.default_rng(2)
    t = np.sort(rng.uniform(0, 3, 60))
    d = rng.normal(size=60)
    rms, tau = 7e-4, 0.3
    cov = rms**2 * np.exp(-np.abs(t[:, None] - t[None, :]) / tau)
    assert np.isclose(ss.ar1_contrast_var(t, d, rms, tau), d @ cov @ d, rtol=1e-10)
    labels = rng.integers(0, 7, 60)
    same = (labels[:, None] == labels[None, :]).astype(float) * rms**2
    assert np.isclose(ss.block_contrast_var(labels, d, rms), d @ same @ d, rtol=1e-10)


def test_anchored_blocks():
    t = np.array([0.0, 0.01, 0.06, 0.07, 0.17, 0.2])
    lab = ss.anchored_blocks(t)
    # anchor at T/2 = 0.0520833 d; blocks of width T = 0.1041667 d
    # keys -1 (before the anchor), 0 from 0.0521, 1 from 0.1563
    assert [int(x) for x in lab] == [0, 0, 1, 1, 2, 2]


def test_seeds_disjoint_and_paired():
    seen = set()
    for c in range(len(ss.CELLS)):
        r = dict(ss.roles(c))
        assert r["white"] == r["red"]
        null, pairs = set(r["null"]), set(r["white"])
        assert len(null) == ss.N_NULL and len(pairs) == ss.N_PAIRS
        assert not (null & pairs) and not (seen & (null | pairs))
        seen |= null | pairs
    assert min(seen) > 20_300_000 and max(seen) < 224_100_000
    assert len(ss.CELLS) == 10


def test_prior_seed_ranges_nested(tmp_path, monkeypatch):
    rec = tmp_path / "r.json"
    rec.write_text(
        '{"seeds": {"null": [500001, 501000], "sensitivity": [600001, 600300]},'
        ' "m2_seeds": [100001, 103000], "other": [1, 2]}',
        encoding="utf-8",
    )
    monkeypatch.setattr(ss, "ROOT", tmp_path)
    monkeypatch.setattr(ss, "PRIOR", ["r.json"])
    _, ranges = ss.prior_values()
    assert sorted(ranges) == [[100001, 103000], [500001, 501000], [600001, 600300]]


def test_case_arms_share_background():
    g = ss.mc.geometry()
    cell = ss.CELLS[0]
    labels = ss.labels_for(g, cell["kind"])
    depths = {"white": 1e-4, "red": 3e-4}
    seed = ss.pair_seed(0, 0)
    _, fw, sw = ss.case(g, cell, labels, depths, "white", seed)
    _, fr, sr = ss.case(g, cell, labels, depths, "red", seed)
    k = np.floor((g["t"] - ss.mc.T0) / ss.mc.P + 0.5)
    odd_in = g["intr"] & (np.mod(k, 2) == 1)
    assert np.array_equal(sw, sr)
    assert np.allclose(fw[~odd_in], fr[~odd_in])
    assert np.allclose((fw - fr)[odd_in], 2e-4)
