"""v0.5.19 (#218, #224, block DF): the runner of the lock's L3 and L4
(``docs/validation/v0.5.19/tools/runner19.py``), on synthetic data only: no network (every
fetch, capture, HEAD, CAOM and GitHub call is a fake), no light curve, no target list, no F1 call
(the scorer is a fake)."""

from __future__ import annotations

import datetime as dt
import functools
import hashlib
import json
import sys
import urllib.parse
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs" / "validation" / "v0.5.19" / "tools"))

import harness19 as h  # noqa: E402
import runner19 as r  # noqa: E402

from refute.packs.tess.synthetic import sector_times  # noqa: E402

SEED = hashlib.sha256(b"a synthetic runner seed, not a lock").hexdigest()
T0 = dt.datetime(2027, 1, 12, 1, tzinfo=dt.UTC)
CTRL = {"file": "tess2021310001228-s0045-0000000000000001-0216-s_lc.fits",
        "sha256": hashlib.sha256(b"control").hexdigest()}  # fmt: skip
LC = "1" * 40
LOCK = {"timestamp_utc": "2026-12-08T12:00:00Z", "run_id": 5, "head_sha": LC, "lock_commit": LC}
CUT = r.RELEASE_CUTOFF_UTC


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


def _ev(sector=110, lock=LOCK, counts=None, status=200, lm="Mon, 04 Jan 2027 10:00:00 GMT",
        other=None):  # fmt: skip
    counts = {"through_lock": 0, "in_window": 10, "after_cutoff": 2, "population": 12} | (
        counts or {})  # fmt: skip
    ev = {}
    got = r.utc_text(T0)
    for name, (lo, hi) in r.eligibility_queries(sector, lock["timestamp_utc"], CUT).items():
        ev[name] = {"request": r.caom_request(other or sector, lo, hi), "count": counts[name],
                    "url": r.CAOM_URL, "retrieved_utc": got,
                    "response_sha256": "a" * 64}  # fmt: skip
    ev["lc_script"] = {"status": status, "last_modified": lm, "retrieved_utc": got,
                       "url": r.LC_SCRIPT_URL.format(sector=sector)}  # fmt: skip
    return ev


def _ev_with(name, **over):
    ev = _ev()
    ev[name] = ev[name] | over
    return ev


@pytest.mark.parametrize(
    ("drn", "lock", "ev", "state"),
    [
        (set(), LOCK, _ev(), "eligible"),
        ({110}, LOCK, _ev(), "not eligible"),
        (set(), LOCK, _ev(counts={"through_lock": 3, "population": 15}), "not eligible"),
        (set(), LOCK, _ev(counts={"in_window": 0, "population": 2}), "not eligible"),
        (set(), LOCK, _ev(counts={"in_window": None}), "unresolved"),
        (set(), LOCK, _ev(counts={"in_window": True}), "unresolved"),
        (set(), LOCK, _ev(counts={"population": 13}), "unresolved"),  # an undated row
        (set(), LOCK, _ev(other=111), "unresolved"),  # counts of another sector
        (set(), LOCK, _ev(lm="Mon, 07 Dec 2026 10:00:00 GMT"), "unresolved"),
        (set(), LOCK, _ev(status=404, lm=None), "unresolved"),
        (None, LOCK, _ev(), "unresolved"),  # the locked index parsed no row
        (set(), LOCK | {"timestamp_utc": "2027-01-13T00:00:00Z"}, _ev(), "unresolved"),
        (set(), LOCK | {"head_sha": "2" * 40}, _ev(), "unresolved"),
        (set(), LOCK, _ev_with("in_window", response_sha256=None), "unresolved"),
        (set(), LOCK, _ev_with("population", url="https://elsewhere"), "unresolved"),
        (
            set(),
            LOCK,
            _ev_with("through_lock", retrieved_utc="2027-01-13T00:00:01Z"),
            "unresolved",
        ),  # completed after the capture window
        (set(), LOCK, _ev_with("lc_script", retrieved_utc="2027-01-11T23:59:59Z"), "unresolved"),
    ],
)
def test_sector_eligibility(drn, lock, ev, state):
    got = r.sector_eligibility(110, lock, CUT, drn, ev)
    assert got["state"] == state and got["eligible"] is (state == "eligible")


def test_caom_count_binds_its_request_and_reads_one_integer_or_none():
    ok = json.dumps({"status": "COMPLETE", "data": [{"Column1": 42}]}).encode()
    rec = r.caom_count(110, 61000.0, 61400.0, post=lambda b: ok, now=lambda: T0)
    assert rec["count"] == 42 and rec["request"]["params"]["columns"] == "COUNT_BIG(*)"
    assert rec["request"] == r.caom_request(110, 61000.0, 61400.0)
    assert {"paramName": "dataRights", "values": ["PUBLIC"]} in rec["request"]["params"]["filters"]
    assert rec["response_sha256"] == hashlib.sha256(ok).hexdigest()
    bad = json.dumps({"status": "ERROR", "data": None}).encode()
    assert r.caom_count(110, 0.0, 1.0, post=lambda b: bad)["count"] is None
    pop = r.caom_request(110, None, None)["params"]["filters"]
    assert not any(f["paramName"] == "t_obs_release" for f in pop)


DRN_FULL = ("<html>" + "".join(f"<td>DRN {s + 38} Sector {s}</td>" for s in range(1, 108))
            + "</html>").encode()  # fmt: skip


