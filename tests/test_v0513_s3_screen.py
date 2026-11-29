"""The screening rules of step 3 (#224): the masks, the activity statistic, the hash-checked
records, the approval gate and the selection walk. Synthetic values only; no network.
Exploratory, method_status: not_validated."""

from __future__ import annotations

import importlib.util
import urllib.request
from pathlib import Path

import numpy as np
import pytest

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
    bound = lambda b: []  # noqa: E731
    proven = lambda rel, s: []  # noqa: E731
    got = sc.preflight(man, "m.json", "part-1", sha, refuse, bound, proven)
    assert got == "the approval record is not committed"
    # the loaded bytes' SHA-256 reaches the gate, with the new measurement's kind (BJ4)
    assert calls == [("screen2", "m.json", sha)]
    ok = lambda k, r, s: None  # noqa: E731
    assert sc.preflight(man, "m.json", "part-1", sha, ok, bound, proven) is None
    assert sc.preflight(man, "m.json", "part-99", sha, ok, bound, proven) == (
        "not a frozen part ID"
    )
    unbound = lambda b: ["S2 did not pass (s2_passes is not true)"]  # noqa: E731
    got = sc.preflight(man, "m.json", "part-1", sha, ok, unbound, proven)
    assert got == "the binding to the corrected F1: S2 did not pass (s2_passes is not true)"
    # the receipt is checked before the gate, from the loaded bytes' SHA-256 (BF3 round 1)
    seen = []

    def unproven(rel, s):
        seen.append((rel, s))
        return ["no metered order-proof-v2 run on this manifest reported this receipt"]

    got = sc.preflight(man, "m.json", "part-1", sha, refuse, bound, unproven)
    assert got.startswith("the order-proof receipt: no metered") and seen == [("m.json", sha)]
    # without an injected check, a manifest with no binding is refused
    assert "binding" in sc.preflight(man, "m.json", "part-1", sha, ok)
    (tmp_path / sc.CODE[2]).write_text("changed", encoding="utf-8")
    assert "differs" in sc.preflight(man, "m.json", "part-1", sha, ok, bound, proven)


def _receipt_fixture(tmp_path, man_rel="docs/m.json", man_sha="c" * 64):
    """A fake receipt, journal, run folder and git: nothing real is read."""
    import hashlib
    import json

    checks = {k: True for k in sc.RECEIPT_CHECKS}
    commit = "d" * 40
    r = {"schema": "refute-v0513-order-proof-2", "passed": True, "manifest": man_rel,
         "manifest_sha256": man_sha, "evidence_commit": commit, "evidence_files": [man_rel],
         "ci_run_id": 42, "checks": checks, "utc": "2026-01-01T00:05:00Z"}  # fmt: skip
    rel = sc.S2_RECEIPT.format(sha=man_sha)
    (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / rel).write_text(json.dumps(r), encoding="utf-8")
    out = (json.dumps({"passed": True, "checks": checks, "run": 42}) + "\n").encode()
    runs = tmp_path / "runs"
    (runs / "order-proof-v2__abcdefabcdef").mkdir(parents=True)
    (runs / "order-proof-v2__abcdefabcdef" / "stdout.txt").write_bytes(out)
    attempt = "abcdefabcdef" + "0" * 20
    entries = [
        {"event": "before", "unit": "order-proof-v2", "attempt_id": attempt,
         "argv": ["python", "order_proof_v2.py", man_rel], "head": "f" * 40,
         "utc": "2026-01-01T00:00:00Z"},
        {"event": "after", "unit": "order-proof-v2", "attempt_id": attempt, "exit_code": 0,
         "stdout_sha256": hashlib.sha256(out).hexdigest(), "utc": "2026-01-01T00:10:00Z"},
    ]  # fmt: skip
    manifest_bytes = b"manifest"

    def git(*a):
        d = _Done(0)
        d.stdout = b""
        if a[:3] == ("show", "-s", "--format=%P"):
            d.stdout = b"e" * 40 + b"\n"
        elif a[:3] == ("show", "-s", "--format=%B"):
            d.stdout = b"message\n\nCI: order-proof\n"
        elif a[:2] == ("show", "--format="):
            d.stdout = man_rel.encode() + b"\n"
        elif a[0] == "show":
            d.stdout = manifest_bytes
        elif a[0] == "log":  # the last commit that touched the manifest at the witness's HEAD
            d.stdout = commit.encode() + b"\n"
        return d

    return rel, hashlib.sha256(manifest_bytes).hexdigest(), entries, runs, git


