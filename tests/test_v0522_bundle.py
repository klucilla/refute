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
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "calibration" / "v0.5.22"
COMPARE = BUNDLE / "compare"
PACKAGE = BUNDLE / "package"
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
    assert t.outside == 0 and t.compared == 2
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


def _inventory(tmp_path, rows):
    p = tmp_path / "inv.csv"
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["path", "command", "writer", "parser"])
        w.writerows(rows)
    return p


def test_c2_counts_only_regenerated_files(mods, tmp_path):
    c2 = mods["c2"]
    ref, scr = tmp_path / "ref", tmp_path / "scr"
    for root in (ref, scr):
        write(root / "out/a.csv", "k,v\n1,2.5\n")
        write(root / "out/SUMS", "abc\n")
    write(ref / "out/b.json", "{}")
    write(ref / "out/c.txt", "x\n")
    write(scr / "out/x.txt", "y\n")  # regenerated, but the reference lacks it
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
    cmds = [
        {"index": 0, "skipped": False, "exit_code": 0},
        {"index": 1, "skipped": False, "exit_code": 2},
    ]
    items = {i["path"]: i for i in c2.run(inv, vol, cmds, scr, ref)["items"]}
    assert items["out/a.csv"]["status"] == "pass"
    assert items["out/SUMS"]["status"] == "pass" and items["out/SUMS"]["content"] == "excluded"
    assert items["out/b.json"]["status"] == "absent"
    assert items["out/c.txt"]["status"] == "absent_after_error"
    assert items["out/x.txt"]["status"] == "reference_missing"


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
    _summaries(tmp_path)
    assert all(u["status"] == "pass" for u in c3.run(tmp_path, 0, False)["units"])
    _summaries(tmp_path, systems=243)
    st = {u["unit"]: u["status"] for u in c3.run(tmp_path, 0, False)["units"]}
    assert st["systems"] == "fail" and st["members"] == "pass"
    _summaries(tmp_path, by_bodies={"4": 209, "5": 33, "6": 1, "7": 1, "8": 0})
    st = {u["unit"]: u["status"] for u in c3.run(tmp_path, 0, False)["units"]}
    assert all(st[f"bodies_{k}"] == "fail" for k in "4567")
    (tmp_path / "selection/out/s9_summary.json").unlink()
    st = {u["unit"]: u["status"] for u in c3.run(tmp_path, 0, False)["units"]}
    assert st["systems"] == "fail"  # absent after exit 0: a completed, failed unit
    st = {u["unit"]: u["status"] for u in c3.run(tmp_path, 1, False)["units"]}
    assert st["systems"] == "absent_after_error"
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
    write(scratch / "selection/out/log_s3_select.txt", TB_AUTHOR)
    cmd = {
        "index": 0,
        "skipped": False,
        "exit_code": 1,
        "cwd": "selection",
        "label": "bash run_all.sh",
        "stdout_file": "cmd_0.out",
        "stderr_file": "cmd_0.err",
    }
    assert a.classify_command(cmd, meta, scratch, "/work", pinned)["attribution"] == "author"


def test_verdict_precedence(mods):
    v = mods["verdict"]
    assert v.decide(["pass", "pass"], False, False)["verdict"] == "REPRODUCED"
    assert v.decide(["pass", "fail"], False, False)["verdict"] == "NOT_REPRODUCED"
    assert v.decide(["pass", "absent"], False, False)["verdict"] == "NOT_REPRODUCED"
    assert v.decide(["pass", "not_run"], False, False)["verdict"] == "INCONCLUSIVE"
    assert v.decide(["fail"], False, True)["verdict"] == "INCONCLUSIVE"
    assert v.decide(["fail"], True, True)["verdict"] == "NOT_REPRODUCIBLE"
    assert v.decide([], False, False)["verdict"] == "INCONCLUSIVE"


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
        "integrity.json": {"C1": {"checked": 1, "total": 1, "pin_failures": 0}},
        "verdicts.json": {
            "verdicts": {
                "C1": {
                    "verdict": "REPRODUCED",
                    "expected": 1,
                    "completed": 1,
                    "failed": 0,
                    "integrity_checked": 1,
                    "integrity_total": 1,
                }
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
            },
            "commands": [{"index": 0, "skipped": False, "exit_code": 0}],
            "c4_runs": 0,
            "reference_files": 3,
            "zenodo": {"files": 0, "md5_ok": 0},
            "archive_v1": {"equal": 0, "differing": 0, "missing": 0},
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
    ],
)
def test_scan_rejects_data_outside_the_schema(mods, tmp_path, mutate):
    files = _valid_results(tmp_path)
    mutate(files)
    for name, data in files.items():
        write(tmp_path / name, json.dumps(data))
    with pytest.raises(mods["scan"].ScanError):
        mods["scan"].scan_dir(tmp_path)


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


