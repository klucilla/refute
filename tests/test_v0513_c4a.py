"""Block BP (#218): stage A of correction 4's calibration, its oracle and approval checker, on
synthetic data only (no network, no light curve)."""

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

import c4a_approval as ca  # noqa: E402
import c4a_stage_a as c4  # noqa: E402

P, T0, DUR = 2.0, 0.0, 0.2
S2, SR2 = 1.3, 4e-6
# epoch k: (number of in-transit points, flux level); epoch 2 is underfilled (2 < MIN_IN_PER_EPOCH)
EPOCHS = [(5, 1.000), (4, 1.004), (2, 0.996), (6, 1.005), (5, 0.995), (3, 1.002)]


def fixture():
    t, f, s = [], [], []
    for k, (n, level) in enumerate(EPOCHS):
        for j in range(n):
            t.append(k * P + (j - (n - 1) / 2) * 0.03)
            f.append(level + 1e-4 * ((j % 3) - 1))
            s.append(1e-3 * (1.0 + 0.4 * ((j + k) % 3)))  # unequal weights
    for x in np.arange(0.5, len(EPOCHS) * P, 0.25):  # baseline cadences, out of transit
        if abs(x - P * round(x / P)) > DUR:
            t.append(float(x))
            f.append(1.0)
            s.append(1e-3)
    return np.array(t), np.array(f), np.array(s)


def independent(t, f, s, s2=S2, sr2=SR2, centre="inverse_v", pooled=False, only_full=False):
    """Rule 3's numbers, by plain loops (the reference the tests compare with)."""
    w = 1.0 / s**2
    per = {1: [], 0: []}
    for k in sorted(set(np.floor((t - T0) / P + 0.5).astype(int))):
        sel = (np.floor((t - T0) / P + 0.5).astype(int) == k) & (
            np.abs(t - (T0 + k * P)) <= DUR / 2
        )
        if not sel.any() or (only_full and sel.sum() < 3):
            continue
        wk = float(w[sel].sum())
        per[k % 2].append((float((w[sel] * f[sel]).sum() / wk), wk))
    q, kk = 0.0, 0
    if pooled:
        allm = [x for p in (1, 0) for x in per[p]]
        vk = [s2 / wk + sr2 for _, wk in allm]
        c = sum(m / v for (m, _), v in zip(allm, vk, strict=True)) / sum(1 / v for v in vk)
        q = sum((m - c) ** 2 / v for (m, _), v in zip(allm, vk, strict=True))
        return {"nu": len(allm) - 1, "Q": q}
    out = {}
    for p, name in ((1, "odd"), (0, "even")):
        ms = per[p]
        vk = [s2 / wk + sr2 for _, wk in ms]
        if centre == "inverse_v":
            c = sum(m / v for (m, _), v in zip(ms, vk, strict=True)) / sum(1 / v for v in vk)
        else:  # the m_in centre, W_k weighted
            c = sum(m * wk for m, wk in ms) / sum(wk for _, wk in ms)
        q += sum((m - c) ** 2 / v for (m, _), v in zip(ms, vk, strict=True))
        kk += len(ms)
        wpar = sum(wk for _, wk in ms)
        neff = wpar**2 / sum(wk**2 for _, wk in ms)
        out[name] = {"m_in": sum(m * wk for m, wk in ms) / wpar, "v": s2 / wpar + sr2 / neff}
    out |= {"nu": kk - 2, "Q": q, "phi": q / (kk - 2)}
    return out


def terms():
    t, f, s = fixture()
    return c4.epoch_terms(t, f, s, P, T0, DUR, S2, SR2)


def test_epoch_terms_match_the_independent_reference():
    got, ref = terms(), independent(*fixture())
    assert got["refusal"] is None
    assert got["nu"] == ref["nu"] == len(EPOCHS) - 2
    assert got["Q"] == pytest.approx(ref["Q"], rel=1e-12)
    assert got["phi"] == pytest.approx(ref["phi"], rel=1e-12)
    for p in ("odd", "even"):
        assert got[p]["m_in"] == pytest.approx(ref[p]["m_in"], rel=1e-12)
        assert got[p]["v"] == pytest.approx(ref[p]["v"], rel=1e-12)
    assert got["phi"] > 1.0  # the fixture needs a real inflation


def test_rule3_oe_is_inflated_and_never_above_correction_3():
    tm = terms()
    oe3 = c4.oe_correction3(tm)
    for nu0 in c4.GRID:
        oe4, why = c4.oe_rule3(tm, nu0)
        ph = c4.phi_hat(tm["nu"], tm["phi"], nu0)
        assert why is None
        assert ph > 1.0
        assert oe4 == pytest.approx(oe3 / math.sqrt(ph), rel=1e-12)
        assert oe4 < oe3