def test_receipt_problems(tmp_path, monkeypatch):
    import json

    monkeypatch.setattr(sc, "ROOT", tmp_path)
    blob = lambda rel: sc.sha_file(rel)  # noqa: E731
    man_sha = _receipt_fixture(tmp_path / "probe")[1]  # the fake manifest blob's SHA-256
    rel, _, entries, runs, git = _receipt_fixture(tmp_path, man_sha=man_sha)
    assert sc.receipt_problems("docs/m.json", man_sha, entries, runs, blob, git) == []
    # not committed
    got = sc.receipt_problems("docs/m.json", man_sha, entries, runs, lambda r: None, git)
    assert got and "no recorded SHA-256" in got[0]
    # no metered run: the journal does not hold it
    got = sc.receipt_problems("docs/m.json", man_sha, entries[:1], runs, blob, git)
    assert got == ["no metered order-proof-v2 run on this manifest reported this receipt"]
    # a run on another manifest does not count
    other = [{**entries[0], "argv": ["python", "x", "docs/other.json"]}, entries[1]]
    assert sc.receipt_problems("docs/m.json", man_sha, other, runs, blob, git)
    # a witness launch outside the receipt's time, or whose HEAD does not descend from the
    # evidence commit, does not count (BG4 round 3, item 3)
    late = [{**entries[0], "utc": "2026-01-01T00:06:00Z"}, entries[1]]
    assert sc.receipt_problems("docs/m.json", man_sha, late, runs, blob, git) == [
        "no metered order-proof-v2 run on this manifest reported this receipt"
    ]

    def not_ancestor(*a):
        return _Done(1) if a[0] == "merge-base" and a[-1] == "f" * 40 else git(*a)

    assert sc.receipt_problems("docs/m.json", man_sha, entries, runs, blob, not_ancestor) == [
        "no metered order-proof-v2 run on this manifest reported this receipt"
    ]

    # at the witness's HEAD the manifest was another revision (BF3 round 2, item 6)
    def other_revision(*a):
        d = git(*a)
        if a[0] == "log":
            d.stdout = b"e" * 40 + b"\n"
        return d

    assert sc.receipt_problems("docs/m.json", man_sha, entries, runs, blob, other_revision) == [
        "no metered order-proof-v2 run on this manifest reported this receipt"
    ]

    # the evidence commit has two parents and no trailer
    def bad_git(*a):
        d = git(*a)
        if a[:3] == ("show", "-s", "--format=%P"):
            d.stdout = b"a b\n"
        if a[:3] == ("show", "-s", "--format=%B"):
            d.stdout = b"no trailer\n"
        return d

    got = sc.receipt_problems("docs/m.json", man_sha, entries, runs, blob, bad_git)
    assert "one parent" in got[0] and "trailer" in got[1]
    # a receipt that did not pass
    r = json.loads((tmp_path / rel).read_text(encoding="utf-8"))
    r["checks"]["ci_run_completed"] = False
    (tmp_path / rel).write_text(json.dumps(r), encoding="utf-8")
    got = sc.receipt_problems("docs/m.json", man_sha, entries, runs, blob, git)
    assert got == ["the order-proof receipt does not pass for this manifest"]


