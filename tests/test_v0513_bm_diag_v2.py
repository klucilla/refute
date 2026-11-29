"""Block BN (#218): the diagnostic's version 2 and its approval recorder, on synthetic data only."""

from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest

TOOLS = Path(__file__).resolve().parents[1] / "docs" / "validation" / "v0.5.13" / "tools"
sys.path.insert(0, str(TOOLS))

import bm_approval as ba  # noqa: E402
import bm_diag_v2 as bd  # noqa: E402

BOX = bd.sp.BOX_DAYS


def _grid(days=20.0, step=2.0 / 1440.0):
    return np.arange(0.0, days, step)


def test_parity_delta_recovers_an_injected_difference():
    t = _grid()
    f = np.ones_like(t)
    w = np.full_like(t, 1e6)
    k = np.floor((t - 1.0) / 2.0 + 0.5)
    box = np.abs(t - (1.0 + k * 2.0)) <= BOX / 2.0
    f[box & (np.mod(k, 2) == 1)] -= 0.002
    f[box & (np.mod(k, 2) == 0)] -= 0.001
    assert bd.parity_delta(t, f, w, 2.0, 1.0, BOX) == pytest.approx(-0.001)


def test_parity_delta_matches_injects_parity():
    t = _grid()
    f = np.ones_like(t)
    f_in = bd.sp.inject(t, f, 2.0, 1.0, {"odd": 0.003, "even": 0.001})
    w = np.ones_like(t)
    assert bd.parity_delta(t, f_in, w, 2.0, 1.0, BOX) == pytest.approx(-0.002)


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
    assert bd.window_chi2(t, f, w, 1.7, 0.3, BOX) == pytest.approx(1.0, abs=0.6)
    base = bd.baseline_mask(t, 1.7, 0.3, BOX)
    assert bd.bins_chi2(t[base], f[base], w[base], BOX) == pytest.approx(1.0, abs=0.2)


def test_window_chi2_sees_correlated_noise():
    rng = np.random.default_rng(3)
    t = _grid(60.0)
    sig = 1e-3
    f = 1.0 + rng.normal(0.0, sig, t.size) + 5e-4 * np.sin(2 * np.pi * t / 0.37)
    w = np.full(t.size, 1.0 / sig**2)
    assert bd.window_chi2(t, f, w, 1.7, 0.3, BOX) > 3.0


def test_gap_edges_and_min_distance():
    t = np.concatenate([np.arange(0.0, 1.0, 0.01), np.arange(2.0, 3.0, 0.01)])
    edges = bd.gap_edges(t, 0.5)
    assert edges.size == 2
    assert edges[0] == pytest.approx(0.99)
    assert edges[1] == pytest.approx(2.0)
    assert bd.min_distance(np.array([2.5]), edges) == pytest.approx(0.5)
    assert bd.min_distance(np.zeros(0), edges) is None
    assert bd.gap_edges(np.arange(0.0, 1.0, 0.01), 0.5).size == 0


def test_epoch_centres_only_epochs_with_in_box_cadences():
    t = np.concatenate([np.arange(0.0, 1.5, 0.001), np.arange(3.5, 5.0, 0.001)])
    c = bd.epoch_centres(t, 1.0, 0.5, BOX)
    assert np.allclose(c, [0.5, 1.5, 3.5, 4.5])


def test_mask_edges_cover_the_span():
    t = np.arange(0.0, 10.0, 0.01)
    m = [{"period_days": 3.0, "epoch_btjd": 1.0, "half_width_days": 0.1}]
    e = bd.mask_edges(t, m)
    assert np.any(np.isclose(e, 0.9))
    assert np.any(np.isclose(e, 4.1))
    assert bd.mask_edges(t, []).size == 0