def test_property_oe4_le_oe3_with_equality_at_phi_hat_one():
    rng = np.random.default_rng(11)
    for _ in range(500):
        tm = {"refusal": None, "nu": int(rng.integers(0, 30)), "phi": float(rng.gamma(2.0, 0.6)),
              "odd": {"m_in": float(rng.normal()), "v": float(rng.uniform(0.1, 2))},
              "even": {"m_in": float(rng.normal()), "v": float(rng.uniform(0.1, 2))}}  # fmt: skip
        oe3 = c4.oe_correction3(tm)
        for nu0 in c4.GRID:
            oe4, _ = c4.oe_rule3(tm, nu0)
            ph = c4.phi_hat(tm["nu"], tm["phi"], nu0)
            assert oe4 <= oe3 * (1 + 1e-15)
            if ph == 1.0:
                assert oe4 == oe3


def test_phi_hat_edges():
    assert c4.phi_hat(0, 1.0, 4) == 1.0
    assert c4.phi_hat(10, 0.2, 4) == 1.0  # never below correction 3
    assert c4.phi_hat(4, 3.0, 4) == pytest.approx((12 + 4) / 8)


# --- the seven mutations must be caught ------------------------------------------------


def test_mutation_omitted_inflation_is_caught():
    tm = terms()
    oe4, _ = c4.oe_rule3(tm, 2)
    assert oe4 != pytest.approx(c4.oe_correction3(tm), rel=1e-6)


def test_mutation_v_k_without_red_term_is_caught():
    t, f, s = fixture()
    wrong = independent(t, f, s, sr2=0.0)
    assert terms()["Q"] != pytest.approx(wrong["Q"], rel=1e-6)


def test_mutation_one_pooled_centre_is_caught():
    t, f, s = fixture()
    wrong = independent(t, f, s, pooled=True)
    got = terms()
    assert got["nu"] != wrong["nu"]
    assert got["Q"] != pytest.approx(wrong["Q"], rel=1e-6)


def test_mutation_inflating_one_parity_only_is_caught():
    tm = terms()
    ph = c4.phi_hat(tm["nu"], tm["phi"], 2)
    d = abs(tm["odd"]["m_in"] - tm["even"]["m_in"])
    wrong = d / math.sqrt(ph * tm["odd"]["v"] + tm["even"]["v"])
    oe4, _ = c4.oe_rule3(tm, 2)
    assert oe4 != pytest.approx(wrong, rel=1e-6)


def test_mutation_centring_on_m_in_is_caught():
    t, f, s = fixture()
    wrong = independent(t, f, s, centre="m_in")
    assert terms()["Q"] != pytest.approx(wrong["Q"], rel=1e-9)


def test_mutation_reporting_without_applying_is_caught():
    # a case whose correction 3 OE is above 3 and whose rule 3 OE is not, through grid_states,
    # the function the oracle's scoring path uses
    tm = {"refusal": None, "nu": 8, "phi": 4.0,
          "odd": {"m_in": 0.0, "v": 0.5}, "even": {"m_in": 3.4, "v": 0.5}}  # fmt: skip
    oe3 = c4.oe_correction3(tm)
    g = c4.grid_states("fail", oe3, tm)
    assert oe3 > 3.0
    assert g["2"]["phi_hat"] > 1.0
    assert g["2"]["oe"] == pytest.approx(oe3 / math.sqrt(g["2"]["phi_hat"]))
    assert g["2"]["state"] == "pass"  # a mutant that reports phi-hat but decides on oe3 fails here


def test_grid_states_equal_the_terms_formula_and_threshold_is_strict():
    tm = terms()
    oe3 = c4.oe_correction3(tm)
    g = c4.grid_states("pass", oe3, tm)
    for nu0 in c4.GRID:
        oe4, _ = c4.oe_rule3(tm, nu0)
        assert g[str(nu0)]["oe"] == pytest.approx(oe4, rel=1e-12)
    # exactly 3.0 passes (fail is strictly above 3.0, as F1)
    flat = {
        "refusal": None,
        "nu": 0,
        "phi": 1.0,
        "odd": {"m_in": 0, "v": 1},
        "even": {"m_in": 0, "v": 1},
    }
    assert c4.grid_states("pass", 3.0, flat)["2"]["state"] == "pass"
    assert c4.grid_states("fail", 3.0000001, flat)["2"]["state"] == "fail"


def test_correction3_not_assessed_gives_states_and_a_table():
    t, f, s = fixture()
    row = c4.case_row(t, f, s, P, T0, {"state": "not_assessed", "metrics": {}})
    assert set(row["rule3"]) == {str(n) for n in c4.GRID}
    assert all(v["state"] == "not_assessed" for v in row["rule3"].values())
    rows = [{**row, "class": "quiet", "tic": 1, "slot": 0, "arm": "null"}]
    g = c4.gate_counts(rows, 2, set())
    assert g["quiet"]["null"]["not_assessed"] == 1
    assert not g["quiet"]["null_ok"]
    # a row with no rule 3 result at all is counted as not_assessed, never an error
    assert c4.row_state({"class": "quiet"}, 2) == "not_assessed"
    assert c4.compact_row({**rows[0]})["states"] == "NNNNNN"