def _binding_fixture(tmp_path):
    """A fake binding: five records in a temporary root, all 'committed' (the fake blob reader
    returns the file's own SHA-256). No real record is read."""
    import hashlib
    import json

    def put(rel, obj):
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        data = obj if isinstance(obj, bytes) else (json.dumps(obj) + "\n").encode("utf-8")
        p.write_bytes(data)
        return hashlib.sha256(data).hexdigest()

    rev_rel = "docs/plans/rev4.md"
    rev_sha = put(rev_rel, b"revision 4\n")
    commit = "a" * 40
    s2 = {
        "binding": {"src_commit": commit, "revision_4": {"file": rev_rel, "sha256": rev_sha}},
        "binding_problems": [],
    }
    s2_sha = put(sc.S2_MANIFEST, s2)
    appr = {
        "kind": "synth2",
        "manifest": sc.S2_MANIFEST,
        "manifest_sha256": s2_sha,
        "unedited": True,
        "line_alone_on_a_line": True,
        "line": f"APPROVE-S3-SYNTH2 {s2_sha}",
    }
    cells = [{"cell": f"c{i}", "null_ok": True, "red_ok": True} for i in range(10)]
    res = {"manifest": sc.S2_MANIFEST, "manifest_sha256": s2_sha, "s2_passes": True,
           "cells": cells}  # fmt: skip
    rcpt_rel = sc.S2_RECEIPT.format(sha=s2_sha)
    rcpt = {"passed": True, "manifest": sc.S2_MANIFEST, "manifest_sha256": s2_sha}
    b = {
        "src_commit": commit,
        "s2_manifest": {"file": sc.S2_MANIFEST, "sha256": s2_sha},
        "s2_approval": {"file": sc.S2_APPROVAL, "sha256": put(sc.S2_APPROVAL, appr)},
        "s2_result": {"file": sc.S2_RESULT, "sha256": put(sc.S2_RESULT, res)},
        "s2_receipt": {"file": rcpt_rel, "sha256": put(rcpt_rel, rcpt)},
        "revision_4": {"file": rev_rel, "sha256": rev_sha},
    }
    return b, put


class _Done:
    def __init__(self, code):
        self.returncode = code


def test_binding_problems(tmp_path, monkeypatch):
    monkeypatch.setattr(sc, "ROOT", tmp_path)
    b, put = _binding_fixture(tmp_path)
    blob = lambda rel: sc.sha_file(rel)  # noqa: E731 - the tree as the committed blob
    calls = []

    def git(*args):
        calls.append(args)
        return _Done(0)

    assert sc.binding_problems(b, blob, git) == []
    assert ("diff", "--quiet", "a" * 40, "HEAD", "--", "src/") in calls

    # src/ differs from the bound commit
    def differs(*a):
        return _Done(1 if a[:2] == ("diff", "--quiet") and a[2] != "HEAD" else 0)

    assert sc.binding_problems(b, blob, differs) == ["src/ at HEAD differs from the bound commit"]
    # a committed blob that differs from the recorded SHA-256
    assert "committed blob differs" in sc.binding_problems(b, lambda rel: "0" * 64, git)[0]
    # the working tree edited after the record
    import json

    old = b["s2_result"]["sha256"]
    res = json.loads((tmp_path / sc.S2_RESULT).read_text(encoding="utf-8"))
    res["s2_passes"] = False
    put(sc.S2_RESULT, res)

    def committed(rel):
        return old if rel == sc.S2_RESULT else blob(rel)

    assert "working tree differs" in sc.binding_problems(b, committed, git)[0]
    # a result that did not pass, recorded as such
    b["s2_result"]["sha256"] = sc.sha_file(sc.S2_RESULT)
    assert "S2 did not pass (s2_passes is not true)" in sc.binding_problems(b, blob, git)
    assert sc.binding_problems({}, blob, git) == ["the binding is incomplete"]


def test_binding_problems_approval_and_commit(tmp_path, monkeypatch):
    monkeypatch.setattr(sc, "ROOT", tmp_path)
    b, put = _binding_fixture(tmp_path)
    blob = lambda rel: sc.sha_file(rel)  # noqa: E731
    git = lambda *a: _Done(0)  # noqa: E731
    import json

    appr = json.loads((tmp_path / sc.S2_APPROVAL).read_text(encoding="utf-8"))
    appr["unedited"] = False
    b["s2_approval"]["sha256"] = put(sc.S2_APPROVAL, appr)
    assert "the approval record does not approve manifest S2" in sc.binding_problems(b, blob, git)
    b2, _ = _binding_fixture(tmp_path / "x")
    monkeypatch.setattr(sc, "ROOT", tmp_path / "x")
    b2["src_commit"] = "b" * 40
    assert "the src/ commit is not manifest S2's" in sc.binding_problems(b2, blob, git)
    b2["src_commit"] = "a" * 40
    missing = lambda *a: _Done(1 if a[0] == "cat-file" else 0)  # noqa: E731
    assert sc.binding_problems(b2, blob, missing) == ["the src/ commit is not in the repository"]


