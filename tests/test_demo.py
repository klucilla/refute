"""``refute demo`` (the v0.5.15 charter, section 6; docs/plans/refute-demo-proposal.md, section
2.2): offline, every test with its status and coverage, zero coverage never a pass, the
expectation file, the forbidden words, the labels.

The suite runs with ``--disable-socket`` (pytest-socket); the full demo runs here in this process
(one worker), so any network access would fail it.
"""

from __future__ import annotations

import html
import importlib.util
import json
import os
import platform
import re
import socket
import subprocess
import sys
import sysconfig
import time
import warnings
from pathlib import Path

import pytest
from typer.testing import CliRunner

import refute.demo as demo
from refute.cli import app

# The words no demo output may contain (the proposal, section 2.2, item 5), case-insensitive.
WORDS = ("confirmed", "discovery", "planet found")
# The tests of the fast plan on a synthetic target (tests/test_dossier.py names the same set).
PLAN_TESTS = {
    "snr", "odd_even", "secondary_eclipse", "plausibility", "centroid_shift", "aperture_depth",
    "nearby_contamination", "period_alias", "systematics", "holdout_by_year",
}  # fmt: skip
STATUSES = ("PASS", "FAIL", "INCONCLUSIVE")


@pytest.fixture(scope="module")
def full(tmp_path_factory):
    """The real demo at the fixed seed, in this process."""
    base = tmp_path_factory.mktemp("demo")
    before = sorted(p.name for p in base.iterdir())
    result = demo.run_demo(base / "out", workers=1)
    after = sorted(p.name for p in base.iterdir())
    return result, before, after


def _texts(result) -> dict[str, str]:
    return {
        "report.md": (result.out / "report.md").read_text("utf-8"),
        "report.html": (result.out / "report.html").read_text("utf-8"),
        "stdout": "\n".join(demo.summary_lines(result)),
    }


def _no_word(text: str, where: str) -> None:
    for word in WORDS:
        assert not re.search(re.escape(word), text, re.IGNORECASE), f"{word!r} in {where}"


def _pyc_written(prefix) -> set[str]:
    """The bytecode files written under a PYTHONPYCACHEPREFIX, relative to it."""
    if not prefix.exists():
        return set()
    return {p.relative_to(prefix).as_posix() for p in prefix.rglob("*.pyc")}


@pytest.mark.parametrize("console", [False, True], ids=["module", "console"])
def test_the_command_through_the_cli_and_its_wall_time(tmp_path, console, monkeypatch):
    """The proposal's 2.2, item 2 (under 30 s on CI's ubuntu job): the command as a user runs it,
    in a new process with its two workers, through the installed console command ``refute`` and
    through ``python -m refute.cli``. The wall time, interpreter start included, is reported as a
    warning (it shows in the CI log's warnings summary); the time limit is assessed in the phase
    report, not by this test, so a slow runner records the criterion as not met instead of failing
    CI.

    Bytecode (the v0.5.15 gate's finding, #59): the documented call runs in an environment without
    a cache (a new, empty PYTHONPYCACHEPREFIX, so every module it compiles shows there). Beyond what
    the interpreter's start for that entry point writes (measured by a bare process with its own
    empty prefix), the only bytecode it may write is that of this package's ``__init__``, which
    Python compiles before any code of Refute runs; nothing it imports afterwards (the CLI, the
    demo, the packs, typer, numpy, matplotlib, the standard library), in it or in its workers,
    writes any."""
    # bytecode the processes would write goes here instead of into the checkout, so the test sees it
    pyc, pyc0 = tmp_path / "pyc", tmp_path / "pyc0"
    drop = ("PYTHONDONTWRITEBYTECODE", "PYTHONOPTIMIZE")
    base = {k: v for k, v in os.environ.items() if k not in drop}
    base["REFUTE_WORKERS"] = "2"
    launcher = Path(sysconfig.get_path("scripts")) / ("refute.exe" if os.name == "nt" else "refute")
    command = [str(launcher)] if console else [sys.executable, "-m", "refute.cli"]
    # what the interpreter's start for the entry point imports before refute: -m, and on Windows the
    # console launcher (an executable that runs a zip archive's __main__.py), go through runpy's
    # machinery; elsewhere the launcher is a script that imports sys, then refute
    via_runpy = not console or os.name == "nt"
    startup = "import runpy, importlib.util, importlib.machinery" if via_runpy else "import sys"
    started = subprocess.run(
        [sys.executable, "-c", startup],
        cwd=tmp_path, capture_output=True, text=True, timeout=300,
        env={**base, "PYTHONPYCACHEPREFIX": str(pyc0)},
    )  # fmt: skip
    assert started.returncode == 0, started.stderr
    env = {**base, "PYTHONPYCACHEPREFIX": str(pyc)}
    start = time.perf_counter()
    done = subprocess.run(
        [*command, "demo", "--out", str(tmp_path / "o")],
        cwd=tmp_path, capture_output=True, text=True, encoding="utf-8", timeout=900, env=env,
    )  # fmt: skip
    wall = time.perf_counter() - start
    warnings.warn(
        f"refute demo through the CLI ({'console' if console else 'module'}, at most 2 workers): "
        f"{wall:.1f} s wall on {platform.system()} / Python {platform.python_version()}",
        UserWarning,
        stacklevel=1,
    )
    assert done.returncode == 0, done.stdout + done.stderr
    assert "DEMO OK: 5 of 5 classes as expected" in done.stdout
    assert sorted(p.name for p in tmp_path.iterdir() if p not in (pyc, pyc0)) == ["o"]
    with monkeypatch.context() as patch:
        patch.setattr(sys, "pycache_prefix", str(pyc))
        own = Path(importlib.util.cache_from_source(sys.modules["refute"].__file__))
    extra = _pyc_written(pyc) - _pyc_written(pyc0) - {own.relative_to(pyc).as_posix()}
    assert not extra, sorted(extra)
    _no_word(done.stdout, "stdout")
    _no_word(done.stderr, "stderr")