def test_flares_near_counts_only_near_epochs_with_in_box_cadences():
    rng = np.random.default_rng(4)
    t = _grid(20.0)
    period, t0 = 2.0, 1.0
    # remove the in-box cadences of the epoch at t = 5.0, keeping a spike just beside it
    k = np.floor((t - t0) / period + 0.5)
    gone = (k == 2) & (np.abs(t - 5.0) <= BOX / 2.0)
    t = t[~gone]
    f = 1.0 + rng.normal(0.0, 1e-3, t.size)
    near_ok = np.argmin(np.abs(t - (t0 + BOX)))  # beside an epoch with in-box cadences
    near_empty = np.argmin(np.abs(t - (5.0 + BOX)))  # beside the emptied epoch
    far = np.argmin(np.abs(t - (t0 + 1.0)))
    for i in (near_ok, near_empty, far):
        f[i] += 0.05
    assert bd.flares_near(t, f, period, t0, BOX) == 1


def test_wilson_binomial_and_joint():
    lo, hi = bd.wilson(0, 50)
    assert lo == pytest.approx(0.0, abs=1e-12)
    assert hi == pytest.approx(0.0713, abs=1e-3)
    assert bd.wilson(0, 0) is None
    assert bd.binom_pmf(4, 0.5, 2) == pytest.approx(6 / 16)
    # two classes, each with p = 0.5 over n = 2, k = 1: only (1, 1) works, P = 2 * 0.25
    assert bd.joint_at_least(2, 0.5, 0.5, 1) == pytest.approx(0.5)
    assert bd.joint_at_least(3, 0.5, 0.5, 2) == 0.0
    # with no third class, P(A >= 1 and B >= 1) = 1 - 2 * 0.5^n
    assert bd.joint_at_least(5, 0.5, 0.5, 1) == pytest.approx(1 - 2 * 0.5**5)


def test_joint_matches_a_simulation():
    rng = np.random.default_rng(6)
    n, pa, pb, k = 60, 0.2, 0.45, 10
    draws = rng.multinomial(n, [pa, pb, 1 - pa - pb], size=200000)
    sim = float(np.mean((draws[:, 0] >= k) & (draws[:, 1] >= k)))
    assert bd.joint_at_least(n, pa, pb, k) == pytest.approx(sim, abs=0.005)


def test_half_normal_tail_and_clean():
    assert bd.half_normal_tail(3.0) == pytest.approx(0.0026998, rel=1e-4)
    doc = {"a": float("nan"), "b": [np.float64("inf"), 1.5, np.int64(3)], "c": "x"}
    assert bd.clean(doc) == {"a": None, "b": [None, 1.5, 3], "c": "x"}


def test_depth_terms_report_values_and_no_limit():
    ref = {"w_odd": 1e6, "w_even": 1e6, "sigma_r2": 0.02, "n_eff": 4.0, "n_eff_odd": 2.0,
           "n_eff_even": 2.0, "se_common": math.sqrt(1 / 2e6 + 0.02 / 4.0)}  # fmt: skip
    out = bd.depth_terms(ref, 12.5)
    assert out["depths"]["null"] == pytest.approx(12.5 * ref["se_common"])
    assert out["largest_arm"] == "red_deep"
    assert out["red_share_of_se2"] == pytest.approx((0.02 / 4.0) / (1 / 2e6 + 0.02 / 4.0))
    assert "over_0_20" not in out
    assert not any("0.2" in k or "0_20" in k for k in out)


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
    assert (g["near"]["n"], g["near"]["fail"], g["near"]["rate"]) == (2, 1, 0.5)
    assert (g["far"]["n"], g["far"]["fail"]) == (2, 1)
    assert g["near"]["wilson_95"] is not None


def test_recorded_fails_are_read_not_recounted():
    result = {"classes": {
        "quiet": {"null": {"fail": 7, "not_assessed": 2},
                  "per_star": [{"tic": 1, "null": {"fail": 5}}, {"tic": 2, "null": {"fail": 2}}]},
        "active": {"null": {"fail": 3, "not_assessed": 0},
                   "per_star": [{"tic": 3, "null": {"fail": 3}}]},
    }}  # fmt: skip
    got = bd.recorded_fails(result)
    assert got["quiet"]["class_null_fail"] == 7
    assert got["quiet"]["per_star"] == {1: 5, 2: 2}
    assert got["active"]["class_null_not_assessed"] == 0