def test_s2_run_cpu_s():
    after = {"event": "after", "unit": "s3-synth2-run", "exit_code": 0, "unit_cpu_s": 3600.0}
    assert sc.s2_run_cpu_s([{"event": "before", "unit": "s3-synth2-run"}, after]) == 3600.0
    import pytest

    with pytest.raises(SystemExit):
        sc.s2_run_cpu_s([after, after])
    with pytest.raises(SystemExit):
        sc.s2_run_cpu_s([{**after, "exit_code": 4}])


def _fake_specs_and_journal():
    names = sorted({u for p in sc.PHASES.values() for u in p})
    specs = {u: {"network": {"inbound_estimate_bytes": 1_000_000}} for u in names}
    specs["s3-screen-r5"] = {"network": {"inbound_estimate_bytes": 300_000_000}}
    entries = [{"event": "after", "unit": u, "cpu_s": 2.0} for u in names]
    entries += [{"event": "after", "unit": "gh2", "cpu_s": 9.0}]
    entries += [{"event": "after", "unit": "s3-synth2-run", "exit_code": 0, "unit_cpu_s": 3600.0}]
    return names, specs, entries


def test_projection_fits_and_refuses():
    probe = {"items": {"S-F1": {"mean_ms": 50.0}, "R-F1": {"mean_ms": 20.0},
                       "R-detrend": {"mean_ms": 100.0}}}  # fmt: skip
    names, specs, entries = _fake_specs_and_journal()
    ledger = {"charged": {"cpu_s": 20000.0, "download_bytes": 6_000_000_000}}
    p = sc.projection(ledger, entries, probe, 128, specs)  # 100 ms per S2 case: scale 2
    assert p["inputs"]["f1_scale_vs_cost_probe"] == 2.0
    assert p["cpu_s"]["panel F1"] == [round(8040 * 0.04, 1), round(8040 * 0.1 * 3, 1)]
    assert p["cpu_s"]["detrending"] == [804.0, 2412.0]
    assert p["inputs"]["routine_cpu_s_per_unit_high"]["gh2"] == 9.0  # the highest recent run
    n_units = sum(sum(c.values()) for c in sc.PHASES.values())
    # one byte past the bound per transfer at most (BJ3 round 2, item 2)
    assert p["download_bytes_high"] == (128 + 40) * 4_000_001 + n_units * 1_000_000
    assert p["largest_download_reserve"] == 300_000_000
    assert p["cpu_fits"] and p["download_fits"]
    assert p["cpu_reservation_fits"] and p["download_reservation_fits"]
    # amendment 9's reading: consumed + 1.1 x (high + reserves) <= 50,400; 1.1 x high <= 9 GB
    want = 20000.0 + 1.1 * (p["cpu_s_total"][1] + 9000)
    assert abs(p["cpu_s_needed_with_margin"] - want) < 0.5
    assert p["ceilings"] == {"cpu_s": 50400.0, "download_bytes": 9_000_000_000,
                             "margin_factor": 1.1, "amendment": "9"}  # fmt: skip
    full = {"charged": {"cpu_s": 40000.0, "download_bytes": 8_200_000_000}}
    q = sc.projection(full, entries, probe, 128, specs)
    assert not q["cpu_fits"] and not q["download_fits"] and not q["download_reservation_fits"]
    import pytest

    with pytest.raises(SystemExit):  # a routine unit with no recorded run
        sc.projection(ledger, entries[1:], probe, 128, specs)


