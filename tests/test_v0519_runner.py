"""v0.5.19 (#218, #224, blocks DG to DM): the runner of the lock's L3 and L4
(``docs/validation/v0.5.19/tools/runner19.py``, schema ``refute-v0519-runner-10``), on synthetic
data only: no network (every transfer, capture, count query, TAP release query and GitHub call is
a fake), no real light curve, no target list, no F1 call (the scorer is a fake). The real inputs
read are the
committed pre-lock zero-count record (sector-level counts, no identifier) and the committed
exposure records that ``exposed_tics.REQUIRED`` names."""

from __future__ import annotations

import base64
import copy
import datetime as dt
import functools
import hashlib
import http.client
import importlib.util
import io
import itertools
import json
import struct
import subprocess
import sys
import urllib.error
import urllib.parse
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs" / "validation" / "v0.5.19" / "tools"))

import harness19 as h  # noqa: E402
import runner19 as r  # noqa: E402

from refute.packs.tess.synthetic import sector_times  # noqa: E402

ORIG_WALK = h.walk
SEED = hashlib.sha256(b"a synthetic runner seed, not a lock").hexdigest()
LC = "1" * 40
PARENT = "2" * 40
LOCK_TS = "2026-12-08T12:00:00Z"
M0 = r.parse_utc(r.RELEASE_CUTOFF_UTC)
IN_WINDOW = M0 + dt.timedelta(hours=1)
T0 = M0 + dt.timedelta(days=1)  # inside the walk, before the walk cutoff
LATE = r.parse_utc(r.WALK_CUTOFF_UTC) + dt.timedelta(seconds=1)
LM_OK = "Mon, 04 Jan 2027 10:00:00 GMT"
U = "https://x.invalid/u"
ZERO_REL = r.LOCKED_FILES["zero_count"]


def noop(*_a, **_k):
    return None


def white(seed: int = 5):
    t = sector_times(2000.0, 2.0, 13.2)
    rng = np.random.default_rng(seed)
    return t, 1.0 + 600e-6 * rng.standard_normal(t.size), np.full(t.size, 600e-6)


def fname(tic: int, sector: int = 110, ts: str = "2026350000000", pipe: str = "0300") -> str:
    return f"tess{ts}-s{sector:04d}-{tic:016d}-{pipe}-s_lc.fits"


def ok_get(data: bytes, lm: str | None = None) -> dict:
    return {"status": 200, "declared": len(data), "inbound": len(data), "data": data,
            "why": None, "last_modified": lm}  # fmt: skip


F503 = {"status": 503, "declared": None, "inbound": 0, "data": None, "why": "HTTP 503"}
F404 = {"status": 404, "declared": None, "inbound": 0, "data": None, "why": "HTTP 404"}
HTML = ok_get(b"<html><body>maintenance</body></html>")
PARTIAL = {"status": 200, "declared": 100, "inbound": 40, "data": None,
           "why": "incomplete: the bytes differ from Content-Length"}  # fmt: skip


# --- the locked parameters ----------------------------------------------------------------------


def test_the_locked_parameters_are_consistent():
    assert r.quality_bitmask() == 17087  # Manifest R's read.quality_bitmask_value (L3)
    assert list(r.SECTOR_PRIORITY) == sorted(set(r.SECTOR_PRIORITY)) == [110, 111]
    rel, walk, end = (r.parse_utc(x) for x in (r.RELEASE_CUTOFF_UTC, r.WALK_CUTOFF_UTC,
                                                 r.PHASE_DEADLINE_UTC))  # fmt: skip
    assert rel < walk < end and end - walk == dt.timedelta(days=7)
    assert r.PHASE_DEADLINE_UTC == "2027-02-21T00:00:00Z"  # LOCKPREP-V0519, item 6
    assert r.PATH == 2 and h.G == 100 and r.CLOSE_REASONS[0] == "done"
    assert r.launch_line("a" * 64) == "LAUNCH-V0519 " + "a" * 64
    assert r.abandon_line(LC) == "ABANDON-V0519 " + LC
    assert not hasattr(r, "control_product") and not hasattr(r, "step_close")  # removed (item 4)
    assert "anonymous public API" in r.PUBLICLY_AVAILABLE and "PUBLIC" in r.PUBLICLY_AVAILABLE
    assert r.SCHEMA == "refute-v0519-runner-10"
    assert r.COUNT_ATTEMPTS == r.CAPTURE_ATTEMPTS and r.COUNT_WAIT_S == 60  # APPLY-V0519 item 4
    assert "t_obs_release" in r.RELEASE_EVIDENCE and "strictly after the lock commit's push" in (
        r.RELEASE_EVIDENCE) and "does not date the release" in r.RELEASE_EVIDENCE  # fmt: skip
    assert "not compared with the counts' times" in r.RELEASE_EVIDENCE  # amendment 1, section 3
    for gone in ("DRN_EVIDENCE", "DRN_STATEMENT", "drn_link", "drn_release", "pdf_text"):
        assert not hasattr(r, gone)  # SOURCE-V0519 item 3: the release-note path is removed


# --- transfers ----------------------------------------------------------------------------------


class Resp:
    def __init__(self, body=b"", status=200, length="auto", lm=None):
        self.status, self.body, self.pos = status, body, 0
        self.headers = {} if length is None else {
            "Content-Length": str(len(body) if length == "auto" else length)}  # fmt: skip
        if lm:
            self.headers["Last-Modified"] = lm

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def getcode(self):
        return self.status

    def read(self, n=-1):
        chunk = self.body[self.pos :] if n < 0 else self.body[self.pos : self.pos + n]
        self.pos += len(chunk)
        return chunk


def opener_of(resp, seen=None):
    def op(req, timeout):
        if seen is not None:
            seen.append(timeout)
        if isinstance(resp, Exception):
            raise resp
        return resp

    return op


def test_get_keeps_only_a_complete_http_200():
    seen = []
    got = r.get(U, 100.0, bound=1000, opener=opener_of(Resp(b"abc", lm=LM_OK), seen),
                clock=lambda: 0.0)  # fmt: skip
    assert got["data"] == b"abc" and got["why"] is None and got["last_modified"] == LM_OK
    assert seen == [r.SOCKET_S]
    cases = [
        (Resp(b"abc", length=None), "no declared Content-Length"),
        (Resp(b"abc", length=5), "incomplete"),
        (Resp(b"x", status=503), "HTTP 503"),
        (urllib.error.HTTPError("u", 404, "nf", {}, None), "HTTP 404"),
        (Resp(b"x" * 20), "above the byte bound"),
        (OSError("reset"), "OSError: reset"),
    ]
    for resp, why in cases:
        got = r.get(U, 100.0, bound=10, opener=opener_of(resp), clock=lambda: 0.0)
        assert got["data"] is None and got["why"].startswith(why), (why, got)
    assert r.get(U, 404.0, bound=10, opener=opener_of(urllib.error.HTTPError(
        "u", 404, "nf", {}, None)), clock=lambda: 0.0)["status"] == 404  # fmt: skip


def test_get_checks_the_total_deadline_before_the_request_and_each_chunk():
    seen = []
    got = r.get(U, 10.0, bound=10**6, opener=opener_of(Resp(b"abc"), seen), clock=lambda: 0.0)
    assert got["data"] == b"abc" and seen == [10.0]  # the socket timeout never passes the deadline
    got = r.get(U, 0.0, bound=10, opener=opener_of(Resp(b"abc")), clock=lambda: 0.0)
    assert got["data"] is None and got["why"].startswith("TimeoutError")
    ticks = itertools.chain([0.0, 0.0], itertools.repeat(200.0))
    body = b"x" * (2 * r.CHUNK + 1)
    got = r.get(U, 100.0, bound=10**6, opener=opener_of(Resp(body)), clock=lambda: next(ticks))
    assert got["data"] is None and got["why"].startswith("TimeoutError")
    assert got["inbound"] == r.CHUNK
    ticks = itertools.chain([0.0, 0.0, 0.0], itertools.repeat(200.0))  # EOF read after it
    got = r.get(U, 100.0, bound=10**6, opener=opener_of(Resp(b"abc")), clock=lambda: next(ticks))
    assert got["data"] is None and got["why"].startswith("TimeoutError") and got["inbound"] == 3


def test_capture_counts_an_attempt_only_inside_its_window():
    clock = iter([M0 + dt.timedelta(minutes=i) for i in range(20)])
    plan = [F503, PARTIAL, ok_get(b"index", LM_OK)]
    sleeps = []
    data, rec = r.capture("https://x", M0, lambda: next(clock), getter=lambda u, d: plan.pop(0),
                          sleep=sleeps.append)  # fmt: skip
    assert data == b"index" and len(rec["attempts"]) == 3 and sleeps == [r.CAPTURE_WAIT_S] * 2
    assert rec["sha256"] == hashlib.sha256(b"index").hexdigest() and rec["last_modified"] == LM_OK
    assert rec["retrieved_utc"] == rec["attempts"][-1]["end_utc"]
    calls = []
    data, rec = r.capture("https://x", M0, lambda: M0 - dt.timedelta(seconds=1),
                          getter=lambda u, d: calls.append(u), sleep=noop)  # fmt: skip
    assert data is None and rec["attempts"][0]["why"] == "outside the window" and not calls
    end = M0 + dt.timedelta(seconds=r.CAPTURE_WINDOW_S)
    late = iter([end - dt.timedelta(seconds=1), end + dt.timedelta(seconds=1),
                 end + dt.timedelta(seconds=2)])  # fmt: skip
    data, rec = r.capture("https://x", M0, lambda: next(late), getter=lambda u, d: ok_get(b"x"),
                          sleep=noop)  # fmt: skip
    assert data is None and rec["attempts"][0]["why"] == "completed after the window"
    assert rec["attempts"][1]["why"] == "outside the window"
    data, rec = r.capture("https://x", M0, lambda: IN_WINDOW, getter=lambda u, d: F404, sleep=noop)
    assert data is None and [a["status"] for a in rec["attempts"]] == [404] * r.CAPTURE_ATTEMPTS


# --- eligibility --------------------------------------------------------------------------------


def _zero():
    return json.loads((ROOT / ZERO_REL).read_text(encoding="utf-8"))