def test_drn_sectors_and_list_versions():
    assert r.drn_sectors(DRN_FULL) == set(range(1, 108))
    assert r.drn_sectors(b"<td>DRN 145 Sector 107</td><td>DRN 144 Sector 106</td>") is None
    assert r.drn_sectors(DRN_FULL[:-7]) is None  # no closing tag: a partial capture
    assert r.drn_sectors(DRN_FULL.replace(b"Sector 50<", b"Sector X<")) is None  # a row missing
    assert r.drn_sectors(b"<html>maintenance</html>") is None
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


def test_validate_lookup_refuses_a_missing_or_thin_sector_index():
    assigned = {t: 110 for t in range(1, 21)} | {99: 111}
    full = {110: {t: fname(t) for t in range(1, 21)}, 111: {99: fname(99, 111)}}
    assert r.validate_lookup(assigned, full)["110"] == {"assigned": 20, "missing": 0}
    two_missing = full | {110: {t: fname(t) for t in range(3, 21)}}
    assert r.validate_lookup(assigned, two_missing)["110"]["missing"] == 2  # 10 %: allowed
    with pytest.raises(h.WalkStop, match="sector 110"):
        r.validate_lookup(assigned, full | {110: {t: fname(t) for t in range(4, 21)}})
    with pytest.raises(h.WalkStop, match="sector 111"):
        r.validate_lookup(assigned, {110: full[110]})
    with pytest.raises(h.WalkStop, match="lookup defect"):  # every entry, before the first read
        r.validate_lookup(assigned, full | {110: full[110] | {20: fname(19)}})
    with pytest.raises(h.WalkStop, match="lookup defect"):
        r.validate_lookup(assigned, full | {111: {99: fname(99, 110)}})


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


# --- the journal --------------------------------------------------------------------------------


def test_the_journal_is_chained_exclusive_and_refuses_edits(tmp_path):
    p = tmp_path / "j.jsonl"
    j = r.Journal(p, {"kind": "header", "x": 1})
    j.append({"kind": "a", "n": 1})
    with pytest.raises(r.JournalError, match="another writer"):
        r.Journal(p, {"kind": "header", "x": 1})
    j.close()
    recs, last = r.read_chain(p)
    assert [x["kind"] for x in recs] == ["header", "a"] and recs[0]["prev"] is None
    assert recs[1]["prev"] == hashlib.sha256(p.read_bytes().splitlines()[0]).hexdigest()
    with pytest.raises(r.JournalError, match="header"):
        r.Journal(p, {"kind": "header", "x": 2})
    assert not p.with_name("j.jsonl.lock").exists()  # a refused open releases its lock
    lines = p.read_bytes().splitlines()
    p.write_bytes(lines[0] + b"\n" + lines[1].replace(b'"n": 1', b'"n": 2') + b"\n")
    r.read_chain(p)  # the edited last line is still chained to its predecessor
    p.write_bytes(lines[0].replace(b'"x": 1', b'"x": 3') + b"\n" + lines[1] + b"\n")
    with pytest.raises(r.JournalError, match="breaks the chain"):
        r.read_chain(p)
    p.write_bytes(lines[0] + b"\n" + lines[1])
    with pytest.raises(r.JournalError, match="torn"):
        r.read_chain(p)


# --- L4: the walk -------------------------------------------------------------------------------


class World:
    """Fake MAST: product bytes name the class; failures (with their HTTP status) and the control
    are scripted; every response's status goes into ``chain`` as ``s3_screen.fetch`` does."""

    def __init__(self, classes: dict[int, str], fail: dict[int, list[int]] | None = None,
                 control_up: bool = True) -> None:  # fmt: skip
        self.classes, self.control_up = classes, control_up
        self.fail = {k: list(v) for k, v in (fail or {}).items()}
        self.fetches: list[str] = []
        self.timeouts: list = []

    def fetch(self, url, chain=None, timeout=None):
        chain = chain if chain is not None else []
        self.timeouts.append(timeout)
        name = url.rsplit("/", 1)[-1]
        self.fetches.append(name)
        if name == CTRL["file"]:
            chain.append({"host": "mast", "status": 200 if self.control_up else 503})
            return (b"control", None, 7) if self.control_up else (None, "transfer failed: X", 0)
        tic = h.sc.product_tic_sector(name)[0]
        if self.fail.get(tic):
            chain.append({"host": "mast", "status": self.fail[tic].pop(0)})
            return None, "transfer failed: HTTPError", 0
        chain.append({"host": "mast", "status": 200})
        data = f"TIC:{tic}:{self.classes[tic]}".encode()
        return data, None, len(data)


def fake_identify(data: bytes):
    _t, tic, kind = data.decode().split(":")
    if kind == "garbled":
        return "not a FITS file", None
    if kind == "noschema":
        return "no light-curve table", (int(tic), 110)
    if kind == "othertic":
        return None, (999, 110)
    return None, (int(tic), 110)


@pytest.fixture
def fake_read(monkeypatch):
    state = {}

    def curve(data, bitmask):
        assert bitmask == 17087
        _t, tic, kind = data.decode().split(":")
        if kind == "boom":
            raise RuntimeError("a defect")
        state["kind"] = kind
        return white(seed=int(tic))

    def classify(t, f, s):
        kind = state["kind"]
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
                            identify=fake_identify, **(kw | more))  # fmt: skip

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


def _kinds(path):
    return [x["kind"] for x in r.read_chain(path)[0]]


