"""scripts/lane.py and the lane check of scripts/commit_checked.py (Process diet 3, #218 comments
7293536206 and 7296319123; CLAUDE.md, "Two lanes"). No network: the issue comments come from a
fake reader; the git tests work in new repositories in temporary folders. Each case the round's
Codex review reproduced (docs/plans/process-diet-3-impl/codex-round/) has a regression test,
marked "regression"."""

from __future__ import annotations

import importlib.util
import os
import re
import shutil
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
OPENING = "7291597965"
CHARTER = "c" * 40
OPEN_FORM = (
    "# Refute Roadmap\n\n## Current phase\n\n"
    "**v0.5.14 The F1 real-noise finding: research note and data record.** Open since\n"
    "2026-11-30T20:52:48Z, the timestamp of the maintainer's approval\n"
    f"([#218, comment {OPENING}](https://github.com/klucilla/refute/issues/218#issuecomment-"
    f"{OPENING})),\nwhich cites the charter's commit `{CHARTER}`.\n"
)
CLOSED_FORM = (
    "# Refute Roadmap\n\n## Current phase\n\n"
    "**No phase is open.** v0.5.14 closed on 2026-11-30 (record below).\n"
)
EMPTY = ("100644", b"[]\n")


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
    # regression: per class, so a pattern moved between classes is caught
    named = set(re.findall(r"`([^`]+)`", lane.RULE_TEXT[name]))
    expected = set(lane.NAMED[name]) | set(lane.CONDITIONAL[name]) | set(lane.WORDS[name])
    assert named == expected


def test_each_named_pattern_gives_its_class() -> None:
    for name, patterns in lane.NAMED.items():
        for pattern in patterns:
            for suffix in ("/x/y.py", "/x/y.psm1"):
                example = pattern.replace("/**", suffix).replace("*", "x")
                status = "A" if name == "free" and example.startswith("docs/") else "M"
                if name == "free" and example.startswith("tests/"):
                    continue
                assert lane.classify(example, status) == name, (pattern, example)


# --- classes ------------------------------------------------------------------------------------

