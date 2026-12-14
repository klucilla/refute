"""F1 to F8, the blocking findings of the freeze review of v0.5.26, as assertions of the right
behaviour. Each case fails on the bundle that was reviewed, commit
``85fc99cba0e96aea79f380957a7db02a76e83b83``, and passes on this one. They go through the programs
themselves wherever a program shows the finding.

Synthetic data only, in the world of ``test_v0526_run.py``.
"""

from __future__ import annotations

import json
import shutil

import pytest

import test_v0526_run as run
from refute.core import codehash
from refute.core.codehash import code_files
from refute.core.dossier import write_manifest
from test_v0526_run import FOLDER, LIST, ONE, ROWS, Case, crlf, dumps, lines, sha, windows

made, m = run.made, run.m  # the fixtures

ROOT_FILES = ("pyproject.toml", "uv.lock")
LABELS = ("disclosure", "not_blind", "limits", "declared_limits")


# --------------------------------------------------------------- F1: E4's record, before the run


def other_input(entry: dict) -> None:
    entry["inputs_expected_sha256"][next(iter(entry["inputs_expected_sha256"]))] = "0" * 64


E4_FAULTS = {
    "no output inventory": lambda e4: e4[1].pop("outputs_sha256"),
    "another output": lambda e4: e4[1].update(outputs_sha256={"inputs.json": "0" * 64}),
    "an added output": lambda e4: e4[1]["outputs_sha256"].update({"more.json": "0" * 64}),
    "another input": lambda e4: other_input(e4[0]),
    "no inputs": lambda e4: e4[0].pop("inputs_expected_sha256"),
    "another bundle": lambda e4: e4[0]["bundle_sha256"].update({"compare/c1.py": "0" * 64}),
    "another author commit": lambda e4: e4[0].update(author_commit="0" * 40),
    "two approvals": lambda e4: e4[1].update(approval="99999"),
}


def after_this_e4(made, fault) -> None:
    made.fresh()
    e4 = made.records.e4()
    E4_FAULTS[fault](e4)
    made.log.write_bytes(lines(*e4))


@pytest.mark.parametrize("fault", E4_FAULTS)
def test_f1_the_lock_check_refuses_an_e4_that_contradicts_the_lock(m, made, tmp_path, fault):
    after_this_e4(made, fault)
    code, receipt = run.checked(m, made, tmp_path, "check", e4="yes")
    assert code == 1
    assert [p.partition(":")[0] for p in receipt["problems"]] == ["C1 would be refused"]


@windows
@pytest.mark.parametrize("fault", E4_FAULTS)
def test_f1_the_run_does_not_start_after_such_an_e4(made, fault):
    after_this_e4(made, fault)
    assert "E4" in run.not_started(made, "C1")


# ------------------------------------------------------------------ F2: the history, after the run

HISTORIES = {
    "no E4": lambda log: log[2:],
    "E4 after the run": lambda log: [*log[2:], *log[:2]],
    "E4 ended after the run began": lambda log: [log[0], log[2], log[1], log[3]],
    "E4 of another lock": lambda log: [*[e | {"lock_sha256": "0" * 64} for e in log[:2]], *log[2:]],
    "E4 of another commit": lambda log: [log[0], log[1] | {"commit": "0" * 40}, *log[2:]],
    "E4 without its output": lambda log: [log[0], log[1] | {"outputs_sha256": {}}, *log[2:]],
    "the run on another bundle": lambda log: [*log[:2], log[2] | {"bundle_sha256": {}}, log[3]],
    "the run on other inputs": lambda log: (other_input(log[2]), log)[1],
    "the run under another approval": lambda log: [*log[:2], log[2] | {"approval": "9"}, log[3]],
}


@pytest.mark.parametrize("how", HISTORIES)
def test_f2_a_run_whose_history_does_not_hold_has_no_verdict(m, made, tmp_path, how):
    top = run.ended(m, made)
    made.log.write_bytes(lines(*HISTORIES[how](made.entries())))
    run.no_dossier(m, made, top, "unresolved", tmp_path)


@pytest.mark.parametrize("how", HISTORIES)
def test_f2_the_recount_refuses_a_sealed_history_that_does_not_hold(m, made, tmp_path, how):
    """The manifest and the seal are made anew after the change, and the seal is the pushed one."""
    top = run.ended(m, made)
    assert run.build(m, made, top) == 0
    made.dossier.joinpath("logs/run-log.jsonl").write_bytes(lines(*HISTORIES[how](made.entries())))
    write_manifest(made.dossier)
    assert not run.sealed_and_counted(m, made, top, tmp_path)[1]["pass"]


# ------------------------------------------------------- F3: whether it started, and who says so