def test_a_walk_admits_100_quiet_and_journals_every_position(tmp_path, fake_read):
    classes = _classes(extra=["active", "intermediate", "unusable", "garbled", "noschema"])
    order, world, _s, make = _setup(tmp_path, classes, missing=(1001,))
    res = r.run_walk(make())
    assert res["stop"] == "quotas full" and len(res["admitted"]["quiet"]) == 100
    assert res["admitted"]["active"] == [1000]
    log = {e["tic"]: e for e in res["log"]}
    assert log[1001]["reason"].startswith("missing product") and log[1001]["class"] is None
    assert log[1002]["reason"] == "unusable curve"
    assert log[1003]["reason"] == "unreadable product: not a FITS file"
    assert log[1004]["reason"] == "unreadable product: no light-curve table"
    recs, last = r.read_chain(tmp_path / "walk.jsonl")
    assert [x["position"] for x in recs if x["kind"] == "position"] == list(range(1, 106))
    assert recs[-1]["kind"] == "finished" and res["journal_sha256"] == last
    assert len(list((tmp_path / "lc").glob("*.fits"))) == 104  # every product, by its SHA-256
    assert not (tmp_path / "walk.jsonl.lock").exists()


def test_404_on_every_attempt_with_the_control_up_is_unreadable(tmp_path, fake_read):
    classes = _classes()
    first = next(iter(classes))
    order, world, sleeps, make = _setup(tmp_path, classes, fail={first: [404, 404, 404]})
    res = r.run_walk(make())
    e = res["log"][0]
    assert e["class"] is None and e["reason"] == "unreadable product: HTTP 404 on every attempt"
    assert sleeps == list(r.FETCH_WAITS_S) and CTRL["file"] in world.fetches
    assert len(res["admitted"]["quiet"]) == 99 and res["stop"] == "frame exhausted"
    recs = r.read_chain(tmp_path / "walk.jsonl")[0]
    assert [x["kind"] for x in recs[:3]] == ["header", "begin", "position"]
    assert [a["status"] for a in recs[2]["attempts"]] == [404, 404, 404, 200]
    assert all(0 < t <= r.TRANSFER_TIMEOUT_S for t in world.timeouts)  # every transfer bounded


@pytest.mark.parametrize("statuses", [[503], [404, 500], [None]])
def test_an_ambiguous_transfer_stops_without_consuming(tmp_path, fake_read, statuses):
    classes = _classes()
    first = next(iter(classes))
    order, world, _s, make = _setup(tmp_path, classes, fail={first: statuses})
    with pytest.raises(h.WalkStop, match="ambiguous"):
        r.run_walk(make())
    stop = r.read_chain(tmp_path / "walk.jsonl")[0][-1]
    assert stop["kind"] == "stop" and stop["tic"] == first and stop["attempts"]
    res = r.run_walk(make())  # the resume reads the same TIC again
    assert res["log"][0]["tic"] == first and res["log"][0]["class"] == "quiet"


def test_an_outage_stops_without_consuming_and_a_resume_reads_the_position(tmp_path, fake_read):
    classes = _classes()
    first = next(iter(classes))
    world = World(classes, fail={first: [404, 404, 404]}, control_up=False)
    order, _w, _s, make = _setup(tmp_path, classes, world=world)
    with pytest.raises(h.WalkStop, match="outage"):
        r.run_walk(make())
    assert _kinds(tmp_path / "walk.jsonl") == ["header", "begin", "stop"]
    world.control_up = True
    res = r.run_walk(make())
    assert res["log"][0]["tic"] == first and res["log"][0]["class"] == "quiet"
    assert res["stop"] == "quotas full"


@pytest.mark.parametrize(("kind", "match"), [("boom", "runner defect: RuntimeError"),
                                             ("othertic", "names TIC 999")])  # fmt: skip
def test_a_defect_or_another_products_bytes_stop_never_consume(tmp_path, fake_read, kind, match):
    classes = _classes(extra=[kind])
    order, _w, _s, make = _setup(tmp_path, classes)
    with pytest.raises(h.WalkStop, match=match):
        r.run_walk(make())
    assert _kinds(tmp_path / "walk.jsonl") == ["header", "begin", "stop"]


def test_a_lookup_defect_a_thin_lookup_or_a_product_above_the_bound_stops(tmp_path, fake_read):
    classes = _classes()
    order, world, _s, make = _setup(tmp_path, classes)
    rd = make()
    rd.lookup = {110: {order[0]: fname(order[1])}}
    with pytest.raises(h.WalkStop, match="lookup defect"):
        r.run_walk(rd)
    b = tmp_path / "b"
    b.mkdir()
    with pytest.raises(h.WalkStop, match="lookup lacks"):
        _setup(b, classes, missing=tuple(order[:11]))[3]()
    world2 = World(classes)

    def above(url, chain=None, timeout=None):
        chain.append({"host": "mast", "status": 200})
        return None, "transfer refused: above the declared bound", 9

    world2.fetch = above
    c = tmp_path / "c"
    c.mkdir()
    with pytest.raises(h.WalkStop, match="ambiguous"):
        r.run_walk(_setup(c, classes, world=world2)[3]())


def test_the_fifth_consecutive_consumed_failure_stops(tmp_path, fake_read):
    classes = _classes(extra=["garbled"] * 5)
    order, _w, _s, make = _setup(tmp_path, classes)
    with pytest.raises(h.WalkStop, match="consecutive consumed failures"):
        r.run_walk(make())
    recs = r.read_chain(tmp_path / "walk.jsonl")[0]
    assert sum(x["kind"] == "position" for x in recs) == 4 and recs[-1]["kind"] == "stop"
    assert "cpu_s" in recs[-1] and recs[-1]["reason"] == "failure streak"


def test_a_retry_that_would_cross_the_cutoff_stops_without_consuming(tmp_path, fake_read):
    classes = _classes()
    first = next(iter(classes))
    near = r.parse_utc(r.WALK_CUTOFF_UTC) - dt.timedelta(seconds=200)
    order, world, sleeps, make = _setup(tmp_path, classes, fail={first: [404, 404, 404]})
    with pytest.raises(h.WalkStop, match="too near"):
        r.run_walk(make(now=lambda: near))
    assert sleeps == [60] and _kinds(tmp_path / "walk.jsonl") == ["header", "begin", "stop"]
    assert world.timeouts == [200.0, 200.0]  # the transfers never outlast the cutoff


