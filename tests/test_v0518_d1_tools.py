"""v0.5.18 D1 tools (#218): the seeds, the launcher's rules, the synthetic harness and NR-R5's
summary. Synthetic arrays and fabricated records only: no light curve, no binding stream, no
rejection count of any measurement."""

from __future__ import annotations

import math
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pytest

if sys.platform != "win32":
    pytest.skip(
        "runlog18 imports jobrun, which uses the Windows job-object API", allow_module_level=True
    )

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/validation/v0.5.18/tools"))
sys.path.insert(0, str(ROOT / "docs/validation/v0.5.16/tools"))

import d2_sim as v16  # noqa: E402
import nrr5  # noqa: E402
import runlog18  # noqa: E402
import seeds18  # noqa: E402
import sim18  # noqa: E402
import size18  # noqa: E402

# --- seeds -------------------------------------------------------------------------------------


def test_seed_rule_and_registry():
    import hashlib

    base = hashlib.sha256(b"2cb2b8999e03549a933309a2fb6875c0305b0f66").hexdigest()
    assert seeds18.BASE == base
    want = int(hashlib.sha256(f"{base}/v0518-measure/rep/R6/3".encode()).hexdigest()[:16], 16)
    assert seeds18.replicate_seed("R6", 3) == want
    with pytest.raises(ValueError):
        seeds18.replicate_seed("R7", 0)
    with pytest.raises(ValueError):
        seeds18.selftest_seed("timing-1", "W/99")
    labels = seeds18.labels()
    assert len(labels) == len(set(labels))


def test_pool_seeds_are_v0517s():
    import seeds17

    assert seeds18.pool_seed(5) == seeds17.seed("v0517-derive", "pool/5")


# --- the launcher's rules ------------------------------------------------------------------------


def test_next_seq_counts_the_late_entry():
    log = [{"seq": 1, "event": "late"}]
    assert runlog18.next_seq(log) == 2
    log += [{"seq": 2, "event": "before"}, {"seq": 2, "event": "after"}]
    assert runlog18.next_seq(log) == 3
    assert runlog18.next_seq([]) == 1


def test_next_seq_on_the_current_log():
    log = runlog18.entries()
    assert runlog18.next_seq(log) == max(e["seq"] for e in log) + 1


def test_workers_by_business_hours():
    assert runlog18.workers_now(datetime(2026, 12, 2, 15, 0)) == 10  # Wednesday afternoon
    assert runlog18.workers_now(datetime(2026, 12, 2, 17, 45)) == 10  # 18:15 inside the window
    assert runlog18.workers_now(datetime(2026, 12, 2, 18, 5)) == 20
    assert runlog18.workers_now(datetime(2026, 12, 3, 7, 25)) == 20
    assert runlog18.workers_now(datetime(2026, 12, 3, 7, 40)) == 10  # reaches 08:00
    assert runlog18.workers_now(datetime(2026, 12, 5, 11, 0)) == 20  # Saturday


def test_cpu_used_refuses_unknown():
    log = [{"seq": 2, "event": "before"}]
    assert runlog18.cpu_used(log)[1] is not None
    log.append({"seq": 2, "event": "after", "job_cpu_s": 12.5})
    assert runlog18.cpu_used(log) == (12.5, None)


# --- the harness -------------------------------------------------------------------------------


@pytest.fixture(scope="module")
def sector():
    return v16.times()


def test_first_slots_equal_v0517s_hundred_slot_draw(sector):
    for i in (0, 7):
        full = v16.draw_slots(sector, np.random.Generator(np.random.PCG64(seeds18.pool_seed(i))),
                              100)  # fmt: skip
        assert sim18.star_slots(sector, i) == full[: sim18.M]


def test_inject_equals_panel_rs(sector):
    sys.path.insert(0, str(ROOT / "docs/validation/v0.5.13/tools"))
    import s3_panel as sp

    f = 1.0 + 1e-3 * np.cos(sector * 13.1)
    depths = {"odd": 1.2e-3, "even": 0.7e-3}
    np.testing.assert_array_equal(sim18.inject(sector, f, 2.3, 2000.4, depths),
                                  sp.inject(sector, f, 2.3, 2000.4, depths))  # fmt: skip


def test_arm_depths():
    arms = sim18.arm_depths(1e-4, 0, 1.5)
    ref = 1e-4 / 1.5
    assert arms["null"] == {"odd": 12.5 * ref, "even": 12.5 * ref}
    assert math.isclose(arms["red"]["odd"] - arms["red"]["even"], 2.0 * ref)  # slot 0: odd deeper
    assert (
        sim18.arm_depths(1e-4, 1, 1.5)["red"]["even"] > sim18.arm_depths(1e-4, 1, 1.5)["red"]["odd"]
    )
    assert sim18.arm_depths(1e-4, 18, 1.0)["null"]["odd"] == pytest.approx(22.5e-4)
    assert sim18.arm_depths(0.02, 0, 1.0) is None  # 12.5 x 0.02 > 0.20


