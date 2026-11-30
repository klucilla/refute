"""scripts/lane.py and the lane check of scripts/commit_checked.py (Process diet 3, #218 comment
7293536206; CLAUDE.md, "Two lanes"). No network: the issue comment of the tree check is a fake
reader; the git tests work in new repositories in temporary folders."""

from __future__ import annotations

import importlib.util
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "commit_checked.py"
_spec = importlib.util.spec_from_file_location("lane", ROOT / "scripts" / "lane.py")
lane = importlib.util.module_from_spec(_spec)
sys.modules["lane"] = lane
_spec.loader.exec_module(lane)

TREE = "a" * 40
SHA = "b" * 40


# --- the lists are the text of CLAUDE.md ----------------------------------------------------------


def two_lanes_section() -> str:
    text = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    start = text.index("\n## Two lanes\n")
    end = text.index("\n## ", start + 1)
    return text[start:end]


@pytest.mark.parametrize("name", ["free", "phase", "guarded"])
def test_rule_text_equals_claude_md(name: str) -> None:
    lines = [x for x in two_lanes_section().splitlines() if x.startswith(f"- **{name}:** ")]
    assert len(lines) == 1
    assert lines[0][len(f"- **{name}:** ") :] == lane.RULE_TEXT[name]


def test_every_named_path_has_a_pattern_and_back() -> None:
    named = set()
    for text in lane.RULE_TEXT.values():
        named |= set(re.findall(r"`([^`]+)`", text))
    patterns = set(lane.PHASE_NAMED) | set(lane.GUARDED_NAMED) | set(lane.FREE_NAMED)
    # names that are not path patterns: a class, a suffix, a list and the file that holds it
    words = {"phase", ".py", "RECORDED_VALUE_TESTS", "scripts/ci_plan.py"}
    assert named == patterns | set(lane.CONDITIONAL_FOLDERS) | words


def test_recorded_value_tests_are_read_from_ci_plan() -> None:
    values = lane.recorded_value_tests()
    assert values and all(v.startswith("tests/") for v in values)
    for v in values:
        assert lane.classify(v, "M") == "phase"


# --- classes -------------------------------------------------------------------------------

CASES = [
    # free
    ("src/refute/cli.py", "M", "free"),
    ("src/refute/packs/tess/plots.py", "M", "free"),
    ("src/refute/experimental/x.py", "A", "free"),
    ("tests/test_new_thing.py", "A", "free"),
    ("tests/test_cli.py", "M", "free"),
    ("scripts/new_tool.py", "A", "free"),
    ("docs/cli.md", "M", "free"),
    ("docs/testing/a.md", "M", "free"),
    ("docs/maintenance/new.md", "A", "free"),
    ("docs/backlog/x.md", "D", "free"),
    ("docs/engineering/log.jsonl", "M", "free"),
    ("CHANGELOG.md", "M", "free"),
    ("docs/plans/new-plan.md", "A", "free"),
    # phase
    ("src/refute/core/verdict.py", "M", "phase"),
    ("src/refute/packs/tess/gauntlet.py", "A", "phase"),
    ("calibration/OPEN-LOCKS.json", "M", "phase"),
    ("docs/validation/v0.5.14/x.md", "A", "phase"),
    ("docs/gates/x.md", "A", "phase"),
    ("docs/reports/x.md", "M", "phase"),
    ("docs/plans/process-diet-3-final.md", "M", "phase"),
    ("docs/plans/old.md", "D", "phase"),
    ("tests/fixtures/a.json", "A", "phase"),
    ("tests/v0513_sc3_golden.json", "M", "phase"),
    ("tests/baseline_code_v05.py", "M", "phase"),
    ("tests/test_v0511_identity.py", "M", "phase"),
    ("tests/test_lock_compat.py", "M", "phase"),
    ("tests/test_canonical_lock.py", "M", "phase"),
    ("tests/test_codehash.py", "M", "phase"),
    ("tests/test_holdout_reveal.py", "A", "phase"),
    ("scripts/verify_locked_tags.py", "M", "phase"),
    ("scripts/lock_compat_snapshot.py", "M", "phase"),
    # guarded
    ("src/refute/__init__.py", "M", "guarded"),
    ("pyproject.toml", "M", "guarded"),
    ("uv.lock", "M", "guarded"),
    (".github/workflows/ci.yml", "M", "guarded"),
    (".claude/settings.json", "M", "guarded"),
    (".gitattributes", "M", "guarded"),
    (".python-version", "M", "guarded"),
    (".pre-commit-config.yaml", "M", "guarded"),
    ("scripts/lane.py", "M", "guarded"),
    ("scripts/lane.py", "A", "guarded"),
    ("scripts/ci_plan.py", "M", "guarded"),
    ("scripts/commit_checked.py", "M", "guarded"),
    ("tests/conftest.py", "M", "guarded"),
    ("tests/test_lane.py", "A", "guarded"),
    ("tests/test_command_guard.py", "M", "guarded"),
    ("tests/test_commit_checked.py", "M", "guarded"),
    ("tests/test_ci_evidence.py", "M", "guarded"),
    ("tests/vm/test_x.py", "A", "guarded"),
    ("tests/test_cli.py", "D", "guarded"),
    ("scripts/run_tests_affinity.ps1", "M", "guarded"),
    ("scripts/vm/new.sh", "A", "guarded"),
    ("docs/maintenance/old.md", "M", "guarded"),
    ("README.md", "M", "guarded"),
    ("README.pypi.md", "M", "guarded"),
    ("CITATION.cff", "M", "guarded"),
    (".zenodo.json", "M", "guarded"),
    ("LICENSE", "M", "guarded"),
    ("docs/sources/x.md", "A", "guarded"),
    ("CLAUDE.md", "M", "guarded"),
    ("ROADMAP.md", "M", "guarded"),
    ("docs/STATUS.md", "M", "guarded"),  # no pattern
    ("anything/else.txt", "A", "guarded"),
    # an error gives phase
    ("CLAUDE.md", "X", "phase"),
]