def test_the_zero_count_query_is_the_runners_request():
    path = ROOT / "docs" / "validation" / "v0.5.19" / "lock" / "tools" / "caom_zero_count.py"
    spec = importlib.util.spec_from_file_location("caom_zero_count_v0519", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for s in (109, 110, 111):
        for rights in ("PUBLIC", None):
            assert mod.request(s, rights) == r.caom_request(s, rights)
    assert mod.URL == r.CAOM_URL


def test_the_committed_zero_count_record_checks_for_110_and_111_only():
    rec = _zero()
    assert r.zero_count_ok(rec, 110, LOCK_TS) is None
    assert r.zero_count_ok(rec, 111, LOCK_TS) is None
    assert "6032 public, 6043 in all, not zero" in r.zero_count_ok(rec, 109, LOCK_TS)
    assert "not completed before the lock" in r.zero_count_ok(rec, 110, "2026-12-03T18:53:31Z")


@pytest.mark.parametrize(
    "edit",
    [
        lambda q: q.update(response_text=q["response_text"] + " "),
        lambda q: q.update(status=500),
        lambda q: q["request"]["params"]["filters"].pop(),
        lambda q: q.update(url="https://elsewhere"),
        lambda q: q.update(count=1),
        lambda q: q.update(completed_utc="2026-12-03 18:53"),
        lambda q: q.update(sector=112),
    ],
)
def test_a_changed_zero_count_record_refuses(edit):
    rec = _zero()
    q = next(x for x in rec["queries"] if x["sector"] == 110 and x["rights"] == "PUBLIC")
    edit(q)
    assert "no checked pre-lock count" in r.zero_count_ok(rec, 110, LOCK_TS)


def caom_text(n: int) -> str:
    return json.dumps({"status": "COMPLETE", "data": [{"Column1": n}]})


def query(sector, rights, n, t0, t1=None):
    text = caom_text(n)
    return {"sector": sector, "rights": rights or "any", "request": r.caom_request(sector, rights),
            "url": r.CAOM_URL, "requested_utc": t0, "completed_utc": t1 or t0, "status": 200,
            "response_text": text, "response_sha256": hashlib.sha256(text.encode()).hexdigest(),
            "count": n, "why": None}  # fmt: skip


def rnd(step, t, pub, anyn=None, push=None, sector=110, start=None):
    """A post-lock count round of one sector: (PUBLIC, any) counts at UTC ``t`` (with ``start``,
    the PUBLIC query runs from ``start`` to the middle and the unfiltered one from the middle to
    ``t``, one after the other as N1 sends them: Codex lock round 14, non-blocking)."""
    anyn = pub if anyn is None else anyn
    s = start or t
    middle = r.utc_text(r.parse_utc(s) + (r.parse_utc(t) - r.parse_utc(s)) / 2)
    return {
        "step": step,
        "push_utc": push or t,
        "queries": [query(sector, "PUBLIC", pub, s, middle), query(sector, None, anyn, middle, t)],
    }


A1 = "2026-12-08T13:00:00Z"  # an hour after the lock
A2 = "2027-01-05T10:00:00Z"
ZERO_LATE = "2027-01-04T10:00:00Z"  # a zero count the day before A2
CUT = r.RELEASE_CUTOFF_UTC
CUT_1 = r.utc_text(r.parse_utc(CUT) - dt.timedelta(seconds=1))  # no request starts at the cutoff
DAY2 = "2027-01-05T00:00:00Z"  # A2's day begins


def mjd(t: str | dt.datetime) -> float:
    t = r.parse_utc(t) if isinstance(t, str) else t
    return (t - r.MJD_ZERO) / dt.timedelta(days=1)


def rel(first: str = DAY2, n: int = 5, nd: int | None = None) -> dict:
    """A checked release query (``release_of_record``): ``n`` rows, ``nd`` dated, the earliest
    ``t_obs_release`` at ``first`` (SOURCE-V0519 item 1)."""
    nd = n if nd is None else nd
    if nd == 0:
        return {"n": n, "n_dated": 0, "first_mjd": None, "last_mjd": None}
    return {"n": n, "n_dated": nd, "first_mjd": mjd(first), "last_mjd": mjd(first)}


def tap_body(n: int, first: str | dt.datetime | None = None, nd: int | None = None) -> bytes:
    """MAST's TAP answer to ``tap_release_query`` (CSV, CRLF, no Content-Length)."""
    nd = n if nd is None else nd
    if not nd:
        return f"{r.TAP_HEADER}\r\n{n},0,,\r\n".encode()
    m = mjd(first)
    return f"{r.TAP_HEADER}\r\n{n},{nd},{m!r},{m!r}\r\n".encode()


def tap_ok(data: bytes) -> dict:
    return ok_get(data) | {"declared": None}


REL = rel()  # the earliest release date at A2's day


FAILED = {"status": 503, "response_text": None, "count": None}


def failed_round(step, t, pub=0, anyn=0, failed="PUBLIC"):
    """A round with one failed query (``failed``: its rights) and one checked count."""
    qp, qa = query(110, "PUBLIC", pub, t), query(110, None, anyn, t)
    qp, qa = (qp | FAILED, qa) if failed == "PUBLIC" else (qp, qa | FAILED)
    return {"step": step, "push_utc": t, "queries": [qp, qa]}


def backwards(step, t0, t1, pub=0, anyn=0):
    """A round whose queries were completed before they were requested."""
    qs = [query(110, "PUBLIC", pub, t0, t1), query(110, None, anyn, t0, t1)]
    return {"step": step, "push_utc": t0, "queries": qs}


@pytest.mark.parametrize(
    ("drn", "zero_why", "rounds", "state"),
    [
        (set(), None, [rnd("c1", A1, 0), rnd("c2", A2, 5)], "eligible"),
        (
            set(),
            None,
            [rnd("c1", A1, 0), rnd("c2", CUT, 5, start=CUT_1)],
            "eligible",
        ),  # at the cutoff
        (set(), None, [rnd("c1", A1, 0), failed_round("c2", A2), rnd("c3", A2, 5)], "eligible"),
        (
            set(),
            None,
            [rnd("c1", A1, 0), rnd("c2", ZERO_LATE, 0, 9), rnd("c3", A2, 5)],
            "eligible",
        ),  # fmt: skip
        (None, None, [rnd("c1", A1, 0), rnd("c2", A2, 5)], "unresolved"),
        ({110}, None, [rnd("c1", A1, 0), rnd("c2", A2, 5)], "not eligible"),
        # Codex lock round 11, finding 3: missing pre-lock evidence is unresolved
        (set(), "no checked pre-lock count", [rnd("c1", A1, 0), rnd("c2", A2, 5)], "unresolved"),
        # finding 1: a later zero pushed too late does not displace an earlier qualifying one
        (
            set(),
            None,
            [
                rnd("c1", A1, 0),
                rnd("c2", "2027-01-05T09:58:00Z", 0, push="2027-01-05T09:59:30Z"),
                rnd("c3", A2, 5),
            ],
            "eligible",
        ),  # fmt: skip
        # finding 2: a verified zero after the first public count contradicts it
        (set(), None, [rnd("c1", A1, 0), rnd("c2", A2, 5), rnd("c3", A2, 0)], "unresolved"),
        (set(), None, [], "unresolved"),  # the post-lock count never ran
        (set(), None, [rnd("c1", A1, 5)], "unresolved"),  # public already at the first count
        (set(), None, [rnd("c1", A1, 0, 9), rnd("c2", A2, 5)], "unresolved"),  # no zero after lock
        (set(), None, [rnd("c1", A1, 0), rnd("c2", A2, 0)], "unresolved"),  # never public
        (set(), None, [rnd("c1", LOCK_TS, 0), rnd("c2", A2, 5)], "unresolved"),  # not after it
        (set(), None, [rnd("c1", A1, 0), rnd("c2", "2027-02-07T00:00:01Z", 5)], "unresolved"),
        (
            set(),
            None,
            [rnd("c1", A1, 0), rnd("c2", A2, 5, push="2027-02-07T00:00:01Z")],
            "unresolved",
        ),  # fmt: skip
        (set(), None, [rnd("c1", A1, 0), rnd("c2", A2, 5) | {"push_utc": None}], "unresolved"),
        (set(), None, [rnd("c1", A1, 0), rnd("c2", A2, 5, sector=111)], "unresolved"),
        # round 5, finding 1: a checked public count is never forgotten
        (
            set(),
            None,
            [failed_round("c1", A1, pub=5, failed="any"), rnd("c2", A1, 0), rnd("c3", A2, 5)],
            "unresolved",
        ),  # fmt: skip
        (
            set(),
            None,
            [rnd("c1", A1, 0), failed_round("c2", A2, pub=5, failed="any")],
            "unresolved",
        ),  # fmt: skip
        (set(), None, [rnd("c1", A1, 0), rnd("c2", A2, 5, 0)], "unresolved"),  # not consistent
        (set(), None, [rnd("c1", A1, 0, 9), rnd("c2", A2, 0), rnd("c3", A2, 5)], "unresolved"),
        (
            set(),
            None,
            [rnd("c1", A1, 0), failed_round("c2", A2, anyn=9), rnd("c3", A2, 5)],
            "eligible",
        ),  # listed, not public, after the zero  # fmt: skip
        # round 5, finding 2: the chronology of the zero, the public count and their pushes
        (set(), None, [rnd("c1", A1, 0) | {"push_utc": None}, rnd("c2", A2, 5)], "unresolved"),
        (set(), None, [rnd("c1", A1, 0, push=A2), rnd("c2", A2, 5)], "unresolved"),
        (
            set(),
            None,
            [rnd("c1", A1, 0), rnd("c2", A2, 5, push="2027-01-05T09:00:00Z")],
            "unresolved",
        ),  # the push precedes its observation  # fmt: skip
        (set(), None, [rnd("c1", "2026-12-08T12:00:30Z", 0), rnd("c2", A2, 5)], "unresolved"),
        (set(), None, [backwards("c1", A2, A1), rnd("c2", A2, 5)], "unresolved"),
        # round 6, finding 1: a verified positive with unusable times is still seen
        (
            set(),
            None,
            [backwards("c1", A2, A1, pub=5, anyn=5), rnd("c2", A2, 0), rnd("c3", A2, 5)],
            "unresolved",
        ),  # fmt: skip
        (
            set(),
            None,
            [backwards("c1", A2, A1, anyn=9), rnd("c2", A2, 0), rnd("c3", A2, 5)],
            "unresolved",
        ),  # fmt: skip
    ],
)
def test_sector_eligibility(drn, zero_why, rounds, state):
    got = r.sector_eligibility(110, LOCK_TS, drn, zero_why, rounds, REL)
    assert got["state"] == state and got["eligible"] is (state == "eligible"), got
    if state == "eligible":
        assert got["bracket"]["first_public"] == rounds[-1]["step"]
        assert got["t_obs_release_utc"] == r.utc_text(r.parse_utc(DAY2))


LATE_ANY = {  # finding 2: the PUBLIC answer completed on Jan 5, the unfiltered one on Jan 6
    "step": "c2",
    "push_utc": "2027-01-06T02:00:00Z",
    "queries": [query(110, "PUBLIC", 5, A2), query(110, None, 5, A2, "2027-01-06T01:00:00Z")],
}


@pytest.mark.parametrize(
    ("release", "rounds", "why"),
    [
        (REL, [rnd("c1", A1, 0), rnd("c2", A2, 5)], None),
        (
            rel(CUT),
            [rnd("c1", A1, 0), rnd("c2", CUT, 5, start=CUT_1)],
            None,
        ),  # the date at the cutoff
        (REL, [rnd("c1", A1, 0), rnd("c2", ZERO_LATE, 0), rnd("c3", A2, 5)], None),
        (None, [rnd("c1", A1, 0), rnd("c2", A2, 5)], "no checked release query"),
        (rel(n=0, nd=0), [rnd("c1", A1, 0), rnd("c2", A2, 5)], "no rows"),
        (rel(nd=4), [rnd("c1", A1, 0), rnd("c2", A2, 5)], "without a release date"),
        (rel(n=4), [rnd("c1", A1, 0), rnd("c2", A2, 5)], "fewer rows"),
        (rel(LOCK_TS), [rnd("c1", A1, 0), rnd("c2", A2, 5)], "strictly after the lock push"),
        (rel("2026-12-01T00:00:00Z"), [rnd("c1", A1, 0), rnd("c2", A2, 5)], "strictly after"),
        (rel("2026-12-08T12:00:01Z"), [rnd("c1", A1, 0), rnd("c2", A2, 5)], None),  # 1 s after
        # amendment 1, section 3 and limit 3: the date is not compared with the counts' times
        (rel("2027-02-07T00:00:01Z"), [rnd("c1", A1, 0), rnd("c2", CUT, 5, start=CUT_1)], None),
        (
            rel("2027-01-04T00:00:00Z"),
            [rnd("c1", A1, 0), rnd("c2", ZERO_LATE, 0), rnd("c3", A2, 5)],
            None,
        ),  # the controls' shape: a nominal date before a post-lock zero  # fmt: skip
        (rel(A1), [rnd("c1", A1, 0), rnd("c2", A2, 5)], None),
        (rel("2027-01-06T00:00:00Z"), [rnd("c1", A1, 0), rnd("c2", A2, 5)], None),
        (rel("2027-01-06T00:00:00Z"), [rnd("c1", A1, 0), LATE_ANY], None),
        # the bracket still decides: a date after the lock never rescues a failed bracket
        (REL, [rnd("c1", A1, 0, 9), rnd("c2", A2, 5)], "no qualifying zero count"),
        (REL, [rnd("c1", A1, 0), rnd("c2", A2, 5, 0)], "not a consistent"),
    ],
)
def test_t_obs_release_is_a_supporting_condition_only(release, rounds, why):
    """Pool rule amendment 1, section 3 (AMENDPREP-V0519 item 2): the release query must show
    rows, every one dated, not fewer than the first PUBLIC count, and its earliest
    ``t_obs_release`` strictly after the lock push; it does not date the release and is not
    compared with the counts' times; otherwise unresolved."""
    got = r.sector_eligibility(110, LOCK_TS, set(), None, rounds, release)
    if why is None:
        assert got["state"] == "eligible", got
    else:
        assert got["state"] == "unresolved" and why in got["why"], got


@pytest.mark.parametrize(
    ("body", "parsed"),
    [
        (
            b"n,n_dated,first_release,last_release\r\n7,7,61410.0,61411.5\r\n",
            {"n": 7, "n_dated": 7, "first_mjd": 61410.0, "last_mjd": 61411.5},
        ),
        (
            b"n,n_dated,first_release,last_release\r\n0,0,,\r\n",
            {"n": 0, "n_dated": 0, "first_mjd": None, "last_mjd": None},
        ),
        (b"n,n_dated,first_release,last_release\r\n7,7,61410.0,61411.5", None),  # no end
        (b"n,n_dated,first_release,last_release\r\n7,7,61410.0,61411.5\r\n\r\n", None),
        (b"n,n_dated,first_release,last_release\n7,7,61410.0,61411.5\n", None),
        (b"n,first_release,last_release\r\n7,61410.0,61411.5\r\n", None),
        (b"n,n_dated,first_release,last_release\r\n7,8,61410.0,61411.5\r\n", None),
        (b"n,n_dated,first_release,last_release\r\n7,7,61412.0,61411.5\r\n", None),
        (b"n,n_dated,first_release,last_release\r\n7,7,nan,61411.5\r\n", None),
        (b"n,n_dated,first_release,last_release\r\n7,7,,\r\n", None),
        (b"n,n_dated,first_release,last_release\r\n7,0,61410.0,61410.0\r\n", None),
        (b"n,n_dated,first_release,last_release\r\n-1,0,,\r\n", None),
        (b"n,n_dated,first_release,last_release\r\n7,7,61410.0,61411.5,1\r\n", None),
        (b"\xff", None),
        # Codex lock round 9, finding 3: never raises on a date or a digit it cannot convert
        (b"n,n_dated,first_release,last_release\r\n7,7,1e20,1e20\r\n", None),
        (b"n,n_dated,first_release,last_release\r\n7,7,61410.0,1e20\r\n", None),
        (
            "n,n_dated,first_release,last_release\r\n٧,٧,61410.0,61411.5\r\n".encode(),
            None,
        ),  # fmt: skip
        ("n,n_dated,first_release,last_release\r\n7,²,61410.0,61411.5\r\n".encode(), None),
        (b"n,n_dated,first_release,last_release\r\n+7,7,61410.0,61411.5\r\n", None),
    ],
)
def test_tap_release_of_reads_one_whole_aggregate_row(body, parsed):
    assert r.tap_release_of(body) == parsed


def test_the_release_query_is_one_aggregate_and_mjd_converts():
    q = r.tap_release_query(110)
    assert q.startswith("SELECT COUNT(*) AS n, COUNT(t_obs_release) AS n_dated, MIN(t_obs_release)")
    assert "sequence_number=110" in q and "t_exptime BETWEEN 119 AND 121" in q
    assert "provenance_name='SPOC'" in q and "dbo.obspointing" in q
    parts = urllib.parse.parse_qs(urllib.parse.urlsplit(r.tap_release_url(110)).query)
    assert parts == {"REQUEST": ["doQuery"], "LANG": ["ADQL"], "FORMAT": ["csv"], "QUERY": [q]}
    assert r.mjd_utc(61314.0) == r.parse_utc("2026-10-01T00:00:00Z")  # the Sector 107 control
    assert r.mjd_utc(61355.0) == r.parse_utc("2026-11-11T00:00:00Z")  # the Sector 108 control


class TapResp(io.BytesIO):
    def __init__(self, data, status=200, cut=None):
        super().__init__(data)
        self.status, self.headers, self.cut = status, {}, cut

    def read1(self, n=-1):
        got = super().read1(n)
        if not got and self.cut:
            raise http.client.IncompleteRead(b"", self.cut)
        return got

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_tap_get_reads_a_body_without_content_length():
    good = tap_body(7, DAY2)

    def tg(resp, **kw):
        return r.tap_get(U, 10.0, opener=lambda req, timeout: resp, clock=lambda: 0.0, **kw)

    got = tg(TapResp(good))
    assert got["data"] == good and got["why"] is None and got["declared"] is None
    cut = tg(TapResp(good[:-2], cut=2))
    assert cut["data"] is None and cut["why"].startswith("IncompleteRead")
    part = tg(TapResp(good[:-2]))
    assert part["data"] is None and "not a whole answer" in part["why"]
    big = tg(TapResp(good), bound=10)
    assert big["data"] is None and big["why"] == "above the byte bound"

    def err(req, timeout):
        raise urllib.error.HTTPError(U, 400, "bad", {}, io.BytesIO(b"ERROR: no column"))

    e = r.tap_get(U, 10.0, opener=err, clock=lambda: 0.0)
    assert e["status"] == 400 and e["data"] is None and e["response_bytes"] == b"ERROR: no column"
    # Codex lock round 11, finding 4: every byte received is kept, a failed answer's included
    assert part["response_bytes"] == good[:-2] and cut["response_bytes"] == good[:-2]
    assert got["response_bytes"] == good
    late = r.tap_get(U, 0.0, opener=lambda req, timeout: TapResp(good), clock=lambda: 1.0)
    assert late["data"] is None and "deadline" in late["why"]


def test_tap_get_checks_a_supplied_content_length():
    good = tap_body(7, DAY2)  # Codex lock round 9, finding 2

    def tg(length):
        resp = TapResp(good)
        resp.headers = {"Content-Length": length}
        return r.tap_get(U, 10.0, opener=lambda req, timeout: resp, clock=lambda: 0.0)

    ok = tg(str(len(good)))
    assert ok["data"] == good and ok["declared"] == str(len(good)) and ok["why"] is None
    padded = tg("0" + str(len(good)))  # Codex lock round 11, finding 5: a leading zero is equal
    assert padded["data"] == good and padded["why"] is None
    for wrong in (str(len(good) + 1), str(len(good) - 1), "x", "+" + str(len(good)), " 1", "٧"):
        bad = tg(wrong)
        assert bad["data"] is None and "Content-Length" in bad["why"], wrong


def test_a_failed_tap_attempt_keeps_its_bytes():
    """Codex lock round 11, finding 4: a whole HTTP 200 answer that does not parse is recorded
    with its bytes (base64) and their SHA-256."""
    bad = b"n,n_dated\r\n7,7\r\n"
    times = iter([IN_WINDOW + dt.timedelta(seconds=k) for k in range(2 * r.CAPTURE_ATTEMPTS)])

    def getter(u, d):
        return r.tap_get(u, 10.0, opener=lambda req, timeout: TapResp(bad), clock=lambda: 0.0)

    rec = r.release_capture(110, M0, lambda: next(times), getter=getter, sleep=lambda s: None)
    assert rec["release"] is None
    atts = rec["capture"]["attempts"]
    assert len(atts) == r.CAPTURE_ATTEMPTS
    for a in atts:
        assert base64.b64decode(a["response_base64"]) == bad
        assert a["sha256"] == hashlib.sha256(bad).hexdigest() and "not a whole" in a["why"]


def test_a_long_digit_count_is_no_parse():
    body = f"{r.TAP_HEADER}\r\n{'9' * 5000},7,61410.0,61411.5\r\n".encode()
    assert r.tap_release_of(body) is None  # finding 5: never raises


class CutBody(io.BytesIO):
    """A body whose read fails after ``n`` bytes, with ``extra`` as the failure's partial."""

    def __init__(self, data, n, extra=b""):
        super().__init__(data)
        self.n, self.extra = n, extra

    def read1(self, k=-1):
        if self.tell() >= self.n:
            raise http.client.IncompleteRead(self.extra, 99)
        return super().read1(min(k, self.n - self.tell()))


def test_read_body_keeps_the_bytes_received_before_a_failure():
    assert r.read_body(io.BytesIO(b"x" * 200_000)) == b"x" * 200_000
    with pytest.raises(r.BodyReadError) as exc:
        r.read_body(CutBody(b"abcdefgh", 5, extra=b"fg"))
    assert exc.value.partial == b"abcdefg" and "IncompleteRead" in str(exc.value)


def test_a_failed_count_query_keeps_the_bytes_received():
    def poster(url, body, timeout):
        raise r.BodyReadError("TimeoutError: timed out", b'{"status": "COMPL')

    q = r.caom_query(110, "PUBLIC", now=lambda: r.parse_utc(A1), poster=poster)
    assert q["response_text"] == '{"status": "COMPL' and q["count"] is None
    assert q["response_sha256"] == hashlib.sha256(b'{"status": "COMPL').hexdigest()
    assert q["why"].startswith("BodyReadError")

    def err(url, body, timeout):
        raise urllib.error.HTTPError(url, 503, "busy", {}, CutBody(b"busy now", 4))

    e = r.caom_query(110, None, now=lambda: r.parse_utc(A1), poster=err)
    assert e["status"] == 503 and e["response_text"] == "busy" and e["count"] is None


def test_a_release_capture_checks_and_a_changed_one_does_not():
    times = iter([IN_WINDOW, IN_WINDOW + dt.timedelta(seconds=2)])
    good = tap_body(7, DAY2)
    rec = r.release_capture(110, M0, lambda: next(times),
                            getter=lambda u, d: tap_ok(good) if u == r.tap_release_url(110)
                            else pytest.fail(u))  # fmt: skip
    got = r.release_of_record(rec, 110)
    assert got["n"] == 7 and r.mjd_utc(got["first_mjd"]) == r.parse_utc(DAY2)
    assert rec["capture"]["sha256"] == hashlib.sha256(good).hexdigest()
    assert got["retrieved"] == IN_WINDOW + dt.timedelta(seconds=2)
    assert r.release_of_record(rec, 111) is None  # another sector's URL
    for edit in (
        lambda x: x.update(text=x["text"].replace("7,7", "8,8")),
        lambda x: x.update(release=x["release"] | {"n": 8}),
        lambda x: x["capture"].update(url=U),
        lambda x: x["capture"].update(retrieved_utc=None),
        lambda x: x.update(text=None),
    ):
        bad = copy.deepcopy(rec)
        edit(bad)
        assert r.release_of_record(bad, 110) is None
    assert r.release_of_record(None, 110) is None
    # Codex lock round 14, finding 2: the attempts are checked against the window and the wait
    day_before = r.utc_text(M0 - dt.timedelta(days=1))
    after = r.utc_text(M0 + dt.timedelta(seconds=r.CAPTURE_WINDOW_S + 1))
    failed = {"start_utc": r.utc_text(M0), "end_utc": r.utc_text(M0), "status": 503,
              "why": "HTTP 503"}  # fmt: skip
    ok = copy.deepcopy(rec)
    ok["capture"]["attempts"].insert(0, failed)  # an hour before: the wait holds
    assert r.release_of_record(ok, 110) == got

    def stale(x):  # the same answer, captured the day before the cutoff
        x["capture"]["attempts"][-1].update(start_utc=day_before, end_utc=day_before)
        x["capture"].update(retrieved_utc=day_before)

    def late(x):  # completed after the window
        x["capture"]["attempts"][-1].update(end_utc=after)
        x["capture"].update(retrieved_utc=after)

    def soon(x):  # an earlier failure that ended right before the accepted start
        a = x["capture"]["attempts"][-1]
        x["capture"]["attempts"].insert(0, failed | {"start_utc": a["start_utc"],
                                                     "end_utc": a["start_utc"]})  # fmt: skip

    for edit in (
        stale,
        late,
        soon,
        lambda x: x["capture"]["attempts"].insert(0, dict(x["capture"]["attempts"][-1])),
        lambda x: x["capture"].update(
            attempts=[failed] * r.CAPTURE_ATTEMPTS + x["capture"]["attempts"]
        ),  # fmt: skip
        lambda x: x["capture"]["attempts"][-1].update(status=503),
        lambda x: x["capture"]["attempts"][-1].update(start_utc=None),
        lambda x: x["capture"].update(attempts=[]),
    ):
        bad = copy.deepcopy(rec)
        edit(bad)
        assert r.release_of_record(bad, 110) is None


def test_caom_query_records_the_response_and_never_raises():
    times = iter([r.parse_utc(A1), r.parse_utc(A1) + dt.timedelta(seconds=1)] * 4)
    seen = []

    def poster(url, body, timeout):
        seen.append((url, urllib.parse.parse_qs(body.decode())["request"][0], timeout))
        return 200, caom_text(0).encode()

    q = r.caom_query(110, "PUBLIC", lambda: next(times), poster)
    assert json.loads(seen[0][1]) == r.caom_request(110, "PUBLIC") and seen[0][2] == r.SOCKET_S
    assert q["count"] == 0 and r.count_of_query(q, 110, "PUBLIC") == 0
    assert q["requested_utc"] < q["completed_utc"] and r.count_of_query(q, 110, None) is None

    def fail(url, body, timeout):
        raise urllib.error.HTTPError(url, 503, "busy", {}, io.BytesIO(b"busy page"))

    q = r.caom_query(110, None, lambda: next(times), fail)
    assert q["status"] == 503 and q["count"] is None and r.count_of_query(q, 110, None) is None
    assert q["response_text"] == "busy page"  # round 5, finding 3: the error body is kept
    assert q["response_sha256"] == hashlib.sha256(b"busy page").hexdigest()

    q = r.caom_query(110, None, lambda: next(times), lambda u, b, t: (200, b"\xff\xfe"))
    assert q["response_text"] is None and q["response_base64"] == "//4=" and q["count"] is None
    assert q["response_sha256"] == hashlib.sha256(b"\xff\xfe").hexdigest()

    def boom(url, body, timeout):
        raise TimeoutError("slow")

    assert r.caom_query(110, None, lambda: next(times), boom)["why"].startswith("TimeoutError")

    def truncated(url, body, timeout):  # round 6, finding 2: a truncated read keeps its bytes
        raise http.client.IncompleteRead(b'{"status"', 40)

    times = iter([r.parse_utc(A1)] * 4)
    q = r.caom_query(110, None, lambda: next(times), truncated)
    assert q["why"].startswith("IncompleteRead") and q["response_text"] == '{"status"'
    assert q["response_sha256"] == hashlib.sha256(b'{"status"').hexdigest() and q["count"] is None

    class Cut(io.BytesIO):
        def read(self, *a):
            raise http.client.IncompleteRead(b"bus", 9)

        read1 = read  # read_body reads in read1 chunks (Codex lock round 11, finding 4)

    def cut_error(url, body, timeout):
        raise urllib.error.HTTPError(url, 503, "busy", {}, Cut())

    q = r.caom_query(110, None, lambda: next(times), cut_error)
    assert q["status"] == 503 and q["response_text"] == "bus" and q["count"] is None


class FakeSock:
    """A socket whose stream is ``raw`` (an HTTP/1.1 response, head and body)."""

    def __init__(self, raw: bytes):
        self.f = io.BytesIO(raw)

    def makefile(self, *_a, **_k):
        return self.f


def http_response(body: bytes, declared: int | None = None, status: int = 200):
    """A real ``http.client.HTTPResponse`` with ``body`` and a declared Content-Length."""
    n = len(body) if declared is None else declared
    head = f"HTTP/1.1 {status} X\r\nContent-Length: {n}\r\n\r\n".encode()
    resp = http.client.HTTPResponse(FakeSock(head + body))
    resp.begin()
    return resp


def test_read_body_refuses_a_body_shorter_than_its_declared_length():
    """Codex lock round 12, finding 1: ``HTTPResponse.read1`` returns no bytes at a premature end
    of a declared body; a whole count answer cut short of its Content-Length is a failed read."""
    body = caom_text(0).encode()
    assert r.read_body(http_response(body)) == body
    with pytest.raises(r.BodyReadError) as exc:
        r.read_body(http_response(body, declared=len(body) + 10))
    assert exc.value.partial == body and "declared" in str(exc.value)
    assert r.caom_count_of(body) == 0  # the cut answer parses: only the length shows it is cut

    def poster(url, data, timeout):
        return 200, r.read_body(http_response(body, declared=len(body) + 10))

    q = r.caom_query(110, "PUBLIC", lambda: r.parse_utc(A1), poster)
    assert q["count"] is None and q["why"].startswith("BodyReadError")
    assert q["response_text"] == body.decode() and r.count_of_query(q, 110, "PUBLIC") is None

    def err(url, data, timeout):
        raise urllib.error.HTTPError(url, 503, "busy", {},
                                     http_response(b"busy", declared=9, status=503))  # fmt: skip

    e = r.caom_query(110, None, lambda: r.parse_utc(A1), err)
    assert e["status"] == 503 and e["response_text"] == "busy"


class ChunkThenTimeout(io.BytesIO):
    """An error body that yields one 4-byte chunk, then times out with no partial bytes."""

    def read1(self, n=-1):
        if self.tell():
            raise TimeoutError("timed out")
        return super().read1(4)


def test_an_http_error_tap_body_keeps_the_chunks_received():
    """Codex lock round 12, finding 2: an HTTP error's TAP body is read in chunks, and a chunk
    received before a later failure is kept with its digest."""

    def err(req, timeout):
        raise urllib.error.HTTPError(U, 503, "busy", {}, ChunkThenTimeout(b"busy page"))

    e = r.tap_get(U, 10.0, opener=err, clock=lambda: 0.0)
    assert e["status"] == 503 and e["why"] == "HTTP 503" and e["data"] is None
    assert e["response_bytes"] == b"busy" and e["inbound"] == 4
    times = iter([IN_WINDOW + dt.timedelta(seconds=k) for k in range(2 * r.CAPTURE_ATTEMPTS)])
    rec = r.release_capture(110, M0, lambda: next(times), sleep=noop,
                            getter=lambda u, d: r.tap_get(u, 10.0, opener=err,
                                                          clock=lambda: 0.0))  # fmt: skip
    att = rec["capture"]["attempts"][0]
    assert base64.b64decode(att["response_base64"]) == b"busy"
    assert att["sha256"] == hashlib.sha256(b"busy").hexdigest()


def ticking(start: str = A1):
    """A clock that advances one second per reading, and a sleep that advances it."""
    t = [r.parse_utc(start)]

    def now():
        t[0] += dt.timedelta(seconds=1)
        return t[0]

    def sleep(s):
        t[0] += dt.timedelta(seconds=s)

    return now, sleep, t


def scripted(*answers):
    """A count poster that gives ``answers`` in turn (an exception is raised)."""
    it = iter(answers)

    def poster(url, body, timeout):
        a = next(it)
        if isinstance(a, BaseException):
            raise a
        return a

    return poster


def never(url, body, timeout):
    """A count poster that must not be called (``pytest.fail`` is not caught as a failure)."""
    pytest.fail(f"a count request was sent to {url}")


def test_a_count_query_repeats_only_until_a_verified_answer():
    """APPLY-V0519 item 4 (N6): an attempt without a complete, verified answer is repeated within
    the retry limit; a verified answer, zero included, is final."""
    now, sleep, _t = ticking()
    ok0 = (200, caom_text(0).encode())
    q = r.count_query(110, "PUBLIC", now, scripted(ok0), sleep)
    assert q["count"] == 0 and q["earlier_attempts"] == []  # final at once: never repeated
    busy = urllib.error.HTTPError(U, 503, "busy", {}, io.BytesIO(b"busy"))
    cut = http.client.IncompleteRead(b'{"sta', 9)
    q = r.count_query(110, "PUBLIC", now, scripted(busy, cut, (200, b"<html>"), ok0), sleep)
    whys = [a["why"] for a in q["earlier_attempts"]]
    assert q["count"] == 0 and len(whys) == 3 and whys[0] == "HTTP 503"
    assert whys[1].startswith("IncompleteRead") and whys[2] is None  # a 200 that is no count
    assert q["earlier_attempts"][2]["response_text"] == "<html>"
    got = r.checked_counts([q], 110)
    assert got["PUBLIC"][0] == 0 and got["PUBLIC"][1] == r.parse_utc(q["requested_utc"])
    first = r.parse_utc(q["earlier_attempts"][0]["completed_utc"])
    second = r.parse_utc(q["earlier_attempts"][1]["requested_utc"])
    assert second - first >= dt.timedelta(seconds=r.COUNT_WAIT_S)
    q = r.count_query(110, None, now, scripted(*[busy] * r.COUNT_ATTEMPTS), sleep)
    assert q["count"] is None and len(q["earlier_attempts"]) == r.COUNT_ATTEMPTS - 1
    assert r.checked_counts([q], 110) == {}
    now, sleep, t = ticking(r.RELEASE_CUTOFF_UTC)  # no attempt starts at or after the cutoff
    t[0] -= dt.timedelta(seconds=r.COUNT_WAIT_S + 2)
    q = r.count_query(110, None, now, scripted(busy, ok0), sleep)
    assert q["count"] is None and q["earlier_attempts"] == []


def test_a_retry_record_that_does_not_check_times_nothing():
    """A verified count whose earlier attempts do not check (too many, a verified one repeated,
    out of order) still counts as seen but cannot time anything (``retries_ok``)."""
    now, sleep, _t = ticking()
    busy = urllib.error.HTTPError(U, 503, "busy", {}, io.BytesIO(b"busy"))
    q = r.count_query(110, "PUBLIC", now, scripted(busy, (200, caom_text(3).encode())), sleep)
    assert r.retries_ok(q, 110, "PUBLIC") and r.checked_counts([q], 110)["PUBLIC"][1] is not None
    verified = query(110, "PUBLIC", 0, A1)
    early = r.utc_text(r.parse_utc(q["requested_utc"]) - dt.timedelta(seconds=1))
    for edit in (
        lambda x: x.update(earlier_attempts=x["earlier_attempts"] * r.COUNT_ATTEMPTS),
        lambda x: x["earlier_attempts"].append(verified),
        lambda x: x["earlier_attempts"][0].update(completed_utc=x["completed_utc"]),
        lambda x: x["earlier_attempts"][0].update(completed_utc=early),  # round 13, finding 3
        lambda x: x["earlier_attempts"][0].update(request=r.caom_request(111, "PUBLIC")),
        lambda x: x["earlier_attempts"][0].update(url=U),
        lambda x: x.update(requested_utc=r.RELEASE_CUTOFF_UTC, completed_utc=r.RELEASE_CUTOFF_UTC),
        lambda x: x["earlier_attempts"][0].update(requested_utc=None),
        lambda x: x.update(earlier_attempts={"a": 1}),
        lambda x: x.update(earlier_attempts=[1]),
    ):
        bad = copy.deepcopy(q)
        edit(bad)
        assert not r.retries_ok(bad, 110, "PUBLIC")
        assert r.checked_counts([bad], 110)["PUBLIC"] == (3, None, None)


def test_an_earlier_verified_positive_is_always_seen():
    """Codex lock round 13, finding 2: a recorded retry after a verified positive attempt cannot
    hide it; it is seen, with unusable times."""
    final = query(110, "PUBLIC", 0, A2) | {"earlier_attempts": [query(110, "PUBLIC", 5, A1)]}
    assert r.checked_counts([final], 110) == {"PUBLIC": (5, None, None)}
    rounds = [
        {"step": "count-001", "push_utc": A2, "queries": [final, query(110, None, 0, A2)]},
        rnd("count-002", "2027-01-06T10:00:00Z", 0),
        rnd("count-003", "2027-01-07T10:00:00Z", 5),
    ]
    got = r.sector_eligibility(110, LOCK_TS, set(), None, rounds, REL)
    assert got["state"] == "unresolved" and not got["eligible"]


def test_no_count_request_is_sent_at_or_after_the_cutoff():
    """Codex lock round 13, finding 1: one clock reading right before each POST decides."""
    sent = []

    def poster(url, body, timeout):
        sent.append(url)
        return 503, b"busy"

    cut = r.parse_utc(r.RELEASE_CUTOFF_UTC)
    assert r.caom_query(110, "PUBLIC", lambda: cut, poster, cutoff=cut) is None and not sent
    now, sleep, t = ticking(r.RELEASE_CUTOFF_UTC)
    t[0] -= dt.timedelta(seconds=1)  # the reading before the first POST is the cutoff
    assert r.count_query(110, "PUBLIC", now, poster, sleep) is None and not sent
    t[0] = cut - dt.timedelta(seconds=r.COUNT_WAIT_S + 3)  # the retry's reading is the cutoff
    q = r.count_query(110, "PUBLIC", now, poster, sleep)
    assert len(sent) == 1 and q["earlier_attempts"] == [] and q["status"] == 503
    assert r.parse_utc(q["requested_utc"]) < cut


def test_a_count_round_repeats_a_failed_query_and_the_bracket_holds(tmp_path):
    w = RunWorld(tmp_path, released={110: r.parse_utc(A2), 111: r.parse_utc(A2)})
    r.step_lock_record(w.run, LC)
    calls = []

    def flaky(url, body, timeout):  # the first query of each round fails once
        calls.append(w.clock[0])
        if len(calls) in (1, 6):
            raise TimeoutError("slow")
        return w.poster(url, body, timeout)

    for t in (A1, A2):
        w.clock[0] = r.parse_utc(t)
        r.step_count(w.run, poster=flaky, sleep=w.sleep)
    assert len(calls) == 10 and calls[1] - calls[0] == dt.timedelta(seconds=r.COUNT_WAIT_S)
    c1 = w.run.load("count-001")
    assert [len(q["earlier_attempts"]) for q in c1["queries"]] == [1, 0, 0, 0]
    assert c1["queries"][0]["earlier_attempts"][0]["why"] == "TimeoutError: slow"
    w.clock[0] = IN_WINDOW
    el = r.step_eligibility(w.run, getter=w.getter)
    assert el["eligible"] == [110, 111]
    with pytest.raises(r.StepRefused, match="no supporting request is repeated"):
        r.step_eligibility(w.run, getter=lambda u, d: pytest.fail(u))  # round 13, finding 4


def test_a_round_reaching_the_cutoff_keeps_only_the_queries_sent(tmp_path):
    """Codex lock round 13, finding 1: queries not sent before the cutoff are left out of the
    round; a round with none is refused."""
    w = RunWorld(tmp_path, released={})
    r.step_lock_record(w.run, LC)
    cut = r.parse_utc(r.RELEASE_CUTOFF_UTC)

    def busy_then_late(url, body, timeout):  # every answer fails; the clock reaches the cutoff
        return 503, b"busy"

    w.clock[0] = cut - dt.timedelta(seconds=r.COUNT_WAIT_S * 2 + 1)
    c = r.step_count(w.run, poster=busy_then_late, sleep=w.sleep)
    assert [(q["sector"], q["rights"]) for q in c["queries"]] == [(110, "PUBLIC")]
    assert len(c["queries"][0]["earlier_attempts"]) == 2
    assert all(r.parse_utc(a["requested_utc"]) < cut
               for a in [*c["queries"][0]["earlier_attempts"], c["queries"][0]])  # fmt: skip


class Crash(BaseException):
    """A hard stop inside a request or a wait (never caught as a transfer failure)."""


def ledger(tmp_path, key="q"):
    return r.Journal(tmp_path / f"{key}.jsonl", {"kind": "attempt-ledger"},
                     tmp_path / f"{key}.lock")  # fmt: skip


def kinds(path):
    return [json.loads(x).get("kind") for x in path.read_text().splitlines()]


def test_a_restarted_eligibility_reuses_each_finished_supporting_capture(tmp_path):
    """Codex lock round 13, finding 4, round 14, finding 1, and round 15, findings 1 and 3: each
    sector's supporting request has its attempt record, pushed to origin after every record; a
    restart reuses a verified answer, and closes an attempt started without a recorded outcome
    as ``unfinished`` (counted as used) and sends nothing (that sector is unresolved)."""
    w = RunWorld(tmp_path)
    r.step_lock_record(w.run, LC)
    w.counts(A1, A2)
    w.clock[0] = IN_WINDOW
    asked = []

    def crash_at_111(url, deadline):
        asked.append(url)
        if url == r.tap_release_url(111):
            raise RuntimeError("the machine stopped")
        return w.getter(url, deadline)

    with pytest.raises(RuntimeError):
        r.step_eligibility(w.run, getter=crash_at_111)
    assert asked == [r.tap_release_url(110), r.tap_release_url(111)]
    p110, p111 = (r.attempt_rel(f"eligibility-{s}") for s in (110, 111))
    assert kinds(tmp_path / p110) == ["attempt-ledger", "start", "outcome"]
    assert kinds(tmp_path / p111) == ["attempt-ledger", "start"]
    assert w.snap[p111] == (tmp_path / p111).read_bytes()  # the start was pushed before the GET
    assert not list((w.run.cache / "attempts").glob("*.lock"))
    el = r.step_eligibility(w.run, getter=lambda u, d: pytest.fail(f"a request again: {u}"))
    assert el["eligible"] == [110] and el["release_dates"]["110"]["release"] is not None
    a111 = el["release_dates"]["111"]
    assert a111["release"] is None and len(a111["capture"]["attempts"]) == 1
    assert a111["capture"]["attempts"][0]["attempt_state"] == r.UNFINISHED
    assert kinds(tmp_path / p111) == ["attempt-ledger", "start", "outcome"]
    assert w.snap[p111] == (tmp_path / p111).read_bytes()  # the closure is pushed too


def test_a_count_attempt_is_kept_before_the_next_one(tmp_path):
    """Codex lock round 14, finding 4: each attempt's start is recorded before its POST and its
    outcome before any wait; a restart keeps the original limit and wait, reuses a verified
    answer, and sends nothing after an attempt started without a recorded outcome."""
    now, sleep, _t = ticking()
    sent = []

    def busy(url, body, timeout):
        sent.append(url)
        return 503, b"busy"

    def stop(_s):
        raise Crash

    led = ledger(tmp_path, "a")  # a crash in the wait after a recorded failure
    with pytest.raises(Crash):
        r.count_query(110, "PUBLIC", now, busy, stop, ledger=led)
    led.close()
    led = ledger(tmp_path, "a")
    q = r.count_query(110, "PUBLIC", now, busy, sleep, ledger=led)
    led.close()
    assert len(sent) == r.COUNT_ATTEMPTS and len(q["earlier_attempts"]) == r.COUNT_ATTEMPTS - 1
    assert r.retries_ok(q, 110, "PUBLIC")  # the wait held across the restart
    assert kinds(tmp_path / "a.jsonl") == ["attempt-ledger"] + ["start", "outcome"] * len(sent)
    led = ledger(tmp_path, "a")  # the limit is spent: nothing more
    again = r.count_query(110, "PUBLIC", now, busy, sleep, ledger=led)
    led.close()
    assert len(sent) == r.COUNT_ATTEMPTS and again == q

    led = ledger(tmp_path, "b")  # a verified answer is reused, never asked again
    first = r.count_query(110, "PUBLIC", now, scripted((200, caom_text(3).encode())), sleep,
                          ledger=led)  # fmt: skip
    led.close()
    led = ledger(tmp_path, "b")
    assert r.count_query(110, "PUBLIC", now, never, sleep, ledger=led) == first
    led.close()

    led = ledger(tmp_path, "c")  # a crash inside the POST: started, no outcome
    with pytest.raises(Crash):
        r.count_query(110, "PUBLIC", now, scripted(Crash()), sleep, ledger=led)
    led.close()
    led = ledger(tmp_path, "c")
    q = r.count_query(110, "PUBLIC", now, never, sleep, ledger=led)
    led.close()
    assert q["count"] is None and "no recorded outcome" in q["why"]
    assert q["earlier_attempts"] == [] and r.checked_counts([q], 110) == {}

    led = ledger(tmp_path, "d")  # an outcome without its start: a stop for the maintainer
    led.append({"kind": "outcome", "n": 1, "attempt": {}})
    with pytest.raises(r.StepRefused, match="out of order"):
        r.count_query(110, "PUBLIC", now, never, sleep, ledger=led)
    led.close()


def test_a_supporting_capture_keeps_each_attempt_across_a_restart(tmp_path):
    """Codex lock round 14, finding 1: a restart after recorded failures keeps the limit, the
    window and the wait; a crash inside a GET sends nothing more; an accepted answer is reused."""
    now, sleep, t = ticking(r.utc_text(IN_WINDOW))
    asked = []

    def busy(url, deadline):
        asked.append(url)
        return dict(F503)

    def stop(_s):
        raise Crash

    led = ledger(tmp_path, "a")
    with pytest.raises(Crash):
        r.capture(U, M0, now, getter=busy, sleep=stop, ledger=led)
    led.close()
    led = ledger(tmp_path, "a")
    data, rec = r.capture(U, M0, now, getter=busy, sleep=sleep, ledger=led)
    led.close()
    assert data is None and len(asked) == len(rec["attempts"]) == r.CAPTURE_ATTEMPTS
    spans = [(r.parse_utc(a["start_utc"]), r.parse_utc(a["end_utc"])) for a in rec["attempts"]]
    assert all(e + dt.timedelta(seconds=r.CAPTURE_WAIT_S) <= s2
               for (_, e), (s2, _) in zip(spans, spans[1:], strict=False))  # fmt: skip

    good = tap_body(7, DAY2)
    led = ledger(tmp_path, "b")
    data, rec = r.capture(U, M0, now, getter=lambda u, d: tap_ok(good), sleep=sleep, ledger=led)
    led.close()
    led = ledger(tmp_path, "b")
    again = r.capture(U, M0, now, getter=lambda u, d: pytest.fail(u), sleep=sleep, ledger=led)
    led.close()
    assert data == good and again == (data, rec)

    led = ledger(tmp_path, "c")

    def crash(url, deadline):
        raise Crash

    with pytest.raises(Crash):
        r.capture(U, M0, now, getter=crash, sleep=sleep, ledger=led)
    led.close()
    led = ledger(tmp_path, "c")
    data, rec = r.capture(U, M0, now, getter=lambda u, d: pytest.fail(u), sleep=sleep,
                          ledger=led)  # fmt: skip
    led.close()
    assert data is None and "no recorded outcome" in rec["attempts"][-1]["why"]


def test_a_restarted_count_round_keeps_its_verified_answers(tmp_path):
    """Codex lock round 14, finding 4: a crash after the first verified PUBLIC positive; the
    restart reuses it (no repeat that could answer zero), sends nothing for the interrupted
    query, and finishes the round under its own number."""
    w = RunWorld(tmp_path, released={110: r.parse_utc(A1), 111: None})
    r.step_lock_record(w.run, LC)
    w.clock[0] = r.parse_utc(A1)
    sent = []

    def crash_second(url, body, timeout):
        sent.append(body)
        if len(sent) == 2:
            raise Crash
        return w.poster(url, body, timeout)

    with pytest.raises(Crash):
        r.step_count(w.run, poster=crash_second, sleep=w.sleep)
    assert not w.run.exists("count-001")
    w.released[110] = None  # a repeated request would now answer zero
    sent.clear()

    def counted(url, body, timeout):
        sent.append(body)
        return w.poster(url, body, timeout)

    r.step_count(w.run, poster=counted, sleep=w.sleep)
    c1 = w.run.load("count-001")
    assert len(sent) == 2  # sector 111 only
    assert [(q["sector"], q["rights"], q["count"]) for q in c1["queries"]] == [
        (110, "PUBLIC", 7),
        (110, "any", None),
        (111, "PUBLIC", 0),
        (111, "any", 0),
    ]
    assert "no recorded outcome" in c1["queries"][1]["why"]
    assert r.checked_counts(c1["queries"], 110)["PUBLIC"][0] == 7


def test_a_pushed_only_step_refuses_before_any_request(tmp_path):
    """Codex lock round 14, finding 3: an eligibility or a count known only from the pushed
    history (no file, never committed in this checkout) refuses with no request."""
    w = RunWorld(tmp_path)
    r.step_lock_record(w.run, LC)
    w.counts(A1)
    el = w.run.rel("eligibility")
    run = w.make(pushed=lambda rel: "a" * 40 if rel == el else w.pushed(rel))
    w.clock[0] = r.parse_utc(A2)
    with pytest.raises(r.StepRefused, match="no more counts"):
        r.step_count(run, poster=never, sleep=w.sleep)
    w.clock[0] = IN_WINDOW
    with pytest.raises(r.StepRefused, match="no supporting request"):
        r.step_eligibility(run, getter=lambda u, d: pytest.fail(u))
    c2 = w.run.rel(r.count_step(2))
    run = w.make(pushed=lambda rel: "a" * 40 if rel == c2 else w.pushed(rel))
    with pytest.raises(r.StepRefused, match="committed but is missing"):
        r.count_steps(run)
    w.clock[0] = r.parse_utc(A2)
    with pytest.raises(r.StepRefused, match="committed but is missing"):
        r.step_count(run, poster=never, sleep=w.sleep)


def test_an_attempt_ledger_of_another_binding_or_left_locked_refuses(tmp_path):
    """Codex lock round 14, findings 1 and 4: a record bound to something else, or a writer's
    lock left by a crash, is a stop for the maintainer: never overwritten, never a new budget."""
    w = RunWorld(tmp_path)
    r.step_lock_record(w.run, LC)
    w.clock[0] = r.parse_utc(A1)
    key = "count-001-110-PUBLIC"
    other = r.open_ledger(w.run, key, {"step": "count-009"})  # pushed with another binding
    other.append({"kind": "start", "n": 1, "reserved_utc": A1})
    other.close()
    with pytest.raises(r.StepRefused, match="does not check"):
        r.step_count(w.run, poster=never, sleep=w.sleep)
    w2 = RunWorld(tmp_path / "w2")
    r.step_lock_record(w2.run, LC)
    w2.clock[0] = r.parse_utc(A1)
    d2 = w2.run.cache / "attempts"
    d2.mkdir(parents=True, exist_ok=True)
    (d2 / f"{key}.lock").write_text("1")  # a writer's lock left by a crash
    with pytest.raises(r.StepRefused, match="does not check"):
        r.step_count(w2.run, poster=never, sleep=w2.sleep)
    assert not (w2.root / r.attempt_rel(key)).exists()


def test_the_pushed_attempt_record_decides_not_the_local_file(tmp_path):
    """Codex lock round 15, finding 1 (ADOPT2-V0519 item 4): the pushed history is the
    authoritative attempt record. A local record rolled back to a shorter prefix, a diverging
    one, a checkout whose last commit is not the pushed one, or a commit never pushed sends no
    request and stops; a missing local file is restored from its pushed blob and reused."""
    w = RunWorld(tmp_path, released={110: r.parse_utc(A1), 111: None})
    r.step_lock_record(w.run, LC)
    key = "count-001-110-PUBLIC"
    rel = r.attempt_rel(key)
    w.clock[0] = r.parse_utc(A1)
    sent = []

    def crash_any(url, body, timeout):  # 110 PUBLIC answered and pushed; then a crash
        sent.append(body)
        if len(sent) == 2:
            raise Crash
        return w.poster(url, body, timeout)

    with pytest.raises(Crash):
        r.step_count(w.run, poster=crash_any, sleep=w.sleep)
    full = (tmp_path / rel).read_bytes()
    assert full == w.snap[rel] and kinds(tmp_path / rel) == ["attempt-ledger", "start", "outcome"]
    header_only = full.splitlines(keepends=True)[0]
    for local in (header_only, full + full.splitlines(keepends=True)[-1], b""):
        (tmp_path / rel).write_bytes(local)  # rolled back, diverging, emptied
        with pytest.raises(r.StepRefused, match="differs from its pushed record"):
            r.step_count(w.run, poster=never, sleep=w.sleep)
    (tmp_path / rel).unlink()  # lost: restored from the pushed blob, the answer reused
    run = w.make(last=lambda x: "e" * 40 if x == rel else w.last(x))  # a stale checkout
    with pytest.raises(r.StepRefused, match="local history that is not its pushed record"):
        r.step_count(run, poster=never, sleep=w.sleep)
    w.local_only.add(r.attempt_rel("count-001-110-any"))  # committed, never pushed
    with pytest.raises(r.StepRefused, match="committed but never pushed"):
        r.step_count(w.run, poster=never, sleep=w.sleep)
    w.local_only.clear()
    sent.clear()

    def counted(url, body, timeout):
        sent.append(body)
        return w.poster(url, body, timeout)

    r.step_count(w.run, poster=counted, sleep=w.sleep)
    assert (tmp_path / rel).read_bytes() == full and len(sent) == 2  # sector 111 only
    q = w.run.load("count-001")["queries"]
    assert [(x["sector"], x["rights"], x.get("attempt_state")) for x in q] == [
        (110, "PUBLIC", None),
        (110, "any", r.UNFINISHED),
        (111, "PUBLIC", None),
        (111, "any", None),
    ]


def test_a_failed_push_sends_nothing_and_stops_the_restart(tmp_path):
    """Codex lock round 15, finding 1: the start is pushed before the request is sent, the
    outcome before anything else. A failed push of a start sends nothing; a failed push of an
    outcome (the answer received) stops the restart for the maintainer, never a second request."""
    w = RunWorld(tmp_path)
    r.step_lock_record(w.run, LC)
    w.clock[0] = r.parse_utc(A1)

    def fail(paths):
        raise r.StepRefused("push refused")

    w.hook = fail  # the first start's push fails
    with pytest.raises(r.StepRefused, match="push refused"):
        r.step_count(w.run, poster=never, sleep=w.sleep)
    w.hook = None
    rel = r.attempt_rel("count-001-110-PUBLIC")
    with pytest.raises(r.StepRefused, match="exists locally but was never pushed"):
        r.step_count(w.run, poster=never, sleep=w.sleep)

    w2 = RunWorld(tmp_path / "w2")
    r.step_lock_record(w2.run, LC)
    w2.clock[0] = r.parse_utc(A1)
    pushes = []

    def outcome_fails(paths):
        pushes.append(paths)
        if len(pushes) == 2:  # the first outcome
            raise r.StepRefused("push refused")

    w2.hook = outcome_fails
    sent = []

    def counted(url, body, timeout):
        sent.append(body)
        return w2.poster(url, body, timeout)

    with pytest.raises(r.StepRefused, match="push refused"):
        r.step_count(w2.run, poster=counted, sleep=w2.sleep)
    w2.hook = None
    assert len(sent) == 1 and kinds(w2.root / rel) == ["attempt-ledger", "start", "outcome"]
    with pytest.raises(r.StepRefused, match="differs from its pushed record"):
        r.step_count(w2.run, poster=never, sleep=w2.sleep)
    assert len(sent) == 1


class Ticking:
    """An attempt record whose push moves the clock (to ``to``) at the record numbered
    ``at``: the reservation's own push can close the window."""

    def __init__(self, tmp_path, t, at, to):
        self.journal = ledger(tmp_path)
        self.t, self.at, self.to = t, at, to

    @property
    def recs(self):
        return self.journal.recs

    def append(self, rec):
        out = self.journal.append(rec)
        if len(self.journal.recs) - 1 == self.at:
            self.t[0] = self.to
        return out

    def close(self):
        self.journal.close()


def test_the_clock_is_read_after_the_reservation(tmp_path):
    """Codex lock round 15, finding 2: reserve, then read the clock, then send. A reservation
    whose push reaches the cutoff (counts) or the window's end (captures) is closed as
    ``not sent`` and no request is made; a restart sends nothing either."""
    cut = r.parse_utc(r.RELEASE_CUTOFF_UTC)
    now, sleep, t = ticking(r.utc_text(cut - dt.timedelta(seconds=10)))
    (tmp_path / "a").mkdir()
    led = Ticking(tmp_path / "a", t, at=1, to=cut)
    assert r.count_query(110, "PUBLIC", now, never, sleep, ledger=led) is None
    assert [x.get("state") for x in led.recs[1:]] == [None, r.NOT_SENT]
    assert r.count_query(110, "PUBLIC", now, never, sleep, ledger=led) is None
    led.close()

    end = M0 + dt.timedelta(seconds=r.CAPTURE_WINDOW_S)
    now, sleep, t = ticking(r.utc_text(end - dt.timedelta(seconds=10)))
    (tmp_path / "b").mkdir()
    led = Ticking(tmp_path / "b", t, at=1, to=end)
    data, rec = r.capture(U, M0, now, getter=lambda u, d: pytest.fail(u), sleep=sleep, ledger=led)
    assert data is None and rec["attempts"][-1]["attempt_state"] == r.NOT_SENT
    assert [x.get("state") for x in led.recs[1:]] == [None, r.NOT_SENT]
    data, rec = r.capture(U, M0, now, getter=lambda u, d: pytest.fail(u), sleep=sleep, ledger=led)
    assert data is None and rec["attempts"][-1]["attempt_state"] == r.NOT_SENT
    led.close()

    deadlines = []  # the transfer deadline is the time left after the reservation
    now, sleep, t = ticking(r.utc_text(end - dt.timedelta(seconds=100)))
    (tmp_path / "c").mkdir()
    led = Ticking(tmp_path / "c", t, at=1, to=end - dt.timedelta(seconds=20))

    def getter(u, d):
        deadlines.append(d - r.time.monotonic())
        return dict(F503)

    r.capture(U, M0, now, getter=getter, sleep=noop, ledger=led)
    led.close()
    assert deadlines and 15 < deadlines[0] <= 20  # not the 99 s left before the reservation


def test_an_unfinished_count_leaves_its_sector_unresolved_and_unpolled(tmp_path):
    """Codex lock round 15, finding 3: a count started with no recorded outcome is closed
    ``unfinished``; its unsent companion is skipped, the sector is not polled again, and no later
    zero and public pair can make it eligible."""
    unf = {"sector": 110, "rights": "PUBLIC", "request": r.caom_request(110, "PUBLIC"),
           "url": r.CAOM_URL, "count": None, "attempt_state": r.UNFINISHED}  # fmt: skip
    rounds = [
        {"step": "count-001", "push_utc": A1, "queries": [unf]},
        rnd("count-002", "2027-01-04T10:00:00Z", 0),
        rnd("count-003", A2, 5),
    ]
    got = r.sector_eligibility(110, LOCK_TS, set(), None, rounds, REL)
    assert got["state"] == "unresolved" and "unfinished" in got["why"]
    assert r.sector_eligibility(110, LOCK_TS, set(), None, rounds[1:], REL)["eligible"]

    w = RunWorld(tmp_path, released={110: r.parse_utc(A1), 111: None})
    r.step_lock_record(w.run, LC)
    w.clock[0] = r.parse_utc(A1)
    sent = []

    def crash_first(url, body, timeout):  # a crash inside 110's PUBLIC POST
        sent.append(body)
        if len(sent) == 1:
            raise Crash
        return w.poster(url, body, timeout)

    with pytest.raises(Crash):
        r.step_count(w.run, poster=crash_first, sleep=w.sleep)
    r.step_count(w.run, poster=crash_first, sleep=w.sleep)
    q = w.run.load("count-001")["queries"]
    assert [(x["sector"], x["rights"], x.get("attempt_state")) for x in q] == [
        (110, "PUBLIC", r.UNFINISHED),
        (111, "PUBLIC", None),
        (111, "any", None),
    ]
    assert not (tmp_path / r.attempt_rel("count-001-110-any")).exists()  # the companion: unsent
    assert len(sent) == 3
    w.clock[0] = r.parse_utc(A2)
    r.step_count(w.run, poster=w.poster, sleep=w.sleep)
    assert w.run.load("count-002")["sectors"] == [111]  # 110 is not polled again


def test_an_unfinished_count_reaches_the_eligibility_step_as_unresolved(tmp_path):
    """Codex lock round 15, finding 3, end to end: a round recorded with an unfinished query (no
    request or completion time) goes through ``step_eligibility`` without an error; its sector is
    unresolved, the other one decided as usual. A call before the capture window refuses before
    any attempt record is opened (a ``not sent`` reservation is final)."""
    w = RunWorld(tmp_path, released={110: r.parse_utc(A2), 111: r.parse_utc(A2)})
    r.step_lock_record(w.run, LC)
    w.clock[0] = r.parse_utc(A1)
    sent = []

    def crash_first(url, body, timeout):
        sent.append(body)
        if len(sent) == 1:
            raise Crash
        return w.poster(url, body, timeout)

    with pytest.raises(Crash):
        r.step_count(w.run, poster=crash_first, sleep=w.sleep)
    r.step_count(w.run, poster=crash_first, sleep=w.sleep)
    q = w.run.load("count-001")["queries"][0]
    assert q["attempt_state"] == r.UNFINISHED and q["requested_utc"] is None
    w.counts(A2)
    assert w.run.load("count-002")["sectors"] == [111]
    w.clock[0] = r.parse_utc(r.RELEASE_CUTOFF_UTC) - dt.timedelta(seconds=1)
    with pytest.raises(r.StepRefused, match="outside the release cutoff's capture window"):
        r.step_eligibility(w.run, getter=w.getter)
    assert not list((tmp_path / r.RUN_DOC_REL / "attempts").glob("eligibility-*"))
    w.clock[0] = IN_WINDOW
    el = r.step_eligibility(w.run, getter=w.getter)
    states = {x["sector"]: (x["state"], x["why"]) for x in el["sectors"]}
    assert el["eligible"] == [111], states
    assert states[110][0] == "unresolved" and "unfinished" in states[110][1]


def test_a_contender_never_touches_a_record_held_by_another_writer(tmp_path):
    """Codex lock round 16, finding 1: the writer's lock is taken before the record is read,
    checked or restored. While another writer holds it, a contender that sees the local file
    missing or behind its pushed blob refuses and leaves the file as it is."""
    w = RunWorld(tmp_path, released={110: r.parse_utc(A1), 111: None})
    r.step_lock_record(w.run, LC)
    w.clock[0] = r.parse_utc(A1)
    key = "count-001-110-PUBLIC"
    rel = r.attempt_rel(key)
    binding = {"lock_commit": LC, "step": "count-001", "sector": 110, "rights": "PUBLIC",
               "url": r.CAOM_URL, "request": r.caom_request(110, "PUBLIC")}  # fmt: skip
    first = r.open_ledger(w.run, key, binding)
    first.append({"kind": "start", "n": 1, "reserved_utc": A1})  # pushed
    pushed = (tmp_path / rel).read_bytes()
    (tmp_path / rel).unlink()  # the contender would restore it
    with pytest.raises(r.StepRefused, match="does not check"):
        r.open_ledger(w.run, key, binding)
    assert not (tmp_path / rel).exists()
    (tmp_path / rel).write_bytes(pushed.splitlines(keepends=True)[0])  # behind its blob
    with pytest.raises(r.StepRefused, match="does not check"):
        r.open_ledger(w.run, key, binding)
    assert (tmp_path / rel).read_bytes() == pushed.splitlines(keepends=True)[0]
    assert (w.run.cache / "attempts" / f"{key}.lock").is_file()  # still the first writer's
    (tmp_path / rel).write_bytes(pushed)
    first.close()
    led = r.open_ledger(w.run, key, binding)  # the lock released: the record checks again
    led.close()


def test_a_failed_push_stops_every_later_step_before_any_request(tmp_path):
    """Codex lock round 16, finding 2: a count outcome committed but not pushed (a local-only
    commit) stops the next count round and the eligibility step before any attempt record is
    opened or any request sent."""
    w = RunWorld(tmp_path, released={110: r.parse_utc(A2), 111: r.parse_utc(A2)})
    r.step_lock_record(w.run, LC)
    w.clock[0] = r.parse_utc(A1)
    pushes = []

    def outcome_fails(paths):
        pushes.append(paths)
        if len(pushes) == 2:  # the first outcome is committed; its push fails
            w.ahead = True
            raise r.StepRefused("push refused")

    w.hook = outcome_fails
    with pytest.raises(r.StepRefused, match="push refused"):
        r.step_count(w.run, poster=w.poster, sleep=w.sleep)
    w.hook = None
    before = sorted(p.name for p in (tmp_path / r.RUN_DOC_REL / "attempts").iterdir())
    w.clock[0] = r.parse_utc(A2)
    with pytest.raises(r.StepRefused, match="not on origin/main"):
        r.step_count(w.run, poster=never, sleep=w.sleep)
    w.clock[0] = IN_WINDOW
    with pytest.raises(r.StepRefused, match="not on origin/main"):
        r.step_eligibility(w.run, getter=lambda u, d: pytest.fail(u))
    after = sorted(p.name for p in (tmp_path / r.RUN_DOC_REL / "attempts").iterdir())
    assert after == before  # no record opened


def test_git_publish_pushes_one_commit_on_the_fetched_tip_and_stops_after_a_failed_push(tmp_path):
    """Codex lock round 16, finding 2, on real git (a local bare repository as origin, no
    network): each publication is one commit of exactly the staged paths on the fetched
    ``origin/main``, pushed as a fast-forward; a local-only commit, a dirty index or a failed push
    stops every later publication."""

    def git(cwd, *a):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid",  # noqa: S603, S607
                               "-c", "core.autocrlf=false", *a], cwd=cwd, check=True,
                              capture_output=True, text=True).stdout.strip()  # fmt: skip

    origin, work = tmp_path / "origin.git", tmp_path / "work"
    git(tmp_path, "init", "-q", "--bare", "-b", "main", str(origin))
    work.mkdir()
    git(work, "init", "-q", "-b", "main")
    git(work, "remote", "add", "origin", str(origin))
    (work / ".gitignore").write_text(".cache/\n")
    git(work, "add", ".gitignore")
    git(work, "commit", "-q", "-m", "base")
    git(work, "push", "-q", "origin", "main")

    def commit(msg):
        git(work, "commit", "-q", "-F", str(msg))

    def publish(rel, text):
        (work / rel).parent.mkdir(parents=True, exist_ok=True)
        (work / rel).write_text(text)
        return r.git_publish(work, [rel], "test", commit=commit)

    a = "docs/run/attempts/a.jsonl"
    head = publish(a, "1\n")
    assert git(work, "rev-parse", "origin/main") == head
    assert git(work, "diff-tree", "--no-commit-id", "--name-only", "-r", head) == a
    assert publish(a, "1\n") == head  # nothing new: the pushed commit
    (work / "other.txt").write_text("x")
    git(work, "add", "other.txt")
    with pytest.raises(r.StepRefused, match="index is not clean"):
        publish(a, "2\n")
    git(work, "commit", "-q", "-m", "local only")  # a commit never pushed
    with pytest.raises(r.StepRefused, match="HEAD is not origin/main"):
        publish("docs/run/attempts/b.jsonl", "1\n")
    git(work, "reset", "-q", "--hard", head)
    git(work, "remote", "set-url", "origin", str(tmp_path / "missing.git"))
    with pytest.raises(r.StepRefused):  # the fetch fails: nothing is committed
        publish("docs/run/attempts/b.jsonl", "1\n")
    assert git(work, "rev-parse", "HEAD") == head
    git(work, "reset", "-q")
    git(work, "remote", "set-url", "origin", str(origin))
    hook = origin / "hooks" / "pre-receive"
    hook.write_text("#!/bin/sh\nexit 1\n", newline="\n")
    hook.chmod(0o755)
    with pytest.raises(r.StepRefused, match="push"):  # committed locally, the push refused
        publish("docs/run/attempts/b.jsonl", "1\n")
    assert git(work, "rev-parse", "HEAD") != head
    hook.unlink()
    with pytest.raises(r.StepRefused, match="HEAD is not origin/main"):
        publish("docs/run/attempts/c.jsonl", "1\n")
    assert git(work, "rev-parse", "origin/main") == head


