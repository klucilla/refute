"""S2 of step 3 (#224; correction 3 revision 4, section 7; AY3, #218): the tool is Part S's with
only the authorized infrastructure changes. These tests build and score no S2 case: they check
the seeds, the unchanged generators, the cap counter on the families' uncertainties (no seed,
no noise), the row rule of the decision and the catalogue walk. Synthetic, offline.
Exploratory, method_status: not_validated."""

from __future__ import annotations

import ast
import importlib.util
import inspect
import json
import os
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "docs" / "validation" / "v0.5.13" / "tools"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, TOOLS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


s1 = _load("s3_synth")
s2 = _load("s3_synth2")

UNCHANGED = ["ar1", "anchored_blocks", "labels_for", "red_noise", "ar1_contrast_var",
             "block_contrast_var", "control_depths", "background", "arm", "case",
             "explore_job", "explore_jobs", "workers", "batches", "batch_name", "read_batch",
             "wilson"]  # fmt: skip


def test_generators_and_rule_are_part_s_s():
    for name in UNCHANGED:
        assert inspect.getsource(getattr(s1, name)) == inspect.getsource(getattr(s2, name)), name
    assert s2.CELLS == s1.CELLS
    for k in ("Z", "CELL_STRIDE", "PAIR_OFFSET", "N_NULL", "N_PAIRS", "RED_STREAM", "BATCH",
              "PART_SECONDS", "NULL_MAX_FAIL", "RED_MIN_FAIL", "EXPECTED_N"):  # fmt: skip
        assert getattr(s2, k) == getattr(s1, k), k
    assert s2.PRIOR == s1.PRIOR


def test_seeds_are_part_s_s_layout_moved_by_one_million():
    assert s2.BASE == s1.BASE + 1_000_000 == 225_000_000
    assert s2.seed_range() == [225_000_000, 225_095_299]
    seen = set()
    for c in range(len(s2.CELLS)):
        r, r1 = dict(s2.roles(c)), dict(s1.roles(c))
        assert r["white"] == r["red"]
        for role in ("null", "white", "red"):
            assert [x - 1_000_000 for x in r[role]] == r1[role]
        null, pairs = set(r["null"]), set(r["white"])
        assert not (null & pairs) and not (seen & (null | pairs))
        seen |= null | pairs
    lo, hi = s2.seed_range()
    assert min(seen) == lo and max(seen) == hi


def test_s2_range_is_outside_every_declared_and_test_range():
    lo, hi = s2.seed_range()
    tests = s2.test_seed_ranges()
    assert tests["RANGE"] == [228_000_000, 228_003_999]
    for r in [*s2.DECLARED_RANGES.values(), *tests.values()]:
        assert r[1] < lo or r[0] > hi, r


def test_cap_counter_on_the_families_uncertainties():
    g = s2.mc.geometry()
    t = g["t"]
    f = np.ones(t.size)
    assert s2.capped_count(t, f, s2.mc.sigmas(g, "U")) == 0
    assert s2.capped_count(t, f, s2.mc.sigmas(g, "B6")) == 1
    # the T6 tiny sigma is in transit, so the baseline is untouched
    assert s2.capped_count(t, f, s2.mc.sigmas(g, "T6")) == 0
    assert s2.capped_count(t[:5], f[:5], s2.mc.sigmas(g, "U")[:5]) is None


def test_cap_counter_counts_only_baseline_weights_above_the_cap():
    t = np.linspace(0.0, 30.0, 4001)
    d0 = np.abs(np.mod(t - s2.mc.T0 + s2.mc.P / 2.0, s2.mc.P) - s2.mc.P / 2.0)
    base, intr = np.where(d0 > s2.mc.T)[0], np.where(d0 <= s2.mc.T)[0]
    s = np.full(t.size, 1e-3)  # the baseline's median weight is 1e6, the cap 1e8
    s[base[0]] = 1e-3 / 20.0  # weight 400 times the median: capped
    s[base[1]] = 1e-3 / 5.0  # 25 times: not capped
    s[intr[0]] = 1e-9  # in transit: never counted
    assert s2.capped_count(t, np.ones(t.size), s) == 1
    s[base[2]] = np.nan  # an invalid cadence is dropped, not counted
    assert s2.capped_count(t, np.ones(t.size), s) == 1


