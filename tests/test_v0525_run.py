"""What comes after the freeze of v0.5.25: the locked bundle, the run, its verdict and its dossier.

Conditions C-11, C-15, C-19 to C-24, C-28, C-35 to C-37 and the claim, on synthetic data only: the
author's repository, the preprint, the manifest, the claim and its lock are written by this file,
in temporary folders. No real input is read, no row of the real manifest is evaluated, and the lock
made here is of a synthetic claim in a temporary repository. The recorder's own tests are Windows
only.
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
import subprocess
import sys
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from refute.cli import app
from refute.core.claim import load_claim
from refute.core.codehash import code_files
from refute.core.lock import create_lock
from test_v0525_c1 import blob_id, executed, make_repo

ROOT = Path(__file__).resolve().parents[1]
FOLDER = "calibration/v0.5.25"
BUNDLE = ROOT / FOLDER
DOCS = ROOT / "docs" / "validation" / "v0.5.25"
FOLDERS = (BUNDLE, BUNDLE / "compare", BUNDLE / "revalidation")
NAMES = ("grammar", "inputs", "c1", "record", "bundle", "verdict", "run_c1", "effective", "execute")
NAMES += ("check_bundle", "dossier", "gen_claim")
OUTPUTS = ["c1.json", "integrity.json", "provenance.json", "verdicts.json"]
APPROVAL = "12345"


class Modules:
    def __init__(self, names):
        for name in names:
            setattr(self, name, importlib.import_module(name))


@pytest.fixture
def m(monkeypatch):
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    monkeypatch.setattr(sys, "path", [*map(str, FOLDERS), *sys.path])
    for name in NAMES:
        monkeypatch.delitem(sys.modules, name, raising=False)
    yield Modules(NAMES)
    for name in NAMES:
        sys.modules.pop(name, None)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def dumps(data) -> bytes:
    return (json.dumps(data, sort_keys=True, indent=1) + "\n").encode()


# -------------------------------------------------------------------------- the synthetic author

ONE, LIST = "selection/out/s1_summary.json", "candidates_final.csv"
FILES = {ONE: b'{"n": 12, "frac": 0.9961}', LIST: b"system,n_bodies\na,4\na,4\nb,7\n"}
ROWS = [
    ("R1", "J('s1_summary.json', 'n')", "1", "exact", "12"),
    ("R2", "J('s1_summary.json', 'frac')", "100", "round:1", "99.6"),
    ("R3", "distinct(ROWS(), 'system')", "1", "exact", "2"),
    ("R4", "3.0 / len(ROWS())", "1", "round:2", "1.00"),
]


def manifest_of(rows=ROWS) -> bytes:
    out = io.StringIO(newline="")
    fields = "id,check_line,page,printed_form,expr,scale,predicate,printed_value,note".split(",")
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(fields)
    for name, expr, scale, predicate, printed in rows:
        writer.writerow([name, 1, 1, "x", expr, scale, predicate, printed, ""])
    return out.getvalue().encode()


def sums_of(files) -> bytes:
    return "".join(f"{sha(data)}  {name}\n" for name, data in sorted(files.items())).encode()


def author(files=FILES, sums=None) -> dict[str, bytes]:
    listed = sums_of(files) if sums is None else sums
    return dict(files) | {"SHA256SUMS": listed, "check_paper_numbers.py": b"raise SystemExit\n"}


class Case:
    """The comparator on a synthetic bundle, without a lock: ``run_c1.compare`` takes the snapshot
    as it is. ``fixed``: the files whose SHA-256 the input list gives, when they are not the ones
    of the repository."""

    def __init__(self, m, tmp_path, files=FILES, rows=ROWS, sums=None, fixed=None, ids=None):
        self.m, self.repo, self.top = m, tmp_path / "repo", tmp_path / "top"
        there = author(files, sums)
        commit = make_repo(self.repo, there)
        listed = {n: sha(x) for n, x in (there | (fixed or {})).items() if n.endswith(("n", "v"))}
        listed |= {"SHA256SUMS": sha((there | (fixed or {}))["SHA256SUMS"])}
        pins = {"author_commit": commit, "c1_expected_ids": ids or [r[0] for r in rows]}
        self.files = {
            "pins.json": dumps(pins),
            "expected_inputs.json": dumps({"c1_inputs": listed}),
            "c1_manifest.csv": manifest_of(rows),
            "evidence.json": (BUNDLE / "evidence.json").read_bytes(),
        }
        for name, data in self.files.items():
            (self.top / FOLDER).mkdir(parents=True, exist_ok=True)
            (self.top / FOLDER / name).write_bytes(data)
        self.snapshot = m.bundle.Snapshot("k" * 40, "v" * 40, "d" * 64, {}, self.files)
        self.results = tmp_path / "results"

    def run(self):
        self.results.mkdir()
        self.m.run_c1.compare(self.snapshot, self.repo, self.results, self.top)
        return self

    def read(self, name):
        return json.loads((self.results / name).read_text(encoding="utf-8"))

    def record(self):
        return self.read("verdicts.json")["verdicts"]["C1"]

    def errors(self):
        return self.read("verdicts.json")["comparator_errors"]

    def problems(self):
        recorded = {f"run/results/{n}": sha((self.results / n).read_bytes()) for n in OUTPUTS}
        return self.m.effective.problems_of(self.snapshot, self.results, recorded)


# ------------------------------------------------------------------------------ the verdict table

CLEAN = {"checked": 10, "total": 10, "pin_failures": 0, "unlisted": 0, "not_compared": 0}
IDS = [f"C1-{n:02d}" for n in range(1, 55)]


def given(**changed) -> list[dict]:
    return [{"id": i, "status": changed.get(i.replace("-", "_"), "pass")} for i in IDS]


@pytest.mark.parametrize(
    "rows, integrity, errors, expected",
    [
        (given(), {}, {}, "REPRODUCED"),
        (given(C1_07="fail"), {}, {}, "NOT_REPRODUCED"),
        (given(C1_07="error"), {}, {}, "INCONCLUSIVE"),
        (given(C1_07="error", C1_08="fail"), {}, {}, "INCONCLUSIVE"),
        (given(**{i.replace("-", "_"): "error" for i in IDS}), {}, {}, "INCONCLUSIVE"),
        ([], {}, {}, "INCONCLUSIVE"),
        (given()[:-1], {}, {}, "INCONCLUSIVE"),
        ([*given(), {"id": "C1-55", "status": "pass"}], {}, {}, "INCONCLUSIVE"),
        ([*given()[:-1], given()[0]], {}, {}, "INCONCLUSIVE"),
        (given(), {"pin_failures": 1}, {}, "NOT_REPRODUCIBLE"),
        (given(C1_07="fail"), {"pin_failures": 1}, {}, "NOT_REPRODUCIBLE"),
        (given(C1_07="error"), {"pin_failures": 1}, {}, "NOT_REPRODUCIBLE"),
        # a failure on Refute's side comes first: a defect is counted only under valid provenance
        (given(), {"pin_failures": 1}, {"inputs": "an_input_was_refused"}, "INCONCLUSIVE"),
        (given(C1_07="fail"), {}, {"bundle": "changed_during_the_run"}, "INCONCLUSIVE"),
        (given()[:-1], {"pin_failures": 1}, {}, "INCONCLUSIVE"),
        (given(), {"unlisted": 3, "checked": 7}, {}, "REPRODUCED"),
        (given(), {"not_compared": 1}, {"integrity": "not_compared"}, "INCONCLUSIVE"),
        # the counter alone is enough, whether or not a failure is named, a mismatch included
        (given(), {"checked": 9, "not_compared": 1}, {}, "INCONCLUSIVE"),
        (given(), {"checked": 9, "not_compared": 1, "pin_failures": 1}, {}, "INCONCLUSIVE"),
    ],
)
def test_verdict_table(m, rows, integrity, errors, expected):
    record = m.verdict.c1_verdict(rows, CLEAN | integrity, errors, IDS)
    assert record["verdict"] == expected
    assert record["completed"] == sum(r["status"] != "error" for r in rows)
    assert record["expected"] == 54 and record["verdict"] != "FRAGILE"


def test_no_expected_row_is_never_a_pass(m):
    assert m.verdict.c1_verdict([], CLEAN, {}, [])["verdict"] == "INCONCLUSIVE"


def test_the_labels_and_the_disclosure_are_the_roadmaps_and_the_openings(m):
    roadmap = " ".join((ROOT / "ROADMAP.md").read_text(encoding="utf-8").split())
    assert list(m.verdict.LIMITS) == ["v0.5.22", "v0.5.23", "v0.5.24"]
    for label in m.verdict.LIMITS.values():
        assert f"'{label}'" in roadmap
    opening = (DOCS / "open-v0525-body.md").read_text(encoding="utf-8")
    assert m.verdict.DISCLOSURE in " ".join(opening.split())
    assert m.gen_claim.DISCLOSURE == m.verdict.DISCLOSURE


# --------------------------------------------------------------------------------- the comparator


def test_the_comparator_reproduces_and_the_package_agrees(m, tmp_path):
    case = Case(m, tmp_path).run()
    assert case.record()["verdict"] == "REPRODUCED" and case.errors() == {}
    assert case.record()["integrity"] == CLEAN | {"checked": 2, "total": 2}
    assert [r["value"] for r in case.read("c1.json")["rows"]] == [12, 0.9961, 2, 1.0]
    assert sorted(p.name for p in case.results.iterdir()) == OUTPUTS
    problems, rebuilt = case.problems()
    assert problems == [] and rebuilt == case.record()
    assert rebuilt["disclosure"] and rebuilt["not_blind"] and len(rebuilt["limits"]) == 3


MORE = {
    "one": 253,
    "near": 6452.5,
    "tiny": 8.04e-5,
    "big": 4.97e35,
    "strict": "false",
    "neg": -0.04,
}
MORE |= {"by": {"4": 209, "5": 33, "6": 1, "7": 1}, "items": [{"k": 2}, {"k": 3}]}
EVERY_KIND = [
    ("R1", "J('s1_summary.json', 'one')", "1", "rel:0.0", "253"),
    ("R2", "J('s1_summary.json', 'near')", "1", "rel:0.001", "6450"),
    ("R3", "J('s1_summary.json', 'tiny')", "1", "sig:1", "8e-05"),
    ("R4", "J('s1_summary.json', 'big')", "1", "sig:1", "5e+35"),
    ("R5", "J('s1_summary.json', 'strict')", "1", "exact", '"false"'),
    ("R6", "counts(J('s1_summary.json', 'by'))", "1", "exact", "[209, 33, 1, 1]"),
    ("R7", "[J('s1_summary.json', 'one'), 2]", "1", "exact", "[253, 2]"),
    ("R8", "sum_key(J('s1_summary.json', 'items'), 'k') / 2", "1", "range:-0.5:2.5", "2"),
    ("R9", "J('s1_summary.json', 'neg')", "100", "round:0", "-4"),
    ("R10", "int(ROWS()[0]['n_bodies'])", "1", "exact", "4"),
    ("R11", "sqrt(2 * 8) ** 2 / 3", "1", "round:2", "5.33"),
]


def test_every_kind_of_predicate_and_value_survives_the_records(m, tmp_path):
    """The effective verifier compares each value again after its way through JSON. The kinds are
    those of the real manifest, read as text: none of its rows is evaluated."""
    files = FILES | {ONE: json.dumps(MORE).encode()}
    case = Case(m, tmp_path, files=files, rows=EVERY_KIND).run()
    assert [r["status"] for r in case.read("c1.json")["rows"]] == ["pass"] * len(EVERY_KIND)
    assert case.record()["verdict"] == "REPRODUCED" and case.problems() == ([], case.record())
    with open(BUNDLE / "c1_manifest.csv", encoding="utf-8", newline="") as f:
        real = {row["predicate"].partition(":")[0] for row in csv.DictReader(f)}
    assert real <= {row[3].partition(":")[0] for row in EVERY_KIND}


def test_every_kind_of_predicate_outside_survives_the_records(m, tmp_path):
    wrong = {"exact": "7", "rel": "999", "sig": "3", "round": "77"}
    rows = [(*r[:4], wrong.get(r[3].partition(":")[0], r[4])) for r in EVERY_KIND]
    rows[7] = (*EVERY_KIND[7][:3], "range:2.6:3", "2")
    files = FILES | {ONE: json.dumps(MORE).encode()}
    case = Case(m, tmp_path, files=files, rows=rows).run()
    assert [r["status"] for r in case.read("c1.json")["rows"]] == ["fail"] * len(rows)
    assert case.record()["verdict"] == "NOT_REPRODUCED" and case.problems() == ([], case.record())


def test_a_row_outside_its_predicate(m, tmp_path):
    case = Case(m, tmp_path, rows=[*ROWS[:3], ("R4", *ROWS[3][1:4], "1.01")]).run()
    assert case.record()["verdict"] == "NOT_REPRODUCED" and case.record()["failed"] == 1
    assert case.problems()[0] == []


@pytest.mark.parametrize(
    "expr, predicate, printed, status",
    [
        ("J('s1_summary.json', 'absent')", "exact", "1", "error"),
        ("J('s1_summary.json')", "exact", "1", "fail"),  # a value the evidence does not hold
        ("ROWS()[0]['n_bodies']", "round:0", "4", "error"),  # a text, though it reads 4
        ("len(ROWS()) / 0", "round:0", "1", "error"),
    ],
)
def test_a_row_that_gives_no_number_never_passes(m, tmp_path, expr, predicate, printed, status):
    case = Case(m, tmp_path, rows=[*ROWS[:3], ("R4", expr, "1", predicate, printed)]).run()
    row = case.read("c1.json")["rows"][3]
    assert row["status"] == status and row["value"] is None
    assert case.record()["verdict"] == ("INCONCLUSIVE" if status == "error" else "NOT_REPRODUCED")
    assert case.problems()[0] == []


def test_a_genuine_mismatch_with_the_authors_own_list(m, tmp_path):
    sums = sums_of(FILES | {LIST: b"something else"})
    case = Case(m, tmp_path, sums=sums).run()
    assert case.record()["verdict"] == "NOT_REPRODUCIBLE" and case.errors() == {}
    assert case.record()["integrity"]["pin_failures"] == 1
    assert case.problems()[0] == []


def test_a_file_the_author_does_not_list_is_reported_and_decides_nothing(m, tmp_path):
    case = Case(m, tmp_path, sums=sums_of({ONE: FILES[ONE]})).run()
    assert case.record()["verdict"] == "REPRODUCED"
    assert case.record()["integrity"] == CLEAN | {"checked": 1, "total": 2, "unlisted": 1}


@pytest.mark.parametrize(
    "extra, not_compared",
    [
        (b"not-a-digest  candidates_final.csv\n", 0),
        (b"0123\n", 0),
        (f"{'0' * 64}  {LIST}\n".encode(), 1),  # the same file twice, with another digest
        (f"{sha(FILES[LIST])}  {LIST}\n".encode(), 1),  # and with the same one
        (b"\xff\xfe\n", 2),
    ],
)
def test_a_list_that_cannot_be_read_without_doubt_is_no_defect(m, tmp_path, extra, not_compared):
    case = Case(m, tmp_path, sums=sums_of(FILES) + extra).run()
    assert case.record()["verdict"] == "INCONCLUSIVE" and case.errors()["integrity"]
    assert case.record()["integrity"]["pin_failures"] == 0
    assert case.record()["integrity"]["not_compared"] == not_compared


WRONG = "0" * 64


@pytest.mark.parametrize(
    "line",
    [
        f"{WRONG}  **{LIST}",  # two markers: which file is named is not certain
        f"{WRONG} ***{LIST}",
        f"{WRONG}  *{LIST}",
        f"{WRONG}  {LIST} ",  # a blank is part of a name
        f"{WRONG}   {LIST}",
        f" {WRONG}  {LIST}",
        f"{WRONG} {LIST}",  # one separator is missing
        f"{WRONG}\t{LIST}",
        f"{WRONG}  {LIST}\t",
        f"\\{WRONG}  {LIST}",  # the form for a name with a backslash or a line end
        f"{WRONG}0  {LIST}",
    ],
)
def test_a_malformed_line_is_never_the_authors_mismatch(m, tmp_path, line):
    """The line has a digest that is not the file's. Read loosely it would name the file, and the
    verdict would be a defect of the author's."""
    sums = sums_of({ONE: FILES[ONE]}) + line.encode() + b"\n"
    case = Case(m, tmp_path, sums=sums).run()
    assert case.record()["verdict"] == "INCONCLUSIVE"
    assert case.errors() == {"integrity": "sums_malformed"}
    assert case.record()["integrity"]["pin_failures"] == 0


