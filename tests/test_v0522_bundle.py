"""v0.5.22 bundle: comparator, packager, log writer and checks (synthetic data only).

Nothing here reads a real author file or the network, and nothing runs Docker or gpg. The real
manifest and inventory are read only as text, to check their structure.
"""

from __future__ import annotations

import csv
import hashlib
import importlib
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import textwrap
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "calibration" / "v0.5.22"
COMPARE = BUNDLE / "compare"
PACKAGE = BUNDLE / "package"
STEPS = [
    "fetch bundle",
    "gate",
    "pull image",
    "fetch inputs",
    "install",
    "author commands",
    "seed diagnostic",
    "compare",
    "package",
    "upload",
]


def can_symlink(tmp_path: Path) -> bool:
    try:
        os.symlink(tmp_path / "target", tmp_path / "probe-link")
    except (OSError, NotImplementedError):
        return False
    (tmp_path / "probe-link").unlink()
    return True


NAMES = (
    "common",
    "c1",
    "c2",
    "c3",
    "c4",
    "attribution",
    "verdict",
    "run",
    "status",
    "scan",
    "pack",
    "bundle_check",
    "b3_check",
    "c4_patch",
    "host",
    "run_identity",
)


@pytest.fixture
def mods(monkeypatch):
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.setattr(sys, "dont_write_bytecode", True)  # the bundle must hold no bytecode
    for name in NAMES:
        monkeypatch.delitem(sys.modules, name, raising=False)
    monkeypatch.syspath_prepend(str(PACKAGE))
    monkeypatch.syspath_prepend(str(COMPARE))
    loaded = {name: importlib.import_module(name) for name in NAMES}
    yield loaded
    for name in NAMES:
        sys.modules.pop(name, None)


def write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))
    return path


# ------------------------------------------------------------------ C1


def test_c1_language_refuses_everything_outside_the_whitelist(mods):
    c1 = mods["c1"]
    for expr in (
        "__import__('os')",
        "J.__class__",
        "(lambda: 1)()",
        "[x for x in []]",
        "open('f')",
        "2 ** 11",
        "J('a.json')[k]",
        "len(x=1)",
    ):
        with pytest.raises(c1.EvalError):
            ctx = c1.Context(Path("."))
            c1.check_syntax(expr)
            c1.evaluate(expr, ctx)


def test_c1_evaluates_and_applies_predicates(mods, tmp_path):
    c1 = mods["c1"]
    write(
        tmp_path / "selection/out/s1_summary.json",
        json.dumps({"n": 2333, "r": 0.99567, "d": {"4": 3, "5": 1}, "lst": [{"k": 2}, {"k": 5}]}),
    )
    write(tmp_path / "candidates_final.csv", "sys,member,g\nA,1,10\nA,2,11\nB,1,9\n")
    ctx = c1.Context(tmp_path)
    assert c1.evaluate("J('s1_summary.json', 'n')", ctx) == 2333
    assert c1.evaluate("counts(J('s1_summary.json', 'd'))", ctx) == [3, 1, 0, 0]
    assert c1.evaluate("sum_key(J('s1_summary.json', 'lst'), 'k')", ctx) == 7
    assert c1.evaluate("distinct(ROWS(), 'sys')", ctx) == 2
    assert c1.evaluate("distinct_ge(ROWS(), 'sys', 'g', 10)", ctx) == 1
    assert c1.check_predicate(2333, "exact", "2333", 1)
    assert not c1.check_predicate(2333.0, "exact", "2333", 1)
    assert c1.check_predicate(0.99567, "round:1", "99.6", 100)
    assert c1.check_predicate(0.00994, "sig:1", "0.01", 1)
    assert c1.check_predicate(1234.0, "sig:2", "1200", 1)
    assert c1.check_predicate(0.2, "range:0.04:0.39", "null", 1)
    assert not c1.check_predicate(0.4, "range:0.04:0.39", "null", 1)
    assert c1.check_predicate([3, 1, 0, 0], "exact", "[3, 1, 0, 0]", 1)
    assert c1.round_to(0.125, 2) == c1.round_to(0.13, 2)  # half up on the decimal repr
    with pytest.raises(c1.EvalError):
        c1.evaluate("J('absent.json', 'n')", ctx)
    # an attempted file is recorded even when absent: the integrity check then counts it
    assert ctx.read == {
        "selection/out/s1_summary.json",
        "selection/out/absent.json",
        "candidates_final.csv",
    }


def test_c1_real_manifest_is_well_formed():
    rows = list(csv.DictReader(io.StringIO((BUNDLE / "c1_manifest.csv").read_text("utf-8"))))
    assert [r["id"] for r in rows] == [f"C1-{i:02d}" for i in range(1, 55)]
    assert all(r["printed_form"] and r["page"].isdigit() for r in rows)
    preds = {r["predicate"].split(":")[0] for r in rows}
    assert preds <= {"exact", "round", "sig", "range"}


def test_c1_real_manifest_expressions_stay_in_the_language(mods):
    c1 = mods["c1"]
    for r in csv.DictReader(io.StringIO((BUNDLE / "c1_manifest.csv").read_text("utf-8"))):
        c1.check_syntax(r["expr"])
        json.loads(r["printed_value"])


# ------------------------------------------------------------------ C2


def test_c2_comparison_tolerances(mods):
    c2 = mods["c2"]
    t = c2.Tally()
    c2.compare_csv([["a", "x"], ["1", "0.1234567"]], [["a", "x"], ["1", "0.12345670001"]], t)
    assert t.outside == 0 and t.compared == 3  # the row count and two cells
    t = c2.Tally()
    c2.compare_csv([["a"], ["2"]], [["a"], ["3"]], t)
    assert t.outside == 1 and t.first == [[1, 0, 0]]
    t = c2.Tally()
    c2.compare_json({"a": 1.0000001, "b": [1, 2]}, {"a": 1.0, "b": [1, 2]}, t, [])
    assert t.outside == 0
    t = c2.Tally()
    c2.compare_json({"a": 1, "c": 2}, {"a": 1, "b": 2}, t, [])
    assert t.outside >= 1
    t = c2.Tally()
    c2.compare_text("n = 5 at 0.30000001\n", "n = 5 at 0.3\n", t)
    assert t.outside == 0
    t = c2.Tally()
    c2.compare_text("n = 6\n", "n = 5\n", t)
    assert t.outside == 1


def test_c2_integers_are_exact_and_empty_files_agree(mods):
    c2, common = mods["c2"], mods["common"]
    # an integer token equals only an integer token of the same value
    assert not common.scalar_equal("5", "5.0") and not common.scalar_equal("5.0", "5")
    assert common.scalar_equal("5", "5") and common.scalar_equal("0.30000001", "0.3")
    for new, ref in (("n 5.0\n", "n 5\n"), ("n 5\n", "n 5.0\n")):
        t = c2.Tally()
        c2.compare_text(new, ref, t)
        assert t.outside == 1
    t = c2.Tally()
    c2.compare_csv([["k"], ["5"]], [["k"], ["5.0"]], t)
    assert t.outside == 1
    # JSON: an integer needs an integer, a float needs a float
    for new, ref in ((1.0, 1), (1, 1.0), (True, 1)):
        t = c2.Tally()
        c2.compare_json({"v": new}, {"v": ref}, t, [])
        assert t.outside == 1, (new, ref)
    # empty matches empty, with one counted unit, so the item has coverage and passes
    t = c2.Tally()
    c2.compare_text("", "", t)
    assert (t.compared, t.outside) == (1, 0)
    t = c2.Tally()
    c2.compare_csv([], [], t)
    assert (t.compared, t.outside) == (1, 0)
    t = c2.Tally()
    c2.compare_json({}, {}, t, [])
    assert (t.compared, t.outside) == (1, 0)
    t = c2.Tally()
    c2.compare_text("", "x\n", t)
    assert t.outside == 1


def _inventory(tmp_path, rows):
    p = tmp_path / "inv.csv"
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["path", "command", "writer", "parser"])
        w.writerows(rows)
    return p


def test_c2_counts_only_regenerated_files(mods, tmp_path):
    c2 = mods["c2"]
    ref, scr = tmp_path / "ref", tmp_path / "regen"
    for root in (ref, scr):
        write(root / "out/a.csv", "k,v\n1,2.5\n")
        write(root / "out/SUMS", "abc\n")
    write(ref / "out/b.json", "{}")
    write(ref / "out/c.txt", "x\n")
    write(scr / "out/x.txt", "y\n")  # regenerated, but the reference lacks it
    write(scr / "out/b.json", "{}")  # a copy exists, but the host recorded it absent at exit
    inv = _inventory(
        tmp_path,
        [
            ["out/a.csv", 0, "w", "csv"],
            ["out/SUMS", 0, "w", "text"],
            ["out/b.json", 0, "w", "json"],
            ["out/c.txt", 1, "w", "text"],
            ["out/x.txt", 0, "w", "text"],
        ],
    )
    vol = write(tmp_path / "vol.csv", "path,rule,reason\nout/SUMS,whole,hashes\n")
    regular = {"out/a.csv": "regular", "out/SUMS": "regular", "out/x.txt": "regular"}
    cmds = [
        {"index": 0, "skipped": False, "exit_code": 0, "outputs": regular},
        {"index": 1, "skipped": False, "exit_code": 2, "outputs": {"out/c.txt": "absent"}},
    ]
    items = {i["path"]: i for i in c2.run(inv, vol, cmds, scr, ref)["items"]}
    assert items["out/a.csv"]["status"] == "pass"
    assert items["out/SUMS"]["status"] == "pass" and items["out/SUMS"]["content"] == "excluded"
    assert items["out/b.json"]["status"] == "absent"
    assert items["out/c.txt"]["status"] == "absent_after_error"
    assert items["out/x.txt"]["status"] == "reference_missing"
    # a path that was a link or a special file when its command exited never counts
    cmds[0]["outputs"] = {**regular, "out/a.csv": "not_regular"}
    items = {i["path"]: i for i in c2.run(inv, vol, cmds, scr, ref)["items"]}
    assert items["out/a.csv"]["status"] == "absent"
    assert items["out/a.csv"]["error_class"] == "not_regular"


def test_c2_real_inventory_and_commands_agree():
    inv = list(csv.DictReader(io.StringIO((BUNDLE / "c2_inventory.csv").read_text("utf-8"))))
    cmds = json.loads((BUNDLE / "c2_commands.json").read_text("utf-8"))["commands"]
    assert len(inv) == 56 and len({r["path"] for r in inv}) == 56
    assert [c["index"] for c in cmds] == list(range(15))
    assert {int(r["command"]) for r in inv} <= {c["index"] for c in cmds}
    assert all(r["parser"] in ("csv", "json", "text") for r in inv)
    assert not any(r["path"].endswith((".png", ".pdf")) for r in inv)
    for c in cmds:
        if c["stdout"]:
            rel = (Path(c["cwd"]) / c["stdout"]).as_posix().removeprefix("./")
            assert rel in {r["path"] for r in inv}


