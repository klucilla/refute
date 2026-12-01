"""scripts/lane.py and the lane check of scripts/commit_checked.py (Process diet 3, #218 comments
7293536206 and 7296319123; CLAUDE.md, "Two lanes"). No network: the issue comment is a fake
reader; the git tests work in new repositories in temporary folders. Each case the round's Codex
review reproduced (docs/plans/process-diet-3-impl/codex-round/answer.md) has a regression test,
marked "regression"."""

from __future__ import annotations

import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "commit_checked.py"
LANE = ROOT / "scripts" / "lane.py"
_spec = importlib.util.spec_from_file_location("lane", LANE)
lane = importlib.util.module_from_spec(_spec)
sys.modules["lane"] = lane
_spec.loader.exec_module(lane)

TREE = "a" * 40
ADOPTION_COMMIT = "60977a697a24dd05c94bce933fe5664450aed1e0"  # commit 2 of block CD

OPEN_FORM = (
    "# Refute Roadmap\n\n## Current phase\n\n"
    "**v0.5.14 The F1 real-noise finding: research note and data record.** Open since\n"
    "2026-11-30T20:52:48Z, the timestamp of the maintainer's approval\n"
    "([#218, comment 7291597965](https://github.com/klucilla/refute/issues/218#issuecomment-7291597965)),\n"
    "under the charter.\n"
)
CLOSED_FORM = (
    "# Refute Roadmap\n\n## Current phase\n\n"
    "**No phase is open.** v0.5.14 closed on 2026-11-30 (record below).\n"
)


# --- the lists are the text of CLAUDE.md, class by class ----------------------------------------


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


@pytest.mark.parametrize("name", ["free", "phase", "guarded"])
def test_named_paths_match_by_class(name: str) -> None:
    # regression: the comparison is per class, so a pattern moved between classes is caught
    named = set(re.findall(r"`([^`]+)`", lane.RULE_TEXT[name]))
    expected = set(lane.NAMED[name]) | set(lane.CONDITIONAL[name]) | set(lane.WORDS[name])
    assert named == expected


def test_each_named_pattern_gives_its_class() -> None:
    for name, patterns in lane.NAMED.items():
        for pattern in patterns:
            example = pattern.replace("/**", "/x/y.py").replace("*", "x")
            if name == "free" and example.startswith("docs/"):
                status = "A"
            else:
                status = "M"
            assert lane.classify(example, status) == name, (pattern, example)


# --- classes ------------------------------------------------------------------------------------

CASES = [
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
    ("src/refute/core/verdict.py", "M", "phase"),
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
    ("tests/test_holdout_reveal.py", "A", "phase"),
    ("scripts/verify_locked_tags.py", "M", "phase"),
    ("scripts/lock_compat_snapshot.py", "M", "phase"),
    ("src/refute/__init__.py", "M", "guarded"),
    ("pyproject.toml", "M", "guarded"),
    (".github/workflows/ci.yml", "M", "guarded"),
    ("scripts/lane.py", "A", "guarded"),
    ("scripts/ci_plan.py", "M", "guarded"),
    ("tests/test_lane.py", "A", "guarded"),
    ("tests/vm/test_x.py", "A", "guarded"),
    ("tests/test_cli.py", "D", "guarded"),
    ("scripts/run_tests_affinity.ps1", "M", "guarded"),
    ("scripts/vm/new.sh", "A", "guarded"),
    ("docs/maintenance/old.md", "M", "guarded"),
    ("README.pypi.md", "M", "guarded"),
    ("CLAUDE.md", "M", "guarded"),
    ("ROADMAP.md", "M", "guarded"),
    ("docs/STATUS.md", "M", "guarded"),
    # regression: '*' never crosses '/'
    ("tests/test_lane/helpers.py", "A", "free"),
    ("tests/test_ci_x/helpers.py", "M", "free"),
    ("scripts/ci_x/tool.py", "A", "free"),
    ("tests/test_holdout/helpers.py", "A", "free"),
    ("README/notes.md", "A", "guarded"),
    # regression: a rename keeps its status; a renamed test file is guarded
    ("tests/test_x.py", "RN", "guarded"),
    ("tests/test_x.py", "RO", "guarded"),
    ("docs/cli.md", "RO", "free"),
    ("docs/plans/a.md", "RO", "phase"),
    ("docs/plans/b.md", "RN", "free"),
    # regression: a backslash is a character of the name, never a separator
    ("src\\refute\\cli.py", "A", "guarded"),
    ("docs\\validation\\x.md", "A", "guarded"),
]