def test_amendment9_adoption_gate(tmp_path, monkeypatch):
    """BH1 item 5 (BG4 round 1, item 4): the tools read amendment 9's adoption record. Fake
    files in a temporary root; the fake blob reader stands for the committed blobs."""
    import hashlib
    import json

    monkeypatch.setattr(sc, "ROOT", tmp_path)

    def put(rel, data: bytes) -> str:
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_bytes(data)
        return hashlib.sha256(data).hexdigest()

    amend_sha = put(sc.AMENDMENT_9, b"amendment 9\n")
    check = "docs/plans/v0.5.13-amendment-9/bh0-check.json"
    put(check, json.dumps({"ok": True}).encode())
    lines = (f"amendment: {sc.AMENDMENT_9}\namendment_sha256: {amend_sha}\n"
             "approval_comment: https://github.com/klucilla/refute/issues/218#issuecomment-1\n"
             f"check: {check}\n")  # fmt: skip
    put(sc.ADOPTION_9, ("# adopted\n\n```\n" + lines + "```\n").encode())
    blob = lambda rel: sc.sha_file(rel) if (tmp_path / rel).is_file() else None  # noqa: E731
    clean = lambda rel: True  # noqa: E731 - git's comparison, faked
    head = lambda rel: (tmp_path / rel).read_text(encoding="utf-8")  # noqa: E731
    assert sc.amendment9_problems(blob, clean, head) == []
    # the adoption record not committed as it is
    got = sc.amendment9_problems(blob, lambda rel: rel != sc.ADOPTION_9, head)
    assert got == ["amendment 9's adoption record is not committed as it is"]
    # the amendment's blob is not the adopted SHA-256
    assert sc.amendment9_problems(lambda rel: "0" * 64, clean, head) == [
        "amendment 9's SHA-256 is not its blob at HEAD"
    ]
    # the amendment edited in the working tree after its adoption
    assert sc.amendment9_problems(blob, lambda rel: rel != sc.AMENDMENT_9, head) == [
        "amendment 9 in the working tree differs from its adopted blob"
    ]
    # a check that did not pass
    put(check, json.dumps({"ok": False}).encode())
    assert sc.amendment9_problems(blob, clean, head) == [
        "amendment 9's stored adoption check is not ok"
    ]


def test_reused_records_need_a_metered_part_and_parts_need_their_launch(tmp_path):
    """BF3 round 3, items 4 and 5: the records earlier parts reported in their journaled stdout;
    a part refused unless it is the journal's last, open launch of s3-screen-r5."""
    import hashlib
    import json

    runs = tmp_path / "runs"
    aid = "abcdefabcdef" + "0" * 20
    unit = sc.SCREEN_UNIT_NAME  # s3-screen-r6, the new measurement's unit (BJ4)
    said = {"part": "part-1", "records": {"DEV-H-1": "a" * 64}}
    data = (json.dumps(said) + "\n").encode()
    (runs / f"{unit}__{aid[:12]}").mkdir(parents=True)
    (runs / f"{unit}__{aid[:12]}" / "stdout.txt").write_bytes(data)
    ok = {"event": "after", "unit": unit, "attempt_id": aid, "exit_code": 0,
          "stdout_sha256": hashlib.sha256(data).hexdigest()}  # fmt: skip
    assert sc.prior_part_records([ok], runs) == {"DEV-H-1": "a" * 64}
    assert sc.prior_part_records([{**ok, "exit_code": 4}], runs) == {}
    assert sc.prior_part_records([{**ok, "stdout_sha256": "0" * 64}], runs) == {}
    # BI2's unit (s3-screen-r5) is another measurement: its records are never reused
    old = {**ok, "unit": "s3-screen-r5"}
    assert sc.prior_part_records([old], runs) == {}
    out = runs / f"{unit}__ffffffffffff" / "out"
    assert sc.screen_launch_problems([ok], out, runs, "part-2") == [
        f"this part is not the journal's last, open launch of {unit}"
    ]
    p = tmp_path / "r.json"
    sha = sc.write_record(p, {"class": "quiet"})
    assert sc.record_sha(p) == sha
    p.write_text(p.read_text(encoding="utf-8").replace("quiet", "active"), encoding="utf-8")
    assert sc.record_sha(p) is None


def test_chain_code_is_bound_by_the_screening_manifest():
    """BH3/BH4: the screening manifest binds the rest of the chain's code; a changed or
    uncommitted file, or a manifest that does not bind the whole list, is refused."""
    rec = {rel: f"{i + 1:064x}" for i, rel in enumerate(sc.CHAIN_CODE)}
    blob = lambda rel: rec[rel]  # noqa: E731
    clean = lambda rel: True  # noqa: E731
    assert sc.chain_code_problems(rec, blob, clean) == []
    changed = {**rec, sc.CHAIN_CODE[0]: "0" * 64}
    assert sc.chain_code_problems(changed, blob, clean) == [
        f"{sc.CHAIN_CODE[0]} differs from the screening manifest's chain"
    ]
    dirty = lambda rel: rel != sc.CHAIN_CODE[1]  # noqa: E731
    assert len(sc.chain_code_problems(rec, blob, dirty)) == 1
    partial = dict(list(rec.items())[1:])
    assert sc.chain_code_problems(partial, blob, clean) == [
        "the screening manifest does not bind the chain's code"
    ]