@pytest.mark.parametrize(("path", "status", "expected"), CASES)
def test_classify(path: str, status: str, expected: str) -> None:
    assert lane.classify(path, status) == expected


def test_classify_error_gives_phase(monkeypatch: pytest.MonkeyPatch) -> None:
    def boom() -> tuple[str, ...]:
        raise OSError("unreadable")

    monkeypatch.setattr(lane, "recorded_value_tests", boom)
    assert lane.classify("README.md", "M") == "phase"


# --- "a phase is open": the two forms -------------------------------------------------------------

OPEN_FORM = (
    "# Refute Roadmap\n\n## Current phase\n\n"
    "**v0.5.14 The F1 real-noise finding: research note and data record.** Open since\n"
    "2026-11-30T20:52:48Z, the timestamp of the maintainer's approval\n"
)
CLOSED_FORM = (
    "# Refute Roadmap\n\n## Current phase\n\n"
    "**No phase is open.** v0.5.14 closed on 2026-11-30 (record below).\n"
)


def test_phase_open_forms() -> None:
    assert lane.phase_open(OPEN_FORM) is True
    assert lane.phase_open(CLOSED_FORM) is False
    assert lane.phase_open("## Current phase\n\nSomething else.\n") is None
    assert lane.phase_open("no heading") is None
    assert lane.phase_open(None) is None


def test_phase_open_forms_of_this_repository() -> None:
    assert lane.phase_open((ROOT / "ROADMAP.md").read_text(encoding="utf-8")) in (True, False)


# --- conditions per path ------------------------------------------------------------------------


def change(paths, message="x\n", phase_open=False, locks=(), **kw) -> object:
    return lane.Change(
        paths=list(paths), message=message, phase_open=phase_open, locks=list(locks), **kw
    )


def test_free_passes_alone() -> None:
    assert lane.check(change([("docs/cli.md", "M")])) == []


def test_guarded_needs_the_trailer() -> None:
    assert lane.check(change([("ROADMAP.md", "M")]))
    ok = change([("ROADMAP.md", "M")], message="x\n\nLane-Approval: 123\n")
    assert lane.check(ok) == []


def test_conditions_add_up_per_path() -> None:
    # a phase path does not excuse a guarded one (K3)
    c = change([("ROADMAP.md", "M"), ("docs/validation/x.md", "A")], phase_open=True)
    assert any("Lane-Approval" in p for p in lane.check(c))


def test_phase_needs_an_open_phase() -> None:
    assert lane.check(change([("docs/validation/x.md", "A")], phase_open=False))
    assert lane.check(change([("docs/validation/x.md", "A")], phase_open=True)) == []
    assert lane.check(change([("docs/validation/x.md", "A")], phase_open=None))


