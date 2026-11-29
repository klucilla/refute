"""The guards of version 2 of the #227 rerun procedure (BD1, #218): the wrapper
``docs/validation/v0.5.13/tools/m227_sc3_probe_v2.py`` and the probe
``docs/validation/v0.5.13/step3/s2/probe_m227_sc3_v2.py``.

Fake fixtures only: these tests never run the wrapper's ``main``, never import or run the probe,
and evaluate no #223 case. The probe is only read as text (its assertion checks must be #227's,
unchanged). Synthetic, offline. Exploratory, method_status: not_validated."""

from __future__ import annotations

import ast
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
V = ROOT / "docs" / "validation" / "v0.5.13"


def _load_wrapper():
    path = V / "tools" / "m227_sc3_probe_v2.py"
    spec = importlib.util.spec_from_file_location("m227_sc3_probe_v2", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # module level: constants and functions only
    return mod


w = _load_wrapper()
ARGV = ["{python}", "-I", "-B", "docs/validation/v0.5.13/tools/m227_sc3_probe_v2.py"]


# --- finding 5: one run -------------------------------------------------------------------------


def _before(attempt: str, **kw) -> dict:
    e = {"event": "before", "unit": w.UNIT_NAME, "attempt_id": attempt, "launcher": "launch_v8.py",
         "argv": list(ARGV), "approval_or_trigger": None, "retry": None}  # fmt: skip
    e.update(kw)
    return e


def _out(tmp_path: Path, attempt: str) -> tuple[Path, Path]:
    runs = tmp_path / "runs"
    out = runs / f"{w.UNIT_NAME}__{attempt[:12]}" / "out"
    out.mkdir(parents=True)
    return out, runs


def test_the_only_live_launch_passes(tmp_path):
    a = "a" * 32
    out, runs = _out(tmp_path, a)
    entries = [{"event": "before", "unit": "gh2", "attempt_id": "b" * 32}, _before(a)]
    assert w.attempt_problems(entries, out, runs, ARGV) == []


@pytest.mark.parametrize(
    "earlier",
    [
        _before("c" * 32),  # an earlier launch, finished or not
        _before("c" * 32, argv=[*ARGV, "x"]),  # another logical key (an extra argument)
        _before("c" * 32, approval_or_trigger="https://example.invalid/1"),  # an --approval
        _before("c" * 32, retry={"kind": "class"}),  # a retry
    ],
)
def test_an_earlier_launch_of_the_unit_is_refused_whatever_its_key(tmp_path, earlier):
    a = "a" * 32
    out, runs = _out(tmp_path, a)
    entries = [earlier, {"event": "after", "attempt_id": "c" * 32}, _before(a)]
    bad = w.attempt_problems(entries, out, runs, ARGV)
    assert bad == [f"the journal holds 2 launches of {w.UNIT_NAME}, not exactly one"]


@pytest.mark.parametrize(
    ("change", "why"),
    [
        ({"argv": [*ARGV, "extra"]}, "the launch carried arguments"),
        ({"approval_or_trigger": "https://example.invalid/2"}, "an approval or a retry"),
        ({"retry": {"kind": "approved"}}, "an approval or a retry"),
        ({"launcher": "launch_v7.py"}, "not launched by launch_v8.py"),
    ],
)
def test_the_launch_itself_must_be_plain(tmp_path, change, why):
    a = "a" * 32
    out, runs = _out(tmp_path, a)
    bad = w.attempt_problems([_before(a, **change)], out, runs, ARGV)
    assert any(why in b for b in bad), bad


def test_a_finished_or_not_last_launch_is_refused(tmp_path):
    a = "a" * 32
    out, runs = _out(tmp_path, a)
    own = _before(a)
    for entries in ([own, {"event": "after", "attempt_id": a}],
                    [own, {"event": "before", "unit": "gh2", "attempt_id": "d" * 32}],
                    [own, {"event": "abandoned", "attempt_id": a}]):  # fmt: skip
        bad = w.attempt_problems(entries, out, runs, ARGV)
        assert "the unit's launch is not the journal's last, open entry" in bad


def test_another_run_folder_is_refused(tmp_path):
    a = "a" * 32
    out, runs = _out(tmp_path, "e" * 32)
    assert "this is not the run folder of the unit's launch" in w.attempt_problems(
        [_before(a)], out, runs, ARGV
    )
    assert w.attempt_problems([], out, runs, ARGV) == [
        f"the journal holds 0 launches of {w.UNIT_NAME}, not exactly one"
    ]


def test_arguments_are_refused():
    assert w.argv_problems([]) == []
    assert w.argv_problems(["https://github.com/klucilla/refute/issues/218#issuecomment-1"])
    assert w.argv_problems(["--anything"])


def test_the_marker_is_created_once_and_bound(tmp_path):
    files = {w.PROBE: "1" * 64, w.THIS: "2" * 64, w.UNIT: "3" * 64}
    key = w.binding_key(w.SRC_COMMIT, files)
    assert key == w.binding_key(w.SRC_COMMIT, dict(reversed(list(files.items()))))
    assert key != w.binding_key(w.SRC_COMMIT, {**files, w.PROBE: "4" * 64})
    assert key != w.binding_key("0" * 40, files)
    doc = {"src_commit": w.SRC_COMMIT, "files": dict(sorted(files.items()))}
    canon = json.dumps(doc, sort_keys=True, separators=(",", ":")).encode("utf-8")
    assert key == hashlib.sha256(canon).hexdigest()
    path = w.marker_path(key, tmp_path)
    assert path.name == f"m227-sc3-probe-v2-consumed-{key[:16]}.json"
    w.claim_marker(path, {"key": key})
    with pytest.raises(FileExistsError):
        w.claim_marker(path, {"key": key, "again": True})
    assert json.loads(path.read_text(encoding="utf-8")) == {"key": key}


WINDOWS = pytest.mark.skipif(sys.platform != "win32", reason="the meter runs on Windows only")


@WINDOWS
def test_the_launcher_lock_is_seen_when_another_handle_holds_it(tmp_path):
    import msvcrt  # noqa: PLC0415

    lock = tmp_path / "launcher.lock"
    assert w.lock_held(lock) is False  # nobody holds it (the check releases what it took)
    with open(lock, "a+b") as fh:  # as launch_v1.py takes it
        msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
        assert w.lock_held(lock) is True
        msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
    assert w.lock_held(lock) is False


@WINDOWS
def test_the_run_must_be_the_meter_s_child(tmp_path):
    import msvcrt  # noqa: PLC0415

    out = tmp_path / "runs" / "m227-sc3-probe-v2__aaaaaaaaaaaa" / "out"
    out.mkdir(parents=True)
    (out.parent / "stdout.txt").write_text("", encoding="utf-8")
    lock = tmp_path / "launcher.lock"
    own = str(out.parent / "stdout.txt")
    assert w.launcher_problems(out, lock, own, True) == [
        "no meter launch holds the launcher's lock"
    ]
    with open(lock, "a+b") as fh:
        msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
        assert w.launcher_problems(out, lock, own, True) == []
        bad = w.launcher_problems(out, lock, str(tmp_path / "other.txt"), False)
        assert bad == ["the process is not in the meter's job object",
                       "the standard output is not the launch's own stdout.txt"]  # fmt: skip
        assert w.launcher_problems(out, lock, None, True) == [
            "the standard output is not the launch's own stdout.txt"
        ]
        msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)


