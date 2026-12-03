"""v0.5.19 (#218, #224, block DD): the harness of the charter's section 3
(``docs/validation/v0.5.19/tools/harness19.py``), on synthetic data only: no network, no light
curve, no target list, no F1 call except the frozen oracle's on one synthetic star (the scorer is
injected; the port is never imported here)."""

from __future__ import annotations

import hashlib
import math
import re
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs" / "validation" / "v0.5.19" / "tools"))

import harness19 as h  # noqa: E402

from refute.packs.tess.synthetic import sector_times  # noqa: E402

SEED = hashlib.sha256(b"a synthetic test seed, not a lock").hexdigest()
SIGMA0 = 600e-6
SPEC = ROOT / "docs" / "plans" / "v0.5.17-gates-spec.md"
POOL_RULE = ROOT / "docs" / "plans" / "v0.5.17-pool-rule.md"
CHARTER = ROOT / "docs" / "plans" / "v0.5.19-charter.md"


def white(seed: int = 5, n_days: float = 13.2, amplitude: float = 0.0, err: float = SIGMA0):
    t = sector_times(2000.0, 2.0, n_days)
    rng = np.random.default_rng(seed)
    f = 1.0 + SIGMA0 * rng.standard_normal(t.size)
    f += amplitude * np.sin(2.0 * np.pi * (t - 2000.0) / 1.7)
    return t, f, np.full(t.size, err)


def flat(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"\n>\s*", " ", text))


# --- the frozen texts and the pinned code -------------------------------------------------------


def test_the_reused_files_are_pinned_and_unchanged():
    assert h.pinned_problems() == []
    tampered = dict(h.PINNED)
    first = next(iter(tampered))
    tampered[first] = "0" * 64
    assert any(p.startswith(first) for p in h.pinned_problems(tampered))
    assert h.pinned_problems({"docs/validation/v0.5.19/tools/nothing.py": "0" * 64})


def test_the_gate_numbers_are_the_frozen_specs():
    text = flat(SPEC.read_text(encoding="utf-8"))
    for phrase in (
        "G = 100 distinct stars, m = 20 contrast slots each (slot IDs 0 through 19",
        "N = 2,000 planned rows.",
        "**c_N = 17**",
        "adding **2.00 × σ_ref** (D = 2.00) to the designated deeper parity",
        "**c_R = 61**",
        "**c_L = 199**",
    ):
        assert phrase in text, phrase
    assert (h.G, h.M, h.N, h.C_N, h.D, h.C_R, h.C_L) == (100, 20, 2000, 17, 2.00, 61, 199)


def test_the_frozen_files_match_the_charters_abbreviated_hashes():
    charter = CHARTER.read_text(encoding="utf-8")
    for path in (SPEC, POOL_RULE):
        got = hashlib.sha256(path.read_bytes()).hexdigest()
        m = re.search(rf"`{re.escape(path.name)}`[^`]*`([0-9a-f]{{8}})…([0-9a-f]{{4}})`", charter)
        assert m, path.name
        assert got.startswith(m.group(1)) and got.endswith(m.group(2))


def test_the_class_thresholds_are_the_pool_rules():
    text = flat(POOL_RULE.read_text(encoding="utf-8"))
    assert "A finite A below 1.5 is quiet, a finite A of at least 3 is active" in text
    assert (h.QUIET_BELOW, h.ACTIVE_FROM) == (1.5, 3.0)


def test_the_harness_never_imports_the_port():
    src = (ROOT / "docs/validation/v0.5.19/tools/harness19.py").read_text(encoding="utf-8")
    assert "f1_c5" not in src and "screen_d5" not in src


# --- the pool -----------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("raw", "tic"), [("TIC 000123", 123), ("000123", 123), ("TIC123", 123), (" 77 ", 77), (5, 5)]
)
def test_canonical_tic(raw, tic):
    assert h.canonical_tic(raw) == tic


@pytest.mark.parametrize("raw", ["", "abc", "0", "000", "-5", "12.5", "tic 12", "TIC", True, -3])
def test_a_non_tic_is_refused(raw):
    with pytest.raises(ValueError):
        h.canonical_tic(raw)