def test_a_refused_opener_never_releases_a_lock_it_no_longer_holds(tmp_path, monkeypatch):
    """Codex lock round 17, finding 1: with a held lock, a failed ``Journal`` leaves the release
    to its caller, so the lock is released once; a contender that takes it at that release keeps
    it after the refused opener exits."""
    lock = tmp_path / "j.lock"
    r.take_lock(lock)
    r.Journal(tmp_path / "j.jsonl", {"kind": "a"}, tmp_path / "other.lock").close()
    with pytest.raises(r.JournalError, match="header"):
        r.Journal(tmp_path / "j.jsonl", {"kind": "b"}, lock, held=True)
    assert lock.is_file()  # still the caller's
    w = RunWorld(tmp_path / "w")
    r.step_lock_record(w.run, LC)
    key = "count-001-110-PUBLIC"
    other = r.open_ledger(w.run, key, {"step": "count-009"})  # another binding
    other.append({"kind": "start", "n": 1, "reserved_utc": A1})  # pushed
    other.close()
    real = r.release_lock
    calls = []

    def release_then_contend(path):
        calls.append(path)
        real(path)
        r.take_lock(path)  # a contender takes it at once

    monkeypatch.setattr(r, "release_lock", release_then_contend)
    with pytest.raises(r.StepRefused, match="does not check"):
        r.open_ledger(w.run, key, {"step": "count-001"})
    assert len(calls) == 1 and calls[0].is_file()  # the contender's lock survives