def test_s1_lift_hits_the_stressed_contrasts(sector):
    geo = sim18.star_geometry(sector, 3)
    act = geo["active"]
    rng = np.random.Generator(np.random.PCG64(11))
    noise = sim18._noise(sector, "R6", rng)
    state = rng.bit_generator.state
    lifted, b = sim18.s1_lift(sector, geo, noise, rng, (1.0, 0.36))
    # replay the lift's draws: B, U, Z_base
    rr = np.random.Generator(np.random.PCG64(11))
    rr.bit_generator.state = state
    assert (rr.random() < 1.0) is b
    u = rr.standard_normal()
    sdv = geo["sd"]["R6"][act]
    z_base = (geo["chol_r6_active"] @ rr.standard_normal(act.size)) / sdv
    z = math.sqrt(1 - 0.36) * z_base + math.sqrt(0.36) * u
    np.testing.assert_allclose(geo["q"][act] @ lifted, sdv * z, rtol=1e-9, atol=1e-15)


def test_occurrence_rows_white(sector):
    geo = sim18.star_geometry(sector, 2)
    rng = np.random.Generator(np.random.PCG64(5))
    lost = np.zeros(sim18.M, dtype=bool)
    lost[3] = True
    timer: dict = {}
    occ = sim18.occurrence(sector, geo, "W", rng, lost, (0.3, 0.36), timer=timer)
    rows = occ["rows"]
    assert len(rows) == sim18.M and occ["k"] == 1.0
    assert rows[3]["lost"] == "L"
    scored = [r for r in rows if "lost" not in r]
    assert scored and timer["calls"] == 2 * len(scored)
    for r in scored:
        assert r["invariant"] is True
        assert r["identity_ok"] is True
        # k = 1: the recomputed baseline equals F1's own state
        for arm in ("null", "red"):
            assert r[arm]["baseline_reject"] == (r[arm]["baseline_state"] == "fail")


def test_losses_law():
    rng = np.random.Generator(np.random.PCG64(1))
    lost = sim18.losses(rng, 4000)
    per = lost.sum(axis=1)
    assert set(np.unique(per)) <= {0, 1, 9}
    assert 0.9 < np.mean(per == 0) < 0.99


def _fake_rep(null_rej: int, red_rej: int, lost: int) -> dict:
    occ = []
    for _c in range(sim18.CLASSES):
        for s in range(sim18.G):
            rows = []
            for j in range(sim18.M):
                i = s * sim18.M + j
                if i < lost:
                    rows.append({"slot": j, "lost": "L"})
                    continue
                n = {
                    "state": "pass",
                    "reject": i < lost + null_rej,
                    "baseline_state": "pass",
                    "baseline_reject": False,
                    "n1_reject": False,
                    "baseline_n1_reject": False,
                }
                r = {
                    "state": "pass",
                    "reject": i < lost + red_rej,
                    "baseline_state": "pass",
                    "baseline_reject": True,
                }
                rows.append(
                    {
                        "slot": j,
                        "null": n,
                        "red": r,
                        "r1_reject": False,
                        "r1_reject_baseline": False,
                        "invariant": True,
                        "identity_ok": True,
                        "identity_ok_baseline": True,
                    }
                )
            occ.append({"rows": rows})
    return {"occurrences": occ}


def test_tally_gates():
    t = sim18.tally(_fake_rep(null_rej=17, red_rej=61, lost=199))
    assert t["c5"]["joint_pass"] is True
    assert sim18.tally(_fake_rep(18, 61, 0))["c5"]["joint_pass"] is False
    assert sim18.tally(_fake_rep(0, 60, 0))["c5"]["joint_pass"] is False
    assert sim18.tally(_fake_rep(0, 61, 200))["c5"]["joint_pass"] is False
    # the baseline here rejects every red row and no null row
    assert sim18.tally(_fake_rep(0, 0, 0))["baseline"]["joint_pass"] is True
    rep = _fake_rep(0, 61, 0)
    rep["occurrences"][0]["rows"][0]["invariant"] = False
    rep["occurrences"][1]["rows"][0]["identity_ok_baseline"] = False
    t2 = sim18.tally(rep)
    assert t2["invariance_failures"] == 1
    assert t2["baseline"]["r1_identity_failures"] == 1 and t2["c5"]["r1_identity_failures"] == 0
    # unresolved: the joint pass after a failed invariant, R1 for the version that failed
    assert t2["c5"]["joint_pass"] is None and t2["baseline"]["joint_pass"] is None
    assert all(c["r1_red_pass"] is None for c in t2["baseline"]["classes"])
    assert all(c["r1_red_pass"] is not None for c in t2["c5"]["classes"])