def test_pool_seed_is_the_sha256_of_the_lowercase_commit():
    commit = "AbCdEf0123456789abcdef0123456789ABCDEF01"
    want = hashlib.sha256(commit.lower().encode("utf-8")).hexdigest()
    assert h.pool_seed(commit) == want == h.pool_seed(commit.lower())
    text = flat(POOL_RULE.read_text(encoding="utf-8"))
    assert "lowercase SHA-256 hex digest of the UTF-8 lowercase lock commit ID" in text
    for bad in ("", "abc", commit[:-1], commit + "0", "g" * 40, None, commit + "\n", " " + commit):
        with pytest.raises(ValueError):
            h.pool_seed(bad)


def test_walk_order_sorts_by_the_hash_of_seed_slash_tic():
    tics = [9, 300, 41, 1000007, 12]
    got = h.walk_order(SEED, [f"TIC {t:010d}" for t in tics])
    want = sorted(tics, key=lambda t: hashlib.sha256(f"{SEED}/{t}".encode()).hexdigest())
    assert got == want
    assert h.order_key(SEED, 41) == (hashlib.sha256(f"{SEED}/41".encode()).hexdigest(), 41)


def test_walk_order_breaks_hash_ties_by_numeric_tic(monkeypatch):
    monkeypatch.setattr(h, "order_key", lambda seed, t: ("tie", t))
    assert h.walk_order(SEED, [30, 4, 200]) == [4, 30, 200]


def test_walk_order_refuses_a_duplicate_or_a_bad_seed():
    with pytest.raises(ValueError):
        h.walk_order(SEED, [5, "TIC 0005"])
    with pytest.raises(ValueError):
        h.walk_order(SEED.upper(), [5])
    with pytest.raises(ValueError):
        h.walk_order(SEED + "\n", [5])  # a trailing newline would change every digest
    # a TIC is stripped and canonicalized to an integer, so surrounding space never reaches a digest
    assert h.walk_order(SEED, ["TIC 5\n", 7]) == h.walk_order(SEED, [5, 7])


def test_the_frame_takes_each_tic_once_at_its_earliest_sector():
    lists = {91: ["TIC 1", "2", "3"], 92: ["0002", "4", "5"], 95: ["TIC 1", "6"]}
    got = h.build_frame(lists, [91, 92, 95], excluded=[3, "TIC 0005"])
    assert got["assigned"] == {1: 91, 2: 91, 4: 92, 6: 95}
    assert got["counts"] == {"rows": 8, "excluded": 2, "later_duplicates": 2, "eligible": 4}


@pytest.mark.parametrize("priority", [[92, 91, 95], [91, 91, 92, 95], [91, 92]])
def test_the_frame_refuses_a_bad_priority(priority):
    with pytest.raises(ValueError):
        h.build_frame({91: [1], 92: [2], 95: [3]}, priority, [])


def test_classify_curve_quiet_intermediate_active_and_unusable():
    assert h.classify_curve(*white(seed=1))["class"] == "quiet"
    mid = h.classify_curve(*white(seed=2, amplitude=1.9e-4))
    assert mid["class"] == "intermediate" and 1.5 <= mid["A"] < 3.0
    assert h.classify_curve(*white(seed=3, amplitude=1e-3))["class"] == "active"
    t, f, s = white(seed=4)
    short = h.classify_curve(t[:300], f[:300], s[:300])
    assert short["class"] is None and short["reason"] == "unusable curve"


def _reader(classes: dict):
    def read(tic):
        cls = classes[tic]
        if cls == "boom":
            raise OSError("unreadable")
        return {"class": cls, "A": None, "reason": None if cls else "unusable curve"}

    return read


def test_walk_path_1_admits_the_first_quota_of_each_class_and_stops_when_both_are_full():
    order = list(range(1, 13))
    classes = {1: "quiet", 2: "intermediate", 3: "quiet", 4: "quiet", 5: None, 6: "active"}
    classes |= {7: "boom", 8: "active", 9: "quiet", 10: "active", 11: "active", 12: "quiet"}
    got = h.walk(order, _reader(classes), path=1, cutoff_reached=lambda: False, quota=2)
    assert got["admitted"] == {"quiet": [1, 3], "active": [6, 8]}
    assert got["walked"] == [1, 2, 3, 4, 5, 6, 7, 8]
    assert got["stop"] == "quotas full" and got["shortfall"] == {} and got["deciding_short"] == []
    by_tic = {e["tic"]: e for e in got["log"]}
    assert "admitted" not in by_tic[4]  # a full class consumes the position without admission
    assert by_tic[7]["reason"] == "read failed: OSError" and by_tic[7]["class"] is None
    assert [e["position"] for e in got["log"]] == list(range(1, 9))