CHILD = """
import os, sys
sys.dont_write_bytecode = True
sys.path[:0] = ["calibration/v0.5.26/compare", "calibration/v0.5.26"]
import run_c1
"""
MOVED = (
    CHILD
    + """
real = os.replace
def failing(*_):
    real("run", "away")
    raise OSError("synthetic")
run_c1.os.replace = failing
sys.exit(run_c1.main(sys.argv[2:]))
"""
)
APPEARS = CHILD + 'os.mkdir("run")\nsys.exit(run_c1.main(sys.argv[2:]))\n'


@windows
@pytest.mark.parametrize(
    "child, state, outcome",
    [(MOVED, "incomplete", "INCONCLUSIVE"), (APPEARS, "unresolved", None)],
    ids=["started_and_its_folder_is_gone", "not_started_beside_another_folder"],
)
def test_f3_the_folder_alone_does_not_say_whether_it_started(m, made, child, state, outcome):
    made.ready()
    ran = run.execute(made, "C1", run.AS.format(child))
    assert ran.returncode == 0, ran.stderr
    found = run.outcome(m, made)
    assert (found["state"], found["outcome"]) == (state, outcome), found


@pytest.mark.parametrize("said", ["", "compare: starting", "compare: not started; x"])
def test_f3_a_record_that_contradicts_the_comparator(m, made, tmp_path, said):
    top = run.ended(m, made, stdout=said)
    run.no_dossier(m, made, top, "unresolved", tmp_path)


# ---------------------------------------------------------- F4: one error excuses no other row


@pytest.mark.parametrize("mismatch", [0, 1])
@pytest.mark.parametrize("how", ["not asked for", "asked for and not read"])
def test_f4_a_completed_row_needs_its_file(m, tmp_path, how, mismatch):
    """R1 is in error, and R3 and R4 read the other file. That file is taken out of the records,
    with the counters, the verdict and every digest brought up to date."""
    rows = [("R1", "J('s1_summary.json', 'absent')", "1", "exact", "12"), *ROWS[1:]]
    listed = run.FILES | ({ONE: b"other"} if mismatch else {})
    case = Case(m, tmp_path, rows=rows, sums=run.sums_of(listed)).run()
    assert case.problems() == ([], case.record())
    assert case.record()["verdict"] == ("NOT_REPRODUCIBLE" if mismatch else "INCONCLUSIVE")

    run.edited(case, "provenance.json", lambda data: data["files_read"].pop(LIST))
    counters, errors = {"checked": 1, "total": 1}, {}
    if how == "not asked for":
        run.edited(case, "c1.json", lambda data: data["files_read"].remove(LIST))
    else:
        counters = {"checked": 1, "not_compared": 1}
        errors = {"inputs": "an_input_was_refused", "integrity": "not_compared"}
    run.edited(case, "integrity.json", lambda data: data.update(counters))
    record = m.verdict.c1_verdict(
        case.read("c1.json")["rows"], case.read("integrity.json"), errors, [r[0] for r in rows]
    )
    package = {"verdicts": {"C1": record}, "comparator_errors": errors}
    run.edited(case, "verdicts.json", lambda data: data.update(package))
    problems, rebuilt = case.problems()
    assert problems and rebuilt is None


# ------------------------------------------------------- F5: the environment is that of the lock


def more(path) -> None:
    path.write_bytes(path.read_bytes() + b"# more\n")


@pytest.mark.parametrize("change", [more, crlf])
@pytest.mark.parametrize("name", ROOT_FILES)
def test_f5_a_root_file_changed_before_the_dossier_never_enters_it(m, made, tmp_path, name, change):
    top = run.ended(m, made)
    locked = (top / name).read_bytes()
    change(top / name)
    assert run.build(m, made, top) == 0
    assert (made.dossier / "environment" / name).read_bytes() == locked
    assert run.sealed_and_counted(m, made, top, tmp_path)[1]["pass"]


@pytest.mark.parametrize("change", [more, crlf])
@pytest.mark.parametrize("name", ROOT_FILES)
def test_f5_a_root_file_changed_after_the_seal_spoils_no_recount(m, made, tmp_path, name, change):
    top = run.ended(m, made)
    assert run.build(m, made, top) == 0
    core, receipt = run.sealed_and_counted(m, made, top, tmp_path)
    assert receipt["pass"]
    change(top / name)
    assert run.recount(m, made, top, tmp_path, core, "later.json")[0] == 0


# --------------------------------------------- F6: the receipt of a damaged running installation


def not_found(monkeypatch) -> None:
    def failing():
        raise codehash.CodeHashError("synthetic")

    monkeypatch.setattr(codehash, "project_root", failing)


def not_importable(monkeypatch) -> None:
    import sys

    for name in ("refute.core", "refute.core.lock"):
        monkeypatch.setitem(sys.modules, name, None)


