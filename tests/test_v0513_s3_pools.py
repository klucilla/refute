"""The pool rules of step 3 (#224; AO1 to AO5, #218): the masks, the incomplete-ephemeris skip
and the screening order. Synthetic values only; no network, no Drive. Exploratory,
method_status: not_validated."""

from __future__ import annotations

import hashlib
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "docs" / "validation" / "v0.5.13" / "tools" / "s3_pools.py"
_spec = importlib.util.spec_from_file_location("s3_pools", TOOL)
sp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sp)


def test_dev_t_mask_complete_and_incomplete():
    row = {
        "TOI": "101.01",
        "Period (days)": "2.5",
        "Epoch (BJD)": "2458326.0",
        "Duration (hours)": "3",
    }
    masks, why = sp.dev_t_mask([row])
    assert why == ""
    assert masks[0]["epoch_btjd"] == 1326.0
    assert masks[0]["half_width_days"] == 0.125
    for bad in ("", "0", "nan", "-1"):
        masks, why = sp.dev_t_mask([row, dict(row, **{"Period (days)": bad})])
        assert masks is None and "incomplete" in why
    masks, why = sp.dev_t_mask([])
    assert masks is None and why == "no TOI row in the mask snapshot"


def test_dev_h_mask_ao5():
    masks, why = sp.dev_h_mask({"period": 10.0, "t0": 1447.1, "duration": 0.15})
    assert why == "" and masks[0]["half_width_days"] == 0.15
    for missing in ("period", "t0", "duration"):
        cand = {"period": 10.0, "t0": 1447.1, "duration": 0.15}
        del cand[missing]
        masks, why = sp.dev_h_mask(cand)
        assert masks is None and "incomplete" in why


def test_strict_tic_field_and_positions(tmp_path, monkeypatch):
    monkeypatch.setattr(sp, "ROOT", tmp_path)
    (tmp_path / "toi.csv").write_text(
        "TIC ID,TOI,RA,Dec\n123,1.01,00:00:00,+00:00:00\nTIC 45,2.01,1:00:00,-10:30:00\n"
        ",3.01,02:00:00,+05:00:00\n12a,4.01,,\n",
        encoding="utf-8",
    )
    tics, bad = sp.read_catalogue("toi.csv")
    assert tics == {123, 45}
    assert bad[0]["position"] == [30.0, 5.0]
    assert bad[1]["field"] == "12a" and bad[1]["position"] is None
    assert sp.angle("-10:30:00", hours=False) == -10.5
    assert abs(sp.separation_arcsec(10, 0, 10, 1 / 60) - 60.0) < 1e-6


def test_mask_covers_every_phase():
    assert sp.covers_every_phase([{"half_width_days": 0.2, "period_days": 0.4}])
    assert not sp.covers_every_phase([{"half_width_days": 0.1, "period_days": 0.4}])
    assert not sp.covers_every_phase(None)


def test_order_key():
    key, tic = sp.order_key(123)
    assert tic == 123
    assert key == hashlib.sha256(b"v0513-f1-real-20261126/123").hexdigest()