def test_stray_files_in_src_are_refused_except_unread_bytecode():
    listing = "\n".join([
        "src/refute/__pycache__/__init__.cpython-313.pyc",
        "src/refute/packs/tess/__pycache__/screen_d5.cpython-313.pyc",
        "src/refute/packs/tess/extra.py",
        "src/refute/stray.pyc",
        "src/refute.egg-info/PKG-INFO",
        "",
    ])  # fmt: skip
    assert w.stray_src_files(listing) == [
        "src/refute/packs/tess/extra.py",
        "src/refute/stray.pyc",
        "src/refute.egg-info/PKG-INFO",
    ]
    assert w.stray_src_files("src\\refute\\__pycache__\\x.cpython-313.pyc\n") == []


# --- finding 2: the overlay rows ----------------------------------------------------------------


def _manifests(rows: list[str]) -> tuple[dict, dict]:
    m227 = {"assertions": [{"id": f"A{i:03d}"} for i in range(183)]}
    return {"assertions": [{"id": r} for r in rows]}, m227


def test_exactly_sixteen_distinct_overlay_rows():
    ok = [f"A{i:03d}" for i in range(16)]
    assert w.overlay_problems(*_manifests(ok)) == []
    dup = [*ok[:15], ok[0]]  # 16 rows, one ID twice
    assert w.overlay_problems(*_manifests(dup))
    assert w.overlay_problems(*_manifests([*ok, ok[3]]))  # 17 rows, one duplicate
    assert w.overlay_problems(*_manifests(ok[:15]))  # 15 rows
    assert w.overlay_problems(*_manifests([*ok[:15], "Z999"]))  # an ID outside #227's


