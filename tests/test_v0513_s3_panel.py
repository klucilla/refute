"""Part R's panel tools of step 3 (#224, block BG3): the seeds, the geometry draws, the sizing,
the arms, the injection, the detrending at every cadence, one case, the decision and the
single-use checks. Synthetic curves and fake fixtures only: no light curve is read, no network,
no manifest R and no screening record. Exploratory, method_status: not_validated."""

from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "docs" / "validation" / "v0.5.13" / "tools"
sys.path.insert(0, str(TOOLS))
_spec = importlib.util.spec_from_file_location("s3_panel", TOOLS / "s3_panel.py")
sp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sp)

CAD = 2.0 / 1440.0


def synthetic_sector(seed: int = 5, sigma: float = 1e-3, red: float = 0.0):
    """A 27-day 2-minute curve with a mid-sector gap, white noise (and optional slow variation)."""
    t = np.arange(0.0, 27.0, CAD)
    t = t[(t < 13.0) | (t > 14.0)] + 2000.0
    rng = np.random.default_rng(seed)
    s = np.full(t.size, sigma)
    f = 1.0 + sigma * rng.standard_normal(t.size) + red * np.sin(2 * np.pi * t / 0.9)
    return t, f, s


def test_seeds_and_bands():
    base = sp.base_seed("a" * 40)
    assert base == sp.base_seed("a" * 40) and len(base) == 64
    seeds = {sp.slot_seed(base, 123, slot) for slot in range(sp.SLOTS)}
    seeds.add(sp.slot_seed(base, 123, "stress"))
    assert len(seeds) == sp.SLOTS + 1  # every slot and the stress case have their own seed
    assert sp.slot_seed(base, 123, 0) != sp.slot_seed(base, 124, 0)
    counts = [sum(1 for s in range(sp.SLOTS) if sp.band_of(s)[0] == b) for b in range(3)]
    assert counts == [17, 17, 16]
    assert [sp.band_of(s)[3] for s in (0, 17, 34)] == [12.5, 22.5, 45.0]
    with pytest.raises(ValueError):
        sp.band_of(50)


def test_draw_geometry_rule_and_exhaustion():
    t, _, _ = synthetic_sector()
    g = sp.draw_geometry(t, 42)
    assert not g["exhausted"] and 1.0 <= g["period_days"] <= 6.0
    assert t[0] <= g["t0_btjd"] < t[0] + g["period_days"]
    assert g["good_epochs_odd"] >= 2 and g["good_epochs_even"] >= 2
    assert g == sp.draw_geometry(t, 42)  # deterministic
    short = t[t < t[0] + 1.5]  # too short for two epochs per parity
    assert sp.draw_geometry(short, 42) == {"draws": 128, "exhausted": True}


def test_reference_terms_white_and_red():
    t, f, s = synthetic_sector()
    g = sp.draw_geometry(t, 7)
    ref = sp.reference_terms(t, f, s, g["period_days"], g["t0_btjd"])
    w_in = ref["w_odd"] + ref["w_even"]
    assert ref["red_bins"] >= 10
    # white noise: the red term is small against the box-mean variance
    assert ref["sigma_r2"] < 0.5 * (1e-3**2) / (sp.BOX_DAYS / CAD)
    assert ref["se_common"] >= math.sqrt(1.0 / w_in)
    t2, f2, s2 = synthetic_sector(red=2e-3)
    ref2 = sp.reference_terms(t2, f2, s2, g["period_days"], g["t0_btjd"])
    assert ref2["sigma_r2"] > 10 * max(ref["sigma_r2"], 1e-12)
    assert ref2["se_common"] > ref["se_common"]


def test_slot_depths_arms_and_validity():
    ref = {"w_odd": 4e8, "w_even": 4e8, "sigma_r2": 1e-8, "n_eff": 8.0, "n_eff_odd": 4.0,
           "n_eff_even": 4.0, "se_common": 1e-4, "red_bins": 100}  # fmt: skip
    d = sp.slot_depths(ref, 22.5, "odd")
    assert d["evaluable"] and math.isclose(d["mean_depth"], 22.5e-4)
    a = d["arms"]
    assert a["null"]["odd"] == a["null"]["even"] == d["mean_depth"]
    alt = a["alternating"]
    assert math.isclose(alt["even"] / alt["odd"], 0.60)  # odd is deeper for this slot
    assert math.isclose((alt["odd"] + alt["even"]) / 2.0, d["mean_depth"])
    white = 5 * math.sqrt(2 / 4e8)
    red = 5 * math.sqrt(2 / 4e8 + 1e-8 * (1 / 4 + 1 / 4))
    assert math.isclose(a["white"]["odd"] - a["white"]["even"], white)
    assert math.isclose(a["red"]["odd"] - a["red"]["even"], red)
    assert sp.deeper_parity(0) == "odd" and sp.deeper_parity(1) == "even"
    too_deep = sp.slot_depths({**ref, "se_common": 0.01}, 45.0, "odd")
    assert too_deep == {"evaluable": False, "reason": "a depth outside (0, 0.20]"}
    bad = sp.slot_depths({**ref, "sigma_r2": float("nan")}, 12.5, "even")
    assert not bad["evaluable"] and "not finite" in bad["reason"]