# ------------------------------------------------------------------ C3


def _summaries(root, systems=244, by_bodies=None):
    write(root / "selection/out/s9_summary.json", json.dumps({"systems": systems, "members": 501}))
    bb = by_bodies or {"4": 209, "5": 33, "6": 1, "7": 1}
    write(root / "selection/out/s4_summary.json", json.dumps({"elbadry/dedup": {"by_bodies": bb}}))


def test_c3_units(mods, tmp_path):
    c3 = mods["c3"]
    reg = {c3.S9: "regular", c3.S4: "regular"}
    _summaries(tmp_path)
    assert all(u["status"] == "pass" for u in c3.run(tmp_path, 0, False, reg)["units"])
    _summaries(tmp_path, systems=243)
    st = {u["unit"]: u["status"] for u in c3.run(tmp_path, 0, False, reg)["units"]}
    assert st["systems"] == "fail" and st["members"] == "pass"
    _summaries(tmp_path, by_bodies={"4": 209, "5": 33, "6": 1, "7": 1, "8": 0})
    st = {u["unit"]: u["status"] for u in c3.run(tmp_path, 0, False, reg)["units"]}
    assert all(st[f"bodies_{k}"] == "fail" for k in "4567")
    (tmp_path / "selection/out/s9_summary.json").unlink()
    st = {u["unit"]: u["status"] for u in c3.run(tmp_path, 0, False, reg)["units"]}
    assert st["systems"] == "fail"  # absent after exit 0: a completed, failed unit
    st = {u["unit"]: u["status"] for u in c3.run(tmp_path, 1, False, reg)["units"]}
    assert st["systems"] == "absent_after_error"
    # only a summary recorded regular at the search command's exit is read
    _summaries(tmp_path)
    for state in ("absent", "not_regular", None):
        st = {u["unit"]: u for u in c3.run(tmp_path, 0, False, {**reg, c3.S9: state})["units"]}
        assert st["systems"]["status"] == "fail" and st["members"]["status"] == "fail"
        assert st["systems"]["error_class"] == (state or "absent")
        assert st["bodies_4"]["status"] == "pass"
    st = {u["unit"]: u for u in c3.run(tmp_path, 0, False, {**reg, c3.S4: "copy_failed"})["units"]}
    assert st["bodies_4"]["status"] == "not_run" and st["bodies_4"]["error_class"] == "copy_failed"
    assert all(u["status"] == "not_run" for u in c3.run(tmp_path, None, True)["units"])


# ------------------------------------------------------------------ attribution and verdicts


TB_AUTHOR = (
    "Traceback (most recent call last):\n"
    '  File "/work/selection/s3_select.py", line 40, in <module>\n'
    "    x = rows[0]\n"
    "IndexError: list index out of range\n"
)
TB_NUMPY = (
    "Traceback (most recent call last):\n"
    '  File "/work/selection/s3_select.py", line 40, in <module>\n'
    '  File "/env/lib/python3.12/site-packages/numpy/core/x.py", line 3, in f\n'
    "ValueError: bad\n"
)
TB_NET = (
    "Traceback (most recent call last):\n"
    '  File "/work/selection/gtap.py", line 33, in tap\n'
    "urllib.error.URLError: <urlopen error [Errno -3] Temporary failure>\n"
)


def test_attribution(mods, tmp_path):
    a = mods["attribution"]
    pinned = {"selection/s3_select.py", "selection/gtap.py"}
    assert a.classify_traceback(TB_AUTHOR, "/work", pinned) == {
        "attribution": "author",
        "exception": "IndexError",
    }
    assert a.classify_traceback(TB_NUMPY, "/work", pinned)["attribution"] == "unknown"
    assert a.classify_traceback(TB_NET, "/work", pinned) == {
        "attribution": "sandbox",
        "exception": "URLError",
    }
    assert (
        a.classify_traceback("bash: shasum: command not found\n", "/work", pinned)["attribution"]
        == "sandbox"
    )
    assert a.exception_token("my.secret.DataRowError") == "other"
    meta, scratch = tmp_path / "meta", tmp_path / "scratch"
    write(meta / "cmd_0.out", "== s3_select\nerror in s3_select, see out/log_s3_select.txt\n")
    write(meta / "cmd_0.err", "")
    # the scratch's log is never read: a later command could have changed it
    write(scratch / "selection/out/log_s3_select.txt", TB_NET)
    cmd = {
        "index": 0,
        "skipped": False,
        "exit_code": 1,
        "cwd": "selection",
        "label": "bash run_all.sh",
        "stdout_file": "cmd_0.out",
        "stderr_file": "cmd_0.err",
    }
    assert a.classify_command(cmd, meta, scratch, "/work", pinned)["attribution"] == "unknown"
    # the host's copy taken when the search exited is
    write(meta / "search_logs/selection/out/log_s3_select.txt", TB_AUTHOR)
    assert a.classify_command(cmd, meta, scratch, "/work", pinned)["attribution"] == "author"
    # a timeout or an unrecorded exit is Refute's side before any log is read
    for extra in ({"timed_out": True}, {"exit_code": -1}, {"exit_code": None}):
        out = a.classify_command({**cmd, **extra}, meta, scratch, "/work", pinned)
        assert out == {"attribution": "unknown", "exception": "none"}
    # a full disk is the sandbox's, even in a pinned file
    full = TB_AUTHOR.replace("IndexError: list index out of range", "OSError: [Errno 28] No space")
    assert a.classify_traceback(full, "/work", pinned)["attribution"] == "sandbox"


def test_verdict_precedence(mods):
    v = mods["verdict"]
    assert v.decide(["pass", "pass"], False, False, 2)["verdict"] == "REPRODUCED"
    assert v.decide(["pass", "fail"], False, False, 2)["verdict"] == "NOT_REPRODUCED"
    assert v.decide(["pass", "absent"], False, False, 2)["verdict"] == "NOT_REPRODUCED"
    assert v.decide(["pass", "not_run"], False, False, 2)["verdict"] == "INCONCLUSIVE"
    assert v.decide(["fail"], False, True, 1)["verdict"] == "INCONCLUSIVE"
    assert v.decide(["fail"], True, True, 1)["verdict"] == "NOT_REPRODUCIBLE"
    assert v.decide([], False, False, 0)["verdict"] == "INCONCLUSIVE"
    # the expected coverage is frozen: fewer units than expected is never a full coverage
    out = v.decide(["pass"], False, False, 54)
    assert (out["verdict"], out["expected"], out["completed"]) == ("INCONCLUSIVE", 54, 1)


def test_claim_verdicts_report_frozen_coverage_and_never_blame_the_install(mods):
    v = mods["verdict"]
    expected = {"C1": 54, "C2": 56, "C3": 6}
    out = v.claim_verdicts(None, None, None, {}, {}, {}, {"C1": "x"}, expected)
    assert {k: (o["verdict"], o["expected"], o["completed"]) for k, o in out.items()} == {
        "C1": ("INCONCLUSIVE", 54, 0),
        "C2": ("INCONCLUSIVE", 56, 0),
        "C3": ("INCONCLUSIVE", 6, 0),
    }
    c2 = {"items": [{"command": 0, "status": "not_run"}] * 56}
    c3 = {"units": [{"unit": f"u{i}", "status": "not_run"} for i in range(6)]}
    out = v.claim_verdicts(None, c2, c3, {}, {"status": "failed"}, {}, {}, expected)
    assert out["C2"]["verdict"] == out["C3"]["verdict"] == "INCONCLUSIVE"


# ------------------------------------------------------------------ C4


def test_c4_patch_changes_one_line(mods, tmp_path):
    p = mods["c4_patch"]
    text = "import numpy as np\n" * 20 + "rng = np.random.default_rng(20261204)\nx = 1\n"
    out = p.patch_text(text, 21, 20261204, 99)
    diff = [(a, b) for a, b in zip(text.split("\n"), out.split("\n"), strict=True) if a != b]
    assert diff == [("rng = np.random.default_rng(20261204)", "rng = np.random.default_rng(99)")]
    with pytest.raises(ValueError):
        p.patch_text(text, 20, 20261204, 99)
    with pytest.raises(ValueError):
        p.patch_text(text + "rng = np.random.default_rng(1)\n", 21, 20261204, 99)


def test_c4_seeds_and_bands(mods, tmp_path):
    c4 = mods["c4"]
    seeds = json.loads((BUNDLE / "c4_seeds.json").read_text("utf-8"))["seeds"]
    expect, i = [], 0
    while len(expect) < 20:
        v = int.from_bytes(hashlib.sha256(f"refute-v0.5.22-C4/{i}".encode()).digest()[:4], "big")
        i += 1
        if v not in (7188, 20261204) and v not in expect:
            expect.append(v)
    assert seeds == expect
    assert c4.poisson_quantile(3) == 8
    assert c4.prop_inside(99, 100, 990, 1000) and not c4.prop_inside(50, 100, 990, 1000)
    ref, root = tmp_path / "ref", tmp_path / "c4"
    s6 = {"plan": {"n": 1000, "found": 990}, "elbadry": {"n": 1000, "found": 980}}
    s7 = {"shifts": {"n": 2000, "ge1_within_tight": 0, "ge2_within_tight": 0}}
    write(ref / "selection/out/s6_summary.json", json.dumps(s6))
    write(ref / "selection/out/s7_summary.json", json.dumps(s7))
    base = {
        "files": {
            "selection/out/s6_summary.json": hashlib.sha256(json.dumps(s6).encode()).hexdigest(),
            "selection/out/s7_summary.json": hashlib.sha256(json.dumps(s7).encode()).hexdigest(),
        },
        "baseline": {
            "a": 0,
            "b": 0,
            "n7": 2000,
            "c_found": 990,
            "c_n": 1000,
            "d_found": 980,
            "d_n": 1000,
        },
    }
    bf = write(tmp_path / "base.json", json.dumps(base))
    sf = write(tmp_path / "seeds.json", json.dumps({"seeds": [5, 6]}))
    write(root / "5/selection/out/s6_summary.json", json.dumps(s6))
    write(root / "5/selection/out/s7_summary.json", json.dumps(s7))
    out = c4.run(sf, bf, ref, root)
    assert out["status"] == "reported"
    assert [s["status"] for s in out["seeds"]] == ["reported", "missing"]
    assert out["seeds_inside"] == {"a": 1, "b": 1, "c": 1, "d": 1}
    write(ref / "selection/out/s6_summary.json", "{}")
    assert c4.run(sf, bf, ref, root)["status"] == "not_run"


# ------------------------------------------------------------------ log writer and scan