def test_refute_and_the_adapter_come_from_src():
    assert sc.refute_origin_problems() == []


PROD = "tess2019357164649-s0020-0000000004165850-0165-s_lc.fits"
S3 = "https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s0020/0000/0000/0416/5850/"


def test_redirect_problem_closed_host_list():
    """BJ2: https only, the hosts BJ1's diagnostic showed, at most 5 redirects."""
    assert sc.ALLOWED_HOSTS == ("mast.stsci.edu", "stpubdata.s3.us-east-1.amazonaws.com")
    assert sc.redirect_problem(S3 + PROD, 0) is None
    assert sc.redirect_problem(sc.MAST + PROD, 4) is None
    assert sc.redirect_problem((S3 + PROD).replace("https", "http"), 0) == (
        "a redirect to a URL that is not https"
    )
    for url in (
        "https://evil.example.org/" + PROD,
        "https://stpubdata.s3.amazonaws.com.x.org/",
        "https://stpubdata.s3.us-east-1.amazonaws.com:8443/" + PROD,
    ):
        assert sc.redirect_problem(url, 0) == "a redirect to a host outside the closed list"
    assert sc.redirect_problem("https://u:p@stpubdata.s3.us-east-1.amazonaws.com/x", 0) == (
        "a redirect to a URL with credentials"
    )
    assert sc.redirect_problem(S3 + PROD, 5) == "more than 5 redirects"


class _FakeHTTPS(urllib.request.BaseHandler):
    """A fake server: urllib's opener calls https_open/http_open with each request, and gets a
    canned (status, headers, body) for its URL. Redirects are handled by the tool's own handler."""

    handler_order = 100

    def __init__(self, routes):
        self.routes = routes
        self.seen = []
        self.bodies = []

    def https_open(self, req):
        import email.message
        import io
        import urllib.response

        class Tracked(io.BytesIO):
            """A body that counts the bytes read from it."""

            read_bytes = 0

            def read(self, *a):
                out = super().read(*a)
                self.read_bytes += len(out)
                return out

            def read1(self, *a):
                out = super().read1(*a)
                self.read_bytes += len(out)
                return out

        self.seen.append(req.full_url)
        status, headers, body = self.routes[req.full_url]
        msg = email.message.Message()
        for k, v in headers.items():
            msg[k] = v
        fp = Tracked(body)
        self.bodies.append(fp)
        resp = urllib.response.addinfourl(fp, msg, req.full_url, status)
        resp.msg = "fake"
        return resp

    http_open = https_open


def _fetch_with(routes, url):
    chain: list = []
    server = _FakeHTTPS(routes)
    opener = urllib.request.build_opener(server, *sc.transfer_handlers(chain))
    data, why, got = sc.fetch(url, opener.open, chain)
    return data, why, got, chain, server


def test_fetch_follows_the_mast_redirect_and_records_the_chain():
    body = b"FITS" * 10
    first = sc.MAST + PROD
    routes = {first: (302, {"Location": S3 + PROD}, b""),
              S3 + PROD: (200, {"Content-Length": str(len(body))}, body)}  # fmt: skip
    data, why, got, chain, server = _fetch_with(routes, first)
    assert (data, why, got) == (body, None, len(body))
    assert chain == [{"host": "mast.stsci.edu", "status": 302},
                     {"host": "stpubdata.s3.us-east-1.amazonaws.com", "status": 200}]  # fmt: skip
    assert server.seen == [first, S3 + PROD]


def test_fetch_refuses_a_host_outside_the_list_http_and_too_many_redirects():
    first = sc.MAST + PROD
    outside = {first: (302, {"Location": "https://evil.example.org/" + PROD}, b"")}
    data, why, got, chain, server = _fetch_with(outside, first)
    assert data is None and "RedirectRefused" in why and got == 0
    assert chain[-1]["refused"] == "a redirect to a host outside the closed list"
    assert server.seen == [first]  # the outside host is never contacted
    to_http = {first: (302, {"Location": (S3 + PROD).replace("https", "http")}, b"")}
    data, why, *_ = _fetch_with(to_http, first)
    assert data is None and "RedirectRefused" in why
    # a loop between the two allowed hosts: refused at the sixth redirect
    loop = {first: (302, {"Location": S3 + PROD}, b""),
            S3 + PROD: (302, {"Location": first + "&n=1"}, b"")}  # fmt: skip
    for i in range(1, 6):
        loop[first + f"&n={i}"] = (302, {"Location": first + f"&n={i + 1}"}, b"")
    data, why, got, chain, server = _fetch_with(loop, first)
    assert data is None and chain[-1].get("refused") == "more than 5 redirects"
    assert len(server.seen) == 6