def test_the_package_recognises_the_demo_command_line():
    import refute

    assert refute._runs_demo(["demo"])
    assert refute._runs_demo(["demo", "--out", "x"])
    assert refute._runs_demo(["--", "demo"])
    assert not refute._runs_demo([])
    assert not refute._runs_demo(["--version"])
    assert not refute._runs_demo(["--version", "demo"])
    assert not refute._runs_demo(["verify", "demo"])
    assert not refute._runs_demo(["tests/test_demo.py"])


def test_importing_the_package_keeps_bytecode_on():
    """Importing refute as a library, from a program whose own arguments start with "demo", does
    not turn bytecode writing off (Codex's release review of 0.5.20, finding 1)."""
    env = {k: v for k, v in os.environ.items() if k != "PYTHONDONTWRITEBYTECODE"}
    code = "import os; import refute; assert 'PYTHONDONTWRITEBYTECODE' not in os.environ"
    done = subprocess.run(
        [sys.executable, "-B", "-c", code, "demo"],
        capture_output=True, text=True, timeout=300, env=env,
    )  # fmt: skip
    assert done.returncode == 0, done.stderr


def test_the_socket_is_disabled_in_this_suite():
    with pytest.raises(Exception, match="(?i)socket"):
        socket.socket(socket.AF_INET, socket.SOCK_STREAM)


def test_the_demo_runs_offline_and_matches_the_expectation_file(full):
    result, before, after = full
    assert [s["scenario"] for s in result.scenarios] == list(demo.SCENARIOS)
    assert result.mismatches == []
    expected = demo.load_expected()
    assert expected["seed"] == demo.DEFAULT_SEED == 3
    assert expected["plan"] == demo.PLAN_NAME
    assert {s["scenario"]: s["class"] for s in result.scenarios} == expected["classes"]
    # it wrote only its output folder: the reports, one figure per scenario, matplotlib's cache
    assert before == [] and after == ["out"]
    names = sorted(
        p.relative_to(result.out).as_posix() for p in result.out.rglob("*") if p.is_file()
    )
    assert "report.md" in names and "report.html" in names
    # v0.5.21 (the charter, section 4: the output allowlist extended): run.json and the pages
    assert all(
        n.startswith((*demo.SCENARIOS, "report.", "animation.", "run.json", ".matplotlib/"))
        for n in names
    )


def _md_rows(md: str, scenario: str) -> list[list[str]]:
    section = md.split(f"## {scenario}\n", 1)[1].split("\n## ", 1)[0]
    rows = [r for r in section.splitlines() if r.startswith("| ") and not r.startswith("| test")]
    return [[c.strip() for c in r.strip("|").split("|")] for r in rows]