def test_a_read_that_ends_past_the_cutoff_is_not_committed(tmp_path, fake_read):
    classes = _classes()
    end = r.parse_utc(r.WALK_CUTOFF_UTC)
    times = iter([T0, T0, T0, T0, end, end])  # asked, guard, begin, fetch guard, read end, record
    order, _w, _s, make = _setup(tmp_path, classes)
    with pytest.raises(h.WalkStop, match="cutoff passed during the read"):
        r.run_walk(make(now=lambda: next(times)))
    assert _kinds(tmp_path / "walk.jsonl") == ["header", "begin", "stop"]


def test_a_position_takes_one_timestamp_and_resources_count_once(tmp_path, fake_read):
    classes = _classes()
    late = T0 + dt.timedelta(hours=1)
    times = iter([T0, T0, T0, T0, late] + [late] * 10_000)
    order, _w, _s, make = _setup(tmp_path, classes)
    r.run_walk(make(now=lambda: next(times)))
    first = next(x for x in r.read_chain(tmp_path / "walk.jsonl")[0] if x["kind"] == "position")
    assert first["utc"] == r.utc_text(late)  # the time the cutoff was tested against
    res = {"cpu_s": 30.0, "download_bytes": 7}
    recs = [
        {"kind": "header"},
        {"kind": "begin", "reserved": res},
        {"kind": "position", "cpu_s": 1.0, "inbound": 5},
        {"kind": "begin", "reserved": res},
    ]
    assert r.journal_usage(recs) == {"cpu_s": 31.0, "download_bytes": 12}  # a crash: reserved
    meas = [{"kind": "start", "reserved": {"cpu_s": 120.0}}, {"kind": "failed", "cpu_s": 2.0},
            {"kind": "start", "reserved": {"cpu_s": 120.0}}]  # fmt: skip
    assert r.journal_usage(meas)["cpu_s"] == 122.0


def test_a_paused_walk_resumes_by_replay_without_reading_again(tmp_path, fake_read):
    classes = _classes(extra=["active", "intermediate"])
    ticks = iter(range(10_000))
    order, world, _s, make = _setup(tmp_path, classes, clock=lambda: float(next(ticks)))
    with pytest.raises(h.WalkStop, match="too near"):
        r.run_walk(make(batch_seconds=200))
    n = _kinds(tmp_path / "walk.jsonl").count("position")
    assert 0 < n < len(order)
    before = len(world.fetches)
    late = T0 + dt.timedelta(days=30)  # past the cutoff: the replay still runs
    res = r.run_walk(make(now=lambda: late, batch_seconds=1e9))
    assert len(world.fetches) == before  # nothing read again
    assert res["stop"] == "walk-completion cutoff" and len(res["log"]) == n
    ref_dir = tmp_path / "ref"
    ref_dir.mkdir()
    full = r.run_walk(_setup(ref_dir, classes)[3]())
    assert full["log"][:n] == res["log"]


def test_a_journal_of_another_run_a_late_position_or_a_second_writer_refuses(tmp_path, fake_read):
    classes = _classes()
    order, _w, _s, make = _setup(tmp_path, classes)
    rd = make()
    with pytest.raises(r.JournalError, match="another writer"):
        make()
    rd.journal.close()
    header = {k: v for k, v in r.read_chain(tmp_path / "walk.jsonl")[0][0].items() if k != "prev"}
    with pytest.raises(r.JournalError, match="header"):
        r.WalkReader(order=order, assigned=dict.fromkeys(order, 110),
                     lookup={110: {t: fname(t) for t in order}}, seed="0" * 64,
                     journal=tmp_path / "walk.jsonl", lc_dir=tmp_path / "lc", bitmask=17087,
                     walk_cutoff_utc=r.WALK_CUTOFF_UTC, now=lambda: T0, control=CTRL)  # fmt: skip
    j = r.Journal(tmp_path / "walk.jsonl", header)
    pos = {"kind": "position", "position": 1, "tic": order[0], "class": "quiet", "A": 1.0,
           "reason": None, "utc": "2027-01-19T00:00:00Z"}  # fmt: skip
    j.append(pos)
    j.close()
    with pytest.raises(r.JournalError, match="no begin record"):
        make()
    (tmp_path / "walk.jsonl").unlink()
    j = r.Journal(tmp_path / "walk.jsonl", header)
    j.append({"kind": "begin", "tic": order[0]})
    j.append(pos)
    j.close()
    with pytest.raises(r.JournalError, match="at or after the cutoff"):
        make()
    (tmp_path / "walk.jsonl").unlink()
    j = r.Journal(tmp_path / "walk.jsonl", header)
    j.append({"kind": "finished", "admitted": {}})
    j.append({"kind": "begin", "tic": order[0]})
    j.close()
    with pytest.raises(r.JournalError, match="follows the finished walk"):
        make()