@pytest.mark.parametrize("marker, end", [(" ", "\n"), ("*", "\n"), (" ", "\r\n")])
@pytest.mark.parametrize("good", [True, False])
def test_the_forms_that_sha256sum_writes_are_read(m, tmp_path, marker, end, good):
    digests = {ONE: sha(FILES[ONE]), LIST: sha(FILES[LIST]) if good else WRONG}
    sums = "".join(f"{x} {marker}{name}{end}" for name, x in digests.items()).encode()
    case = Case(m, tmp_path, sums=sums).run()
    assert case.record()["verdict"] == ("REPRODUCED" if good else "NOT_REPRODUCIBLE")
    assert case.errors() == {} and case.record()["integrity"]["checked"] == 2


BOOLEANS = {"items": [{"k": 2}, {"k": True}], "by": {"1": 2, "2": True, "9": 5}, "flag": True}
BOOLEANS |= {"plain": [{"k": 2}, {"k": 1}], "under": {"1": 2, "2": 1, "9": True}}


@pytest.mark.parametrize(
    "expr, printed, status",
    [
        ("sum_key(J('s1_summary.json', 'items'), 'k')", "3", "error"),
        ("sum_lt(J('s1_summary.json', 'by'), 5)", "3", "error"),
        ("sum_lt(J('s1_summary.json', 'by'), J('s1_summary.json', 'flag'))", "0", "error"),
        ("int(J('s1_summary.json', 'flag'))", "1", "error"),
        ("float(J('s1_summary.json', 'flag'))", "1.0", "error"),
        ("sqrt(J('s1_summary.json', 'flag'))", "1.0", "error"),
        ("hypot(J('s1_summary.json', 'flag'), 0)", "1.0", "error"),
        ("distinct_ge(ROWS(), 'system', 'n_bodies', J('s1_summary.json', 'flag'))", "2", "error"),
        # the same sums with numbers, and a text that the author converts
        ("sum_key(J('s1_summary.json', 'plain'), 'k')", "3", "pass"),
        ("sum_lt(J('s1_summary.json', 'under'), 5)", "3", "pass"),
        ("int(ROWS()[0]['n_bodies'])", "4", "pass"),
        ("sum_key(J('s1_summary.json', 'plain'), 'absent')", "3", "error"),
    ],
)
def test_a_truth_value_is_never_part_of_a_number(m, tmp_path, expr, printed, status):
    """Python adds and converts true as 1, so each of these would give the printed value."""
    files = FILES | {ONE: json.dumps(json.loads(FILES[ONE]) | BOOLEANS).encode()}
    rows = [*ROWS[:3], ("R4", expr, "1", "exact", printed)]
    case = Case(m, tmp_path, files=files, rows=rows).run()
    row = case.read("c1.json")["rows"][3]
    assert row["status"] == status
    assert case.record()["verdict"] == ("REPRODUCED" if status == "pass" else "INCONCLUSIVE")
    assert case.problems()[0] == []


@pytest.mark.parametrize("name", [ONE, LIST, "SHA256SUMS"])
def test_an_input_that_is_not_the_fixed_one(m, tmp_path, name):
    """The repository's object is valid, and is not the one fixed before the lock. Its bytes reach
    no evaluation and no comparison with the author's list."""
    case = Case(m, tmp_path, fixed={name: b"what was fixed"}).run()
    assert case.record()["verdict"] == "INCONCLUSIVE"
    assert case.errors()["inputs"] == "an_input_was_refused"
    assert name not in case.read("provenance.json")["files_read"]
    for row in case.read("c1.json")["rows"]:
        if row["status"] == "error":
            assert row["value"] is None and row["error_class"] == "input_not_fixed"
    assert any(r["status"] == "error" for r in case.read("c1.json")["rows"]) == (
        name != "SHA256SUMS"
    )
    assert case.problems()[0]


def test_an_input_absent_from_the_commit(m, tmp_path):
    rows = [*ROWS[:3], ("R4", "J('s2_summary.json', 'n')", "1", "exact", "1")]
    case = Case(m, tmp_path, rows=rows).run()
    assert case.read("c1.json")["rows"][3]["error_class"] == "input_absent"
    assert case.record()["verdict"] == "INCONCLUSIVE" and case.problems()[0]


def test_a_corrupt_object_is_refutes_side(m, tmp_path):
    case = Case(m, tmp_path)
    oid = blob_id(FILES[LIST])
    path = case.repo / ".git" / "objects" / oid[:2] / oid[2:]
    other = blob_id(FILES[ONE])
    os.chmod(path, 0o644)
    path.write_bytes((path.parents[1] / other[:2] / other[2:]).read_bytes())
    case.run()
    assert case.record()["verdict"] == "INCONCLUSIVE" and case.errors()["inputs"]
    assert case.record()["integrity"]["pin_failures"] == 0


def test_a_repository_that_is_not_there_or_not_local(m, tmp_path):
    for k, place in enumerate((tmp_path / "nowhere", Path("//host/share/repo"))):
        case = Case(m, tmp_path / str(k))
        case.repo = place
        case.run()
        assert case.record()["verdict"] == "INCONCLUSIVE"
        assert case.errors() == {"inputs": "tree_not_verified"}
        assert case.record()["completed"] == 0 and case.problems()[0]