def test_row_rule_of_the_decision():
    full = {"state": "pass", "sigma_r": 0.0, "s2": 1.0, "baseline_points_capped": 1,
            "red_r0": -1e-9, "red_shift_mean": 2e-9}  # fmt: skip
    assert s2.row_problem(full, 1) is None
    assert "differs" in s2.row_problem(full, 0)
    assert "lacks" in s2.row_problem({**full, "red_r0": None}, 1)
    assert "lacks" in s2.row_problem({k: v for k, v in full.items() if k != "s2"}, 1)
    na = {"state": "not_assessed", "reason": "noise unavailable (baseline or bins)"}
    assert s2.row_problem(na, 1) is None
    assert "holds" in s2.row_problem({**na, "sigma_r": 0.1}, 1)
    assert "unknown" in s2.row_problem({"state": "maybe"}, 1)


def test_catalogue_walk_reads_ranges_points_and_hashes():
    hexes, ranges, points = set(), [], set()
    node = {"seeds": {"range": [5, 9], "null": "1 + i"}, "rows": [{"seed": 7, "x": 3}],
            "identity_check": {"reserved": {"s2_reserved": [225_000_000, 225_095_299]}},
            "h": "a" * 64}  # fmt: skip
    s2.walk_record(node, (), hexes, ranges, points)
    assert ranges == [[5, 9]]
    assert points == {7}
    assert hexes == {"a" * 64}
    hexes, ranges, points = set(), [], set()
    s2.walk_record({"seeds": [224_000_000, 224_002_999]}, (), hexes, ranges, points)
    assert ranges == [[224_000_000, 224_002_999]]
    assert points == {224_000_000, 224_002_999}
    assert hexes == set()


def test_limits_are_revision_4_s_words():
    text = (ROOT / s2.REV4).read_text(encoding="utf-8")
    line = next(x for x in text.splitlines() if "**The limits S2's result carries,**" in x)
    for item in s2.LIMITS:
        assert item in line, item


def _junit(**kw) -> dict:
    j = {"schema": "refute-v0513-m227-sc3-junit-2", "src_commit": "c" * 40, "ok": True,
         "assertion_ids": 183, "testcases": 183, "passed": 183, "failing": 0, "errors": 0,
         "skipped": 0, "pytest_exit": 0, "not_passed": [], "missing": [], "extra": [],
         "repeated": [], "wrong_classname": [], "junit_sha256": "x" * 64}  # fmt: skip
    j.update(kw)
    return j


def test_be1_junit_record_must_pass_on_the_src_commit():
    assert s2.m227_junit_problems(_junit(), "c" * 40, "x" * 64) == []
    assert s2.m227_junit_problems(_junit(), "d" * 40, "x" * 64)  # another commit
    assert s2.m227_junit_problems(_junit(), "c" * 40, "y" * 64)  # another XML
    assert s2.m227_junit_problems(_junit(), "c" * 40, None)
    for bad in ({"ok": False}, {"passed": 182}, {"failing": 1}, {"errors": 1}, {"skipped": 1},
                {"testcases": 184}, {"pytest_exit": 1}, {"schema": "refute-v0513-m227-sc3-junit-1"},
                {"missing": ["test_m227[x]"]}, {"repeated": ["test_m227[y]"]}):  # fmt: skip
        assert s2.m227_junit_problems(_junit(**bad), "c" * 40, "x" * 64), bad