def test_walk_path_2_stops_at_the_quiet_quota():
    classes = {1: "active", 2: "quiet", 3: "active", 4: "quiet", 5: "quiet"}
    got = h.walk([1, 2, 3, 4, 5], _reader(classes), path=2, cutoff_reached=lambda: False, quota=2)
    assert got["admitted"] == {"quiet": [2, 4], "active": [1, 3]}
    assert got["walked"] == [1, 2, 3, 4] and got["stop"] == "quotas full"
    assert got["deciding_short"] == []


def test_walk_stops_at_the_cutoff_or_the_frame_and_reports_the_shortfall():
    classes = {1: "quiet", 2: "active", 3: "quiet"}
    calls = iter([False, False, True])
    got = h.walk([1, 2, 3], _reader(classes), path=1, cutoff_reached=lambda: next(calls), quota=2)
    assert got["walked"] == [1, 2] and got["stop"] == "walk-completion cutoff"
    assert got["shortfall"] == {"quiet": 1, "active": 1}
    assert got["deciding_short"] == ["active", "quiet"]
    got = h.walk([1, 2, 3], _reader(classes), path=2, cutoff_reached=lambda: False, quota=3)
    assert got["stop"] == "frame exhausted" and got["deciding_short"] == ["quiet"]


def test_a_walk_stop_from_the_reader_or_the_cutoff_propagates():
    """A deadline, cap or integrity stop is never consumed as a failed read."""

    def read(tic):
        if tic == 2:
            raise h.WalkStop("cap reached")
        return {"class": "quiet", "A": None, "reason": None}

    with pytest.raises(h.WalkStop, match="cap reached"):
        h.walk([1, 2, 3], read, path=1, cutoff_reached=lambda: False, quota=5)

    def cutoff():
        raise h.WalkStop("integrity")

    with pytest.raises(h.WalkStop, match="integrity"):
        h.walk([1], _reader({1: "quiet"}), path=1, cutoff_reached=cutoff)


def test_walk_requires_a_path_and_refuses_a_repeated_tic_or_an_unknown_class():
    read = _reader({1: "quiet", 2: "odd"})
    with pytest.raises(TypeError):
        h.walk([1], read, cutoff_reached=lambda: False)  # no default path
    for path in (0, 3, True, "1"):
        with pytest.raises(ValueError):
            h.walk([1], read, path=path, cutoff_reached=lambda: False)
    with pytest.raises(ValueError):
        h.walk([1, "TIC 01"], read, path=1, cutoff_reached=lambda: False)
    with pytest.raises(ValueError):
        h.walk([2], read, path=1, cutoff_reached=lambda: False)


# --- the panel ----------------------------------------------------------------------------------


def test_slot_seed_is_manifest_rs_rule_with_this_phases_seed_and_id():
    text = f"{SEED}/v0519-f1c5-confirm/123/7"
    assert h.slot_seed(SEED, "TIC 0123", 7) == int(
        hashlib.sha256(text.encode("ascii")).hexdigest()[:16], 16
    )
    assert h.slot_seed(SEED, 123, 7) != h.sp.slot_seed(SEED, 123, 7)  # not v0.5.13's ID
    for slot in (-1, 20, True):
        with pytest.raises(ValueError):
            h.slot_seed(SEED, 123, slot)


def test_sigma_ref_is_the_term_of_manifest_rs_red_control():
    t, f, s = white(seed=7)
    geo = h.sp.draw_geometry(t, h.slot_seed(SEED, 1, 0))
    ref = h.sp.reference_terms(t, f, s, geo["period_days"], geo["t0_btjd"])
    depths = h.sp.slot_depths(ref, 12.5, "odd")
    d = depths["mean_depth"]
    assert math.isclose(depths["arms"]["red"]["odd"] - d, h.sp.CONTROL_SIGMA * h.sigma_ref(ref))
    assert math.isnan(h.sigma_ref(ref | {"w_odd": 0.0}))
    assert math.isnan(h.sigma_ref(ref | {"sigma_r2": math.nan}))