# --- finding 3: the code that runs --------------------------------------------------------------


def test_the_tests_modules_are_found_through_the_imports(tmp_path):
    tests = tmp_path / "tests"
    tests.mkdir()
    (tests / "evaluator.py").write_text(
        "import sys\nimport fixtures_a as fx\nfrom fixtures_b import thing\n"
        "def f():\n    import importlib\n    return importlib.import_module('fixtures_c.sub')\n"
        "from . import relative_one\n",
        encoding="utf-8",
    )
    (tests / "fixtures_a.py").write_text("import fixtures_d\n", encoding="utf-8")
    (tests / "fixtures_b.py").write_text("import numpy\n", encoding="utf-8")
    (tests / "fixtures_c.py").write_text("x = 1\n", encoding="utf-8")
    (tests / "fixtures_d.py").write_text("import fixtures_a\n", encoding="utf-8")  # a cycle
    (tests / "relative_one.py").write_text("x = 2\n", encoding="utf-8")
    probe = tmp_path / "probe.py"
    probe.write_text("def t():\n    import evaluator as ev\n", encoding="utf-8")
    got = [p.name for p in w.tests_modules([probe], tests)]
    assert got == ["evaluator.py", "fixtures_a.py", "fixtures_b.py", "fixtures_c.py",
                   "fixtures_d.py"]  # fmt: skip


def test_the_bound_files_include_the_runner_and_the_environment():
    for rel in ("scripts/run_tests_affinity.ps1", "pyproject.toml", "uv.lock", w.PROBE, w.THIS,
                w.UNIT, w.M227, w.SC3, w.RECIPES, w.AY2):  # fmt: skip
        assert rel in w.FIXED_CLEAN, rel
    assert set(w.REQUIRED_TESTS) == {"tests/v0512_case_eval.py", "tests/v0512_fixtures.py"}
    assert w.SRC_COMMIT == "774ce6e8a76d3d48b18a9c88b8b7bc767041359f"


# --- the probe, read as text only ---------------------------------------------------------------


def _functions(rel: str) -> dict[str, str]:
    text = (ROOT / rel).read_text(encoding="utf-8")
    tree = ast.parse(text)
    return {n.name: ast.get_source_segment(text, n) for n in tree.body
            if isinstance(n, ast.FunctionDef)}  # fmt: skip


def test_the_probe_checks_are_the_227_probe_s_unchanged():
    v2 = _functions("docs/validation/v0.5.13/step3/s2/probe_m227_sc3_v2.py")
    v227 = _functions("docs/validation/v0.5.13/step2/probe_m227.py")
    v1 = _functions("docs/validation/v0.5.13/step3/s2/probe_m227_sc3.py")
    for name in ("_records", "_get", "_number", "_cell"):
        assert v2[name] == v227[name], name
    # test_m227: the bound-hash lines are version 1's; everything after them is #227's
    body2 = v2["test_m227"].splitlines()
    assert body2 == v1["test_m227"].splitlines()
    assert body2[4:] == v227["test_m227"].splitlines()[7:]


def test_the_probe_claims_once_and_checks_the_code_before_any_case():
    text = (V / "step3" / "s2" / "probe_m227_sc3_v2.py").read_text(encoding="utf-8")
    claim = _functions("docs/validation/v0.5.13/step3/s2/probe_m227_sc3_v2.py")["_claim"]
    assert '@pytest.fixture(scope="session", autouse=True)' in text
    assert 'open(marker.with_suffix(".claim"), "x"' in claim
    assert "REFUTE_M227SC3_TOKEN" in claim and "REFUTE_M227SC3_KEY" in claim
    assert "refute.__file__" in claim and "refute.__path__" in claim
    assert '"git", "diff", "--quiet", SRC_COMMIT' in claim
    assert claim.index("refute.__file__") < claim.index('"x"')
    assert "len(launches) == 1" in claim and '("after", "abandoned")' in claim
    assert '"__pycache__"' in claim and "--others" in claim
    assert "len(_ROW_IDS) == 16 and len(set(_ROW_IDS)) == 16" in text