def test_a_cap_stop_consumes_no_position(tmp_path, fake_read):
    classes = _classes()
    order, _w, _s, make = _setup(tmp_path, classes)
    with pytest.raises(h.WalkStop, match="cap stop: download_bytes"):
        r.run_walk(make(used_before={"download_bytes": 4_790_000_000}))
    assert _kinds(tmp_path / "walk.jsonl") == ["header"]  # a pause before the read writes nothing
    assert r.run_walk(make(caps=r.CAPS | {"download_bytes": 7_000_000_000},
                           used_before={"download_bytes": 4_790_000_000}))["stop"]  # fmt: skip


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
    adm = {"quiet": [11, 12], "active": [13]}
    j = r.Journal(tmp_path / "walk.jsonl", {"kind": "header", "synthetic": True})
    j.append({"kind": "finished", "stop": "frame exhausted", "admitted": adm})
    j.close()
    return {"schema": r.SCHEMA, "path": 2, "seed": SEED, "bitmask": 17087, "walk_stop": "x",
            "walk_admitted": adm, "walk_journal_sha256": j.last, "stars": stars}  # fmt: skip


class Scorer:
    def __init__(self, boom_on=None):
        self.boom_on = boom_on
        self.n = 0

    def __call__(self, t, f, s, period, t0, dur, mode, sector):
        assert mode == "am2" and sector == 110
        self.n += 1
        if self.boom_on is not None and self.n == self.boom_on:
            raise RuntimeError("crash inside a star")
        return {"state": "pass", "metrics": {"oe5": 0.5, "v": 4e-8}}


def _recs(path):
    return r.read_chain(path)[0]


def test_a_complete_measurement_scores_every_star_once_and_closes(tmp_path, panel):
    sc = Scorer()
    j = tmp_path / "m.jsonl"
    assert r.run_measurement(panel, j, tmp_path / "lc", sc) == "done"
    assert r.measurement_state(panel, _recs(j)) == "open"
    with pytest.raises(r.JournalError, match="not closed"):
        r.final_decision(panel, tmp_path / "walk.jsonl", _recs(j))
    r.close_measurement(panel, j, "done")
    assert r.measurement_state(panel, _recs(j)) == "complete"
    assert r.run_measurement(panel, j, tmp_path / "lc", sc) == "closed"
    assert _kinds(j).count("rows") == 3  # nothing scored twice
    dec = r.final_decision(panel, tmp_path / "walk.jsonl", _recs(j))
    assert dec["measurement"] == "complete" and dec["check"] == "INCONCLUSIVE"  # 2 of 100 quiet
    assert "quiet: short quota (2 of 100 stars)" in dec["inconclusive_reasons"]
    assert dec["classes"]["active"]["stars"] == 1
    evaluable = sum(sl["evaluable"] for s in panel["stars"] for sl in s["manifest"]["slots"])
    ratios = dec["v_over_sigma_ref"]
    assert len(ratios) == 2 * evaluable and all(x["ratio"] > 0 for x in ratios)


def test_a_crash_inside_a_star_never_rescores_it_and_interrupts(tmp_path, panel):
    j = tmp_path / "m.jsonl"
    calls = [2 * sum(sl["evaluable"] for sl in s["manifest"]["slots"]) for s in panel["stars"]]
    assert calls[1] >= 4
    with pytest.raises(RuntimeError):
        r.run_measurement(panel, j, tmp_path / "lc", Scorer(boom_on=calls[0] + 3))  # star 12
    sc = Scorer()
    assert r.run_measurement(panel, j, tmp_path / "lc", sc) == "done"
    assert sc.n == calls[2]  # only star 13; star 12 is never scored again
    r.close_measurement(panel, j, "done")
    assert r.measurement_state(panel, _recs(j)) == "interrupted"
    dec = r.final_decision(panel, tmp_path / "walk.jsonl", _recs(j))
    assert dec["classes"]["quiet"]["counts"]["null"]["lost_missing"] == 20
    assert "interrupted measurement" in dec["inconclusive_reasons"]


def test_a_harness_refusal_is_recorded_and_closes(tmp_path, panel):
    panel["stars"][1]["manifest"]["curve_input_sha256"] = "0" * 64
    j = tmp_path / "m.jsonl"
    out = r.run_measurement(panel, j, tmp_path / "lc", Scorer())
    assert out.startswith("harness refusal")
    assert _kinds(j) == ["header", "start", "rows", "start", "refused", "closed"]
    assert r.measurement_state(panel, _recs(j)) == "interrupted"
    assert r.run_measurement(panel, j, tmp_path / "lc", Scorer()) == "closed"
    assert _kinds(j).count("start") == 2
    lines = j.read_bytes().splitlines(keepends=True)
    j.write_bytes(b"".join(lines[:-1]))  # a crash between the refusal and its closure
    assert r.measurement_state(panel, _recs(j)) == "interrupted"  # a refusal is terminal itself
    sc = Scorer()
    assert r.run_measurement(panel, j, tmp_path / "lc", sc) == "closed" and sc.n == 0
    assert _kinds(j)[-2:] == ["refused", "closed"]


def test_a_pause_that_resumes_unscored_stars_only_is_complete(tmp_path, panel):
    j = tmp_path / "m.jsonl"
    ticks = iter([0.0, 0.0, 0.0, 99.0, 99.0])
    out = r.run_measurement(panel, j, tmp_path / "lc", Scorer(), batch_seconds=10,
                            clock=lambda: next(ticks))  # fmt: skip
    assert out.startswith("batch time")
    assert r.run_measurement(panel, j, tmp_path / "lc", Scorer()) == "done"
    r.close_measurement(panel, j, "done")
    assert r.measurement_state(panel, _recs(j)) == "complete"


def test_a_cap_stop_writes_no_start(tmp_path, panel):
    j = tmp_path / "m.jsonl"
    out = r.run_measurement(panel, j, tmp_path / "lc", Scorer(), used_before={"cpu_s": 28_700.0})
    assert out.startswith("cap stop") and _kinds(j) == ["header"]
    assert r.measurement_state(panel, _recs(j)) == "not run"
    with pytest.raises(r.JournalError, match="not closed"):
        r.final_decision(panel, tmp_path / "walk.jsonl", _recs(j))
    r.close_measurement(panel, j, "never resumed")
    assert r.final_decision(panel, tmp_path / "walk.jsonl", _recs(j))["check"] == "INCONCLUSIVE"