def test_fetch_records_terminal_errors_and_never_reads_redirect_bodies():
    """BJ3 round 1, items 2 and 3: a terminal error is in the chain; an intermediate redirect's
    body is closed unread, so no byte escapes the inbound count."""
    first = sc.MAST + PROD
    missing = {first: (302, {"Location": S3 + PROD}, b"r" * 500),
               S3 + PROD: (404, {}, b"not found")}  # fmt: skip
    data, why, got, chain, server = _fetch_with(missing, first)
    assert data is None and "HTTPError" in why
    assert chain == [{"host": "mast.stsci.edu", "status": 302},
                     {"host": "stpubdata.s3.us-east-1.amazonaws.com", "status": 404}]  # fmt: skip
    assert server.bodies[0].read_bytes == 0  # the redirect's 500 bytes were never read
    body = b"FITS" * 10
    ok = {first: (302, {"Location": S3 + PROD}, b"r" * 500), S3 + PROD: (200, {}, body)}
    data, why, got, chain, server = _fetch_with(ok, first)
    assert data == body and got == len(body) and server.bodies[0].read_bytes == 0


def test_obtain_product_bound_hash_and_cache(tmp_path):
    """BJ3 round 1, items 1 and 4: different bytes are refused before any cache write or parse;
    a cached file above the bound is not trusted, even with the right SHA-256."""
    import hashlib

    good = b"good bytes"
    prod = {"file": PROD, "sha256": hashlib.sha256(good).hexdigest()}

    def fetcher_with(payload):
        def f(url, chain=None):
            chain.append({"host": "stpubdata.s3.us-east-1.amazonaws.com", "status": 200})
            return payload, None, len(payload)

        return f

    data, why, got, chain, fetched = sc.obtain_product(prod, tmp_path, fetcher_with(b"other"))
    assert (data, why, got, fetched) == (None, "the file's SHA-256 differs (fail closed)", 5, True)
    assert chain and not (tmp_path / f"{prod['sha256']}.fits").exists()  # no cache write
    data, why, got, chain, fetched = sc.obtain_product(prod, tmp_path, fetcher_with(good))
    assert data == good and why is None and fetched
    # nothing is written by the read itself: the caller records the transfer, then stores
    assert not (tmp_path / f"{prod['sha256']}.fits").exists()
    sc.store_product(prod, tmp_path, data)
    with pytest.raises(ValueError):
        sc.store_product(prod, tmp_path, b"not the product")
    data, why, got, chain, fetched = sc.obtain_product(prod, tmp_path, fetcher_with(b"unused"))
    assert data == good and got == 0 and chain == [{"cache": True}] and not fetched
    big = b"x" * (sc.PRODUCT_BYTES_BOUND + 1)
    big_prod = {"file": PROD, "sha256": hashlib.sha256(big).hexdigest()}
    (tmp_path / f"{big_prod['sha256']}.fits").write_bytes(big)
    calls = []

    def refuse(url, chain=None):
        calls.append(url)
        return None, "transfer refused: above the declared bound", 0

    data, *_ = sc.obtain_product(big_prod, tmp_path, refuse)
    assert data is None and calls == [sc.MAST + PROD]  # the oversized cache was not trusted