@pytest.mark.parametrize(("path", "status", "expected"), CASES)
def test_classify(path: str, status: str, expected: str) -> None:
    assert lane.classify(path, status) == expected


def test_unknown_status_is_an_error_that_fails() -> None:
    with pytest.raises(lane.LaneError):
        lane.classify("CLAUDE.md", "X")
    c = change([("docs/validation/x.md", "X")], parent_open=True, own_open=True)
    assert lane.check(c, None)["problems"]  # regression: an error never passes as phase


def test_strictest_class_is_reported() -> None:
    c = change([("docs/cli.md", "M"), ("ROADMAP.md", "M")], message=approved(5))
    assert lane.check(c, reader(f"LANE-APPROVAL {TREE}"))["strictest"] == "guarded"


# --- the recorded-value list comes from the snapshots -------------------------------------------

CI_PLAN = 'X = 1\nRECORDED_VALUE_TESTS = (\n    "tests/test_ml_schema.py",\n)\n'
CI_PLAN_MORE = CI_PLAN.replace(")\n", '    "tests/test_new_golden.py",\n)\n')


def test_recorded_value_list_is_read_from_the_snapshot() -> None:
    # regression: membership comes from the change's own snapshots, not the checkout
    assert lane.recorded_value_tests(CI_PLAN) == {"tests/test_ml_schema.py"}
    assert lane.recorded_value_tests(None) == frozenset()
    with pytest.raises(lane.LaneError):
        lane.recorded_value_tests("nothing here")
    c = change([("tests/test_new_golden.py", "M")], ci_plan_old=CI_PLAN, ci_plan_new=CI_PLAN_MORE)
    result = lane.check(c, None)
    assert ["tests/test_new_golden.py", "M", "phase"] in result["classes"]
    assert result["problems"]  # phase with no phase open


def test_recorded_values_of_this_repository() -> None:
    text = (ROOT / "scripts" / "ci_plan.py").read_text(encoding="utf-8")
    values = lane.recorded_value_tests(text)
    assert values and all(lane.classify(v, "M", values) == "phase" for v in values)


# --- "a phase is open": the two forms -----------------------------------------------------------


def test_phase_state_forms() -> None:
    s = lane.phase_state(OPEN_FORM)
    assert s.open and s.issue == 218 and s.since == "2026-11-30T20:52:48Z"
    assert lane.phase_state(CLOSED_FORM).open is False


@pytest.mark.parametrize(
    "text",
    [
        # regression: an incomplete open line
        "## Current phase\n\n**Proposed phase** Open since\n",
        "## Current phase\n\n**v0.6 Next.** Open since soon\n",
        "## Current phase\n\n**v0.6 Next.** Open since 2026-12-01T00:00:00Z, no issue link.\n",
        "## Current phase\n\nSomething else.\n",
        "no heading at all\n",
    ],
)
def test_phase_state_rejects(text: str) -> None:
    with pytest.raises(lane.LaneError):
        lane.phase_state(text)


def test_phase_state_missing_file() -> None:
    with pytest.raises(lane.LaneError):
        lane.phase_state(None)


def test_this_repository_roadmap_parses() -> None:
    lane.phase_state((ROOT / "ROADMAP.md").read_text(encoding="utf-8"))


def test_a_malformed_snapshot_is_not_masked() -> None:
    # regression: an open parent does not hide a malformed commit snapshot
    c = change([("docs/validation/x.md", "A")], parent_open=True)
    c.own.roadmap = "## Current phase\n\n**Proposed phase** Open since\n"
    assert any("neither form" in p for p in lane.check(c, None)["problems"])


# --- the final trailer block --------------------------------------------------------------------