def test_cell_quadratic_s1(sector):
    geo = sim18.star_geometry(sector, 3)
    act = geo["active"]
    q, cov = geo["q"], geo["cov_r6_active"]
    j, k = int(act[0]), int(act[1])
    qd = (q[j] + q[k])[:, None]
    base = float(sim18.cell_quadratic(sector, geo, qd, "R6")[0])
    jj, kk = 0, 1  # their positions among the active slots
    assert base == pytest.approx(cov[jj, jj] + cov[kk, kk] + 2 * cov[jj, kk], rel=1e-9)
    pi, lam = 0.3, 0.4
    s = np.sqrt(np.diag(cov))
    want = base + pi * lam * ((s[jj] + s[kk]) ** 2 - (cov[jj, jj] + cov[kk, kk] + 2 * cov[jj, kk]))
    got = float(sim18.cell_quadratic(sector, geo, qd, "R6-S1", (pi, lam))[0])
    assert got == pytest.approx(want, rel=1e-9)
    assert float(sim18.cell_quadratic(sector, geo, qd, "R6-S2")[0]) == base


def test_arm_variances_white(sector):
    geo = sim18.star_geometry(sector, 4)
    j = 0
    s = geo["slots"][j]
    arms = sim18.arm_depths(float(geo["sd"]["W"][j]), j, 1.5)
    v = sim18.arm_variances(sector, geo, j, s["period"], s["t0"], arms, "W")
    q = geo["q"][j]
    kk = np.floor((sector - s["t0"]) / s["period"] + 0.5)
    prof = np.abs(sector - (s["t0"] + kk * s["period"])) <= sim18.BOX / 2.0
    b = arms["null"]["odd"]
    assert v["null"] == pytest.approx(sim18.SIGMA0**2 * np.sum((q * (1 - b * prof)) ** 2))
    # the null arm's true variance is (1 - b)^2 sigma_true^2 (q lives on the box)
    assert v["null"] == pytest.approx((1 - b) ** 2 * float(geo["sd"]["W"][j]) ** 2, rel=1e-9)
    assert v["red"] < v["null"]
    vr = sim18.arm_variances(sector, geo, j, s["period"], s["t0"], arms, "R6")
    assert vr["null"] > v["null"]


# --- sizing --------------------------------------------------------------------------------------


def test_x_min_is_the_cp_threshold():
    from scipy import stats

    for n in (107, 135, 200):
        x = size18.x_min(n)
        assert stats.beta.ppf(size18.ALPHA, x, n - x + 1) >= 0.95
        assert stats.beta.ppf(size18.ALPHA, x - 1, n - x + 2) < 0.95


def test_replicate_count_from_the_ideal_rates():
    rates, _sha = size18.reference_rates()
    assert {c: v["passes"] for c, v in rates.items()} == {
        "W": 19998,
        "R6": 19997,
        "R6-S1": 19982,
        "R6-S2": 19918,
    }
    size = size18.replicate_count(rates)
    assert size["n"] >= 107 and size["power_joint"] >= 0.80
    prev = size["n"] - 1
    if prev >= 107:
        joint = math.prod(size18.power(prev, v["rate"]) for v in rates.values())
        assert joint < 0.80


def _fake_timing(occ_mean: float) -> dict:
    st = {"n": 10, "mean": occ_mean, "sd": 0.0, "max": occ_mean, "sum": 10 * occ_mean}
    zero = {"n": 10, "mean": 0.0, "sd": 0.0, "max": 0.0, "sum": 0.0}
    return {
        "by_cell": {c: {"occurrence": st, "geometry": zero} for c in seeds18.CELLS},
        "dt": {"occurrence": st, "oracle": {"sum": 8.0}, "oracle_calls": 8},
        "dt_reference": {"n": 6, "mean": 0.5, "sd": 0.0, "max": 0.5, "sum": 3.0},
        "parent_cpu_s": 0.0,
    }


def test_projection_trims_reported_work_first():
    t = _fake_timing(1.0)
    measured = 4 * 10 + 10 + 3.0
    cheap = size18.projection(t, measured, 135, 0.0)
    assert cheap["phi"] == 1.0 and cheap["fits"] and cheap["dt_replicates"] == 20
    assert cheap["binding_cpu_s"] == pytest.approx(4 * 135 * 200 * 1.0)
    dear = size18.projection(_fake_timing(4.5), 10 * measured, 135, 0.0)
    assert dear["dt_reference_k"] < 50 or dear["dt_replicates"] < 20 or not dear["fits"]
    assert dear["binding_above_cap"] is True


# --- NR-R5's summary -----------------------------------------------------------------------------