def test_inject_box_and_trapezoid():
    t = np.arange(0.0, 10.0, CAD)
    f = np.ones(t.size)
    out = sp.inject(t, f, 2.0, 1.0, {"odd": 0.01, "even": 0.02})
    k = np.floor((t - 1.0) / 2.0 + 0.5)
    inb = np.abs(t - (1.0 + k * 2.0)) <= sp.BOX_DAYS / 2
    assert np.allclose(out[~inb], 1.0)
    assert np.allclose(out[inb & (np.mod(k, 2) == 1)], 0.99)
    assert np.allclose(out[inb & (np.mod(k, 2) == 0)], 0.98)
    trap = sp.inject(t, f, 2.0, 1.0, {"odd": 0.01, "even": 0.01}, trapezoid=True)
    centre = np.argmin(np.abs(t - 3.0))
    assert math.isclose(trap[centre], 0.99)
    edge = np.abs(np.abs(t - 3.0) - (sp.BOX_DAYS / 2 - 0.05 * sp.BOX_DAYS)) < CAD / 2
    assert np.all((trap[edge] > 0.99) & (trap[edge] < 1.0))  # on the ramp


def test_detrend_divides_every_cadence_and_counts_the_clip():
    t, f, s = synthetic_sector()
    f = f.copy()
    flare = np.argmin(np.abs(t - 2005.0))
    f[flare] += 0.05  # far above the upper clip
    ff, ss, clipped = sp.detrend_every_cadence(t, f, s, 20, 3.0, 2001.0)
    assert ff.size == t.size and ss.size == t.size  # no cadence removed
    assert clipped >= 1 and ff[flare] > 1.04  # the flare is kept, and counted
    assert np.all(np.isfinite(ff)) and np.all(ss > 0)


def test_run_case_checks_the_input_before_f1():
    t, f, s = synthetic_sector(seed=11)
    g = sp.draw_geometry(t, 3)
    p, t0 = g["period_days"], g["t0_btjd"]
    depths = {"odd": 2e-3, "even": 2e-3}
    want = sp.input_sha256(t, sp.inject(t, f, p, t0, depths), s)
    res = sp.run_case(t, f, s, 20, p, t0, depths, False, want)
    assert res["state"] in ("pass", "fail", "not_assessed") and res["input_sha256"] == want
    assert res["upper_clip_would_remove"] >= 0
    wrong = sp.run_case(t, f, s, 20, p, t0, depths, False, "0" * 64)
    assert wrong == {"state": "refused", "reason": "input SHA-256 differs (no F1 call)"}


def _fake_manifest(n_stars=2):
    stars = []
    for i in range(n_stars):
        cls = "quiet" if i % 2 == 0 else "active"
        stars.append({"tic": 1000 + i, "class": cls, "slots": [], "stress": {}})
    return {"seeds": {"base_seed": "b" * 64}, "stars": stars}


def _records(man, null_fails=0, red_fails=50, na_slot=None):
    recs = []
    for s in man["stars"]:
        rows = []
        for slot in range(sp.SLOTS):
            for arm in sp.ARMS:
                state = "pass"
                if arm == "null" and slot < null_fails:
                    state = "fail"
                if arm in ("red", "white", "alternating") and slot < red_fails:
                    state = "fail"
                if na_slot is not None and slot == na_slot and arm == "red":
                    state = "not_assessed"
                rows.append({"slot": slot, "arm": arm, "state": state})
        recs.append({"tic": s["tic"], "class": s["class"], "rows": rows,
                     "stress": {"slot": "stress", "state": "fail"}})  # fmt: skip
    return recs