def test_trailers_are_read_from_the_final_block_only() -> None:
    assert lane.trailers("subject\n\nbody\n\nLane-Approval: 5\nCo-Authored-By: x <y>\n") == [
        ("Lane-Approval", "5"),
        ("Co-Authored-By", "x <y>"),
    ]
    assert lane.trailers("Lane-Approval: 5\n") == []  # the subject alone
    assert lane.trailers("s\n\nLane-Approval: 5\nnot a trailer\n") == []


def test_trailer_in_prose_is_not_read() -> None:
    # regression: 'Lane-Approval: 5' inside a body paragraph does not count
    msg = "subject\n\nLane-Approval: 5\nas discussed above.\n\nCo-Authored-By: x <y>\n"
    c = change([("ROADMAP.md", "M")], message=msg)
    assert any("exactly once" in p for p in lane.check(c, reader("x"))["problems"])


def test_approval_exactly_once() -> None:
    c = change([("ROADMAP.md", "M")], message="s\n\nLane-Approval: 5\nLane-Approval: 6\n")
    assert any("exactly once" in p for p in lane.check(c, reader("x"))["problems"])


# --- D1: the approval comment -------------------------------------------------------------------


def approved(cid: int) -> str:
    return f"subject\n\nbody\n\nLane-Approval: {cid}\n"


def reader(
    first_line: str, login="klucilla", edited=False, issue=218, created="2026-12-01T00:00:00Z"
):
    calls: list[str] = []

    def read(cid: str) -> dict:
        calls.append(cid)
        return {
            "user": {"login": login},
            "body": first_line + "\n\nmore text\n",
            "created_at": created,
            "updated_at": "2026-12-01T00:00:09Z" if edited else created,
            "issue_url": f"https://api.github.com/repos/klucilla/refute/issues/{issue}",
        }

    read.calls = calls  # type: ignore[attr-defined]
    return read


def test_outside_a_phase_the_exact_tree_line_passes() -> None:
    c = change([("ROADMAP.md", "M")], message=approved(42))
    assert lane.check(c, reader(f"LANE-APPROVAL {TREE}"))["problems"] == []


@pytest.mark.parametrize(
    ("kw", "word"),
    [
        ({"first_line": f"I reject tree {TREE}"}, "first line"),  # regression: a rejection
        ({"first_line": f"LANE-APPROVAL {'c' * 40}"}, "first line"),
        ({"first_line": f"LANE-APPROVAL {TREE} please"}, "first line"),
        ({"first_line": f"LANE-APPROVAL {TREE}", "login": "someone"}, "maintainer"),
        ({"first_line": f"LANE-APPROVAL {TREE}", "edited": True}, "edited"),
        ({"first_line": f"LANE-APPROVAL {TREE}", "issue": 59}, "#218"),
    ],
)
def test_outside_a_phase_mismatches_fail(kw: dict, word: str) -> None:
    c = change([("ROADMAP.md", "M")], message=approved(42))
    first = kw.pop("first_line")
    problems = lane.check(c, reader(first, **kw))["problems"]
    assert any(word in p for p in problems), problems


def test_missing_token_or_api_error_fails() -> None:
    c = change([("ROADMAP.md", "M")], message=approved(42))
    assert lane.check(c, None)["problems"]

    def broken(cid: str) -> dict:
        raise OSError("no network")

    assert lane.check(c, broken)["problems"]


def test_in_an_open_phase_a_token_line_in_the_phase_issue_passes() -> None:
    c = change([("ROADMAP.md", "M")], message=approved(7), parent_open=True, own_open=True)
    r = reader(f"APPROVE-V0515-STOP1 {'d' * 40}", created="2026-12-01T10:00:00Z")
    assert lane.check(c, r)["problems"] == []


@pytest.mark.parametrize(
    "kw",
    [
        {"created": "2026-11-30T20:00:00Z"},  # before the phase opened
        {"issue": 59},  # not the phase's issue
        {"edited": True},
        {"login": "someone"},
    ],
)
def test_in_an_open_phase_mismatches_fail(kw: dict) -> None:
    c = change([("ROADMAP.md", "M")], message=approved(7), parent_open=True, own_open=True)
    kw.setdefault("created", "2026-12-01T10:00:00Z")
    assert lane.check(c, reader(f"APPROVE {'d' * 40}", **kw))["problems"]
    assert lane.check(c, reader("approved, thanks", created="2026-12-01T10:00:00Z"))["problems"]