def test_git_publish_holds_one_lock_and_publishes_only_its_own_paths(tmp_path, monkeypatch):
    """Codex lock round 17, findings 2 and 3, on real git (no network): the publication lock
    excludes a second publisher; a path staged by someone else after the clean-index check
    refuses before the commit; a reservation committed by someone else between the staging and
    the check is never returned as published (HEAD moved); nothing reaches origin."""

    def git(cwd, *a):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid",  # noqa: S603, S607
                               "-c", "core.autocrlf=false", *a], cwd=cwd, check=True,
                              capture_output=True, text=True).stdout.strip()  # fmt: skip

    origin, work = tmp_path / "origin.git", tmp_path / "work"
    git(tmp_path, "init", "-q", "--bare", "-b", "main", str(origin))
    work.mkdir()
    git(work, "init", "-q", "-b", "main")
    git(work, "remote", "add", "origin", str(origin))
    (work / ".gitignore").write_text(".cache/\n")
    git(work, "add", ".gitignore")
    git(work, "commit", "-q", "-m", "base")
    git(work, "push", "-q", "origin", "main")
    tip = git(work, "rev-parse", "HEAD")
    rel = "docs/run/attempts/a.jsonl"
    (work / rel).parent.mkdir(parents=True)
    (work / rel).write_text("1\n")
    (work / "unrelated.json").write_text("{}")

    def commit(msg):
        git(work, "commit", "-q", "-F", str(msg))

    r.take_lock(work / r.PUBLISH_LOCK)  # another publisher
    with pytest.raises(r.StepRefused, match="publication lock is held"):
        r.git_publish(work, [rel], "t", commit=commit)
    r.release_lock(work / r.PUBLISH_LOCK)
    real = r.git_out

    def add_more(root, *args):
        out = real(root, *args)
        if args[:1] == ("add",):
            real(root, "add", "unrelated.json")  # staged by someone else
        return out

    monkeypatch.setattr(r, "git_out", add_more)
    with pytest.raises(r.StepRefused, match="paths other than"):
        r.git_publish(work, [rel], "t", commit=commit)
    monkeypatch.setattr(r, "git_out", real)
    assert git(work, "rev-parse", "HEAD") == tip
    git(work, "reset", "-q")

    def commit_between(root, *args):
        out = real(root, *args)
        if args[:1] == ("add",):
            git(work, "commit", "-q", "-m", "another caller")  # the reservation, not pushed
        return out

    monkeypatch.setattr(r, "git_out", commit_between)
    with pytest.raises(r.StepRefused, match="HEAD moved"):
        r.git_publish(work, [rel], "t", commit=commit)
    monkeypatch.setattr(r, "git_out", real)
    assert git(work, "rev-parse", "origin/main") == tip
    assert not (work / r.PUBLISH_LOCK).exists()  # released after each refusal