def test_one_buffer_feeds_everything(m, tmp_path, monkeypatch):
    """A reader that gives other bytes the second time: each file is asked for once, and the value,
    the comparison and the provenance come from that one answer."""
    case, asked = Case(m, tmp_path), []
    real = m.inputs.Objects.get

    def swapping(self, oid, kind):
        data = real(self, oid, kind)
        if kind == "blob":
            asked.append(oid)
            if asked.count(oid) > 1:
                return b'{"n": 13, "frac": 0.5}'
        return data

    monkeypatch.setattr(m.inputs.Objects, "get", swapping)
    case.run()
    assert len(asked) == len(set(asked)) == 3
    assert case.record()["verdict"] == "REPRODUCED"
    assert case.read("provenance.json")["files_read"][ONE] == sha(FILES[ONE])


@pytest.mark.parametrize("name", ["pins.json", "expected_inputs.json", "c1_manifest.csv"])
def test_a_configuration_file_changed_during_the_run(m, tmp_path, monkeypatch, name):
    """C-36: the run goes on with the snapshot, and the change ends any definitive verdict."""
    case = Case(m, tmp_path)
    real = m.run_c1.rows_of

    def changing(*args):
        (case.top / FOLDER / name).write_bytes(b"{}")
        return real(*args)

    monkeypatch.setattr(m.run_c1, "rows_of", changing)
    case.run()
    assert [r["status"] for r in case.read("c1.json")["rows"]] == ["pass"] * 4
    assert case.errors() == {"bundle": "changed_during_the_run"}
    assert case.record()["verdict"] == "INCONCLUSIVE" and case.problems()[0]


def test_an_output_over_its_bound_is_not_written(m, tmp_path, monkeypatch):
    monkeypatch.setattr(m.run_c1, "OUTPUT_CAP", 100)
    case = Case(m, tmp_path)
    with pytest.raises(ValueError, match="bound"):
        case.run()
    assert list(case.results.iterdir()) == []


# ---------------------------------------------------------------------------- the package's records


def edited(case, name, change):
    """One output changed, with every digest of it brought up to date: what is refused is the
    content, not only a hash."""
    data = case.read(name)
    change(data)
    (case.results / name).write_bytes(dumps(data))
    if name != "provenance.json":
        prov = case.read("provenance.json")
        prov["outputs"][name] = sha(dumps(data))
        (case.results / "provenance.json").write_bytes(dumps(prov))


def put(*path, value):
    def change(data):
        for key in path[:-1]:
            data = data[key]
        data[path[-1]] = value

    return change


VERDICT = ("verdicts", "C1")
TAMPERED = [
    ("verdicts.json", put(*VERDICT, "verdict", value="NOT_REPRODUCED")),
    ("verdicts.json", put(*VERDICT, "completed", value=3)),
    ("verdicts.json", put(*VERDICT, "limits", value={})),
    ("verdicts.json", put("verdicts", "C2", value={})),
    ("verdicts.json", put("comparator_errors", value={"other": "x"})),
    ("verdicts.json", put("extra", value=1)),
    ("c1.json", put("rows", 0, "value", value=13)),
    ("c1.json", put("rows", 0, "value", value=None)),
    ("c1.json", put("rows", 0, "value", value=True)),
    ("c1.json", put("rows", 0, "status", value="fail")),
    ("c1.json", put("rows", 0, "status", value="PASS")),
    ("c1.json", put("rows", 0, "status", value="error")),
    ("c1.json", put("rows", 0, "id", value="R2")),
    ("c1.json", put("rows", 0, "id", value="R9")),
    ("c1.json", put("rows", 1, "predicate", value="round:0")),
    ("c1.json", put("rows", value=[])),
    ("c1.json", put("rows", value=None)),
    ("c1.json", put("files_read", value=[ONE])),
    ("c1.json", lambda data: data["rows"].append(dict(data["rows"][0]))),
    ("integrity.json", put("checked", value=1)),
    ("integrity.json", put("checked", value=True)),
    ("integrity.json", put("pin_failures", value=3)),
    ("integrity.json", lambda data: data.pop("unlisted")),
    ("provenance.json", put("commit", value="0" * 40)),
    ("provenance.json", put("lock_sha256", value="0" * 64)),
    ("provenance.json", put("author_commit", value="0" * 40)),
    ("provenance.json", put("files_read", ONE, value="0" * 64)),
    ("provenance.json", put("files_read", ONE, value=None)),
    ("provenance.json", lambda data: data["files_read"].pop(ONE)),
    ("provenance.json", lambda data: data["files_read"].pop("SHA256SUMS")),
    ("provenance.json", put("files_read", "other", value="0" * 64)),
    ("provenance.json", put("bundle_sha256", "pins.json", value="0" * 64)),
    ("provenance.json", put("outputs", "c1.json", value="0" * 64)),
    ("provenance.json", lambda data: data.pop("python")),
]


@pytest.fixture(scope="module")
def finished(tmp_path_factory):
    """One run that gives REPRODUCED, for the tests that change a copy of its outputs."""
    kept = dict(sys.modules)
    path, flag = list(sys.path), sys.dont_write_bytecode
    sys.path[:0], sys.dont_write_bytecode = list(map(str, FOLDERS)), True
    try:
        for name in NAMES:
            sys.modules.pop(name, None)
        yield Case(Modules(NAMES), tmp_path_factory.mktemp("finished")).run()
    finally:
        sys.path[:], sys.dont_write_bytecode = path, flag
        for name in NAMES:
            sys.modules.pop(name, None)
            if name in kept:
                sys.modules[name] = kept[name]


def copied(finished, tmp_path):
    case = object.__new__(Case)
    case.__dict__ |= finished.__dict__ | {"results": tmp_path / "results"}
    shutil.copytree(finished.results, case.results)
    return case


@pytest.mark.parametrize("k", range(len(TAMPERED)))
def test_package_with_records_that_do_not_agree(finished, tmp_path, k):
    case = copied(finished, tmp_path)
    assert case.problems()[0] == []
    edited(case, *TAMPERED[k])
    problems, rebuilt = case.problems()
    assert problems and rebuilt is None


@pytest.mark.parametrize(
    "counters, errors",
    [
        ({"checked": 1, "not_compared": 1}, {}),
        ({"checked": 1, "not_compared": 1, "pin_failures": 1}, {}),
        ({"pin_failures": 1}, {"integrity": "not_compared"}),
        ({}, {"integrity": "sums_unreadable"}),
        ({"checked": 1, "not_compared": 1}, {"integrity": "sums_unreadable"}),
        ({}, {"inputs": "an_input_was_refused"}),
    ],
)
def test_package_whose_counters_and_failures_do_not_agree(finished, tmp_path, counters, errors):
    """The sums add up, the digests are right and the packaged verdict is the one these counters
    give: only what the counters and the failures say of each other is wrong."""
    case = copied(finished, tmp_path)
    edited(case, "integrity.json", lambda data: data.update(counters))
    ids = [row[0] for row in ROWS]
    rows, integrity = case.read("c1.json")["rows"], case.read("integrity.json")
    record = case.m.verdict.c1_verdict(rows, integrity, errors, ids)
    package = {"verdicts": {"C1": record}, "comparator_errors": errors}
    edited(case, "verdicts.json", lambda data: data.update(package))
    problems, rebuilt = case.problems()
    assert problems and rebuilt is None


@pytest.mark.parametrize(
    "name", ["results/extra.json", "results.partial/c1.json", "stray", "results/c1.json/"]
)
def test_package_whose_record_lists_another_file(finished, tmp_path, name):
    """A file that was there when the process ended and is gone now: the four that are left are
    intact, and the record still says that the run had made something else."""
    case = copied(finished, tmp_path)
    recorded = {f"run/results/{n}": sha((case.results / n).read_bytes()) for n in OUTPUTS}
    recorded[f"run/{name}"] = sha(b"gone")
    assert case.m.effective.problems_of(case.snapshot, case.results, recorded)[0]


@pytest.mark.parametrize("name", OUTPUTS)
def test_package_that_is_not_exactly_the_four_outputs(finished, tmp_path, name):
    for k, spoil in enumerate(
        (
            lambda p: p.unlink(),
            lambda p: p.write_bytes(p.read_bytes()[:-20]),
            lambda p: p.write_bytes(b""),
            lambda p: p.write_bytes(b'{"a": 1, "a": 1}'),
            lambda p: p.write_bytes(p.read_bytes() + b"\n"),  # another file with the same content
            lambda p: p.with_name("extra.json").write_bytes(b"{}"),
            lambda p: p.rename(p.with_name(name.upper() + "x")),
        )
    ):
        case = copied(finished, tmp_path / str(k))
        recorded = {f"run/results/{n}": sha((case.results / n).read_bytes()) for n in OUTPUTS}
        spoil(case.results / name)
        problems, _ = case.m.effective.problems_of(case.snapshot, case.results, recorded)
        assert problems


# ------------------------------------------------------------------- what the records say of a run

K, D = "a" * 40, "b" * 64


def logged(after=None, public=True, **changes) -> bytes:
    """The public log: a before-entry and, if there is an after-record, its SHA-256."""
    entries = [
        {"id": "E4", "kind": "before"},
        {"id": "E4", "kind": "after"},
        {"id": "C1", "kind": "before", "commit": K},
    ]
    entries[2] |= {"lock_sha256": D} | changes
    if after is not None and public:
        entries.append({"id": "C1", "kind": "after", "record_sha256": sha(after)})
    return "".join(json.dumps(e) + "\n" for e in entries).encode()


def after_record(**changes) -> bytes:
    entry = {"id": "C1", "kind": "after", "commit": K, "lock_sha256": D, "exit_code": 0}
    entry |= {"process_tree_cpu_seconds": 2.0, "folder_bytes": 10, "not_measured": []}
    entry |= {"disk": {"phase_folder_bytes": 10}}
    return dumps(entry | {"interrupted": None, "started": True, "outputs_sha256": {}} | changes)


GOOD, NEVER = after_record(), after_record(started=False, exit_code=3)


@pytest.mark.parametrize(
    "log, after, state",
    [
        (b"", None, "not_run"),
        (b'{"id": "E4", "kind": "before"}\n{"id": "E4", "kind": "after"}\n', None, "not_run"),
        (b'{"id": "E4", "kind": "after"}\n', None, "unresolved"),
        (logged(GOOD) + b"\n", GOOD, "unresolved"),
        (logged(GOOD) + b"[]\n", GOOD, "unresolved"),
        (logged(GOOD) + b'{"id": "x", "id": "y", "kind": "note"}\n', GOOD, "unresolved"),
        (logged(GOOD) + b'{"id": "x", "kind": "other"}\n', GOOD, "unresolved"),
        (logged(NEVER), NEVER, "not_run"),
        (logged(GOOD), GOOD, "started"),
        (logged(), None, "unresolved"),  # the recorder was lost
        (logged(GOOD), None, "unresolved"),
        (logged(GOOD), after_record(exit_code=1), "unresolved"),
        (logged(GOOD, public=False), GOOD, "unresolved"),
        (logged(GOOD)[:-1], GOOD, "unresolved"),
        (logged(GOOD)[:-30] + b"\n", GOOD, "unresolved"),
        (logged(GOOD) + logged(GOOD), GOOD, "unresolved"),
        (logged(GOOD, commit="c" * 40), GOOD, "unresolved"),
        (logged(GOOD, lock_sha256="c" * 64), GOOD, "unresolved"),
        (logged(x := after_record(commit="c" * 40)), x, "unresolved"),
        (logged(x := after_record(started=None)), x, "unresolved"),
        (logged(x := b"[]\n"), x, "unresolved"),
    ],
)
def test_states_of_a_run(m, log, after, state):
    assert m.effective.state_of_run(log, after, K, D)[0] == state