def test_the_comment_is_read_only_when_a_path_needs_approval() -> None:
    r = reader("whatever")
    c = change([("docs/cli.md", "M")], message=approved(9))
    assert lane.check(c, r)["problems"] == []
    assert r.calls == []


# --- phase paths and the docs/plans exception ---------------------------------------------------


def test_phase_needs_an_open_phase() -> None:
    assert lane.check(change([("docs/validation/x.md", "A")]), None)["problems"]
    c = change([("docs/validation/x.md", "A")], parent_open=True, own_open=True)
    assert lane.check(c, None)["problems"] == []


def test_opening_and_closing_commits_are_in_a_phase() -> None:
    assert (
        lane.check(change([("docs/validation/x.md", "A")], own_open=True), None)["problems"] == []
    )
    assert (
        lane.check(change([("docs/validation/x.md", "A")], parent_open=True), None)["problems"]
        == []
    )


def test_modified_plan_outside_a_phase_needs_an_approval() -> None:
    c = change([("docs/plans/a.md", "M")])
    assert lane.check(c, None)["problems"]
    c.message = approved(5)
    assert lane.check(c, reader(f"LANE-APPROVAL {TREE}"))["problems"] == []
    d = change([("docs/plans/a.md", "D")], message=approved(5))
    assert lane.check(d, reader(f"LANE-APPROVAL {TREE}"))["problems"]


def test_commit_time_needs_only_the_trailer() -> None:
    c = change([("ROADMAP.md", "M")], message=approved(5))
    c.tree = ""
    assert lane.check(c, None, remote=False)["problems"] == []
    c.message = "no trailer\n"
    assert lane.check(c, None, remote=False)["problems"]


# --- D3: the lock registry ----------------------------------------------------------------------


def test_open_locks_block_code_changes() -> None:
    c = change([("src/refute/cli.py", "M")], locks_old='["claim-1"]', locks_new='["claim-1"]')
    assert any("open lock" in p for p in lane.check(c, None)["problems"])
    c.message = "s\n\nOpen-Lock: claim-1\n"
    assert lane.check(c, None)["problems"] == []
    c.message = "s\n\nOpen-Lock: claim-2\n"
    assert lane.check(c, None)["problems"]


def test_registry_deleted_or_unparsable_fails() -> None:
    # regression: deleting the registry
    assert lane.check(change([("calibration/OPEN-LOCKS.json", "D")], parent_open=True,
                             own_open=True, locks_new=None), None)["problems"]  # fmt: skip
    assert lane.check(change([("docs/cli.md", "M")], locks_new="{"), None)["problems"]
    assert lane.check(change([("docs/cli.md", "M")], locks_new='[""]'), None)["problems"]


def test_removing_a_claim_needs_its_open_lock_trailer() -> None:
    kw = {"parent_open": True, "own_open": True, "locks_old": '["claim-1"]', "locks_new": "[]"}
    c = change([("calibration/OPEN-LOCKS.json", "M")], **kw)
    assert any("removed" in p for p in lane.check(c, None)["problems"])
    c.message = "s\n\nOpen-Lock: claim-1\n"
    assert lane.check(c, None)["problems"] == []


def test_registry_at_the_adoption_snapshot_is_empty() -> None:
    # the "[]" assertion is pinned to the adoption snapshot (commit 2 of block CD), not the live
    # file, so a legitimate lock later does not fail this test
    out = subprocess.run(
        ["git", "show", f"{ADOPTION_COMMIT}:calibration/OPEN-LOCKS.json"],
        cwd=ROOT, capture_output=True, check=False,
    )  # fmt: skip
    if out.returncode != 0:
        pytest.skip("the adoption commit is not in this clone")
    assert lane.open_locks(out.stdout.decode("utf-8")) == []


# --- the engineering log ------------------------------------------------------------------------