def test_the_attempt_record_on_real_git_through_the_run_defaults(tmp_path):
    """The real ``Run`` wiring (fetch, synced, pushed, last, blob, committed and ``git_publish``)
    on real git with a local bare repository as origin, no network: a record is on origin after
    its append; a deleted local file is restored from origin; a truncated one differs and stops; a
    local-only commit stops the steps (``fetched``); a second ``close`` releases nothing."""

    def git(cwd, *a):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid",  # noqa: S603, S607
                               "-c", "core.autocrlf=false", *a], cwd=cwd, check=True,
                              capture_output=True, text=True).stdout.strip()  # fmt: skip

    origin, work = tmp_path / "origin.git", tmp_path / "work"
    git(tmp_path, "init", "-q", "--bare", "-b", "main", str(origin))
    work.mkdir()
    git(work, "init", "-q", "-b", "main")
    git(work, "remote", "add", "origin", str(origin))
    (work / ".gitignore").write_text(".cache/\n")
    git(work, "add", ".gitignore")
    git(work, "commit", "-q", "-m", "base")
    git(work, "push", "-q", "origin", "main")

    def commit(msg):
        git(work, "commit", "-q", "-F", str(msg))

    run = r.Run(work, publish=lambda paths, msg: r.git_publish(work, paths, msg, commit=commit))
    key, binding = "count-001-110-PUBLIC", {"step": "count-001", "sector": 110}
    rel = r.attempt_rel(key)
    led = r.open_ledger(run, key, binding)
    led.append({"kind": "start", "n": 1, "reserved_utc": A1})
    led.close()
    led.close()  # once only
    git(work, "fetch", "-q", "origin")
    pushed = git(work, "show", f"origin/main:{rel}") + "\n"
    assert (work / rel).read_text() == pushed and kinds(work / rel) == ["attempt-ledger", "start"]
    (work / rel).unlink()
    led = r.open_ledger(run, key, binding)  # restored from origin
    led.close()
    assert (work / rel).read_text() == pushed
    (work / rel).write_text(pushed.splitlines(keepends=True)[0])
    with pytest.raises(r.StepRefused, match="differs from its pushed record"):
        r.open_ledger(run, key, binding)
    assert not (run.cache / "attempts" / f"{key}.lock").exists()  # released after the stop
    git(work, "checkout", "-q", "--", rel)
    (work / "x.txt").write_text("x")
    git(work, "add", "x.txt")
    git(work, "commit", "-q", "-m", "local only")
    with pytest.raises(r.StepRefused, match="not on origin/main"):
        r.fetched(run)


def test_a_step_is_created_once_by_one_of_two_writers(tmp_path):
    """Codex lock round 17, finding 4: two writers that both pass the absence check: the second
    refuses when it creates the file and leaves the first one's bytes untouched; a step committed
    or pushed but missing locally also refuses."""
    w = RunWorld(tmp_path)
    r.step_lock_record(w.run, LC)
    rel = w.run.rel("count-001")

    def first_writer_wins(x):  # called after the local absence check
        if x == rel:
            (tmp_path / rel).write_bytes(b"first")
        return any(x in p for p in w.published)

    run = w.make(committed=first_writer_wins)
    with pytest.raises(r.StepRefused, match="another writer"):
        run.write("count-001", {"sectors": []}, prev="lock-record")
    assert (tmp_path / rel).read_bytes() == b"first"
    assert not any(rel in p for p in w.published)
    run = w.make(pushed=lambda x: "a" * 40 if x == w.run.rel("count-002") else w.pushed(x))
    with pytest.raises(r.StepRefused, match="was committed"):
        run.write("count-002", {"sectors": []}, prev="lock-record")


def test_chain_of_refuses_a_line_that_is_not_an_object():
    """Codex lock round 15, non-blocking: a JSON scalar line is a journal refusal."""
    with pytest.raises(r.JournalError, match="breaks the chain"):
        r.chain_of(b"1\n", "x.jsonl")


@pytest.mark.parametrize(
    "body",
    [
        b'{"status":"COMPLETE","data":1}',
        b'{"status":"COMPLETE","data":[5]}',
        b'{"status":"COMPLETE","data":[{}]}',
        b'{"status":"COMPLETE","data":[{"a":1,"b":2}]}',
        b'{"status":"COMPLETE","data":[{"a":1},{"a":2}]}',
        b'{"status":"ERROR","data":[{"a":1}]}',
        b'{"status":"COMPLETE","data":[{"a":true}]}',
        b'{"status":"COMPLETE","data":[{"a":-1}]}',
        b"[1]",
        b"\xff",
        b"not json",
    ],
)
def test_caom_count_of_reads_only_one_count_row(body):
    assert r.caom_count_of(body) is None
    assert r.caom_count_of(b'{"status":"COMPLETE","data":[{"Column1":7}]}') == 7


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
    with pytest.raises(h.WalkStop, match="lookup defect"):
        r.validate_lookup(assigned, full | {110: full[110] | {20: fname(19)}})
    with pytest.raises(h.WalkStop, match="lookup defect"):
        r.validate_lookup(assigned, full | {111: {99: fname(99, 110)}})


# --- the exposure inventory (LOCKPREP-V0519, item 4) --------------------------------------------


TOOL = r.exposed_tool()


def real_required() -> tuple[set[int], list[dict]]:
    """The union of the committed records ``exposed_tics.REQUIRED`` names, and the tool's own
    ``required_check`` of them against it."""
    files = {p: (ROOT / p).read_bytes() for p, _k in TOOL.REQUIRED}
    union: set[int] = set()
    for p, keys in TOOL.REQUIRED:
        node = json.loads(files[p])
        for k in keys:
            node = node[k]
        union |= TOOL.from_json({"order": node})
    return union, TOOL.required_check(files, union)


REQ_UNION, REQ_CHECK = real_required()


def gap_record(gap="drive", kind="bounded", tics=(9,), schema=r.GAP_SCHEMA) -> bytes:
    return json.dumps({"schema": schema, "gap": gap, "kind": kind, "tics": list(tics)}).encode()


def inventory(gaps=None, records=None, **over):
    records = records if records is not None else {"docs/x.json": gap_record()}
    gaps = gaps if gaps is not None else [{"source": "drive", "disposition": {
        "record": "docs/x.json",
        "record_sha256": hashlib.sha256(records["docs/x.json"]).hexdigest()}}]  # fmt: skip
    base = {"schema": r.EXPOSED_SCHEMA, "repository_head": PARENT, "required": REQ_CHECK,
            "tics": sorted(REQ_UNION | {5, 6}), "gaps": gaps}  # fmt: skip
    return base | over, records


def exclusions(inv, records):
    def record(rel):
        if rel not in records:
            raise OSError(f"{rel} is not in the lock commit")
        return records[rel]

    return r.exposure_exclusions(inv, PARENT, record, lambda p: (ROOT / p).read_bytes())


def test_exposure_exclusions_take_the_union_and_every_evidenced_gap():
    assert exclusions(*inventory()) == REQ_UNION | {5, 6, 9}
    recs = {"docs/x.json": gap_record(kind="superset", tics=(9, 10))}
    assert exclusions(*inventory(records=recs)) == REQ_UNION | {5, 6, 9, 10}
    assert exclusions(*inventory(gaps=[])) == REQ_UNION | {5, 6}
    assert {p for p, _k in TOOL.REQUIRED} <= {x["path"] for x in REQ_CHECK}


def _gapped(**d):
    rec = gap_record(**d)
    return inventory(records={"docs/x.json": rec})


def _dispo(**d):
    base = {"record": "docs/x.json", "record_sha256": hashlib.sha256(gap_record()).hexdigest()}
    return inventory(gaps=[{"source": "drive", "disposition": base | d}])


@pytest.mark.parametrize(
    "case",
    [
        inventory(schema="refute-v0519-exposed-tics-2"),
        inventory(repository_head="3" * 40),
        inventory(required=[]),
        inventory(required=REQ_CHECK[1:]),
        inventory(required=[x | {"tics": 1} for x in REQ_CHECK]),
        inventory(tics=sorted(REQ_UNION)[1:] + [5]),  # a required TIC not in the union
        inventory(tics=["5"]),
        inventory(tics=[True]),
        inventory(gaps=[{"source": "drive"}]),
        _dispo(record_sha256="t" * 64),  # the record is not the cited one
        _dispo(record="docs/other.json"),
        _gapped(kind="harmless"),
        _gapped(gap="another gap"),  # evidence of another gap
        _gapped(tics=("9",)),
        _gapped(schema="refute-v0519-gap-disposition-0"),
        inventory(records={"docs/x.json": b"[9]"}),
    ],
)
def test_an_unevidenced_exposure_inventory_or_gap_refuses(case):
    inv, records = case
    with pytest.raises((ValueError, OSError)):
        exclusions(inv, records)


# --- journals and caps --------------------------------------------------------------------------


def test_the_journal_is_chained_exclusive_and_refuses_edits(tmp_path):
    p, lk = tmp_path / "j.jsonl", tmp_path / "locks" / "j.lock"
    j = r.Journal(p, {"kind": "header", "x": 1}, lk)
    j.append({"kind": "a", "n": 1})
    with pytest.raises(r.JournalError, match="another writer"):
        r.Journal(p, {"kind": "header", "x": 1}, lk)
    j.close()
    assert not lk.exists()
    recs, last = r.read_chain(p)
    assert [x["kind"] for x in recs] == ["header", "a"] and recs[0]["prev"] is None
    assert recs[1]["prev"] == hashlib.sha256(p.read_bytes().splitlines()[0]).hexdigest()
    with pytest.raises(r.JournalError, match="header"):
        r.Journal(p, {"kind": "header", "x": 2}, lk)
    assert not lk.exists()  # a refused open releases its lock
    lines = p.read_bytes().splitlines()
    p.write_bytes(lines[0].replace(b'"x": 1', b'"x": 3') + b"\n" + lines[1] + b"\n")
    with pytest.raises(r.JournalError, match="breaks the chain"):
        r.read_chain(p)
    p.write_bytes(lines[0] + b"\n" + lines[1])
    with pytest.raises(r.JournalError, match="torn"):
        r.read_chain(p)
    lk.parent.mkdir(exist_ok=True)
    lk.write_text("4242")  # a lock left by a crash is never recovered by code
    p.write_bytes(lines[0] + b"\n" + lines[1] + b"\n")
    with pytest.raises(r.JournalError, match="another writer, or a crash"):
        r.Journal(p, {"kind": "header", "x": 1}, lk)
    assert lk.read_text() == "4242"


H = {"kind": "header"}


@pytest.mark.parametrize(
    ("recs", "why"),
    [
        ([], "no header"),
        ([H, {"kind": "begin", "tic": 1}, {"kind": "begin", "tic": 2}], "two begin"),
        ([H, {"kind": "position", "tic": 1, "position": 1}], "no begin"),
        (
            [H, {"kind": "begin", "tic": 1}, {"kind": "position", "tic": 2, "position": 1}],
            "no begin",
        ),
        ([H, {"kind": "finished"}, {"kind": "stop", "tic": 1}], "follows the finished"),
        ([H, {"kind": "pause"}], "unknown"),
    ],
)
def test_check_walk_journal_refuses_a_bad_transition(recs, why):
    with pytest.raises(r.JournalError, match=why):
        r.check_walk_journal(recs)


def test_caps_stop_above_80_percent_and_count_unfinished_reservations():
    assert r.check_caps({"cpu_s": 0}, {"cpu_s": 100}) is None
    assert r.check_caps({"cpu_s": 28_800.0}, {"cpu_s": 1.0}).startswith("cap reached: cpu_s")
    assert r.check_caps({"download_bytes": 4_799_000_000}, {"download_bytes": 2_000_000})
    recs = [H, {"kind": "begin", "reserved": {"cpu_s": 30.0, "download_bytes": 100}},
            {"kind": "position", "cpu_s": 2.0, "inbound": 50},
            {"kind": "begin", "reserved": {"cpu_s": 30.0, "download_bytes": 100}}]  # fmt: skip
    assert r.journal_usage(recs) == {"cpu_s": 32.0, "download_bytes": 150}
    assert not hasattr(r.Run, "caps")  # no cap raise in code (item 4)


# --- the product validation (LOCKPREP-V0519, item 1) ------------------------------------------


def make_fits(tic=7, sector=110, cols=r.LC_COLUMNS, table=True, ticid=True) -> bytes:
    from astropy.io import fits

    ph = fits.PrimaryHDU()
    if ticid:
        ph.header["TICID"] = tic
    ph.header["SECTOR"] = sector
    hdus = [ph]
    if table:
        n = 5
        arr = {"TIME": np.array([1234.5 + i for i in range(n)]), "PDCSAP_FLUX": np.ones(n),
               "PDCSAP_FLUX_ERR": np.full(n, 1e-3),
               "QUALITY": np.zeros(n, dtype=np.int32)}  # fmt: skip
        hdus.append(fits.BinTableHDU.from_columns(
            [fits.Column(name=c, format="J" if c == "QUALITY" else "D", array=arr[c])
             for c in cols]))  # fmt: skip
    buf = io.BytesIO()
    fits.HDUList(hdus).writeto(buf, checksum=True)
    return buf.getvalue()


def test_product_failure_names_only_a_positive_product_defect():
    good = make_fits()
    assert good.startswith(r.FITS_MAGIC) and r.product_failure(good, 7, 110) is None
    bad = good.replace(struct.pack(">d", 1234.5), struct.pack(">d", 999.25), 1)
    assert bad != good and "failure (HDU 1)" in r.product_failure(bad, 7, 110)
    assert r.product_failure(make_fits(tic=8), 7, 110) == "the product names TIC 8 sector 110"
    assert r.product_failure(good, 7, 111) == "the product names TIC 7 sector 110"
    assert r.product_failure(make_fits(ticid=False), 7, 110).startswith("the product names TIC")
    assert r.product_failure(make_fits(table=False), 7, 110) == "no light-curve table"
    cols = tuple(c for c in r.LC_COLUMNS if c != "PDCSAP_FLUX_ERR")
    assert r.product_failure(make_fits(cols=cols), 7, 110) == (
        "light-curve table without PDCSAP_FLUX_ERR")  # fmt: skip
    assert r.product_failure(r.FITS_MAGIC + b" garbage", 7, 110).startswith(
        "not a readable FITS file")  # fmt: skip