def test_only_a_run_that_started_has_an_outcome(m, finished, tmp_path):
    snapshot = finished.snapshot
    hashes = {f"run/results/{n}": sha((finished.results / n).read_bytes()) for n in OUTPUTS}

    def said(**changes):
        own = {"commit": snapshot.commit, "lock_sha256": snapshot.lock_sha256}
        after = after_record(**{"outputs_sha256": hashes} | own | changes)
        return m.effective.effective(snapshot, finished.results, logged(after, **own), after)

    good = said()
    assert (good["outcome"], good["criterion_4_met"], good["problems"]) == ("REPRODUCED", True, [])
    for changes in ({"exit_code": 1}, {"interrupted": "time"}, {"outputs_sha256": None}):
        bad = said(**changes)
        assert bad["state"] == "started" and bad["outcome"] == "INCONCLUSIVE"
        assert not bad["criterion_4_met"] and bad["problems"]
    for record in (said(started=False), said(started=None)):
        assert record["outcome"] is None and record["verdict"] is None
        assert not record["criterion_4_met"] and record["disclosure"] and record["limits"]


@pytest.mark.parametrize(
    "changes, stop",
    [
        ({}, False),
        ({"exit_code": 1}, False),
        ({"interrupted": "time"}, True),
        ({"process_tree_cpu_seconds": None}, True),
        ({"folder_bytes": None}, True),
        ({"disk": {"phase_folder_bytes": None}}, True),
        ({"not_measured": ["the CPU time: OSError"]}, True),
        ({"started": None}, True),
    ],
)
def test_a_use_that_is_not_known_is_a_stop_whatever_the_verdict(
    made, m, tmp_path, changes, stop, capsys
):
    """C-26: the verdict stays what it is, and the exit code says that the work stops."""
    top = made.clone(tmp_path.name)
    argv = recorded_run(m, made, top, tmp_path, **changes)
    out = tmp_path / "effective.json"
    assert m.effective.main([*argv[:-1], str(out)], top) == (4 if stop else 0)
    record = json.loads(out.read_text(encoding="utf-8"))
    assert bool(record["stop"]) is stop and ("STOP" in capsys.readouterr().out) is stop
    if changes and set(changes) <= {"process_tree_cpu_seconds", "folder_bytes", "disk"}:
        assert record["outcome"] == "REPRODUCED" and record["criterion_4_met"]
    assert m.dossier.main(["build", *argv], top) == (
        3 if changes == {"started": None} else 4 if stop else 0
    )
    assert (tmp_path / "dossier").exists() is not stop
    if stop and changes != {"started": None}:
        assert m.dossier.main(["build", *argv, "--stop-approval", "none"], top) == 4
        assert m.dossier.main(["build", *argv, "--stop-approval", "678"], top) == 0
        kept = json.loads((tmp_path / "dossier/stop.json").read_text(encoding="utf-8"))
        assert kept == {"stop": record["stop"], "approval": "678"}


def test_a_run_without_its_outputs_is_inconclusive(m, finished, tmp_path):
    after = after_record(exit_code=1)
    snapshot = m.bundle.Snapshot(K, "v" * 40, D, {}, finished.files)
    record = m.effective.effective(snapshot, tmp_path / "nothing", logged(after), after)
    assert record["outcome"] == "INCONCLUSIVE" and not record["criterion_4_met"]


# ------------------------------------------------------------- a synthetic lock, from end to end


def run_git(at: Path, *args) -> str:
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    env |= {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}
    who = ["-c", "user.name=synthetic", "-c", "user.email=synthetic@example.invalid"]
    flags = [*who, "-c", "core.autocrlf=false", "-c", "commit.gpgsign=false"]
    done = subprocess.run(["git", *flags, *args], cwd=at, env=env, check=True, capture_output=True)
    return done.stdout.decode().strip()


def commit_all(at: Path) -> str:
    run_git(at, "add", "-A")
    run_git(at, "commit", "-q", "-m", "x")
    run_git(at, "update-ref", "refs/remotes/origin/main", "HEAD")
    return run_git(at, "rev-parse", "HEAD")


class World:
    """A checkout with the bundle's own files, synthetic inputs and a lock of the synthetic claim:
    ``main`` is the working checkout, ``frozen`` its commit V and ``commit`` the lock commit K."""

    def __init__(self, root: Path, files=FILES, lock_code_of=None):
        self.main, self.folder = root / "main", root / "main" / FOLDER
        for path in sorted(BUNDLE.rglob("*")):
            rel = path.relative_to(BUNDLE)
            if path.is_file() and "__pycache__" not in rel.parts and rel.name not in LOCKS:
                (self.folder / rel).parent.mkdir(parents=True, exist_ok=True)
                (self.folder / rel).write_bytes(path.read_bytes())
        self.repo = self.main / ".cache/v0522/inputs/repo"
        self.pdf = self.main / ".cache/v0522/inputs/pdf/tyc7188.pdf"
        self.repo.parent.mkdir(parents=True)
        there = author(files)
        author_commit = make_repo(self.repo, there)
        self.pdf.parent.mkdir(parents=True)
        self.pdf.write_bytes(b"%PDF-1.5 synthetic")
        page, script = self.pdf.read_bytes(), "check_paper_numbers.py"
        pins = {
            "author_commit": author_commit,
            "check_script": {"path": script, "blob": blob_id(there[script])},
            "c1_manifest": {"sha256": sha(manifest_of())},
            "c1_expected_ids": [r[0] for r in ROWS],
            "preprint": {"bytes": len(page), "md5": hashlib.md5(page).hexdigest()},
        }
        pins["preprint"]["sha256"] = sha(page)
        self.put("pins.json", dumps(pins))
        self.put("c1_manifest.csv", manifest_of())
        work = root / "fixed"
        work.mkdir()
        done = subprocess.run(
            [sys.executable, "-I", "-B", self.folder / "inputs.py"]
            + ["--pins", self.folder / "pins.json", "--repo", self.repo, "--pdf", self.pdf]
            + ["--manifest", self.folder / "c1_manifest.csv"],
            cwd=work,
            capture_output=True,
        )
        assert done.returncode == 0, done.stdout + done.stderr
        self.put("expected_inputs.json", (work / "inputs.json").read_bytes())
        private, public = ".cache/v0525/e3b-out/transcription.jsonl", "docs/record.md"
        for name in (private, public):
            (self.main / name).parent.mkdir(parents=True, exist_ok=True)
            (self.main / name).write_bytes(b"a record\n")
        evidence = json.loads((BUNDLE / "evidence.json").read_text(encoding="utf-8"))
        evidence |= {
            "records": {public: sha(b"a record\n")},
            "private": {private: sha(b"a record\n")},
        }
        self.put("evidence.json", dumps(evidence))
        self.log = self.main / "docs/validation/v0.5.25/run-log.jsonl"
        self.log.parent.mkdir(parents=True)
        past = [e for name in ("E1b", "E2b", "E3b") for e in executed(name)]
        self.log.write_bytes("".join(json.dumps(e) + "\n" for e in past).encode())
        (self.main / ".gitignore").write_bytes(b".cache/\n")
        (self.main / ".gitattributes").write_bytes(b"* -text\n")
        for path in code_files(ROOT):  # the checkout holds the code that runs the checks
            place = self.main / path.relative_to(ROOT)
            place.parent.mkdir(parents=True, exist_ok=True)
            place.write_bytes(path.read_bytes())
        if lock_code_of:
            (self.main / "src/refute/__init__.py").write_bytes(b"# other code\n")
        claim = yaml.safe_load((BUNDLE / "claim.yaml").read_text(encoding="utf-8"))
        claim["test_plan"]["author_commit"] = author_commit
        self.put("claim.yaml", yaml.safe_dump(claim, sort_keys=False).encode())
        run_git(self.main, "init", "-q")
        self.frozen = commit_all(self.main)
        create_lock(self.folder / "claim.yaml", code_root=lock_code_of or self.main)
        self.commit = commit_all(self.main)
        self.lock = sha((self.folder / "claim.lock.json").read_bytes())
        self.ids = ("--commit", self.commit, "--lock-sha256", self.lock)
        self.run_record = self.main / ".cache/v0525/run-record/after.json"

    def put(self, name: str, data: bytes) -> None:
        (self.folder / name).write_bytes(data)

    def clone(self, name: str) -> Path:
        place = self.main / ".cache" / "v0525" / name
        if place.exists():  # the same clone again: a check leaves it clean
            return place
        run_git(self.main, "clone", "-q", "--no-local", str(self.main), str(place))
        run_git(place, "checkout", "-q", self.commit)
        return place

    def entries(self) -> list[dict]:
        return [json.loads(x) for x in self.log.read_text(encoding="utf-8").splitlines()]


LOCKS = {"claim.lock.json", "LOCK_HISTORY.md"}


@pytest.fixture(scope="module")
def made(tmp_path_factory):
    """One locked world, whose clones the tests change. Nothing changes ``main`` itself."""
    return World(tmp_path_factory.mktemp("world"))


def test_bundle_that_is_the_locked_one(m, made):
    top = made.clone("same")
    snapshot = m.bundle.load(top, made.commit, made.lock)
    assert snapshot.parent == made.frozen and "compare/c1.py" in snapshot.digests()
    assert set(snapshot.files) - set(snapshot.digests()) == LOCKS
    assert not m.bundle.changed_since(snapshot, top)


def flip(path: Path) -> None:
    path.write_bytes(path.read_bytes()[:-1] + b" ")


@pytest.mark.parametrize(
    "name, spoil",
    [
        ("c1_manifest.csv", lambda p: p.unlink()),
        ("c1_manifest.csv", lambda p: p.write_bytes(p.read_bytes().replace(b"\n", b"\r\n"))),
        ("pins.json", flip),
        ("compare/c1.py", flip),
        ("claim.lock.json", flip),
        ("LOCK_HISTORY.md", lambda p: p.unlink()),
        ("added.py", lambda p: p.write_bytes(b"")),
        ("compare/__pycache__/c1.cpython-313.pyc", lambda p: p.write_bytes(b"x")),
    ],
)
def test_bundle_changed_on_disk_after_the_lock(m, made, tmp_path, name, spoil):
    top = made.clone(tmp_path.name)
    snapshot = m.bundle.load(top, made.commit, made.lock)
    target = top / FOLDER / name
    target.parent.mkdir(exist_ok=True)
    spoil(target)
    with pytest.raises(m.bundle.BundleError, match=re.escape(f"disk:{name}")):
        m.bundle.load(top, made.commit, made.lock)
    assert m.bundle.changed_since(snapshot, top)