def test_cell_order_is_part_s_s():
    ids = [c["id"] for c in s2.CELLS]
    res = {"cells": [{"cell": i} for i in ids]}
    man = {"cells": [{"cell": {"id": i}} for i in ids]}
    assert s2.cell_order_problems(res, man) == []
    swapped = [ids[1], ids[0], *ids[2:]]
    assert s2.cell_order_problems({"cells": [{"cell": i} for i in swapped]}, man)
    assert s2.cell_order_problems(res, {"cells": [{"cell": {"id": i}} for i in swapped]})


RUN_ARGV = ["{python}", "-I", "-B", "docs/validation/v0.5.13/tools/s3_synth2.py", "run",
            "docs/validation/v0.5.13/manifests/s3-manifest-s2.json"]  # fmt: skip


def _before(attempt: str, **kw) -> dict:
    e = {"event": "before", "unit": "s3-synth2-run", "attempt_id": attempt,
         "launcher": "launch_v8.py", "argv": list(RUN_ARGV), "approval_or_trigger": None,
         "retry": None}  # fmt: skip
    e.update(kw)
    return e


def _out(tmp_path, attempt: str):
    runs = tmp_path / "runs"
    out = runs / f"s3-synth2-run__{attempt[:12]}" / "out"
    out.mkdir(parents=True)
    return out, runs


def test_the_run_is_the_unit_s_only_plain_launch(tmp_path):
    a = "a" * 32
    out, runs = _out(tmp_path, a)
    assert s2.run_launch_problems([_before(a)], out, runs, RUN_ARGV) == []
    for earlier in (_before("b" * 32), _before("b" * 32, argv=[*RUN_ARGV, "part-1"]),
                    _before("b" * 32, approval_or_trigger="https://example.invalid/1"),
                    _before("b" * 32, retry={"kind": "class"})):  # fmt: skip
        bad = s2.run_launch_problems([earlier, _before(a)], out, runs, RUN_ARGV)
        assert bad == ["the journal holds 2 launches of s3-synth2-run, not exactly one"]
    for change, why in (({"argv": [*RUN_ARGV, "part-1"]}, "arguments"),
                        ({"approval_or_trigger": "u"}, "approval or a retry"),
                        ({"retry": {"kind": "approved"}}, "approval or a retry"),
                        ({"launcher": "launch_v7.py"}, "launch_v8.py")):  # fmt: skip
        bad = s2.run_launch_problems([_before(a, **change)], out, runs, RUN_ARGV)
        assert any(why in b for b in bad), bad
    closed = [_before(a), {"event": "after", "attempt_id": a}]
    assert "the unit's launch is not the journal's last, open entry" in s2.run_launch_problems(
        closed, out, runs, RUN_ARGV
    )
    other, _ = _out(tmp_path / "x", "e" * 32)
    assert "this is not the run folder of the unit's launch" in s2.run_launch_problems(
        [_before(a)], other, runs, RUN_ARGV
    )


def test_the_run_marker_is_keyed_and_exclusive(tmp_path):
    code = {"a.py": "1" * 64, "b.py": "2" * 64}
    k = s2.run_key("m" * 64, "c" * 40, code, "u" * 64)
    assert k == s2.run_key("m" * 64, "c" * 40, dict(reversed(list(code.items()))), "u" * 64)
    for other in (s2.run_key("n" * 64, "c" * 40, code, "u" * 64),
                  s2.run_key("m" * 64, "d" * 40, code, "u" * 64),
                  s2.run_key("m" * 64, "c" * 40, {**code, "a.py": "3" * 64}, "u" * 64),
                  s2.run_key("m" * 64, "c" * 40, code, "v" * 64)):  # fmt: skip
        assert other != k
    path = s2.run_marker(k, tmp_path)
    assert path.name == f"s3-synth2-run-consumed-{k[:16]}.json"
    s2.guard.claim_marker(path, {"key": k})
    with pytest.raises(FileExistsError):
        s2.guard.claim_marker(path, {"key": k})


EXC = (
    "# AY2: the declared exception to revision 4, line 633, for commit cccccccc and run 123\n"
    "... commit `" + "c" * 40 + "` ...\n"
    "**The JUnit:** `x.xml` (4,073 bytes, SHA-256 `" + "e" * 64 + "`).\n"
)