def test_an_unexpected_validator_error_propagates(monkeypatch):
    from astropy.io import fits

    def broken(*_a, **_k):
        raise TypeError("a validator defect")

    monkeypatch.setattr(fits, "open", broken)
    with pytest.raises(TypeError):  # the reader makes it a WalkStop: nothing consumed
        r.product_failure(make_fits(), 7, 110)


# --- L4: the walk -------------------------------------------------------------------------------


def prod(tic: int, kind: str) -> bytes:
    return r.FITS_MAGIC + f" TIC:{tic}:{kind}".encode()


def fake_validate(data: bytes, tic: int, sector: int):
    _t, got, kind = data.decode().split(":")
    assert int(got) == tic and sector == 110
    return "checksum failure (HDU 1)" if kind == "bad" else None


class World:
    """Fake MAST: product bytes name the class; ``script`` gives a TIC's next responses."""

    def __init__(self, classes: dict[int, str], script: dict | None = None, after=None) -> None:
        self.classes = classes
        self.script = {k: list(v) for k, v in (script or {}).items()}
        self.urls: list[str] = []
        self.after = after

    def get(self, url, deadline):
        self.urls.append(url)
        tic = h.sc.product_tic_sector(url.rsplit("/", 1)[-1])[0]
        plan = self.script.get(tic)
        out = plan.pop(0) if plan else ok_get(prod(tic, self.classes[tic]))
        if self.after:
            self.after(tic)
        return out

    def fetched(self, tic):
        return sum(1 for u in self.urls if u.endswith(fname(tic)))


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

    monkeypatch.setattr(h, "curve_from_product", curve)
    monkeypatch.setattr(h, "classify_curve", classify)


@pytest.fixture
def quota3(monkeypatch):
    monkeypatch.setattr(h, "walk", functools.partial(ORIG_WALK, quota=3))


def _classes(extra=(), n_quiet=10):
    kinds = list(extra) + ["quiet"] * n_quiet
    return {1000 + i: k for i, k in enumerate(kinds)}


def _setup(tmp_path, classes, missing=(), world=None, order=None):
    order = order or list(classes)
    assigned = dict.fromkeys(classes, 110)
    lookup = {110: {t: fname(t) for t in classes if t not in missing}}
    world = world or World(classes)
    sleeps = []

    def make(**more):
        kw = {"order": order, "assigned": assigned, "lookup": lookup, "seed": SEED,
              "journal": tmp_path / "walk.jsonl", "lock": tmp_path / "walk.lock",
              "lc_dir": tmp_path / "lc", "bitmask": 17087, "walk_cutoff_utc": r.WALK_CUTOFF_UTC,
              "now": lambda: T0, "getter": world.get, "sleep": sleeps.append,
              "clock": lambda: 0.0, "cpu": lambda: 0.0, "validate": fake_validate}  # fmt: skip
        return r.WalkReader(**(kw | more))

    return world, sleeps, make


def _kinds(path):
    return [x["kind"] for x in r.read_chain(path)[0]]


def test_a_walk_consumes_only_on_positive_product_evidence(tmp_path, fake_read, quota3):
    classes = _classes(extra=["active", "quiet", "unusable", "bad", "intermediate"])
    world, _s, make = _setup(tmp_path, classes, missing=(1001,))
    res = r.run_walk(make())
    assert res["stop"] == "quotas full" and res["admitted"] == {"quiet": [1005, 1006, 1007],
                                                                 "active": [1000]}  # fmt: skip
    log = {e["tic"]: e for e in res["log"]}
    assert log[1001]["reason"].startswith("missing product") and world.fetched(1001) == 0
    assert log[1002]["reason"] == "unusable curve"
    assert log[1003]["reason"] == "unreadable product: checksum failure (HDU 1)"
    recs, last = r.read_chain(tmp_path / "walk.jsonl")
    assert [x["position"] for x in recs if x["kind"] == "position"] == list(range(1, 9))
    assert recs[-1]["kind"] == "finished" and res["journal_sha256"] == last
    assert recs[0]["schema"] == r.SCHEMA and recs[0]["path"] == 2
    assert len(list((tmp_path / "lc").glob("*.fits"))) == 7  # every fetched product, by SHA-256
    assert not (tmp_path / "walk.lock").exists()
    assert r.replay_walk(list(classes), recs)["admitted"] == res["admitted"]
    again = r.run_walk(make())  # a finished journal replays; its finished record is written once
    assert again["admitted"] == res["admitted"] and _kinds(tmp_path / "walk.jsonl").count(
        "finished") == 1  # fmt: skip


def test_a_transfer_failure_stops_without_consuming_and_the_walk_resumes(tmp_path, fake_read,
                                                                          quota3):  # fmt: skip
    classes = _classes()
    world, sleeps, make = _setup(
        tmp_path, classes, world=World(_classes(), {1001: [F503, HTML, PARTIAL]})
    )
    with pytest.raises(h.WalkStop, match="no complete FITS response"):
        r.run_walk(make())
    assert _kinds(tmp_path / "walk.jsonl") == ["header", "begin", "position", "begin", "stop"]
    stop = r.read_chain(tmp_path / "walk.jsonl")[0][-1]
    assert [a["why"] for a in stop["attempts"]] == [
        "HTTP 503",
        "a complete 200 that is not FITS",
        PARTIAL["why"],
    ]
    assert sleeps == list(r.FETCH_WAITS_S) and not (tmp_path / "walk.lock").exists()
    res = r.run_walk(make())
    assert res["admitted"]["quiet"] == [1000, 1001, 1002] and world.fetched(1000) == 1
    assert [e["position"] for e in res["log"]] == [1, 2, 3]


def test_the_retry_limit_stops_the_walk_for_the_maintainer(tmp_path, fake_read, quota3):
    world, _s, make = _setup(tmp_path, _classes(),
                             world=World(_classes(), {1001: [F503] * 9}))  # fmt: skip
    for _ in range(r.STOPS_PER_TIC):
        with pytest.raises(h.WalkStop, match="no complete FITS response"):
            r.run_walk(make())
    with pytest.raises(h.WalkStop, match="retry limit"):
        r.run_walk(make())
    assert world.fetched(1001) == 9 and _kinds(tmp_path / "walk.jsonl").count("stop") == 3
    assert _kinds(tmp_path / "walk.jsonl").count("position") == 1


def test_five_consecutive_product_failures_stop_the_walk(tmp_path, fake_read, quota3):
    _w, _s, make = _setup(tmp_path, _classes(extra=["bad"] * 5))
    with pytest.raises(h.WalkStop, match="5 consecutive unreadable"):
        r.run_walk(make())
    recs = r.read_chain(tmp_path / "walk.jsonl")[0]
    assert sum(x["kind"] == "position" for x in recs) == 4 and recs[-1]["tic"] == 1004


def test_the_cutoff_during_a_read_stops_and_then_finishes_the_walk(tmp_path, fake_read, quota3):
    late = {"on": False}
    world = World(_classes(), after=lambda tic: late.update(on=tic == 1001))
    _w, _s, make = _setup(tmp_path, _classes(), world=world)
    now = lambda: LATE if late["on"] else T0  # noqa: E731
    with pytest.raises(h.WalkStop, match="cutoff passed during the read"):
        r.run_walk(make(now=now))
    assert _kinds(tmp_path / "walk.jsonl")[-1] == "stop"
    res = r.run_walk(make(now=lambda: LATE))  # journaled positions replay, whatever the time
    assert res["stop"] == "walk-completion cutoff" and res["admitted"]["quiet"] == [1000]
    recs = r.read_chain(tmp_path / "walk.jsonl")[0]
    assert r.replay_walk(list(_classes()), recs)["stop"] == "walk-completion cutoff"


def test_the_batch_end_pauses_before_or_stops_during_a_read(tmp_path, fake_read, quota3):
    c = [0.0]
    world = World(_classes(), after=lambda tic: c.__setitem__(0, 1800.0))
    _w, _s, make = _setup(tmp_path, _classes(), world=world)
    reader = make(clock=lambda: c[0])
    c[0] = 1790.0
    with pytest.raises(h.WalkStop, match="too near"):
        r.run_walk(reader)
    assert _kinds(tmp_path / "walk.jsonl") == ["header"]  # a pause before a read writes nothing
    c[0] = 0.0
    with pytest.raises(h.WalkStop, match="batch end passed during the read"):
        r.run_walk(make(clock=lambda: c[0]))
    assert _kinds(tmp_path / "walk.jsonl") == ["header", "begin", "stop"]


def test_a_runner_defect_stops_without_consuming(tmp_path, fake_read, quota3):
    _w, _s, make = _setup(tmp_path, _classes(extra=["boom"]))
    with pytest.raises(h.WalkStop, match="runner defect: RuntimeError"):
        r.run_walk(make())
    assert _kinds(tmp_path / "walk.jsonl") == ["header", "begin", "stop"]


def test_a_journal_of_another_order_or_header_refuses(tmp_path, fake_read, quota3):
    classes = _classes()
    _w, _s, make = _setup(tmp_path, classes)
    with pytest.raises(h.WalkStop):
        r.run_walk(make(getter=lambda u, d: F503))
    with pytest.raises(r.JournalError, match="header"):
        make(order=list(reversed(classes)))
    with pytest.raises(ValueError, match="each once"):
        make(order=[*classes, 1000])


def test_replay_walk_refuses_a_journal_that_is_not_its_finished_record(tmp_path, fake_read,
                                                                       quota3):  # fmt: skip
    _w, _s, make = _setup(tmp_path, _classes(extra=["active"]))
    r.run_walk(make())
    recs = r.read_chain(tmp_path / "walk.jsonl")[0]
    order = list(_classes(extra=["active"]))
    assert r.replay_walk(order, recs)["admitted"]["active"] == [1000]
    bad = copy.deepcopy(recs)
    bad[-1]["admitted"]["active"] = []
    with pytest.raises(r.JournalError, match="not the journal's finished"):
        r.replay_walk(order, bad)
    with pytest.raises(r.JournalError, match="no finished"):
        r.replay_walk(order, recs[:-1])
    with pytest.raises(r.JournalError):
        r.replay_walk(order, [x for x in recs if x.get("tic") != 1001])
    with pytest.raises(r.JournalError):
        r.replay_walk(list(reversed(order)), recs)


# --- the measurement (LOCKPREP-V0519, item 3) -------------------------------------------------


class Scorer:
    def __init__(self, boom_on=None):
        self.boom_on, self.n = boom_on, 0

    def __call__(self, t, f, s, period, t0, dur, mode, sector):
        assert mode == "am2" and sector == 110
        self.n += 1
        if self.boom_on is not None and self.n == self.boom_on:
            raise RuntimeError("crash inside a star")
        return {"state": "pass", "metrics": {"oe5": 0.5, "v": 4e-8}}


@pytest.fixture
def panel(tmp_path, monkeypatch):
    curves, stars = {}, []
    (tmp_path / "lc").mkdir()
    for i, (tic, cls) in enumerate([(11, "quiet"), (12, "quiet"), (13, "active")]):
        t, f, s = white(seed=i + 1)
        data = f"curve-{tic}".encode()
        sha = hashlib.sha256(data).hexdigest()
        curves[data] = (t, f, s)
        (tmp_path / "lc" / f"{sha}.fits").write_bytes(data)
        stars.append({"class": cls, "tic": tic, "sector": 110, "file": fname(tic),
                      "product_sha256": sha, "A": 1.0,
                      "manifest": h.size_star(t, f, s, SEED, tic)})  # fmt: skip
    monkeypatch.setattr(h, "curve_from_product", lambda data, bm: curves[data])
    adm = {"quiet": [11, 12], "active": [13]}
    p = {"schema": r.SCHEMA, "path": 2, "seed": SEED, "bitmask": 17087, "walk_stop": "x",
         "walk_admitted": adm, "walk_journal_sha256": "w" * 64, "stars": stars}  # fmt: skip
    return p | {"_curves": curves}


def _score(tmp_path, p, scorer, out=None, used=None):
    panel = {k: v for k, v in p.items() if k != "_curves"}
    out = out or tmp_path
    out.mkdir(exist_ok=True)
    j = out / "m.jsonl"
    reason = r.score_panel(panel, j, out / "m.lock", tmp_path / "lc", scorer, lock_commit=LC,
                           used_before=used or {}, cpu=lambda: 0.0, now=lambda: T0)  # fmt: skip
    return panel, j, reason


def _evaluable(star):
    return sum(sl["evaluable"] for sl in star["manifest"]["slots"])


def test_a_complete_measurement_scores_every_star_once(tmp_path, panel):
    p, j, reason = _score(tmp_path, panel, Scorer())
    recs = r.read_chain(j)[0]
    assert reason == "done" and recs[-1] == recs[-1] | {"kind": "closed", "reason": "done"}
    assert [x["kind"] for x in recs].count("rows") == 3 and not (tmp_path / "m.lock").exists()
    assert r.measurement_state(p, recs, True) == "complete"
    assert r.measurement_state(p, recs, False) == "not run"
    with pytest.raises(r.JournalError, match="no second start"):
        _score(tmp_path, panel, Scorer())
    assert len(r.read_chain(j)[0]) == len(recs)
    dec = r.final_decision(p, recs, True)
    assert dec["measurement"] == "complete" and dec["check"] == "INCONCLUSIVE"  # 2 of 100 quiet
    assert "quiet: short quota (2 of 100 stars)" in dec["inconclusive_reasons"]
    ratios = dec["v_over_sigma_ref"]
    assert len(ratios) == 2 * sum(_evaluable(s) for s in p["stars"])
    assert all(x["ratio"] > 0 for x in ratios)


def test_a_scorer_failure_closes_the_one_attempt_interrupted(tmp_path, panel):
    first = 2 * _evaluable(panel["stars"][0])
    p, j, reason = _score(tmp_path, panel, Scorer(boom_on=first + 1))
    recs = r.read_chain(j)[0]
    assert reason == "scorer failure" and [x["kind"] for x in recs] == [
        "header",
        "start",
        "rows",
        "start",
        "failed",
        "closed",
    ]
    assert r.measurement_state(p, recs, True) == "interrupted"
    dec = r.final_decision(p, recs, True)
    assert dec["check"] == "INCONCLUSIVE" and "interrupted measurement" in dec[
        "inconclusive_reasons"]  # fmt: skip
    assert {x["tic"] for x in dec["v_over_sigma_ref"]} == {11}  # L7: completed stars only


def test_a_refusal_a_missing_product_or_a_cap_closes_with_its_reason(tmp_path, panel):
    curves = panel["_curves"]
    key = b"curve-12"
    t, f, s = curves[key]
    curves[key] = (t, f * 1.001, s)  # the curve differs from the frozen manifest's
    p, j, reason = _score(tmp_path, panel, Scorer(), out=tmp_path / "a")
    assert reason == "harness refusal" and r.read_chain(j)[0][-2]["kind"] == "refused"
    curves[key] = (t, f, s)
    sha = panel["stars"][1]["product_sha256"]
    (tmp_path / "lc" / f"{sha}.fits").unlink()
    p, j, reason = _score(tmp_path, panel, Scorer(), out=tmp_path / "b")
    assert reason == "product not in cache"
    assert [x["kind"] for x in r.read_chain(j)[0]] == ["header", "start", "rows", "closed"]
    p, j, reason = _score(tmp_path, panel, Scorer(), out=tmp_path / "c", used={"cpu_s": 28_790.0})
    assert reason == "cap reached" and _kinds(j) == ["header", "closed"]
    assert r.measurement_state(p, r.read_chain(j)[0], True) == "interrupted"


def test_the_cpu_check_uses_the_largest_measured_star_cost(tmp_path, panel):
    ticks = itertools.chain.from_iterable((500.0 * i, 500.0 * (i + 1)) for i in itertools.count())
    p = {k: v for k, v in panel.items() if k != "_curves"}
    j = tmp_path / "m.jsonl"
    reason = r.score_panel(p, j, tmp_path / "m.lock", tmp_path / "lc", Scorer(), lock_commit=LC,
                           used_before={"cpu_s": 28_000.0}, cpu=lambda: next(ticks),
                           now=lambda: T0)  # fmt: skip
    # star 1: 28000 + 120 (the locked bound) fits; it took 500; star 2: 28500 + 500 > 28800
    assert reason == "cap reached" and _kinds(j) == ["header", "start", "rows", "closed"]
    assert "before TIC 12" in r.read_chain(j)[0][-1]["detail"]
    assert r.star_cpu_check(0.0, [], r.MEASURE_CPU_RESERVE_S) is None
    assert r.star_cpu_check(28_700.0, [], 120.0).startswith("cap reached")
    assert r.star_cpu_check(28_700.0, [50.0, 90.0], 120.0) is None


def test_verified_records_refuses_a_malformed_measurement_journal(panel):
    p = {k: v for k, v in panel.items() if k != "_curves"}
    hdr = {"kind": "header", "panel_sha256": r.sha_json(p)}
    rows = [{"slot": sl, "arm": arm, "state": "accepted"} for sl in range(h.M) for arm in h.ARMS]
    good = [hdr, {"kind": "start", "tic": 11}, {"kind": "rows", "tic": 11, "rows": rows},
            {"kind": "closed", "reason": "done"}]  # fmt: skip
    assert r.verified_records(p, good)[11]["rows"] == rows
    assert r.measurement_state(p, good, True) == "interrupted"  # stars 12 and 13 have no rows
    assert r.measurement_state(p, [], True) == "interrupted"
    bad = [
        [{"kind": "header", "panel_sha256": "x"}],
        [hdr, {"kind": "closed", "reason": "operator"}],
        [hdr, {"kind": "closed", "reason": "done"}, {"kind": "start", "tic": 11}],
        [hdr, {"kind": "start", "tic": 11}, {"kind": "start", "tic": 11}],
        [hdr, {"kind": "rows", "tic": 11, "rows": rows}],
        [hdr, {"kind": "start", "tic": 99}],
        [hdr, {"kind": "start", "tic": 11}, {"kind": "rows", "tic": 11, "rows": rows[:-1]}],
        [
            hdr,
            {"kind": "start", "tic": 11},
            {"kind": "failed", "tic": 11},
            {"kind": "start", "tic": 12},
        ],
        [hdr, {"kind": "pause"}],
    ]
    for recs in bad:
        with pytest.raises(r.JournalError):
            r.verified_records(p, recs)


def test_self_check_rows_and_freeze_panel(tmp_path, monkeypatch):
    recs = [{"kind": "rows", "tic": 1, "rows": [{"reason": "self-check: x"}, {"reason": "other"},
                                                {"state": "accepted"}]}]  # fmt: skip
    assert r.self_check_rows(recs) == 1
    t, f, s = white(seed=3)
    data = b"walk-bytes"
    sha = hashlib.sha256(data).hexdigest()
    (tmp_path / f"{sha}.fits").write_bytes(data)
    monkeypatch.setattr(h, "curve_from_product", lambda d, bm: (t, f, s))
    walk_res = {"admitted": {"quiet": [21], "active": []}, "stop": "frame exhausted"}
    pos = [{"tic": 21, "sector": 110, "file": fname(21), "sha256": sha, "A": 1.0}]
    p = r.freeze_panel(walk_res, pos, SEED, tmp_path, 17087)
    assert p["stars"][0]["manifest"]["curve_input_sha256"] == h.sp.input_sha256(t, f, s)
    assert r.panel_identity(walk_res, pos) == [["quiet", 21, 110, fname(21), sha, 1.0]]
    with pytest.raises(r.CapReached, match="before TIC 21"):
        r.freeze_panel(walk_res, pos, SEED, tmp_path, 17087, used_cpu=28_780.0)
    (tmp_path / f"{sha}.fits").write_bytes(b"changed")
    with pytest.raises(h.HarnessRefused):
        r.freeze_panel(walk_res, pos, SEED, tmp_path, 17087)