def test_bundle_with_another_commit_or_lock(m, made):
    top = made.clone("other-ids")
    for commit, lock, reason in (
        (made.commit, "0" * 64, "lock_sha256"),
        (made.frozen, made.lock, "lock_absent"),
        ("0" * 40, made.lock, "unreadable"),
        ("--help", made.lock, "unreadable"),
    ):
        with pytest.raises(m.bundle.BundleError, match=reason):
            m.bundle.load(top, commit, lock)


@pytest.mark.parametrize(
    "change, reason",
    [
        (lambda f: (f / "pins.json").write_bytes(b"{}"), "attachments"),
        (lambda f: (f / "more.txt").write_bytes(b"x"), "attachments"),
        (lambda f: (f / "inputs.py").unlink(), "attachments"),
        (
            lambda f: (f / "inputs.py").write_bytes(
                (f / "inputs.py").read_bytes().replace(b"\n", b"\r\n")
            ),
            "attachments",  # ``refute verify`` does not see this one: it hashes text with LF
        ),
        (None, "lock_parent"),
    ],
)
def test_bundle_of_a_commit_that_is_not_the_locks(m, made, tmp_path, change, reason):
    """The bytes of the commit itself are not the locked ones: K was not made from the lock, or a
    later commit is given as K."""
    top = made.clone(tmp_path.name)
    (top / ".gitattributes").write_bytes(b"* -text\n")
    if change is None:
        (top / "later.txt").write_bytes(b"x")
        commit = commit_all(top)
    else:  # the same parent as K, so that only the bytes differ
        change(top / FOLDER)
        run_git(top, "add", "-A")
        run_git(top, "commit", "-q", "--amend", "-m", "x")
        commit = run_git(top, "rev-parse", "HEAD")
    with pytest.raises(m.bundle.BundleError, match=reason):
        m.bundle.load(top, commit, made.lock)


# -------------------------------------------------------------------- the program of the comparator


def comparator(m, made, top, out, **other):
    opts = {"--commit": made.commit, "--lock-sha256": made.lock, "--repo": made.repo, "--out": out}
    argv = [str(x) for pair in (opts | other).items() for x in pair]
    return m.run_c1.main(argv, top)


def test_the_comparator_starts_only_on_the_locked_bundle(m, made, tmp_path, capsys):
    top, out = made.clone(tmp_path.name), tmp_path / "run"
    assert comparator(m, made, top, out, **{"--lock-sha256": "0" * 64}) == 3
    (top / FOLDER / "extra").write_bytes(b"")
    assert comparator(m, made, top, out) == 3
    (top / FOLDER / "extra").unlink()
    assert not out.exists()  # a known non-start leaves nothing
    assert m.run_c1.main(["--commit", made.commit], top) == 2
    assert comparator(m, made, top, out) == 0
    assert sorted(p.name for p in (out / "results").iterdir()) == OUTPUTS
    assert [p.name for p in out.iterdir()] == ["results"]
    before = {p.name: p.read_bytes() for p in (out / "results").iterdir()}
    assert comparator(m, made, top, out) == 3  # nothing is written over
    assert before == {p.name: p.read_bytes() for p in (out / "results").iterdir()}
    said = capsys.readouterr().out
    assert "REPRODUCED" not in said and said.count("compare: done") == 1


def link(target: Path, at: Path) -> None:
    """A folder that is another one: a junction on Windows, which needs no privilege."""
    if os.name == "nt":
        import _winapi

        _winapi.CreateJunction(str(target), str(at))
    else:
        at.symlink_to(target, target_is_directory=True)


def moved(at: Path) -> None:
    """``at`` goes to another place, and a link to it takes its name."""
    away = at.parents[len(at.parts) - 1 - at.parts.index("w")] / "away"
    at.rename(away)
    link(away, at)


def git_file(repo: Path) -> None:
    (repo / ".git").rename(repo.parent / "elsewhere")
    (repo / ".git").write_bytes(f"gitdir: {(repo.parent / 'elsewhere').as_posix()}\n".encode())


def alternates(repo: Path) -> None:
    (repo / ".git/objects/info").mkdir(exist_ok=True)
    (repo / ".git/objects/info/alternates").write_bytes(b"//host/share/objects\n")


REDIRECTED = {
    "the repository": moved,
    "its .git": lambda repo: moved(repo / ".git"),
    "a .git file": git_file,
    "the objects": lambda repo: moved(repo / ".git/objects"),
    "one folder of objects": lambda repo: moved(next((repo / ".git/objects").glob("[0-9a-f]*"))),
    "refs": lambda repo: moved(repo / ".git/refs"),
    "commondir": lambda repo: (repo / ".git/commondir").write_bytes(b"../../elsewhere\n"),
    "alternates": alternates,
    "an included configuration": lambda repo: (repo / ".git/config").write_bytes(
        (repo / ".git/config").read_bytes() + b"[include]\n\tpath = //host/share/config\n"
    ),
    "a work tree elsewhere": lambda repo: (repo / ".git/config").write_bytes(
        (repo / ".git/config").read_bytes() + b"[core]\n\tworktree = //host/share\n"
    ),
}


def started_git(m, monkeypatch) -> list[str]:
    """The arguments of every process started from now on."""
    real, seen = subprocess.Popen, []

    class Spy(real):
        def __init__(self, args, *more, **other):
            seen.append(" ".join(map(str, args)))
            super().__init__(args, *more, **other)

    monkeypatch.setattr(subprocess, "Popen", Spy)
    return seen


@pytest.mark.parametrize("how", REDIRECTED)
def test_a_repository_that_leads_elsewhere_is_refused_before_git(
    m, made, tmp_path, monkeypatch, how
):
    top, repo, out = made.clone(tmp_path.name), tmp_path / "w" / "repo", tmp_path / "run"
    shutil.copytree(made.repo, repo)
    REDIRECTED[how](repo)
    seen = started_git(m, monkeypatch)
    assert comparator(m, made, top, out, **{"--repo": repo}) == 3 and not out.exists()
    assert seen and not [x for x in seen if str(tmp_path / "w") in x]
    monkeypatch.undo()


def test_a_network_drive_is_refused_before_anything_there_is_examined(
    m, made, tmp_path, monkeypatch
):
    """The drive letter is local by its text, and its type says that it is another machine's."""
    top, out = made.clone(tmp_path.name), tmp_path / "run"
    repo, real, examined = tmp_path / "w" / "repo", os.lstat, []
    shutil.copytree(made.repo, repo)
    monkeypatch.setattr(m.bundle, "remote_drive", lambda anchor: True, raising=False)
    monkeypatch.setattr(os, "lstat", lambda p, **k: (examined.append(str(p)), real(p, **k))[1])
    seen = started_git(m, monkeypatch)
    assert comparator(m, made, top, out, **{"--repo": repo}) == 3 and not out.exists()
    assert not [x for x in [*seen, *examined] if str(tmp_path / "w") in x]
    monkeypatch.undo()


def test_an_interrupted_write_leaves_no_results_folder(m, made, tmp_path, monkeypatch):
    real, written = m.run_c1.write, []

    def failing(folder, name, data):
        if len(written) == 2:
            raise OSError("synthetic")
        written.append(name)
        return real(folder, name, data)

    monkeypatch.setattr(m.run_c1, "write", failing)
    top, out = made.clone(tmp_path.name), tmp_path / "run"
    with pytest.raises(OSError, match="synthetic"):
        comparator(m, made, top, out)
    assert [p.name for p in out.iterdir()] == ["results.partial"]
    snapshot = m.bundle.load(top, made.commit, made.lock)
    for folder in (out / "results", out / "results.partial"):
        assert m.effective.problems_of(snapshot, folder, {})[0]


# ------------------------------------------------------------------------ the check before the run


def checked(m, made, tmp_path, name, main=None, e4="no", commit=None, frozen=None):
    top, out = made.clone(f"{tmp_path.name}-{name}"), tmp_path / f"{name}.json"
    argv = ["--commit", commit or made.commit, "--frozen", frozen or made.frozen]
    argv += ["--main", str(main or made.main), "--e4", e4, "--out", str(out)]
    code = m.check_bundle.main(argv, top)
    return code, json.loads(out.read_text(encoding="utf-8"))


def test_check_of_a_good_lock_and_of_a_missing_e4(m, made, tmp_path):
    code, receipt = checked(m, made, tmp_path, "good")
    assert code == 0 and receipt["problems"] == [] and receipt["lock_sha256"] == made.lock
    assert receipt["refute_verify"] == "PASS" and receipt["files_equal_to_the_lock"] > 15
    code, receipt = checked(m, made, tmp_path, "no-e4", e4="yes")
    assert code == 1 and [p[:3] for p in receipt["problems"]] == ["E4:"]


def test_check_refuses_a_lock_of_other_code(m, tmp_path):
    """The lock was made with the code of another checkout, the one whose ``refute`` runs here: the
    code of K is not the one it records."""
    world = World(tmp_path / "w", lock_code_of=ROOT)
    code, receipt = checked(m, world, tmp_path, "code")
    assert code == 1 and any("the clone" in p and "code" in p for p in receipt["problems"])
    assert not any("running" in p for p in receipt["problems"])


def test_check_refuses_to_run_with_other_code_than_the_locks(m, made, tmp_path, monkeypatch):
    """The lock is that of K, and the ``refute`` that runs the check is from another checkout."""
    from refute.core import codehash

    other = tmp_path / "other"
    for path in code_files(made.main):
        (other / path.relative_to(made.main)).parent.mkdir(parents=True, exist_ok=True)
        (other / path.relative_to(made.main)).write_bytes(path.read_bytes())
    (other / "uv.lock").write_bytes(b"# another environment\n")
    monkeypatch.setattr(codehash, "project_root", lambda: other)
    code, receipt = checked(m, made, tmp_path, "running")
    assert code == 1 and receipt["problems"] == [
        "the code of the running refute is not the one in the lock"
    ]


def spoiled_log(world, change) -> bytes:
    """The log after a good E4, with one fault; its entries are still those of a good E4."""
    ready(world)
    world.log.write_bytes(change(world.log.read_bytes()))
    return world.log.read_bytes()


FAULTS = {
    "no last line end": lambda data: data[:-1],
    "a repeated key": lambda data: data.replace(
        b'"exit_code": 0', b'"exit_code": 1, "exit_code": 0'
    ),
    "a blank line": lambda data: data + b"\n",
}


@pytest.mark.parametrize("fault", FAULTS)
def test_check_refuses_a_log_that_the_verifier_would_not_read(m, tmp_path, fault):
    world = World(tmp_path / "w")
    spoiled_log(world, FAULTS[fault])
    code, receipt = checked(m, world, tmp_path, "log", e4="yes")
    assert code == 1 and [p[:3] for p in receipt["problems"]] == ["E4:"]