def _bundle(tmp_path: Path, bc) -> tuple[Path, str]:
    b = tmp_path / "b"
    for name in bc.FROZEN_TOP:
        write(b / name, f"{name}\r\n")
    write(b / "compare/run.py", "print()\n")
    atts = []
    for p in sorted(b.rglob("*")):
        if p.is_file():
            rel = p.relative_to(b).as_posix()
            atts.append(
                {"path": rel, "role": "x", "sha256": bc.sha256_text_normalized(p.read_bytes())}
            )
    raw = json.dumps({"attachments": atts}).encode()
    (b / "claim.lock.json").write_bytes(raw)
    return b, hashlib.sha256(raw).hexdigest()


def test_bundle_check(mods, tmp_path):
    bc = mods["bundle_check"]
    b, lock = _bundle(tmp_path, bc)
    assert bc.check(b, lock) is None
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


def test_real_bundle_frozen_files_exist(mods):
    later = {"lock-spec.md", "sealing-public.asc"}  # the frozen copy and the key: at the lock stop
    for name in mods["bundle_check"].FROZEN_TOP:
        assert name in later or (BUNDLE / name).is_file(), name


# ------------------------------------------------------------------ the check before (b3)


def _runs(expected: dict, commit: str, blob: str) -> dict:
    runs = []
    steps = [{"name": n, "conclusion": "success"} for n in ("fetch bundle", "gate", "upload")]
    for case in expected["fail_closed"]:
        runs.append(
            {
                "case": case,
                "refute_commit": commit,
                "workflow_blob": blob,
                "conclusion": "failure",
                "steps": [
                    {"name": "fetch bundle", "conclusion": "success"},
                    {"name": expected["fail_step"][case], "conclusion": "failure"},
                ],
                "artifacts": [],
                "log_lines": ["gate"],
                "token_permissions": [],
            }
        )
    for case, verdicts in expected["valid"].items():
        runs.append(
            {
                "case": case,
                "refute_commit": commit,
                "workflow_blob": blob,
                "conclusion": "success",
                "steps": steps,
                "artifacts": [{"name": "sealed", "size_in_bytes": 16778000}],
                "verdicts": verdicts,
                "log_lines": ["gate-done"],
                "token_permissions": [],
                "provenance": {
                    "probes": {"author": 1, "comparator": 1},
                    "preflight": {"bash": True, "nice": True, "shasum": True, "python": True},
                    "containment": {
                        "bundle_unchanged": True,
                        "reference_unchanged": True,
                        "results_clean": True,
                    },
                },
            }
        )
    return {"refute_commit": commit, "workflow_blob": blob, "runs": runs}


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
    r["runs"][0]["steps"][1]["name"] = "install"  # failed, but not where it must
    assert b3.check(r, expected, commit, blob).startswith("fail_step")
    r = _runs(expected, commit, blob)
    r["runs"][-1]["token_permissions"] = ["Contents: read"]
    assert b3.check(r, expected, commit, blob).startswith("token")
    data = b"name: x\r\n"
    assert b3.git_blob_id(data) == hashlib.sha1(b"blob 8\0name: x\n").hexdigest()


# ------------------------------------------------------------------ end to end, synthetic


def _simulate(mods, tmp_path: Path, variant: str) -> dict:
    """The host's steps without Docker: the synthetic search is run with this interpreter (our
    own stdlib script); the probe step's outcome is written as the host would record it."""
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
            "zenodo": {"files": 0, "md5_ok": 0},
            "archive_v1": {"equal": 0, "differing": 0, "missing": 0},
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
    commands = [
        {
            "index": 0,
            "skipped": False,
            "exit_code": code0,
            "cwd": "selection",
            "label": "bash run_all.sh",
            "stdout_file": "cmd_0.out",
            "stderr_file": "cmd_0.err",
        },
        {
            "index": 1,
            "skipped": False,
            "exit_code": code1,
            "cwd": "check",
            "label": "python probe.py",
            "stderr_file": "cmd_1.err",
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
    host.complete_results(results)
    host.save(
        work,
        "compare.json",
        {
            "containment": {
                "bundle_unchanged": True,
                "reference_unchanged": True,
                "results_clean": True,
            },
            "comparator_probe": 1,
        },
    )
    write(work / "status.lines", "gate-done\nimage-pulled\n")
    host.finish(
        f"syn-{variant}", bundle, work, pins["image"], "d" * 64, "a" * 40, "e" * 40, "2.4.4"
    )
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
    assert py(bundle / "package" / "host.py", "plant", "syn-print", bundle, work).returncode == 3
    assert json.loads((work / "meta" / "plant.json").read_text("utf-8"))["refused"] == 8
    assert py(bundle / "package" / "host.py", "plant", "real", bundle, work).returncode == 2
    assert py(bundle / "package" / "bundle_check.py", bundle, "0" * 64).returncode != 0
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