# --- approvals, push records and the code hash --------------------------------------------------


def _run_payload(**over):
    run = {"id": 5, "path": r.WORKFLOW, "event": "push", "head_sha": LC, "run_attempt": 1,
           "created_at": LOCK_TS, "repository": {"full_name": r.REPOSITORY},
           "head_repository": {"full_name": r.REPOSITORY}}  # fmt: skip
    return run | over


def test_push_record_needs_the_one_push_run_of_the_exact_commit():
    rec = r.push_record(LC, [_run_payload(), _run_payload(path=".github/workflows/x.yml", id=6)])
    assert rec == {"commit": LC, "run_id": 5, "head_sha": LC, "run_attempt": 1,
                   "timestamp_utc": LOCK_TS}  # fmt: skip
    for runs in ([], [_run_payload(), _run_payload(id=7)], [_run_payload(head_sha="2" * 40)],
                 [_run_payload(head_repository={"full_name": "fork/refute"})]):  # fmt: skip
        with pytest.raises(r.StepRefused):
            r.push_record(LC, runs)


def comment(first_line, login="klucilla", issue=218, edited=False, rest="\n\nmore text"):
    return {"user": {"login": login},
            "issue_url": f"https://api.github.com/repos/klucilla/refute/issues/{issue}",
            "created_at": "2027-02-15T10:00:00Z",
            "updated_at": "2027-02-15T11:00:00Z" if edited else "2027-02-15T10:00:00Z",
            "body": first_line + rest}  # fmt: skip


URL7 = "https://github.com/klucilla/refute/issues/218#issuecomment-7"


def test_verify_approval_reads_the_unedited_comment_of_the_maintainer():
    asked = []

    def get_json(c):
        return lambda url: asked.append(url) or c

    line = r.launch_line("a" * 64)
    rec = r.verify_approval(URL7, line, get_json(comment(line)))
    assert rec["id"] == 7 and rec["body_sha256"] == hashlib.sha256(
        (line + "\n\nmore text").encode()).hexdigest()  # fmt: skip
    assert asked == ["https://api.github.com/repos/klucilla/refute/issues/comments/7"]
    for c in (comment(line, login="someone"), comment(line, issue=217),
              comment(line, edited=True), comment(line + " "), comment("ok, " + line),
              comment("", rest="")):  # fmt: skip
        with pytest.raises(r.StepRefused):
            r.verify_approval(URL7, line, get_json(c))
    for url in ("https://github.com/klucilla/refute/issues/217#issuecomment-7",
                URL7 + "?x=1", "yes", None):  # fmt: skip
        with pytest.raises(r.StepRefused, match="not a comment URL"):
            r.verify_approval(url, line, get_json(comment(line)))


def test_the_lock_tree_code_hash_is_compute_code_hash_on_that_tree(tmp_path):
    from refute.core.codehash import compute_code_hash

    def git(*a):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid",  # noqa: S603, S607
                        "-c", "core.autocrlf=false", *a], cwd=tmp_path, check=True,
                       capture_output=True)  # fmt: skip

    git("init", "-q")
    (tmp_path / "src" / "refute" / "__pycache__").mkdir(parents=True)
    (tmp_path / "src" / "refute" / "a.py").write_bytes(b"x = 1\r\ny = 2\r\n")
    (tmp_path / "src" / "refute" / "b.bin").write_bytes(b"\x00\x01\r\n")
    (tmp_path / "src" / "refute" / "__pycache__" / "a.pyc").write_bytes(b"c")
    (tmp_path / "pyproject.toml").write_bytes(b"[project]\r\n")
    (tmp_path / "uv.lock").write_bytes(b"version = 1\n")
    (tmp_path / "README.md").write_bytes(b"x")
    git("add", "src/refute/a.py", "src/refute/b.bin", "pyproject.toml", "uv.lock", "README.md")
    git("commit", "-q", "-m", "x")
    head = r.git_out(tmp_path, "rev-parse", "HEAD")
    assert r.lock_tree_code_hash(tmp_path, head) == compute_code_hash(tmp_path).sha256
    (tmp_path / "src" / "refute" / "a.py").write_bytes(b"x = 2\n")
    assert r.lock_tree_code_hash(tmp_path, head) != compute_code_hash(tmp_path).sha256


# --- the drivers --------------------------------------------------------------------------------


KINDS = {1000: "active", 1001: "bad"} | {t: "quiet" for t in range(1002, 1012)}
SCRIPT = "\n".join(f"curl -o {fname(t)} https://x/{fname(t)}" for t in KINDS).encode()
CSV = b"# S110\nTICID,Camera\n" + b"".join(b"%d,1\n" % t for t in KINDS)
LIST_URL = "https://tess.mit.edu/observations/all_targets_S110_v2.csv"


RELEASED = {110: r.parse_utc(A2), 111: None}  # when the fake MAST lists each sector publicly


class RunWorld:
    """A synthetic project root with the lock's committed files, and fakes for git (evidence,
    publish, ever committed, a file at a commit), the GitHub API, MAST's count API and the clock.
    """

    def __init__(self, root: Path, released: dict | None = None) -> None:
        self.root, self.released = root, dict(RELEASED if released is None else released)
        self.clock = [IN_WINDOW]
        self.published: list[list[str]] = []
        self.comments: dict[int, dict] = {}
        self.unpushed: set[str] = set()
        man = root / r.MANIFEST_R
        man.parent.mkdir(parents=True)
        man.write_text(json.dumps({"read": {"quality_bitmask_value": 17087}}))
        x = gap_record(gap="the Drive archives", tics=(1009,))
        (root / "docs").mkdir(exist_ok=True)
        (root / "docs" / "x.json").write_bytes(x)
        exposed = {"schema": r.EXPOSED_SCHEMA, "repository_head": PARENT, "required": REQ_CHECK,
                   "tics": sorted(REQ_UNION | {1005}), "gaps": [{
                       "source": "the Drive archives", "disposition": {
                           "record": "docs/x.json",
                           "record_sha256": hashlib.sha256(x).hexdigest()}}]}  # fmt: skip
        files = {"drn": DRN_FULL, "target_lists_index": b"<html></html>",
                 "zero_count": (ROOT / ZERO_REL).read_bytes(),
                 "exposed": json.dumps(exposed).encode(), "toi": b'{"tics": []}',
                 "ebs": b'{"tics": ["TIC 1006"]}'}  # fmt: skip
        for name, data in files.items():
            p = root / r.LOCKED_FILES[name]
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
        for name, rel in r.PINNED.items():  # the exposure tool is imported by the frame: real
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            real = name == "exposed_tics.py"
            (root / rel).write_bytes(
                (ROOT / rel).read_bytes() if real else f"pinned {name}".encode()
            )
        self.pushed_at = {LC: LOCK_TS}  # a commit's push run created_at
        self.local_only: set[str] = set()  # committed, never pushed
        self.snap: dict[str, bytes] = {}  # each published file as last pushed
        self.hook = None  # called with the paths before each publish
        self.ahead = False  # a local commit not on origin/main (a failed push)
        self.run = self.make()

    def make(self, **over) -> r.Run:
        kw = {"evidence": self.evidence, "publish": self.publish, "get_json": self.get_json,
              "now": lambda: self.clock[0], "code_hash": lambda: "c" * 64,
              "tree_hash": lambda c: "c" * 64, "parent": lambda c: PARENT,
              "committed": lambda rel: any(rel in p for p in self.published),
              "pushed": self.pushed, "ancestor": lambda a, b: True, "blob": self.blob,
              "last": self.last, "fetch": lambda: None,
              "synced": lambda: not self.ahead}  # fmt: skip
        return r.Run(self.root, **(kw | over))

    def pushed(self, rel):
        if rel in self.local_only or not any(rel in p for p in self.published):
            return None
        return hashlib.sha1(rel.encode()).hexdigest()

    def last(self, rel):
        """The last local commit touching ``rel``: an unpushed one for ``unpushed`` paths."""
        if not any(rel in p for p in self.published):
            return None
        if rel in self.unpushed or rel in self.local_only:
            return "e" * 40
        return hashlib.sha1(rel.encode()).hexdigest()

    def blob(self, commit, rel):  # the lock parent's files are the repository's own
        if rel in self.snap and commit == hashlib.sha1(rel.encode()).hexdigest():
            return self.snap[rel]
        return ((ROOT if commit == PARENT else self.root) / rel).read_bytes()

    def evidence(self, rel, at=None):
        if rel in self.unpushed:
            raise r.NotPushed(f"{rel}: not pushed")
        if not (self.root / rel).exists():
            raise r.StepRefused(f"{rel}: never committed")
        return {"path": rel, "commit": at or hashlib.sha1(rel.encode()).hexdigest()}

    def publish(self, paths, msg):
        if self.hook is not None:  # a failed commit or push raises here (nothing is recorded)
            self.hook(paths)
        self.published.append(list(paths))
        for p in paths:
            self.pushed_at[hashlib.sha1(p.encode()).hexdigest()] = r.utc_text(self.clock[0])
            if (self.root / p).is_file():
                self.snap[p] = (self.root / p).read_bytes()
        return "f" * 40

    def get_json(self, url):
        if "/actions/runs?" in url:
            sha = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)["head_sha"][0]
            return {"total_count": 1, "workflow_runs": [_run_payload(
                head_sha=sha, created_at=self.pushed_at[sha])]}  # fmt: skip
        return self.comments[int(url.rsplit("/", 1)[-1])]

    def poster(self, url, body, timeout):
        """MAST's count API: a sector is listed (PUBLIC and in all) from its release time on."""
        req = json.loads(urllib.parse.parse_qs(body.decode())["request"][0])
        f = {x["paramName"]: x["values"][0] for x in req["params"]["filters"]}
        released = self.released.get(f["sequence_number"])
        n = 7 if released is not None and self.clock[0] >= released else 0
        return 200, caom_text(n).encode()

    def counts(self, *times):
        """One post-lock count round at each time."""
        for t in times:
            self.clock[0] = r.parse_utc(t)
            r.step_count(self.run, poster=self.poster, sleep=self.sleep)
        self.clock[0] = IN_WINDOW

    def sleep(self, s):
        self.clock[0] += dt.timedelta(seconds=s)

    def getter(self, url, deadline):
        for s in (110, 111):  # MAST's TAP: a released sector's rows dated its release day
            if url == r.tap_release_url(s):
                t = self.released.get(s)
                day = t.replace(hour=0, minute=0, second=0, microsecond=0) if t else None
                return tap_ok(tap_body(7, day) if day else tap_body(0))
        if url == r.LC_SCRIPT_URL.format(sector=110):
            return ok_get(SCRIPT)
        if url == r.TARGET_LISTS_INDEX_URL:
            return ok_get(b'<a href="all_targets_S110_v2.csv">S110</a>')
        if url == LIST_URL:
            return ok_get(CSV)
        raise AssertionError(f"unexpected URL {url}")

    def through_order(self):
        r.step_lock_record(self.run, LC)
        self.counts(A1, A2)
        r.step_eligibility(self.run, getter=self.getter)
        r.step_frame(self.run, getter=self.getter, sleep=noop)
        return r.step_order(self.run)

    def walk_kw(self, world=None):
        world = world or World(KINDS)
        return {"getter": world.get, "sleep": noop, "validate": fake_validate,
                "clock": lambda: 0.0, "cpu": lambda: 0.0}  # fmt: skip

    def claim(self, run=None, cid=101, line=None, **over):
        run = run or self.run
        psha = hashlib.sha256((self.root / run.rel("panel")).read_bytes()).hexdigest()
        claim = {"measurement_id": h.MEASUREMENT_ID, "lock_commit": LC, "panel_sha256": psha,
                 "authorization": f"https://github.com/klucilla/refute/issues/218"
                                  f"#issuecomment-{cid}"} | over  # fmt: skip
        (self.root / r.RUN_DOC_REL / "claim.yaml").write_text(json.dumps(claim))  # JSON is YAML
        self.comments[cid] = comment(line or r.launch_line(psha))
        return psha

    def through_claim(self):
        self.through_order()
        r.step_walk(self.run, **self.walk_kw())
        r.step_panel(self.run, cpu=lambda: 0.0)
        return self.claim()


def test_the_registered_sequence_end_to_end(tmp_path, fake_read, quota3):
    w = RunWorld(tmp_path)
    run = w.run
    with pytest.raises(r.StepRefused, match="does not exist"):
        r.step_eligibility(run)
    with pytest.raises(r.StepRefused, match="does not exist"):
        r.step_count(run, poster=w.poster)
    lock = r.step_lock_record(run, LC)
    assert lock["seed"] == h.pool_seed(LC) and lock["timestamp_utc"] == LOCK_TS
    assert lock["lock_parent"] == PARENT and lock["pins"]["code_hash"] == "c" * 64
    assert set(lock["locked_files"]) == set(r.LOCKED_FILES)
    w.counts(A1, A2)
    c1, c2 = run.load("count-001"), run.load("count-002")
    assert c1["prev"]["step"] == "lock-record" and c2["prev"]["step"] == "count-001"
    assert c1["sectors"] == [110, 111] and c2["sectors"] == [110, 111]
    assert c1["definition"] == r.PUBLICLY_AVAILABLE and len(c2["queries"]) == 4
    el = r.step_eligibility(run, getter=w.getter)
    assert el["eligible"] == [110] and el["prev"]["step"] == "count-002"
    states = {x["sector"]: x["state"] for x in el["sectors"]}
    assert states == {110: "eligible", 111: "unresolved"}
    assert el["sectors"][0]["bracket"] == {"last_zero": "count-001", "first_public": "count-002"}
    assert el["sectors"][0]["t_obs_release_utc"] == r.utc_text(r.parse_utc(DAY2))
    date = el["release_dates"]["110"]
    assert date["capture"]["url"] == r.tap_release_url(110) and date["capture"]["sha256"] == (
        hashlib.sha256(tap_body(7, DAY2)).hexdigest())  # fmt: skip
    assert r.release_of_record(date, 110)["n"] == 7
    assert el["release_dates"]["111"]["release"]["n"] == 0
    assert el["release_evidence"] == r.RELEASE_EVIDENCE
    assert el["counts"] == [{"step": f"count-00{k}", "push_utc": r.utc_text(r.parse_utc(t))}
                            for k, t in ((1, A1), (2, A2))]  # fmt: skip
    with pytest.raises(r.StepRefused, match="eligibility is written"):
        r.step_count(run, poster=w.poster)
    fr = r.step_frame(run, getter=w.getter, sleep=noop)
    assert fr.get("why") is None and fr["state"] == "resolved" and fr["counts"]["excluded"] == 3
    assert {t for t, _s in fr["assigned"]} == set(KINDS) - {1005, 1006, 1009}  # 1009: a gap
    o = r.step_order(run)
    assert o["order"] == h.walk_order(lock["seed"], [t for t, _s in fr["assigned"]])
    wk = w.walk_kw()
    wres = r.step_walk(run, **wk)
    jrel = f"{r.RUN_DOC_REL}/walk.jsonl"
    assert wres["step"] == "walk" and len(wres["admitted"]["quiet"]) == 3
    assert [run.rel("walk"), jrel] in w.published
    with pytest.raises(r.StepRefused, match="walk is finished"):
        r.step_walk(run, **wk)
    p = r.step_panel(run, cpu=lambda: 0.0)
    panel = p["panel"]
    assert [s["tic"] for s in panel["stars"] if s["class"] == "quiet"] == wres["admitted"]["quiet"]
    with pytest.raises(r.StepRefused, match="claim is not written"):
        r.step_measure(run, scorer=Scorer())
    w.claim(line=r.launch_line("0" * 64))
    with pytest.raises(r.StepRefused, match="maintainer's unedited"):
        r.step_measure(run, scorer=Scorer())
    w.claim(lock_commit="3" * 40)
    with pytest.raises(r.StepRefused, match="does not name"):
        r.step_measure(run, scorer=Scorer())
    w.claim()
    with pytest.raises(r.StepRefused, match="after the panel"):
        r.step_measure(w.make(ancestor=lambda a, b: False), scorer=Scorer())
    assert not run.exists("measure-start")  # every refusal came before the start record
    mrel = f"{r.RUN_DOC_REL}/measure.jsonl"
    assert r.step_measure(run, scorer=Scorer(), cpu=lambda: 0.0) == {"state": "closed",
                                                                     "reason": "done"}  # fmt: skip
    assert w.published[-2:] == [[run.rel("measure-start"), mrel], [mrel]]
    with pytest.raises(r.StepRefused, match="no second start"):
        r.step_measure(run, scorer=Scorer())
    res = r.step_results(run)
    dec = res["decision"]
    assert res["prev"]["step"] == "measure-start" and dec["measurement"] == "complete"
    assert dec["check"] == "INCONCLUSIVE" and "quiet: short quota (3 of 100 stars)" in (
        dec["inconclusive_reasons"])  # fmt: skip
    assert (
        res["start_push"]["commit"] == hashlib.sha1(run.rel("measure-start").encode()).hexdigest()
    )
    assert res["claim"]["approval"]["id"] == 101
    assert res["measure_journal_sha256"] == r.read_chain(tmp_path / mrel)[1]
    for step in (lambda: r.step_measure(run, scorer=Scorer()), lambda: r.step_walk(run),
                 lambda: r.step_panel(run), lambda: r.step_results(run)):  # fmt: skip
        with pytest.raises(r.StepRefused, match="nothing runs after"):
            step()


def test_an_interrupted_or_lost_measurement_is_inconclusive_and_never_rescored(tmp_path, fake_read,
                                                                               quota3):  # fmt: skip
    w = RunWorld(tmp_path / "a")
    w.through_claim()
    assert r.step_measure(w.run, scorer=Scorer(boom_on=3), cpu=lambda: 0.0)["reason"] == (
        "scorer failure")  # fmt: skip
    dec = r.step_results(w.run)["decision"]
    assert dec["measurement"] == "interrupted" and "interrupted measurement" in dec[
        "inconclusive_reasons"]  # fmt: skip
    w = RunWorld(tmp_path / "b")
    w.through_claim()
    r.step_measure(w.run, scorer=Scorer(), cpu=lambda: 0.0)
    (tmp_path / "b" / r.RUN_DOC_REL / "measure.jsonl").unlink()  # local state lost
    with pytest.raises(r.StepRefused, match="no second start"):
        r.step_measure(w.run, scorer=Scorer())
    res = r.step_results(w.run)  # Codex lock round 7, finding 1: the pushed journal is read
    jrel = f"{r.RUN_DOC_REL}/{r.MEASURE_JOURNAL}"
    assert res["decision"]["measurement"] == "interrupted" and "start_problem" not in res
    assert "interrupted measurement" in res["decision"]["inconclusive_reasons"]  # round 8, f. 4
    assert res["journal_local"] == "missing" and res["closure"] == "done"
    assert res["measure_journal_sha256"] == r.chain_of(w.snap[jrel], "j")[1]
    assert res["prev"]["step"] == "measure-start"
    w = RunWorld(tmp_path / "c")  # the pushed start record lost locally (round 4, finding 4)
    w.through_claim()
    r.step_measure(w.run, scorer=Scorer(), cpu=lambda: 0.0)
    (tmp_path / "c" / w.run.rel("measure-start")).unlink()
    res = r.step_results(w.run)
    assert res["decision"]["measurement"] == "interrupted" and "does not exist" in (
        res["start_problem"])  # fmt: skip
    assert res["prev"]["step"] == "panel" and res["claim"] is None