def _approval(plan_sha, body, created="2026-11-30T00:00:00Z", updated=None):
    return {
        "schema": bd.APPROVAL_SCHEMA,
        "issue": 218,
        "author": "klucilla",
        "created_at": created,
        "updated_at": created if updated is None else updated,
        "unedited": True,
        "line": f"APPROVE-BM-DIAG {plan_sha}",
        "line_alone_on_a_line": True,
        "body": body,
        "body_sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
    }


def test_approval_problems():
    p, t, u, c = "a" * 64, "b" * 64, "c" * 64, "9" * 40
    body = f"APPROVE-BM-DIAG {p}\ntool {t}\nunit {u}\ncommit {c}\n"
    assert bd.approval_problems(_approval(p, body), p, t, u, c) == []
    assert bd.approval_problems(None, p, t, u, c) == ["no approval record"]
    # the tool, the unit or the commit not named
    assert bd.approval_problems(_approval(p, f"APPROVE-BM-DIAG {p}\n"), p, t, u, c)
    assert bd.approval_problems(_approval(p, body), p, t, u, "8" * 40)
    # another plan
    assert bd.approval_problems(_approval(p, body), "d" * 64, t, u, c)
    # edited, or the timestamps missing
    assert bd.approval_problems({**_approval(p, body), "unedited": False}, p, t, u, c)
    assert bd.approval_problems(_approval(p, body, updated="2026-11-30T00:00:01Z"), p, t, u, c)
    assert bd.approval_problems(_approval(p, body, created=None, updated=None), p, t, u, c)
    # a body that does not match its hash
    assert bd.approval_problems({**_approval(p, body), "body": body + "x"}, p, t, u, c)
    # stored flags true, but the line is not alone in the hashed body
    inline = f"see APPROVE-BM-DIAG {p} here\ntool {t}\nunit {u}\ncommit {c}\n"
    assert bd.approval_problems(_approval(p, inline), p, t, u, c)
    # a hash only as part of a longer hexadecimal string does not count
    longer = f"APPROVE-BM-DIAG {p}\ntool {t}f\nunit {u}\ncommit {c}\n"
    assert bd.approval_problems(_approval(p, longer), p, t, u, c)


def test_has_token():
    assert bd.has_token("x abc123 y", "abc123")
    assert not bd.has_token("x abc1234 y", "abc123")
    assert not bd.has_token("x 0abc123 y", "abc123")
    assert bd.has_token("`abc123`.", "abc123")


def _before(unit, attempt="a" * 32, argv=("{python}", "x.py", "run"), **kw):
    e = {"event": "before", "unit": unit, "attempt_id": attempt, "launcher": "launch_v9.py",
         "argv": list(argv), "approval_or_trigger": None, "retry": None}  # fmt: skip
    return {**e, **kw}


def test_single_launch_problems(tmp_path):
    runs = tmp_path / "runs"
    argv = ["{python}", "x.py", "run"]
    me = _before(bd.UNIT_NAME)
    out = runs / f"{bd.UNIT_NAME}__{'a' * 12}" / "out"
    out.mkdir(parents=True)
    assert bd.single_launch_problems([_before("gh2", "b" * 32), me], out, runs, argv) == []
    # not the journal's last entry, or closed, or abandoned
    assert bd.single_launch_problems([me, _before("gh2", "b" * 32)], out, runs, argv)
    closed = {"event": "after", "attempt_id": "a" * 32, "unit": bd.UNIT_NAME}
    assert bd.single_launch_problems([me, closed], out, runs, argv)
    gone = {"event": "abandoned", "attempt_id": "a" * 32}
    assert bd.single_launch_problems([gone, me], out, runs, argv)
    # two launches
    assert bd.single_launch_problems([_before(bd.UNIT_NAME, "c" * 32), me], out, runs, argv)
    # another run folder
    other = runs / f"{bd.UNIT_NAME}__{'c' * 12}" / "out"
    other.mkdir(parents=True)
    assert bd.single_launch_problems([me], other, runs, argv)
    # another launcher, extra arguments, an approval or a retry
    assert bd.single_launch_problems(
        [_before(bd.UNIT_NAME, launcher="launch_v8.py")], out, runs, argv
    )
    assert bd.single_launch_problems(
        [_before(bd.UNIT_NAME, argv=(*argv, "extra"))], out, runs, argv
    )
    assert bd.single_launch_problems(
        [_before(bd.UNIT_NAME, approval_or_trigger="u")], out, runs, argv
    )
    assert bd.single_launch_problems([_before(bd.UNIT_NAME, retry={"of": "x"})], out, runs, argv)
    assert bd.single_launch_problems([], out, runs, argv)