def test_az1_exception_must_name_the_binding():
    url = "https://github.com/klucilla/refute/actions/runs/123"
    assert s2.exception_problems(EXC, "c" * 40, url, "e" * 64) == []
    assert s2.exception_problems(EXC, "d" * 40, url, "e" * 64)  # another commit
    assert s2.exception_problems(EXC, "c" * 40, url.replace("123", "124"), "e" * 64)
    assert s2.exception_problems(EXC, "c" * 40, url.replace("123", "12"), "e" * 64)
    longer = EXC.replace("run 123", "run 1234")  # a longer run ID starting with the same digits
    assert s2.exception_problems(longer, "c" * 40, url, "e" * 64)
    assert s2.exception_problems(EXC, "c" * 40, None, "e" * 64)
    assert s2.exception_problems(EXC, "c" * 40, url, "f" * 64)  # another XML


def test_a_batch_scores_only_inside_the_guarded_run(tmp_path, monkeypatch):
    monkeypatch.setattr(s2, "run_marker", lambda key, folder=None: tmp_path / f"m-{key[:16]}.json")
    man_sha, key, token = "a" * 64, "k" * 64, "t" * 64
    folder = str(s2.ROOT / s2.BATCH_FOLDER / man_sha[:16])
    tsha = s2.hashlib.sha256(token.encode("utf-8")).hexdigest()
    monkeypatch.setattr(s2, "_WORKER_READY", False)
    bad = s2.batch_authorization_problems(man_sha, folder, key, token)
    assert "the worker was not initialized by the guarded run" in bad
    assert "no consumption marker of this run" in bad
    monkeypatch.setattr(s2, "_WORKER_READY", True)
    (tmp_path / f"m-{key[:16]}.json").write_text(
        json.dumps({"key": key, "manifest_sha256": man_sha, "token_sha256": tsha}),
        encoding="utf-8",
    )
    assert s2.batch_authorization_problems(man_sha, folder, key, token) == []
    assert s2.batch_authorization_problems(man_sha, folder, key, "u" * 64) == [
        "not this run's single-use credential"
    ]
    assert s2.batch_authorization_problems(man_sha, folder, key, "") == [
        "not this run's single-use credential"
    ]
    assert s2.batch_authorization_problems(man_sha, str(tmp_path), key, token) == [
        "the batch folder is not the manifest's"
    ]
    other = "b" * 64
    bad = s2.batch_authorization_problems(other, str(s2.ROOT / s2.BATCH_FOLDER / other[:16]),
                                          key, token)  # fmt: skip
    assert bad == ["the consumption marker names another run"]
    # a refused batch returns before any F1 import or call
    got = s2.run_batch(("m.json", man_sha, 0, "null", 0, str(tmp_path), key, token))
    assert got == {"batch": "c00-null-00000", "refused": ["the batch folder is not the manifest's"]}


def test_the_launcher_command_line_carries_no_flag():
    spec = s2.RUN_UNIT
    script = "docs/validation/v0.5.13/tools/launch_v8.py"
    ok = ["C:/x/python.exe", "-I", "-B", script, spec]
    assert s2.launcher_cmdline_problems(ok, spec) == []
    assert s2.launcher_cmdline_problems([a.replace("/", "\\") for a in ok], spec) == []
    assert s2.launcher_cmdline_problems(None, spec)
    assert s2.launcher_cmdline_problems([], spec)
    for extra in (["--approval", ""], ["--approval="], ["--app="], ["--app", "x"],
                  ["--retry-of", "abc", "--retry-reason", "r"], ["--ret=abc"], ["--label", "x"],
                  ["--bootstrap"], ["--boot"]):  # fmt: skip
        bad = s2.launcher_cmdline_problems([*ok[:4], *extra, spec], spec)
        assert bad == ["the launch carried an option or an argument besides the unit's spec"], extra
    assert s2.launcher_cmdline_problems([*ok, "part-1"], spec)
    assert s2.launcher_cmdline_problems([*ok[:4], "--app=", spec, spec], spec)
    assert s2.launcher_cmdline_problems([a.replace("launch_v8", "launch_v7") for a in ok], spec)
    assert s2.launcher_cmdline_problems(["C:/x/python.exe", "x.py", script, spec], spec)
    assert "scripts/ci_plan.py" in s2.CODE and "scripts/ci_shard.py" in s2.CODE


