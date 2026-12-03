"""v0.5.19 (#218, #224, block DF): the runner of the lock's L3 and L4
(``docs/validation/v0.5.19/tools/runner19.py``), on synthetic data only: no network (every
fetch, capture and CAOM call is a fake), no light curve, no target list, no F1 call (the scorer
is a fake)."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs" / "validation" / "v0.5.19" / "tools"))

import harness19 as h  # noqa: E402
import runner19 as r  # noqa: E402

from refute.packs.tess.synthetic import sector_times  # noqa: E402

SEED = hashlib.sha256(b"a synthetic runner seed, not a lock").hexdigest()
T0 = dt.datetime(2027, 1, 13, tzinfo=dt.UTC)
CTRL = {"file": "tess2021310001228-s0045-0000000000000001-0216-s_lc.fits",
        "sha256": hashlib.sha256(b"control").hexdigest()}  # fmt: skip


def white(seed: int = 5):
    t = sector_times(2000.0, 2.0, 13.2)
    rng = np.random.default_rng(seed)
    return t, 1.0 + 600e-6 * rng.standard_normal(t.size), np.full(t.size, 600e-6)


def fname(tic: int, sector: int = 110, ts: str = "2026350000000", pipe: str = "0300") -> str:
    return f"tess{ts}-s{sector:04d}-{tic:016d}-{pipe}-s_lc.fits"


# --- L3: parameters, eligibility, frame inputs, lookup ------------------------------------------


def test_the_locked_parameters_are_consistent():
    assert r.quality_bitmask() == 17087  # Manifest R's read.quality_bitmask_value (L3)
    assert list(r.SECTOR_PRIORITY) == sorted(set(r.SECTOR_PRIORITY))
    rel, walk, ext = (r.parse_utc(x) for x in (r.RELEASE_CUTOFF_UTC, r.WALK_CUTOFF_UTC,
                                                 r.EXTENSION_PROPOSED_UTC))  # fmt: skip
    assert rel < walk and ext - walk == dt.timedelta(days=7)
    assert r.PATH == 2 and h.G == 100
    ctrl = r.control_product()
    assert r.sp and h.sc.product_tic_sector(ctrl["file"]) is not None and len(ctrl["sha256"]) == 64


def _ev(through=0, window=10, status=200, lm="Mon, 04 Jan 2027 10:00:00 GMT"):
    return {"caom_through_lock": through, "caom_in_window": window,
            "lc_script": {"status": status, "last_modified": lm}}  # fmt: skip


LOCK, CUT = "2026-12-08T12:00:00Z", r.RELEASE_CUTOFF_UTC


@pytest.mark.parametrize(
    ("drn", "ev", "state"),
    [
        (set(), _ev(), "eligible"),
        ({110}, _ev(), "not eligible"),
        (set(), _ev(through=3), "not eligible"),
        (set(), _ev(window=0), "not eligible"),
        (set(), _ev(window=None), "unresolved"),
        (set(), _ev(through=True), "unresolved"),
        (set(), _ev(lm="Mon, 07 Dec 2026 10:00:00 GMT"), "unresolved"),
        (set(), _ev(status=404, lm=None), "unresolved"),
    ],
)
def test_sector_eligibility(drn, ev, state):
    got = r.sector_eligibility(110, LOCK, CUT, drn, ev)
    assert got["state"] == state and got["eligible"] is (state == "eligible")


def test_caom_count_reads_one_integer_or_none():
    ok = json.dumps({"status": "COMPLETE", "data": [{"Column1": 42}]}).encode()
    n, rec = r.caom_count(110, 61000.0, 61400.0, post=lambda b: ok)
    assert n == 42 and rec["count"] == 42 and rec["request"]["params"]["columns"] == "COUNT_BIG(*)"
    bad = json.dumps({"status": "ERROR", "data": None}).encode()
    assert r.caom_count(110, 0.0, 1.0, post=lambda b: bad)[0] is None


def test_drn_sectors_and_list_versions():
    assert r.drn_sectors(b"<td>DRN 145 Sector 107</td><td>DRN 144 Sector 106</td>") == {106, 107}
    idx = (b'<a href="/wp-content/uploads/all_targets_S110_v1.csv">a</a>'
           b'<a href="https://tess.mit.edu/x/all_targets_S110_v2.csv">b</a>'
           b"<a href='all_targets_S109_v1.csv'>c</a>")  # fmt: skip
    got = r.list_versions(idx)
    assert got[110] == {"url": "https://tess.mit.edu/x/all_targets_S110_v2.csv", "version": 2}
    assert got[109]["url"] == "https://tess.mit.edu/observations/all_targets_S109_v1.csv"


def test_list_tics_reads_only_the_tic_column():
    csv = (b"# Sector 110\n# comment\nTICID,Camera,CCD,Tmag,RA,Dec\n"
           b"000123,1,1,9.0,1,2\nTIC 45,1,2,8,3,4\n")  # fmt: skip
    assert r.list_tics(csv) == [123, 45]
    with pytest.raises(ValueError):
        r.list_tics(b"Camera,CCD\n1,2\n")
    with pytest.raises(ValueError):
        r.list_tics(b"TICID,Camera\nabc,1\n")


def test_lc_lookup_takes_the_greatest_name_of_the_sector_only():
    script = "\n".join(f"curl -C - -L -o {n} https://x/{n}" for n in (
        fname(7, ts="2026350000000"), fname(7, ts="2026360000000"), fname(7, pipe="0400"),
        fname(8, sector=109), fname(9).replace("-s_lc", "-a_fast-lc"))).encode()  # fmt: skip
    assert r.lc_lookup(script, 110) == {7: fname(7, ts="2026360000000")}
    assert r.lc_lookup(script, 109) == {8: fname(8, sector=109)}


class _Resp:
    def __init__(self, data, status=200):
        self.data, self.status = data, status

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def read(self):
        return self.data


def test_capture_retries_inside_its_window_only():
    clock = iter([T0 + dt.timedelta(hours=i) for i in range(10)])
    calls = []

    def opener(url):
        calls.append(url)
        if len(calls) < 3:
            raise OSError("down")
        return _Resp(b"index")

    data, rec = r.capture("https://x", T0, lambda: next(clock), opener=opener, sleep=lambda s: None)
    assert data == b"index" and len(rec["attempts"]) == 3
    assert rec["sha256"] == hashlib.sha256(b"index").hexdigest()
    late = iter([T0 + dt.timedelta(hours=25)])
    data, rec = r.capture("https://x", T0, lambda: next(late), opener=opener, sleep=lambda s: None)
    assert data is None and rec["attempts"][0]["outcome"] == "outside the window"


def test_check_caps_stops_above_80_percent():
    assert r.check_caps({"cpu_s": 0}, {"cpu_s": 100}) is None
    assert r.check_caps({"download_bytes": 4_799_000_000}, {"download_bytes": 2_000_000})
    assert r.check_caps({"cpu_s": 28_800.0}, {"cpu_s": 1.0}).startswith("cap stop: cpu_s")


# --- L4: the walk -------------------------------------------------------------------------------


class World:
    """Fake MAST: product bytes name the class; failures and the control are scripted."""

    def __init__(self, classes: dict[int, str], fail: dict[int, int] | None = None,
                 control_up: bool = True) -> None:  # fmt: skip
        self.classes, self.fail, self.control_up = classes, dict(fail or {}), control_up
        self.fetches: list[str] = []

    def fetch(self, url, chain=None):
        name = url.rsplit("/", 1)[-1]
        self.fetches.append(name)
        if name == CTRL["file"]:
            return (b"control", None, 7) if self.control_up else (None, "transfer failed: X", 0)
        tic = h.sc.product_tic_sector(name)[0]
        if self.fail.get(tic, 0) > 0:
            self.fail[tic] -= 1
            return None, "transfer failed: HTTPError", 0
        data = f"TIC:{tic}:{self.classes[tic]}".encode()
        return data, None, len(data)


@pytest.fixture
def fake_read(monkeypatch):
    def curve(data, bitmask):
        assert bitmask == 17087
        tic, kind = data.decode().split(":")[1:]
        if kind == "garbled":
            raise ValueError("not FITS")
        if kind == "boom":
            raise RuntimeError("a defect")
        return np.array([float(tic)]), np.array([0.0]), np.array([kind])

    def classify(t, f, s):
        kind = str(s[0])
        if kind == "unusable":
            return {"class": None, "A": None, "bins": 0, "reason": "unusable curve"}
        a = {"quiet": 1.0, "active": 5.0, "intermediate": 2.0}[kind]
        return {"class": kind, "A": a, "bins": 30, "reason": None}

    monkeypatch.setattr(r.h, "curve_from_product", curve)
    monkeypatch.setattr(r.h, "classify_curve", classify)


def _setup(tmp_path, classes, missing=(), **kw):
    order = list(classes)
    assigned = dict.fromkeys(order, 110)
    lookup = {110: {t: fname(t) for t in order if t not in missing}}
    fail, up = kw.pop("fail", None), kw.pop("control_up", True)
    world = kw.pop("world", None) or World(classes, fail, up)
    sleeps = []
    clock = kw.pop("clock", None) or (lambda: 0.0)

    def make(now=lambda: T0, **more):
        return r.WalkReader(order=order, assigned=assigned, lookup=lookup, seed=SEED,
                            journal=tmp_path / "walk.jsonl", lc_dir=tmp_path / "lc", bitmask=17087,
                            walk_cutoff_utc=r.WALK_CUTOFF_UTC, now=now, fetcher=world.fetch,
                            sleep=sleeps.append, control=CTRL, clock=clock,
                            **(kw | more))  # fmt: skip

    return order, world, sleeps, make


def _classes(n_quiet=100, extra=None):
    c = {}
    tic = 1000
    for kind in extra or []:
        c[tic] = kind
        tic += 1
    for _ in range(n_quiet):
        c[tic] = "quiet"
        tic += 1
    return c


def test_a_walk_admits_100_quiet_and_journals_every_position(tmp_path, fake_read):
    classes = _classes(extra=["active", "intermediate", "unusable", "garbled"])
    order, world, _s, make = _setup(tmp_path, classes, missing=(1001,))
    rd = make()
    res = r.run_walk(rd, order)
    assert res["stop"] == "quotas full" and len(res["admitted"]["quiet"]) == 100
    assert res["admitted"]["active"] == [1000]
    log = {e["tic"]: e for e in res["log"]}
    assert log[1001]["reason"].startswith("missing product") and log[1001]["class"] is None
    assert log[1003]["reason"] == "unreadable product: ValueError"
    assert log[1002]["reason"] == "unusable curve"
    recs = r.read_jsonl(tmp_path / "walk.jsonl")
    assert [x["position"] for x in recs if x["kind"] == "position"] == list(range(1, 105))
    cached = list((tmp_path / "lc").glob("*.fits"))
    assert len(cached) == 103  # every fetched product, by its SHA-256


def test_unobtainable_after_the_retries_with_the_control_up_is_unreadable(tmp_path, fake_read):
    classes = _classes()
    first = next(iter(classes))
    order, world, sleeps, make = _setup(tmp_path, classes, fail={first: 3})
    res = r.run_walk(make(), order)
    e = res["log"][0]
    assert e["class"] is None and e["reason"] == "unreadable product: transfer failed: HTTPError"
    assert sleeps == list(r.FETCH_WAITS_S) and CTRL["file"] in world.fetches
    assert len(res["admitted"]["quiet"]) == 99 and res["stop"] == "frame exhausted"


def test_an_outage_stops_without_consuming_and_a_resume_reads_the_position(tmp_path, fake_read):
    classes = _classes()
    first = next(iter(classes))
    world = World(classes, fail={first: 3}, control_up=False)
    order, _w, _s, make = _setup(tmp_path, classes, world=world)
    with pytest.raises(h.WalkStop, match="outage"):
        r.run_walk(make(), order)
    recs = r.read_jsonl(tmp_path / "walk.jsonl")
    assert [x["kind"] for x in recs] == ["header", "stop"]
    world.control_up = True
    res = r.run_walk(make(), order)
    assert res["log"][0]["tic"] == first and res["log"][0]["class"] == "quiet"
    assert res["stop"] == "quotas full"


def test_any_other_exception_is_a_walk_stop_never_a_consumed_position(tmp_path, fake_read):
    classes = _classes(extra=["boom"])
    order, _w, _s, make = _setup(tmp_path, classes)
    with pytest.raises(h.WalkStop, match="runner defect: RuntimeError"):
        r.run_walk(make(), order)
    assert [x["kind"] for x in r.read_jsonl(tmp_path / "walk.jsonl")] == ["header"]


def test_a_lookup_defect_or_a_product_above_the_bound_stops(tmp_path, fake_read):
    classes = _classes()
    order, world, _s, make = _setup(tmp_path, classes)
    rd = make()
    rd.lookup = {110: {order[0]: fname(order[1])}}
    with pytest.raises(h.WalkStop, match="lookup defect"):
        r.run_walk(rd, order)
    world2 = World(classes)
    world2.fetch = lambda url, chain=None: (None, "transfer refused: above the declared bound", 9)
    order2, _w, _s2, make2 = _setup(tmp_path / "b", classes, world=world2)
    (tmp_path / "b").mkdir()
    with pytest.raises(h.WalkStop, match="byte bound"):
        r.run_walk(make2(), order2)


def test_the_fifth_consecutive_unreadable_product_stops_unjournaled(tmp_path, fake_read):
    classes = _classes(extra=["garbled"] * 5)
    order, _w, _s, make = _setup(tmp_path, classes)
    with pytest.raises(h.WalkStop, match="consecutive unreadable"):
        r.run_walk(make(), order)
    recs = r.read_jsonl(tmp_path / "walk.jsonl")
    assert sum(x["kind"] == "position" for x in recs) == 4 and recs[-1]["kind"] == "stop"


def test_a_paused_walk_resumes_by_replay_without_reading_again(tmp_path, fake_read):
    classes = _classes(extra=["active", "intermediate"])
    ticks = iter(range(10_000))
    order, world, _s, make = _setup(tmp_path, classes, clock=lambda: float(next(ticks)))
    with pytest.raises(h.WalkStop, match="batch time"):
        r.run_walk(make(batch_seconds=20), order)
    n = sum(x["kind"] == "position" for x in r.read_jsonl(tmp_path / "walk.jsonl"))
    assert 0 < n < len(order)
    before = len(world.fetches)
    late = T0 + dt.timedelta(days=30)  # past the cutoff: the replay still runs
    rd = make(now=lambda: late, batch_seconds=1e9)
    res = r.run_walk(rd, order)
    assert len(world.fetches) == before  # nothing read again
    assert res["stop"] == "walk-completion cutoff" and len(res["log"]) == n
    ref_dir = tmp_path / "ref"
    ref_dir.mkdir()
    order2, _w2, _s2, make2 = _setup(ref_dir, classes)
    full = r.run_walk(make2(), order2)
    assert full["log"][:n] == res["log"]


def test_a_journal_that_disagrees_with_the_order_or_the_header_refuses(tmp_path, fake_read):
    classes = _classes()
    order, _w, _s, make = _setup(tmp_path, classes)
    r.run_walk(make(), order)
    j = tmp_path / "walk.jsonl"
    lines = j.read_text().splitlines()
    rec = json.loads(lines[1])
    rec["tic"] = 1
    j.write_text("\n".join([lines[0], json.dumps(rec), *lines[2:]]) + "\n")
    with pytest.raises(r.JournalError, match="disagrees"):
        make()
    j.write_text(lines[0].replace(SEED, "0" * 64) + "\n")
    with pytest.raises(r.JournalError, match="header"):
        make()
    j.write_bytes(j.read_bytes()[:-1])
    with pytest.raises(r.JournalError, match="torn"):
        make()


def test_a_cap_stop_consumes_no_position(tmp_path, fake_read):
    classes = _classes()
    order, _w, _s, make = _setup(tmp_path, classes)
    with pytest.raises(h.WalkStop, match="cap stop: download_bytes"):
        r.run_walk(make(used_before={"download_bytes": 4_799_999_000}), order)
    assert [x["kind"] for x in r.read_jsonl(tmp_path / "walk.jsonl")] == ["header"]


# --- L4: the measurement ------------------------------------------------------------------------


@pytest.fixture
def panel(tmp_path, monkeypatch):
    curves = {}
    stars = []
    for i, (tic, cls) in enumerate([(11, "quiet"), (12, "quiet"), (13, "active")]):
        t, f, s = white(seed=i + 1)
        data = f"curve-{tic}".encode()
        sha = hashlib.sha256(data).hexdigest()
        curves[data] = (t, f, s)
        (tmp_path / "lc").mkdir(exist_ok=True)
        (tmp_path / "lc" / f"{sha}.fits").write_bytes(data)
        stars.append({"class": cls, "tic": tic, "sector": 110, "file": fname(tic),
                      "product_sha256": sha, "A": 1.0,
                      "manifest": h.size_star(t, f, s, SEED, tic)})  # fmt: skip
    monkeypatch.setattr(r.h, "curve_from_product", lambda data, bm: curves[data])
    return {"schema": r.SCHEMA, "path": 2, "seed": SEED, "bitmask": 17087, "walk_stop": "x",
            "stars": stars}  # fmt: skip


class Scorer:
    def __init__(self, boom_on=None):
        self.calls: dict[float, int] = {}
        self.boom_on = boom_on
        self.n = 0

    def __call__(self, t, f, s, period, t0, dur, mode, sector):
        assert mode == "am2" and sector == 110
        self.n += 1
        if self.boom_on is not None and self.n == self.boom_on:
            raise RuntimeError("crash inside a star")
        return {"state": "pass", "metrics": {"oe5": 0.5}}


def test_a_complete_measurement_scores_every_star_once(tmp_path, panel):
    sc = Scorer()
    j = tmp_path / "m.jsonl"
    assert r.run_measurement(panel, j, tmp_path / "lc", sc) == "done"
    recs = r.read_jsonl(j)
    assert r.measurement_state(panel, recs) == "complete"
    res = r.results_for_decide(panel, recs)
    assert [s["tic"] for s in res["quiet"]] == [11, 12] and [s["tic"] for s in res["active"]] == [
        13
    ]
    assert all(len(s["rows"]) == 40 for c in res.values() for s in c)
    assert r.run_measurement(panel, j, tmp_path / "lc", sc) == "done"
    assert sum(x["kind"] == "rows" for x in r.read_jsonl(j)) == 3  # nothing scored twice
    dec = r.final_decision(panel, r.read_jsonl(j))
    assert dec["measurement"] == "complete" and dec["check"] == "INCONCLUSIVE"  # 2 of 100 quiet
    assert "quiet: short quota (2 of 100 stars)" in dec["inconclusive_reasons"]


def test_a_crash_inside_a_star_never_rescores_it_and_interrupts(tmp_path, panel):
    j = tmp_path / "m.jsonl"
    calls = [2 * sum(sl["evaluable"] for sl in s["manifest"]["slots"]) for s in panel["stars"]]
    assert calls[1] >= 4
    with pytest.raises(RuntimeError):
        r.run_measurement(panel, j, tmp_path / "lc", Scorer(boom_on=calls[0] + 3))  # star 12
    sc = Scorer()
    assert r.run_measurement(panel, j, tmp_path / "lc", sc) == "done"
    recs = r.read_jsonl(j)
    assert sc.n == calls[2]  # only star 13; star 12 is never scored again
    assert r.measurement_state(panel, recs) == "interrupted"
    res = r.results_for_decide(panel, recs)
    assert res["quiet"][1] == {"tic": 12, "rows": []}
    dec = r.final_decision(panel, recs)
    assert dec["classes"]["quiet"]["counts"]["null"]["lost_missing"] == 20
    assert "interrupted measurement" in dec["inconclusive_reasons"]


def test_a_harness_refusal_is_recorded_and_interrupts(tmp_path, panel):
    panel["stars"][0]["manifest"]["curve_input_sha256"] = "0" * 64
    j = tmp_path / "m.jsonl"
    out = r.run_measurement(panel, j, tmp_path / "lc", Scorer())
    assert out.startswith("harness refusal")
    recs = r.read_jsonl(j)
    assert [x["kind"] for x in recs] == ["header", "start", "refused"]
    assert r.measurement_state(panel, recs) == "interrupted"
    assert r.run_measurement(panel, j, tmp_path / "lc", Scorer()) == "done"
    assert r.measurement_state(panel, r.read_jsonl(j)) == "interrupted"


def test_a_pause_that_resumes_unscored_stars_only_is_complete(tmp_path, panel):
    j = tmp_path / "m.jsonl"
    ticks = iter([0.0, 0.0, 0.0, 99.0, 99.0])
    out = r.run_measurement(panel, j, tmp_path / "lc", Scorer(), batch_seconds=10,
                            clock=lambda: next(ticks))  # fmt: skip
    assert out.startswith("batch time")
    assert r.run_measurement(panel, j, tmp_path / "lc", Scorer()) == "done"
    assert r.measurement_state(panel, r.read_jsonl(j)) == "complete"


def test_a_cap_stop_writes_no_start(tmp_path, panel):
    j = tmp_path / "m.jsonl"
    out = r.run_measurement(panel, j, tmp_path / "lc", Scorer(), used_before={"cpu_s": 28_800.5})
    assert out.startswith("cap stop") and [x["kind"] for x in r.read_jsonl(j)] == ["header"]
    assert r.measurement_state(panel, r.read_jsonl(j)) == "not run"
    assert r.final_decision(panel, r.read_jsonl(j))["check"] == "INCONCLUSIVE"


def test_a_tampered_cache_stops_before_the_start_marker(tmp_path, panel):
    (tmp_path / "lc" / f"{panel['stars'][0]['product_sha256']}.fits").write_bytes(b"other")
    out = r.run_measurement(panel, tmp_path / "m.jsonl", tmp_path / "lc", Scorer())
    assert out.startswith("stop: the product of TIC 11")
    assert [x["kind"] for x in r.read_jsonl(tmp_path / "m.jsonl")] == ["header"]


def test_measurement_state_scope_and_integrity(panel):
    rows = [{"slot": 0, "arm": "null", "state": "accepted"}]
    recs = [{"kind": "start", "tic": 11}, {"kind": "rows", "tic": 11, "rows": rows},
            {"kind": "start", "tic": 12}, {"kind": "rows", "tic": 12, "rows": rows}]  # fmt: skip
    assert r.measurement_state(panel, recs) == "interrupted"  # the active star 13 never ran
    assert r.measurement_state(panel, recs, scope="deciding") == "complete"
    assert r.measurement_state(panel, []) == "not run"
    with pytest.raises(r.JournalError):
        r.measurement_state(panel, [*recs, {"kind": "start", "tic": 11}])
    with pytest.raises(ValueError):
        r.measurement_state(panel, recs, scope="quiet")


def test_no_finished_walk_gives_decide_none_and_self_check_rows_are_counted():
    assert r.final_decision(None, [], ["no eligible sector"])["check"] == "INCONCLUSIVE"
    assert r.final_decision(None, [])["check"] == "not run"
    recs = [{"kind": "rows", "tic": 1, "rows": [{"reason": "self-check: x"}, {"reason": "other"},
                                                {"state": "accepted"}]}]  # fmt: skip
    assert r.self_check_rows(recs) == 1


def test_freeze_panel_uses_the_walks_bytes_and_refuses_a_changed_cache(tmp_path, monkeypatch):
    t, f, s = white(seed=3)
    data = b"walk-bytes"
    sha = hashlib.sha256(data).hexdigest()
    (tmp_path / f"{sha}.fits").write_bytes(data)
    monkeypatch.setattr(r.h, "curve_from_product", lambda d, bm: (t, f, s))
    walk_res = {"admitted": {"quiet": [21], "active": []}, "stop": "frame exhausted"}
    pos = [{"tic": 21, "sector": 110, "file": fname(21), "sha256": sha, "A": 1.0}]
    p = r.freeze_panel(walk_res, pos, SEED, tmp_path, 17087)
    assert p["stars"][0]["manifest"]["curve_input_sha256"] == h.sp.input_sha256(t, f, s)
    (tmp_path / f"{sha}.fits").write_bytes(b"changed")
    with pytest.raises(h.HarnessRefused):
        r.freeze_panel(walk_res, pos, SEED, tmp_path, 17087)
