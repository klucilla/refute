"""The screening rules of step 3 (#224): the masks, the activity statistic, the hash-checked
records, the approval gate and the selection walk. Synthetic values only; no network.
Exploratory, method_status: not_validated."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "docs" / "validation" / "v0.5.13" / "tools" / "s3_screen.py"
_spec = importlib.util.spec_from_file_location("s3_screen", TOOL)
sc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sc)


def test_masks():
    t = np.arange(0.0, 10.0, 0.01)
    keep = sc.apply_masks(t, [{"period_days": 2.0, "epoch_btjd": 1.0, "half_width_days": 0.1}])
    centres = [1.0, 3.0, 5.0, 7.0, 9.0]
    for c in centres:
        assert not keep[np.argmin(np.abs(t - c))]
    assert keep[np.argmin(np.abs(t - 2.0))]


def test_activity_white_is_near_one_and_classes():
    rng = np.random.default_rng(3)
    t = np.arange(0.0, 20.0, 2.0 / 1440.0)
    s = np.full(t.size, 1e-3)
    res = sc.activity(t, 1.0 + s * rng.standard_normal(t.size), s)
    assert res["class"] == "quiet" and 0.8 < res["A"] < 1.2 and res["bins"] >= 24
    slow = 5e-3 * np.sin(2 * np.pi * t / 1.3)
    res = sc.activity(t, 1.0 + slow + s * rng.standard_normal(t.size), s)
    assert res["class"] == "active"
    res = sc.activity(t[:1000], np.ones(1000), np.full(1000, 1e-3))
    assert res["class"] == "unusable"


def test_records_are_hash_checked(tmp_path):
    p = tmp_path / "r.json"
    sc.write_record(p, {"class": "quiet", "A": 1.0})
    assert sc.read_record(p) == {"class": "quiet", "A": 1.0}
    p.write_text(p.read_text(encoding="utf-8").replace("quiet", "active"), encoding="utf-8")
    assert sc.read_record(p) is None


def test_preflight_checks_code_parts_and_the_gate(tmp_path, monkeypatch):
    monkeypatch.setattr(sc, "ROOT", tmp_path)
    for rel in sc.CODE:
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(rel, encoding="utf-8")
    man = {
        "schema": sc.SCHEMA,
        "code_sha256": {r: sc.sha_file(r) for r in sc.CODE},
        "parts": sc.PARTS,
    }
    calls = []

    def refuse(kind, rel, sha):
        calls.append((kind, rel, sha))
        return "the approval record is not committed"

    sha = "e" * 64
    got = sc.preflight(man, "m.json", "part-1", sha, refuse)
    assert got == "the approval record is not committed"
    assert calls == [("screen", "m.json", sha)]  # the loaded bytes' SHA-256 reaches the gate
    ok = lambda k, r, s: None  # noqa: E731
    assert sc.preflight(man, "m.json", "part-1", sha, ok) is None
    assert sc.preflight(man, "m.json", "part-99", sha, ok) == "not a frozen part ID"
    (tmp_path / sc.CODE[2]).write_text("changed", encoding="utf-8")
    assert "differs" in sc.preflight(man, "m.json", "part-1", sha, ok)


def test_parts_run_in_order_and_once(tmp_path):
    parts = ["part-1", "part-2", "part-3"]
    assert sc.part_may_start(tmp_path, parts, "part-1") is None
    assert "has not run" in sc.part_may_start(tmp_path, parts, "part-2")
    assert sc.create_exclusive(tmp_path / "part-1.started", "x")
    assert not sc.create_exclusive(tmp_path / "part-1.started", "y")
    assert "without ending" in sc.part_may_start(tmp_path, parts, "part-2")
    assert "already started" in sc.part_may_start(tmp_path, parts, "part-1")
    (tmp_path / "part-1.ended").write_text("x", encoding="utf-8")
    assert sc.part_may_start(tmp_path, parts, "part-2") is None


def test_record_matches():
    row = {"product": {"sha256": "c" * 64}, "mask_covers_every_phase": False, "status": "listed"}
    rec = {"manifest_sha256": "a" * 64, "pool": "DEV-H", "tic": 5, "class": "quiet",
           "product": {"sha256": "c" * 64}, "access": True}  # fmt: skip
    assert sc.record_matches(rec, "a" * 64, "DEV-H", 5, row)
    assert not sc.record_matches(rec, "b" * 64, "DEV-H", 5, row)
    assert not sc.record_matches(rec, "a" * 64, "DEV-T", 5, row)
    assert not sc.record_matches(
        {**rec, "product": {"sha256": "d" * 64}}, "a" * 64, "DEV-H", 5, row
    )
    assert not sc.record_matches({**rec, "class": "x"}, "a" * 64, "DEV-H", 5, row)
    # a record of an entry to read must carry its product (Codex screening round 3, finding 4)
    no_prod = {k: v for k, v in rec.items() if k != "product"}
    assert not sc.record_matches(no_prod, "a" * 64, "DEV-H", 5, row)
    assert not sc.record_matches(rec, "a" * 64, "DEV-H", 5, None)


def test_record_matches_no_access_entries():
    base = {"manifest_sha256": "a" * 64, "pool": "DEV-T", "tic": 7, "access": False}
    full = {"product": {"sha256": "c" * 64}, "mask_covers_every_phase": True, "status": "listed"}
    skip = {"product": {"sha256": "c" * 64}, "mask_covers_every_phase": False, "status": "skipped"}
    assert sc.record_matches({**base, "class": "unusable"}, "a" * 64, "DEV-T", 7, full)
    assert sc.record_matches({**base, "class": "skipped"}, "a" * 64, "DEV-T", 7, skip)
    assert not sc.record_matches({**base, "class": "quiet"}, "a" * 64, "DEV-T", 7, full)
    assert not sc.record_matches({**base, "class": "unusable"}, "a" * 64, "DEV-T", 7, skip)
    with_prod = {**base, "class": "unusable", "product": {"sha256": "c" * 64}}
    assert not sc.record_matches(with_prod, "a" * 64, "DEV-T", 7, full)
    assert not sc.record_matches({**base, "class": "unusable", "access": True}, "a" * 64,
                                 "DEV-T", 7, full)  # fmt: skip


def test_walk_fills_from_dev_t_only_for_shortfall():
    classes = {**{i: "quiet" for i in range(1, 31)}, **{i: "active" for i in range(31, 41)}}
    classes.update({100 + i: ("active" if i % 2 else "quiet") for i in range(120)})
    seen = []

    def classify(pool, tic):
        seen.append((pool, tic))
        return classes[tic]

    out = sc.walk(list(range(1, 41)), [100 + i for i in range(120)], classify)
    assert len(out["selected"]["quiet"]) == 20
    assert len(out["selected"]["active"]) == 20
    assert all(t >= 100 for t in out["selected"]["active"][10:])
    assert all(t < 100 for t in out["selected"]["quiet"])
    assert out["shortfall"] == {}
    # DEV-T stops at the first position at which both classes have 20
    assert sum(1 for p, _ in seen if p == "DEV-T") == 20
    assert [e["position"] for e in out["screened"] if e["pool"] == "DEV-T"] == list(range(1, 21))


def test_walk_positions_are_consumed_not_replaced():
    """Skipped, unusable and intermediate entries, and stars of a full class, consume their
    DEV-T position; the DEV-T walk never goes past 120 entries; a shortfall is reported."""
    order_h = [1, 2]
    order_t = list(range(100, 300))  # 200 entries; only the first 120 may be walked
    classes = {1: "quiet", 2: "active"}
    kinds = ["skipped", "unusable", "intermediate", "quiet", "active"]
    classes.update({t: kinds[(t - 100) % 5] for t in order_t})
    seen = []

    def classify(pool, tic):
        seen.append((pool, tic))
        return classes[tic]

    out = sc.walk(order_h, order_t, classify)
    walked_t = [t for p, t in seen if p == "DEV-T"]
    assert walked_t == order_t[: len(walked_t)] and len(walked_t) <= sc.CAPS["DEV-T"]
    assert len(out["selected"]["quiet"]) == 20 and len(out["selected"]["active"]) == 20
    # 19 more of each class are needed; every fifth entry is quiet or active
    assert walked_t[-1] == 100 + 5 * 18 + 4
    short = sc.walk(order_h, order_t[:20], classify)
    assert short["shortfall"] == {"quiet": 15, "active": 15}


def test_walk_counts_distinct_tics():
    out = sc.walk([5], [5, 6], lambda p, t: "quiet")
    assert out["selected"]["quiet"] == [5, 6]


def test_kic_position_from_the_recorded_response():
    pl = sc.pools_module()
    text = "Kepler ID,RA (J2000),Dec (J2000)\ninteger,ra,dec\n2436378,19 20 34.020,+37 44 28.92\n"
    res = {"kic": 2436378, "response": text, "sha256": sc.sha_bytes(text.encode("utf-8"))}
    ra, dec = sc.kic_position(res, pl)
    assert abs(ra - (19 + 20 / 60 + 34.02 / 3600) * 15) < 1e-9
    assert abs(dec - (37 + 44 / 60 + 28.92 / 3600)) < 1e-9
    neg = text.replace("+37 44 28.92", "-05 30 00.00")
    ra2, dec2 = sc.kic_position({**res, "response": neg, "sha256": sc.sha_bytes(neg.encode())}, pl)
    assert abs(dec2 + 5.5) < 1e-12
    for bad in ({**res, "sha256": "0" * 64}, {**res, "kic": 1}):
        try:
            sc.kic_position(bad, pl)
        except SystemExit:
            continue
        raise AssertionError("must fail closed")


def test_fetch_failures_consume_the_position():
    import urllib.error

    def http_error(url, timeout):
        raise urllib.error.HTTPError(url, 503, "unavailable", {}, None)

    def time_out(url, timeout):
        raise TimeoutError

    for opener, name in ((http_error, "HTTPError"), (time_out, "TimeoutError")):
        data, why, got = sc.fetch("https://example.invalid/x", opener)
        assert data is None and name in why and got == 0

    import http.client

    class Resp:
        """Delivers ``chunks`` one per read1() call, then ``end`` (b"" or an exception)."""

        def __init__(self, chunks, end=b"", length=None):
            self.chunks, self.end = list(chunks), end
            self.headers = {} if length is None else {"Content-Length": str(length)}

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read1(self, n):
            if self.chunks:
                return self.chunks.pop(0)
            if isinstance(self.end, BaseException):
                raise self.end
            return self.end

    def op(resp):
        return lambda url, timeout: resp

    assert sc.fetch("u", op(Resp([b"by", b"tes"], length=5))) == (b"bytes", None, 5)
    # every byte received before an error is counted (Codex r4-3, item 1)
    data, why, got = sc.fetch("u", op(Resp([b"abc"], http.client.IncompleteRead(b"de", 2))))
    assert data is None and "IncompleteRead" in why and got == 5
    data, why, got = sc.fetch("u", op(Resp([b"abcd"], TimeoutError())))
    assert data is None and "TimeoutError" in why and got == 4
    data, why, got = sc.fetch("u", op(Resp([b"abc"], length=7)))
    assert data is None and "Content-Length" in why and got == 3


def test_walk_goes_on_after_a_failed_transfer():
    classes = {1: "unusable", 2: "quiet", 3: "active"}
    out = sc.walk([1, 2, 3], [], lambda p, t: classes[t])
    assert [e["tic"] for e in out["screened"]] == [1, 2, 3]
    assert out["selected"] == {"quiet": [2], "active": [3]}


def test_load_protected_is_bound_to_the_manifest(tmp_path):
    import json

    files = {}
    for key, tics in (("d1", [1, 2]), ("kepler", [3])):
        p = tmp_path / f"{key}.json"
        p.write_text(json.dumps([{"tic": t} for t in tics]), encoding="utf-8")
        files[key] = {"path": str(p), "sha256": sc.sha_bytes(p.read_bytes()), "used": True}
    assert sc.load_protected({"census": files}) == {1, 2, 3}
    for broken in (
        {"census": {"d1": files["d1"]}},
        {"census": {**files, "d1": {**files["d1"], "sha256": "0" * 64}}},
        {"census": {**files, "kepler": {**files["kepler"], "path": str(tmp_path / "none")}}},
    ):
        try:
            sc.load_protected(broken)
        except ValueError:
            continue
        raise AssertionError("must fail closed")


def _row(tic=25155713, sector=14):
    name = f"tess2019198215352-s{sector:04d}-{tic:016d}-0150-s_lc.fits"
    prod = {"sector": sector, "file": name, "sha256": "a" * 64,
            "evidence": [{"source": "x", "revealed": True, "sha256": "a" * 64}]}  # fmt: skip
    return {"tic": tic, "product": prod, "eligible_products": [prod],
            "mask_covers_every_phase": False, "status": "listed"}  # fmt: skip


def test_pre_read_check():
    row = _row()
    assert sc.pre_read_check(row, 107, set()) is None
    assert "fail closed" in sc.pre_read_check(row, 107, None)
    assert "protected" in sc.pre_read_check(row, 107, {row["tic"]})
    assert "s_max" in sc.pre_read_check(_row(sector=108), 107, set())
    alias = _row()
    alias["tic"] = 1
    assert "alias" in sc.pre_read_check(alias, 107, set())
    hidden = _row()
    hidden["product"]["evidence"] = [{"source": "x", "revealed": False, "sha256": "a" * 64}]
    assert "evidence" in sc.pre_read_check(hidden, 107, set())
    other_sha = _row()
    other_sha["product"]["evidence"] = [{"source": "x", "revealed": True, "sha256": "b" * 64}]
    assert "evidence" in sc.pre_read_check(other_sha, 107, set())
    no_sha = _row()
    no_sha["product"]["evidence"] = [{"source": "x", "revealed": True}]
    assert "evidence" in sc.pre_read_check(no_sha, 107, set())
    other = _row()
    other["eligible_products"] = []
    assert "eligible" in sc.pre_read_check(other, 107, set())


def test_refused_records_carry_no_product():
    row = _row()
    rec = {"manifest_sha256": "a" * 64, "pool": "DEV-T", "tic": row["tic"], "class": "refused",
           "access": False}  # fmt: skip
    assert sc.record_matches(rec, "a" * 64, "DEV-T", row["tic"], row, "protected")
    assert not sc.record_matches(rec, "a" * 64, "DEV-T", row["tic"], row, None)
    prod = {**rec, "product": row["product"]}
    assert not sc.record_matches(prod, "a" * 64, "DEV-T", row["tic"], row, "protected")


def test_kic_pairs_match_the_census_rows():
    import json

    doc = json.loads((ROOT / sc.KIC).read_text(encoding="utf-8"))
    sc.check_kic_pairs(doc)
    bad = {**doc, "results": doc["results"][:8]}
    try:
        sc.check_kic_pairs(bad)
    except SystemExit:
        return
    raise AssertionError("must fail closed")


def test_mask_key_compares_the_toi_and_exact_values():
    a = [{"toi": "1.01", "period_days": 2.0, "epoch_btjd": 1.0, "half_width_days": 0.1}]
    b = [{**a[0], "toi": "1.02"}]
    c = [{**a[0], "epoch_btjd": 1.0 + 1e-12}]
    assert sc.mask_key(a) != sc.mask_key(b)
    assert sc.mask_key(a) != sc.mask_key(c)


def test_dev_t_masks_union_every_toi():
    pl = sc.pools_module()

    def row(toi, period, epoch, dur, src="a.csv", line=2):
        return {"TOI": toi, "Period (days)": period, "Epoch (BJD)": epoch,
                "Duration (hours)": dur, "source": src, "line": line}  # fmt: skip

    rows = [
        row("101.01", "2.0", "2459000.5", "2.4"),
        row("101.01", "2.0", "2459000.5", "2.4", "b.csv"),  # the same row in two snapshots
        row("101.01", "2.0001", "2459000.6", "2.4", "c.csv"),  # an updated ephemeris
        row("101.02", "5.0", "2459001.0", "3.0"),
        row("101.02", "", "2459001.0", "3.0", "b.csv"),  # incomplete, but 101.02 has a full row
    ]
    masks, skip, notes = sc.dev_t_masks(pl, rows)
    assert skip == ""
    assert len(masks) == 3 and {m["toi"] for m in masks} == {"101.01", "101.02"}
    first = next(m for m in masks if m["period_days"] == 2.0)
    assert len(first["sources"]) == 2 and abs(first["epoch_btjd"] - 2000.5) < 1e-9
    assert abs(first["half_width_days"] - 0.1) < 1e-12
    assert notes == [{"toi": "101.02", "source": "b.csv", "line": 2}]
    masks, skip, _ = sc.dev_t_masks(pl, rows + [row("101.03", "3.0", "", "2.0")])
    assert masks is None and "101.03" in skip
    assert sc.dev_t_masks(pl, [])[0] is None