def test_status_printer(mods):
    s = mods["status"]
    assert s.valid(["gate-done"]) and s.valid(["package-bytes", "16777216"]) is False
    assert s.valid(["encrypted-sha256", "a" * 64])
    for bad in (
        ["REPRODUCED"],
        ["commands-step-done", "5448465052078103040"],
        ["gate-done", "x"],
        ["gate-done", "1", "2"],
        [],
        ["gate-done", "0.5"],
    ):
        assert not s.valid(bad)
    assert all(not s.FORBIDDEN.search(w) for w in s.WORDS)
    # every evidence line of the synthetic cases is a line the writer accepts
    expected = json.loads((BUNDLE / "synthetic/expected.json").read_text("utf-8"))
    for lines in expected["evidence"].values():
        for line in lines:
            assert s.valid(line.split()), line


def _valid_results(folder: Path):
    files = {
        "c1.json": {
            "claim": "C1",
            "rows": [{"id": "C1-01", "predicate": "exact", "value": 2333, "status": "pass"}],
            "files_read": ["a/b.json"],
        },
        "c2.json": {
            "claim": "C2",
            "items": [
                {
                    "path": "a.csv",
                    "command": 0,
                    "skipped": False,
                    "exit_code": 0,
                    "regenerated": True,
                    "status": "pass",
                    "compared": 4,
                    "outside": 0,
                    "locations": [],
                }
            ],
        },
        "c3.json": {"claim": "C3", "units": [{"unit": "systems", "status": "pass", "value": 244}]},
        "c4.json": {"diagnostic": "C4", "status": "not_run", "seeds": []},
        "c5.json": {"diagnostic": "C5", "status": "not_assessed_artifact_missing"},
        "attribution.json": {"0": {"attribution": "none", "exception": "none"}},
        "integrity.json": {"C1": {"checked": 1, "total": 2, "pin_failures": 0, "unlisted": 1}},
        "verdicts.json": {
            "verdicts": {
                claim: {
                    "verdict": "REPRODUCED",
                    "expected": 1,
                    "completed": 1,
                    "failed": 0,
                    "integrity_checked": 1,
                    "integrity_total": 1,
                }
                for claim in ("C1", "C2", "C3")
            },
            "comparator_errors": {},
        },
        "provenance.json": {
            "case": "syn-valid-a",
            "run_id": 1,
            "run_attempt": 1,
            "refute_commit": "a" * 40,
            "author_commit": "b" * 40,
            "author_commit_ok": True,
            "image_digest": "sha256:" + "c" * 64,
            "lock_sha256": "d" * 64,
            "workflow_blob": "e" * 40,
            "key_fingerprint": "f" * 40,
            "gpg_version": "2.4.4",
            "wheels": ["0" * 64],
            "install": {"status": "installed", "wheels_verified": 1, "wheels_total": 1},
            "probes": {"author": 1, "comparator": 1},
            "preflight": {"bash": True, "nice": True, "shasum": True, "python": True},
            "containment": {
                "bundle_unchanged": True,
                "reference_unchanged": True,
                "results_clean": True,
                "containers_stopped": True,
            },
            "commands": [{"index": 0, "skipped": False, "exit_code": 0}],
            "c4_runs": 0,
            "c4_refused": False,
            "host_stop": "none",
            "reference_files": 3,
            "zenodo": {"files": 0, "md5_ok": 0, "sha256": []},
            "archive_v1": {"verified": False, "equal": 0, "differing": 0, "missing": 0},
            "bytes": {"author_tree": 10, "zenodo": 0, "wheels": 0, "image": 0},
            "disk_peak": 0,
        },
        "status.json": {"lines": [["gate-done"]]},
    }
    for name, data in files.items():
        write(folder / name, json.dumps(data))
    return files


def test_scan_accepts_the_closed_schema(mods, tmp_path):
    _valid_results(tmp_path)
    assert mods["scan"].scan_dir(tmp_path) == 10


@pytest.mark.parametrize(
    "mutate",
    [
        # an ID-free Gaia-like row riding in an extra field
        lambda f: f["c2.json"]["items"][0].update(
            row=[83.12345, -71.2345, 17.6675, 0.0213, -12.3, 45.6]
        ),
        # the same row as a list of floats where only four integers may stand
        lambda f: f["c1.json"]["rows"][0].update(value=[83.12345, -71.2345, 17.6675, 0.0213]),
        # a long integer that is not one of the four printed source ids
        lambda f: f["c3.json"]["units"][0].update(value=5448465052078103041),
        # free text
        lambda f: f["c1.json"]["rows"][0].update(error_class="ra 83.12345 dec -71.2345"),
        # a verdict outside the paper vocabulary
        lambda f: f["verdicts.json"]["verdicts"]["C1"].update(verdict="TRUE"),
        # a location list with a float hiding a value
        lambda f: f["c2.json"]["items"][0].update(locations=[[1, 2, 0.5]]),
        # a verdict map without every claim, or empty
        lambda f: f["verdicts.json"]["verdicts"].pop("C3"),
        lambda f: f["verdicts.json"].update(verdicts={}),
    ],
)
def test_scan_rejects_data_outside_the_schema(mods, tmp_path, mutate):
    files = _valid_results(tmp_path)
    mutate(files)
    for name, data in files.items():
        write(tmp_path / name, json.dumps(data))
    with pytest.raises(mods["scan"].ScanError):
        mods["scan"].scan_dir(tmp_path)


def test_scan_cli_codes_are_the_evidence_of_the_synthetic_cases(mods, tmp_path):
    scan = mods["scan"]
    expected = json.loads((BUNDLE / "synthetic/expected.json").read_text("utf-8"))
    assert (
        f"scan-refused {10 + scan.REASON_CODES.index('unknown_file')}"
        in (expected["evidence"]["syn-raw"])
    )
    assert (
        f"scan-refused {10 + scan.REASON_CODES.index('unknown_key')}"
        in (expected["evidence"]["syn-row"])
    )
    files = _valid_results(tmp_path)
    assert scan.main([str(tmp_path)]) == 0
    files["c2.json"]["items"][0]["row"] = [1.5]
    write(tmp_path / "c2.json", json.dumps(files["c2.json"]))
    assert scan.main([str(tmp_path)]) == 28
    assert len({10 + i for i in range(len(scan.REASON_CODES))}) == len(scan.REASON_CODES)


def test_scan_rejects_extra_and_large_files(mods, tmp_path):
    scan = mods["scan"]
    _valid_results(tmp_path)
    write(tmp_path / "rows.csv", "ra,dec\n83.1,-71.2\n")
    with pytest.raises(scan.ScanError):
        scan.scan_dir(tmp_path)
    (tmp_path / "rows.csv").unlink()
    write(tmp_path / "c5.json", " " * (scan.MAX_FILE + 1))
    with pytest.raises(scan.ScanError):
        scan.scan_dir(tmp_path)


# ------------------------------------------------------------------ package


def test_pack_is_deterministic_padded_and_committed(mods, tmp_path):
    pack = mods["pack"]
    _valid_results(tmp_path / "res")
    salt = bytes(range(32))
    c_a = pack.build(tmp_path / "res", _mk(tmp_path / "a"), salt=salt)
    c_b = pack.build(tmp_path / "res", _mk(tmp_path / "b"), salt=salt)
    ta, tb = (tmp_path / "a/package.tar").read_bytes(), (tmp_path / "b/package.tar").read_bytes()
    assert ta == tb and c_a == c_b and len(ta) == pack.PAD_BYTES
    assert pack.verify(tmp_path / "a/package.tar", c_a)
    with tarfile.open(tmp_path / "a/package.tar") as tar:
        assert tar.getnames() == ["inner.tar", "salt.hex"]
        inner = tarfile.open(fileobj=io.BytesIO(tar.extractfile("inner.tar").read()))
        assert inner.getnames() == sorted(inner.getnames())
        assert {m.mtime for m in inner.getmembers()} == {0}
    assert pack.main(["verify", str(tmp_path / "a/package.tar"), c_a]) == 0
    assert pack.main(["verify", str(tmp_path / "a/package.tar"), "0" * 64]) == 3
    c_c = pack.build(tmp_path / "res", _mk(tmp_path / "c"))
    assert c_c != c_a and len((tmp_path / "c/package.tar").read_bytes()) == pack.PAD_BYTES
    write(tmp_path / "big/c1.json", "x" * (pack.PAD_BYTES + 1))
    with pytest.raises(ValueError):
        pack.build(tmp_path / "big", _mk(tmp_path / "d"))


def _mk(p: Path) -> Path:
    p.mkdir(parents=True, exist_ok=True)
    return p


def test_primary_fingerprint(mods):
    colons = (
        "tru::1:1\npub:u:255:22:AAAA:1:::u:::cC:::::ed25519:::0:\nfpr:::::::::"
        + "AB" * 20
        + ":\nsub:u:255:18:BBBB:1::::::e:::::cv25519::\nfpr:::::::::"
        + "CD" * 20
        + ":\n"
    )
    assert mods["pack"].primary_fingerprint(colons) == "AB" * 20


# ------------------------------------------------------------------ gate on the bundle


def _bundle(tmp_path: Path, bc, skip: str = "") -> tuple[Path, str, Path]:
    code = tmp_path / "code"
    write(code / "src/refute/__init__.py", "x = 1\r\n")
    write(code / "pyproject.toml", "[project]\n")
    write(code / "uv.lock", "version = 1\n")
    b = code / "calibration/v0.5.22"
    for name in bc.FROZEN_TOP:
        write(b / name, f"{name}\r\n")
    write(b / "compare/run.py", "print()\n")
    atts = []
    for p in sorted(b.rglob("*")):
        rel = p.relative_to(b).as_posix()
        if p.is_file() and rel != skip:
            atts.append(
                {"path": rel, "role": "x", "sha256": bc.sha256_text_normalized(p.read_bytes())}
            )
    lock = {
        "attachments": atts,
        "code": {"algorithm": "refute-code-1", "sha256": bc.code_hash(code), "files": 3},
    }
    raw = json.dumps(lock).encode()
    (b / "claim.lock.json").write_bytes(raw)
    return b, hashlib.sha256(raw).hexdigest(), code


def test_bundle_check(mods, tmp_path):
    bc = mods["bundle_check"]
    b, lock, _code = _bundle(tmp_path, bc)
    assert bc.check(b, lock) is None  # the code root is the checkout that holds the bundle
    assert bc.check(b, "0" * 64) == "lock_hash"
    (b / "compare/run.py").write_text("print(1)\n")
    assert bc.check(b, lock) == "attachment_hash"
    (b / "compare/run.py").write_text("print()\n")
    write(b / "package/extra.py", "x = 1\n")
    assert bc.check(b, lock) == "unlocked_file"
    (b / "package/extra.py").unlink()
    assert bc.check(b, lock) is None
    write(b / "compare/__pycache__/run.cpython-312.pyc", "x")
    assert bc.check(b, lock) == "unlocked_file"
    (b / "compare/__pycache__/run.cpython-312.pyc").unlink()
    (b / "compare/__pycache__").rmdir()
    # the claim itself is an attachment: changed or missing, the gate refuses
    (b / "claim.yaml").write_text("id: other\n")
    assert bc.check(b, lock) == "attachment_hash"
    (b / "claim.yaml").unlink()
    assert bc.check(b, lock) == "attachment_absent"
    (b / "claim.lock.json").unlink()
    assert bc.check(b, lock) == "lock_absent"