def test_fetch_bounds_the_final_body_and_the_hash_fails_closed():
    first = sc.MAST + PROD
    # far more than the bound and no Content-Length: the old 64 KiB reads would have taken up to
    # 65,535 bytes past the bound; the reader stops one byte past it (BJ3 round 3, item 3)
    big = b"x" * (sc.PRODUCT_BYTES_BOUND + 70_000)
    routes = {first: (302, {"Location": S3 + PROD}, b""), S3 + PROD: (200, {}, big)}
    data, why, got, chain, _ = _fetch_with(routes, first)
    assert data is None and "above the declared bound" in why
    assert got == sc.PRODUCT_BYTES_BOUND + 1  # at most one byte past the bound is read
    declared = {first: (302, {"Location": S3 + PROD}, b""),
                S3 + PROD: (200, {"Content-Length": str(len(big))}, b"")}  # fmt: skip
    data, why, got, chain, _ = _fetch_with(declared, first)
    assert data is None and "Content-Length above the declared bound" in why and got == 0
    # the bytes arrive, but their SHA-256 is not the frozen one: the screening refuses them
    good = {first: (302, {"Location": S3 + PROD}, b""), S3 + PROD: (200, {}, b"other bytes")}
    data, why, *_ = _fetch_with(good, first)
    assert data == b"other bytes" and why is None
    assert sc.sha_bytes(data) != "0" * 64  # the frozen product SHA-256 differs: fail closed


def test_chain_approval_and_metered_outputs(monkeypatch):
    """BF3 round 2, item 4: the chain's own approval line in the screening approval's comment,
    and each handoff the output of a successful metered launch by launch_v9.py."""
    import hashlib
    import json

    body = "\n".join(sc.CHAIN_TERMS)
    recs = {"screen": {"comment_id": 7},
            "chain": {"comment_id": 7, "body": body,
                      "body_sha256": hashlib.sha256(body.encode()).hexdigest()}}  # fmt: skip
    monkeypatch.setattr(sc, "head_text", lambda rel: json.dumps(
        recs["chain" if rel.endswith("chain2.json") else "screen"]))  # fmt: skip
    ok = lambda kind, rel, sha: None  # noqa: E731
    assert sc.chain_approval_problems("m.json", "a" * 64, ok) == []
    refuse = lambda kind, rel, sha: "the approval record is not committed"  # noqa: E731
    assert sc.chain_approval_problems("m.json", "a" * 64, refuse) == [
        "the chain's approval: the approval record is not committed"
    ]
    # the comment must name every check and the stop rule (BF3 round 3, item 4)
    short = "APPROVE-S3-SCREEN\nAPPROVE-S3-CHAIN"
    recs["chain"] |= {"body": short, "body_sha256": hashlib.sha256(short.encode()).hexdigest()}
    assert "does not name" in sc.chain_approval_problems("m.json", "a" * 64, ok)[0]
    recs["chain"]["body_sha256"] = "0" * 64
    assert (
        "does not hold the comment's body"
        in (sc.chain_approval_problems("m.json", "a" * 64, ok)[0])
    )
    recs["chain"]["comment_id"] = 8
    assert (
        "not in the screening manifest's approval comment"
        in (sc.chain_approval_problems("m.json", "a" * 64, ok)[0])
    )
    before = {"event": "before", "attempt_id": "x", "unit": "u", "launcher": "launch_v9.py"}
    after = {"event": "after", "attempt_id": "x", "unit": "u", "exit_code": 0,
             "outputs_sha256": {"r.json": "b" * 64}}  # fmt: skip
    assert sc.metered_output_problems([before, after], "u", "r.json", "b" * 64) == []
    assert sc.metered_output_problems([before, after], "u", "r.json", "c" * 64)
    assert sc.metered_output_problems([before, {**after, "exit_code": 4}], "u", "r.json",
                                      "b" * 64)  # fmt: skip
    v8 = {**before, "launcher": "launch_v8.py"}
    assert sc.metered_output_problems([v8, after], "u", "r.json", "b" * 64)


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
    # the declared bound per product (BF3 round 1): a declared length above it reads nothing,
    # and reading stops once the received bytes pass it
    big = sc.PRODUCT_BYTES_BOUND + 1
    data, why, got = sc.fetch("u", op(Resp([b"x"], length=big)))
    assert data is None and "above the declared bound" in why and got == 0
    chunk = b"y" * (sc.PRODUCT_BYTES_BOUND // 2 + 1)
    data, why, got = sc.fetch("u", op(Resp([chunk, chunk, chunk])))
    assert data is None and "above the declared bound" in why and got == 2 * len(chunk)

    # a refused redirect is a transfer error
    def redirected(url, timeout):
        raise sc.RedirectRefused("redirect outside https://mast.stsci.edu")

    data, why, got = sc.fetch("u", redirected)
    assert data is None and "RedirectRefused" in why and got == 0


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