def test_case_row_on_an_assessed_case():
    t, f, s = fixture()
    tm = c4.epoch_terms(t, f, s, P, T0, c4.sp.BOX_DAYS, S2, SR2)  # case_row uses the panel's box
    oe3 = c4.oe_correction3(tm)
    res = {"state": "pass", "metrics": {"oe_box": oe3, "s2": S2, "sigma_r": math.sqrt(SR2)}}
    row = c4.case_row(t, f, s, P, T0, res)
    assert row["oe3_oracle_match"] is True
    assert row["terms"]["nu"] == tm["nu"]
    assert row["rule3"]["2"]["oe"] == pytest.approx(oe3 / math.sqrt(row["rule3"]["2"]["phi_hat"]))


def test_mutation_coverage_only_epochs_is_caught():
    t, f, s = fixture()
    wrong = independent(t, f, s, only_full=True)
    got = terms()
    assert got["nu"] == wrong["nu"] + 1  # the underfilled epoch counts in rule 3
    assert got["Q"] != pytest.approx(wrong["Q"], rel=1e-6)


# --- refusals, states, gates ----------------------------------------------------------------------


def test_refusals():
    t, f, s = fixture()
    assert c4.epoch_terms(t, f, s, P, T0, DUR, float("nan"), SR2)["refusal"]
    assert c4.epoch_terms(t, f, s, P, T0, DUR, S2, -1.0)["refusal"]
    assert c4.oe_rule3({"refusal": "x"}, 2) == (None, "x")
    assert c4.state_rule3("not_assessed", 1.0, None) == "not_assessed"
    assert c4.state_rule3("pass", None, "a V_k not finite and positive") == "not_assessed"


def _row(cls, tic, slot, arm, codes):
    return {"class": cls, "tic": tic, "slot": slot, "arm": arm,
            "rule3": {str(n): {"state": codes[i]} for i, n in enumerate(c4.GRID)}}  # fmt: skip


def test_gate_counts_with_the_exception():
    rows = []
    for slot in range(1000):
        tic = 1 if slot < 50 else 2
        rows.append(_row("quiet", tic, slot, "null", ["pass"] * 6))
        rows.append(_row("quiet", tic, slot, "red", ["fail"] * 6))
        rows.append(_row("active", 9, slot, "null", ["pass"] * 6))
        rows.append(_row("active", 9, slot, "red", ["fail"] * 6))
    # 21 excepted active slots: not_assessed there must not count
    for r in rows:
        if r["class"] == "active" and r["slot"] < 21:
            r["rule3"] = {str(n): {"state": "not_assessed"} for n in c4.GRID}
    exc = {(9, s) for s in range(21)}
    g = c4.gate_counts(rows, 2, exc)
    assert g["active"]["red"]["scored"] == 979
    assert g["active"]["red"]["not_assessed"] == 0
    assert g["meets_every_gate"]
    # a new not_assessed outside the exception disqualifies
    rows[0]["rule3"]["2"] = {"state": "not_assessed"}
    assert not c4.gate_counts(rows, 2, exc)["meets_every_gate"]
    # 4 null fails disqualify; 936 red fails disqualify
    rows[0]["rule3"]["2"] = {"state": "pass"}
    for r in [r for r in rows if r["class"] == "quiet" and r["arm"] == "null"][:4]:
        r["rule3"]["4"] = {"state": "fail"}
    assert not c4.gate_counts(rows, 4, exc)["quiet"]["null_ok"]
    for r in [r for r in rows if r["class"] == "quiet" and r["arm"] == "red"][:64]:
        r["rule3"]["8"] = {"state": "pass"}
    assert not c4.gate_counts(rows, 8, exc)["quiet"]["red_ok"]


def test_compact_row():
    r = _row("quiet", 1, 3, "null", ["pass", "fail", "pass", "not_assessed", "pass", "pass"])
    r |= {"state3": "fail", "oe3": 3.2, "oe3_oracle_match": True,
          "terms": {"nu": 5, "Q": 7.0, "phi": 1.4, "refusal": None}}  # fmt: skip
    c = c4.compact_row(r)
    assert c["states"] == "PFPNPP"
    assert c["nu"] == 5 and c["oracle_match"] is True


# --- the guards --------------------------------------------------------------------------