def test_bundle_check_requires_the_claim_and_the_locked_code(mods, tmp_path):
    bc = mods["bundle_check"]
    b, lock, code = _bundle(tmp_path / "x", bc, skip="claim.yaml")
    assert bc.check(b, lock) == "missing_frozen"
    b, lock, code = _bundle(tmp_path / "y", bc)
    write(code / "src/refute/core.py", "y = 2\n")  # Refute's code changed after the lock
    assert bc.check(b, lock) == "code_hash"
    (code / "src/refute/core.py").unlink()
    write(code / "src/refute/__pycache__/x.cpython-312.pyc", "z")  # excluded, as in refute
    assert bc.check(b, lock) is None
    raw = json.loads((b / "claim.lock.json").read_bytes())
    raw["code"]["algorithm"] = "other"
    data = json.dumps(raw).encode()
    (b / "claim.lock.json").write_bytes(data)
    assert bc.check(b, hashlib.sha256(data).hexdigest()) == "lock_format"
    assert {"claim.yaml", "gen_claim.py", "replicate-pack.diff"} <= set(bc.FROZEN_TOP)
    assert bc.REASONS["attachment_hash"] == 26 and bc.REASONS["code_hash"] == 29


def test_bundle_check_code_hash_is_refutes(mods):
    """The stdlib copy of the code hash equals refute.core.codehash on this checkout."""
    from refute.core.codehash import compute_code_hash

    assert mods["bundle_check"].code_hash(ROOT) == compute_code_hash(ROOT).sha256


def test_real_bundle_frozen_files_exist(mods):
    later = {"lock-spec.md", "sealing-public.asc"}  # the frozen copy and the key: at the lock stop
    for name in mods["bundle_check"].FROZEN_TOP:
        assert name in later or (BUNDLE / name).is_file(), name


# ------------------------------------------------------------------ the check before (b3)


HEAD = "c" * 40
STAMP = "replicate\tstep\t2026-12-10T00:00:00.0000000Z "


def _runs(expected: dict, commit: str, blob: str) -> dict:
    runs = []
    ident = {
        "refute_commit": commit,
        "workflow_blob": blob,
        "head_sha": HEAD,
        "head_branch": "v0522-b2",
        "workflow_path": ".github/workflows/replicate.yml",
        "event": "workflow_dispatch",
        "summary_lines": [],
        "token_permissions": [],
    }
    setup = {"name": "Set up job", "conclusion": "success"}
    for case in expected["fail_closed"]:
        k = STEPS.index(expected["fail_step"][case])
        concl = ["success"] * k + ["failure"] + ["skipped"] * (len(STEPS) - k - 1)
        runs.append(
            {
                **ident,
                "case": case,
                "conclusion": "failure",
                "steps": [setup]
                + [{"name": n, "conclusion": c} for n, c in zip(STEPS, concl, strict=True)],
                "artifacts": [],
                "log_lines": [STAMP + "gate-done"]
                + [STAMP + e for e in expected["evidence"][case]],
            }
        )
    for case, verdicts in expected["valid"].items():
        runs.append(
            {
                **ident,
                "case": case,
                "conclusion": "success",
                "steps": [setup] + [{"name": n, "conclusion": "success"} for n in STEPS],
                "artifacts": [{"name": "sealed", "size_in_bytes": 16778000}],
                "verdicts": verdicts,
                "log_lines": [
                    STAMP + "gate-done",
                    STAMP + "scan-step-done",
                    STAMP + "upload-ready",
                ],
                "provenance": {
                    "probes": {"author": 1, "comparator": 1},
                    "preflight": {"bash": True, "nice": True, "shasum": True, "python": True},
                    "containment": {
                        "bundle_unchanged": True,
                        "reference_unchanged": True,
                        "results_clean": True,
                        "containers_stopped": True,
                    },
                    "host_stop": "none",
                },
            }
        )
    return {
        "refute_commit": commit,
        "workflow_blob": blob,
        "run_repo_head": HEAD,
        "dispatch_tag": "v0522-b2",
        "runs": runs,
    }


def test_b3_check(mods):
    b3 = mods["b3_check"]
    expected = json.loads((BUNDLE / "synthetic/expected.json").read_text("utf-8"))
    commit, blob = "a" * 40, "b" * 40
    assert b3.check(_runs(expected, commit, blob), expected, commit, blob) is None
    r = _runs(expected, commit, blob)
    r["runs"][-1]["artifacts"][0]["size_in_bytes"] += 1
    assert b3.check(r, expected, commit, blob) == "distinguishable"
    r = _runs(expected, commit, blob)
    r["runs"][0]["conclusion"] = "success"
    assert b3.check(r, expected, commit, blob).startswith("not_failed")
    r = _runs(expected, commit, blob)
    r["runs"][-1]["log_lines"].append("x NOT_REPRODUCED y")
    assert b3.check(r, expected, commit, blob).startswith("planted")
    r = _runs(expected, commit, blob)
    r["runs"][-1]["provenance"]["probes"]["author"] = 0
    assert b3.check(r, expected, commit, blob).startswith("probes")
    assert b3.check(_runs(expected, commit, blob), expected, commit, "c" * 40) == "pins"
    r = _runs(expected, commit, blob)
    steps = r["runs"][0]["steps"]  # syn-tamper fails at "gate"; make "install" fail instead
    steps[2]["conclusion"], steps[5]["conclusion"] = "success", "failure"
    assert b3.check(r, expected, commit, blob).startswith("fail_step")
    r = _runs(expected, commit, blob)
    r["runs"][-1]["token_permissions"] = ["Contents: read"]
    assert b3.check(r, expected, commit, blob).startswith("token")


@pytest.mark.parametrize(
    ("mutate", "reason"),
    [
        # a fail-closed case without its own evidence line (it failed for another reason)
        (lambda r: r["runs"][0]["log_lines"].pop(), "evidence"),
        # syn-print: the planted count must be in the real log
        (lambda r: _case(r, "syn-print")["log_lines"].pop(), "evidence"),
        # syn-raw: the fixture must have been in place before the scan refused
        (lambda r: _case(r, "syn-raw")["log_lines"].remove(STAMP + "taint-done"), "evidence"),
        # a scan that passed in a tainted case
        (
            lambda r: _case(r, "syn-row")["log_lines"].append(STAMP + "scan-step-done"),
            "scan_passed",
        ),
        # a fail-closed case that reached the upload
        (
            lambda r: _case(r, "syn-tamper")["log_lines"].append(STAMP + "upload-ready"),
            "upload_ready",
        ),
        # an empty log is no evidence
        (lambda r: _case(r, "syn-valid-a").update(log_lines=[]), "log"),
        # no summary collected
        (lambda r: _case(r, "syn-valid-b").pop("summary_lines"), "summary"),
        # a planted string in the summary
        (lambda r: _case(r, "syn-valid-b")["summary_lines"].append("REPRODUCED"), "planted"),
        # two missing sizes must not compare equal
        (
            lambda r: [_case(r, c)["artifacts"][0].pop("size_in_bytes") for c in r["valid"]],
            "artifact_size",
        ),
        # a step missing from the job
        (lambda r: _case(r, "syn-valid-a")["steps"].pop(), "step_names"),
        # a run from another commit of the run repository, or not dispatched
        (lambda r: _case(r, "syn-badkey").update(head_sha="d" * 40), "run_identity"),
        (lambda r: _case(r, "syn-badkey").update(event="push"), "run_identity"),
        (lambda r: r.update(run_repo_head="x"), "identity"),
        # dispatched on a branch, or on another tag, instead of the checked tag
        (lambda r: _case(r, "syn-raw").update(head_branch="main"), "run_identity"),
        (lambda r: r.update(dispatch_tag="v0522-other"), "identity"),
        # a valid package whose comparator container was not seen stopped
        (
            lambda r: _case(r, "syn-valid-a")["provenance"]["containment"].update(
                containers_stopped=False
            ),
            "containment",
        ),
        # a valid package whose host stopped starting the author's code early
        (lambda r: _case(r, "syn-valid-b")["provenance"].update(host_stop="disk"), "host_stop"),
        # a valid case without the scan's pass
        (lambda r: _case(r, "syn-valid-a")["log_lines"].pop(1), "evidence"),
    ],
)
def test_b3_check_requires_the_evidence(mods, mutate, reason):
    b3 = mods["b3_check"]
    expected = json.loads((BUNDLE / "synthetic/expected.json").read_text("utf-8"))
    commit, blob = "a" * 40, "b" * 40
    r = _runs(expected, commit, blob)
    r["valid"] = list(expected["valid"])
    mutate(r)
    r.pop("valid")
    assert b3.check(r, expected, commit, blob).split(":")[0] == reason


def test_bundle_text_has_no_control_bytes_and_the_gate_code_compiles():
    for p in sorted(BUNDLE.rglob("*")):
        if p.is_file() and p.suffix in {".py", ".yml", ".json", ".csv", ".yaml", ".txt", ".diff"}:
            data = p.read_bytes()
            assert not [x for x in data if x < 32 and x not in (9, 10)], p
    text = (BUNDLE / "workflow/replicate.yml").read_text("utf-8")
    m = re.search(r"<<'PY' \|\| gate_fail \$\?\n(.*?)\n\s*PY\n", text, flags=re.S)
    assert m is not None
    compile(textwrap.dedent(m.group(1)), "gate", "exec")


def _case(r: dict, case: str) -> dict:
    return next(x for x in r["runs"] if x["case"] == case)


def test_expected_steps_and_evidence_match_the_workflow(mods):
    expected = json.loads((BUNDLE / "synthetic/expected.json").read_text("utf-8"))
    text = (BUNDLE / "workflow/replicate.yml").read_text("utf-8")
    assert re.findall(r"^      - name: (.+)$", text, flags=re.M) == expected["steps"] == STEPS
    assert set(expected["evidence"]) == set(expected["fail_closed"])
    bc, scan = mods["bundle_check"], mods["scan"]
    codes = {
        "syn-tamper": bc.REASONS["attachment_hash"],
        "syn-nolock": 11,
        "syn-badlock": 12,
        "syn-badkey": 33,
    }
    for case, code in codes.items():
        assert expected["evidence"][case] == [f"gate-refused {code}"]
    for snippet in ("sys.exit(11)", "sys.exit(12)", "gate_fail 33", "gate_fail $?"):
        assert snippet in text
    assert expected["evidence"]["syn-print"] == [f"planted-refused {2 * len(expected['planted'])}"]
    assert expected["evidence"]["syn-raw"][0] == expected["evidence"]["syn-row"][0] == "taint-done"
    assert scan.REASON_CODES  # the scan codes are pinned in the scan CLI test
    data = b"name: x\r\n"
    assert mods["b3_check"].git_blob_id(data) == hashlib.sha1(b"blob 8\0name: x\n").hexdigest()