def test_engineering_log_is_append_only_and_regular() -> None:
    p = [("docs/engineering/log.jsonl", "M")]
    ok = change(p, log_old=("100644", b"a\n"), log_new=("100644", b"a\nb\n"))
    assert lane.check(ok, None)["problems"] == []
    assert lane.check(change(p, log_old=("100644", b"a\n"), log_new=("100644", b"b\n")), None)[
        "problems"
    ]
    # regression: the log turned into a symbolic link
    link = change(p, log_old=("100644", b""), log_new=("120000", b""))
    assert any("regular" in x for x in lane.check(link, None)["problems"])
    gone = change([("docs/engineering/log.jsonl", "D")], log_old=("100644", b"a\n"), log_new=None)
    assert lane.check(gone, None)["problems"]


# --- helpers for unit changes -------------------------------------------------------------------


def change(
    paths,
    message="subject\n",
    parent_open=False,
    own_open=False,
    locks_old="[]",
    locks_new="[]",
    log_old=None,
    log_new=None,
    ci_plan_old=None,
    ci_plan_new=None,
):
    return lane.Change(
        paths=list(paths),
        message=message,
        parent=lane.Snapshot(OPEN_FORM if parent_open else CLOSED_FORM, locks_old, log_old,
                             ci_plan_old),
        own=lane.Snapshot(OPEN_FORM if own_open else CLOSED_FORM, locks_new, log_new, ci_plan_new),
        tree=TREE,
    )  # fmt: skip


# --- git: name-status, snapshots, activation, ranges --------------------------------------------


def test_name_status_keeps_renames_and_backslashes() -> None:
    raw = b"R100\0docs/cli.md\0tests/test_x.py\0A\0a\\b.py\0C75\0x.py\0y.py\0T\0z\0"
    assert lane.name_status(raw) == [
        ("docs/cli.md", "RO"),
        ("tests/test_x.py", "RN"),
        ("a\\b.py", "A"),
        ("y.py", "A"),
        ("z", "M"),
    ]
    with pytest.raises(lane.LaneError):
        lane.name_status(b"U\0x\0")


def git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=False)


def sha(repo: Path, rev: str = "HEAD") -> str:
    return git(repo, "rev-parse", rev).stdout.strip()


def commit_all(repo: Path, message: str) -> str:
    assert git(repo, "add", "-A").returncode == 0
    out = git(repo, "commit", "-q", "-m", message)
    assert out.returncode == 0, out.stderr
    return sha(repo)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    path = tmp_path / "repo"
    path.mkdir()
    for args in (
        ("init", "-q", "-b", "main"),
        ("config", "user.name", "test"),
        ("config", "user.email", "test@example.invalid"),
        ("config", "commit.gpgsign", "false"),
        ("config", "core.autocrlf", "false"),
    ):
        assert git(path, *args).returncode == 0
    (path / "pyproject.toml").write_text("[tool.ruff]\nline-length = 100\n", encoding="utf-8")
    (path / "ROADMAP.md").write_text(CLOSED_FORM, encoding="utf-8")
    (path / "calibration").mkdir()
    (path / "calibration" / "OPEN-LOCKS.json").write_text("[]\n", encoding="utf-8")
    (path / "docs").mkdir()
    (path / "docs" / "cli.md").write_text("cli\n", encoding="utf-8")
    commit_all(path, "base")
    return path


def activate(repo: Path) -> str:
    target = sha(repo)
    (repo / "ROADMAP.md").write_text(
        CLOSED_FORM + f"\nThe lanes: lanes in force from `{target}`.\n", encoding="utf-8"
    )
    return commit_all(repo, "activate")


def test_read_path_tells_a_git_error_from_a_missing_file(repo: Path) -> None:
    # regression: a git error is never taken for an absent file
    assert lane.read_path(repo, "HEAD", "no/such/file") is None
    assert lane.read_path(repo, "HEAD", "ROADMAP.md")[0] == "100644"
    with pytest.raises(lane.LaneError):
        lane.read_path(repo, "f" * 40, "ROADMAP.md")
    with pytest.raises(lane.LaneError):
        lane.read_path(repo, "HEAD", "docs")  # a folder, not a file