def test_the_measurement_refuses_a_panel_that_is_not_the_walks_or_after_the_deadline(
        tmp_path, fake_read, quota3):  # fmt: skip
    w = RunWorld(tmp_path / "a")  # round 4, finding 5: any one star dropped from the panel
    w.through_order()  # a walk that admits active stars too
    r.step_walk(w.run, **w.walk_kw(World({t: "quiet" if t > 1007 else "active" for t in KINDS})))
    r.step_panel(w.run, cpu=lambda: 0.0)
    prel = tmp_path / "a" / w.run.rel("panel")
    orig = prel.read_bytes()
    stars = json.loads(orig)["panel"]["stars"]
    assert {s["class"] for s in stars} == {"quiet", "active"}  # an active star is covered
    for i in range(len(stars)):
        art = json.loads(orig)
        del art["panel"]["stars"][i]
        prel.write_bytes((json.dumps(art, sort_keys=True, indent=1) + "\n").encode("ascii"))
        w.claim()
        with pytest.raises(r.StepRefused, match="not the replayed walk's"):
            r.step_measure(w.run, scorer=Scorer())
    assert not w.run.exists("measure-start")
    w = RunWorld(tmp_path / "b")  # round 4, finding 6
    w.through_claim()
    w.clock[0] = r.parse_utc(r.PHASE_DEADLINE_UTC)
    with pytest.raises(r.StepRefused, match="phase deadline"):
        r.step_measure(w.run, scorer=Scorer())
    assert not w.run.exists("measure-start")


def test_a_start_witnessed_late_is_never_scored_and_a_local_start_is_a_stop(tmp_path, fake_read,
                                                                            quota3):  # fmt: skip
    w = RunWorld(tmp_path / "a")  # round 5, finding 5: the start's push run after the deadline
    w.through_claim()
    srel = w.run.rel("measure-start")
    w.pushed_at[hashlib.sha1(srel.encode()).hexdigest()] = r.PHASE_DEADLINE_UTC
    real_publish = w.publish

    def publish(paths, msg):  # the push run's created_at is GitHub's: keep the late one
        late = {p: w.pushed_at.get(hashlib.sha1(p.encode()).hexdigest()) for p in paths}
        out = real_publish(paths, msg)
        for p, t in late.items():
            if p == srel and t:
                w.pushed_at[hashlib.sha1(p.encode()).hexdigest()] = t
        return out

    scorer = Scorer()
    got = r.step_measure(w.make(publish=publish), scorer=scorer, cpu=lambda: 0.0)
    assert got == {"state": "closed", "reason": "start witness late"} and scorer.n == 0
    jrel = f"{r.RUN_DOC_REL}/{r.MEASURE_JOURNAL}"
    assert [jrel] in w.published  # round 6, finding 3: the unscored closure is pushed
    res = r.step_results(w.run)
    assert res["decision"]["measurement"] == "interrupted" and res["start_commit"]
    assert res["closure"] == "start witness late"
    w = RunWorld(tmp_path / "b")  # the witness never readable
    w.through_claim()
    sleeps = []
    scorer = Scorer()

    def runs_down(url):
        if "/actions/runs?" in url:
            raise OSError("down")
        return w.get_json(url)

    got = r.step_measure(w.make(get_json=runs_down), scorer=scorer, cpu=lambda: 0.0,
                         sleep=sleeps.append)  # fmt: skip
    assert got == {"state": "closed", "reason": "start witness unavailable"} and scorer.n == 0
    assert sleeps == [r.WITNESS_WAIT_S] * (r.WITNESS_ATTEMPTS - 1)
    w.clock[0] = r.parse_utc(r.PHASE_DEADLINE_UTC)
    w.unpushed.add(jrel)  # the closure committed, its push failed: a stop, never a guess
    with pytest.raises(r.StepRefused, match="committed but not pushed"):
        r.step_results(w.run)
    w.unpushed.clear()
    res = r.step_results(w.run)  # the API is back: the reason is still the recorded one
    assert res["closure"] == "start witness unavailable"
    assert res["decision"]["measurement"] == "interrupted"
    w = RunWorld(tmp_path / "c")  # round 5, finding 4: a start committed, never pushed
    w.through_claim()
    r.step_measure(w.run, scorer=Scorer(), cpu=lambda: 0.0)
    w.local_only.add(w.run.rel("measure-start"))
    w.clock[0] = r.parse_utc(r.PHASE_DEADLINE_UTC)
    with pytest.raises(r.StepRefused, match="not pushed: stop"):
        r.step_results(w.run)
    (tmp_path / "c" / w.run.rel("measure-start")).unlink()
    w.published = [p for p in w.published if w.run.rel("measure-start") not in p]
    with pytest.raises(r.StepRefused, match="no second start"):  # the journal file stands
        r.step_measure(w.run, scorer=Scorer())


def runs_down(w):
    """The GitHub API with the Actions runs unreadable (the comments still read)."""

    def get_json(url):
        if "/actions/runs?" in url:
            raise OSError("down")
        return w.get_json(url)

    return get_json


def test_the_results_check_the_journal_push_first_and_read_the_pushed_blob(tmp_path, fake_read,
                                                                          quota3):  # fmt: skip
    """Codex lock round 7: the journal's last commit is checked before anything else; the pushed
    blob is read before the start's push run is looked up; a missing witness keeps the closure
    and the journal hash; a scored journal waits for its witness."""
    jrel = f"{r.RUN_DOC_REL}/{r.MEASURE_JOURNAL}"
    w = RunWorld(tmp_path / "a")  # finding 1: the witness unavailable at the measure and after
    w.through_claim()
    down = w.make(get_json=runs_down(w))
    got = r.step_measure(down, scorer=Scorer(), cpu=lambda: 0.0, sleep=noop)
    assert got["reason"] == "start witness unavailable"
    res = r.step_results(down)
    assert res["closure"] == "start witness unavailable" and res["start_push"] is None
    assert "down" in res["witness_problem"] and "start_problem" not in res
    assert res["measure_journal_sha256"] == r.chain_of(w.snap[jrel], "j")[1]
    assert res["decision"]["measurement"] == "interrupted"
    for case in ("missing", "differs", "witness-down"):  # finding 2: an unpushed closure
        w = RunWorld(tmp_path / case)
        w.through_claim()
        r.step_measure(w.run, scorer=Scorer(), cpu=lambda: 0.0)
        w.unpushed.add(jrel)  # the closure commit's push failed
        local = tmp_path / case / jrel
        if case == "missing":
            local.unlink()
        elif case == "differs":
            local.write_bytes(local.read_bytes() + b'{"x": 1}\n')
        n = len(w.published)
        run = w.make(get_json=runs_down(w)) if case == "witness-down" else w.run
        with pytest.raises(r.StepRefused, match="committed but not pushed"):
            r.step_results(run)
        assert len(w.published) == n and not run.exists("results")
    w = RunWorld(tmp_path / "e")  # no journal commit at all: the lost-state path
    w.through_claim()
    r.step_measure(w.run, scorer=Scorer(), cpu=lambda: 0.0)
    none = w.make(last=lambda rel: None if rel == jrel else w.last(rel),
                  pushed=lambda rel: None if rel == jrel else w.pushed(rel))  # fmt: skip
    res = r.step_results(none)
    assert res["decision"]["measurement"] == "interrupted" and "never pushed" in (
        res["start_problem"])  # fmt: skip
    assert res["measure_journal_sha256"] is None and res["start_push"]["commit"]
    w = RunWorld(tmp_path / "f")  # a scored journal: no result without its witness
    w.through_claim()
    r.step_measure(w.run, scorer=Scorer(), cpu=lambda: 0.0)
    n = len(w.published)
    with pytest.raises(r.StepRefused, match="push run is not readable"):
        r.step_results(w.make(get_json=runs_down(w)))
    assert len(w.published) == n and not w.run.exists("results")
    local = tmp_path / "f" / jrel
    local.write_bytes(local.read_bytes() + b'{"x": 1}\n')  # a local edit never counts
    res = r.step_results(w.run)  # Codex lock round 8, finding 4: never "complete"
    assert res["decision"]["measurement"] == "interrupted" and res["journal_local"] == "differs"
    assert res["measure_journal_sha256"] == r.chain_of(w.snap[jrel], "j")[1]
    assert res["closure"] == "done"  # the pushed rows, closure and hash stay as evidence


def test_no_release_date_leaves_the_sector_unresolved(tmp_path):
    w = RunWorld(tmp_path)  # SOURCE-V0519 item 1: the release query fails, no date
    r.step_lock_record(w.run, LC)
    w.counts(A1, A2)

    def getter(url, deadline):
        if url == r.tap_release_url(110):
            return {"status": 400, "declared": None, "inbound": 0, "data": None,
                    "why": "HTTP 400", "last_modified": None}  # fmt: skip
        return w.getter(url, deadline)

    el = r.step_eligibility(w.run, getter=getter, sleep=noop)
    assert el["eligible"] == []
    s110 = el["sectors"][0]
    assert s110["state"] == "unresolved" and "no checked release query" in s110["why"]
    assert len(el["release_dates"]["110"]["capture"]["attempts"]) == r.CAPTURE_ATTEMPTS


def test_a_nominal_date_before_a_post_lock_zero_is_no_contradiction(tmp_path):
    w = RunWorld(tmp_path)  # the controls' shape (amendment 1, limit 3): the earliest
    r.step_lock_record(w.run, LC)  # t_obs_release precedes a witnessed PUBLIC zero
    w.counts(A1, ZERO_LATE, A2)

    def getter(url, deadline):
        if url == r.tap_release_url(110):
            return tap_ok(tap_body(7, "2027-01-04T00:00:00Z"))
        return w.getter(url, deadline)

    el = r.step_eligibility(w.run, getter=getter, sleep=noop)
    assert el["eligible"] == [110], el["sectors"][0]
    assert el["sectors"][0]["bracket"] == {"last_zero": "count-002", "first_public": "count-003"}


def test_a_t_obs_release_at_the_lock_push_leaves_the_sector_unresolved(tmp_path):
    w = RunWorld(tmp_path)  # amendment 1, limit 4: a nominal date at or before the lock push
    r.step_lock_record(w.run, LC)
    w.counts(A1, A2)

    def getter(url, deadline):
        if url == r.tap_release_url(110):
            return tap_ok(tap_body(7, LOCK_TS))
        return w.getter(url, deadline)

    el = r.step_eligibility(w.run, getter=getter, sleep=noop)
    assert el["eligible"] == [] and "strictly after the lock push" in el["sectors"][0]["why"]


def test_a_sizing_cap_stop_is_recorded_and_terminal(tmp_path, fake_read, quota3):
    w = RunWorld(tmp_path)  # round 5, finding 7
    w.through_order()
    r.step_walk(w.run, **w.walk_kw())
    ticks = iter([0.0, 0.0, 10.0, 10.0, 28_790.0, 28_790.0, 28_800.0])
    p = r.step_panel(w.run, cpu=lambda: next(ticks))
    assert p["panel"] is None and "cap reached" in p["stop"] and p["cpu_s"] > 0
    assert [w.run.rel("panel")] in w.published
    with pytest.raises(r.StepRefused, match="no second sizing"):  # round 6, finding 4
        r.step_panel(w.run, cpu=lambda: pytest.fail("sized again"))
    w.claim()
    with pytest.raises(r.StepRefused, match="sizing stopped"):
        r.step_measure(w.run, scorer=Scorer())
    res = r.step_results(w.run)
    assert res["decision"]["check"] == "INCONCLUSIVE"
    assert any("sizing stopped" in x for x in res["decision"]["inconclusive_reasons"])
    stop = w.run.load("panel")
    assert res["panel_stop"] == {"commit": stop["_commit"], "sha256": stop["_sha256"],
                                 "cpu_s": stop["cpu_s"]}  # fmt: skip


def test_the_pinned_exposure_tool_and_the_count_chain_are_checked(tmp_path, fake_read, quota3):
    w = RunWorld(tmp_path / "a")  # round 5, finding 6
    r.step_lock_record(w.run, LC)
    w.counts(A1, A2)
    r.step_eligibility(w.run, getter=w.getter)
    tool = tmp_path / "a" / r.EXPOSED_TOOL
    tool.write_bytes(tool.read_bytes() + b"\n# edited\n")
    with pytest.raises(r.StepRefused, match="TAMPERED"):
        r.step_frame(w.run, getter=w.getter, sleep=noop)
    w = RunWorld(tmp_path / "b")  # round 5, finding 2: a count not committed after its predecessor
    r.step_lock_record(w.run, LC)
    w.counts(A1, A2)
    with pytest.raises(r.StepRefused, match="not committed after its predecessor"):
        r.step_eligibility(w.make(ancestor=lambda a, b: False))
    lock_ts = r.parse_utc(LOCK_TS)  # the first count waits out the clock tolerance
    w = RunWorld(tmp_path / "c")
    r.step_lock_record(w.run, LC)
    w.counts(LOCK_TS)
    q = w.run.load("count-001")["queries"][0]
    assert r.parse_utc(q["requested_utc"]) > lock_ts + dt.timedelta(seconds=r.CLOCK_TOLERANCE_S)


def test_the_counts_run_after_the_lock_until_the_cutoff_and_stop_once_public(tmp_path):
    w = RunWorld(tmp_path, released={110: r.parse_utc(A1), 111: r.parse_utc(A2)})
    run = w.run
    r.step_lock_record(run, LC)
    w.counts(A1)  # 110 is already public at the first post-lock count
    assert run.load("count-001")["sectors"] == [110, 111]
    w.counts(A2)
    assert run.load("count-002")["sectors"] == [111]  # 110 has its public count
    with pytest.raises(r.StepRefused, match="no priority sector is left"):
        w.counts("2027-01-06T00:00:00Z")
    w.clock[0] = IN_WINDOW
    el = r.step_eligibility(run, getter=w.getter)
    assert el["eligible"] == [111]
    states = {x["sector"]: (x["state"], x["why"]) for x in el["sectors"]}
    assert states[110] == (
        "unresolved",
        "no qualifying zero count precedes the first public request",
    )
    w = RunWorld(tmp_path / "late")
    r.step_lock_record(w.run, LC)
    with pytest.raises(r.StepRefused, match="release cutoff passed"):
        w.counts(r.RELEASE_CUTOFF_UTC)
    w.counts(A1)
    (tmp_path / "late" / w.run.rel("count-001")).unlink()  # pushed, then lost locally
    with pytest.raises(r.StepRefused, match="committed but is missing"):
        w.counts(A2)
    w = RunWorld(tmp_path / "tampered")
    r.step_lock_record(w.run, LC)
    with pytest.raises(r.StepRefused, match="TAMPERED"):
        r.step_count(w.make(code_hash=lambda: "d" * 64), poster=w.poster)


def test_the_launch_checks_the_pins_the_window_and_pushed_predecessors(tmp_path):
    w = RunWorld(tmp_path)
    run = w.run
    r.step_lock_record(run, LC)
    w.counts(A1, A2)
    pinned = tmp_path / r.PINNED["runner19.py"]
    pinned.write_bytes(b"edited")
    with pytest.raises(r.StepRefused, match="TAMPERED"):
        r.step_eligibility(run)
    pinned.write_bytes(b"pinned runner19.py")
    with pytest.raises(r.StepRefused, match="TAMPERED"):
        r.step_eligibility(w.make(code_hash=lambda: "d" * 64))
    w.clock[0] = M0 - dt.timedelta(seconds=1)
    with pytest.raises(r.StepRefused, match="capture window"):
        r.step_eligibility(run)
    w.clock[0] = IN_WINDOW
    w.unpushed.add(run.rel("count-002"))
    with pytest.raises(r.StepRefused, match="not pushed"):
        r.step_eligibility(run)
    w.unpushed.clear()
    assert r.step_eligibility(run, getter=w.getter)["eligible"] == [110]


def test_no_eligible_sector_leaves_the_check_inconclusive(tmp_path):
    w = RunWorld(tmp_path, released={110: r.parse_utc(A1), 111: None})  # public at once
    run = w.run
    r.step_lock_record(run, LC)
    w.counts(A1, A2)
    assert r.step_eligibility(run, getter=w.getter)["eligible"] == []
    fr = r.step_frame(run, getter=w.getter, sleep=noop)
    assert fr["state"] == "unresolved" and fr["why"] == "no eligible sector"
    with pytest.raises(r.StepRefused, match="nothing to order"):
        r.step_order(run)
    res = r.step_results(run)
    dec = res["decision"]
    assert res["prev"]["step"] == "frame" and dec["check"] == "INCONCLUSIVE"
    assert dec["walk"] == "none" and "no eligible sector by the release cutoff" in (
        dec["inconclusive_reasons"])  # fmt: skip


def test_missed_release_captures_end_the_run_only_after_their_window(tmp_path):
    w = RunWorld(tmp_path)
    r.step_lock_record(w.run, LC)
    with pytest.raises(r.StepRefused, match="window is open"):
        r.step_results(w.run)
    w.clock[0] = M0 + dt.timedelta(seconds=r.CAPTURE_WINDOW_S)
    res = r.step_results(w.run)
    assert res["prev"]["step"] == "lock-record" and res["decision"]["check"] == "INCONCLUSIVE"
    assert ("eligibility and frame were not both recorded before the release-cutoff window "
            "closed") in res["decision"]["inconclusive_reasons"]  # fmt: skip


def test_without_a_start_the_run_ends_only_at_the_deadline_or_by_decision(tmp_path, fake_read,
                                                                          quota3):  # fmt: skip
    w = RunWorld(tmp_path / "a")
    w.through_order()
    with pytest.raises(r.StepRefused, match="no terminal state"):
        r.step_results(w.run)
    url = "https://github.com/klucilla/refute/issues/218#issuecomment-102"
    w.comments[102] = comment(r.launch_line(LC))
    with pytest.raises(r.StepRefused, match="maintainer's unedited"):
        r.step_results(w.run, abandon=url)
    w.comments[102] = comment(r.abandon_line(LC))
    res = r.step_results(w.run, abandon=url)
    assert res["abandon"]["id"] == 102 and res["decision"]["check"] == "INCONCLUSIVE"
    assert any("maintainer's decision" in x for x in res["decision"]["inconclusive_reasons"])
    w = RunWorld(tmp_path / "b")
    w.through_order()
    r.step_walk(w.run, **w.walk_kw())
    w.clock[0] = r.parse_utc(r.PHASE_DEADLINE_UTC)
    res = r.step_results(w.run)
    assert any("phase deadline" in x for x in res["decision"]["inconclusive_reasons"])


def test_the_walk_journal_must_be_its_pushed_record(tmp_path, fake_read, quota3):
    w = RunWorld(tmp_path)
    w.through_order()
    jrel = f"{r.RUN_DOC_REL}/walk.jsonl"
    (tmp_path / jrel).write_text("stray\n")
    got = r.step_walk(w.run, **w.walk_kw())
    assert got["state"] == "stopped" and "never committed" in got["why"]
    (tmp_path / jrel).unlink()
    failing = World(KINDS, {t: [F503] * 3 for t in KINDS})
    got = r.step_walk(w.run, **w.walk_kw(failing))
    assert got["state"] == "paused" and w.published[-1] == [jrel]
    (tmp_path / jrel).unlink()  # pushed, then lost locally
    got = r.step_walk(w.run, **w.walk_kw())
    assert got["state"] == "stopped" and "lost or differs" in got["why"]