def test_a_tampered_cache_stops_before_the_start_marker(tmp_path, panel):
    (tmp_path / "lc" / f"{panel['stars'][0]['product_sha256']}.fits").write_bytes(b"other")
    out = r.run_measurement(panel, tmp_path / "m.jsonl", tmp_path / "lc", Scorer())
    assert out.startswith("stop: the product of TIC 11")
    assert _kinds(tmp_path / "m.jsonl") == ["header"]


def test_verified_records_refuses_a_broken_measurement_journal(panel):
    head = {"kind": "header", "schema": r.SCHEMA, "panel_sha256": r.sha_json(panel)}
    rows = [{"slot": sl, "arm": a, "state": "accepted"} for sl in range(20) for a in h.ARMS]
    ok = [head, {"kind": "start", "tic": 11}, {"kind": "rows", "tic": 11, "rows": rows}]
    assert r.verified_records(panel, ok)[11]["rows"] == rows
    bad = [
        [head | {"panel_sha256": "0" * 64}],
        [head, {"kind": "rows", "tic": 11, "rows": rows}],
        [*ok, {"kind": "start", "tic": 11}],
        [head, {"kind": "start", "tic": 11}, {"kind": "rows", "tic": 11, "rows": rows[:-1]}],
        [head, {"kind": "start", "tic": 99}],
        [head, {"kind": "mystery", "tic": 11}],
        [head, {"kind": "closed"}, {"kind": "start", "tic": 11}],  # the closure is last
        [*ok, {"kind": "closed"}, {"kind": "closed"}],  # exactly one closure
        [
            head,
            {"kind": "start", "tic": 11},
            {"kind": "refused", "tic": 11},
            {"kind": "start", "tic": 12},
        ],  # nothing but the closure after a refusal
        [
            head,
            {"kind": "start", "tic": 11},
            {"kind": "failed", "tic": 11},
            {"kind": "rows", "tic": 11, "rows": rows},
        ],
    ]
    for recs in bad:
        with pytest.raises(r.JournalError):
            r.verified_records(panel, recs)
    assert r.measurement_state(panel, []) == "not run"


def test_final_decision_refuses_a_panel_that_is_not_the_walks(tmp_path, panel):
    j = tmp_path / "m.jsonl"
    with pytest.raises(r.JournalError, match="not closed"):
        r.final_decision(panel, tmp_path / "walk.jsonl", [])
    r.close_measurement(panel, j, "never started")
    assert _kinds(j) == ["header", "closed"]
    other = panel | {"walk_admitted": {"quiet": [11], "active": [13]}}
    with pytest.raises(r.JournalError, match="admissions"):
        r.final_decision(other, tmp_path / "walk.jsonl", _recs(j))
    with pytest.raises(r.JournalError, match="bound"):
        r.final_decision(panel | {"walk_journal_sha256": "0" * 64}, tmp_path / "walk.jsonl",
                         _recs(j))  # fmt: skip
    assert r.final_decision(panel, tmp_path / "walk.jsonl", _recs(j))["measurement"] == "not run"


def test_no_finished_walk_gives_decide_none_and_self_check_rows_are_counted():
    assert r.final_decision(None, None, [], ["no eligible sector"])["check"] == "INCONCLUSIVE"
    assert r.final_decision(None, None, [])["check"] == "not run"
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


# --- the drivers --------------------------------------------------------------------------------


def _run_payload(**over):
    run = {"id": 5, "path": r.WORKFLOW, "event": "push", "head_sha": LC, "run_attempt": 1,
           "created_at": "2026-12-08T12:00:00Z", "repository": {"full_name": r.REPOSITORY},
           "head_repository": {"full_name": r.REPOSITORY}}  # fmt: skip
    return run | over


def test_lock_record_needs_the_one_push_run_of_the_exact_commit():
    rec = r.lock_record(LC, [_run_payload(), _run_payload(path=".github/workflows/x.yml", id=6)])
    assert rec == {"lock_commit": LC, "run_id": 5, "head_sha": LC, "run_attempt": 1,
                   "timestamp_utc": "2026-12-08T12:00:00Z"}  # fmt: skip
    for runs in ([], [_run_payload(), _run_payload(id=7)], [_run_payload(head_sha="2" * 40)],
                 [_run_payload(head_repository={"full_name": "fork/refute"})]):  # fmt: skip
        with pytest.raises(r.StepRefused):
            r.lock_record(LC, runs)


KINDS = {1000: "active", 1001: "garbled"} | {t: "quiet" for t in range(1002, 1010)}