def _approval(plan, body, created="2026-11-30T00:00:00Z", updated=None):
    return {"schema": c4.APPROVAL_SCHEMA, "issue": 218, "author": "klucilla",
            "created_at": created, "updated_at": created if updated is None else updated,
            "unedited": True, "line": f"APPROVE-C4A {plan}", "line_alone_on_a_line": True,
            "body": body, "body_sha256": hashlib.sha256(body.encode()).hexdigest()}  # fmt: skip


def test_approval_problems():
    p, t, u, k, c = "a" * 64, "b" * 64, "c" * 64, "d" * 64, "9" * 40
    body = f"APPROVE-C4A {p}\ntool {t}\nunit {u}\nchecker {k}\ncommit {c}\n"
    assert c4.approval_problems(_approval(p, body), p, t, u, k, c) == []
    assert c4.approval_problems(None, p, t, u, k, c) == ["no approval record"]
    assert c4.approval_problems(_approval(p, body), p, t, u, "e" * 64, c)
    assert c4.approval_problems(_approval(p, body, updated="x"), p, t, u, k, c)
    assert c4.approval_problems({**_approval(p, body), "body": body + "x"}, p, t, u, k, c)
    inline = f"see APPROVE-C4A {p}\ntool {t}\nunit {u}\nchecker {k}\ncommit {c}\n"
    assert c4.approval_problems(_approval(p, inline), p, t, u, k, c)


def _before(unit, attempt="a" * 32, argv=("{python}", "x.py", "run"), **kw):
    e = {"event": "before", "unit": unit, "attempt_id": attempt, "launcher": "launch_v9.py",
         "argv": list(argv), "approval_or_trigger": None, "retry": None}  # fmt: skip
    return {**e, **kw}


def test_single_launch_problems(tmp_path):
    runs = tmp_path / "runs"
    argv = ["{python}", "x.py", "run"]
    me = _before(c4.UNIT_NAME)
    out = runs / f"{c4.UNIT_NAME}__{'a' * 12}" / "out"
    out.mkdir(parents=True)
    assert c4.single_launch_problems([_before("gh2", "b" * 32), me], out, runs, argv) == []
    assert c4.single_launch_problems([me, _before("gh2", "b" * 32)], out, runs, argv)
    assert c4.single_launch_problems([_before(c4.UNIT_NAME, "c" * 32), me], out, runs, argv)
    assert c4.single_launch_problems([_before(c4.UNIT_NAME, retry={"x": 1})], out, runs, argv)
    assert c4.single_launch_problems(
        [_before(c4.UNIT_NAME, approval_or_trigger="u")], out, runs, argv
    )
    assert c4.single_launch_problems([_before(c4.UNIT_NAME, argv=(*argv, "x"))], out, runs, argv)


def test_approval_provenance_problems():
    argv = ["{python}", "-I", "-B", "docs/validation/v0.5.13/tools/c4a_approval.py"]
    url, rsha, csha = "https://x#issuecomment-1", "r" * 64, "k" * 64
    before = {"event": "before", "attempt_id": "a1", "unit": "c4a-approval",
              "launcher": "launch_v9.py", "argv": [*argv, url], "retry": None,
              "identity_sha256": {c4.CHECKER: csha}}  # fmt: skip
    after = {"event": "after", "attempt_id": "a1", "unit": "c4a-approval", "exit_code": 0,
             "outputs_sha256": {c4.APPROVAL: rsha}}  # fmt: skip
    assert c4.approval_provenance_problems([before, after], rsha, argv, url, csha) == []
    assert c4.approval_provenance_problems([before, after], "z" * 64, argv, url, csha)
    assert c4.approval_provenance_problems([before, after], rsha, argv, url, "y" * 64)
    assert c4.approval_provenance_problems([before, after], rsha, argv, "other", csha)
    assert c4.approval_provenance_problems(
        [{**before, "launcher": "x"}, after], rsha, argv, url, csha
    )
    assert c4.approval_provenance_problems(
        [before, {**after, "exit_code": 1}], rsha, argv, url, csha
    )


def test_c4a_approval_record():
    plan = "e" * 64
    c = {"id": 5, "issue_url": "https://api.github.com/repos/klucilla/refute/issues/218",
         "user": {"login": "klucilla"}, "created_at": "t1", "updated_at": "t1",
         "body": f"Text.\nAPPROVE-C4A {plan}\nMore."}  # fmt: skip
    assert ca.record_ok(ca.record("u", c, plan))
    assert not ca.record_ok(ca.record("u", {**c, "updated_at": "t2"}, plan))
    assert not ca.record_ok(ca.record("u", {**c, "user": {"login": "x"}}, plan))
    assert not ca.record_ok(ca.record("u", {**c, "body": f"see APPROVE-C4A {plan} x"}, plan))
    no_t = {k: v for k, v in c.items() if k not in ("created_at", "updated_at")}
    assert not ca.record_ok(ca.record("u", no_t, plan))
    assert json.dumps(ca.record("u", c, plan))  # serializable