@pytest.mark.parametrize("damage", [not_found, not_importable])
@pytest.mark.parametrize("name", ROOT_FILES)
def test_f6_the_clones_root_files_are_on_record_whatever_happens_to_the_running_refute(
    m, made, tmp_path, monkeypatch, name, damage
):
    top = made.fresh()
    locked = sha((top / name).read_bytes())
    more(top / name)
    with monkeypatch.context() as patch:
        damage(patch)
        code, receipt = run.checked(m, made, tmp_path, "damaged", top=top)
    entry = receipt["root_files"]["the clone"][name]
    found = sha((top / name).read_bytes())
    assert entry == {"frozen_sha256": locked, "found_sha256": found, "result": "TAMPERED"}
    assert code == 1 and f"{name} of the clone: TAMPERED" in receipt["problems"]
    assert any("the running refute cannot be used" in p for p in receipt["problems"])


@pytest.mark.parametrize("how", [more, crlf, lambda path: path.unlink()])
@pytest.mark.parametrize("name", ROOT_FILES)
def test_f6_the_running_root_files_are_compared_when_the_root_is_refused(
    m, made, tmp_path, monkeypatch, name, how
):
    other = tmp_path / "other"
    for path in code_files(made.main):
        place = other / path.relative_to(made.main)
        place.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, place)
    how(other / name)
    made.fresh()
    with monkeypatch.context() as patch:
        patch.setattr(codehash, "__file__", str(other / "src/refute/core/codehash.py"))
        not_found(patch)
        code, receipt = run.checked(m, made, tmp_path, "running")
    files = receipt["root_files"]
    assert code == 1 and files["the running refute"][name]["result"] == "TAMPERED"
    assert {entry["result"] for entry in files["the clone"].values()} == {"SAME"}


# ---------------------------------------------- F7: an edit after the lock is called TAMPERED


@pytest.mark.parametrize("name", ["c1_manifest.csv", "compare/c1.py", "README.md"])
def test_f7_a_change_of_line_ends_is_tampered_in_the_receipt(m, made, tmp_path, name):
    """``refute verify`` gives PASS, as it hashes text with LF."""
    top = made.fresh()
    good = run.checked(m, made, tmp_path, "good")[1]
    crlf(top / FOLDER / name)
    code, receipt = run.checked(m, made, tmp_path, "check", top=top)
    assert code == 1 and receipt["refute_verify"] == "PASS"
    assert receipt.get("raw_bundle") == {"result": "TAMPERED", "files": {name: "TAMPERED"}}
    assert f"{name} of the bundle: TAMPERED" in receipt["problems"]
    assert good["pass"] and good["raw_bundle"] == {"result": "SAME", "files": {}}


def test_f7_what_cannot_be_read_is_not_called_tampered_and_hides_nothing(m, made, tmp_path):
    top = made.fresh()
    (top / FOLDER / "pins.json").unlink()
    (top / FOLDER / "pins.json").mkdir()
    receipt = run.checked(m, made, tmp_path, "one", top=top)[1]
    assert receipt.get("raw_bundle") == {
        "result": "UNREADABLE",
        "files": {"pins.json": "UNREADABLE"},
    }
    crlf(top / FOLDER / "inputs.py")
    (top / FOLDER / "added.txt").write_bytes(b"x")
    (top / FOLDER / "gen_claim.py").unlink()
    receipt = run.checked(m, made, tmp_path, "more", top=top)[1]
    changed = dict.fromkeys(("added.txt", "gen_claim.py", "inputs.py"), "TAMPERED")
    assert receipt["raw_bundle"]["result"] == "TAMPERED"
    assert receipt["raw_bundle"]["files"] == changed | {"pins.json": "UNREADABLE"}


# -------------------------------------------------- F8: what goes with every result, and when


def test_f8_the_recount_has_the_labels_and_a_failed_one_has_no_verdict(m, made, tmp_path):
    top = run.ended(m, made)
    assert run.build(m, made, top) == 0
    core, receipt = run.sealed_and_counted(m, made, top, tmp_path)
    said = json.loads((made.dossier / "verdict.json").read_text(encoding="utf-8"))
    for name in ("verdict", "coverage", "inputs_checked", *LABELS):
        assert receipt.get(name) == said[name], name
    (made.dossier / "README.md").write_bytes(b"another text\n")
    code, receipt = run.recount(m, made, top, tmp_path, core, "failed.json")
    assert code == 4 and receipt["problems"]
    assert [receipt[name] for name in ("verdict", "coverage", "inputs_checked")] == [None] * 3
    for name in LABELS:
        assert receipt.get(name) == said[name], name
    assert "REPRODUCED" not in dumps(receipt["problems"]).decode()