def test_check_refuses_another_frozen_commit_and_a_changed_record(m, made, tmp_path):
    assert checked(m, made, tmp_path, "frozen", frozen=made.commit)[0] == 1
    private = made.main / ".cache/v0525/e3b-out/transcription.jsonl"
    kept = private.read_bytes()
    try:
        private.write_bytes(b"another\n")
        code, receipt = checked(m, made, tmp_path, "record")
    finally:
        private.write_bytes(kept)
    assert code == 1 and len(receipt["problems"]) == 1 and "evidence" in receipt["problems"][0]


def test_check_refuses_a_lock_commit_that_changes_more(m, tmp_path):
    world = World(tmp_path / "w")
    run_git(world.main, "reset", "-q", "--soft", world.frozen)
    (world.main / "docs/record.md").write_bytes(b"a record\n\n")
    world.commit = commit_all(world.main)
    code, receipt = checked(m, world, tmp_path, "more")
    assert code == 1 and any("something else" in p for p in receipt["problems"])


# -------------------------------------------------------------------------------------- the dossier


def refute(*args):
    return CliRunner().invoke(app, [str(a) for a in args])


def recorded_run(m, made, top, tmp_path, **changes):
    """A run in process, with the records that ``execute.py`` would make of it."""
    assert comparator(m, made, top, tmp_path / "run") == 0
    results = tmp_path / "run" / "results"
    own = {"commit": made.commit, "lock_sha256": made.lock}
    hashes = {f"run/results/{n}": sha((results / n).read_bytes()) for n in OUTPUTS}
    after = after_record(outputs_sha256=hashes, **own | changes)
    (tmp_path / "log.jsonl").write_bytes(logged(after, **own))
    (tmp_path / "after.json").write_bytes(after)
    args = [
        "--results",
        results,
        "--log",
        tmp_path / "log.jsonl",
        "--after",
        tmp_path / "after.json",
    ]
    return [str(x) for x in (*made.ids, *args, "--out", tmp_path / "dossier")]


def test_dossier_is_built_sealed_and_reproduced_with_one_command(m, made, tmp_path, capsys):
    top, dossier = made.clone(tmp_path.name), tmp_path / "dossier"
    argv = recorded_run(m, made, top, tmp_path)
    assert m.dossier.main(["build", *argv], top) == 0
    verdict = json.loads((dossier / "verdict.json").read_text(encoding="utf-8"))
    assert (verdict["verdict"], verdict["status"]) == ("REPRODUCED", "complete")
    assert verdict["coverage"] == "4/4" and verdict["inputs_checked"] == "2 of 2"
    assert [t["status"] for t in verdict["tests"]] == ["PASS"] * 4 and len(verdict["limits"]) == 3
    text = (dossier / "README.md").read_text(encoding="utf-8")
    assert made.commit in text and m.verdict.DISCLOSURE in text and "No plot" in text
    assert "REPRODUCED" not in text
    assert (dossier / "claim/claim.lock.json").is_file() and (dossier / "logs/after.json").is_file()
    assert refute("check-dossier", dossier).exit_code == 0
    assert refute("seal", dossier).exit_code == 0
    assert refute("check-dossier", dossier).exit_code == 0

    again = ["reproduce", *made.ids, "--repo", str(made.repo), "--out", str(tmp_path / "again")]
    assert m.dossier.main(again, top) == 0
    assert refute("check-dossier", tmp_path / "again", "--against", dossier).exit_code == 0
    assert "REPRODUCED" not in capsys.readouterr().out
    # the recount: the same verifier on the sealed files gives the same record
    files = ["--results", "results", "--log", "logs/run-log.jsonl", "--after", "logs/after.json"]
    files = [str(dossier / x) if not x.startswith("--") else x for x in files]
    assert m.effective.main([*made.ids, *files, "--out", str(tmp_path / "recount")], top) == 0
    assert (tmp_path / "recount").read_bytes() == (dossier / "effective.json").read_bytes()
    assert m.dossier.main(["build", *argv], top) == 3  # never written over
    (dossier / "results" / "c1.json").write_bytes(b"{}")
    assert refute("check-dossier", dossier).exit_code != 0


def test_dossier_of_a_run_that_did_not_end_well(m, made, tmp_path):
    top = made.clone(tmp_path.name)
    argv = recorded_run(m, made, top, tmp_path, exit_code=1)
    assert m.dossier.main(["build", *argv], top) == 0
    verdict = json.loads((tmp_path / "dossier/verdict.json").read_text(encoding="utf-8"))
    assert (verdict["verdict"], verdict["status"]) == ("INCONCLUSIVE", "incomplete")
    assert verdict["tests"] == [] and verdict["coverage"] is None
    assert refute("check-dossier", tmp_path / "dossier").exit_code == 0


def test_dossier_holds_the_bytes_that_were_verified(m, made, tmp_path, monkeypatch):
    """The outputs change right after they are read for the verdict: the dossier has what was read,
    and its rows are those of that reading."""
    top = made.clone(tmp_path.name)
    argv, real = recorded_run(m, made, top, tmp_path), m.bundle.on_disk
    results = tmp_path / "run" / "results"
    kept = (results / "c1.json").read_bytes()

    def swapping(folder):
        found = real(folder)
        if folder == results:
            changed = json.loads(kept)
            changed["rows"][0] |= {"value": 13, "status": "fail"}
            (results / "c1.json").write_bytes(dumps(changed))
        return found

    monkeypatch.setattr(m.bundle, "on_disk", swapping)
    assert m.dossier.main(["build", *argv], top) == 0
    assert (results / "c1.json").read_bytes() != kept
    assert (tmp_path / "dossier/results/c1.json").read_bytes() == kept
    verdict = json.loads((tmp_path / "dossier/verdict.json").read_text(encoding="utf-8"))
    assert verdict["tests"][0] == {"name": "R1", "status": "PASS"}
    assert verdict["key_values"]["R1"] == 12 and verdict["verdict"] == "REPRODUCED"


def test_dossier_of_an_interrupted_write_keeps_what_was_written(m, made, tmp_path, monkeypatch):
    real, written = m.run_c1.write, []

    def failing(folder, name, data):
        if len(written) == 2:
            raise OSError("synthetic")
        written.append(name)
        return real(folder, name, data)

    top, partial = made.clone(tmp_path.name), tmp_path / "run" / "results.partial"
    monkeypatch.setattr(m.run_c1, "write", failing)
    with pytest.raises(OSError, match="synthetic"):
        comparator(m, made, top, tmp_path / "run")
    own = {"commit": made.commit, "lock_sha256": made.lock}
    hashes = {f"run/results.partial/{p.name}": sha(p.read_bytes()) for p in partial.iterdir()}
    after = after_record(exit_code=1, outputs_sha256=hashes, **own)
    (tmp_path / "log.jsonl").write_bytes(logged(after, **own))
    (tmp_path / "after.json").write_bytes(after)
    files = ["--results", partial.with_name("results"), "--log", tmp_path / "log.jsonl"]
    files += ["--after", tmp_path / "after.json", "--out", tmp_path / "dossier"]
    assert m.dossier.main(["build", *map(str, [*made.ids, *files])], top) == 0
    dossier = tmp_path / "dossier"
    for name in written:
        assert (dossier / "partial" / name).read_bytes() == (partial / name).read_bytes()
    assert len(written) == 2 and not (dossier / "results").exists()
    link(tmp_path, partial / "elsewhere")  # what was written can no longer be read: no dossier
    other = [*map(str, [*made.ids, *files[:-1]]), str(tmp_path / "second")]
    with pytest.raises(OSError, match="cannot be read"):
        m.dossier.main(["build", *other], top)
    os.rmdir(partial / "elsewhere") if os.name == "nt" else (partial / "elsewhere").unlink()
    assert not (tmp_path / "second").exists()
    data = json.loads((dossier / "data/manifest.json").read_text(encoding="utf-8"))
    assert data["files"] == [] and len(data["expected_files"]) == 3  # no provenance was written
    assert json.loads((dossier / "verdict.json").read_text())["verdict"] == "INCONCLUSIVE"
    assert refute("check-dossier", dossier).exit_code == 0
    # the recount on the sealed files: the folder that is not there gives the same record
    files = ["--results", "results", "--log", "logs/run-log.jsonl", "--after", "logs/after.json"]
    files = [str(dossier / x) if not x.startswith("--") else x for x in files]
    assert m.effective.main([*made.ids, *files, "--out", str(tmp_path / "recount")], top) == 0
    assert (tmp_path / "recount").read_bytes() == (dossier / "effective.json").read_bytes()


def test_incomplete_reproductions_are_never_the_same(m, made, tmp_path):
    """Each lacks another input, or the same one: no two of them are certified as equal, and each
    lists only what it verified. A dossier is still equal to its own copy."""
    top, found = made.clone(tmp_path.name), {}
    for name, missing in (("one", ONE), ("two", LIST), ("three", LIST)):
        repo, oid = tmp_path / f"repo-{name}", blob_id(FILES[missing])
        shutil.copytree(made.repo, repo)
        (repo / ".git/objects" / oid[:2] / oid[2:]).rename(tmp_path / f"object-{name}")
        argv = ["reproduce", *made.ids, "--repo", str(repo), "--out", str(tmp_path / name)]
        assert m.dossier.main(argv, top) == 0
        data = json.loads((tmp_path / name / "data/manifest.json").read_text(encoding="utf-8"))
        found[name] = {x["name"] for x in data["files"]}
    assert found == {"one": {LIST, "SHA256SUMS"}} | {
        n: {ONE, "SHA256SUMS"} for n in ("two", "three")
    }
    for one, two in (("one", "two"), ("two", "three")):
        ran = refute("check-dossier", tmp_path / one, "--against", tmp_path / two)
        assert ran.exit_code != 0
    shutil.copytree(tmp_path / "one", tmp_path / "copy")
    ran = refute("check-dossier", tmp_path / "copy", "--against", tmp_path / "one")
    assert ran.exit_code == 0


def test_dossier_of_a_run_that_did_not_start_is_not_written(m, made, tmp_path):
    top = made.clone(tmp_path.name)
    argv = recorded_run(m, made, top, tmp_path, started=False)
    assert m.dossier.main(["build", *argv], top) == 3 and not (tmp_path / "dossier").exists()


def test_a_dossier_of_other_values_is_not_the_same(m, made, tmp_path):
    top = made.clone(tmp_path.name)
    one = ["reproduce", *made.ids, "--repo", str(made.repo), "--out"]
    assert m.dossier.main([*one, str(tmp_path / "one")], top) == 0
    shutil.copytree(tmp_path / "one", tmp_path / "two")
    path = tmp_path / "two" / "verdict.json"
    path.write_bytes(path.read_bytes().replace(b"0.9961", b"0.9962"))
    from refute.core.dossier import compare_dossiers

    found = compare_dossiers(tmp_path / "one", tmp_path / "two")
    assert len(found) == 1 and found[0].startswith("R2: 0.9961")