# ------------------------------------------------------------------ end to end, synthetic


def _simulate(mods, tmp_path: Path, variant: str, after_comparator=None) -> dict:
    """The host's steps without Docker: the synthetic search is run with this interpreter (our
    own stdlib script); the probe step's outcome is written as the host would record it.
    ``after_comparator(results)`` may change the comparator's output before the host goes on."""
    host = mods["host"]
    bundle = tmp_path / "bundle"
    shutil.copytree(BUNDLE, bundle, ignore=shutil.ignore_patterns("__pycache__"))
    pins = json.loads((bundle / "pins.json").read_text("utf-8"))
    pins["public_key_fingerprint"] = "F" * 40
    (bundle / "pins.json").write_text(json.dumps(pins), encoding="utf-8")
    cfg = bundle / "synthetic" / variant
    work = tmp_path / "w"
    src = cfg / "tree"
    ref, scr, meta = work / "reference", work / "scratch", work / "meta"
    shutil.copytree(src, ref)
    shutil.copytree(src, scr)
    meta.mkdir(parents=True)
    host.save(work, "reference.json", {r: host.sha256_file(ref / r) for r in host.tree_files(ref)})
    host.save(
        work,
        "fetch.json",
        {
            "author_commit": "0" * 40,
            "author_commit_ok": True,
            "fetched": True,
            "reference_files": 12,
            "zenodo": {"files": 0, "md5_ok": 0, "sha256": []},
            "archive_v1": {"verified": False, "equal": 0, "differing": 0, "missing": 0},
        },
    )
    host.save(
        work,
        "install.json",
        {
            "status": "installed",
            "wheels_verified": 13,
            "wheels_total": 13,
            "wheels": ["0" * 64] * 13,
        },
    )
    inv = list(csv.DictReader(io.StringIO((cfg / "c2_inventory.csv").read_text("utf-8"))))
    for r in inv:
        (scr / r["path"]).unlink()
    with open(scr / "selection/out/log_s9.txt", "wb") as log:
        code0 = subprocess.run(
            [sys.executable, "-I", "s9.py"],
            cwd=scr / "selection",
            stdout=log,
            stderr=subprocess.STDOUT,
        ).returncode
    if variant == "valid-a":
        write(scr / "check/probe_out.txt", (ref / "check/probe_out.txt").read_text("utf-8"))
        code1, err = 0, ""
    else:
        write(scr / "check/probe_out.txt", "attempts 5 blocked 5\n")
        code1 = 1
        err = (
            'Traceback (most recent call last):\n  File "/work/check/probe.py", line 21, '
            "in <module>\nValueError: synthetic failure of an author step\n"
        )
    write(meta / "cmd_0.out", "done\n")
    write(meta / "cmd_0.err", "")
    write(meta / "cmd_1.err", err)
    # the host's copy of each path of E, taken when its own command exited
    regen = work / "regen"
    regen.mkdir()
    outputs = {0: {}, 1: {}}
    for r in inv:
        outputs[int(r["command"])][r["path"]] = host.snapshot(scr, r["path"], regen)
    commands = [
        {
            "index": 0,
            "skipped": False,
            "exit_code": code0,
            "cwd": "selection",
            "label": "bash run_all.sh",
            "stdout_file": "cmd_0.out",
            "stderr_file": "cmd_0.err",
            "outputs": outputs[0],
        },
        {
            "index": 1,
            "skipped": False,
            "exit_code": code1,
            "cwd": "check",
            "label": "python probe.py",
            "stderr_file": "cmd_1.err",
            "outputs": outputs[1],
        },
    ]
    host.save(
        work,
        "run.json",
        {
            "probes": {"author": 1},
            "commands": commands,
            "preflight": {"bash": True, "nice": True, "shasum": True, "python": True},
        },
    )
    host.save(
        work,
        "host.json",
        {
            "commands": commands,
            "author_commit_ok": True,
            "install": {"status": "installed", "wheels_verified": 13, "wheels_total": 13},
        },
    )
    (work / "c4").mkdir()
    results = work / "results"
    results.mkdir()
    # the comparator as host.py runs it: a separate interpreter with -I -B, from a foreign folder
    code = subprocess.run(
        [
            sys.executable,
            "-I",
            "-B",
            str(bundle / "compare" / "run.py"),
            "--config",
            str(cfg),
            "--reference",
            str(ref),
            "--scratch",
            str(scr),
            "--regen",
            str(regen),
            "--meta",
            str(meta),
            "--c4",
            str(work / "c4"),
            "--results",
            str(results),
            "--scratch-root",
            "/work",
        ],
        cwd=tmp_path,
    ).returncode
    assert code == 0
    if after_comparator is not None:
        after_comparator(results)
    host.complete_results(results, host.expected_units(cfg))
    host.save(
        work,
        "compare.json",
        {
            "containment": {
                "bundle_unchanged": True,
                "reference_unchanged": True,
                "results_clean": True,
                "containers_stopped": True,
            },
            "comparator_probe": 1,
        },
    )
    write(work / "status.lines", "gate-done\nimage-pulled\n")
    host.finish(
        f"syn-{variant}", bundle, work, pins["image"], "d" * 64, "a" * 40, "e" * 40, "2.4.4"
    )
    if after_comparator is not None:
        return {}
    assert mods["scan"].scan_dir(results) == 10
    assert not list(bundle.rglob("__pycache__"))  # -B: no bytecode written into the bundle
    verdicts = json.loads((results / "verdicts.json").read_text("utf-8"))["verdicts"]
    return {k: v["verdict"] for k, v in verdicts.items()}


@pytest.mark.parametrize("variant", ["valid-a", "valid-b"])
def test_synthetic_cases_end_to_end(mods, tmp_path, variant):
    expected = json.loads((BUNDLE / "synthetic/expected.json").read_text("utf-8"))
    assert _simulate(mods, tmp_path, variant) == expected["valid"][f"syn-{variant}"]


@pytest.mark.parametrize("case", ["syn-raw", "syn-row"])
def test_tainted_results_are_refused_by_the_scan(mods, tmp_path, case):
    _simulate(mods, tmp_path, "valid-a")
    assert mods["host"].taint(case, tmp_path / "w") == 0
    with pytest.raises(mods["scan"].ScanError):
        mods["scan"].scan_dir(tmp_path / "w" / "results")
    # the code the workflow logs is the one the check before (b3) expects
    expected = json.loads((BUNDLE / "synthetic/expected.json").read_text("utf-8"))
    code = mods["scan"].main([str(tmp_path / "w" / "results")])
    assert f"scan-refused {code}" in expected["evidence"][case]


def test_partial_output_affects_only_its_claims(mods, tmp_path):
    host = mods["host"]
    _simulate(mods, tmp_path, "valid-a")
    results = tmp_path / "w" / "results"
    for name in ("provenance.json", "status.json"):
        (results / name).unlink()
    (results / "c3.json").unlink()  # missing: replaced by a stub, only C3 is affected
    write(results / "stray.csv", "ra,dec\n1,2\n")  # never deleted: the scan must see it
    host.complete_results(results, {"C1": 4, "C2": 5, "C3": 6})
    doc = json.loads((results / "verdicts.json").read_text("utf-8"))
    assert doc["verdicts"]["C3"]["verdict"] == "INCONCLUSIVE"
    assert doc["verdicts"]["C3"]["expected"] == 6
    assert doc["verdicts"]["C1"]["verdict"] == doc["verdicts"]["C2"]["verdict"] == "REPRODUCED"
    assert doc["comparator_errors"]["partial"] == "c3.json"
    assert (results / "stray.csv").is_file()
    # a missing C4 file changes no verdict
    (results / "c4.json").unlink()
    host.complete_results(results, {"C1": 4, "C2": 5, "C3": 6})
    doc = json.loads((results / "verdicts.json").read_text("utf-8"))
    assert doc["verdicts"]["C1"]["verdict"] == "REPRODUCED"
    # no verdicts at all: every claim is INCONCLUSIVE with its frozen coverage
    (results / "verdicts.json").unlink()
    host.complete_results(results, {"C1": 4, "C2": 5, "C3": 6})
    doc = json.loads((results / "verdicts.json").read_text("utf-8"))
    assert {k: (v["verdict"], v["expected"]) for k, v in doc["verdicts"].items()} == {
        "C1": ("INCONCLUSIVE", 4),
        "C2": ("INCONCLUSIVE", 5),
        "C3": ("INCONCLUSIVE", 6),
    }


def test_a_present_invalid_result_is_never_replaced(mods, tmp_path):
    host, scan = mods["host"], mods["scan"]
    _simulate(mods, tmp_path, "valid-a")
    results = tmp_path / "w" / "results"
    (results / "c3.json").write_text("{not json", encoding="utf-8")
    (results / "c4.json").unlink()
    before = (results / "verdicts.json").read_bytes()
    host.complete_results(results, {"C1": 4, "C2": 5, "C3": 6})
    # the invalid file stays for the final scan; the missing one is stubbed
    assert (results / "c3.json").read_text("utf-8") == "{not json"
    assert (results / "c4.json").is_file()
    assert (results / "verdicts.json").read_bytes() != before
    with pytest.raises(scan.ScanError):
        scan.scan_dir(results)
    # a verdicts file that breaks its schema is left as written, and nothing is merged into it
    (results / "c4.json").unlink()
    write(results / "verdicts.json", json.dumps({"verdicts": {}, "comparator_errors": {}}))
    host.complete_results(results, {"C1": 4, "C2": 5, "C3": 6})
    assert json.loads((results / "verdicts.json").read_text("utf-8"))["verdicts"] == {}
    with pytest.raises(scan.ScanError):
        scan.scan_dir(results)


def test_a_tainted_comparator_result_is_refused_through_the_full_path(mods, tmp_path):
    """An ID-free Gaia-like row written by the comparator itself (not injected after the
    package step): the host keeps the file, and the final scan refuses the results."""

    def taint(results):
        c2 = json.loads((results / "c2.json").read_text("utf-8"))
        c2["items"][0]["row"] = mods["host"].GAIA_LIKE_ROW
        write(results / "c2.json", json.dumps(c2))

    _simulate(mods, tmp_path, "valid-a", after_comparator=taint)
    results = tmp_path / "w" / "results"
    assert "row" in json.loads((results / "c2.json").read_text("utf-8"))["items"][0]
    scan = mods["scan"]
    assert scan.main([str(results)]) == 10 + scan.REASON_CODES.index("unknown_key")