def _world_root(tmp_path, through_110=0):
    """A synthetic project root: Manifest R's two fields and the lock's committed files."""
    man = tmp_path / r.MANIFEST_R
    man.parent.mkdir(parents=True)
    man.write_text(json.dumps({"read": {"quality_bitmask_value": 17087},
                               "stars": [{"product": CTRL}]}))  # fmt: skip
    exposed = {"tics": [1005], "gaps": [{"source": "the Drive archives", "disposition": {
        "kind": "bounded", "record": "docs/x.md", "exclude_tics": [1009]}}]}  # fmt: skip
    files = {"drn": DRN_FULL, "target_lists_index": b"<html></html>",
             "exposed": json.dumps(exposed).encode(), "toi": b'{"tics": []}',
             "ebs": b'{"tics": ["TIC 1006"]}'}  # fmt: skip
    for name, data in files.items():
        p = tmp_path / r.LOCKED_FILES[name]
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    for name, rel in r.PINNED.items():
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_bytes(f"pinned {name}".encode())
    counts = {109: (5, 0, 0, 5), 110: (through_110, 10, 2, 12 + through_110), 111: (0, 0, 0, 0)}

    def post(body):
        req = json.loads(urllib.parse.parse_qs(body.decode())["request"][0])
        f = {x["paramName"]: x["values"] for x in req["params"]["filters"]}
        win = f.get("t_obs_release")
        c = counts[f["sequence_number"][0]]
        if win is None:
            n = c[3]
        elif win[0]["min"] == 0.0:
            n = c[0]
        elif win[0]["max"] == r.FAR_MJD:
            n = c[2]
        else:
            n = c[1]
        return json.dumps({"status": "COMPLETE", "data": [{"Column1": n}]}).encode()

    def head(url):
        ok = "sector_110_" in url
        return {"url": url, "status": 200 if ok else 404, "retrieved_utc": r.utc_text(clock[0]),
                "last_modified": "Mon, 04 Jan 2027 10:00:00 GMT" if ok else None}  # fmt: skip

    def opener(url):
        if url == r.TARGET_LISTS_INDEX_URL:
            return _Resp(b'<a href="all_targets_S110_v2.csv">S110</a>')
        if url.endswith("all_targets_S110_v2.csv"):
            return _Resp(b"# S110\nTICID,Camera\n" + b"".join(b"%d,1\n" % t for t in KINDS))
        if url == r.LC_SCRIPT_URL.format(sector=110):
            return _Resp("\n".join(f"curl -o {fname(t)} https://x/{fname(t)}"
                                   for t in KINDS).encode())  # fmt: skip
        raise OSError(f"unexpected URL {url}")

    def evidence(rel, at=None):
        return {"path": rel, "commit": at or hashlib.sha1(rel.encode()).hexdigest()}

    clock = [T0]
    run = _run(tmp_path, evidence, lambda: clock[0])
    get_json = lambda url: {"total_count": 1, "workflow_runs": [_run_payload()]}  # noqa: E731
    return run, post, head, opener, get_json


def _run(root, evidence, now, code=None):
    return r.Run(root, evidence=evidence, now=now, code_hash=code or (lambda: "c" * 64),
                 ancestor=lambda a, b: True)  # fmt: skip


def _claim(tmp_path, run, **over):
    psha = hashlib.sha256((tmp_path / run.rel("panel")).read_bytes()).hexdigest()
    claim = {
        "measurement_id": h.MEASUREMENT_ID,
        "lock_commit": LC,
        "panel_sha256": psha,
        "authorization": "https://github.com/klucilla/refute/issues/218#issuecomment-1",
    }
    (tmp_path / r.CLAIM_REL).write_text(json.dumps(claim | over))  # JSON is YAML


def test_the_registered_sequence_end_to_end(tmp_path, fake_read, monkeypatch):
    monkeypatch.setattr(r.h, "walk", functools.partial(h.walk, quota=3))
    run, post, head, opener, get_json = _world_root(tmp_path)
    with pytest.raises(r.StepRefused, match="does not exist"):
        r.step_eligibility(run, post=post, head=head)
    lock = r.step_lock_record(run, LC, get_json=get_json)
    assert lock["seed"] == h.pool_seed(LC) and lock["timestamp_utc"] == LOCK["timestamp_utc"]
    el = r.step_eligibility(run, post=post, head=head, sleep=lambda s: None)
    assert el["eligible"] == [110] and el["prev"]["step"] == "lock-record"
    states = {x["sector"]: x["state"] for x in el["sectors"]}
    assert states == {109: "not eligible", 110: "eligible", 111: "not eligible"}
    fr = r.step_frame(run, opener=opener, sleep=lambda s: None)
    assert fr["state"] == "resolved" and fr["counts"]["excluded"] == 3
    assert {t for t, _s in fr["assigned"]} == set(KINDS) - {1005, 1006, 1009}  # 1009: a gap
    o = r.step_order(run)
    assert o["order"] == h.walk_order(lock["seed"], [t for t, _s in fr["assigned"]])
    world = World(KINDS)
    w = r.step_walk(run, fetcher=world.fetch, sleep=lambda s: None, control=CTRL,
                    identify=fake_identify)  # fmt: skip
    assert w["step"] == "walk" and len(w["admitted"]["quiet"]) == 3
    with pytest.raises(r.StepRefused, match="never rewritten"):
        r.step_walk(run, fetcher=world.fetch, control=CTRL, identify=fake_identify)
    p = r.step_panel(run)
    panel = p["panel"]
    assert [s["tic"] for s in panel["stars"] if s["class"] == "quiet"] == w["admitted"]["quiet"]
    assert p["cpu_s"] >= 0 and run.usage()["cpu_s"] >= p["cpu_s"]
    with pytest.raises(r.StepRefused, match="claim"):
        r.step_measure(run, scorer=Scorer())
    psha = hashlib.sha256((tmp_path / run.rel("panel")).read_bytes()).hexdigest()
    (tmp_path / r.CLAIM_REL).write_text(f"panel_sha256: {psha}\n")  # the old free-text claim
    with pytest.raises(r.StepRefused, match="does not name"):
        r.step_measure(run, scorer=Scorer())
    _claim(tmp_path, run, authorization="yes")
    with pytest.raises(r.StepRefused, match="authorization"):
        r.step_measure(run, scorer=Scorer())
    _claim(tmp_path, run)
    behind = r.Run(tmp_path, evidence=run.evidence, now=run.now, code_hash=run.code_hash,
                   ancestor=lambda a, b: False)  # fmt: skip
    with pytest.raises(r.StepRefused, match="after the panel"):
        r.step_measure(behind, scorer=Scorer())
    assert r.step_measure(run, scorer=Scorer()) == "done"
    with pytest.raises(r.JournalError, match="not closed"):
        r.step_results(run)
    r.step_close(run, "done")
    res = r.step_results(run)
    dec = res["decision"]
    assert res["prev"]["step"] == "panel" and dec["measurement"] == "complete"
    assert dec["check"] == "INCONCLUSIVE" and "quiet: short quota (3 of 100 stars)" in (
        dec["inconclusive_reasons"])  # fmt: skip
    claim_sha = hashlib.sha256((tmp_path / r.CLAIM_REL).read_bytes()).hexdigest()
    assert res["claim"]["sha256"] == claim_sha
    assert res["measure_journal_sha256"] == r.read_chain(run.cache / "measure.jsonl")[1]
    assert res["walk_journal_sha256"] == w["journal_sha256"]
    for step in (lambda: r.step_measure(run, scorer=Scorer()), lambda: r.step_close(run, "x"),
                 lambda: r.step_walk(run), lambda: r.step_panel(run)):  # fmt: skip
        with pytest.raises(r.StepRefused, match="nothing runs after"):
            step()