def _html_rows(page: str, scenario: str) -> list[list[str]]:
    section = page.split(f"<h2>{scenario}</h2>", 1)[1].split("<h2>", 1)[0]
    rows = re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td><td>(.*?)</td><td>(.*?)</td></tr>", section)
    return [[html.unescape(c) for c in row] for row in rows]


def _coverage_cell(test) -> str:
    if test.coverage is None:
        return "none declared"
    return f"{test.coverage} {test.coverage_unit}".strip()


def test_every_test_of_the_plan_is_reported_with_its_status_and_coverage(full):
    result, _, _ = full
    texts = _texts(result)
    for s in result.scenarios:
        for rows in (_md_rows(texts["report.md"], s["scenario"]),
                     _html_rows(texts["report.html"], s["scenario"])):  # fmt: skip
            assert {r[0] for r in rows} == PLAN_TESTS, s["scenario"]
            for name, status, _severity, coverage in rows:
                assert status.startswith(STATUSES) and coverage, (s["scenario"], name)
                if status == "PASS":
                    assert coverage.split(" ")[0] not in ("0", "none"), (s["scenario"], name)


def test_the_report_matches_an_independent_analysis(full):
    # one scenario analysed again here, apart from the demo: names, statuses and coverage
    from refute.packs.tess.synthetic import analyze_scenario_seed

    result, _, _ = full
    analysis = analyze_scenario_seed(("eb_odd_even", demo.DEFAULT_SEED))
    expected = [
        [t.name, demo.shown_status({"status": t.status.value, "coverage": t.coverage}),
         t.severity.value, _coverage_cell(t)]
        for t in analysis.tests
    ]  # fmt: skip
    texts = _texts(result)
    assert _md_rows(texts["report.md"], "eb_odd_even") == expected
    assert _html_rows(texts["report.html"], "eb_odd_even") == expected
    reported = next(s for s in result.scenarios if s["scenario"] == "eb_odd_even")
    assert reported["class"] == analysis.verdict
    assert reported["found"]["period_days"] == analysis.search.candidate.period
    assert reported["tested"]["period_days"] == analysis.gauntlet.candidate.period


def test_zero_coverage_is_shown_inconclusive_whatever_was_recorded():
    assert demo.shown_status({"status": "PASS", "coverage": 0}).startswith("INCONCLUSIVE")
    assert demo.shown_status({"status": "PASS", "coverage": None}).startswith("INCONCLUSIVE")
    assert demo.shown_status({"status": "FAIL", "coverage": 0}) == (
        "INCONCLUSIVE (zero coverage; recorded FAIL)"
    )
    assert demo.shown_status({"status": "INCONCLUSIVE", "coverage": 0}) == "INCONCLUSIVE"
    assert demo.shown_status({"status": "PASS", "coverage": 3}) == "PASS"
    assert demo.shown_status({"status": "FAIL", "coverage": 3}) == "FAIL"


def test_no_output_says_a_forbidden_word(full):
    assert demo.FORBIDDEN_WORDS == WORDS
    result, _, _ = full
    for where, text in _texts(result).items():
        _no_word(text, where)


def test_the_labels_are_in_every_output(full):
    result, _, _ = full
    for where, text in _texts(result).items():
        low = text.lower()
        assert "exploratory" in low, where
        assert "synthetic demonstration" in low, where
        assert "method_status: not_validated" in low, where
        assert "not a verdict on any real star" in low, where
        assert "fast_plan_dict()" in text, where
    # the noise control carries no signal, and the header says so
    assert "one (noise) carries none" in _texts(result)["report.md"]


# --- the command, with the scenarios replaced by canned summaries (fast) -------------------------


def _canned(task):
    name, seed, _out = task
    return {
        "scenario": name,
        "seed": seed,
        "injected": demo.INJECTED[name],
        "found": None,
        "tested": None,
        "tests": [
            {
                "name": "snr",
                "status": "PASS",
                "severity": "gate",
                "coverage": 4,
                "coverage_unit": "transits",
            }
        ],  # fmt: skip
        "class": "INCONCLUSIVE",
        "reason": "r",
        "plot": f"{name}/plots/full.png",
    }


@pytest.fixture
def canned(monkeypatch):
    monkeypatch.setattr(demo, "run_scenario", _canned)
    monkeypatch.setenv("REFUTE_WORKERS", "1")