def test_activation_is_read_from_the_parent_history(repo: Path) -> None:
    a = activate(repo)
    _, forced = lane.commit_change(repo, a)
    assert forced is False  # the recording commit itself is not checked
    (repo / "docs" / "cli.md").write_text("cli 2\n", encoding="utf-8")
    b = commit_all(repo, "free change")
    result = lane.check_commit(repo, b, None)
    assert result["in_force"] is True and result["problems"] == []


def test_enforcement_survives_a_deleted_marker(repo: Path) -> None:
    # regression: removing the activation record does not end enforcement
    activate(repo)
    (repo / "ROADMAP.md").write_text(CLOSED_FORM, encoding="utf-8")
    commit_all(repo, "drop the marker")
    (repo / "README.md").write_text("readme\n", encoding="utf-8")
    c = commit_all(repo, "readme")
    result = lane.check_commit(repo, c, None)
    assert result["in_force"] is True and result["problems"]


def test_an_invalid_activation_record_fails(repo: Path) -> None:
    (repo / "ROADMAP.md").write_text(
        CLOSED_FORM + f"\nlanes in force from `{'e' * 40}`.\n", encoding="utf-8"
    )
    commit_all(repo, "bad marker")
    (repo / "docs" / "cli.md").write_text("cli 2\n", encoding="utf-8")
    c = commit_all(repo, "free change")
    result = lane.check_commit(repo, c, None)
    assert result["in_force"] is True and any("not a commit" in p for p in result["problems"])


def test_commit_change_rename_into_tests(repo: Path) -> None:
    activate(repo)
    (repo / "tests").mkdir()
    assert git(repo, "mv", "docs/cli.md", "tests/test_cli_renamed.py").returncode == 0
    c = commit_all(repo, "rename")
    change, _ = lane.commit_change(repo, c)
    assert ("docs/cli.md", "RO") in change.paths and (
        "tests/test_cli_renamed.py",
        "RN",
    ) in change.paths
    assert any("approval" in p for p in lane.check_commit(repo, c, None)["problems"])


def test_symlinked_log_in_a_commit(repo: Path) -> None:
    activate(repo)
    (repo / "docs" / "engineering").mkdir()
    (repo / "docs" / "engineering" / "log.jsonl").write_text("", encoding="utf-8")
    commit_all(repo, "log")
    out = subprocess.run(
        ["git", "hash-object", "-w", "--stdin"], cwd=repo, input=b"/etc/passwd",
        capture_output=True, check=True,
    )  # fmt: skip
    blob = out.stdout.decode().strip()
    assert (
        git(
            repo, "update-index", "--cacheinfo", f"120000,{blob},docs/engineering/log.jsonl"
        ).returncode
        == 0
    )
    assert git(repo, "commit", "-q", "-m", "symlink").returncode == 0
    result = lane.check_commit(repo, sha(repo), None)
    assert any("regular" in p for p in result["problems"])


def env_push(before: str, after: str, forced: str = "false") -> dict:
    return {"EVENT": "push", "BEFORE": before, "SHA": after, "FORCED": forced}


def test_ci_range_push(repo: Path) -> None:
    a = sha(repo)
    (repo / "docs" / "cli.md").write_text("2\n", encoding="utf-8")
    b = commit_all(repo, "two")
    assert lane.ci_range(repo, env_push(a, b)) == [b]


@pytest.mark.parametrize("before", ["", "0" * 40])
def test_ci_range_absent_before_fails(repo: Path, before: str) -> None:
    # regression: an absent BEFORE
    with pytest.raises(lane.LaneError):
        lane.ci_range(repo, env_push(before, sha(repo)))


def test_ci_range_forced_and_reset_fail(repo: Path) -> None:
    a = sha(repo)
    (repo / "docs" / "cli.md").write_text("2\n", encoding="utf-8")
    b = commit_all(repo, "two")
    with pytest.raises(lane.LaneError):
        lane.ci_range(repo, env_push(a, b, forced="true"))
    # regression: a reset to an ancestor (an empty range)
    with pytest.raises(lane.LaneError):
        lane.ci_range(repo, env_push(b, a))