CASES = [
    ("src/refute/cli.py", "M", "free"),
    ("src/refute/experimental/x.py", "A", "free"),
    ("tests/test_new_thing.py", "A", "free"),
    ("scripts/new_tool.py", "A", "free"),
    ("docs/cli.md", "M", "free"),
    ("docs/maintenance/new.md", "A", "free"),
    ("docs/engineering/log.jsonl", "M", "free"),
    ("CHANGELOG.md", "M", "free"),
    ("docs/plans/new-plan.md", "A", "free"),
    ("src/refute/core/verdict.py", "M", "phase"),
    ("calibration/OPEN-LOCKS.json", "M", "phase"),
    ("docs/validation/v0.5.14/x.md", "A", "phase"),
    ("docs/plans/process-diet-3-final.md", "M", "phase"),
    ("docs/plans/old.md", "D", "phase"),
    ("tests/fixtures/a.json", "A", "phase"),
    ("tests/v0513_sc3_golden.json", "M", "phase"),
    ("tests/baseline_code_v05.py", "M", "phase"),
    ("scripts/verify_locked_tags.py", "M", "phase"),
    ("src/refute/__init__.py", "M", "guarded"),
    ("pyproject.toml", "M", "guarded"),
    (".github/workflows/ci.yml", "M", "guarded"),
    ("scripts/lane.py", "A", "guarded"),
    ("tests/test_lane.py", "A", "guarded"),
    ("tests/test_cli.py", "D", "guarded"),
    ("scripts/run_tests_affinity.ps1", "M", "guarded"),
    ("scripts/vm/new.sh", "A", "guarded"),
    ("docs/maintenance/old.md", "M", "guarded"),
    ("CLAUDE.md", "M", "guarded"),
    ("docs/STATUS.md", "M", "guarded"),
    # regression: '*' never crosses '/'
    ("tests/test_lane/helpers.py", "A", "free"),
    ("scripts/ci_x/tool.py", "A", "free"),
    ("README/notes.md", "A", "guarded"),
    # regression: tests/vm/** is guarded before the generic non-.py rule
    ("tests/vm/JeaProbe.psm1", "M", "guarded"),
    ("tests/vm/x/y.json", "A", "guarded"),
    # regression: a rename keeps its status
    ("tests/test_x.py", "RN", "guarded"),
    ("tests/test_x.py", "RO", "guarded"),
    ("docs/cli.md", "RO", "free"),
    ("docs/plans/a.md", "RO", "phase"),
    ("docs/plans/b.md", "RN", "free"),
    # regression: a backslash is a character of the name
    ("src\\refute\\cli.py", "A", "guarded"),
    ("docs\\validation\\x.md", "A", "guarded"),
    # PD3-FIX-5, item 2, B3 (the audit's table): a wrong letter case is never looser
    ("tests/Conftest.py", "A", "guarded"),
    ("tests/Test_holdout_new.py", "A", "phase"),
    ("tests/Test_lane_x.py", "A", "guarded"),
    ("tests/Fixtures/data.py", "A", "phase"),
    ("tests/VM/helper.py", "A", "guarded"),
    ("scripts/VM/setup.sh", "A", "guarded"),
    ("scripts/CI_extra.py", "A", "guarded"),
    ("scripts/Lane.py", "A", "guarded"),
    ("Calibration/x.json", "A", "phase"),
    ("Src/refute/core/x.py", "A", "phase"),
    ("docs/Validation/x.md", "A", "phase"),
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
    assert lane.check(c, comments({"5": tree_comment()}))["strictest"] == "guarded"


# --- the recorded-value list ---------------------------------------------------------------------

CI_PLAN = 'X = 1\nRECORDED_VALUE_TESTS = (\n    "tests/test_ml_schema.py",\n)\n'


def test_recorded_value_list_is_read_from_the_snapshot() -> None:
    assert lane.recorded_value_tests(CI_PLAN) == {"tests/test_ml_schema.py"}
    assert lane.recorded_value_tests(None) == frozenset()
    more = CI_PLAN.replace(")\n", '    "tests/test_new_golden.py",\n)\n')
    c = change([("tests/test_new_golden.py", "M")], ci_plan_old=CI_PLAN, ci_plan_new=more)
    result = lane.check(c, None)
    assert ["tests/test_new_golden.py", "M", "phase"] in result["classes"]


def test_recorded_value_list_single_quotes_and_errors() -> None:
    # regression: a single-quoted literal tuple is read, not silently empty
    assert lane.recorded_value_tests("RECORDED_VALUE_TESTS = ('tests/a.py', 'tests/b.py')\n") == {
        "tests/a.py",
        "tests/b.py",
    }
    assert lane.recorded_value_tests("RECORDED_VALUE_TESTS = ()\nX = RECORDED_VALUE_TESTS\n") == (
        frozenset()
    )
    for bad in (
        "nothing here\n",
        "RECORDED_VALUE_TESTS = tuple(x for x in ())\n",
        "RECORDED_VALUE_TESTS = (1, 2)\n",
        "RECORDED_VALUE_TESTS = ()\nRECORDED_VALUE_TESTS = ()\n",
        "RECORDED_VALUE_TESTS = (\n",
        # PD3-FIX-2: only one literal tuple assignment; any other binding is rejected
        "RECORDED_VALUE_TESTS = ['tests/a.py']\n",
        "RECORDED_VALUE_TESTS: tuple = ('tests/a.py',)\n",
        "RECORDED_VALUE_TESTS = ()\nRECORDED_VALUE_TESTS += ('tests/a.py',)\n",  # round 3
        "RECORDED_VALUE_TESTS = ()\nfor RECORDED_VALUE_TESTS in [()]:\n    pass\n",
        "RECORDED_VALUE_TESTS = ()\nfrom x import RECORDED_VALUE_TESTS\n",
        "RECORDED_VALUE_TESTS = ()\ndel RECORDED_VALUE_TESTS\n",
        "RECORDED_VALUE_TESTS = ()\nif (RECORDED_VALUE_TESTS := ('tests/a.py',)):\n    pass\n",
        "RECORDED_VALUE_TESTS = ()\ndef f():\n    global RECORDED_VALUE_TESTS\n",
        "A = RECORDED_VALUE_TESTS = ()\n",
        "RECORDED_VALUE_TESTS, B = (), ()\n",
        "if True:\n    RECORDED_VALUE_TESTS = ()\n",
        "RECORDED_VALUE_TESTS = ('tests/a.py',)\nfrom helper import *\n",  # PD3-FIX-2 review
    ):
        with pytest.raises(lane.LaneError):
            lane.recorded_value_tests(bad)


@pytest.mark.parametrize(
    "entries",
    [
        '"tests/a.py"\n    "tests/b.py",',  # a missing comma: one concatenated string
        '"tests\\\\test_ml_schema.py",',
        '"./tests/test_ml_schema.py",',
        '"tests/test_ml_schema.py ",',
        '"test_ml_schema.py",',
        '"tests/test_ml_schema.py::test_x",',
        '"tests/test_ml_*.py",',
        '"tests/sub/test_x.py",',
    ],
)
def test_recorded_value_entries_must_name_one_test_file(entries: str) -> None:
    # PD3-FIX-5, item 2, B4 (the audit's reproductions)
    with pytest.raises(lane.LaneError):
        lane.recorded_value_tests(f"RECORDED_VALUE_TESTS = (\n    {entries}\n)\n")


def test_recorded_value_entries_must_exist_and_ci_plan_must_be_present(repo: Path) -> None:
    # PD3-FIX-5, item 2, B4 (an entry not in the tree) and B5 (a missing scripts/ci_plan.py)
    activate(repo)
    (repo / "scripts" / "ci_plan.py").write_text(
        'RECORDED_VALUE_TESTS = (\n    "tests/test_gone.py",\n)\n', encoding="utf-8"
    )
    c = commit_all(repo, "list a file that is not there\n\nLane-Approval: 1\n")
    result = lane.check_commit(repo, c, None)
    assert any("not in the tree" in p for p in result["problems"])
    assert git(repo, "rm", "-q", "scripts/ci_plan.py").returncode == 0
    d = commit_all(repo, "remove the planner\n\nLane-Approval: 1\n")
    (repo / "docs" / "cli.md").write_text("after\n", encoding="utf-8")
    e = commit_all(repo, "a later free change")
    later = lane.check_commit(repo, e, None)
    assert later["in_force"] is True and any("is missing" in p for p in later["problems"])
    assert d


def test_recorded_values_of_this_repository() -> None:
    values = lane.recorded_value_tests((ROOT / "scripts/ci_plan.py").read_text(encoding="utf-8"))
    assert values and all(lane.classify(v, "M", values) == "phase" for v in values)


# --- "a phase is open" ----------------------------------------------------------------------------


def test_phase_state_forms() -> None:
    s = lane.phase_state(OPEN_FORM)
    assert s.open and s.issue == 218 and s.since == "2026-11-30T20:52:48Z"
    assert s.comment == OPENING and s.name.startswith("v0.5.14 ")
    assert s.charter == CHARTER and s.phase_id == "V0514"
    assert lane.phase_state(CLOSED_FORM).open is False


def test_the_open_form_cites_its_charter_once() -> None:
    with pytest.raises(lane.LaneError):
        lane.phase_state(OPEN_FORM.replace(f"the charter's commit `{CHARTER}`", "the charter"))
    with pytest.raises(lane.LaneError):
        lane.phase_state(OPEN_FORM + f"and the charter's commit `{'d' * 40}`.\n")


LINK = "https://github.com/klucilla/refute/issues/218#issuecomment-1"


@pytest.mark.parametrize(
    "text",
    [
        "## Current phase\n\n**Proposed phase** Open since\n",  # regression: incomplete
        f"## Current phase\n\n**v0.6 Next.** Open since soon ({LINK})\n",
        "## Current phase\n\n**v0.6 Next.** Open since 2026-12-01T00:00:00Z, no link.\n",
        # regression: February 31st, and a link to another repository
        f"## Current phase\n\n**v0.6 Next.** Open since 2026-02-31T00:00:00Z ({LINK})\n",
        "## Current phase\n\n**v0.6 Next.** Open since 2026-12-01T00:00:00Z "
        "(https://github.com/someone/fork/issues/218#issuecomment-1)\n",
        "## Current phase\n\n**v0.6 Next.** Open since 2026-12-01T00:00:00Z "
        "(https://github.com/klucilla/refute.evil/issues/2#issuecomment-1)\n",
        "## Current phase\n\nSomething else.\n",
        "no heading at all\n",
    ],
)
def test_phase_state_rejects(text: str) -> None:
    with pytest.raises(lane.LaneError):
        lane.phase_state(text)


def test_an_open_form_that_says_closed_is_an_error() -> None:
    # PD3-FIX-5, item 2, A3 (the audit's reproduction)
    text = (
        "## Current phase\n\n**v0.5.15 Name.** Open since 2026-12-01T10:00:00Z "
        "([opening](https://github.com/klucilla/refute/issues/230#issuecomment-111)), the "
        f"charter's commit `{'a' * 40}`. Closed on 2026-12-09 (gate SURVIVED).\n"
    )
    with pytest.raises(lane.LaneError):
        lane.phase_state(text)
    assert lane.phase_state(text.replace(" Closed on 2026-12-09 (gate SURVIVED).", "")).open


def test_this_repository_roadmap_parses() -> None:
    lane.phase_state((ROOT / "ROADMAP.md").read_text(encoding="utf-8"))


def test_a_malformed_snapshot_is_not_masked() -> None:
    c = change([("docs/validation/x.md", "A")], parent_open=True)
    c.own.roadmap = "## Current phase\n\n**Proposed phase** Open since\n"
    assert any("neither form" in p for p in lane.check(c, None)["problems"])


# --- Git's trailers -------------------------------------------------------------------------------


def test_git_trailers() -> None:
    msg = "subject\n\nbody\n\nLane-Approval: 5\nCo-Authored-By: x <y@z>\n"
    assert ("Lane-Approval", "5") in lane.parse_trailers(msg)
    # regression: Git recognizes 'Key:value' without the space
    assert ("Lane-Approval", "42") in lane.parse_trailers("subject\n\nLane-Approval:42\n")
    assert lane.parse_trailers("Lane-Approval: 5\n") == []  # the subject alone


def test_trailer_in_prose_is_not_read() -> None:
    # regression: 'Lane-Approval: 5' inside a body paragraph does not count
    msg = "subject\n\nLane-Approval: 5\nas discussed above, at length and in prose.\n\nok\n"
    c = change([("ROADMAP.md", "M")], message=msg)
    assert any("exactly once" in p for p in lane.check(c, comments({}))["problems"])


def test_a_patch_divider_does_not_end_the_message() -> None:
    # regression (round 3): an approval followed by '---' and another paragraph is no trailer
    for msg in (
        "subject\n\nLane-Approval: 5\n---\nmore text\n",
        "subject\n\nLane-Approval: 5\n\n---\n\nmore text\n",
    ):
        assert not [k for k, _ in lane.parse_trailers(msg) if k.lower() == "lane-approval"], msg


def test_unicode_line_separator_is_not_a_new_trailer() -> None:
    # regression: Git keeps U+2028 inside the previous trailer's value
    msg = "subject\n\nCo-Authored-By: x <y@z> Lane-Approval: 5\n"
    assert not [k for k, _ in lane.parse_trailers(msg) if k.lower() == "lane-approval"]


def test_approval_exactly_once() -> None:
    c = change([("ROADMAP.md", "M")], message="s\n\nLane-Approval: 5\nLane-Approval: 6\n")
    assert any("exactly once" in p for p in lane.check(c, comments({}))["problems"])


# --- D1: the approval comment -----------------------------------------------------------------


def approved(cid: int | str) -> str:
    return f"subject\n\nbody\n\nLane-Approval: {cid}\n"


def comment(first: str, login="klucilla", edited=False, issue=218, created="2026-12-01T00:00:00Z"):
    return {
        "user": {"login": login},
        "body": first + "\r\n\r\nmore text\r\n",
        "created_at": created,
        "updated_at": "2026-12-01T00:00:09Z" if edited else created,
        "issue_url": f"https://api.github.com/repos/klucilla/refute/issues/{issue}",
    }


def tree_comment(**kw) -> dict:
    return comment(f"LANE-APPROVAL {TREE}", **kw)


def comments(table: dict):
    calls: list[str] = []

    def read(cid: str) -> dict:
        calls.append(cid)
        if cid not in table:
            raise OSError(f"no comment {cid}")
        return table[cid]

    read.calls = calls  # type: ignore[attr-defined]
    return read


def test_outside_a_phase_the_exact_tree_line_passes() -> None:
    c = change([("ROADMAP.md", "M")], message=approved(42))
    assert lane.check(c, comments({"42": tree_comment()}))["problems"] == []


@pytest.mark.parametrize(
    ("c", "word"),
    [
        (comment(f"I reject tree {TREE}"), "first line"),  # regression: a rejection
        (comment(f"LANE-APPROVAL {'c' * 40}"), "first line"),
        (comment(f"LANE-APPROVAL {TREE} please"), "first line"),
        (comment(f" LANE-APPROVAL {TREE}"), "first line"),  # regression: padding is not stripped
        (comment(f"LANE-APPROVAL {TREE} "), "first line"),
        (tree_comment(login="someone"), "maintainer"),
        (tree_comment(edited=True), "edited"),
        (tree_comment(issue=59), "refute#218"),
    ],
)
def test_outside_a_phase_mismatches_fail(c: dict, word: str) -> None:
    ch = change([("ROADMAP.md", "M")], message=approved(42))
    problems = lane.check(ch, comments({"42": c}))["problems"]
    assert any(word in p for p in problems), problems


def test_wrong_repository_issue_url_fails() -> None:
    c = tree_comment()
    c["issue_url"] = "https://api.github.com/repos/someone/fork/issues/218"
    ch = change([("ROADMAP.md", "M")], message=approved(42))
    assert lane.check(ch, comments({"42": c}))["problems"]


def test_missing_token_or_api_error_fails() -> None:
    c = change([("ROADMAP.md", "M")], message=approved(42))
    assert lane.check(c, None)["problems"]
    assert lane.check(c, comments({}))["problems"]


def in_phase(**kw) -> object:
    return change([("ROADMAP.md", "M")], parent_open=True, own_open=True, **kw)


def test_in_an_open_phase_a_token_line_after_the_opening_passes() -> None:
    c = in_phase(message=approved(7))
    ok = comment(f"APPROVE-V0515-STOP1 {'d' * 40}", created="2026-12-01T10:00:00Z")
    assert lane.check(c, comments({"7": ok}))["problems"] == []


def test_the_opening_instant_only_for_the_opening_comment() -> None:
    # regression: a comment at the opening instant passes only if it is the linked one
    at = "2026-11-30T20:52:48Z"
    c = in_phase(message=approved(7))
    assert lane.check(c, comments({"7": comment(f"X {'d' * 40}", created=at)}))["problems"]
    c = in_phase(message=approved(OPENING))
    good = {OPENING: comment(f"APPROVE-V0514-F1 {'d' * 40}", created=at)}
    assert lane.check(c, comments(good))["problems"] == []


@pytest.mark.parametrize(
    "kw",
    [
        {"created": "2026-11-30T20:00:00Z"},
        {"issue": 59},
        {"edited": True},
        {"login": "someone"},
    ],
)
def test_in_an_open_phase_mismatches_fail(kw: dict) -> None:
    c = in_phase(message=approved(7))
    kw.setdefault("created", "2026-12-01T10:00:00Z")
    assert lane.check(c, comments({"7": comment(f"APPROVE {'d' * 40}", **kw)}))["problems"]
    plain = comment("approved, thanks", created="2026-12-01T10:00:00Z")
    assert lane.check(c, comments({"7": plain}))["problems"]


def test_the_comment_is_read_only_when_a_path_needs_approval() -> None:
    read = comments({})
    c = change([("docs/cli.md", "M")], message=approved(9))
    assert lane.check(c, read)["problems"] == []
    assert read.calls == []


# --- opening a phase ----------------------------------------------------------------------------


def opening_comment(first: str = f"OPEN-V0514 {CHARTER}", **kw) -> dict:
    kw.setdefault("created", "2026-11-30T20:52:48Z")
    return comment(first, **kw)


def test_an_opening_commit_needs_the_linked_opening_comment() -> None:
    c = change([("docs/validation/x.md", "A")], own_open=True)
    assert lane.check(c, comments({OPENING: opening_comment()}))["problems"] == []
    assert lane.check(c, None)["problems"]  # cannot be read: fails
    for bad in (
        opening_comment(created="2026-11-30T20:52:49Z"),
        opening_comment(login="someone"),
        opening_comment(edited=True),
        opening_comment(issue=59),
        comment("approved", created="2026-11-30T20:52:48Z"),
        # regression (round 3): any other token, phase or charter does not open this phase
        opening_comment(f"PD3-FIX-1 {CHARTER}"),
        opening_comment(f"OPEN-V0515 {CHARTER}"),
        opening_comment(f"OPEN-V0514 {'d' * 40}"),
        opening_comment(f"OPEN-V0514 {CHARTER} "),
        opening_comment(f"CLOSE-V0514 {CHARTER}"),
    ):
        assert lane.check(c, comments({OPENING: bad}))["problems"], bad["body"]


def test_a_closing_commit_is_in_the_phase() -> None:
    c = change([("docs/validation/x.md", "A")], parent_open=True)
    assert lane.check(c, None)["problems"] == []


NEXT_OPENING = "7300000001"
NEXT_FORM = (
    "# Refute Roadmap\n\n## Current phase\n\n"
    "**v0.5.15 The next phase.** Open since\n"
    "2026-12-03T00:00:00Z, the timestamp of the maintainer's approval\n"
    f"([#218, comment {NEXT_OPENING}](https://github.com/klucilla/refute/issues/218#issuecomment-"
    f"{NEXT_OPENING})),\nwhich cites the charter's commit `{'b' * 40}`.\n"
)


def test_switching_phases_needs_the_close_comment_of_the_open_phase() -> None:
    # regression (PD3-FIX-2 review, round 2, finding 3): open v0.5.14 -> open v0.5.15 directly
    c = change([("ROADMAP.md", "M")], message=approved(9), parent_open=True)
    c.own.roadmap = NEXT_FORM
    opening = comment(f"OPEN-V0515 {'b' * 40}", created="2026-12-03T00:00:00Z")
    close = comment(f"CLOSE-V0514 {'d' * 40}", created="2026-12-02T00:00:00Z")
    stop = comment(f"STOP-V0514 {'d' * 40}", created="2026-12-02T00:00:00Z")
    new_token = comment(f"APPROVE-V0515 {'d' * 40}", created="2026-12-03T01:00:00Z")
    assert lane.check(c, comments({NEXT_OPENING: opening, "9": close}))["problems"] == []
    for bad in (
        stop,
        new_token,
        comment(f"CLOSE-V0515 {'d' * 40}", created=new_token["created_at"]),
    ):
        assert lane.check(c, comments({NEXT_OPENING: opening, "9": bad}))["problems"]
    # the new phase's opening comment is still required
    assert lane.check(c, comments({"9": close}))["problems"]


def test_a_title_correction_of_the_open_phase_needs_no_close() -> None:
    # regression (PD3-FIX-4, item 1): only the version decides a switch
    c = change([("ROADMAP.md", "M")], message=approved(9), parent_open=True)
    c.own.roadmap = OPEN_FORM.replace("data record.**", "data records.**")
    assert lane.phase_state(c.own.roadmap) != lane.phase_state(c.parent.roadmap)
    token = comment(f"APPROVE-V0514-TITLE {'d' * 40}", created="2026-12-02T00:00:00Z")
    read = comments({"9": token, OPENING: opening_comment()})
    assert lane.check(c, read)["problems"] == []


def test_versions_sharing_a_phase_id_still_need_close() -> None:
    # PD3-FIX-5, item 2 (the known fail-open): v0.5.14 and v0.51.4 both give V0514
    c = change([("ROADMAP.md", "M")], message=approved(9), parent_open=True)
    other = NEXT_FORM.replace("v0.5.15 The next phase.", "v0.51.4 Another phase.")
    c.own.roadmap = other
    new = lane.phase_state(other)
    assert new.phase_id == lane.phase_state(c.parent.roadmap).phase_id == "V0514"
    opening = comment(f"OPEN-V0514 {'b' * 40}", created="2026-12-03T00:00:00Z")
    token = comment(f"APPROVE-V0514 {'d' * 40}", created="2026-12-03T01:00:00Z")
    problems = lane.check(c, comments({NEXT_OPENING: opening, "9": token}))["problems"]
    assert any("CLOSE-V0514" in p for p in problems), problems


def test_a_version_change_without_close_fails() -> None:
    # regression (PD3-FIX-4, item 1): a different version is a switch, which needs CLOSE
    c = change([("ROADMAP.md", "M")], message=approved(9), parent_open=True)
    c.own.roadmap = NEXT_FORM
    opening = comment(f"OPEN-V0515 {'b' * 40}", created="2026-12-03T00:00:00Z")
    token = comment(f"APPROVE-V0515 {'d' * 40}", created="2026-12-03T01:00:00Z")
    problems = lane.check(c, comments({NEXT_OPENING: opening, "9": token}))["problems"]
    assert any("CLOSE-V0514" in p for p in problems), problems


def test_closing_needs_the_close_comment_of_that_phase() -> None:
    # regression (PD3-FIX-2 review): a stop comment does not close a phase
    c = change([("ROADMAP.md", "M")], message=approved(9), parent_open=True)
    at = "2026-12-02T00:00:00Z"
    good = comment(f"CLOSE-V0514 {'d' * 40}", created=at)
    assert lane.check(c, comments({"9": good}))["problems"] == []
    for first in (f"STOP-V0514 {'d' * 40}", f"CLOSE-V0515 {'d' * 40}", f"CLOSE-V0514 {'d' * 40} "):
        assert lane.check(c, comments({"9": comment(first, created=at)}))["problems"], first
    # inside an open phase, an ordinary guarded edit keeps the generic token line
    d = in_phase(message=approved(9))
    assert (
        lane.check(d, comments({"9": comment(f"STOP-V0514 {'d' * 40}", created=at)}))["problems"]
        == []
    )


def test_push_trigger_is_main_only_and_pull_requests_keep_the_lane_job() -> None:
    # PD3-FIX-3, item 1 (a): one push run per commit on main (the order proofs read it); a push
    # to another branch runs no lane job (limits.md, L5); pull requests keep it
    text = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    on = text[text.index("\non:\n") : text.index("\npermissions:")]
    assert "\n  push:\n    branches: [main]\n" in on
    assert "\n  pull_request:\n" in on
    lane_job = text[text.index("\n  lane:\n") : text.index("\n  test:\n")]
    assert "\n    if:" not in lane_job.split("steps:")[0]
    assert 'TRUSTED="$PR_BASE"' in lane_job


def test_phase_needs_an_open_phase() -> None:
    assert lane.check(change([("docs/validation/x.md", "A")]), None)["problems"]
    c = change([("docs/validation/x.md", "A")], parent_open=True, own_open=True)
    assert lane.check(c, None)["problems"] == []


def test_modified_plan_outside_a_phase_needs_an_approval() -> None:
    c = change([("docs/plans/a.md", "M")])
    assert lane.check(c, None)["problems"]
    c.message = approved(5)
    assert lane.check(c, comments({"5": tree_comment()}))["problems"] == []
    d = change([("docs/plans/a.md", "D")], message=approved(5))
    assert lane.check(d, comments({"5": tree_comment()}))["problems"]


def test_commit_time_needs_only_the_trailer() -> None:
    c = change([("ROADMAP.md", "M")], message=approved(5))
    c.tree = ""
    assert lane.check(c, None, remote=False)["problems"] == []
    c.message = "no trailer\n"
    assert lane.check(c, None, remote=False)["problems"]


# --- D3: the lock registry --------------------------------------------------------------------


def locks(*claims: str) -> tuple[str, bytes]:
    body = "[" + ", ".join(f'"{x}"' for x in claims) + "]\n"
    return ("100644", body.encode())


def test_open_locks_block_code_changes() -> None:
    c = change([("src/refute/cli.py", "M")], locks_old=locks("claim-1"), locks_new=locks("claim-1"))
    assert any("open lock" in p for p in lane.check(c, None)["problems"])
    c.message = "s\n\nOpen-Lock: claim-1\n"
    assert lane.check(c, None)["problems"] == []
    c.message = "s\n\nOpen-Lock: claim-2\n"
    assert lane.check(c, None)["problems"]


def test_registry_deleted_unparsable_or_a_link_fails() -> None:
    kw = {"parent_open": True, "own_open": True}
    p = [("calibration/OPEN-LOCKS.json", "D")]
    assert lane.check(change(p, locks_new=None, **kw), None)["problems"]  # regression: deleted
    q = [("docs/cli.md", "M")]
    assert lane.check(change(q, locks_new=("100644", b"{")), None)["problems"]
    assert lane.check(change(q, locks_new=("100644", b'[""]')), None)["problems"]
    # regression: a symbolic link whose target text is "[]"
    link = change([("calibration/OPEN-LOCKS.json", "M")], locks_new=("120000", b"[]"), **kw)
    assert any("regular" in x for x in lane.check(link, None)["problems"])


def test_removing_a_claim_needs_its_open_lock_trailer() -> None:
    kw = {"parent_open": True, "own_open": True, "locks_old": locks("claim-1"), "locks_new": EMPTY}
    c = change([("calibration/OPEN-LOCKS.json", "M")], **kw)
    assert any("removed" in p for p in lane.check(c, None)["problems"])
    c.message = "s\n\nOpen-Lock: claim-1\n"
    assert lane.check(c, None)["problems"] == []


def test_registry_at_the_adoption_snapshot_is_empty() -> None:
    out = subprocess.run(
        ["git", "show", f"{ADOPTION_COMMIT}:calibration/OPEN-LOCKS.json"],
        cwd=ROOT, capture_output=True, check=False,
    )  # fmt: skip
    if out.returncode != 0:
        pytest.skip("the adoption commit is not in this clone")
    assert lane.open_locks(("100644", out.stdout)) == []


# --- the engineering log --------------------------------------------------------------------------


def test_engineering_log_is_append_only_and_regular() -> None:
    p = [("docs/engineering/log.jsonl", "M")]
    ok = change(p, log_old=("100644", b"a\n"), log_new=("100644", b"a\nb\n"))
    assert lane.check(ok, None)["problems"] == []
    bad = change(p, log_old=("100644", b"a\n"), log_new=("100644", b"b\n"))
    assert lane.check(bad, None)["problems"]
    link = change(p, log_old=("100644", b""), log_new=("120000", b""))  # regression
    assert any("regular" in x for x in lane.check(link, None)["problems"])
    gone = change([("docs/engineering/log.jsonl", "D")], log_old=("100644", b"a\n"))
    assert lane.check(gone, None)["problems"]


def change(
    paths,
    message="subject\n",
    parent_open=False,
    own_open=False,
    locks_old=EMPTY,
    locks_new=EMPTY,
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


# --- git: name-status, snapshots, activation, ranges ---------------------------------------------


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
    (path / "scripts").mkdir()
    (path / "scripts" / "ci_plan.py").write_text("RECORDED_VALUE_TESTS = ()\n", encoding="utf-8")
    commit_all(path, "base")
    return path


def activate(repo: Path) -> str:
    target = sha(repo)
    (repo / "ROADMAP.md").write_text(
        CLOSED_FORM + f"\nLanes in force from `{target}`.\n", encoding="utf-8"
    )
    return commit_all(repo, "activate")


def test_read_path_tells_a_git_error_from_a_missing_file(repo: Path) -> None:
    assert lane.read_path(repo, "HEAD", "no/such/file") is None
    assert lane.read_path(repo, "HEAD", "ROADMAP.md")[0] == "100644"
    with pytest.raises(lane.LaneError):
        lane.read_path(repo, "f" * 40, "ROADMAP.md")
    with pytest.raises(lane.LaneError):
        lane.read_path(repo, "HEAD", "docs")


def test_activation_is_read_from_the_parent_history(repo: Path) -> None:
    a = activate(repo)
    _, forced = lane.commit_change(repo, a)
    assert forced is False  # the recording commit itself is not checked
    (repo / "docs" / "cli.md").write_text("cli 2\n", encoding="utf-8")
    b = commit_all(repo, "free change")
    result = lane.check_commit(repo, b, None)
    assert result["in_force"] is True and result["problems"] == []


def test_enforcement_survives_a_deleted_marker(repo: Path) -> None:
    activate(repo)
    (repo / "ROADMAP.md").write_text(CLOSED_FORM, encoding="utf-8")
    commit_all(repo, "drop the marker")
    (repo / "README.md").write_text("readme\n", encoding="utf-8")
    c = commit_all(repo, "readme")
    result = lane.check_commit(repo, c, None)
    assert result["in_force"] is True and result["problems"]


def test_prose_with_the_words_is_an_error(repo: Path) -> None:
    # PD3-FIX-5, item 2, A1: prose that holds the words neither activates nor is ignored: it is
    # an error (it used to leave the lanes silently off)
    target = sha(repo)
    (repo / "ROADMAP.md").write_text(
        CLOSED_FORM + f"\nExample only: Lanes in force from `{target}`.\n", encoding="utf-8"
    )
    commit_all(repo, "prose")
    (repo / "README.md").write_text("readme\n", encoding="utf-8")
    c = commit_all(repo, "readme")
    result = lane.check_commit(repo, c, None)
    assert result["in_force"] is True and result["problems"]


@pytest.mark.parametrize(
    "line",
    [
        "lanes in force from `{s}`.",
        "- Lanes in force from `{s}`.",
        "**Lanes in force from `{s}`.**",
        "  Lanes in force from `{s}`.",
        "> Lanes in force from `{s}`.",
        "The lanes apply: Lanes in force from `{s}`.",
        "LANES IN FORCE FROM `{s}`.",
        "Lanes in force from `{s}`",
        "Lanes in force from `{s}`. ",
    ],
)
def test_any_other_spelling_of_the_record_is_an_error(line: str) -> None:
    # PD3-FIX-5, item 2, A1 (the audit's reproduction): every spelling is an error, not None
    text = CLOSED_FORM + "\n" + line.format(s="a" * 40) + "\n"
    with pytest.raises(lane.LaneError):
        lane.activation_record(text)
    assert lane.activation_record(CLOSED_FORM + f"\nLanes in force from `{'a' * 40}`.\n") == (
        "a" * 40
    )


def test_a_lower_case_record_does_not_leave_the_lanes_off(repo: Path) -> None:
    # PD3-FIX-5, item 2, A1: the audit's t2 scenario (a lower-case record, then a guarded edit,
    # a phase path and a rewritten log with no trailer) fails instead of passing as inactive
    (repo / "calibration" / "OPEN-LOCKS.json").write_text('["claim-x"]\n', encoding="utf-8")
    commit_all(repo, "a listed claim")
    record = f"lanes in force from `{sha(repo)}`."
    (repo / "ROADMAP.md").write_text(CLOSED_FORM + f"\n{record}\n", encoding="utf-8")
    assert git(repo, "add", "ROADMAP.md").returncode == 0
    out = commit(repo, "-m", "activate")
    assert out.returncode == 2  # refused at commit time
    assert git(repo, "commit", "-q", "-m", "activate (bypassing the hook)").returncode == 0
    (repo / "CLAUDE.md").write_text("rules\n", encoding="utf-8")
    (repo / "src" / "refute" / "core").mkdir(parents=True)
    (repo / "src" / "refute" / "core" / "a.py").write_text("A = 1\n", encoding="utf-8")
    c = commit_all(repo, "edits")
    result = lane.check_commit(repo, c, None)
    assert result["in_force"] is True and result["problems"]


def test_prose_swapped_for_the_marker_is_found(repo: Path) -> None:
    # regression (round 3): replacing prose that holds the same words with the record line kept
    # git log -S's count unchanged, so activation was missed; ROADMAP.md is now read at every
    # commit, and this transition (it removes a line) is refused
    target = sha(repo)
    prose = f"Example only: Lanes in force from `{target}`."
    (repo / "ROADMAP.md").write_text(CLOSED_FORM + f"\n{prose}\n", encoding="utf-8")
    parent = commit_all(repo, "prose")
    (repo / "ROADMAP.md").write_text(
        CLOSED_FORM + f"\nLanes in force from `{parent}`.\n", encoding="utf-8"
    )
    commit_all(repo, "swap")
    (repo / "README.md").write_text("readme\n", encoding="utf-8")
    c = commit_all(repo, "readme")
    result = lane.check_commit(repo, c, None)
    assert result["in_force"] is True and result["problems"]


def test_the_activation_commit_only_records_activation(repo: Path) -> None:
    target = sha(repo)
    (repo / "ROADMAP.md").write_text(
        CLOSED_FORM + f"\nLanes in force from `{target}`.\n", encoding="utf-8"
    )
    (repo / "docs" / "cli.md").write_text("changed with the activation\n", encoding="utf-8")
    a = commit_all(repo, "activate and more")
    # regression (PD3-FIX-2 review): the activation commit itself fails, as the tip of a push
    tip = lane.check_commit(repo, a, None)
    assert tip["in_force"] is True and any("more than" in p for p in tip["problems"])
    (repo / "docs" / "cli.md").write_text("3\n", encoding="utf-8")
    c = commit_all(repo, "next")
    result = lane.check_commit(repo, c, None)
    assert result["in_force"] is True and any("more than" in p for p in result["problems"])


def test_a_valid_activation_commit_passes(repo: Path) -> None:
    a = activate(repo)
    result = lane.check_commit(repo, a, None)
    # not in force: its findings are reported and fail nothing; none concerns the activation
    assert result["in_force"] is False
    assert not [p for p in result["problems"] if "activation" in p]


def test_head_exists_tells_an_unborn_branch_from_a_git_error(repo: Path, tmp_path: Path) -> None:
    # regression (PD3-FIX-2 review): only an unborn branch counts as 'no HEAD'
    assert lane.head_exists(repo) is True
    fresh = tmp_path / "fresh"
    fresh.mkdir()
    assert git(fresh, "init", "-q", "-b", "main").returncode == 0
    assert lane.head_exists(fresh) is False
    (repo / ".git" / "refs" / "heads" / "main").write_text("not a sha\n", encoding="utf-8")
    with pytest.raises(lane.LaneError):
        lane.head_exists(repo)


def test_undecodable_roadmap_fails_closed(repo: Path) -> None:
    # regression (PD3-FIX-2 review, round 2, finding 1): an activation record in a ROADMAP.md
    # that is not valid UTF-8 is refused at commit time, and fails in the lane job
    bad = (CLOSED_FORM + f"\nLanes in force from `{sha(repo)}`.\n").encode() + b"\xff\n"
    (repo / "ROADMAP.md").write_bytes(bad)
    assert git(repo, "add", "ROADMAP.md").returncode == 0
    out = commit(repo, "-m", "activate")
    assert out.returncode == 2
    assert "UTF-8" in out.stderr
    assert git(repo, "commit", "-q", "-m", "bypassing the hook").returncode == 0
    result = lane.check_commit(repo, sha(repo), None)
    assert result["in_force"] is True and any("UTF-8" in p for p in result["problems"])


@pytest.mark.parametrize(("status", "expected"), [(2, False), (0, None), (1, None), (128, None)])
def test_head_exists_reads_only_show_ref_status_2_as_absent(
    monkeypatch: pytest.MonkeyPatch, status: int, expected: bool | None
) -> None:
    # regression (PD3-FIX-4, item 1): 'git show-ref --exists' status 2 alone means absent; any
    # other status fails closed
    real = subprocess.run

    def fake(args, *a, **kw):
        if args[:2] == ["git", "rev-parse"]:
            return subprocess.CompletedProcess(args, 1, b"", b"")
        if args[:2] == ["git", "symbolic-ref"]:
            return subprocess.CompletedProcess(args, 0, b"refs/heads/main\n", b"")
        if args[:3] == ["git", "show-ref", "--exists"]:
            return subprocess.CompletedProcess(args, status, b"", b"")
        return real(args, *a, **kw)

    monkeypatch.setattr(lane.subprocess, "run", fake)
    if expected is None:
        with pytest.raises(lane.LaneError):
            lane.head_exists(Path("."))
    else:
        assert lane.head_exists(Path(".")) is expected


def test_hook_refuses_on_a_damaged_head_ref(repo: Path) -> None:
    # regression (PD3-FIX-2 review, round 2, finding 2): a damaged ref is not an unborn branch,
    # also in step 6b's fallback
    (repo / "README.md").write_text("readme\n", encoding="utf-8")
    assert git(repo, "add", "README.md").returncode == 0
    (repo / ".git" / "refs" / "heads" / "main").write_text("not a sha\n", encoding="utf-8")
    with pytest.raises(lane.LaneError):
        lane.head_exists(repo)
    out = commit(repo, "-m", "readme")
    assert out.returncode != 0
    assert "not in force" not in out.stdout


def test_hook_refuses_an_activation_with_extra_paths(repo: Path) -> None:
    (repo / "ROADMAP.md").write_text(
        CLOSED_FORM + f"\nLanes in force from `{sha(repo)}`.\n", encoding="utf-8"
    )
    (repo / "docs" / "cli.md").write_text("extra\n", encoding="utf-8")
    assert git(repo, "add", "-A").returncode == 0
    out = commit(repo, "-m", "activate")
    assert out.returncode == 2
    assert "more than" in out.stderr


def test_this_repository_activation_record_reads() -> None:
    lane.activation(ROOT, "HEAD")  # no malformed record anywhere in the history


@pytest.mark.parametrize(
    "line",
    [
        "Lanes in force from `{e}`.",  # not the parent
        "Lanes in force from `{p}`",  # malformed (no period)
        "Lanes in force from {p}.",
    ],
)
def test_an_invalid_activation_record_fails(repo: Path, line: str) -> None:
    text = line.format(e="e" * 40, p=sha(repo))
    (repo / "ROADMAP.md").write_text(CLOSED_FORM + f"\n{text}\n", encoding="utf-8")
    commit_all(repo, "bad marker")
    (repo / "docs" / "cli.md").write_text("cli 2\n", encoding="utf-8")
    c = commit_all(repo, "free change")
    result = lane.check_commit(repo, c, None)
    assert result["in_force"] is True and result["problems"]


def open_roadmap(charter: str) -> str:
    return OPEN_FORM.replace(CHARTER, charter)


def test_a_closed_phase_does_not_reopen_on_its_old_comment(repo: Path) -> None:
    # PD3-FIX-5, item 2, A2 (the audit's replay): open, close, then the old open paragraph again
    charter = sha(repo)
    (repo / "ROADMAP.md").write_text(open_roadmap(charter), encoding="utf-8")
    opened = commit_all(repo, "open")
    first, _ = lane.commit_change(repo, opened)
    assert not [e for e in first.errors if "already" in e]
    (repo / "ROADMAP.md").write_text(CLOSED_FORM, encoding="utf-8")
    commit_all(repo, "close")
    (repo / "ROADMAP.md").write_text(open_roadmap(charter), encoding="utf-8")
    reopened = commit_all(repo, "reopen (a revert)")
    again, _ = lane.commit_change(repo, reopened)
    assert any("already opened" in e for e in again.errors)
    assert any("already open" in e for e in again.errors)


def test_an_opening_cites_a_charter_commit_in_the_history(repo: Path) -> None:
    activate(repo)
    charter = sha(repo)
    (repo / "ROADMAP.md").write_text(
        open_roadmap(charter) + f"\nLanes in force from `{sha(repo, 'HEAD~1')}`.\n",
        encoding="utf-8",
    )
    c = commit_all(repo, "open")
    change_, _ = lane.commit_change(repo, c)
    assert change_.errors == []
    (repo / "ROADMAP.md").write_text(
        open_roadmap("e" * 40) + f"\nLanes in force from `{sha(repo, 'HEAD~2')}`.\n",
        encoding="utf-8",
    )
    d = commit_all(repo, "open with an unknown charter")
    change_, _ = lane.commit_change(repo, d)
    assert any("not a commit" in e for e in change_.errors)


def test_commit_change_rename_into_tests(repo: Path) -> None:
    activate(repo)
    (repo / "tests").mkdir()
    assert git(repo, "mv", "docs/cli.md", "tests/test_cli_renamed.py").returncode == 0
    c = commit_all(repo, "rename")
    change_, _ = lane.commit_change(repo, c)
    assert ("docs/cli.md", "RO") in change_.paths
    assert ("tests/test_cli_renamed.py", "RN") in change_.paths
    assert any("approval" in p for p in lane.check_commit(repo, c, None)["problems"])


def link_commit(repo: Path, path: str, target: bytes) -> str:
    out = subprocess.run(
        ["git", "hash-object", "-w", "--stdin"], cwd=repo, input=target,
        capture_output=True, check=True,
    )  # fmt: skip
    blob = out.stdout.decode().strip()
    assert git(repo, "update-index", "--cacheinfo", f"120000,{blob},{path}").returncode == 0
    assert git(repo, "commit", "-q", "-m", "link\n\nLane-Approval: 1\n").returncode == 0
    return sha(repo)


def test_symlinked_log_in_a_commit(repo: Path) -> None:
    activate(repo)
    (repo / "docs" / "engineering").mkdir()
    (repo / "docs" / "engineering" / "log.jsonl").write_text("", encoding="utf-8")
    commit_all(repo, "log")
    c = link_commit(repo, "docs/engineering/log.jsonl", b"/etc/passwd")
    assert any("regular" in p for p in lane.check_commit(repo, c, None)["problems"])


def test_symlinked_registry_in_a_commit(repo: Path) -> None:
    # regression: a type change of the registry to a link whose target text is "[]"
    activate(repo)
    c = link_commit(repo, "calibration/OPEN-LOCKS.json", b"[]")
    assert any("regular" in p for p in lane.check_commit(repo, c, None)["problems"])


def env_push(before: str, after: str, forced: str = "false") -> dict:
    return {"EVENT": "push", "BEFORE": before, "SHA": after, "FORCED": forced}


def test_ci_range_push(repo: Path) -> None:
    a = sha(repo)
    (repo / "docs" / "cli.md").write_text("2\n", encoding="utf-8")
    b = commit_all(repo, "two")
    assert lane.ci_range(repo, env_push(a, b)) == [b]


@pytest.mark.parametrize("before", ["", "0" * 40])
def test_ci_range_absent_before_fails(repo: Path, before: str) -> None:
    with pytest.raises(lane.LaneError):
        lane.ci_range(repo, env_push(before, sha(repo)))


def test_ci_range_forced_and_reset_fail(repo: Path) -> None:
    a = sha(repo)
    (repo / "docs" / "cli.md").write_text("2\n", encoding="utf-8")
    b = commit_all(repo, "two")
    with pytest.raises(lane.LaneError):
        lane.ci_range(repo, env_push(a, b, forced="true"))
    with pytest.raises(lane.LaneError):
        lane.ci_range(repo, env_push(b, a))  # regression: a reset to an ancestor


def make_merge(repo: Path) -> tuple[str, str]:
    a = sha(repo)
    assert git(repo, "checkout", "-q", "-b", "side").returncode == 0
    (repo / "docs" / "side.md").write_text("side\n", encoding="utf-8")
    commit_all(repo, "side")
    assert git(repo, "checkout", "-q", "main").returncode == 0
    (repo / "docs" / "cli.md").write_text("main\n", encoding="utf-8")
    commit_all(repo, "main")
    assert git(repo, "merge", "-q", "--no-ff", "-m", "merge", "side").returncode == 0
    return a, sha(repo)


def test_ci_range_merge_fails(repo: Path) -> None:
    a, m = make_merge(repo)
    with pytest.raises(lane.LaneError):
        lane.ci_range(repo, env_push(a, m))
    with pytest.raises(lane.LaneError):
        lane.ci_range(repo, {"EVENT": "pull_request", "PR_BASE": a, "PR_HEAD": m})


def test_ci_range_fork_pull_request(repo: Path) -> None:
    base = activate(repo)
    assert git(repo, "checkout", "-q", "--detach").returncode == 0
    (repo / "README.md").write_text("from a fork\n", encoding="utf-8")
    head = commit_all(repo, "fork change")
    assert git(repo, "checkout", "-q", "main").returncode == 0
    env = {"EVENT": "pull_request", "PR_BASE": base, "PR_HEAD": head}
    assert lane.ci_range(repo, env) == [head]
    assert lane.check_commit(repo, head, None)["problems"]


def test_ci_range_stale_fork_before_activation_fails(repo: Path) -> None:
    # regression: a linear branch forked before activation, against an active base
    fork_point = sha(repo)
    base = activate(repo)
    assert git(repo, "checkout", "-q", fork_point).returncode == 0
    (repo / "README.md").write_text("stale fork\n", encoding="utf-8")
    head = commit_all(repo, "stale fork change")
    assert git(repo, "checkout", "-q", "main").returncode == 0
    with pytest.raises(lane.LaneError):
        lane.ci_range(repo, {"EVENT": "pull_request", "PR_BASE": base, "PR_HEAD": head})


def test_ci_range_other_events_check_nothing(repo: Path) -> None:
    assert lane.ci_range(repo, {"EVENT": "schedule"}) == []


def test_main_ci_reads_the_repository_from_the_current_directory(repo: Path) -> None:
    a = sha(repo)
    (repo / "docs" / "cli.md").write_text("2\n", encoding="utf-8")
    b = commit_all(repo, "two")
    env = {**os.environ, **env_push(a, b), "GITHUB_TOKEN": ""}
    out = subprocess.run(
        [sys.executable, "-I", str(LANE), "ci"], cwd=repo, env=env, capture_output=True, text=True
    )
    assert out.returncode == 0, out.stdout + out.stderr
    assert '"ok": true' in out.stdout


# --- the workflow's wrapper, run as CI runs it -------------------------------------------------


def git_bash() -> str | None:
    if os.name != "nt":
        return shutil.which("bash")
    found = shutil.which("git")
    if not found:
        return None
    for parent in Path(found).resolve().parents:
        candidate = parent / "bin" / "bash.exe"
        if candidate.is_file():
            return str(candidate)
    return None


def wrapper_script() -> str:
    text = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    start = text.index("- name: Lane check (the trusted revision's scripts/lane.py)")
    block = text[text.index("run: |\n", start) + len("run: |\n") : text.index("\n  test:", start)]
    return "\n".join(line[10:] for line in block.splitlines()) + "\n"


def run_wrapper(repo: Path, tmp_path: Path, env_extra: dict) -> subprocess.CompletedProcess:
    bash = git_bash()
    if bash is None:
        pytest.skip("no bash")
    script = tmp_path / "wrapper.sh"
    script.write_text(wrapper_script(), encoding="utf-8", newline="\n")
    runner_temp = tmp_path / "runner-temp"
    runner_temp.mkdir(exist_ok=True)
    env = {
        **os.environ,
        "RUNNER_TEMP": str(runner_temp).replace("\\", "/"),
        "LANE_PYTHON": sys.executable.replace("\\", "/"),
        "GITHUB_TOKEN": "",
        "FORCED": "false",
        **env_extra,
    }
    return subprocess.run(
        [bash, str(script).replace("\\", "/")], cwd=repo, env=env, capture_output=True, text=True
    )


OLD_CHECKER_COMMIT = "82a7759dca370f0a647c79d7b29f087842e72888"  # the first trusted revision
ALWAYS_PASSES = "raise SystemExit(0)\n"


def put_lane(repo: Path, source: bytes | None = None) -> str:
    (repo / "scripts").mkdir(exist_ok=True)
    target = repo / "scripts" / "lane.py"
    if source is None:
        shutil.copyfile(LANE, target)
    else:
        target.write_bytes(source)
    return commit_all(repo, "lane")


def old_checker() -> bytes:
    out = subprocess.run(
        ["git", "show", f"{OLD_CHECKER_COMMIT}:scripts/lane.py"],
        cwd=ROOT, capture_output=True, check=False,
    )  # fmt: skip
    if out.returncode != 0:
        pytest.skip("the old checker's commit is not in this clone")
    return out.stdout


def test_wrapper_runs_the_trusted_copy(repo: Path, tmp_path: Path) -> None:
    trusted = put_lane(repo)
    (repo / "docs" / "cli.md").write_text("2\n", encoding="utf-8")
    head = commit_all(repo, "two")
    out = run_wrapper(repo, tmp_path, {"EVENT": "push", "BEFORE": trusted, "SHA": head})
    assert out.returncode == 0, out.stdout + out.stderr
    # the candidate's own scripts/lane.py is never run: a broken one changes nothing
    (repo / "scripts" / "lane.py").write_text("raise SystemExit(0)\n", encoding="utf-8")
    bad = commit_all(repo, "break the checker")
    out = run_wrapper(repo, tmp_path, {"EVENT": "push", "BEFORE": head, "SHA": bad})
    assert out.returncode == 0  # not in force: the trusted copy reports, nothing fails


def test_wrapper_bootstrap_with_the_old_checker(repo: Path, tmp_path: Path) -> None:
    # regression (round 3): the old checker (82a7759d) takes its repository from its own
    # location; from the trusted worktree in the runner's folder it reads the candidate range
    trusted = put_lane(repo, old_checker())
    (repo / "docs" / "cli.md").write_text("2\n", encoding="utf-8")
    head = commit_all(repo, "two")
    out = run_wrapper(repo, tmp_path, {"EVENT": "push", "BEFORE": trusted, "SHA": head})
    assert out.returncode == 0, out.stdout + out.stderr
    assert '"ok": true' in out.stdout
    assert head in out.stdout  # it checked the candidate commit, not an empty range


def test_wrapper_without_a_trusted_checker_fails(repo: Path, tmp_path: Path) -> None:
    trusted = sha(repo)  # no scripts/lane.py at the trusted revision
    (repo / "docs" / "cli.md").write_text("2\n", encoding="utf-8")
    head = commit_all(repo, "two")
    out = run_wrapper(repo, tmp_path, {"EVENT": "push", "BEFORE": trusted, "SHA": head})
    assert out.returncode != 0


@pytest.mark.parametrize("checker", ["old", "always-passes"])
@pytest.mark.parametrize(
    "case", ["absent", "zero", "forced", "reset", "merge", "unknown", "pr-unknown-head"]
)
def test_wrapper_refuses_ranges(repo: Path, tmp_path: Path, case: str, checker: str) -> None:
    # regression (round 3): the wrapper itself refuses these, with the old trusted checker and
    # with one that always passes, so the refusal is the wrapper's own
    source = old_checker() if checker == "old" else ALWAYS_PASSES.encode()
    trusted = put_lane(repo, source)
    (repo / "docs" / "cli.md").write_text("2\n", encoding="utf-8")
    head = commit_all(repo, "two")
    env = {"EVENT": "push", "BEFORE": trusted, "SHA": head}
    if case == "absent":
        env["BEFORE"] = ""
    elif case == "zero":
        env["BEFORE"] = "0" * 40
    elif case == "forced":
        env["FORCED"] = "true"
    elif case == "reset":
        env.update(BEFORE=head, SHA=trusted)
    elif case == "unknown":
        env["BEFORE"] = "e" * 40  # a git error, not a 'no'
    elif case == "pr-unknown-head":
        # a failed 'git rev-list' with empty output is not taken for 'no merge'
        env = {"EVENT": "pull_request", "PR_BASE": trusted, "PR_HEAD": "e" * 40}
    else:
        _, merged = make_merge(repo)
        env["SHA"] = merged
    out = run_wrapper(repo, tmp_path, env)
    assert out.returncode != 0, out.stdout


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
    assert commit(repo, "-m", "readme\n\nLane-Approval: 7 as said\n").returncode == 2
    # regression: several -m values are separate paragraphs, as git commits them
    out = commit(repo, "-m", "readme", "-m", "Lane-Approval: 7")
    assert out.returncode == 0, out.stderr
    assert "lane check passed" in out.stdout


def test_hook_reads_git_style_trailers(repo: Path) -> None:
    activate(repo)
    (repo / "README.md").write_text("readme\n", encoding="utf-8")
    assert git(repo, "add", "README.md").returncode == 0
    out = commit(repo, "-m", "readme\n\nLane-Approval:7\n")
    assert out.returncode == 0, out.stderr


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