@pytest.mark.skipif(
    sys.platform != "win32" or not os.environ.get("REFUTE_RUN_OUT"),
    reason="reads the ancestors of a metered process (Windows, under the meter)",
)
def test_the_meter_s_command_line_is_found_among_the_ancestors():
    # the meter in force is launch_v9.py (amendment 9); its ancestor lookup is s3_panel's, the
    # one the panel and stage A use. S2's frozen guard stays bound to launch_v8.py.
    if str(TOOLS) not in sys.path:
        sys.path.insert(0, str(TOOLS))
    sp = _load("s3_panel")
    assert sp.LAUNCHER == "launch_v9.py"
    cmd = sp.launcher_cmdline()
    assert cmd and "launch_v9.py" in cmd
    args = sp.split_cmdline(cmd)
    assert args == s2.split_cmdline(cmd)
    spec = "docs/validation/v0.5.13/units/pytest.json"
    assert spec in [a.replace("\\", "/") for a in args]
    # this test runs under the meter's pytest unit, launched with extra arguments after its spec
    assert sp.launcher_cmdline_problems(args, spec) == [
        "the launch carried an option or an argument besides the unit's spec"
    ]
    # without the extra arguments the same command line is the unit's plain launch
    script = next(i for i, a in enumerate(args) if a.replace("\\", "/").endswith(sp.LAUNCHER_REL))
    assert sp.launcher_cmdline_problems([*args[: script + 1], spec], spec) == []
    # S2's guard refuses a launch_v9.py command line
    assert s2.launcher_cmdline() is None
    assert s2.launcher_cmdline_problems(args, spec) == ["the ancestor process is not launch_v8.py"]


def test_run_takes_no_part_argument(monkeypatch):
    monkeypatch.setattr(s2.sys, "argv", ["s3_synth2.py", "run", s2.MANIFEST_PATH, "part-1"])
    assert s2.main() == 2  # usage: refused before anything is read
    assert s2.RUN_UNIT_NAME == "s3-synth2-run" and s2.LAUNCHER == "launch_v8.py"
    unit = json.loads((ROOT / s2.RUN_UNIT).read_text(encoding="utf-8"))
    assert unit["argv"][-2:] == ["run", s2.MANIFEST_PATH]
    assert unit["scientific"] is True and unit["emits_case_values"] is True


def test_tool_names_its_own_paths_and_kind():
    assert s2.GATE_KIND == "synth2" and s2.MEASUREMENT_ID == "v0513-s3-s2"
    assert s2.MANIFEST_PATH.endswith("s3-manifest-s2.json")
    assert s2.RESULT_PATH.endswith("s3-result-s2.json")
    assert s2.APPROVAL_RECORD.endswith("prereg-approval-synth2.json")
    approval = (TOOLS / "s3_approval.py").read_text(encoding="utf-8")
    # the tuple assigned to `kinds` in main() (Codex BR round 1: not any tuple of the file)
    main = next(n for n in ast.parse(approval).body
                if isinstance(n, ast.FunctionDef) and n.name == "main")  # fmt: skip
    kinds = next(n.value for n in main.body if isinstance(n, ast.Assign)
                 and [getattr(t, "id", None) for t in n.targets] == ["kinds"])  # fmt: skip
    assert isinstance(kinds, ast.Tuple)
    # BJ2 appended later kinds; S2's kind keeps its place after Part S's two
    names = [e.value for e in kinds.elts]
    assert names[:3] == ["screen", "synth", "synth2"] and names.count(s2.GATE_KIND) == 1