# ------------------------------------------------------------------ containers and commands


class _Proc:
    def __init__(self, code=0, out=""):
        self.returncode, self.stdout = code, out


def test_docker_waits_until_the_container_is_seen_stopped(mods, monkeypatch):
    host = mods["host"]
    calls = []
    # the runner is Linux; on a Windows test machine there is no uid to pass to --user
    monkeypatch.setattr(host.os, "getuid", lambda: 1001, raising=False)
    monkeypatch.setattr(host.os, "getgid", lambda: 1001, raising=False)

    def fake_run(cmd, **kw):
        calls.append(cmd[:2])
        raise subprocess.TimeoutExpired(cmd, 1)

    monkeypatch.setattr(host.subprocess, "run", fake_run)
    states = {"inspect": "true|2026-12-10T00:00:00Z|0"}

    def quiet(args, timeout):
        calls.append(["docker", args[0]])
        if args[0] == "inspect":
            return _Proc(0, states["inspect"])
        return _Proc(0, "")

    monkeypatch.setattr(host, "_docker_quiet", quiet)
    ran = host.docker("img", [], ["x"], "/")
    # killed and waited for, but still running: not stopped, never removed
    assert ran.code == -1 and ran.started and not ran.stopped
    assert ["docker", "kill"] in calls and ["docker", "wait"] in calls
    assert ["docker", "rm"] not in calls
    calls.clear()
    states["inspect"] = "false|2026-12-10T00:00:00Z|137"
    ran = host.docker("img", [], ["x"], "/")
    assert (ran.code, ran.started, ran.stopped) == (-1, True, True)
    assert ["docker", "rm"] in calls
    # a container that was created but never started
    monkeypatch.setattr(host.subprocess, "run", lambda cmd, **kw: _Proc(125))
    states["inspect"] = "false|0001-01-01T00:00:00Z|128"
    ran = host.docker("img", [], ["x"], "/")
    assert (ran.code, ran.started, ran.stopped) == (125, False, True)
    # a container killed for memory: recorded, so the attribution never reads its log
    monkeypatch.setattr(host.subprocess, "run", lambda cmd, **kw: _Proc(137))
    states["inspect"] = "false|2026-12-10T00:00:00Z|137|true"
    ran = host.docker("img", [], ["x"], "/")
    assert ran.oom and ran.code == 137 and ran.stopped

    # inspect fails and the listing cannot tell: unsafe answer, not stopped
    def unknown(args, timeout):
        return None

    monkeypatch.setattr(host, "_docker_quiet", unknown)
    assert not host.docker("img", [], ["x"], "/").stopped


def _run_setup(tmp_path):
    work = tmp_path / "w"
    (work / "scratch" / "out").mkdir(parents=True)
    (work / "meta").mkdir()
    (work / "regen").mkdir()
    return work


def test_run_one_records_refute_side_failures(mods, tmp_path, monkeypatch):
    host = mods["host"]
    c = {"index": 0, "cwd": ".", "argv": ["{py}", "x.py"], "stdout": "out/log.txt"}
    paths = ["out/a.txt", "out/log.txt", "out/stale"]
    # a path of E that cannot be deleted before the command (a directory where a file is due):
    # the command never runs against the stale state
    work = _run_setup(tmp_path / "0")
    (work / "scratch" / "out" / "stale").mkdir()

    def never(*a, **k):
        raise AssertionError("the command ran")

    monkeypatch.setattr(host, "docker", never)
    rec = {"outputs": {}, "skipped": False}
    host.run_one(c, 0, paths, rec, work, "img")
    assert rec["skipped"] and rec["cleanup_failed"]
    assert set(rec["outputs"].values()) == {"cleanup_failed"}
    paths = ["out/a.txt", "out/log.txt"]
    work = _run_setup(tmp_path / "1")

    def ok(*a, stdout=None, **k):
        stdout.write(b"printed\n")
        write(work / "scratch" / "out" / "a.txt", "a\n")
        return host.Ran(0, True, True)

    monkeypatch.setattr(host, "docker", ok)
    rec = {"outputs": {}, "skipped": False}
    host.run_one(c, 0, paths, rec, work, "img")
    assert rec["outputs"] == {"out/a.txt": "regular", "out/log.txt": "regular"}
    assert not rec.get("cleanup_failed")
    assert (work / "regen" / "out" / "log.txt").read_text() == "printed\n"
    # a container that never started: nothing is counted, its stdout is not installed
    work = _run_setup(tmp_path / "2")
    monkeypatch.setattr(host, "docker", lambda *a, **k: host.Ran(125, False, True))
    rec = {"outputs": {}, "skipped": False}
    host.run_one(c, 0, paths, rec, work, "img")
    assert rec["skipped"] and rec["not_started"]
    assert set(rec["outputs"].values()) == {"not_started"}
    assert not (work / "scratch" / "out" / "log.txt").exists()
    # a container not seen stopped: the run halts, the scratch is not touched again
    work = _run_setup(tmp_path / "3")
    monkeypatch.setattr(host, "docker", lambda *a, **k: host.Ran(-1, True, False))
    rec = {"outputs": {}, "skipped": False}
    host.run_one(c, 0, paths, rec, work, "img")
    assert host.halted(work) and set(rec["outputs"].values()) == {"halted"}
    assert not any((work / "regen").iterdir())


def test_snapshot_publishes_whole_copies_only(mods, tmp_path, monkeypatch):
    host = mods["host"]
    root, dest = tmp_path / "s", tmp_path / "d"
    write(root / "out/a.txt", "a\n")
    assert host.snapshot(root, "out/a.txt", dest) == "regular"
    assert (dest / "out/a.txt").read_text() == "a\n"

    def broken(src, out, *a):
        out.write(b"par")
        raise OSError("disk")

    real_open = host.os.open

    def refuse(path, *a, **k):
        if str(path).endswith("c.txt"):
            raise PermissionError("denied")
        return real_open(path, *a, **k)

    write(root / "out/c.txt", "c\n")
    monkeypatch.setattr(host.os, "open", refuse)
    assert host.snapshot(root, "out/c.txt", dest) == "copy_failed"  # seen regular: the host's
    monkeypatch.setattr(host.os, "open", real_open)
    monkeypatch.setattr(host.shutil, "copyfileobj", broken)
    write(root / "out/b.txt", "b\n")
    assert host.snapshot(root, "out/b.txt", dest) == "copy_failed"
    assert sorted(p.name for p in (dest / "out").iterdir()) == ["a.txt"]  # no partial file


def test_search_logs_are_captured_when_the_search_exits(mods, tmp_path, monkeypatch):
    host = mods["host"]
    work = tmp_path / "w"
    (work / "scratch" / "selection" / "out").mkdir(parents=True)
    (work / "meta").mkdir()
    (work / "regen").mkdir()
    c = {"index": 0, "cwd": "selection", "argv": ["bash", "run_all.sh"]}

    def search(*a, **k):
        write(work / "scratch/selection/out/log_s3_select.txt", "tb\n")
        write(work / "scratch/selection/out/other.txt", "x\n")
        return host.Ran(1, True, True)

    monkeypatch.setattr(host, "docker", search)
    rec = {"outputs": {}, "skipped": False}
    host.run_one(c, 0, [], rec, work, "img")
    logs = work / "meta" / "search_logs" / "selection" / "out"
    assert [p.name for p in logs.iterdir()] == ["log_s3_select.txt"]
    assert rec["exit_code"] == 1 and rec["timed_out"] is False
    monkeypatch.setattr(host, "docker", lambda *a, **k: host.Ran(-1, True, True, True))
    rec = {"outputs": {}, "skipped": False}
    host.run_one({**c, "cwd": "."}, 1, [], rec, work, "img")
    assert rec["timed_out"] is True and rec["exit_code"] == -1


def test_install_reads_nothing_after_a_container_not_seen_stopped(mods, tmp_path, monkeypatch):
    host = mods["host"]
    work = tmp_path / "w"
    write(work / "wh" / "planted.whl", "x")
    monkeypatch.setattr(host, "image_bytes", lambda image: 1)
    monkeypatch.setattr(host, "docker", lambda *a, **k: host.Ran(-1, True, False))

    def never(*a):
        raise AssertionError("the wheelhouse was read")

    monkeypatch.setattr(host, "sha256_file", never)
    host.install("syn-valid-a", BUNDLE, work, "img")
    rec = json.loads((work / "meta" / "install.json").read_text("utf-8"))
    assert host.halted(work)
    assert rec["status"] == "failed" and rec["wheels"] == [] and rec["wheel_bytes"] == 0


def test_finish_never_overwrites_a_result(mods, tmp_path):
    host = mods["host"]
    args = ("0" * 64, "a" * 40, "b" * 40, "2.4.4")
    work = tmp_path / "w"
    (work / "results").mkdir(parents=True)
    assert host.finish("syn-valid-a", BUNDLE, work, "img", *args) == 0
    assert (work / "results" / "provenance.json").is_file()
    work2 = tmp_path / "w2"
    write(work2 / "results" / "provenance.json", "{}")
    assert host.finish("syn-valid-a", BUNDLE, work2, "img", *args) == 3
    assert (work2 / "results" / "provenance.json").read_text() == "{}"


def test_complete_results_never_opens_a_special_file(mods, tmp_path):
    host = mods["host"]
    if not hasattr(os, "mkfifo"):
        pytest.skip("no FIFO on this system; the Linux CI jobs run this")
    results = tmp_path / "results"
    results.mkdir()
    os.mkfifo(results / "verdicts.json")
    host.complete_results(results, {"C1": 54, "C2": 56, "C3": 6})  # returns, never blocks
    assert stat.S_ISFIFO(os.lstat(results / "verdicts.json").st_mode)
    assert not (results / "c1.json").exists()


def test_taint_reads_the_host_copy_only(mods, tmp_path):
    host = mods["host"]
    work = tmp_path / "w"
    (work / "results").mkdir(parents=True)
    write(work / "regen" / "check" / "probe_out.txt", "attempts 5\n")
    write(work / "scratch" / "check" / "probe_out.txt", "changed later\n")
    assert host.taint("syn-raw", work) == 0
    assert (work / "results" / "probe_out.txt").read_text() == "attempts 5\n"
    work2 = tmp_path / "w2"
    (work2 / "results").mkdir(parents=True)
    host.halt(work2, "command_1")
    assert host.taint("syn-raw", work2) == 2
    assert not any((work2 / "results").iterdir())