def test_decide_from_the_rule(monkeypatch):
    monkeypatch.setattr(sp, "GOAL", 1)
    monkeypatch.setattr(sp, "PLANNED_PER_CLASS", 50)
    monkeypatch.setattr(sp, "NULL_MAX_FAIL", 0)
    monkeypatch.setattr(sp, "RED_MIN_FAIL", 47)
    man = _fake_manifest()
    res = sp.decide_from(man, _records(man))
    assert res["panel_passes"]
    assert res["classes"]["quiet"]["null"] == {"n": 50, "fail": 0, "not_assessed": 0,
                                               "wilson_95": sp.wilson(0, 50)}  # fmt: skip
    # one null fail above the (monkeypatched) limit fails the class
    assert not sp.decide_from(man, _records(man, null_fails=1))["panel_passes"]
    # a not_assessed red control fails the class, whatever the count
    assert not sp.decide_from(man, _records(man, na_slot=3))["panel_passes"]
    # a missing star record counts as not_assessed
    assert not sp.decide_from(man, _records(man)[:1])["panel_passes"]
    bands = res["classes"]["active"]["alternating_by_band"]
    assert [b["n"] for b in bands.values()] == [17, 17, 16]


def test_cluster_interval_is_deterministic():
    per_star = [(0, 50), (1, 50), (0, 50), (2, 50)]
    a = sp.cluster_interval(per_star, 9)
    assert a == sp.cluster_interval(per_star, 9) and 0.0 <= a[0] <= a[1] <= 2 / 50
    assert sp.cluster_interval([], 9) is None


def test_launcher_cmdline_requires_launch_v9_and_the_spec_alone():
    unit = sp.RUN_UNIT
    ok = ["C:/x/python.exe", "-I", "-B", "C:/p/" + sp.LAUNCHER_REL, unit]
    assert sp.launcher_cmdline_problems(ok, unit) == []
    assert sp.launcher_cmdline_problems([*ok, "--approval"], unit)
    assert sp.launcher_cmdline_problems(ok[:-1] + ["--retry-of=x", unit], unit)
    v8 = [a.replace("launch_v9.py", "launch_v8.py") for a in ok]
    assert sp.launcher_cmdline_problems(v8, unit) == ["the ancestor process is not launch_v9.py"]
    assert sp.launcher_cmdline_problems(None, unit)


def test_run_launch_problems(tmp_path):
    runs = tmp_path / "runs"
    out = runs / "s3-panel-run__abcdefabcdef" / "out"
    out.mkdir(parents=True)
    argv = ["{python}", "-I", "-B", "x", "run", "m"]
    own = {"event": "before", "unit": "s3-panel-run", "attempt_id": "abcdefabcdef" + "0" * 20,
           "launcher": "launch_v9.py", "argv": argv, "approval_or_trigger": None,
           "retry": None}  # fmt: skip
    assert sp.run_launch_problems([own], out, runs, argv) == []
    assert sp.run_launch_problems([own, dict(own)], out, runs, argv)  # a second launch
    assert sp.run_launch_problems([{**own, "launcher": "launch_v8.py"}], out, runs, argv)
    assert sp.run_launch_problems([{**own, "argv": [*argv, "x"]}], out, runs, argv)
    assert sp.run_launch_problems([{**own, "retry": {"of": "y"}}], out, runs, argv)
    done = {"event": "after", "attempt_id": own["attempt_id"]}
    assert sp.run_launch_problems([own, done], out, runs, argv)


def test_selection_problems_reproduces_the_walk(monkeypatch):
    monkeypatch.setattr(sp, "GOAL", 1)
    monkeypatch.setattr(sp.sc, "GOAL", 1)
    screen_man = {"lists": {"DEV-H": [{"tic": 1}, {"tic": 2}, {"tic": 3}],
                            "DEV-T": [{"tic": 4}]}}  # fmt: skip
    classes = {("DEV-H", 1): "intermediate", ("DEV-H", 2): "quiet", ("DEV-H", 3): "active"}
    walk = sp.sc.walk([1, 2, 3], [4], lambda p, t: classes[(p, t)])
    log = {"schema": sp.SELECTION_SCHEMA, "manifest_sha256": "a" * 64, **walk}
    assert sp.selection_problems(log, "a" * 64, screen_man) == []
    assert sp.selection_problems(log, "b" * 64, screen_man)  # another screening manifest
    tampered = {**log, "selected": {"quiet": [3], "active": [2]}}
    assert "the selection is not reproduced from the classification log" in (
        sp.selection_problems(tampered, "a" * 64, screen_man)
    )
    short = {**log, "shortfall": {"active": 1}}
    assert any("shortfall" in x for x in sp.selection_problems(short, "a" * 64, screen_man))


def test_input_sha256_sees_every_array():
    t, f, s = synthetic_sector()
    a = sp.input_sha256(t, f, s)
    assert a != sp.input_sha256(t, f * (1 - 1e-12), s)
    assert a != sp.input_sha256(t, f, s * 2)
    assert a == sp.input_sha256(t.copy(), f.copy(), s.copy())