def test_stress_terms_have_one_depth_and_no_arms():
    ref = {"w_odd": 1e6, "w_even": 1e6, "sigma_r2": 0.0002, "n_eff": 6.0,
           "se_common": math.sqrt(1 / 2e6 + 0.0002 / 6.0)}  # fmt: skip
    out = bd.stress_terms(ref, 45.0)
    assert out["depth"] == pytest.approx(45.0 * ref["se_common"])
    assert "depths" not in out
    assert "largest_arm" not in out


def test_mask_edges_stay_within_the_span():
    t = np.arange(0.0, 10.0, 0.01)
    m = [{"period_days": 3.0, "epoch_btjd": 0.0, "half_width_days": 0.2}]
    e = bd.mask_edges(t, m)
    assert e.min() >= t.min()
    assert e.max() <= t.max()


def test_panel_run_problems():
    good = json.dumps({"stars_run": 40, "left": 0, "refused": [], "records": {}}) + "\n"
    out = good.encode()
    after = {"event": "after", "unit": "s3-panel-run", "status": "ok", "exit_code": 0,
             "stdout_sha256": hashlib.sha256(out).hexdigest()}  # fmt: skip
    assert bd.panel_run_problems([after], out) == []
    assert bd.panel_run_problems([after, after], out)
    assert bd.panel_run_problems([{**after, "exit_code": 1}], out)
    left = (json.dumps({"stars_run": 39, "left": 1, "refused": []}) + "\n").encode()
    a2 = {**after, "stdout_sha256": hashlib.sha256(left).hexdigest()}
    assert bd.panel_run_problems([a2], left)
    assert bd.panel_run_problems([after], b"other\n" + out)


def test_bm_approval_record():
    plan = "e" * 64
    body = f"Text.\nAPPROVE-BM-DIAG {plan}\nMore."
    c = {
        "id": 5,
        "issue_url": "https://api.github.com/repos/klucilla/refute/issues/218",
        "user": {"login": "klucilla"},
        "created_at": "t1",
        "updated_at": "t1",
        "body": body,
    }
    rec = ba.record("u", c, plan)
    assert ba.record_ok(rec)
    assert rec["line"] == f"APPROVE-BM-DIAG {plan}"
    assert not ba.record_ok(ba.record("u", {**c, "updated_at": "t2"}, plan))
    assert not ba.record_ok(ba.record("u", {**c, "user": {"login": "other"}}, plan))
    inline = {**c, "body": f"see APPROVE-BM-DIAG {plan} here"}
    assert not ba.record_ok(ba.record("u", inline, plan))
    assert not ba.record_ok(ba.record("u", c, "f" * 64))
    no_times = {k: v for k, v in c.items() if k not in ("created_at", "updated_at")}
    assert not ba.record_ok(ba.record("u", no_times, plan))


def test_robust_sd_of_normal_draws():
    rng = np.random.default_rng(5)
    assert bd.robust_sd(rng.normal(0.0, 2.0, 50000)) == pytest.approx(2.0, rel=0.03)
    assert bd.robust_sd(np.array([1.0])) is None