def test_every_entry_point_runs_as_a_program_from_the_clone(made, tmp_path):
    """As the conditions name them: ``python -I -B <file>``, with nothing given by the tests."""
    top = made.clone(tmp_path.name)

    def program(name, *args):
        argv = [sys.executable, "-I", "-B", f"{FOLDER}/{name}", *map(str, args)]
        return subprocess.run(argv, cwd=top, capture_output=True, text=True)

    receipt = tmp_path / "receipt.json"
    check = ["--commit", made.commit, "--frozen", made.frozen, "--main", made.main, "--e4", "no"]
    ran = program("check_bundle.py", *check, "--out", receipt)
    assert ran.returncode == 0, ran.stdout + ran.stderr
    assert json.loads(receipt.read_text(encoding="utf-8"))["pass"] is True
    run = tmp_path / "run"
    ran = program("compare/run_c1.py", *made.ids, "--repo", made.repo, "--out", run)
    assert (ran.returncode, ran.stdout.strip()) == (0, "compare: done"), ran.stderr
    own = {"commit": made.commit, "lock_sha256": made.lock}
    hashes = {f"run/results/{n}": sha((run / "results" / n).read_bytes()) for n in OUTPUTS}
    after = after_record(outputs_sha256=hashes, **own)
    log, kept = tmp_path / "log.jsonl", tmp_path / "after.json"
    log.write_bytes(logged(after, **own))
    kept.write_bytes(after)
    records = [*made.ids, "--results", run / "results", "--log", log, "--after", kept]
    ran = program("compare/effective.py", *records, "--out", tmp_path / "effective.json")
    assert ran.returncode == 0, ran.stderr
    ran = program("dossier.py", "build", *records, "--out", tmp_path / "one")
    assert ran.returncode == 0, ran.stderr
    ran = program(
        "dossier.py", "reproduce", *made.ids, "--repo", made.repo, "--out", tmp_path / "two"
    )
    assert ran.returncode == 0, ran.stderr
    assert refute("check-dossier", tmp_path / "two", "--against", tmp_path / "one").exit_code == 0
    said = json.loads((tmp_path / "effective.json").read_text(encoding="utf-8"))
    assert said["outcome"] == "REPRODUCED" and said["criterion_4_met"] is True
    assert program("execute.py").returncode == 2 and program("gen_claim.py").returncode == 0
    assert run_git(top, "status", "--porcelain", "--ignored") == f"M {FOLDER}/claim.yaml"


# --------------------------------------------------------------------- the recorder after the lock

windows = pytest.mark.skipif(os.name != "nt", reason="the recorder measures with a job object")
CALL = """
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
import execute, record
from pathlib import Path
record.MASK = 1
exec(sys.argv[6])
sys.exit(execute.run(sys.argv[2], Path(sys.argv[3]), "12345", sys.argv[4], sys.argv[5]))
"""


def execute(world, which, name, patch="", lock=None):
    top = world.clone(name)
    args = [str(top / FOLDER), which, str(world.main), world.commit, lock or world.lock, patch]
    ran = subprocess.run(
        [sys.executable, "-I", "-B", "-c", CALL, *args], capture_output=True, text=True
    )
    return ran, top


def outcome(m, world, top):
    snapshot = m.bundle.load(top, world.commit, world.lock)
    after = world.run_record.read_bytes() if world.run_record.is_file() else None
    log = world.log.read_bytes()
    return m.effective.effective(snapshot, top / "run" / "results", log, after)


WORDS = ("REPRODUCED", "REPRODUCIBLE", "INCONCLUSIVE", "FRAGILE", "verdict", "pin_failures", "fail")


@windows
def test_e4_then_the_run_and_nothing_of_the_result_in_public(m, tmp_path, capsys):
    """Two worlds that differ only in one number of the author's: one is reproduced and the other is
    not, and what is printed and logged in public does not tell which is which."""
    public, outcomes = [], []
    for k, files in enumerate((FILES, FILES | {ONE: b'{"n": 13, "frac": 0.9961}'})):
        world = World(tmp_path / str(k), files)
        ran, top = execute(world, "C1", "too-early")
        assert ran.returncode == 3 and "has not completed" in ran.stdout
        code, receipt = checked(m, world, tmp_path, f"first-{k}")
        assert code == 0 and receipt["lock_sha256"] == world.lock, receipt
        ran, top = execute(world, "E4", f"{tmp_path.name}-first-{k}")
        assert ran.returncode == 0, ran.stdout + ran.stderr
        before, after = world.entries()[-2:]
        assert after["equals_locked"] is True and after["exit_code"] == 0
        assert before["approval"] == APPROVAL and before["lock_sha256"] == world.lock
        assert (top / FOLDER / "inputs.json").read_bytes() == (
            top / FOLDER / "expected_inputs.json"
        ).read_bytes()
        assert execute(world, "E4", "e4-again")[0].returncode == 3
        code, receipt = checked(m, world, tmp_path, f"second-{k}", e4="yes")
        assert code == 0, receipt

        ran, top = execute(world, "C1", f"{tmp_path.name}-second-{k}")
        before, after = world.entries()[-2:]
        assert sorted(after) == ["id", "kind", "record_sha256"]
        assert before["manifest_expressions_evaluated"] is True
        assert before["author_code_executed"] is False
        fixed = before["inputs_expected_sha256"]
        assert {x.rpartition(" ")[2] for x in fixed} == {ONE, LIST, "SHA256SUMS"}
        assert "inputs_sha256" not in before
        assert before["admission"]["cpu_seconds_used"] > 0 and before["disk"]["sum_bytes"] > 0
        record = json.loads(world.run_record.read_text(encoding="utf-8"))
        assert record["started"] is True and record["process_tree_cpu_seconds"] > 0
        assert record["not_measured"] == [] and record["inputs_not_as_recorded"] == []
        assert fixed.items() <= record["inputs_used_sha256"].items()
        assert len(record["nonce"]) == 64
        effective = outcome(m, world, top)
        assert effective["criterion_4_met"] and effective["problems"] == []
        outcomes.append(effective["outcome"])
        size = len(json.dumps(after))
        # the names of the bundle's files, one of them ``verdict.py``, are public before the run
        told = {k: x for k, x in before.items() if k != "bundle_sha256"}
        shown = ran.stdout + ran.stderr + json.dumps([told, after])
        for mark in (*WORDS, effective["outcome"], "0.9961", record["nonce"]):
            assert mark not in shown, mark
        digests = [x for x in record["outputs_sha256"].values() if x in shown]
        assert digests == [] and after["record_sha256"] == sha(world.run_record.read_bytes())
        public.append((ran.returncode, ran.stdout, ran.stderr, size, sorted(before)))
        assert execute(world, "C1", "run-again")[0].returncode == 3
        assert (
            run_git(world.main, "status", "--porcelain")
            == "M docs/validation/v0.5.25/run-log.jsonl"
        )
    assert outcomes == ["REPRODUCED", "NOT_REPRODUCED"]
    assert public[0] == public[1] and public[0][0] == 0


def ready(world):
    """The log after an E4 that gave the locked inputs."""
    entries = executed("E4", equals_locked=True, commit=world.commit, lock_sha256=world.lock)
    with open(world.log, "ab") as f:
        f.write("".join(json.dumps(e) + "\n" for e in entries).encode())


AS = "record.STAND_IN = {!r}; execute.EXECUTIONS['C1'][0][:0] = ['-c', record.STAND_IN]"
BLIND = """
real = execute.os.lstat
def blind(path, **other):
    status = real(path, **other)  # before the start, the folder is not there
    if Path(path) == Path(sys.argv[1]).parents[1] / "run":
        raise PermissionError(13, "synthetic")
    return status
execute.os.lstat = blind
"""


@windows
@pytest.mark.parametrize(
    "patch, state, verdict",
    [
        # the comparator refuses its arguments' bundle: it says so and leaves nothing
        ("execute.EXECUTIONS['C1'][0][4] = '0' * 64", "not_run", None),
        # a process that began is not a comparator that started
        ("execute.EXECUTIONS['C1'][0][0] = 'absent.py'", "not_run", None),
        (AS.format("import time; time.sleep(60)") + "; record.SECONDS = 1", "not_run", None),
        ("sys.executable = 'absent.exe'", "not_run", None),
        (AS.format("raise SystemExit(0)"), "not_run", None),
        (AS.format("import absent_module"), "not_run", None),
        # the folder is there: it started, whatever it says afterwards
        (AS.format("import os; os.mkdir('run'); raise SystemExit(3)"), "started", "INCONCLUSIVE"),
        (AS.format("import os; os.mkdir('run'); raise SystemExit(0)"), "started", "INCONCLUSIVE"),
        # the folder cannot be examined: nothing is known
        (BLIND, "unresolved", None),
        ("execute.secrets.token_hex = None", "unresolved", None),  # the recorder itself stops
    ],
    ids=[
        "another_lock",
        "no_script",
        "no_time",
        "no_interpreter",
        "ends_before_the_folder",
        "import_error",
        "says_not_started_after_the_folder",
        "ends_after_the_folder",
        "folder_not_examinable",
        "recorder_stops",
    ],
)
def test_starts_of_the_run_that_fail(m, tmp_path, patch, state, verdict):
    world = World(tmp_path / "w")
    ready(world)
    ran, top = execute(world, "C1", "run", patch)
    assert ran.returncode == (1 if "token_hex" in patch else 0), ran.stderr
    record = outcome(m, world, top)
    assert (record["state"], record["outcome"]) == (state, verdict)
    assert record["criterion_4_met"] == (verdict == "REPRODUCED")
    assert execute(world, "C1", "again")[0].returncode == 3


@windows
def test_an_input_that_is_gone_is_found_by_the_run_itself(m, tmp_path):
    """No one reads the inputs before the comparator does, so the run starts and is inconclusive."""
    world = World(tmp_path / "w")
    ready(world)
    oid = blob_id(FILES[LIST])
    path = world.repo / ".git" / "objects" / oid[:2] / oid[2:]
    path.rename(path.with_name("moved"))
    _, top = execute(world, "C1", "run")
    record = outcome(m, world, top)
    assert record["state"] == "started" and record["outcome"] == "INCONCLUSIVE"
    assert not record["criterion_4_met"]


COUNTING = """
import sys
sys.dont_write_bytecode = True
sys.path[:0] = ["calibration/v0.5.25/compare", "calibration/v0.5.25"]
import inputs, run_c1
real = inputs.Objects.get
def counted(self, oid, kind):
    if kind == "blob":
        with open({out!r}, "a") as f:
            f.write(oid + "\\n")
    return real(self, oid, kind)
inputs.Objects.get = counted
sys.exit(run_c1.main(sys.argv[2:]))
"""
WATCHED = """
real = record.git
def watched(folder, *args):
    if "cat-file" in args:
        with open({out!r}, "a") as f:
            f.write(args[-1] + "\\n")
    return real(folder, *args)
record.git = watched
execute.EXECUTIONS['C1'][0][:0] = ['-c', {child!r}]
"""