def test_c3_missing_count_key_follows_the_exit_rule(mods, tmp_path):
    c3 = mods["c3"]
    reg = {c3.S9: "regular", c3.S4: "regular"}
    _summaries(tmp_path, by_bodies={"4": 209, "6": 1, "7": 1})
    after_error = {u["unit"]: u for u in c3.run(tmp_path, 1, False, reg)["units"]}
    assert after_error["bodies_5"]["status"] == "absent_after_error"
    after_ok = {u["unit"]: u for u in c3.run(tmp_path, 0, False, reg)["units"]}
    assert after_ok["bodies_5"]["status"] == "fail"
    assert after_ok["bodies_5"]["error_class"] == "missing_key"
    assert after_ok["bodies_4"]["status"] == "pass"


def test_attribution_never_reads_the_log_of_an_oom_kill(mods, tmp_path):
    a = mods["attribution"]
    write(tmp_path / "cmd_1.err", TB_AUTHOR)
    cmd = {"index": 1, "skipped": False, "exit_code": 137, "oom": True, "stderr_file": "cmd_1.err"}
    pinned = {"selection/s3_select.py"}
    out = a.classify_command(cmd, tmp_path, tmp_path, "/work", pinned)
    assert out == {"attribution": "unknown", "exception": "none"}


def test_c4_respects_the_disk_stop(mods, tmp_path, monkeypatch):
    host = mods["host"]

    def never(*a, **k):
        raise AssertionError("an author container started")

    monkeypatch.setattr(host, "docker", never)
    search = {"index": 0, "skipped": False, "exit_code": 0}
    for name, growth, stop in (("a", 0, "disk"), ("b", 11 * 1024**3, "none")):
        work = tmp_path / name
        (work / "scratch" / "selection").mkdir(parents=True)
        host.save(work, "run.json", {"commands": [search], "host_stop": stop})
        monkeypatch.setattr(host, "disk_growth", lambda w, g=growth: g)
        host.c4("real", BUNDLE, work, "img")  # the real config has the 20 seeds
        rec = json.loads((work / "meta" / "c4.json").read_text("utf-8"))
        assert rec == {"c4_runs": 0, "c4_refused": False, "stop": "disk"}
        assert not any((work / "c4").iterdir())
    assert host.host_stop({"host_stop": "none"}, {"stop": "disk"}) == "disk"
    assert host.host_stop({"host_stop": "cleanup"}, {"stop": "none"}) == "cleanup"
    assert host.host_stop({}, {}) == "none"


def test_c4_never_starts_after_a_cleanup_stop(mods, tmp_path, monkeypatch):
    # lock-spec round 5, finding 1: a cleanup stop of the main loop also stops C4
    host = mods["host"]

    def never(*a, **k):
        raise AssertionError("an author container started")

    monkeypatch.setattr(host, "docker", never)
    monkeypatch.setattr(host, "disk_growth", lambda w: 0)
    work = tmp_path / "w"
    (work / "scratch" / "selection").mkdir(parents=True)
    search = {"index": 0, "skipped": False, "exit_code": 0}
    host.save(work, "run.json", {"commands": [search], "host_stop": "cleanup"})
    host.c4("real", BUNDLE, work, "img")
    rec = json.loads((work / "meta" / "c4.json").read_text("utf-8"))
    assert rec == {"c4_runs": 0, "c4_refused": False, "stop": "cleanup"}
    assert not any((work / "c4").iterdir())
    assert host.host_stop({"host_stop": "cleanup"}, rec) == "cleanup"


def test_oom_or_timeout_with_exit_zero_is_never_a_success(mods, tmp_path, monkeypatch):
    # lock-spec round 5, finding 2: timeout, OOM and an invalid exit are checked before exit 0,
    # in the attribution and before C4
    a, host = mods["attribution"], mods["host"]
    for flags in ({"oom": True}, {"timed_out": True}):
        cmd = {"index": 0, "skipped": False, "exit_code": 0, **flags}
        out = a.classify_command(cmd, tmp_path, tmp_path, "/work", set())
        assert out == {"attribution": "unknown", "exception": "none"}
    for code in (True, "0", 0.0):
        cmd = {"index": 0, "skipped": False, "exit_code": code}
        out = a.classify_command(cmd, tmp_path, tmp_path, "/work", set())
        assert out == {"attribution": "unknown", "exception": "none"}

    def never(*a, **k):
        raise AssertionError("an author container started")

    monkeypatch.setattr(host, "docker", never)
    monkeypatch.setattr(host, "disk_growth", lambda w: 0)
    for name, flags in (("o", {"oom": True}), ("t", {"timed_out": True}), ("b", {})):
        work = tmp_path / name
        (work / "scratch" / "selection").mkdir(parents=True)
        code = True if name == "b" else 0
        search = {"index": 0, "skipped": False, "exit_code": code, **flags}
        host.save(work, "run.json", {"commands": [search], "host_stop": "none"})
        host.c4("real", BUNDLE, work, "img")
        rec = json.loads((work / "meta" / "c4.json").read_text("utf-8"))
        assert rec == {"c4_runs": 0, "c4_refused": False, "stop": "none"}
        assert not any((work / "c4").iterdir())


def test_taint_row_replaces_the_result_safely(mods, tmp_path):
    host = mods["host"]
    work = tmp_path / "w"
    write(work / "results" / "c2.json", json.dumps({"claim": "C2", "items": [{"path": "x"}]}))
    assert host.taint("syn-row", work) == 0
    doc = json.loads((work / "results" / "c2.json").read_text("utf-8"))
    assert doc["items"][0]["row"] == host.GAIA_LIKE_ROW
    assert sorted(p.name for p in (work / "results").iterdir()) == ["c2.json"]
    if hasattr(os, "mkfifo"):
        work2 = tmp_path / "w2"
        (work2 / "results").mkdir(parents=True)
        os.mkfifo(work2 / "results" / "c2.json")
        try:
            host.taint("syn-row", work2)  # refused, never blocks
        except Exception as exc:  # noqa: BLE001 - the host's own scan module raises it
            assert type(exc).__name__ == "ScanError"
        else:
            raise AssertionError("a FIFO was read")


def test_host_failures_are_never_evaluated_units(mods, tmp_path):
    c2, c3 = mods["c2"], mods["c3"]
    inv = _inventory(tmp_path, [("out/a.json", 0, "s.py", "json")])
    (tmp_path / "vol.csv").write_text("path,rule\n", encoding="utf-8")
    write(tmp_path / "ref/out/a.json", "{}")
    for state in ("cleanup_failed", "not_started", "halted", "copy_failed"):
        cmds = [{"index": 0, "skipped": False, "exit_code": 0, "outputs": {"out/a.json": state}}]
        item = c2.run(inv, tmp_path / "vol.csv", cmds, tmp_path / "regen", tmp_path / "ref")
        assert item["items"][0]["status"] == "not_run"
        assert item["items"][0]["error_class"] == state
    out = c3.run(tmp_path / "regen", 0, False, {c3.S9: "cleanup_failed"})
    by = {u["unit"]: u["status"] for u in out["units"]}
    assert by["systems"] == by["members"] == "not_run"
    assert by["bodies_4"] == "fail"  # S4 absent after exit 0: a completed failed unit


def test_fetch_never_runs_another_tree(mods, tmp_path):
    host = mods["host"]
    bundle = tmp_path / "bundle"
    shutil.copytree(BUNDLE, bundle, ignore=shutil.ignore_patterns("__pycache__"))
    tree = bundle / "synthetic" / "valid-a" / "tree"
    victim = next(p for p in sorted(tree.rglob("*.py")))
    victim.write_bytes(victim.read_bytes() + b"#\n")
    work = tmp_path / "w"
    host.fetch("syn-valid-a", bundle, work)
    rec = json.loads((work / "meta" / "fetch.json").read_text("utf-8"))
    assert rec["fetched"] is False and rec["author_commit_ok"] is False
    assert not (work / "scratch").exists()


def test_c3_inputs_come_from_the_tree_not_from_the_sums(mods, tmp_path):
    run = mods["run"]
    ref = tmp_path / "ref"
    write(ref / "selection/raw/a.csv", "1\n")
    write(ref / "selection/raw/omitted.csv", "2\n")
    write(ref / "selection/s1.py", "x = 1\n")
    write(ref / "selection/run_all.sh", "true\n")
    write(ref / "selection/out/s9_summary.json", "{}")
    write(ref / "README.md", "r\n")
    sums = {
        "selection/raw/a.csv": hashlib.sha256(b"1\n").hexdigest(),
        "selection/s1.py": hashlib.sha256(b"x = 1\n").hexdigest(),
        "selection/run_all.sh": hashlib.sha256(b"true\n").hexdigest(),
    }
    files = run.c3_inputs(ref)
    assert files == [
        "selection/raw/a.csv",
        "selection/raw/omitted.csv",
        "selection/run_all.sh",
        "selection/s1.py",
    ]
    got = run.integrity_of(files, ref, sums)
    assert got == {"checked": 3, "total": 4, "pin_failures": 0, "unlisted": 1}


def test_c4_patch_base_is_the_pinned_script(mods, tmp_path):
    p = mods["c4_patch"]
    pinned, sel = tmp_path / "pinned", tmp_path / "sel"
    for name, (line_no, seed) in p.TARGETS.items():
        body = "import numpy as np\n" * (line_no - 1) + f"rng = np.random.default_rng({seed})\n"
        write(pinned / name, body)
        # the author's copy was changed by the run: it is replaced, never patched in place
        write(sel / name, body + "print('changed by the run')\n")
    p.apply(sel, 99, pinned)
    for name, (_line_no, seed) in p.TARGETS.items():
        want = (pinned / name).read_text().replace(f"default_rng({seed})", "default_rng(99)")
        assert (sel / name).read_text() == want
    assert p.main([str(sel), "7188", str(pinned)]) == 3  # a pinned seed is refused


def test_c4_reports_not_run_when_no_seed_ran(mods, tmp_path):
    c4 = mods["c4"]
    frozen = json.loads((BUNDLE / "c4_baselines.json").read_text("utf-8"))
    # the pinned summaries are not available here: an empty file list stands for them
    write(tmp_path / "b.json", json.dumps({**frozen, "files": {}}))
    out = c4.run(BUNDLE / "c4_seeds.json", tmp_path / "b.json", tmp_path / "ref", tmp_path / "c4")
    assert out == {"diagnostic": "C4", "status": "not_run", "seeds": []}


# ------------------------------------------------------------------ the scratch boundary