def test_the_launch_checks_the_pins_and_the_frame_enforces_exposure_gaps(tmp_path):
    run, post, head, opener, get_json = _world_root(tmp_path)
    r.step_lock_record(run, LC, get_json=get_json)
    pinned = tmp_path / r.PINNED["runner19.py"]
    pinned.write_bytes(b"edited")
    with pytest.raises(r.StepRefused, match="pinned at the lock"):
        r.step_eligibility(run, post=post, head=head)
    pinned.write_bytes(b"pinned runner19.py")
    with pytest.raises(r.StepRefused, match="TAMPERED"):
        r.step_eligibility(_run(tmp_path, run.evidence, run.now, code=lambda: "d" * 64),
                           post=post, head=head)  # fmt: skip
    r.step_eligibility(run, post=post, head=head)
    for gaps in ([{"source": "x"}], [{"source": "x", "disposition": {"kind": "maybe"}}], None):
        ex = tmp_path / r.LOCKED_FILES["exposed"]
        ex.write_text(json.dumps({"tics": [], "gaps": gaps} if gaps else {"tics": []}))
        with pytest.raises(ValueError, match="gap"):
            r.exposure_gap_exclusions(json.loads(ex.read_text()))
    raise_ = tmp_path / r.RUN_DOC_REL / "cap-raise.json"
    raise_.write_text(json.dumps({"caps": {"cpu_s": 72000}, "approval": "https://github.com/"
                                  "klucilla/refute/issues/218#issuecomment-9"}))  # fmt: skip
    assert run.caps()["cpu_s"] == 72000.0 and run.caps()["disk_bytes"] == r.CAPS["disk_bytes"]
    raise_.write_text(json.dumps({"caps": {"cpu_s": 1}, "approval": "x"}))
    with pytest.raises(r.StepRefused, match="cap raise"):
        run.caps()


def test_a_resolved_frame_without_a_finished_walk_gives_no_result(tmp_path, fake_read):
    run, post, head, opener, get_json = _world_root(tmp_path)
    r.step_lock_record(run, LC, get_json=get_json)
    r.step_eligibility(run, post=post, head=head)
    r.step_frame(run, opener=opener)
    r.step_order(run)
    with pytest.raises(r.StepRefused, match="run the walk"):
        r.step_results(run)


def test_no_eligible_sector_leaves_the_check_inconclusive(tmp_path):
    run, post, head, opener, get_json = _world_root(tmp_path, through_110=4)
    r.step_lock_record(run, LC, get_json=get_json)
    assert r.step_eligibility(run, post=post, head=head)["eligible"] == []
    fr = r.step_frame(run, opener=opener)
    assert fr["state"] == "unresolved" and fr["why"] == "no eligible sector"
    with pytest.raises(r.StepRefused, match="nothing to order"):
        r.step_order(run)
    dec = r.step_results(run)["decision"]
    assert dec["check"] == "INCONCLUSIVE" and dec["walk"] == "none"
    assert "no eligible sector by the release cutoff" in dec["inconclusive_reasons"]


def test_a_step_refuses_outside_its_window_or_on_an_unpushed_or_changed_predecessor(tmp_path):
    run, post, head, opener, get_json = _world_root(tmp_path)
    r.step_lock_record(run, LC, get_json=get_json)
    late = _run(tmp_path, run.evidence, lambda: T0 + dt.timedelta(days=2))
    with pytest.raises(r.StepRefused, match="capture window"):
        r.step_eligibility(late, post=post, head=head)

    def unpushed(rel, at=None):
        if rel.endswith("lock-record.json"):
            raise r.StepRefused(f"{rel}: not pushed")
        return run.evidence(rel, at)

    with pytest.raises(r.StepRefused, match="not pushed"):
        r.step_eligibility(_run(tmp_path, unpushed, run.now), post=post, head=head)
    r.step_eligibility(run, post=post, head=head)
    rec = tmp_path / run.rel("lock-record")
    rec.write_bytes(rec.read_bytes().replace(b'"run_id": 5', b'"run_id": 6'))
    with pytest.raises(r.StepRefused, match="not bound"):
        r.step_frame(run, opener=opener)
    rec.write_bytes(rec.read_bytes().replace(b'"run_id": 6', b'"run_id": 5'))
    (tmp_path / r.LOCKED_FILES["toi"]).write_bytes(b'{"tics": [1002]}')
    with pytest.raises(r.StepRefused, match="not the locked file"):
        r.step_frame(run, opener=opener)