def test_size_star_builds_the_null_and_r_a_arms_on_manifest_rs_bands():
    t, f, s = white(seed=9)
    star = h.size_star(t, f, s, SEED, "TIC 42")
    assert star["tic"] == 42 and [r["slot"] for r in star["slots"]] == list(range(20))
    assert star["curve_input_sha256"] == h.sp.input_sha256(t, f, s)
    for row in star["slots"]:
        slot = row["slot"]
        assert row["seed"] == h.slot_seed(SEED, 42, slot)
        assert row["target_snr"] == (12.5 if slot < 17 else 22.5)
        assert row["deeper"] == ("odd" if slot % 2 == 0 else "even")
        assert row["evaluable"], row.get("loss")
        g = row["geometry"]
        assert g == h.sp.draw_geometry(t, row["seed"])
        ref = h.sp.reference_terms(t, f, s, g["period_days"], g["t0_btjd"])
        assert row["reference"] == ref and row["sigma_ref"] == h.sigma_ref(ref)
        b = row["target_snr"] * row["sigma_ref"]
        other = "even" if row["deeper"] == "odd" else "odd"
        assert row["arms"]["null"] == {"odd": b, "even": b}
        assert row["arms"]["red"][other] == b
        assert row["arms"]["red"][row["deeper"]] == b + 2.00 * row["sigma_ref"]
        for arm in ("null", "red"):
            f_in = h.sp.inject(t, f, g["period_days"], g["t0_btjd"], row["arms"][arm])
            assert row["input_sha256"][arm] == h.sp.input_sha256(t, f_in, s)