def test_modified_plan_outside_a_phase_needs_the_trailer() -> None:
    c = change([("docs/plans/a.md", "M")], phase_open=False)
    assert lane.check(c)
    c.message = "x\n\nLane-Approval: 5\n"
    assert lane.check(c) == []
    # a deleted plan is not covered by that exception
    d = change([("docs/plans/a.md", "D")], message="x\n\nLane-Approval: 5\n")
    assert lane.check(d)


def test_open_locks_block_code_changes() -> None:
    c = change([("src/refute/cli.py", "M")], locks=["claim-1"])
    assert any("open lock" in p for p in lane.check(c))
    c.message = "x\n\nOpen-Lock: claim-2\n"
    assert any("open lock" in p for p in lane.check(c))
    c.message = "x\n\nOpen-Lock: claim-1\n"
    assert lane.check(c) == []
    for path in ("pyproject.toml", "uv.lock"):
        d = change([(path, "M")], message="x\n\nLane-Approval: 1\n", locks=["claim-1"])
        assert any("open lock" in p for p in lane.check(d))
    # no open lock: nothing to block
    assert lane.check(change([("src/refute/cli.py", "M")])) == []


def test_open_locks_file_format() -> None:
    assert lane.open_locks("[]") == []
    assert lane.open_locks('["claim-1"]') == ["claim-1"]
    assert lane.open_locks(None) == []
    with pytest.raises(ValueError):
        lane.open_locks('{"claim": 1}')
    with pytest.raises(ValueError):
        lane.open_locks('[""]')


def test_engineering_log_is_append_only() -> None:
    p = [("docs/engineering/log.jsonl", "M")]
    assert lane.check(change(p, log_old=b"a\n", log_new=b"a\nb\n")) == []
    assert lane.check(change(p, log_old=b"a\n", log_new=b"b\n"))
    assert lane.check(change([("docs/engineering/log.jsonl", "D")], log_old=b"a\n", log_new=None))
    assert lane.check(change([("docs/engineering/log.jsonl", "A")], log_new=b"a\n")) == []


# --- the tree check -------------------------------------------------------------------------------


def reader(body: str, login: str = "klucilla", edited: bool = False):
    def read(cid: str) -> dict:
        return {
            "user": {"login": login},
            "body": body,
            "created_at": "2026-12-01T00:00:00Z",
            "updated_at": "2026-12-01T00:00:01Z" if edited else "2026-12-01T00:00:00Z",
        }

    return read


def guarded_change(**kw) -> object:
    return change([("ROADMAP.md", "M")], message="x\n\nLane-Approval: 42\n", tree=TREE, **kw)


def test_tree_check_passes_on_the_approved_tree() -> None:
    assert lane.check(guarded_change(), reader(f"APPROVE tree {TREE}")) == []


def test_tree_check_fails() -> None:
    assert lane.check(guarded_change(), reader("APPROVE tree " + "c" * 40))
    assert lane.check(guarded_change(), reader(f"tree {TREE}", login="someone"))
    assert lane.check(guarded_change(), reader(f"tree {TREE}", edited=True))
    assert lane.check(guarded_change(), None)  # no token: cannot run

    def broken(cid: str) -> dict:
        raise OSError("no network")

    assert lane.check(guarded_change(), broken)


def test_tree_check_not_applied_in_an_open_phase() -> None:
    # section 2.1: in a commit of an open phase, the trailer may cite a phase approval
    assert lane.check(guarded_change(phase_open=True), reader("charter approved")) == []


# --- git: commits, renames, in force ------------------------------------------------------------


def git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=False)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    path = tmp_path / "repo"
    path.mkdir()
    for args in (
        ("init", "-q"),
        ("config", "user.name", "test"),
        ("config", "user.email", "test@example.invalid"),
        ("config", "commit.gpgsign", "false"),
    ):
        assert git(path, *args).returncode == 0
    (path / "pyproject.toml").write_text("[tool.ruff]\nline-length = 100\n", encoding="utf-8")
    (path / "ROADMAP.md").write_text(CLOSED_FORM, encoding="utf-8")
    (path / "docs").mkdir()
    (path / "docs" / "cli.md").write_text("cli\n", encoding="utf-8")
    assert git(path, "add", ".").returncode == 0
    assert git(path, "commit", "-q", "-m", "base").returncode == 0
    return path


def put_in_force(repo: Path) -> None:
    (repo / "ROADMAP.md").write_text(
        CLOSED_FORM + f"\nThe lanes in force: lanes in force from `{SHA}`.\n", encoding="utf-8"
    )
    assert git(repo, "add", "ROADMAP.md").returncode == 0
    assert git(repo, "commit", "-q", "-m", "in force").returncode == 0