@windows
def test_each_input_is_read_once_in_the_whole_execution(m, tmp_path):
    """The recorder's own readings and the comparator's are counted together."""
    world, out = World(tmp_path / "w"), str(tmp_path / "read.txt")
    ready(world)
    patch = WATCHED.format(out=out, child=COUNTING.format(out=out))
    ran, top = execute(world, "C1", "run", patch)
    assert ran.returncode == 0 and outcome(m, world, top)["outcome"] == "REPRODUCED", ran.stderr
    there = {name: blob_id(data) for name, data in author().items()}
    read = [x.rpartition(":")[2] for x in Path(out).read_text(encoding="utf-8").split()]
    of_inputs = sorted(there.get(x, x) for x in read if x in there or x in there.values())
    assert of_inputs == sorted(there[name] for name in (ONE, LIST, "SHA256SUMS"))


def refused_without_a_trace(world, which, name, patch=""):
    """Nothing starts, and neither the log nor the folders show an attempt."""
    log, tmp = world.log.read_bytes(), world.clone(name) / "tmp"
    ran, top = execute(world, which, name, patch)
    assert ran.returncode == 3 and "refused" in ran.stdout, ran.stdout + ran.stderr
    assert world.log.read_bytes() == log and not (top / "run").exists()
    assert not world.run_record.parent.exists() and not tmp.exists()
    return ran.stdout


@windows
@pytest.mark.parametrize("fault", FAULTS)
def test_the_run_does_not_start_on_a_log_that_the_verifier_would_not_read(tmp_path, fault):
    world = World(tmp_path / "w")
    spoiled_log(world, FAULTS[fault])
    assert "log" in refused_without_a_trace(world, "C1", "run")


@windows
@pytest.mark.parametrize("which", ["E4", "C1"])
@pytest.mark.parametrize("how", ["its .git", "the objects", "a .git file", "alternates"])
def test_the_recorder_refuses_a_repository_that_leads_elsewhere(tmp_path, which, how):
    world = World(tmp_path / "w")
    if which == "C1":
        ready(world)
    REDIRECTED[how](world.repo)
    assert "local" in refused_without_a_trace(world, which, "run")


@windows
@pytest.mark.parametrize("which", ["E4", "C1"])
def test_nothing_starts_over_the_disk_cap_or_when_it_is_not_known(tmp_path, which):
    world = World(tmp_path / "w")
    if which == "C1":
        ready(world)
    unknown = "def broken(path): raise OSError('synthetic')\nrecord.folder_bytes = broken"
    for patch in ("record.PEAK_DISK_CAP = record.FOLDER_BYTES", unknown):
        assert "disk" in refused_without_a_trace(world, which, "run", patch)


@windows
@pytest.mark.parametrize("folder", ["run", "tmp"])
def test_the_run_does_not_start_over_a_folder_that_is_there(tmp_path, folder):
    """An empty folder, which ``git status`` does not show: the comparator would not start, and its
    folder would say that it had."""
    world = World(tmp_path / "w")
    ready(world)
    (world.clone("run") / folder).mkdir()
    log = world.log.read_bytes()
    ran, top = execute(world, "C1", "run")
    assert ran.returncode == 3 and "there already" in ran.stdout, ran.stdout + ran.stderr
    assert world.log.read_bytes() == log and not world.run_record.parent.exists()
    assert list((top / folder).iterdir()) == []


@windows
def test_a_run_whose_cpu_time_is_not_known_stops_the_work(m, tmp_path):
    world = World(tmp_path / "w")
    ready(world)
    patch = "def broken(self): raise OSError('synthetic')\nrecord.Job.cpu_seconds = broken"
    ran, top = execute(world, "C1", "run", patch)
    assert ran.returncode == 0, ran.stderr
    files = ["--results", top / "run/results", "--log", world.log, "--after", world.run_record]
    argv = [*world.ids, *map(str, files), "--out"]
    place = world.clone("later")
    assert m.effective.main([*argv, str(tmp_path / "effective.json")], place) == 4
    assert m.dossier.main(["build", *argv, str(tmp_path / "dossier")], place) == 4
    assert not (tmp_path / "dossier").exists()


@windows
def test_e4_that_does_not_give_the_locked_inputs(m, tmp_path):
    world = World(tmp_path / "w")
    world.pdf.write_bytes(b"%PDF-1.5 another")
    ran, _ = execute(world, "E4", "e4")
    after = world.entries()[-1]
    assert ran.returncode == 1 and after["equals_locked"] is False and after["interrupted"] is None
    assert "has not completed" in execute(world, "C1", "run")[0].stdout


def test_the_log_decides_what_may_start(m):
    past = [e for name in ("E1b", "E2b", "E3b") for e in executed(name)]
    own = {"commit": K, "lock_sha256": D}
    good = executed("E4", equals_locked=True, **own)
    refusal = m.execute.refusal
    assert refusal("E4", past, K, D) is None and refusal("C1", [*past, *good], K, D) is None
    assert refusal("E4", past[:-2], K, D) and refusal("E4", past[:-1], K, D)
    assert refusal("E4", [*past, *good], K, D)
    assert refusal("C1", past, K, D)
    for bad in (
        good[:1],
        executed("E4", equals_locked=False, **own),
        executed("E4", **own),
        executed("E4", equals_locked=True, commit=K, lock_sha256="c" * 64),
        executed("E4", equals_locked=True, commit="c" * 40, lock_sha256=D),
        executed("E4", equals_locked=True, interrupted="time", **own),
        executed("E4", equals_locked=True, process_tree_cpu_seconds=None, **own),
        executed("E4", equals_locked=True, process_tree_cpu_seconds=1700.0, **own),
        [*good, {"id": "C1", "kind": "before"}],
    ):
        assert refusal("C1", [*past, *bad], K, D)


def test_the_commands_after_the_lock_are_the_conditions(m):
    assert m.execute.EXECUTIONS["E4"][0] is m.record.EXECUTIONS["E2b"][0]
    command = m.execute.EXECUTIONS["C1"][0]
    assert command[0] == f"{FOLDER}/compare/run_c1.py" and (ROOT / command[0]).is_file()
    assert command[1::2] == ["--commit", "--lock-sha256", "--repo", "--out"]


# -------------------------------------------------------------------------- the real bundle's files


def test_the_input_list_is_e2bs_and_names_what_the_manifest_reads(m):
    assert (BUNDLE / "expected_inputs.json").read_bytes() == (DOCS / "e2b/inputs.json").read_bytes()
    listed = json.loads((BUNDLE / "expected_inputs.json").read_text(encoding="utf-8"))
    named = m.c1.files_named((BUNDLE / "c1_manifest.csv").read_bytes())
    assert sorted(listed["c1_inputs"]) == sorted([*named, "SHA256SUMS"]) and len(named) == 10
    assert listed["pass"] is True and listed["c1_inputs_missing"] == []
    pins = json.loads((BUNDLE / "pins.json").read_text(encoding="utf-8"))
    assert pins["c1_expected_ids"] == IDS
    assert listed["pins_sha256"] == sha((BUNDLE / "pins.json").read_bytes())


def test_the_tools_behind_the_evidence_are_those_that_ran():
    """Every file that E1b, E2b and E3b logged is still, byte for byte, the one that ran. Only the
    README is not a tool."""
    log = (DOCS / "run-log.jsonl").read_text(encoding="utf-8").splitlines()
    entries = [json.loads(line) for line in log]
    ran = [e for e in entries if e.get("kind") == "before" and e["id"] in ("E1b", "E2b", "E3b")]
    assert len(ran) == 3
    for entry in ran:
        now = {n: sha((BUNDLE / n).read_bytes()) for n in entry["bundle_sha256"]}
        assert {n for n, x in entry["bundle_sha256"].items() if now[n] != x} <= {"README.md"}


def test_the_evidence_list_holds_the_records_of_criteria_1_and_2(m):
    evidence = json.loads((BUNDLE / "evidence.json").read_text(encoding="utf-8"))
    for name, digest in evidence["records"].items():
        assert sha((ROOT / name).read_bytes()) == digest, name
    summary = json.loads((DOCS / "e3b/summary.json").read_text(encoding="utf-8"))
    assert list(evidence["private"].values()) == [summary["transcription_sha256"]]
    assert summary["matched"] == 54 and summary["unresolved"] == []
    with open(DOCS / "reads/answers-final.csv", encoding="utf-8", newline="") as f:
        assert len(list(csv.DictReader(f))) == 112


def test_the_real_log_is_one_the_verifier_can_read(m):
    """After the run, a line that this reader refuses would leave the run unresolved for good."""
    data = (DOCS / "run-log.jsonl").read_bytes()
    assert m.effective.state_of_run(data, None, K, D)[0] in ("not_run", "started", "unresolved")
    entries = m.bundle.log_entries(data)
    assert len(entries) == data.count(b"\n") >= 18
    if not any(e.get("id") == "C1" for e in entries):  # until the run
        assert m.effective.state_of_run(data, None, K, D)[:2] == ("not_run", "no before-entry")


def test_the_claim_is_generated_and_attaches_every_file(m, tmp_path):
    assert (BUNDLE / "claim.yaml").read_bytes() == m.gen_claim.text(BUNDLE).encode()
    loaded = load_claim(BUNDLE / "claim.yaml")
    there = {p.relative_to(BUNDLE).as_posix() for p in BUNDLE.rglob("*") if p.is_file()}
    there = {p for p in there if "__pycache__" not in p} - LOCKS
    assert {a.path for a in loaded.claim.attachments} == there
    assert loaded.claim.kind == "replicate" and loaded.claim.targets[0]["units"] == 54
    assert loaded.claim.definitions["disclosure"] == m.verdict.DISCLOSURE
    shutil.copytree(BUNDLE, tmp_path / "b", ignore=shutil.ignore_patterns("__pycache__"))
    (tmp_path / "b" / "notes.txt").write_bytes(b"x")
    with pytest.raises(SystemExit, match=r"no role: notes\.txt"):
        m.gen_claim.text(tmp_path / "b")


def test_every_file_of_the_bundle_has_lf_line_ends():
    for path in BUNDLE.rglob("*"):
        if path.is_file() and "__pycache__" not in path.parts:
            assert b"\r" not in path.read_bytes(), path


def test_nothing_after_the_freeze_opens_the_network_or_runs_the_author():
    """The modules that the run imports, by their syntax: no network module, and no process but
    ``git`` (``inputs.py``) and the interpreter (``execute.py``, ``record.py``)."""
    import ast

    allowed = {"inputs.py", "record.py", "execute.py"}
    for path in [*BUNDLE.glob("*.py"), *(BUNDLE / "compare").glob("*.py")]:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        names = {
            a.name.split(".")[0]
            for n in ast.walk(tree)
            if isinstance(n, ast.Import)
            for a in n.names
        }
        names |= {
            (n.module or "").split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)
        }
        assert not names & {"socket", "urllib", "http", "ftplib", "ssl", "requests", "httpx"}
        assert "subprocess" not in names or path.name in allowed, path
        assert not names & {"check_paper_numbers", "importlib", "runpy"}