def test_a_mismatch_prints_demo_mismatch_and_exits_1(canned, tmp_path):
    res = CliRunner().invoke(app, ["demo", "--out", str(tmp_path / "o")])
    assert res.exit_code == 1, res.output
    assert "DEMO MISMATCH: planet: expected SURVIVED, got INCONCLUSIVE" in res.output
    assert "DEMO MISMATCH" in (tmp_path / "o" / "report.md").read_text("utf-8")
    _no_word(res.output, "mismatch output")


def test_matching_expectations_exit_0(canned, tmp_path, monkeypatch):
    spec = demo.load_expected()
    spec["classes"] = dict.fromkeys(demo.SCENARIOS, "INCONCLUSIVE")
    path = tmp_path / "expected.json"
    path.write_text(json.dumps(spec), "utf-8")
    monkeypatch.setattr(demo, "EXPECTED_FILE", path)
    res = CliRunner().invoke(app, ["demo", "--out", str(tmp_path / "o")])
    assert res.exit_code == 0, res.output
    assert "DEMO OK: 5 of 5" in res.output


def test_expectations_for_another_seed_or_plan_are_refused(canned, tmp_path, monkeypatch):
    spec = demo.load_expected()
    spec["seed"] = 4
    path = tmp_path / "expected.json"
    path.write_text(json.dumps(spec), "utf-8")
    monkeypatch.setattr(demo, "EXPECTED_FILE", path)
    res = CliRunner().invoke(app, ["demo", "--out", str(tmp_path / "o")])
    assert res.exit_code == 2
    assert not (tmp_path / "o").exists()


def test_another_seed_does_not_check_expectations(canned, tmp_path):
    res = CliRunner().invoke(app, ["demo", "--out", str(tmp_path / "o"), "--seed", "7"])
    assert res.exit_code == 0, res.output
    assert "expectations not checked: seed 7" in res.output
    assert "DEMO MISMATCH" not in res.output


def test_a_negative_seed_is_a_usage_error(canned, tmp_path):
    res = CliRunner().invoke(app, ["demo", "--out", str(tmp_path / "o"), "--seed", "-1"])
    assert res.exit_code == 2
    assert not (tmp_path / "o").exists()


def test_a_non_empty_output_folder_is_refused(canned, tmp_path):
    (tmp_path / "o").mkdir()
    (tmp_path / "o" / "keep.txt").write_text("keep", "utf-8")
    res = CliRunner().invoke(app, ["demo", "--out", str(tmp_path / "o")])
    assert res.exit_code == 2
    assert sorted(p.name for p in (tmp_path / "o").iterdir()) == ["keep.txt"]


def test_an_output_folder_whose_parent_is_missing_is_refused(canned, tmp_path):
    res = CliRunner().invoke(app, ["demo", "--out", str(tmp_path / "missing" / "o")])
    assert res.exit_code == 2
    assert not (tmp_path / "missing").exists()


def test_at_most_two_workers_and_the_plot_cache_under_out(monkeypatch, tmp_path):
    seen = {}

    import os

    import matplotlib

    before = (matplotlib.get_cachedir, matplotlib.get_configdir)

    def fake(fn, tasks, workers):
        seen["workers"] = workers
        seen["mpl"] = os.environ.get("MPLCONFIGDIR")
        # in this process too, where matplotlib was imported before the run
        seen["cachedir"] = matplotlib.get_cachedir()
        seen["configdir"] = matplotlib.get_configdir()
        return [_canned(t) for t in tasks]

    monkeypatch.setattr("refute.core.runner.run_processes", fake)
    monkeypatch.delenv("MPLCONFIGDIR", raising=False)
    demo.run_demo(tmp_path / "a", workers=16)
    folder = str((tmp_path / "a" / ".matplotlib").absolute())
    assert seen["workers"] == demo.MAX_WORKERS == 2
    assert seen["mpl"] == seen["cachedir"] == seen["configdir"] == folder
    assert "MPLCONFIGDIR" not in os.environ  # restored
    assert (matplotlib.get_cachedir, matplotlib.get_configdir) == before


def test_the_expectation_file_names_the_five_scenarios():
    spec = demo.load_expected()
    assert spec["schema"] == "refute-demo-expected-1"
    assert set(spec["classes"]) == set(demo.SCENARIOS) == set(spec["sources"])
    assert set(demo.INJECTED) == set(demo.SCENARIOS)