def test_size_star_losses_exhausted_invalid_depth_and_missing_reference(monkeypatch):
    t, f, s = white(seed=11, n_days=1.0)
    short = h.size_star(t[: t.size // 2], f[: t.size // 2], s[: t.size // 2], SEED, 5)
    assert {r["loss"] for r in short["slots"]} == {"exhausted geometry"}
    t, f, s = white(seed=12, err=0.5)
    noisy = h.size_star(t, np.ones(t.size), s, SEED, 6)
    assert {r["loss"] for r in noisy["slots"]} == {"invalid depth"}
    assert all(r["common_depth"] > 0 for r in noisy["slots"])
    t, f, s = white(seed=13)
    nan_ref = dict.fromkeys(h.sp.REF_TERMS, math.nan) | {"red_bins": 0}
    monkeypatch.setattr(h.sp, "reference_terms", lambda *a: dict(nan_ref))
    missing = h.size_star(t, f, s, SEED, 7)
    assert {r["loss"] for r in missing["slots"]} == {"missing sizing reference"}


def test_a_fixed_manifest_r_geometry_and_input_hash():
    """Fixed values (computed once by `.cache/v0519dd/golden.py` against the pinned s3_panel.py and
    pasted), so that a drift in the reused helpers cannot hide behind a test that calls them. The
    period and epoch go through `log` and `exp`, so they are compared within 4 ULPs (a platform's
    libm may differ by one); the discrete fields are exact; the hashed input uses exact arithmetic
    only (no libm call), so its bytes are the same on every platform."""
    t = sector_times(2000.0, 2.0, 13.2)
    seed = int(hashlib.sha256(b"v0519 fixture").hexdigest()[:16], 16)
    assert seed == 7926257428808241151
    geo = h.sp.draw_geometry(t, seed)
    assert abs(geo.pop("period_days") - 1.750362482226262) <= 4 * math.ulp(1.750362482226262)
    assert abs(geo.pop("t0_btjd") - 2000.4011503770541) <= 4 * math.ulp(2000.4011503770541)
    assert geo == {"draws": 1, "exhausted": False, "good_epochs_odd": 8, "good_epochs_even": 8}
    tt = 2000.0 + np.arange(4000) * (2.0 / 1440.0)
    f = 1.0 + 1e-4 * ((np.arange(4000) % 7) - 3.0)
    s = np.full(4000, 6e-4)
    f_in = h.sp.inject(tt, f, 1.5, 2000.4, {"odd": 0.0125, "even": 0.0025})
    assert int(h.sp.in_box(tt, 1.5, 2000.4).sum()) == 300
    want = "3eb8873fe6eb7d6b77a05602baa717fbc087c3f50167bb7b958bbdc1453da562"
    assert h.sp.input_sha256(tt, f_in, s) == want


def _at_ceiling(target):
    """The largest sigma_ref whose red depth, as the harness computes it, is exactly 0.20, and the
    next float above it."""
    x = 0.2 / (target + 2.0)
    for _ in range(64):
        red = target * x + 2.0 * x
        if red == 0.2:
            break
        x = np.nextafter(x, np.inf if red < 0.2 else -np.inf)
    else:
        pytest.fail("no float gives exactly 0.20")
    y = np.nextafter(x, np.inf)
    while target * y + 2.0 * y == 0.2:
        x, y = y, np.nextafter(y, np.inf)
    return float(x), float(y)


@pytest.mark.parametrize(("target", "deeper"), [(12.5, "odd"), (22.5, "even")])
def test_the_depth_ceiling_is_inclusive_at_exactly_0_20(target, deeper):
    x, y = _at_ceiling(target)
    got = h.slot_arms(x, target, deeper)
    assert got["evaluable"] and got["arms"]["red"][deeper] == 0.2
    assert h.slot_arms(y, target, deeper)["loss"] == "invalid depth"


def test_slot_arms_valid_depth_boundary():
    assert h.slot_arms(0.2 / 14.5 * (1 - 1e-9), 12.5, "odd")["evaluable"]
    assert h.slot_arms(0.2 / 14.5 * (1 + 1e-9), 12.5, "odd")["loss"] == "invalid depth"
    assert h.slot_arms(0.2 / 24.5 * (1 - 1e-9), 22.5, "even")["evaluable"]
    assert h.slot_arms(0.2 / 24.5 * (1 + 1e-9), 22.5, "even")["loss"] == "invalid depth"
    assert h.slot_arms(0.0, 12.5, "odd")["loss"] == "missing sizing reference"
    assert h.slot_arms(math.inf, 12.5, "odd")["loss"] == "missing sizing reference"


# --- the scoring --------------------------------------------------------------------------------


def test_the_scorer_gets_the_injected_undetrended_flux_in_am2_with_the_sector():
    t, f, s = white(seed=15)
    star = h.size_star(t, f, s, SEED, 8)
    star["slots"][3] = star["slots"][3] | {"evaluable": False, "loss": "invalid depth"}
    calls = []
    script = iter(["pass", "fail", "not_assessed"] * 20)

    def scorer(tt, ff, ss, period, t0, duration, mode, sector):
        calls.append((tt, ff, ss, period, t0, duration, mode, sector))
        state = next(script)
        return {"state": state, "reason": "stub", "metrics": {"oe5": 1.0}}

    rows = h.score_star(t, f, s, 27, star, scorer)
    assert len(rows) == 40 and len(calls) == 38  # the harness loss is never scored
    k = 0
    for row in star["slots"]:
        if not row["evaluable"]:
            continue
        g = row["geometry"]
        for arm in ("null", "red"):
            tt, ff, ss, period, t0, duration, mode, sector = calls[k]
            k += 1
            assert tt is t and ss is s
            assert np.array_equal(ff, h.sp.inject(t, f, g["period_days"], g["t0_btjd"],
                                                  row["arms"][arm]))  # fmt: skip
            assert (period, t0) == (g["period_days"], g["t0_btjd"])
            assert (duration, mode, sector) == (2.5 / 24.0, "am2", 27)
    lost = [r for r in rows if r["state"] == "lost"]
    assert {r["source"] for r in lost} == {"harness", "F1"}
    assert [r for r in rows if r["slot"] == 3] == [
        {"slot": 3, "arm": "null", "state": "lost", "source": "harness", "reason": "invalid depth"},
        {"slot": 3, "arm": "red", "state": "lost", "source": "harness", "reason": "invalid depth"},
    ]
    assert {r["state"] for r in rows} == {"accepted", "rejected", "lost"}


def test_score_star_refuses_a_changed_curve_or_input_before_any_call():
    t, f, s = white(seed=17)
    star = h.size_star(t, f, s, SEED, 9)
    calls = []

    def scorer(*a, **k):
        calls.append(1)
        return {"state": "pass"}

    with pytest.raises(h.HarnessRefused):
        h.score_star(t, f * (1 + 1e-12), s, 1, star, scorer)
    star["slots"][0]["input_sha256"]["null"] = "0" * 64
    with pytest.raises(h.HarnessRefused):
        h.score_star(t, f, s, 1, star, scorer)
    assert calls == []
    with pytest.raises(ValueError):
        h.score_star(t, f, s, 1, h.size_star(t, f, s, SEED, 9), lambda *a, **k: {"state": "x"})


def test_score_star_with_the_frozen_oracle_on_two_slots():
    """The scorer's interface is correction 5's: the oracle scores a synthetic star's rows."""
    sys.path.insert(0, str(ROOT / "docs" / "validation" / "v0.5.18" / "tools"))
    import f1c5  # noqa: PLC0415

    t, f, s = white(seed=19)
    star = h.size_star(t, f, s, SEED, 10)
    star["slots"] = star["slots"][:2]
    rows = h.score_star(t, f, s, 1, star, f1c5.f1c5)
    assert len(rows) == 4
    assert all(r["state"] in ("accepted", "rejected") for r in rows), rows
    assert all(math.isfinite(r["oe5"]) for r in rows)


# --- the gate count -----------------------------------------------------------------------------


def _stars(n, tic0, null=(0, 0), red=(61, 0), drop=None):
    """n stars; per arm (rejected, lost) spread over the class's rows in order."""
    stars = []
    states = {}
    for arm, (rej, lost) in (("null", null), ("red", red)):
        states[arm] = ["rejected"] * rej + ["lost"] * lost
    for i in range(n):
        rows = []
        for arm in ("null", "red"):
            for slot in range(20):
                j = i * 20 + slot
                st = states[arm][j] if j < len(states[arm]) else "accepted"
                row = {"slot": slot, "arm": arm, "state": st}
                if st == "lost":
                    row |= {"source": "F1", "reason": "stub"}
                if drop and (i, slot, arm) in drop:
                    continue
                rows.append(row)
        stars.append({"tic": tic0 + i, "rows": rows})
    return stars


def _panel(quiet=None, active=None):
    return {"quiet": quiet or _stars(100, 1), "active": active or _stars(100, 10_001)}


def test_a_filled_passing_panel_passes_under_both_paths():
    for path in (1, 2):
        got = h.decide(_panel(), path=path, measurement="complete")
        assert got["check"] == "pass" and got["inconclusive_reasons"] == []
        q = got["classes"]["quiet"]
        assert q["counts"]["null"]["planned"] == 2000 and q["counts"]["red"]["rejected"] == 61


@pytest.mark.parametrize(("rej", "gate"), [(17, "pass"), (18, "fail")])
def test_null_boundary_17_18(rej, gate):
    got = h.decide(_panel(quiet=_stars(100, 1, null=(rej, 0))), path=1, measurement="complete")
    assert got["classes"]["quiet"]["gates"]["null"] == gate
    assert got["check"] == ("pass" if gate == "pass" else "fail")


@pytest.mark.parametrize(("rej", "gate"), [(61, "pass"), (60, "fail")])
def test_red_boundary_60_61(rej, gate):
    got = h.decide(_panel(active=_stars(100, 10_001, red=(rej, 0))), path=1, measurement="complete")
    assert got["classes"]["active"]["gates"]["red"] == gate


def test_a_lost_red_row_is_never_a_rejection():
    stars = _stars(100, 1, red=(60, 1))
    got = h.decide(_panel(quiet=stars), path=1, measurement="complete")
    red = got["classes"]["quiet"]["counts"]["red"]
    assert red["rejected"] == 60 and red["lost"] == 1 and red["lost_f1"] == 1
    assert got["classes"]["quiet"]["gates"]["red"] == "fail" and got["check"] == "fail"


@pytest.mark.parametrize(("null_lost", "red_lost", "gate"),
                         [(199, 199, "pass"), (200, 0, "fail"), (0, 200, "fail")])  # fmt: skip
def test_coverage_boundary_199_200_in_each_arm(null_lost, red_lost, gate):
    stars = _stars(100, 1, null=(0, null_lost), red=(61, red_lost))
    got = h.decide(_panel(quiet=stars), path=1, measurement="complete")
    assert got["classes"]["quiet"]["gates"]["coverage"] == gate


def test_a_row_lost_in_one_arm_only_counts_in_that_arm():
    got = h.decide(_panel(quiet=_stars(100, 1, null=(0, 1))), path=1, measurement="complete")
    c = got["classes"]["quiet"]["counts"]
    assert (c["null"]["lost"], c["red"]["lost"]) == (1, 0)
    assert (c["null"]["assessed"], c["red"]["assessed"]) == (1999, 2000)


def test_zero_assessed_null_rows_are_inconclusive_never_a_pass():
    got = h.decide(_panel(quiet=_stars(100, 1, null=(0, 2000))), path=2, measurement="complete")
    assert got["classes"]["quiet"]["gates"]["null"] == "INCONCLUSIVE"
    assert got["check"] == "INCONCLUSIVE"
    assert "quiet null: zero assessed rows" in got["inconclusive_reasons"]


def test_zero_assessed_red_rows_make_the_check_inconclusive():
    got = h.decide(_panel(quiet=_stars(100, 1, red=(0, 2000))), path=2, measurement="complete")
    assert got["classes"]["quiet"]["gates"]["red"] == "fail"
    assert got["check"] == "INCONCLUSIVE"


def test_a_short_deciding_quota_is_inconclusive():
    got = h.decide(_panel(quiet=_stars(99, 1)), path=2, measurement="complete")
    assert got["check"] == "INCONCLUSIVE"
    assert got["inconclusive_reasons"] == ["quiet: short quota (99 of 100 stars)"]
    got = h.decide(_panel(active=_stars(99, 10_001)), path=1, measurement="complete")
    assert got["check"] == "INCONCLUSIVE"


def test_path_2_reports_the_active_class_without_deciding_on_it():
    active = _stars(37, 10_001, null=(400, 0), red=(0, 0))
    got = h.decide(_panel(active=active), path=2, measurement="complete")
    assert got["check"] == "pass"
    a = got["classes"]["active"]
    assert a["role"] == "descriptive" and a["stars"] == 37
    assert a["counts"]["null"]["planned"] == 740 and a["gates"]["null"] == "fail"
    got = h.decide(
        _panel(active=_stars(100, 10_001, null=(400, 0))), path=1, measurement="complete"
    )
    assert got["check"] == "fail" and got["deciding_gates_not_passed"] == ["active null"]


def test_an_interrupted_measurement_or_an_upstream_cause_is_inconclusive():
    got = h.decide(_panel(), path=1, measurement="interrupted")
    assert got["check"] == "INCONCLUSIVE" and got["measurement"] == "interrupted"
    got = h.decide(_panel(), path=1, measurement="complete", upstream_inconclusive=["no sector"])
    assert got["check"] == "INCONCLUSIVE" and got["inconclusive_reasons"] == ["no sector"]
    with pytest.raises(ValueError):
        h.decide(_panel(), path=1, measurement="never")


def test_a_measurement_not_run_has_no_gates_and_keeps_its_counts():
    """Charter section 5: measurement `not run` is recorded apart from the check; the check is
    INCONCLUSIVE for an upstream cause or a short deciding quota."""
    empty = {"quiet": [{"tic": t, "rows": []} for t in range(1, 101)],
             "active": [{"tic": t, "rows": []} for t in range(10_001, 10_101)]}  # fmt: skip
    # a pending stop: no walk yet, no cause established
    got = h.decide(None, path=1, measurement="not run")
    assert (got["check"], got["walk"], got["inconclusive_reasons"]) == ("not run", "none", [])
    assert all(got["classes"][c] | {"role": None} == {"stars": None, "role": None, "counts": None,
               "gates": None} for c in h.CLASSES)  # fmt: skip
    # an unresolved frame before any walk
    got = h.decide(None, path=2, measurement="not run", upstream_inconclusive=["unresolved frame"])
    assert got["check"] == "INCONCLUSIVE" and got["inconclusive_reasons"] == ["unresolved frame"]
    assert all(got["classes"][c]["gates"] is None for c in h.CLASSES)
    # a finished walk that admitted no star
    got = h.decide({}, path=1, measurement="not run")
    assert got["check"] == "INCONCLUSIVE" and got["walk"] == "finished"
    assert got["inconclusive_reasons"] == ["quiet: short quota (0 of 100 stars)",
                                           "active: short quota (0 of 100 stars)"]  # fmt: skip
    assert all(got["classes"][c]["gates"] is None for c in h.CLASSES)
    got = h.decide({}, path=1, measurement="not run", upstream_inconclusive=["no eligible sector"])
    assert got["measurement"] == "not run" and got["check"] == "INCONCLUSIVE"
    assert got["inconclusive_reasons"][0] == "no eligible sector"
    assert all(got["classes"][c]["gates"] is None for c in h.CLASSES)
    assert got["deciding_gates_not_passed"] == []
    for measurement in ("complete", "interrupted"):
        with pytest.raises(ValueError):
            h.decide(None, path=1, measurement=measurement)
    short = {"quiet": empty["quiet"][:42], "active": empty["active"]}
    got = h.decide(short, path=2, measurement="not run")
    assert got["check"] == "INCONCLUSIVE"
    assert got["inconclusive_reasons"] == ["quiet: short quota (42 of 100 stars)"]
    assert got["classes"]["quiet"]["counts"]["null"]["planned"] == 42 * 20
    assert got["classes"]["active"]["stars"] == 100
    got = h.decide(empty, path=1, measurement="not run")
    assert got["check"] == "not run" and got["inconclusive_reasons"] == []
    assert got["classes"]["quiet"]["counts"]["red"]["planned"] == 2000
    assert got["classes"]["quiet"]["counts"]["red"]["lost_missing"] == 2000
    assert all(got["classes"][c]["gates"] is None for c in h.CLASSES)


def _red_panel(rej):
    return _panel(quiet=_stars(100, 1, red=(rej, 0)))


RED_CASES = [(1, 61, "pass"), (1, 60, "fail"), (2, 61, "pass"), (2, 60, "fail")]
COVERAGE_CASES = [(1, 199, "pass"), (1, 200, "fail"), (2, 199, "pass"), (2, 200, "fail")]


@pytest.mark.parametrize(("path", "rej", "check"), RED_CASES)
def test_the_aggregate_check_at_the_red_boundary(path, rej, check):
    got = h.decide(_red_panel(rej), path=path, measurement="complete")
    assert got["check"] == check
    assert got["deciding_gates_not_passed"] == ([] if check == "pass" else ["quiet red"])


@pytest.mark.parametrize(("path", "lost", "check"), COVERAGE_CASES)
def test_the_aggregate_check_at_the_coverage_boundary(path, lost, check):
    stars = _stars(100, 1, null=(0, lost), red=(61, lost))
    got = h.decide(_panel(quiet=stars), path=path, measurement="complete")
    assert got["check"] == check
    assert got["deciding_gates_not_passed"] == ([] if check == "pass" else ["quiet coverage"])


def test_a_missing_row_is_lost_and_a_harness_loss_is_counted_apart():
    stars = _stars(100, 1, drop={(0, 0, "null")})
    stars[1]["rows"][0] = {"slot": 0, "arm": "null", "state": "lost", "source": "harness",
                           "reason": "invalid depth"}  # fmt: skip
    got = h.decide(_panel(quiet=stars), path=1, measurement="complete")
    c = got["classes"]["quiet"]["counts"]["null"]
    assert (c["lost_missing"], c["lost_harness"], c["lost_f1"], c["lost"]) == (1, 1, 0, 2)


def test_decide_refuses_duplicates_unknowns_and_an_overfull_class():
    stars = _stars(100, 1)
    stars[0]["rows"].append(dict(stars[0]["rows"][0]))
    with pytest.raises(ValueError):
        h.decide(_panel(quiet=stars), path=1, measurement="complete")
    with pytest.raises(ValueError):
        h.decide(_panel(active=_stars(100, 1)), path=1, measurement="complete")  # same TICs
    with pytest.raises(ValueError):
        h.decide(_panel(quiet=_stars(101, 1)), path=1, measurement="complete")
    stars = _stars(100, 1)
    stars[0]["rows"][0] = stars[0]["rows"][0] | {"state": "weird"}
    with pytest.raises(ValueError):
        h.decide(_panel(quiet=stars), path=1, measurement="complete")
    with pytest.raises(ValueError):
        h.decide({"quiet": [], "intermediate": []}, path=1, measurement="complete")
    with pytest.raises(TypeError):
        h.decide(_panel(), measurement="complete")  # no default path
    for path in (0, 3, True):
        with pytest.raises(ValueError):
            h.decide(_panel(), path=path, measurement="complete")