def test_commit_change_rename_gives_both_names(repo: Path) -> None:
    assert git(repo, "mv", "docs/cli.md", "docs/cli-renamed.md").returncode == 0
    assert git(repo, "commit", "-q", "-m", "rename").returncode == 0
    sha = git(repo, "rev-parse", "HEAD").stdout.strip()
    c, forced = lane.commit_change(sha, repo)
    assert ("docs/cli.md", "D") in c.paths and ("docs/cli-renamed.md", "A") in c.paths
    assert forced is False
    assert c.phase_open is False
    assert c.tree == git(repo, "rev-parse", "HEAD^{tree}").stdout.strip()


def test_in_force_is_read_from_the_parent(repo: Path) -> None:
    put_in_force(repo)
    sha = git(repo, "rev-parse", "HEAD").stdout.strip()
    _, forced = lane.commit_change(sha, repo)
    assert forced is False  # the commit that records it is not checked
    (repo / "docs" / "cli.md").write_text("cli 2\n", encoding="utf-8")
    assert git(repo, "commit", "-q", "-am", "free change").returncode == 0
    sha = git(repo, "rev-parse", "HEAD").stdout.strip()
    result = lane.check_commit(sha, None, repo)
    assert result["in_force"] is True and result["problems"] == []


def test_check_commit_reports_a_guarded_change(repo: Path) -> None:
    put_in_force(repo)
    (repo / "README.md").write_text("readme\n", encoding="utf-8")
    assert git(repo, "add", "README.md").returncode == 0
    assert git(repo, "commit", "-q", "-m", "readme").returncode == 0
    sha = git(repo, "rev-parse", "HEAD").stdout.strip()
    result = lane.check_commit(sha, None, repo)
    assert result["in_force"] and result["problems"]


# --- the commit-time check (scripts/commit_checked.py) -------------------------------------------


def commit(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args], cwd=repo, capture_output=True, text=True, check=False
    )


def test_hook_not_in_force_refuses_nothing(repo: Path) -> None:
    (repo / "README.md").write_text("readme\n", encoding="utf-8")
    assert git(repo, "add", "README.md").returncode == 0
    out = commit(repo, "-m", "readme")
    assert out.returncode == 0, out.stderr
    assert "not in force" in out.stdout


def test_hook_refuses_a_guarded_path_without_the_trailer(repo: Path) -> None:
    put_in_force(repo)
    (repo / "README.md").write_text("readme\n", encoding="utf-8")
    assert git(repo, "add", "README.md").returncode == 0
    out = commit(repo, "-m", "readme")
    assert out.returncode == 2
    assert "Lane-Approval" in out.stderr
    out = commit(repo, "-m", "readme\n\nLane-Approval: 7\n")
    assert out.returncode == 0, out.stderr
    assert "lane check passed" in out.stdout


def test_hook_refuses_a_phase_path_outside_a_phase(repo: Path) -> None:
    put_in_force(repo)
    (repo / "docs" / "validation").mkdir()
    (repo / "docs" / "validation" / "x.md").write_text("x\n", encoding="utf-8")
    assert git(repo, "add", "docs/validation/x.md").returncode == 0
    out = commit(repo, "-m", "record")
    assert out.returncode == 2
    assert "no phase is open" in out.stderr


def test_hook_passes_a_free_change(repo: Path) -> None:
    put_in_force(repo)
    (repo / "docs" / "cli.md").write_text("cli 3\n", encoding="utf-8")
    assert git(repo, "add", "docs/cli.md").returncode == 0
    out = commit(repo, "-m", "docs")
    assert out.returncode == 0, out.stderr


def test_hook_refuses_a_rewritten_engineering_log(repo: Path) -> None:
    put_in_force(repo)
    log = repo / "docs" / "engineering" / "log.jsonl"
    log.parent.mkdir(parents=True)
    log.write_text('{"a": 1}\n', encoding="utf-8")
    assert git(repo, "add", str(log.relative_to(repo))).returncode == 0
    assert commit(repo, "-m", "log 1").returncode == 0
    log.write_text('{"b": 2}\n', encoding="utf-8")
    assert git(repo, "add", str(log.relative_to(repo))).returncode == 0
    out = commit(repo, "-m", "log 2")
    assert out.returncode == 2
    assert "prefix" in out.stderr


def test_this_repository_starts_with_no_open_lock() -> None:
    assert lane.open_locks((ROOT / lane.OPEN_LOCKS).read_text(encoding="utf-8")) == []