def test_star_bootstrap_same_resamples_for_both_versions():
    a = [(1, 50), (5, 50), (0, 50), (2, 50)]
    b = [(3, 50), (3, 50), (3, 50), (3, 50)]
    assert nrr5.star_bootstrap(a, 9) == nrr5.star_bootstrap(a, 9)
    lo, hi = nrr5.star_bootstrap(b, 9)
    assert lo == hi == pytest.approx(0.06)


def test_counts_missing_rows_are_not_assessed():
    rows = [
        {"slot": 0, "state": "fail"},
        {"slot": 1, "state": "pass"},
        {"slot": 2, "state": "not_assessed"},
    ]
    assert nrr5._counts(rows) == {"n": 50, "fail": 1, "not_assessed": 48}


def test_summarize_side_by_side():
    rows_a, rows_b = [], []
    for k in range(50):
        for arm in ("null", "red"):
            c5_state = "not_assessed" if k == 0 else ("fail" if arm == "red" else "pass")
            rows_b.append(
                {
                    "slot": k,
                    "arm": arm,
                    "state": c5_state,
                    "lost_reason": "Sigma_hat: x" if k == 0 else None,
                }
            )
            base = "fail" if (arm == "red" or k < 3) else "pass"
            rows_a.append({"slot": k, "arm": arm, "state": base, "reason": None})
    a = [
        {"star": 0, "class": "quiet", "rows": rows_a},
        {"star": 1, "class": "quiet", "rows": rows_a},
    ]
    rep = nrr5.summarize(a, [{"star": 0, "class": "quiet", "rows": rows_b}], lambda c, a: 7)
    q = rep["quiet"]
    assert q["stars"] == 2 and q["stars_completed_stage_b"] == 1
    # the baseline comes from Stage A for both stars, whatever Stage B completed
    assert q["null"]["baseline_f1_774ce6e8"]["rejected"] == 6
    assert q["red"]["baseline_f1_774ce6e8"]["planned"] == 100
    assert q["null"]["correction_5"]["rejected"] == 0
    # star 1 did not complete Stage B: its 50 rows are missing (lost)
    assert q["null"]["correction_5"]["lost"] == 51
    assert q["null"]["correction_5"]["lost_by_reason"] == {"Sigma_hat: x": 1, "missing row": 50}
    assert q["red"]["correction_5"]["rejected"] == 49


def test_module_shape_exempts_only_the_named_bodies():
    src = (
        "import sys\nA = 1\n\ndef f(x=1):\n    return A\n\ndef occ():\n    return 2\n\n"
        "if __name__ == '__main__':\n    f()\n"
    )
    shape = runlog18.module_shape(src, ["occ"], [])
    # an exempt body may change; an addition may be inserted, undecorated
    added = src.replace("return 2", "return 3").replace(
        "A = 1\n", "A = 1\n\ndef new():\n    pass\n"
    )
    assert runlog18.module_shape(added, ["occ"], ["new"]) == shape
    for change in (
        src.replace("x=1", "x=2"),  # a default
        src.replace("    f()", "    f(2)"),  # the entry point
        src.replace("import sys\n", "import sys\nsys.path.insert(0, 'x')\n"),  # a top-level call
        src.replace("def f(", "@staticmethod\ndef f("),  # a decorator
        src.replace("def occ():", "def occ(y):"),  # an exempt function's signature
    ):
        assert runlog18.module_shape(change, ["occ"], []) != shape
    with pytest.raises(ValueError):
        runlog18.module_shape(added.replace("def new", "@staticmethod\ndef new"), ["occ"], ["new"])
    # an eager default would run code at import time (Codex round 6)
    with pytest.raises(ValueError):
        runlog18.module_shape(added.replace("def new():", "def new(x=f()):"), ["occ"], ["new"])
    assert runlog18.module_shape(added.replace("def new():", "def new(x=1):"), ["occ"], ["new"])


def test_geometry_pin_holds_on_the_current_sim18():
    log = runlog18.entries()
    b, a = runlog18.succeeded(log, "geometry-1")
    assert a is not None
    path = runlog18.T + "/sim18.py"
    rule = runlog18.CHAIN["geometry-1"]["pin_ast"][path]
    assert runlog18.pin_ast_ok(path, rule, b["executed_sha256"][path], b["head"])
    assert not runlog18.pin_ast_ok(path, rule, "0" * 64, b["head"])  # the receipt is checked


def test_night_attempts():
    assert runlog18.CHAIN["timing-1"]["night"] and runlog18.CHAIN["nrr5-1"]["night"]
    assert runlog18.CHAIN["nrr5-1"]["timeout_s"] == 1500.0
    assert runlog18.CHAIN["nrr5-1"]["after"] == ["seeds-1", "timing-1"]