def test_ci_range_merge_fails(repo: Path) -> None:
    # regression: a merge commit in the range
    a = sha(repo)
    assert git(repo, "checkout", "-q", "-b", "side").returncode == 0
    (repo / "docs" / "side.md").write_text("side\n", encoding="utf-8")
    commit_all(repo, "side")
    assert git(repo, "checkout", "-q", "main").returncode == 0
    (repo / "docs" / "cli.md").write_text("main\n", encoding="utf-8")
    commit_all(repo, "main")
    assert git(repo, "merge", "-q", "--no-ff", "-m", "merge", "side").returncode == 0
    with pytest.raises(lane.LaneError):
        lane.ci_range(repo, env_push(a, sha(repo)))
    with pytest.raises(lane.LaneError):
        lane.ci_range(repo, {"EVENT": "pull_request", "PR_BASE": a, "PR_HEAD": sha(repo)})


def test_ci_range_fork_pull_request(repo: Path) -> None:
    # regression: a fork's head is only an object here, on no local branch
    base = activate(repo)
    assert git(repo, "checkout", "-q", "--detach").returncode == 0
    (repo / "README.md").write_text("from a fork\n", encoding="utf-8")
    head = commit_all(repo, "fork change")
    assert git(repo, "checkout", "-q", "main").returncode == 0
    env = {"EVENT": "pull_request", "PR_BASE": base, "PR_HEAD": head}
    shas = lane.ci_range(repo, env)
    assert shas == [head]
    assert lane.check_commit(repo, head, None)["problems"]  # guarded, no approval


def test_ci_range_other_events_check_nothing(repo: Path) -> None:
    assert lane.ci_range(repo, {"EVENT": "schedule"}) == []


def test_main_ci_reads_the_repository_from_the_current_directory(repo: Path) -> None:
    # the trusted copy runs from another place: the repository is the current directory's
    a = sha(repo)
    (repo / "docs" / "cli.md").write_text("2\n", encoding="utf-8")
    b = commit_all(repo, "two")
    env = {**os.environ, **env_push(a, b), "GITHUB_TOKEN": ""}
    out = subprocess.run(
        [sys.executable, "-I", str(LANE), "ci"], cwd=repo, env=env, capture_output=True, text=True
    )
    assert out.returncode == 0, out.stdout + out.stderr
    assert '"ok": true' in out.stdout


# --- the commit-time check (scripts/commit_checked.py) -----------------------------------------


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
    activate(repo)
    (repo / "README.md").write_text("readme\n", encoding="utf-8")
    assert git(repo, "add", "README.md").returncode == 0
    out = commit(repo, "-m", "readme\n\nLane-Approval: 7 as said\n")
    assert out.returncode == 2
    out = commit(repo, "-m", "readme\n\nLane-Approval: 7\n")
    assert out.returncode == 0, out.stderr
    assert "lane check passed" in out.stdout


def test_hook_refuses_a_phase_path_outside_a_phase(repo: Path) -> None:
    activate(repo)
    (repo / "docs" / "validation").mkdir()
    (repo / "docs" / "validation" / "x.md").write_text("x\n", encoding="utf-8")
    assert git(repo, "add", "docs/validation/x.md").returncode == 0
    out = commit(repo, "-m", "record")
    assert out.returncode == 2
    assert "no phase is open" in out.stderr


def test_hook_refuses_a_deleted_registry(repo: Path) -> None:
    activate(repo)
    assert git(repo, "rm", "-q", "calibration/OPEN-LOCKS.json").returncode == 0
    out = commit(repo, "-m", "drop\n\nLane-Approval: 3\n")
    assert out.returncode == 2
    assert "OPEN-LOCKS" in out.stderr


def test_hook_refuses_a_rewritten_engineering_log(repo: Path) -> None:
    activate(repo)
    log = repo / "docs" / "engineering" / "log.jsonl"
    log.parent.mkdir(parents=True)
    log.write_text('{"a": 1}\n', encoding="utf-8")
    assert git(repo, "add", "docs/engineering/log.jsonl").returncode == 0
    assert commit(repo, "-m", "log 1").returncode == 0
    log.write_text('{"b": 2}\n', encoding="utf-8")
    assert git(repo, "add", "docs/engineering/log.jsonl").returncode == 0
    out = commit(repo, "-m", "log 2")
    assert out.returncode == 2
    assert "prefix" in out.stderr