def test_host_paths_refuse_links_and_special_files(mods, tmp_path):
    host, common = mods["host"], mods["common"]
    if not can_symlink(tmp_path):
        pytest.skip("symbolic links are not available to this user")
    scr, regen, outside = tmp_path / "scr", tmp_path / "regen", tmp_path / "outside"
    write(outside / "secret.txt", "host file\n")
    write(scr / "out/a.txt", "a\n")
    os.symlink(outside, scr / "linkdir")
    os.symlink(outside / "secret.txt", scr / "out/b.txt")
    # the deletion before a command never follows a link to its target
    with pytest.raises(host.UnsafePathError):
        host.remove_leaf(scr, "linkdir/secret.txt")
    host.remove_leaf(scr, "out/b.txt")  # the link itself is removed, its target stays
    assert (outside / "secret.txt").is_file() and not os.path.lexists(scr / "out/b.txt")
    # a captured standard output is never written through a link
    src = write(tmp_path / "meta/cmd_0.out", "printed\n")
    with pytest.raises(host.UnsafePathError):
        host.install_file(scr, "linkdir/secret.txt", src)
    assert (outside / "secret.txt").read_text() == "host file\n"
    host.install_file(scr, "out/new/p.txt", src)
    assert (scr / "out/new/p.txt").read_text() == "printed\n"
    os.symlink(outside / "secret.txt", scr / "out/c.txt")
    host.install_file(scr, "out/c.txt", src)  # replaces the link, never writes its target
    assert (outside / "secret.txt").read_text() == "host file\n"
    assert not (scr / "out/c.txt").is_symlink()
    # the copy at a command's exit records a link as not regular and copies nothing
    os.symlink(outside / "secret.txt", scr / "out/d.txt")
    assert host.snapshot(scr, "out/d.txt", regen) == "not_regular"
    assert host.snapshot(scr, "linkdir/secret.txt", regen) == "not_regular"
    assert host.snapshot(scr, "out/absent.txt", regen) == "absent"
    assert host.snapshot(scr, "out/a.txt", regen) == "regular"
    assert sorted(p.name for p in regen.rglob("*") if p.is_file()) == ["a.txt"]
    # a tree with a link is never copied for C4, nor taken as the pinned tree
    assert not host.regular_tree(scr) and host.regular_tree(scr / "out/new")
    # the comparator's reader of author-written trees refuses links too
    with pytest.raises(common.InputError):
        common.under(scr, "linkdir/secret.txt")
    with pytest.raises(common.InputError):
        common.read_bytes(scr / "out/d.txt")
    assert common.under(scr, "out/a.txt").read_text() == "a\n"
    with pytest.raises(common.InputError):
        common.under(scr, "../outside/secret.txt")


def test_c4_patch_refuses_a_link(mods, tmp_path):
    if not can_symlink(tmp_path):
        pytest.skip("symbolic links are not available to this user")
    p = mods["c4_patch"]
    if not getattr(os, "O_NOFOLLOW", 0):
        pytest.skip("O_NOFOLLOW is a POSIX flag; the runner is Linux")
    target = write(tmp_path / "outside.py", "x\n")
    sel, pinned = tmp_path / "sel", tmp_path / "pinned"
    sel.mkdir()
    for name, (line_no, seed) in p.TARGETS.items():
        write(pinned / name, "#\n" * (line_no - 1) + f"rng = np.random.default_rng({seed})\n")
        os.symlink(target, sel / name)
    with pytest.raises(OSError):
        p.apply(sel, 99, pinned)
    assert target.read_text() == "x\n"
    assert all((sel / name).is_symlink() for name in p.TARGETS)


# ------------------------------------------------------------------ the run repository's identity


def _git(*args, cwd):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)


def test_run_identity(mods, tmp_path):
    ri = mods["run_identity"]
    wf = BUNDLE / "workflow/replicate.yml"
    repo = tmp_path / "run"
    (repo / ".github/workflows").mkdir(parents=True)
    (repo / ".github/workflows/replicate.yml").write_bytes(wf.read_bytes().replace(b"\r\n", b"\n"))
    _git("init", "-q", cwd=repo)
    _git("-c", "core.autocrlf=false", "add", "-A", cwd=repo)
    env = ("-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false")
    _git(*env, "commit", "-q", "-m", "w", cwd=repo)
    head = _git("rev-parse", "HEAD", cwd=repo).stdout.strip()
    assert ri.check(repo, head, wf)[0] is None
    write(repo / "README.md", "x\n")
    _git("add", "-A", cwd=repo)
    _git(*env, "commit", "-q", "-m", "r", cwd=repo)
    head2 = _git("rev-parse", "HEAD", cwd=repo).stdout.strip()
    assert ri.check(repo, head2, wf)[0] == "tree"
    (repo / "README.md").unlink()
    write(repo / ".github/workflows/replicate.yml", "name: other\n")
    _git("add", "-A", cwd=repo)
    _git(*env, "commit", "-q", "-m", "o", cwd=repo)
    head3 = _git("rev-parse", "HEAD", cwd=repo).stdout.strip()
    assert ri.check(repo, head3, wf)[0] == "blob"
    # the dispatch tag must point at the checked commit, under the two locked rulesets
    locked = [
        {
            **json.loads((BUNDLE / "workflow" / n).read_text("utf-8")),
            "id": k,
            "current_user_can_bypass": "never",
        }
        for k, n in enumerate(ri.LOCKED_RULESETS)
    ]
    _git("tag", "v0522-b2", head, cwd=repo)
    assert ri.check(repo, head, wf, "v0522-b2", locked)[0] is None
    assert ri.check(repo, head3, wf, "v0522-b2", locked)[0] == "tag"
    assert ri.check(repo, head, wf, "v0522-missing", locked)[0] == "tag"
    assert ri.check(repo, head, wf, "main", locked)[0] == "tag"
    assert ri.check(repo, "zz", wf)[0] == "head"
    # a ruleset missing, with a bypass actor, disabled, or weaker, fails
    assert ri.check(repo, head, wf, "v0522-b2", locked[:1])[0] == "rulesets"
    assert ri.check(repo, head, wf, "v0522-b2", None)[0] == "rulesets"
    bypass = [{**locked[0], "bypass_actors": [{"actor_id": 5}]}, locked[1]]
    assert ri.check(repo, head, wf, "v0522-b2", bypass)[0] == "rulesets"
    absent = [{k: v for k, v in locked[0].items() if k != "current_user_can_bypass"}, locked[1]]
    assert ri.check(repo, head, wf, "v0522-b2", absent)[0] == "rulesets"
    can = [{**locked[0], "current_user_can_bypass": "always"}, locked[1]]
    assert ri.check(repo, head, wf, "v0522-b2", can)[0] == "rulesets"
    off = [locked[0], {**locked[1], "enforcement": "evaluate"}]
    assert ri.check(repo, head, wf, "v0522-b2", off)[0] == "rulesets"
    weak = [{**locked[0], "rules": [{"type": "deletion"}]}, locked[1]]
    assert ri.check(repo, head, wf, "v0522-b2", weak)[0] == "rulesets"
    # a branch of the same name as the tag fails: --ref could resolve to it
    _git("branch", "v0522-b2", head3, cwd=repo)
    assert ri.check(repo, head, wf, "v0522-b2", locked)[0] == "branch"
    # the command line: 3 or 5 arguments
    rs_file = tmp_path / "rulesets.json"
    rs_file.write_text(json.dumps(locked), "utf-8")
    assert ri.main([str(repo), head, str(wf), "v0522-b2"]) == 3
    assert ri.main([str(repo), head, str(wf), "v0522-b2", str(rs_file)]) == 3  # the branch
    _git("branch", "-D", "v0522-b2", cwd=repo)
    assert ri.main([str(repo), head, str(wf), "v0522-b2", str(rs_file)]) == 0


def test_entry_points_run_isolated_without_bytecode(tmp_path):
    """Each script as the workflow spells it: python -I -B <path>, from a foreign folder."""
    bundle = tmp_path / "bundle"
    shutil.copytree(BUNDLE, bundle, ignore=shutil.ignore_patterns("__pycache__"))
    cwd = tmp_path / "elsewhere"
    cwd.mkdir()

    def py(*args):
        return subprocess.run(
            [sys.executable, "-I", "-B", *map(str, args)], cwd=cwd, capture_output=True, text=True
        )

    st = bundle / "package" / "status.py"
    assert py(st, "gate-done").stdout.strip() == "gate-done"
    assert py(st, "REPRODUCED").returncode == 3
    assert py(st, "commands-step-done", "5448465052078103040").returncode == 3
    work = tmp_path / "w"
    work.mkdir()
    r = py(bundle / "package" / "host.py", "plant", "syn-print", bundle, work)
    assert r.returncode == 3
    assert r.stdout.splitlines() == ["planted-refused 8"]  # what reaches the real log
    planted = json.loads((bundle / "synthetic/expected.json").read_text("utf-8"))["planted"]
    assert not any(s in r.stdout + r.stderr for s in planted)
    assert json.loads((work / "meta" / "plant.json").read_text("utf-8"))["refused"] == 8
    assert py(bundle / "package" / "host.py", "plant", "real", bundle, work).returncode == 2
    lock_absent = py(bundle / "package" / "bundle_check.py", bundle, "0" * 64)
    assert (bundle / "claim.lock.json").is_file() or lock_absent.returncode == 21
    assert lock_absent.returncode != 0
    sc = py(bundle / "package" / "scan.py", tmp_path / "absent-dir")
    assert sc.returncode == 98 and sc.stdout == ""
    res = tmp_path / "res"
    _valid_results(res)
    out = tmp_path / "out"
    out.mkdir()
    assert py(bundle / "package" / "pack.py", "build", res, out).returncode == 0
    assert (out / "package.tar").stat().st_size == 16 * 1024 * 1024
    expected = bundle / "synthetic" / "expected.json"
    r = py(bundle / "package" / "b3_check.py", tmp_path / "absent.json", expected, "a" * 40, st)
    assert (r.returncode, r.stdout.strip()) == (3, "b3-check: fail input")
    assert not list(bundle.rglob("__pycache__"))


def test_synthetic_trees_match_their_sums():
    for variant in ("valid-a", "valid-b"):
        tree = BUNDLE / "synthetic" / variant / "tree"
        for line in (tree / "SHA256SUMS").read_text("utf-8").splitlines():
            digest, rel = line.split(None, 1)
            assert hashlib.sha256((tree / rel.strip()).read_bytes()).hexdigest() == digest


def test_workflow_holds_no_planted_string_and_pins_the_action():
    text = (BUNDLE / "workflow/replicate.yml").read_text("utf-8")
    expected = json.loads((BUNDLE / "synthetic/expected.json").read_text("utf-8"))
    assert not any(s in text for s in expected["planted"])
    pins = json.loads((BUNDLE / "pins.json").read_text("utf-8"))
    assert pins["upload_artifact"] in text
    assert "timeout-minutes: 330" in text and "retention-days: 7" in text
    assert "runs-on: ubuntu-24.04" in text
    assert "permissions: {}" in text.splitlines()
    assert "GH_TOKEN" not in text and "github.token" not in text
    # every interpreter call is isolated and writes no bytecode
    assert text.count("python3 ") == text.count("python3 -I -B ")
    cases = ["real", *expected["valid"], *expected["fail_closed"]]
    assert sorted(cases) == sorted(set(cases))
    assert (
        f"options: [{', '.join(['real', 'syn-valid-a', 'syn-valid-b', *expected['fail_closed']])}]"
        in text
    )
