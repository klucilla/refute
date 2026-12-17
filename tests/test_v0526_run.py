"""v0.5.26, from the bundle to the recount: the comparator, the records, the checks of the lock, E4
and the run, and the dossier (charter, sections 4 to 6).

On synthetic data only: the author's repository, the preprint, the manifest and the records of the
earlier attempt are written by this file, and the lock is made in a temporary repository. No real
input is read, and no row of the real manifest is evaluated. The recorder's own tests are Windows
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
from typer.testing import CliRunner

from conftest import CACHE, cache_test_dir
from refute.cli import app
from refute.core.claim import load_claim
from refute.core.codehash import code_files
from refute.core.lock import create_lock
from test_v0525_c1 import blob_id, executed, make_repo

ROOT = Path(__file__).resolve().parents[1]
FOLDER, OLD = "calibration/v0.5.26", "calibration/v0.5.25"
BUNDLE = ROOT / FOLDER
DOCS = ROOT / "docs" / "validation"
FOLDERS = (BUNDLE, BUNDLE / "compare")
NAMES = ("inputs", "c1", "record", "bundle", "verdict", "run_c1", "effective", "execute")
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
        self.folder, self.results = tmp_path / "run", tmp_path / "run" / "results"

    def run(self):
        self.results.mkdir(parents=True)
        self.m.run_c1.compare(self.snapshot, self.repo, self.results, self.top)
        return self

    def read(self, name):
        return json.loads((self.results / name).read_text(encoding="utf-8"))

    def record(self):
        return self.read("verdicts.json")["verdicts"]["C1"]

    def errors(self):
        return self.read("verdicts.json")["comparator_errors"]

    def recorded(self):
        return {f"run/results/{n}": sha((self.results / n).read_bytes()) for n in OUTPUTS}

    def problems(self, recorded=None):
        left = self.m.effective.outputs_of(self.folder)
        return self.m.effective.problems_of(self.snapshot, left, recorded or self.recorded())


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


def test_the_labels_and_the_disclosure_are_the_roadmaps_and_the_charters(m):
    roadmap = " ".join((ROOT / "ROADMAP.md").read_text(encoding="utf-8").split())
    charter = (ROOT / "docs/plans/v0.5.26-charter.md").read_text(encoding="utf-8")
    assert list(m.verdict.LIMITS) == ["v0.5.22", "v0.5.23", "v0.5.24", "v0.5.25"]
    for label in m.verdict.LIMITS.values():
        assert f"'{label}'" in roadmap and f"'{label}'" in " ".join(charter.split())
    assert m.verdict.DISCLOSURE in " ".join(charter.split()) and len(m.verdict.DECLARED) == 5
    for said in ("F10 and F11 changed", "PACK-V0525", "CLOSE-V0525, item 6"):  # OPEN-V0526, item 4
        assert said in m.verdict.DECLARED[-1] and said.split(",")[0] in roadmap
    claim = load_claim(BUNDLE / "claim.yaml").claim.definitions
    assert [claim[f"limits of {name}"] for name in m.verdict.LIMITS] == [*m.verdict.LIMITS.values()]
    assert claim["declared_limits"] == "; ".join(m.verdict.DECLARED)
    assert claim["not_blind"] == m.verdict.NOT_BLIND


# --------------------------------------------------------------------------------- the comparator


def test_the_comparator_reproduces_and_the_package_agrees(m, tmp_path):
    case = Case(m, tmp_path).run()
    assert case.record()["verdict"] == "REPRODUCED" and case.errors() == {}
    assert case.record()["integrity"] == CLEAN | {"checked": 2, "total": 2}
    assert [r["value"] for r in case.read("c1.json")["rows"]] == [12, 0.9961, 2, 1.0]
    assert sorted(p.name for p in case.results.iterdir()) == OUTPUTS
    problems, rebuilt = case.problems()
    assert problems == [] and rebuilt == case.record()
    assert rebuilt["disclosure"] and rebuilt["not_blind"] and len(rebuilt["limits"]) == 4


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


RIGHT = sha(FILES[LIST])


@pytest.mark.parametrize(
    "names",
    [
        [(WRONG, LIST), (RIGHT, f"./{LIST}")],
        [(RIGHT, LIST), (WRONG, f"./{LIST}")],
        [(WRONG, f"./{LIST}"), (RIGHT, LIST)],
        [(RIGHT, f"././{LIST}"), (RIGHT, LIST)],  # the same digest: still two lines for one file
        [(RIGHT, f"./{LIST}"), (RIGHT, f"./{LIST}")],
    ],
)
def test_two_spellings_of_one_file_are_a_repeated_line(m, tmp_path, names):
    """Charter, section 5.1: never the author's defect, and never hidden."""
    lines = f"{sha(FILES[ONE])}  {ONE}\n" + "".join(f"{x}  {name}\n" for x, name in names)
    case = Case(m, tmp_path, sums=lines.encode()).run()
    assert case.record()["verdict"] == "INCONCLUSIVE"
    assert case.errors() == {"integrity": "sums_malformed"} and case.problems()[0] == []
    assert case.record()["integrity"] == CLEAN | {"checked": 1, "total": 2, "not_compared": 1}


@pytest.mark.parametrize("good", [True, False])
@pytest.mark.parametrize("lead", ["./", "././"])
def test_one_line_with_a_leading_dot_is_compared(m, tmp_path, lead, good):
    lines = f"{sha(FILES[ONE])}  {lead}{ONE}\n{RIGHT if good else WRONG}  {lead}{LIST}\n"
    case = Case(m, tmp_path, sums=lines.encode()).run()
    assert case.record()["verdict"] == ("REPRODUCED" if good else "NOT_REPRODUCIBLE")
    assert case.errors() == {} and case.problems()[0] == []
    assert case.record()["integrity"] == CLEAN | {
        "checked": 2,
        "total": 2,
        "pin_failures": int(not good),
    }


@pytest.mark.parametrize(
    "name",
    [
        f"/{LIST}",
        f"C:/{LIST}",
        f"C:{LIST}",
        f"../{LIST}",
        f"./../{LIST}",
        f"x/../{LIST}",
        f"x/./{LIST}",
        f"x//{LIST}",
        f".//{LIST}",
        f"{LIST}/",
        f"{LIST}/.",
        ".",
        "./",
        f".\\{LIST}",
    ],
)
def test_a_name_that_is_not_one_path_makes_the_list_malformed(m, tmp_path, name):
    """The line's digest is not the file's: a looser reader would call it the author's defect, or
    pass over it."""
    sums = sums_of(FILES) + f"{WRONG}  {name}\n".encode()
    case = Case(m, tmp_path, sums=sums).run()
    assert case.record()["verdict"] == "INCONCLUSIVE"
    assert case.errors() == {"integrity": "sums_malformed"} and case.problems()[0] == []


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
    assert case.problems() == ([], case.record())  # complete, and inconclusive


@pytest.mark.parametrize("known", [True, False])
def test_an_input_absent_from_the_commit(m, tmp_path, known):
    """Fixed before the lock and gone, or never in the list: both are Refute's side. Only the first
    can be a complete package."""
    rows = [*ROWS[:3], ("R4", "J('s2_summary.json', 'n')", "1", "exact", "1")]
    gone = {"selection/out/s2_summary.json": b"{}"} if known else None
    case = Case(m, tmp_path, rows=rows, fixed=gone).run()
    assert case.read("c1.json")["rows"][3]["error_class"] == "input_absent"
    assert case.record()["verdict"] == "INCONCLUSIVE" and bool(case.problems()[0]) is not known


def test_a_corrupt_object_is_refutes_side(m, tmp_path):
    case = Case(m, tmp_path)
    oid = blob_id(FILES[LIST])
    path = case.repo / ".git" / "objects" / oid[:2] / oid[2:]
    other = blob_id(FILES[ONE])
    os.chmod(path, 0o644)
    path.write_bytes((path.parents[1] / other[:2] / other[2:]).read_bytes())
    case.run()
    assert case.record()["verdict"] == "INCONCLUSIVE" and case.errors()["inputs"]
    assert case.record()["integrity"]["pin_failures"] == 0 and case.problems()[0] == []


def test_a_repository_that_is_not_there_or_not_local(m, tmp_path):
    for k, place in enumerate((tmp_path / "nowhere", Path("//host/share/repo"))):
        case = Case(m, tmp_path / str(k))
        case.repo = place
        case.run()
        assert case.record()["verdict"] == "INCONCLUSIVE"
        assert case.errors() == {"inputs": "tree_not_verified", "integrity": "sums_unreadable"}
        assert case.record()["completed"] == 0 and case.read("provenance.json")["files_read"] == {}
        assert [r["status"] for r in case.read("c1.json")["rows"]] == ["error"] * 4
        assert case.problems()[0] == []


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
    assert case.record()["verdict"] == "INCONCLUSIVE" and case.problems()[0] == []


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
    folder = tmp_path / "run"
    case.__dict__ |= finished.__dict__ | {"folder": folder, "results": folder / "results"}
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
        ({"checked": 0, "not_compared": 2}, {"integrity": "other"}),
        ({"checked": 0, "not_compared": 2}, {"inputs": "tree_not_verified"}),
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
    assert case.problems(case.recorded() | {f"run/{name}": sha(b"gone")})[0]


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
        recorded = case.recorded()
        spoil(case.results / name)
        assert case.problems(recorded)[0]


# ------------------------------------------------------------------- what the records say of a run

K, D = "a" * 40, "b" * 64
LOCKS = {"claim.lock.json", "LOCK_HISTORY.md"}
FOUR = {f"run/results/{n}": "0" * 64 for n in OUTPUTS}


def lines(*entries) -> bytes:
    return "".join(json.dumps(e) + "\n" for e in entries).encode()


SAID = "compare: starting\ncompare: started\ncompare: done"


class Records:
    """The entries that the recorder writes for one lock, worked out here from the bundle's bytes.
    The tests that go through the recorder itself show that they have its form."""

    def __init__(self, commit: str, lock: str, files: dict[str, bytes]):
        fixed, pins = (json.loads(files[n]) for n in ("expected_inputs.json", "pins.json"))
        self.pair = {"commit": commit, "lock_sha256": lock, "attempt": 1, "approval": APPROVAL}
        self.of_lock = {
            "bundle_sha256": {n: sha(x) for n, x in files.items() if n not in LOCKS},
            "author_commit": pins["author_commit"],
            "script_blob": pins["check_script"]["blob"],
        }
        self.wanted = {f".cache/v0522/inputs/repo {n}": x for n, x in fixed["c1_inputs"].items()}
        self.page = {".cache/v0522/inputs/pdf/tyc7188.pdf": fixed["pdf_sha256"]}
        self.gave = {"inputs.json": sha(files["expected_inputs.json"])}

    def before(self, which: str) -> dict:
        wanted = self.wanted | (self.page if which == "E4" else {})
        entry = executed(which)[0] | self.pair | self.of_lock
        return json.loads(json.dumps(entry | {"inputs_expected_sha256": wanted}))

    def e4(self, **changes) -> list[dict]:
        """The two entries of an E4 that gave the locked inputs."""
        after = executed("E4", equals_locked=True, outputs_sha256=dict(self.gave))[1]
        return [self.before("E4"), after | self.pair | changes]

    def logged(self, after=None, public=True, **changes) -> bytes:
        """The public log: E4, the run's before-entry and the SHA-256 of its after-record, if
        any."""
        entries = [*self.e4(), self.before("C1") | changes]
        if after is not None and public:
            entries.append({"id": "C1", "kind": "after", "record_sha256": sha(after)})
        return lines(*entries)

    def after(self, **changes) -> bytes:
        entry = {"id": "C1", "kind": "after", "exit_code": 0, "stdout": SAID} | self.pair
        entry |= {"process_tree_cpu_seconds": 2.0, "folder_bytes": 10, "not_measured": []}
        entry |= {"disk": {"phase_folder_bytes": 10}, "interrupted": None, "started": True}
        return dumps(entry | {"outputs_sha256": FOUR, "package_problems": []} | changes)


SMALL = {
    "pins.json": dumps({"author_commit": "c" * 40, "check_script": {"blob": "d" * 40}}),
    "expected_inputs.json": dumps({"c1_inputs": {ONE: "1" * 64}, "pdf_sha256": "2" * 64}),
}
SYNTHETIC = Records(K, D, SMALL)
e4_entries, logged, after_record = SYNTHETIC.e4, SYNTHETIC.logged, SYNTHETIC.after


def refused(**changes) -> dict:
    entry = {"id": "C1", "kind": "refused", "commit": K, "lock_sha256": D, "reason": "x"}
    return entry | changes


GOOD = after_record()
OFF = {"started": False, "exit_code": 3, "outputs_sha256": {}, "package_problems": None}
OFF["stdout"] = "compare: not started; the bundle is not the locked one (lock_sha256)"
NEVER = after_record(**OFF)
E4S = lines(*e4_entries())


@pytest.mark.parametrize(
    "log, after, there, state",
    [
        # nothing that says it: never "not run" (charter, section 5.2)
        (None, None, False, "unresolved"),
        (b"", None, False, "unresolved"),
        (E4S, None, False, "unresolved"),  # the log of a clone, or of before the run
        (E4S, GOOD, True, "unresolved"),
        (E4S, GOOD, False, "unresolved"),
        (E4S, None, True, "unresolved"),
        (None, GOOD, False, "unresolved"),  # an after-record with no log
        (lines({"id": "C1", "kind": "note"}), None, False, "unresolved"),
        # torn or malformed
        (logged(GOOD)[:-1], GOOD, True, "unresolved"),
        (logged(GOOD)[:-30] + b"\n", GOOD, True, "unresolved"),
        (logged(GOOD) + b"\n", GOOD, True, "unresolved"),
        (logged(GOOD) + b"[]\n", GOOD, True, "unresolved"),
        (logged(GOOD) + b'{"id": "x", "id": "y", "kind": "note"}\n', GOOD, True, "unresolved"),
        (logged(GOOD) + b'{"id": "x", "kind": "other"}\n', GOOD, True, "unresolved"),
        (logged(GOOD) + b'{"id": "x", "kind": []}\n', GOOD, True, "unresolved"),
        (logged(GOOD) + b'{"id": "x", "kind": {}}\n', GOOD, True, "unresolved"),
        (logged(GOOD) + b'{"id": "x", "kind": 1}\n', GOOD, True, "unresolved"),
        (logged(GOOD) + b'{"id": "x"}\n', GOOD, True, "unresolved"),
        # a part is missing, or is another one
        (logged(), None, False, "unresolved"),  # the recorder was lost
        (logged(), GOOD, True, "unresolved"),
        (logged(GOOD), None, True, "unresolved"),
        (logged(GOOD), b"", True, "unresolved"),
        (logged(GOOD), after_record(exit_code=1), True, "unresolved"),
        (logged(GOOD) + lines({"id": "C1", "kind": "before"}), GOOD, True, "unresolved"),
        (logged(GOOD, commit="c" * 40), GOOD, True, "unresolved"),
        (logged(GOOD, lock_sha256="c" * 64), GOOD, True, "unresolved"),
        (logged(x := after_record(commit="c" * 40)), x, True, "unresolved"),
        (logged(x := after_record(id="E4")), x, True, "unresolved"),
        (logged(x := b"[]\n"), x, True, "unresolved"),
        # whether it started is not said, or is contradicted
        (logged(x := after_record(started=None)), x, True, "unresolved"),
        (logged(x := after_record(started="false")), x, False, "unresolved"),
        (logged(x := after_record(stdout="compare: starting")), x, True, "unresolved"),
        (logged(x := after_record(stdout=None)), x, True, "unresolved"),
        (logged(x := after_record(**OFF | {"stdout": SAID})), x, False, "unresolved"),
        (logged(x := after_record(**OFF | {"stdout": SAID[:17]})), x, False, "unresolved"),
        (logged(x := after_record(**OFF | {"stdout": ""})), x, False, "not_run"),
        (logged(NEVER), NEVER, True, "unresolved"),
        (logged(NEVER), NEVER, None, "unresolved"),
        (logged(x := after_record(**OFF | {"exit_code": 0})), x, False, "unresolved"),
        (logged(x := after_record(**OFF | {"outputs_sha256": FOUR})), x, False, "unresolved"),
        (logged(x := after_record(**OFF | {"outputs_sha256": None})), x, False, "unresolved"),
        # positively established
        (logged(NEVER), NEVER, False, "not_run"),
        (E4S + lines(refused()), None, False, "not_run"),
        (E4S + lines(refused(), refused()), None, False, "not_run"),
        (E4S + lines(refused()), NEVER, False, "unresolved"),
        (E4S + lines(refused()), None, True, "unresolved"),
        (E4S + lines(refused()), None, None, "unresolved"),
        (E4S + lines(refused(commit="c" * 40)), None, False, "unresolved"),
        (lines(refused()) + logged(GOOD), GOOD, True, "unresolved"),  # it was not to start
        # it started
        (logged(GOOD), GOOD, True, "complete"),
        (logged(GOOD) + lines(refused()), GOOD, True, "complete"),  # a later call
        (logged() + lines(refused()) + logged(GOOD)[len(logged()) :], GOOD, True, "complete"),
        (logged(x := after_record(exit_code=1)), x, True, "incomplete"),
        (logged(x := after_record(exit_code=None, interrupted="time")), x, True, "incomplete"),
        (logged(x := after_record(interrupted="time")), x, True, "incomplete"),
        (logged(x := after_record(outputs_sha256=None)), x, True, "incomplete"),
        (logged(x := after_record(outputs_sha256={})), x, True, "incomplete"),
        (logged(x := after_record(package_problems=["x"])), x, True, "incomplete"),
        (logged(x := after_record(package_problems=None)), x, True, "incomplete"),
        (
            logged(x := after_record(outputs_sha256=FOUR | {"run/results.partial/c1.json": "0"})),
            x,
            True,
            "incomplete",
        ),
    ],
)
def test_states_of_a_run(m, log, after, there, state):
    snapshot = m.bundle.Snapshot(K, "e" * 40, D, {}, SMALL)
    assert m.effective.state_of_run(snapshot, log, after, there)[0] == state


# ------------------------------------------------------------- a synthetic lock, from end to end


def remove_inside(root: Path, place: Path) -> None:
    """Delete ``place`` only when it lies inside ``root``, the test's own folder (B1 of the v0.5.26
    freeze-review backlog). ``root`` must be a folder of :func:`conftest.cache_test_dir`, inside the
    project (``.cache/test-<name>/<uuid>``), never pytest's temporary folder, which in CI lies
    outside it. A link is removed, never followed; ``root`` itself and any path outside it are
    refused, as written (``..`` folded the same way on every system, so a path that leaves
    ``root`` is refused even where it does not exist) and once resolved."""
    base = root.resolve(strict=True)
    if base.parent.parent != CACHE.resolve(strict=True) or not base.parent.name.startswith("test-"):
        raise AssertionError(f"refused: {base} is not a .cache/test-<name>/<uuid> folder")
    top, written = (Path(os.path.normpath(os.path.abspath(p))) for p in (root, place))
    if written == top or not written.is_relative_to(top):
        raise AssertionError(f"refused: {place} is outside {top}")
    if place.is_symlink() or place.is_junction():
        if not place.parent.resolve(strict=True).is_relative_to(base):
            raise AssertionError(f"refused: {place} is outside {base}")
        place.unlink()
        return
    if not place.exists():
        return
    target = place.resolve(strict=True)
    if target == base or not target.is_relative_to(base):
        raise AssertionError(f"refused: {place} is outside {base}")
    if target.is_dir():
        shutil.rmtree(target)
    else:
        target.unlink()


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


PRIVATE = ".cache/v0525/e3b-out/transcription.jsonl"
E2B = "docs/validation/v0.5.25/e2b/inputs.json"


class World:
    """A checkout with the bundle's own files, synthetic inputs and records, and a lock: ``main`` is
    the working checkout, ``frozen`` its commit V and ``commit`` the lock commit K. Before V there
    are two commits of the earlier attempt: its tools as they ran, and its records."""

    def __init__(self, root: Path, files=FILES, lock_code_of=None):
        self.root = root
        self.main, self.folder = root / "main", root / "main" / FOLDER
        self.repo = self.main / ".cache/v0522/inputs/repo"
        self.pdf = self.main / ".cache/v0522/inputs/pdf/tyc7188.pdf"
        self.log = self.main / "docs/validation/v0.5.26/run-log.jsonl"
        self.after = self.main / ".cache/v0526/run-record/after.json"
        self.dossier = self.main / ".cache/v0526/dossier"
        self.repo.parent.mkdir(parents=True)
        there, page = author(files), b"%PDF-1.5 synthetic"
        pins = {
            "author_commit": make_repo(self.repo, there),
            "check_script": {
                "path": "check_paper_numbers.py",
                "blob": blob_id(there["check_paper_numbers.py"]),
            },
            "c1_manifest": {"sha256": sha(manifest_of())},
            "c1_expected_ids": [r[0] for r in ROWS],
            "preprint": {"bytes": len(page), "md5": hashlib.md5(page).hexdigest()},
        }
        pins["preprint"]["sha256"] = sha(page)
        self.put(self.pdf, page)
        self.put(".gitignore", b".cache/\n")
        self.put(".gitattributes", b"* -text\n")
        run_git(self.main, "init", "-q")

        carried = {n: (BUNDLE / n).read_bytes() for n in ("inputs.py", "compare/c1.py")}
        carried |= {"pins.json": dumps(pins), "c1_manifest.csv": manifest_of()}
        tools = carried | {"audit/audit_checks.py": b"# a tool that is not carried\n"}
        for name, data in tools.items():
            self.put(f"{OLD}/{name}", data)
        ran = commit_all(self.main)

        (root / "fixed").mkdir()
        tool = self.main / OLD
        argv = [tool / "inputs.py", "--pins", tool / "pins.json", "--repo", self.repo]
        argv += ["--pdf", self.pdf, "--manifest", tool / "c1_manifest.csv"]
        done = subprocess.run(
            [sys.executable, "-I", "-B", *argv], cwd=root / "fixed", capture_output=True
        )
        assert done.returncode == 0, done.stdout + done.stderr
        fixed = (root / "fixed" / "inputs.json").read_bytes()
        old = json.loads((BUNDLE / "evidence.json").read_text(encoding="utf-8"))
        base = old["baseline"]
        listed = {
            "outputs_schema": old["outputs_schema"],
            "private": {PRIVATE: sha(b"a record\n")},
            "records": {E2B: sha(fixed)},
        }
        entries = [e for name in ("E1b", "E2b", "E3b") for e in executed(name)]
        for entry in entries[::2]:
            entry |= {"commit": ran, "bundle_sha256": {n: sha(x) for n, x in tools.items()}}
        self.put(PRIVATE, b"a record\n")
        records = {
            E2B: fixed,
            base["evidence"]: dumps(listed),
            base["run_log"]: lines(*entries),
            base["approval"]: b"approved\n",
        }
        for name, data in records.items():
            self.put(name, data)
        self.put(f"{OLD}/expected_inputs.json", fixed)
        self.base = commit_all(self.main)

        for path in sorted(BUNDLE.rglob("*")):
            rel = path.relative_to(BUNDLE)
            if path.is_file() and "__pycache__" not in rel.parts and rel.name not in LOCKS:
                self.put(f"{FOLDER}/{rel.as_posix()}", path.read_bytes())
        for name, data in (carried | {"expected_inputs.json": fixed}).items():
            self.put(f"{FOLDER}/{name}", data)
        listed["baseline"] = base | {"commit": self.base}
        listed["records"] = {n: {"commit": self.base, "sha256": sha(x)} for n, x in records.items()}
        listed["tools"] = {
            f"{OLD}/{n}": {"commit": ran, "sha256": sha(x)} for n, x in tools.items()
        }
        self.put(f"{FOLDER}/evidence.json", dumps(listed))
        self.put(self.log, b"")
        for path in code_files(ROOT):  # the checkout holds the code that runs the checks
            self.put(path.relative_to(ROOT).as_posix(), path.read_bytes())
        if lock_code_of:
            self.put("src/refute/__init__.py", b"# other code\n")
        self.frozen = commit_all(self.main)
        create_lock(self.folder / "claim.yaml", code_root=lock_code_of or self.main)
        self.commit = commit_all(self.main)
        self.lock = sha((self.folder / "claim.lock.json").read_bytes())
        self.ids = ("--commit", self.commit, "--lock-sha256", self.lock)
        self.own = {"commit": self.commit, "lock_sha256": self.lock}
        listed = (p for p in self.folder.rglob("*") if p.is_file())
        files = {p.relative_to(self.folder).as_posix(): p.read_bytes() for p in listed}
        self.records = Records(self.commit, self.lock, files)

    def put(self, name, data: bytes) -> None:
        place = self.main / name
        place.parent.mkdir(parents=True, exist_ok=True)
        place.write_bytes(data)

    def clone(self) -> Path:
        """The one clone of K at its place, as if it had just been made."""
        top = self.main / ".cache/v0526/clone"
        if not top.exists():
            run_git(self.main, "clone", "-q", "--no-local", str(self.main), str(top))
        run_git(top, "update-ref", "refs/remotes/origin/main", self.commit)
        run_git(top, "checkout", "-q", "-f", "--detach", self.commit)
        # What git does not track, ignored files included, is removed one path at a time, each
        # inside this test's temporary folder; never ``git clean`` (B1).
        for name in run_git(top, "ls-files", "-z", "--others", "--directory").split("\0"):
            if name:
                remove_inside(self.root, top / name.rstrip("/"))
        return top

    def fresh(self) -> Path:
        """That clone, with nothing recorded of any execution."""
        self.log.write_bytes(b"")
        for place in (self.after.parent, self.dossier):
            remove_inside(self.root, place)
        return self.clone()

    def ready(self) -> Path:
        """That clone, after an E4 that gave the locked inputs."""
        top = self.fresh()
        self.log.write_bytes(lines(*self.records.e4()))
        return top

    def entries(self) -> list[dict]:
        return [json.loads(x) for x in self.log.read_text(encoding="utf-8").splitlines()]


def test_remove_inside_deletes_only_inside_the_test_folder(tmp_path, request):
    """B1: the fixture's deletions stay inside the test's own folder in the project's ``.cache``."""
    root, other = cache_test_dir("v0526-remove", request), tmp_path / "other"
    (root / "a" / "b").mkdir(parents=True)
    (root / "a" / "b" / "f").write_bytes(b"x")
    (root / "g").write_bytes(b"y")
    other.mkdir()
    (other / "kept").write_bytes(b"z")
    remove_inside(root, root / "a")
    remove_inside(root, root / "g")
    remove_inside(root, root / "absent")
    assert sorted(p.name for p in root.iterdir()) == []
    for refused in (root, other, other / "kept", root / "x" / ".." / ".." / root.name, tmp_path):
        with pytest.raises(AssertionError, match="refused"):
            remove_inside(root, refused)
    assert (other / "kept").read_bytes() == b"z"
    (tmp_path / "root" / "f").parent.mkdir()
    (tmp_path / "root" / "f").write_bytes(b"w")
    with pytest.raises(AssertionError, match="refused"):  # pytest's folder is not a root
        remove_inside(tmp_path / "root", tmp_path / "root" / "f")
    assert (tmp_path / "root" / "f").read_bytes() == b"w"


def test_no_git_clean_in_the_phase_tests():
    """B1: no test of this file asks git to clean."""
    text = Path(__file__).read_text(encoding="utf-8")
    asked = '"' + "clean" + '", "-q"'
    assert asked not in text and "-ff" + "dx" not in text


@pytest.fixture(scope="module")
def made(request):
    """One locked world. Each test takes its clone anew, and changes nothing else of ``main`` but
    the log and the private records."""
    return World(cache_test_dir("v0526-world", request))


def test_bundle_that_is_the_locked_one(m, made):
    top = made.fresh()
    snapshot = m.bundle.load(top, made.commit, made.lock)
    assert snapshot.parent == made.frozen and "compare/c1.py" in snapshot.digests()
    assert set(snapshot.files) - set(snapshot.digests()) == LOCKS
    assert not m.bundle.changed_since(snapshot, top)
    assert m.bundle.main_of(top) == made.main


@pytest.mark.parametrize("name", [".cache/v0526/clone-2", ".cache/v0525/clone", "clone", "."])
def test_no_program_runs_from_another_place(m, made, tmp_path, name, capsys):
    """The log, the after-record and the outputs are found from the clone's one place. From any
    other there is no answer, not another log's."""
    top = made.main / name
    with pytest.raises(m.bundle.BundleError, match="not_at"):
        m.bundle.main_of(top)
    made.fresh()
    assert m.execute.run("E4", APPROVAL, made.commit, made.lock, top) == 3
    assert made.log.read_bytes() == b"" and "refused" in capsys.readouterr().out


def flip(path: Path) -> None:
    path.write_bytes(path.read_bytes()[:-1] + b" ")


@pytest.mark.parametrize(
    "name, spoil",
    [
        ("c1_manifest.csv", lambda p: p.unlink()),
        ("c1_manifest.csv", lambda p: p.write_bytes(p.read_bytes().replace(b"\n", b"\r\n"))),
        ("pins.json", flip),
        ("compare/c1.py", flip),
        ("claim.yaml", flip),
        ("claim.lock.json", flip),
        ("LOCK_HISTORY.md", lambda p: p.unlink()),
        ("added.py", lambda p: p.write_bytes(b"")),
        ("compare/__pycache__/c1.cpython-313.pyc", lambda p: p.write_bytes(b"x")),
    ],
)
def test_bundle_changed_on_disk_after_the_lock(m, made, name, spoil):
    top = made.fresh()
    snapshot = m.bundle.load(top, made.commit, made.lock)
    target = top / FOLDER / name
    target.parent.mkdir(exist_ok=True)
    spoil(target)
    with pytest.raises(m.bundle.BundleError, match=re.escape(f"disk:{name}")):
        m.bundle.load(top, made.commit, made.lock)
    assert m.bundle.changed_since(snapshot, top)


def test_bundle_with_another_commit_or_lock(m, made):
    top = made.fresh()
    for commit, lock, reason in (
        (made.commit, "0" * 64, "lock_sha256"),
        (made.frozen, made.lock, "lock_absent"),
        ("0" * 40, made.lock, "unreadable"),
        ("--help", made.lock, "unreadable"),
    ):
        with pytest.raises(m.bundle.BundleError, match=reason):
            m.bundle.load(top, commit, lock)


def crlf(path: Path) -> None:
    path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))


@pytest.mark.parametrize(
    "change, reason",
    [
        (lambda f: (f / "pins.json").write_bytes(b"{}"), "attachments"),
        (lambda f: (f / "more.txt").write_bytes(b"x"), "attachments"),
        (lambda f: (f / "inputs.py").unlink(), "attachments"),
        (lambda f: crlf(f / "inputs.py"), "attachments"),  # ``refute verify`` hashes it with LF
        (lambda f: (f.parents[1] / "uv.lock").write_bytes(b"x"), "environment"),
        (lambda f: (f.parents[1] / "pyproject.toml").unlink(), "environment"),
        (None, "lock_parent"),
    ],
)
def test_bundle_of_a_commit_that_is_not_the_locks(m, made, change, reason):
    """The bytes of the commit itself are not the locked ones: K was not made from the lock, or a
    later commit is given as K."""
    top = made.fresh()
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


def comparator(m, made, top, out=None, **other):
    opts = {"--commit": made.commit, "--lock-sha256": made.lock, "--repo": made.repo}
    opts |= {"--out": out or top / "run"}
    argv = [str(x) for pair in (opts | other).items() for x in pair]
    return m.run_c1.main(argv, top)


def test_the_comparator_starts_only_on_the_locked_bundle(m, made, capsys):
    top = made.fresh()
    out = top / "run"
    assert comparator(m, made, top, **{"--lock-sha256": "0" * 64}) == 3
    (top / FOLDER / "extra").write_bytes(b"")
    assert comparator(m, made, top) == 3
    (top / FOLDER / "extra").unlink()
    assert not out.exists()  # a known non-start leaves nothing
    assert m.run_c1.main(["--commit", made.commit], top) == 2
    assert comparator(m, made, top) == 0
    assert sorted(p.name for p in (out / "results").iterdir()) == OUTPUTS
    assert [p.name for p in out.iterdir()] == ["results"]
    before = {p.name: p.read_bytes() for p in (out / "results").iterdir()}
    assert comparator(m, made, top) == 3  # nothing is written over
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
    # beside the world's checkout: in a World's own folder (``main``), or beside a bare ``w``
    anchor = "main" if "main" in at.parts else "w"
    away = at.parents[len(at.parts) - 1 - at.parts.index(anchor)] / "away"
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
    top, repo = made.fresh(), tmp_path / "w" / "repo"
    shutil.copytree(made.repo, repo)
    REDIRECTED[how](repo)
    seen = started_git(m, monkeypatch)
    assert comparator(m, made, top, **{"--repo": repo}) == 3 and not (top / "run").exists()
    assert seen and not [x for x in seen if str(tmp_path / "w") in x]
    monkeypatch.undo()


def test_a_network_drive_is_refused_before_anything_there_is_examined(
    m, made, tmp_path, monkeypatch
):
    """The drive letter is local by its text, and its type says that it is another machine's."""
    top = made.fresh()
    repo, real, examined = tmp_path / "w" / "repo", os.lstat, []
    shutil.copytree(made.repo, repo)
    monkeypatch.setattr(m.bundle, "remote_drive", lambda anchor: True, raising=False)
    monkeypatch.setattr(os, "lstat", lambda p, **k: (examined.append(str(p)), real(p, **k))[1])
    seen = started_git(m, monkeypatch)
    assert comparator(m, made, top, **{"--repo": repo}) == 3 and not (top / "run").exists()
    assert not [x for x in [*seen, *examined] if str(tmp_path / "w") in x]
    monkeypatch.undo()


def test_an_interrupted_write_leaves_no_results_folder(m, made, monkeypatch):
    real, written = m.run_c1.write, []

    def failing(folder, name, data):
        if len(written) == 2:
            raise OSError("synthetic")
        written.append(name)
        return real(folder, name, data)

    monkeypatch.setattr(m.run_c1, "write", failing)
    top = made.fresh()
    with pytest.raises(OSError, match="synthetic"):
        comparator(m, made, top)
    assert [p.name for p in (top / "run").iterdir()] == ["results.partial"]
    snapshot = m.bundle.load(top, made.commit, made.lock)
    assert m.effective.problems_of(snapshot, m.effective.outputs_of(top / "run"), None)[0]


# ------------------------------------------------------------------------ the records of one run


def recorded(m, world, top, public=True, **changes) -> None:
    """The records that ``execute.py`` would make of what is in ``top / "run"``, at their places."""
    snapshot = m.bundle.load(top, world.commit, world.lock)
    left = m.effective.outputs_of(top / "run")
    judged = {"outputs_sha256": {f"run/{n}": sha(x) for n, x in left.items()}}
    judged["package_problems"] = m.effective.problems_of(snapshot, left, None)[0]
    after = world.records.after(**judged | changes)
    world.put(world.after, after)
    world.log.write_bytes(world.records.logged(after, public))


def ended(m, world, **changes) -> Path:
    """A run made in this process, and its records."""
    top = world.fresh()
    assert comparator(m, world, top) == 0
    recorded(m, world, top, **changes)
    return top


def effective(m, world, top, tmp_path, name="effective.json"):
    code = m.effective.main([*world.ids, "--out", str(tmp_path / name)], top)
    return code, json.loads((tmp_path / name).read_text(encoding="utf-8"))


def build(m, world, top) -> int:
    return m.dossier.main(["build", *world.ids], top)


def no_dossier(m, world, top, state, tmp_path, outcome=None):
    """The state is a stop, and nothing is made of the run."""
    code, record = effective(m, world, top, tmp_path)
    assert (code, record["state"], record["outcome"]) == (4, state, outcome)
    assert record["verdict"] is None and record["stop"]
    assert (
        record["disclosure"] and len(record["limits"]) == 4 and len(record["declared_limits"]) == 5
    )
    assert build(m, world, top) == 4 and not world.dossier.exists()
    return record


def test_a_complete_run(m, made, tmp_path, capsys):
    top = ended(m, made)
    code, record = effective(m, made, top, tmp_path)
    assert (code, record["state"], record["outcome"]) == (0, "complete", "REPRODUCED")
    assert record["problems"] == [] and record["stop"] is None
    assert "due" in record["criterion_4"] and record["verdict"]["completed"] == 4
    assert "REPRODUCED" not in capsys.readouterr().out
    assert m.effective.main([*made.ids, "--out", str(tmp_path / "other.json")], made.main) == 3


def test_a_complete_run_that_is_inconclusive_is_sealed_like_any_other(m, tmp_path, request):
    """Charter, section 5.3: what is complete is the package, whatever its verdict."""
    world = World(cache_test_dir("v0526-world", request))
    oid = blob_id(FILES[LIST])
    (world.repo / ".git/objects" / oid[:2] / oid[2:]).rename(world.root / "object")
    top = ended(m, world)
    code, record = effective(m, world, top, tmp_path)
    assert (code, record["state"], record["outcome"]) == (0, "complete", "INCONCLUSIVE")
    assert build(m, world, top) == 0
    receipt = sealed_and_counted(m, world, top, tmp_path)[1]
    assert receipt["pass"] and receipt["verdict"] == "INCONCLUSIVE" and receipt["coverage"] == "2/4"
    data = json.loads((world.dossier / "data/manifest.json").read_text(encoding="utf-8"))
    assert {x["name"] for x in data["files"]} == {ONE, "SHA256SUMS"}
    assert len(data["expected_files"]) == 3


STALE = {
    "the log of the clone": lambda w: w.log.write_bytes(lines(*w.records.e4())),
    "no log": lambda w: w.log.unlink(),
    "an empty log": lambda w: w.log.write_bytes(b""),
    "a torn log": lambda w: w.log.write_bytes(w.log.read_bytes()[:-1]),
    "only a before-entry": lambda w: w.log.write_bytes(w.records.logged()),
    "no after-record": lambda w: w.after.unlink(),
    "another after-record": lambda w: w.after.write_bytes(w.records.after()),
    "a refused start": lambda w: w.log.write_bytes(lines(refused(**w.own))),
}


@pytest.mark.parametrize("how", STALE)
def test_records_that_contradict_the_run_are_never_a_non_start(m, made, tmp_path, how):
    """G2: the run happened and its outputs are there."""
    top = ended(m, made)
    STALE[how](made)
    record = no_dossier(m, made, top, "unresolved", tmp_path)
    assert record["criterion_4"] == "unverifiable"


@pytest.mark.parametrize("started", [None, False, "true", 1])
def test_a_start_that_is_not_said_or_is_contradicted(m, made, tmp_path, started):
    top = ended(m, made, started=started)
    no_dossier(m, made, top, "unresolved", tmp_path)


@pytest.mark.parametrize(
    "changes",
    [
        {"exit_code": 1},
        {"exit_code": None, "interrupted": "time"},
        {"interrupted": "time"},
        {"package_problems": ["x"]},
        {"package_problems": None},
        {"outputs_sha256": None},
    ],
)
def test_a_run_that_started_and_is_not_complete(m, made, tmp_path, changes):
    """The four outputs may well be there and agree: what the recorder found at the end decides."""
    top = ended(m, made, **changes)
    record = no_dossier(m, made, top, "incomplete", tmp_path, "INCONCLUSIVE")
    assert record["criterion_4"] == "unmet"


def test_a_package_with_something_else_in_it_is_not_complete(m, made, tmp_path):
    top = made.fresh()
    assert comparator(m, made, top) == 0
    (top / "run/results.partial").mkdir()
    (top / "run/results.partial/c1.json").write_bytes(b"{}")
    recorded(m, made, top)
    no_dossier(m, made, top, "incomplete", tmp_path, "INCONCLUSIVE")


def interrupted(m, world, monkeypatch) -> Path:
    """A run that stops right before its last act, the renaming: its four outputs are there, whole,
    under the other name."""

    def failing(*_):
        raise OSError("synthetic")

    top = world.fresh()
    with monkeypatch.context() as patch:
        patch.setattr(m.run_c1.os, "replace", failing)
        with pytest.raises(OSError, match="synthetic"):
            comparator(m, world, top)
    assert sorted(p.name for p in (top / "run/results.partial").iterdir()) == OUTPUTS
    recorded(m, world, top, exit_code=1)
    return top


def invented(path: Path) -> None:
    path.write_bytes(dumps({"files_read": {"invented.csv": "0" * 64}}))


LOST = {
    "kept": lambda partial: None,
    "deleted": lambda partial: (partial / "c1.json").unlink(),
    "changed": lambda partial: (partial / "c1.json").write_bytes(b"{}\n"),
    "provenance substituted": lambda partial: invented(partial / "provenance.json"),
}


@pytest.mark.parametrize("how", LOST)
def test_an_interrupted_run_has_no_dossier(m, made, tmp_path, monkeypatch, how):
    """G3: nothing is made of an incomplete run, so nothing of it can be certified."""
    top = interrupted(m, made, monkeypatch)
    LOST[how](top / "run/results.partial")
    no_dossier(m, made, top, "incomplete", tmp_path, "INCONCLUSIVE")


@pytest.mark.parametrize(
    "spoil",
    [
        lambda top: (top / "run/results/c1.json").unlink(),
        lambda top: flip(top / "run/results/verdicts.json"),
        lambda top: invented(top / "run/results/provenance.json"),
        lambda top: (top / "run/results/extra.json").write_bytes(b"{}"),
        lambda top: (top / "run/results.partial").write_bytes(b""),
        lambda top: (top / "run").rename(top / "away"),
    ],
    ids=["deleted", "changed", "provenance", "extra", "beside", "folder"],
)
def test_outputs_lost_after_a_complete_run(m, made, tmp_path, spoil):
    """Never an incomplete run, and no verdict either: the evidence is gone."""
    top = ended(m, made)
    spoil(top)
    record = no_dossier(m, made, top, "evidence_lost", tmp_path)
    assert record["criterion_4"] == "unverifiable"


@pytest.mark.parametrize(
    "changes",
    [
        {"process_tree_cpu_seconds": None},
        {"process_tree_cpu_seconds": True},
        {"folder_bytes": None},
        {"disk": {"phase_folder_bytes": None}},
        {"disk": None},
        {"not_measured": ["the CPU time: OSError"]},
    ],
)
def test_a_use_that_is_not_known_stops_after_the_seal(m, made, tmp_path, changes, capsys):
    """C-26 with section 5.3: the verdict stands, the dossier is made, and then the work stops."""
    top = ended(m, made, **changes)
    code, record = effective(m, made, top, tmp_path)
    assert (code, record["state"], record["outcome"]) == (4, "complete", "REPRODUCED")
    assert "not known" in record["stop"] and "STOP" in capsys.readouterr().out
    assert build(m, made, top) == 4 and (made.dossier / "verdict.json").is_file()


# -------------------------------------------------------------------------------------- the dossier


def refute(*args):
    return CliRunner().invoke(app, [str(a) for a in args])


def recount(m, world, top, tmp_path, core, name="recount.json"):
    argv = ["recount", *world.ids, "--core", core, "--out", str(tmp_path / name)]
    code = m.dossier.main(argv, top)
    return code, json.loads((tmp_path / name).read_text(encoding="utf-8"))


def sealed_and_counted(m, world, top, tmp_path, name="recount.json"):
    ran = refute("seal", world.dossier)
    assert ran.exit_code == 0, ran.output
    core = json.loads((world.dossier / "SEAL.json").read_text(encoding="utf-8"))["core_sha256"]
    code, receipt = recount(m, world, top, tmp_path, core, name)
    assert (code == 0) is receipt["pass"] is (receipt["problems"] == [])
    assert receipt["core_sha256"] == core and code in (0, 4)
    return core, receipt


def test_dossier_is_built_sealed_counted_again_and_reproduced(m, made, tmp_path, capsys):
    top = ended(m, made)
    dossier = made.dossier
    assert build(m, made, top) == 0
    verdict = json.loads((dossier / "verdict.json").read_text(encoding="utf-8"))
    assert (verdict["verdict"], verdict["status"]) == ("REPRODUCED", "complete")
    assert verdict["coverage"] == "4/4" and verdict["inputs_checked"] == "2 of 2"
    assert [t["status"] for t in verdict["tests"]] == ["PASS"] * 4 and len(verdict["limits"]) == 4
    assert verdict["declared_limits"] == m.verdict.DECLARED
    text = (dossier / "README.md").read_text(encoding="utf-8")
    for said in (made.commit, made.lock, m.verdict.DISCLOSURE, m.verdict.NOT_BLIND, "No plot"):
        assert said in text
    for said in (*m.verdict.LIMITS.values(), *m.verdict.DECLARED):
        assert said in text
    assert str(tmp_path) not in text and "REPRODUCED" not in text
    assert not {p.name for p in dossier.rglob("*")} & {"partial", "stop.json", "results.partial"}
    assert (dossier / "logs/after.json").read_bytes() == made.after.read_bytes()
    assert refute("check-dossier", dossier).exit_code == 0
    receipt = sealed_and_counted(m, made, top, tmp_path)[1]
    assert receipt["pass"] and receipt["verdict"] == "REPRODUCED"
    assert (receipt["coverage"], receipt["inputs_checked"]) == ("4/4", "2 of 2")
    assert build(m, made, top) == 3  # never written over

    again = ["reproduce", *made.ids, "--repo", str(made.repo), "--out", str(tmp_path / "again")]
    assert m.dossier.main(again, top) == 0
    assert refute("check-dossier", tmp_path / "again", "--against", dossier).exit_code == 0
    assert sorted(p.name for p in (tmp_path / "again.run").iterdir()) == ["results"]
    assert m.dossier.main(again, top) == 3
    assert "REPRODUCED" not in capsys.readouterr().out
    code, receipt = recount(m, made, top, tmp_path, "0" * 64, "another-seal.json")
    assert code == 4 and receipt["problems"] == ["the seal is not the one that was pushed"]


def changed_json(name: str, change):
    def spoil(dossier: Path) -> None:
        data = json.loads((dossier / name).read_text(encoding="utf-8"))
        change(data)
        (dossier / name).write_bytes(dumps(data))

    return spoil


def other_after_record(dossier: Path) -> None:
    """It says something else, and the log has its SHA-256 again."""
    changed_json("logs/after.json", put("exit_code", value=1))(dossier)
    entries = (dossier / "logs/run-log.jsonl").read_bytes().splitlines(keepends=True)
    digest = sha((dossier / "logs/after.json").read_bytes())
    entries[-1] = lines({"id": "C1", "kind": "after", "record_sha256": digest})
    (dossier / "logs/run-log.jsonl").write_bytes(b"".join(entries))


SUBSTITUTED = {
    "verdict.json": changed_json("verdict.json", put("verdict", value="NOT_REPRODUCED")),
    "coverage": changed_json("verdict.json", put("coverage", value="3/4")),
    "inputs": changed_json("data/manifest.json", lambda d: d["files"][0].update(sha256="0" * 64)),
    "an input": changed_json(
        "data/manifest.json",
        lambda d: d["files"].append({"name": "invented.csv", "sha256": "0" * 64}),
    ),
    "effective.json": changed_json("effective.json", put("outcome", value="INCONCLUSIVE")),
    "a limit": changed_json("effective.json", lambda d: d["limits"].popitem()),
    "README.md": lambda d: flip(d / "README.md"),
    "a claim file": lambda d: flip(d / "claim/pins.json"),
    "an environment file": lambda d: flip(d / "environment/uv.lock"),
    "a row": changed_json("results/c1.json", put("rows", 0, "value", value=13)),
    "the provenance": lambda d: invented(d / "results/provenance.json"),
    "the log": lambda d: (d / "logs/run-log.jsonl").write_bytes(E4S),
    "the after-record": other_after_record,
    "a file added": lambda d: (d / "notes.txt").write_bytes(b"x"),
    "a file removed": lambda d: (d / "environment/pyproject.toml").unlink(),
    "an output removed": lambda d: (d / "results/integrity.json").unlink(),
}


@pytest.mark.parametrize("what", SUBSTITUTED)
def test_the_recount_refuses_a_dossier_that_contradicts_itself(m, made, tmp_path, what):
    """The manifest and the seal are made anew after the change, and the seal is the one that was
    pushed: ``refute check-dossier`` finds nothing, and only the recount can."""
    from refute.core.dossier import write_manifest

    top = ended(m, made)
    assert build(m, made, top) == 0
    SUBSTITUTED[what](made.dossier)
    write_manifest(made.dossier)
    receipt = sealed_and_counted(m, made, top, tmp_path)[1]
    assert refute("check-dossier", made.dossier).exit_code == 0
    assert not receipt["pass"] and receipt["problems"]


@pytest.mark.parametrize("what", ["changed", "added", "removed", "no seal", "no dossier"])
def test_the_recount_refuses_a_dossier_changed_after_its_seal(m, made, tmp_path, what):
    top = ended(m, made)
    assert build(m, made, top) == 0
    core, receipt = sealed_and_counted(m, made, top, tmp_path)
    assert receipt["pass"]
    place = made.dossier
    {
        "changed": lambda: flip(place / "results/c1.json"),
        "added": lambda: (place / "more.txt").write_bytes(b""),
        "removed": lambda: (place / "README.md").unlink(),
        "no seal": lambda: (place / "SEAL.json").unlink(),
        "no dossier": lambda: shutil.rmtree(place),
    }[what]()
    code, receipt = recount(m, made, top, tmp_path, core, "later.json")
    assert code == 4 and receipt["problems"] and not receipt["pass"]


def test_dossier_holds_the_bytes_that_were_verified(m, made, monkeypatch):
    """The outputs change right after they are read for the verdict: the dossier has what was read,
    and its rows and its inputs are those of that reading."""
    top = ended(m, made)
    real, results = m.bundle.on_disk, top / "run" / "results"
    kept = {n: (results / n).read_bytes() for n in ("c1.json", "provenance.json")}

    def swapping(folder):
        found = real(folder)
        if folder == top / "run":
            changed = json.loads(kept["c1.json"])
            changed["rows"][0] |= {"value": 13, "status": "fail"}
            (results / "c1.json").write_bytes(dumps(changed))
            invented(results / "provenance.json")
        return found

    monkeypatch.setattr(m.bundle, "on_disk", swapping)
    assert build(m, made, top) == 0
    for name, data in kept.items():
        assert (results / name).read_bytes() != data
        assert (made.dossier / "results" / name).read_bytes() == data
    verdict = json.loads((made.dossier / "verdict.json").read_text(encoding="utf-8"))
    assert verdict["tests"][0] == {"name": "R1", "status": "PASS"}
    assert verdict["key_values"]["R1"] == 12 and verdict["verdict"] == "REPRODUCED"
    data = json.loads((made.dossier / "data/manifest.json").read_text(encoding="utf-8"))
    assert {x["name"] for x in data["files"]} == {ONE, LIST, "SHA256SUMS"}


def test_a_reproduction_that_is_not_complete_writes_no_dossier(m, made, tmp_path, monkeypatch):
    """N9: the comparator does run, in a folder of its own, before that is known."""
    top, real = made.fresh(), m.run_c1.write
    argv = ["reproduce", *made.ids, "--repo", str(made.repo), "--out", str(tmp_path / "again")]

    def stray(folder, name, data):
        (folder / "stray").write_bytes(b"")
        return real(folder, name, data)

    monkeypatch.setattr(m.run_c1, "write", stray)
    assert m.dossier.main(argv, top) == 4
    assert not (tmp_path / "again").exists() and (tmp_path / "again.run/results").is_dir()


def test_a_reproduction_without_an_input_is_complete_and_inconclusive(m, made, tmp_path):
    """It lists only what it verified, and it is not the same as a run that had every input."""
    top, oid = made.fresh(), blob_id(FILES[ONE])
    repo = tmp_path / "repo"
    shutil.copytree(made.repo, repo)
    (repo / ".git/objects" / oid[:2] / oid[2:]).rename(tmp_path / "object")
    for place, out in ((repo, "one"), (made.repo, "two")):
        argv = ["reproduce", *made.ids, "--repo", str(place), "--out", str(tmp_path / out)]
        assert m.dossier.main(argv, top) == 0
    data = json.loads((tmp_path / "one/data/manifest.json").read_text(encoding="utf-8"))
    assert {x["name"] for x in data["files"]} == {LIST, "SHA256SUMS"}
    verdict = json.loads((tmp_path / "one/verdict.json").read_text(encoding="utf-8"))
    assert verdict["verdict"] == "INCONCLUSIVE"
    ran = refute("check-dossier", tmp_path / "one", "--against", tmp_path / "two")
    assert ran.exit_code != 0


def test_a_dossier_of_other_values_is_not_the_same(m, made, tmp_path):
    from refute.core.dossier import compare_dossiers

    argv = ["reproduce", *made.ids, "--repo", str(made.repo), "--out", str(tmp_path / "one")]
    assert m.dossier.main(argv, made.fresh()) == 0
    shutil.copytree(tmp_path / "one", tmp_path / "two")
    path = tmp_path / "two" / "verdict.json"
    path.write_bytes(path.read_bytes().replace(b"0.9961", b"0.9962"))
    found = compare_dossiers(tmp_path / "one", tmp_path / "two")
    assert len(found) == 1 and found[0].startswith("R2: 0.9961")


def test_nothing_reaches_what_was_left_out(m, made, tmp_path, capsys):
    """Charter, sections 5 and 5.6: no option names the log, a record, the outputs or an approval
    for an incomplete run, and the recorder knows E4 and C1 alone."""
    top, out = ended(m, made), str(tmp_path / "out")
    lock = ["lock", "--commit", made.commit, "--frozen", made.frozen, "--e4", "no"]
    for name in ("--main", "--log", "--after", "--results", "--stop-approval", "--partial"):
        more = [name, str(made.main)]
        assert m.effective.main([*made.ids, "--out", out, *more], top) == 2
        assert m.dossier.main(["build", *made.ids, *more], top) == 2
        assert m.dossier.main(["recount", *made.ids, "--core", "x", "--out", out, *more], top) == 2
        assert m.check_bundle.main(["evidence", "--out", out, *more], top) == 2
        assert m.check_bundle.main([*lock, "--out", out, *more], top) == 2
        assert m.execute.main(["C1", "--approval", APPROVAL, *made.ids, *more]) == 2
    for which in ("E1b", "E2b", "E3b", "E1", "C2"):
        assert m.execute.main([which, "--approval", APPROVAL, *made.ids]) == 2
    assert m.execute.main(["C1", "--approval", "yes", *made.ids]) == 2
    assert list(m.execute.EXECUTIONS) == ["E4", "C1"] and not hasattr(m.record, "EXECUTIONS")
    assert not Path(out).exists() and not made.dossier.exists()
    assert "usage" in capsys.readouterr().out
    there = {p.relative_to(BUNDLE).as_posix() for p in BUNDLE.rglob("*")}
    assert not [x for x in there if x.startswith(("audit", "revalidation"))]


# --------------------------------------------------------------- the evidence that is used again


def problems_with(m, world, top=None, name="evidence.json", change=None) -> list[str]:
    """What the check says with another evidence list, or another file, in the bundle."""
    files = m.bundle.on_disk(world.main / FOLDER)
    if change:
        data = json.loads(files[name])
        change(data)
        files[name] = dumps(data)
    return m.check_bundle.evidence_problems(files, top or world.main, world.main)


def test_the_evidence_of_the_world_holds(m, made, tmp_path):
    top = made.fresh()
    out = tmp_path / "evidence.json"
    assert m.check_bundle.main(["evidence", "--out", str(out)], made.main) == 0
    receipt = json.loads(out.read_text(encoding="utf-8"))
    assert receipt["checked"] == {"records": 4, "tools": 5, "private": 1}
    assert receipt["pass"] and sorted(receipt["carried"]) == sorted(m.check_bundle.CARRIED)
    assert m.check_bundle.main(["evidence", "--out", str(tmp_path / "clone.json")], top) == 0
    assert problems_with(m, made) == []


LOG_25 = "docs/validation/v0.5.25/run-log.jsonl"


@pytest.mark.parametrize(
    "change",
    [
        lambda d: d["records"].pop(E2B),  # absent
        lambda d: d["records"].pop(LOG_25),
        lambda d: d["records"].pop("docs/validation/v0.5.25/rerun-v0525-body.md"),
        lambda d: d["records"].pop(f"{OLD}/evidence.json"),
        lambda d: d["records"].update({"uv.lock": d["records"][E2B]}),  # extra
        lambda d: d["records"][E2B].update(sha256="0" * 64),  # changed
        lambda d: d["records"][E2B].update(commit="0" * 40),
        lambda d: d["tools"].pop(f"{OLD}/audit/audit_checks.py"),
        lambda d: d["tools"].update({f"{OLD}/more.py": d["tools"][f"{OLD}/inputs.py"]}),
        lambda d: d["tools"][f"{OLD}/inputs.py"].update(sha256="0" * 64),
        lambda d: d["tools"][f"{OLD}/inputs.py"].update(commit=d["baseline"]["commit"]),
        lambda d: d["private"].clear(),
        lambda d: d["private"].update({PRIVATE: "0" * 64}),
        lambda d: d["private"].update({"more": "0" * 64}),
        lambda d: d["outputs_schema"].pop("c1.json"),
        lambda d: d["baseline"].update(commit="0" * 40),
        lambda d: d.pop("tools"),
        lambda d: d.update(records=[]),
    ],
)
def test_an_evidence_list_that_is_not_the_whole_one(m, made, change):
    assert problems_with(m, made, change=change)


@pytest.mark.parametrize("name", ["pins.json", "expected_inputs.json"])
def test_a_carried_file_that_is_another_one(m, made, name):
    found = problems_with(m, made, name=name, change=lambda d: d.update(more=1))
    assert f"not the file of v0.5.25: {name}" in found


@pytest.mark.parametrize("name", [E2B, LOG_25, f"{OLD}/evidence.json"])
@pytest.mark.parametrize("spoil", [flip, lambda p: p.unlink()])
def test_a_record_lost_or_changed_in_the_checkout(m, made, name, spoil):
    top = made.fresh()
    spoil(top / name)
    assert problems_with(m, made, top) == [f"not the one of the evidence list: {name}"]


@pytest.mark.parametrize("spoil", [flip, lambda p: p.unlink()])
def test_the_lock_check_and_e4_refuse_evidence_that_does_not_hold(m, made, tmp_path, spoil):
    """The same check has three entry points: its own, the lock's and E4's admission."""
    top, private = made.fresh(), made.main / PRIVATE
    kept = private.read_bytes()
    wrong = f"not the one of the evidence list: {PRIVATE}"
    try:
        spoil(private)
        code, receipt = checked(m, made, tmp_path, "lock")
        assert code == 1 and wrong in receipt["problems"]
        assert m.check_bundle.main(["evidence", "--out", str(tmp_path / "own")], top) == 1
        assert wrong in admitted(m, made, "E4", [])
    finally:
        private.write_bytes(kept)


# ------------------------------------------------------------------- the check before each start


def checked(m, world, tmp_path, name, e4="no", commit=None, frozen=None, top=None):
    top, out = top or world.clone(), tmp_path / f"{name}.json"
    argv = ["lock", "--commit", commit or world.commit, "--frozen", frozen or world.frozen]
    code = m.check_bundle.main([*argv, "--e4", e4, "--out", str(out)], top)
    receipt = json.loads(out.read_text(encoding="utf-8"))
    assert receipt["pass"] is (code == 0) is (receipt["problems"] == [])
    return code, receipt


def admitted(m, world, which, past, commit=None, lock=None) -> str | None:
    top = world.main / ".cache/v0526/clone"
    ids = (commit or world.commit, lock or world.lock)
    return m.check_bundle.admission(which, top, *ids, past)["reason"]


def test_check_of_a_good_lock_and_of_a_missing_e4(m, made, tmp_path):
    made.fresh()
    code, receipt = checked(m, made, tmp_path, "good")
    assert code == 0, receipt
    assert receipt["lock_sha256"] == made.lock and receipt["refute_verify"] == "PASS"
    assert receipt["files_equal_to_the_lock"] == len(m.gen_claim.ROLES)
    results = [f["result"] for files in receipt["root_files"].values() for f in files.values()]
    assert results == ["SAME"] * 4
    code, receipt = checked(m, made, tmp_path, "no-e4", e4="yes")
    assert code == 1 and len(receipt["problems"]) == 1
    assert "E4 has not completed" in receipt["problems"][0]
    made.ready()
    assert checked(m, made, tmp_path, "e4", e4="yes")[0] == 0
    code, receipt = checked(m, made, tmp_path, "e4-again")
    assert code == 1 and "in the log already" in receipt["problems"][0]
    assert made.entries() == made.records.e4()  # the check writes no entry


def test_check_refuses_a_lock_of_other_code(m, tmp_path, request):
    """The lock was made with the code of another checkout, the one whose ``refute`` runs here: the
    code of K is not the one it records."""
    world = World(cache_test_dir("v0526-world", request), lock_code_of=ROOT)
    code, receipt = checked(m, world, tmp_path, "code")
    assert code == 1 and "the code of the clone is not the one in the lock" in receipt["problems"]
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
    made.fresh()
    code, receipt = checked(m, made, tmp_path, "running")
    assert code == 1 and receipt["problems"] == [
        "uv.lock of the running refute: TAMPERED",
        "the code of the running refute is not the one in the lock",
    ]


def unreadable(top: Path, monkeypatch) -> None:
    from refute.core import codehash

    real = codehash._is_kind

    def blind(path, kind):
        if path == top / "src":
            raise PermissionError(13, "synthetic")
        return real(path, kind)

    monkeypatch.setattr(codehash, "_is_kind", blind)


def malformed(top: Path, monkeypatch) -> None:
    shutil.rmtree(top / "src")
    (top / "src").write_bytes(b"not a folder")


SOURCES = {
    "whole": lambda top, monkeypatch: None,
    "absent": lambda top, monkeypatch: shutil.rmtree(top / "src"),
    "malformed": malformed,
    "unreadable": unreadable,
}


@pytest.mark.parametrize("source", SOURCES)
@pytest.mark.parametrize("name", ["pyproject.toml", "uv.lock"])
@pytest.mark.parametrize("how", ["changed", "line ends", "absent", "not a file"])
def test_a_root_file_is_compared_whatever_happens_to_src(
    m, made, tmp_path, monkeypatch, source, name, how
):
    """R12: the change is on record, with both digests, and an ``src/`` that cannot be read always
    stops."""
    top = made.fresh()
    want = sha((top / name).read_bytes())
    if how == "changed":
        (top / name).write_bytes((top / name).read_bytes() + b"# more\n")
    elif how == "line ends":  # the lock's own code hash does not see this one
        crlf(top / name)
    else:
        (top / name).unlink()
        if how == "not a file":
            (top / name).mkdir()
    SOURCES[source](top, monkeypatch)
    code, receipt = checked(m, made, tmp_path, "root", top=top)
    files = receipt["root_files"]["the clone"]
    result = "UNREADABLE" if how == "not a file" else "TAMPERED"
    assert code == 1 and files[name]["result"] == result
    assert files[name]["frozen_sha256"] == want != files[name]["found_sha256"]
    assert f"{name} of the clone: {result}" in receipt["problems"]
    assert [e["result"] for n, e in files.items() if n != name] == ["SAME"]
    stopped = [p for p in receipt["problems"] if "the code of the clone cannot be read" in p]
    assert bool(stopped) is (source != "whole")


@pytest.mark.parametrize("source", ["absent", "malformed", "unreadable"])
def test_a_source_that_cannot_be_read_stops_by_itself(m, made, tmp_path, monkeypatch, source):
    top = made.fresh()
    SOURCES[source](top, monkeypatch)
    code, receipt = checked(m, made, tmp_path, "src", top=top)
    assert code == 1
    assert any("the code of the clone cannot be read" in p for p in receipt["problems"])
    results = {e["result"] for e in receipt["root_files"]["the clone"].values()}
    assert results == {"SAME"}


SAME_MEANING = {
    "an anchor": lambda t: t.replace("kind: replicate", "kind: &k replicate"),
    "a merge": lambda t: t.replace("test_plan:\n", "test_plan:\n  <<: {runner: local}\n"),
    "a comment": lambda t: t + "# more\n",
    "quotes": lambda t: t.replace("kind: replicate", "kind: 'replicate'"),
}


@pytest.mark.parametrize("how", SAME_MEANING)
def test_the_claim_changed_after_the_lock_with_the_same_hash(m, made, tmp_path, how):
    """R11: the lock's claim hash is of the meaning, which stays; the raw bytes do not."""
    top = made.fresh()
    path = top / FOLDER / "claim.yaml"
    locked = load_claim(path).sha256()
    text = SAME_MEANING[how](path.read_text(encoding="utf-8"))
    assert text.encode() != path.read_bytes()
    path.write_bytes(text.encode())
    assert load_claim(path).sha256() == locked
    code, receipt = checked(m, made, tmp_path, "disk", top=top)
    assert code == 1 and any("disk:claim.yaml" in p for p in receipt["problems"])
    with pytest.raises(m.bundle.BundleError, match=re.escape("disk:claim.yaml")):
        m.bundle.load(top, made.commit, made.lock)
    run_git(top, "add", "-A")
    run_git(top, "commit", "-q", "--amend", "-m", "x")
    with pytest.raises(m.bundle.BundleError, match="attachments"):
        m.bundle.load(top, run_git(top, "rev-parse", "HEAD"), made.lock)


@pytest.mark.parametrize(
    "change, what",
    [
        (SAME_MEANING["an anchor"], "an anchor or an alias"),
        (SAME_MEANING["a merge"], "a merge"),
        (lambda t: t + "more: *k\n", "an anchor or an alias"),
        (lambda t: t + "kind: replicate\n", "a repeated key"),
        (lambda t: t.replace("runner: local", "runner: local\n  runner: local"), "a repeated key"),
        (lambda t: t + "kınd: replicate\n", "a key that is not plain ASCII text"),
        (lambda t: t + "? [a, b]\n: 1\n", "a key that is not plain ASCII text"),
        (lambda t: t + "a: [\n", "not readable"),
        (SAME_MEANING["a comment"], None),
        (lambda t: t.replace("units: 54", "units: 53"), None),
    ],
)
def test_a_claim_that_is_not_the_generated_one_is_refused_before_the_lock(m, change, what):
    """R11 and N4. The check is of the file alone, so it needs no lock."""
    files = m.bundle.on_disk(BUNDLE)
    files = {name: data for name, data in files.items() if "__pycache__" not in name}
    assert m.gen_claim.claim_problems(files) == []
    text = files["claim.yaml"].decode("ascii")
    files["claim.yaml"] = change(text).encode("utf-8")
    assert files["claim.yaml"] != text.encode()
    found = m.gen_claim.claim_problems(files)
    assert "claim.yaml is not the one that gen_claim.py writes" in found
    assert what is None or any(what in problem for problem in found)


def test_check_refuses_another_frozen_commit_and_a_commit_not_pushed(m, made, tmp_path):
    made.fresh()
    code, receipt = checked(m, made, tmp_path, "frozen", frozen=made.commit)
    assert code == 1 and "K does not have V as its one parent" in receipt["problems"]
    run_git(made.main, "update-ref", "refs/remotes/origin/main", made.frozen)
    try:
        code, receipt = checked(m, made, tmp_path, "pushed")
    finally:
        run_git(made.main, "update-ref", "refs/remotes/origin/main", made.commit)
    assert code == 1 and "not on origin/main" in receipt["problems"][0]


def test_check_refuses_a_lock_commit_that_changes_more(m, tmp_path, request):
    world = World(cache_test_dir("v0526-world", request))
    run_git(world.main, "reset", "-q", "--soft", world.frozen)
    world.put("docs/record.md", b"a record\n")
    world.commit = commit_all(world.main)
    code, receipt = checked(m, world, tmp_path, "more")
    assert code == 1 and any("something else" in p for p in receipt["problems"])


FAULTS = {
    "no last line end": lambda data: data[:-1],
    "a repeated key": lambda data: data.replace(
        b'"exit_code": 0', b'"exit_code": 1, "exit_code": 0'
    ),
    "a blank line": lambda data: data + b"\n",
    "a kind that is a list": lambda data: data + b'{"id": "x", "kind": []}\n',
}


@pytest.mark.parametrize("fault", FAULTS)
def test_check_refuses_a_log_that_the_verifier_would_not_read(m, made, tmp_path, fault):
    made.ready()
    made.log.write_bytes(FAULTS[fault](made.log.read_bytes()))
    code, receipt = checked(m, made, tmp_path, "log", e4="yes")
    assert code == 1 and [p[:11] for p in receipt["problems"]] == ["the run log"]


def test_the_log_decides_what_may_start(m, made):
    """The admission of section 5.2, over logs that are whole. Nothing starts here."""
    made.fresh()
    own, e4 = made.own, made.records.e4
    good = e4()
    other = [entry | {"lock_sha256": "c" * 64} for entry in good]
    assert admitted(m, made, "E4", []) is None and admitted(m, made, "C1", good) is None
    note = {"id": "C1", "kind": "note"}
    assert admitted(m, made, "C1", [note, *good]) is None
    for past in (good, good[:1], [refused(id="E4", **own)]):
        assert "in the log already" in admitted(m, made, "E4", past)
    for entry in (refused(**own), {"id": "C1", "kind": "before"}):
        assert "in the log already" in admitted(m, made, "C1", [*good, entry])
    for past, reason in (
        ([], "E4 has not completed"),
        (good[:1], "that is a stop"),
        (e4(interrupted="time"), "that is a stop"),
        (e4(process_tree_cpu_seconds=None), "that is a stop"),
        (e4(process_tree_cpu_seconds=1700.0), "CPU-h"),
        (e4(exit_code=1), "E4 has not completed"),
        (e4(equals_locked=False), "did not give the locked inputs"),
        (e4(equals_locked=None), "did not give the locked inputs"),
        (other, "under another lock"),
        ([entry | {"commit": "c" * 40} for entry in good], "under another lock"),
        ([good[0] | {"lock_sha256": "c" * 64}, good[1]], "under another lock"),
    ):
        assert reason in admitted(m, made, "C1", past), reason
    assert "cannot be checked" in admitted(m, made, "E4", [], lock="0" * 64)
    assert "not at the lock commit" in admitted(m, made, "E4", [], commit=made.frozen)


@pytest.mark.parametrize("which", ["E4", "C1"])
@pytest.mark.parametrize("name", ["run/", "tmp/", f"{FOLDER}/inputs.json", "more.txt"])
def test_nothing_starts_in_a_clone_that_is_not_clean(m, made, which, name):
    """An empty folder too, which ``git status`` does not show: the comparator would not start, and
    its folder would say that it had."""
    top, past = made.ready(), made.records.e4() if which == "C1" else []
    (top / name).mkdir() if name.endswith("/") else (top / name).write_bytes(b"")
    assert re.search("there already|not clean", admitted(m, made, which, past))


def test_the_run_does_not_start_beside_an_after_record(m, made):
    made.ready()
    made.put(made.after, b"{}")
    assert "after-record" in admitted(m, made, "C1", made.entries())


def test_every_entry_point_runs_as_a_program_from_the_clone(m, made, tmp_path):
    """As the charter names them: ``python -I -B <file>``, with nothing given by the tests."""
    top = made.fresh()

    def program(name, *args):
        argv = [sys.executable, "-I", "-B", f"{FOLDER}/{name}", *map(str, args)]
        return subprocess.run(argv, cwd=top, capture_output=True, text=True)

    def passed(*args, code=0):
        ran = program(*args)
        assert ran.returncode == code, ran.stdout + ran.stderr
        return ran.stdout.strip()

    lock = ["lock", "--commit", made.commit, "--frozen", made.frozen, "--e4", "no"]
    passed("check_bundle.py", "evidence", "--out", tmp_path / "evidence.json")
    passed("check_bundle.py", *lock, "--out", tmp_path / "receipt.json")
    receipt = json.loads((tmp_path / "receipt.json").read_text(encoding="utf-8"))
    assert receipt["pass"] is True and receipt["lock_sha256"] == made.lock
    said = passed("compare/run_c1.py", *made.ids, "--repo", made.repo, "--out", "run")
    assert said == SAID
    recorded(m, made, top)
    passed("compare/effective.py", *made.ids, "--out", tmp_path / "effective.json")
    passed("dossier.py", "build", *made.ids)
    assert refute("seal", made.dossier).exit_code == 0
    core = json.loads((made.dossier / "SEAL.json").read_text(encoding="utf-8"))["core_sha256"]
    passed("dossier.py", "recount", *made.ids, "--core", core, "--out", tmp_path / "recount.json")
    again = ["reproduce", *made.ids, "--repo", made.repo, "--out", tmp_path / "two"]
    passed("dossier.py", *again)
    assert refute("check-dossier", tmp_path / "two", "--against", made.dossier).exit_code == 0
    record = json.loads((tmp_path / "effective.json").read_text(encoding="utf-8"))
    assert (record["state"], record["outcome"]) == ("complete", "REPRODUCED")
    passed("execute.py", code=2)
    passed("gen_claim.py")
    assert run_git(top, "status", "--porcelain", "--ignored") == "?? run/"


# --------------------------------------------------------------------- the recorder after the lock

windows = pytest.mark.skipif(os.name != "nt", reason="the recorder measures with a job object")
CALL = """
import ctypes, sys
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
import execute, record
from pathlib import Path
k, own, other = ctypes.WinDLL("kernel32"), ctypes.c_size_t(), ctypes.c_size_t()
k.GetCurrentProcess.restype = ctypes.c_void_p
me = ctypes.c_void_p(k.GetCurrentProcess())
k.GetProcessAffinityMask(me, ctypes.byref(own), ctypes.byref(other))
record.MASK = own.value
exec(sys.argv[5])
sys.exit(execute.run(sys.argv[2], "12345", sys.argv[3], sys.argv[4]))
"""


def execute(world, which, patch="", lock=None):
    """The recorder, in the clone as it is."""
    top = world.main / ".cache/v0526/clone"
    args = [str(top / FOLDER), which, world.commit, lock or world.lock, patch]
    return subprocess.run(
        [sys.executable, "-I", "-B", "-c", CALL, *args], capture_output=True, text=True
    )


def outcome(m, world):
    top = world.main / ".cache/v0526/clone"
    snapshot = m.bundle.load(top, world.commit, world.lock)
    return m.effective.effective(snapshot, *m.effective.evidence(top))


WORDS = ("REPRODUCED", "REPRODUCIBLE", "INCONCLUSIVE", "FRAGILE", "verdict", "pin_failures", "fail")


@windows
def test_e4_then_the_run_and_nothing_of_the_result_in_public(m, tmp_path, request):
    """Two worlds that differ only in one number of the author's: one is reproduced and the other is
    not, and what is printed and logged in public does not tell which is which."""
    public, outcomes = [], []
    for k, files in enumerate((FILES, FILES | {ONE: b'{"n": 13, "frac": 0.9961}'})):
        world = World(cache_test_dir("v0526-world", request), files)
        top = world.fresh()
        code, receipt = checked(m, world, tmp_path, f"first-{k}")
        assert code == 0 and receipt["lock_sha256"] == world.lock, receipt
        ran = execute(world, "E4")
        assert ran.returncode == 0, ran.stdout + ran.stderr
        before, after = world.entries()
        assert after["equals_locked"] is True and after["exit_code"] == 0
        assert before["approval"] == APPROVAL and before["lock_sha256"] == world.lock
        assert (top / FOLDER / "inputs.json").read_bytes() == (
            top / FOLDER / "expected_inputs.json"
        ).read_bytes()
        world.clone()
        code, receipt = checked(m, world, tmp_path, f"second-{k}", e4="yes")
        assert code == 0, receipt

        ran = execute(world, "C1")
        assert len(world.entries()) == 4, ran.stdout + ran.stderr
        before, after = world.entries()[-2:]
        assert sorted(after) == ["id", "kind", "record_sha256"]
        assert before["manifest_expressions_evaluated"] is True
        assert before["author_code_executed"] is False
        fixed = before["inputs_expected_sha256"]
        assert {x.rpartition(" ")[2] for x in fixed} == {ONE, LIST, "SHA256SUMS"}
        assert before["admission"]["cpu_seconds_used"] > 0 and before["disk"]["sum_bytes"] > 0
        assert before["bundle_sha256"] == m.bundle.load(top, *world.own.values()).digests()
        record = json.loads(world.after.read_text(encoding="utf-8"))
        assert record["started"] is True and record["process_tree_cpu_seconds"] > 0
        assert record["not_measured"] == [] == record["package_problems"]
        assert len(record["nonce"]) == 64 and record["over_a_declared_limit"] == []
        found = outcome(m, world)
        assert found["state"] == "complete" and found["stop"] is None, found
        outcomes.append(found["outcome"])
        # the names of the bundle's files, one of them ``verdict.py``, are public before the run
        told = {k: x for k, x in before.items() if k != "bundle_sha256"}
        shown = ran.stdout + ran.stderr + json.dumps([told, after])
        for mark in (*WORDS, found["outcome"], "0.9961", record["nonce"]):
            assert mark not in shown, mark
        digests = [x for x in record["outputs_sha256"].values() if x in shown]
        assert digests == [] and after["record_sha256"] == sha(world.after.read_bytes())
        size = len(json.dumps(after))
        public.append((ran.returncode, ran.stdout, ran.stderr, size, sorted(before)))
        assert build(m, world, top) == 0
        assert sealed_and_counted(m, world, top, tmp_path, f"recount-{k}.json")[1]["pass"]
        status = run_git(world.main, "status", "--porcelain")
        assert status == "M docs/validation/v0.5.26/run-log.jsonl"
    assert outcomes == ["REPRODUCED", "NOT_REPRODUCED"]
    assert public[0] == public[1] and public[0][0] == 0


@windows
@pytest.mark.parametrize("which", ["E4", "C1"])
def test_each_execution_starts_once_and_a_refusal_is_an_attempt(m, made, which):
    """Charter, section 5.2: a refused call is in the log, and no later one starts anything."""
    made.fresh() if which == "C1" else made.ready()  # no E4 yet, or one already
    earlier = made.entries()
    ran = execute(made, which)
    assert ran.returncode == 3 and "refused" in ran.stdout
    made.ready() if which == "C1" else made.fresh()
    made.log.write_bytes(made.log.read_bytes() + lines(refused(id=which, **made.own)))
    before = made.entries()
    ran = execute(made, which)
    assert ran.returncode == 3 and "in the log already" in ran.stdout
    entry = made.entries()[-1]
    assert made.entries()[:-1] == before and len(earlier) in (0, 2)
    assert (entry["kind"], entry["id"], entry["approval"]) == ("refused", which, APPROVAL)
    assert entry["commit"] == made.commit and entry["lock_sha256"] == made.lock
    assert not made.after.parent.exists() and not (made.clone() / "run").exists()


@windows
def test_a_refused_run_is_known_not_to_have_run(m, made, tmp_path):
    top = made.fresh()
    assert execute(made, "C1").returncode == 3
    record = no_dossier(m, made, top, "not_run", tmp_path)
    assert record["criterion_4"] == "not run"


@windows
def test_a_second_call_after_the_run_changes_nothing_of_it(m, made):
    made.ready()
    assert execute(made, "C1").returncode == 0
    kept = made.after.read_bytes()
    assert execute(made, "C1").returncode == 3
    assert made.after.read_bytes() == kept and made.entries()[-1]["kind"] == "refused"
    found = outcome(m, made)
    assert (found["state"], found["outcome"]) == ("complete", "REPRODUCED")


AS = "record.STAND_IN = {!r}; execute.EXECUTIONS['C1'][0][:0] = ['-c', record.STAND_IN]"
BEGUN = "import os, time; os.mkdir('run'); print('compare: started', flush=True); "
BLIND = """
real = execute.os.lstat
def blind(path, **other):
    status = real(path, **other)  # before the start, the folder is not there
    if Path(path) == Path(sys.argv[1]).parents[1] / "run":
        raise PermissionError(13, "synthetic")
    return status
execute.os.lstat = blind
"""
NO_RENAME = """
import sys
sys.dont_write_bytecode = True
sys.path[:0] = ["calibration/v0.5.26/compare", "calibration/v0.5.26"]
import run_c1
def failing(*_):
    raise OSError("synthetic")
run_c1.os.replace = failing
sys.exit(run_c1.main(sys.argv[2:]))
"""
CONTRADICTED = """
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path[:0] = ["calibration/v0.5.26/compare", "calibration/v0.5.26"]
import run_c1
code = run_c1.main(sys.argv[2:])
Path("run/results/integrity.json").write_text("{}")
sys.exit(code)
"""


@windows
@pytest.mark.parametrize(
    "patch, state",
    [
        # the comparator refuses its arguments' bundle: it says so and leaves nothing
        ("execute.EXECUTIONS['C1'][0][4] = '0' * 64", "not_run"),
        # a process that began is not a comparator that started
        ("execute.EXECUTIONS['C1'][0][0] = 'absent.py'", "not_run"),
        (AS.format("import time; time.sleep(60)") + "; record.SECONDS = 1", "not_run"),
        ("sys.executable = 'absent.exe'", "not_run"),
        (AS.format("import absent_module"), "not_run"),
        # it was announced and not said to be done: nobody knows
        (AS.format("print('compare: starting', flush=True); raise SystemExit(1)"), "unresolved"),
        # it ended well and left nothing: the two do not agree
        (AS.format("raise SystemExit(0)"), "unresolved"),
        # a folder that nobody said was made does not show who made it
        (AS.format("import os; os.mkdir('run'); raise SystemExit(3)"), "unresolved"),
        (AS.format("import os; os.mkdir('run'); raise SystemExit(0)"), "unresolved"),
        # it said that it started, whatever happens afterwards
        (AS.format(BEGUN + "raise SystemExit(3)"), "incomplete"),
        (AS.format(BEGUN + "time.sleep(60)") + "; record.SECONDS = 10", "incomplete"),
        # the four outputs, whole, and the last act was not done
        (AS.format(NO_RENAME), "incomplete"),
        # the four outputs, finalized, and they do not agree: the recorder says so at the end, and
        # it is not evidence lost later
        (AS.format(CONTRADICTED), "incomplete"),
        # it said that it started, and its folder cannot be examined
        (BLIND, "incomplete"),
        ("execute.secrets.token_hex = None", "unresolved"),  # the recorder itself stops
    ],
    ids=[
        "another_lock",
        "no_script",
        "no_time",
        "no_interpreter",
        "import_error",
        "announced_only",
        "ends_well_before_the_folder",
        "a_silent_folder_and_code_3",
        "a_silent_folder_and_code_0",
        "ends_after_the_start",
        "time_after_the_start",
        "interrupted_rename",
        "outputs_that_do_not_agree",
        "folder_not_examinable",
        "recorder_stops",
    ],
)
def test_starts_of_the_run_that_fail(m, made, patch, state):
    top = made.ready()
    ran = execute(made, "C1", patch)
    assert ran.returncode == (1 if "token_hex" in patch else 0), ran.stderr
    found = outcome(m, made)
    assert found["state"] == state and found["stop"], found
    assert found["outcome"] == ("INCONCLUSIVE" if state == "incomplete" else None)
    assert build(m, made, top) == 4 and not made.dossier.exists()
    assert execute(made, "C1").returncode == 3


@windows
def test_an_input_that_is_gone_is_found_by_the_run_itself(m, tmp_path, request):
    """No one reads the inputs before the comparator does, so the run starts; its package is
    complete, and inconclusive."""
    world = World(cache_test_dir("v0526-world", request))
    world.ready()
    oid = blob_id(FILES[LIST])
    path = world.repo / ".git" / "objects" / oid[:2] / oid[2:]
    path.rename(path.with_name("moved"))
    execute(world, "C1")
    record = outcome(m, world)
    assert (record["state"], record["outcome"]) == ("complete", "INCONCLUSIVE")


COUNTING = """
import sys
sys.dont_write_bytecode = True
sys.path[:0] = ["calibration/v0.5.26/compare", "calibration/v0.5.26"]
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
def test_each_input_is_read_once_in_the_whole_execution(m, made, tmp_path):
    """The recorder's own readings and the comparator's are counted together."""
    out = str(tmp_path / "read.txt")
    made.ready()
    ran = execute(made, "C1", WATCHED.format(out=out, child=COUNTING.format(out=out)))
    assert ran.returncode == 0 and outcome(m, made)["outcome"] == "REPRODUCED", ran.stderr
    there = {name: blob_id(data) for name, data in author().items()}
    read = [x.rpartition(":")[2] for x in Path(out).read_text(encoding="utf-8").split()]
    of_inputs = sorted(there.get(x, x) for x in read if x in there or x in there.values())
    assert of_inputs == sorted(there[name] for name in (ONE, LIST, "SHA256SUMS"))


def not_started(world, which, patch="") -> str:
    """Nothing starts: one ``refused`` entry more, and no folder."""
    before = world.log.read_bytes()
    ran = execute(world, which, patch)
    top = world.main / ".cache/v0526/clone"
    assert ran.returncode == 3 and "refused" in ran.stdout, ran.stdout + ran.stderr
    assert not (top / "run").exists() and not world.after.parent.exists()
    added = [json.loads(x) for x in world.log.read_bytes()[len(before) :].splitlines()]
    assert world.log.read_bytes().startswith(before)
    assert [(e["id"], e["kind"]) for e in added] == [(which, "refused")]
    assert not (top / "tmp").exists() and added[0]["reason"] in ran.stdout
    return ran.stdout


@windows
@pytest.mark.parametrize("fault", FAULTS)
def test_nothing_starts_or_is_written_on_a_log_that_is_not_whole(made, fault):
    made.ready()
    made.log.write_bytes(FAULTS[fault](made.log.read_bytes()))
    before = made.log.read_bytes()
    ran = execute(made, "C1")
    assert ran.returncode == 3 and "torn" in ran.stdout
    assert made.log.read_bytes() == before and not made.after.parent.exists()


@windows
@pytest.mark.parametrize("which", ["E4", "C1"])
@pytest.mark.parametrize("how", ["its .git", "the objects", "a .git file", "alternates"])
def test_the_recorder_refuses_a_repository_that_leads_elsewhere(tmp_path, which, how, request):
    world = World(cache_test_dir("v0526-world", request))
    world.ready() if which == "C1" else world.fresh()
    REDIRECTED[how](world.repo)
    assert "InputError" in not_started(world, which)


@windows
@pytest.mark.parametrize("which", ["E4", "C1"])
def test_nothing_starts_over_the_disk_cap_or_when_it_is_not_known(made, which):
    unknown = "def broken(path): raise OSError('synthetic')\nrecord.folder_bytes = broken"
    for patch, reason in (
        ("record.PEAK_DISK_CAP = record.FOLDER_BYTES", "over its cap"),
        (unknown, "cannot be checked"),
    ):
        made.ready() if which == "C1" else made.fresh()
        assert reason in not_started(made, which, patch)


@windows
def test_a_run_whose_cpu_time_is_not_known_is_sealed_and_then_stops(m, made, tmp_path):
    top = made.ready()
    patch = "def broken(self): raise OSError('synthetic')\nrecord.Job.cpu_seconds = broken"
    ran = execute(made, "C1", patch)
    assert ran.returncode == 0, ran.stderr
    code, record = effective(m, made, top, tmp_path)
    assert (code, record["state"], record["outcome"]) == (4, "complete", "REPRODUCED")
    assert build(m, made, top) == 4 and made.dossier.is_dir()


@windows
def test_e4_that_does_not_give_the_locked_inputs(tmp_path, request):
    world = World(cache_test_dir("v0526-world", request))
    world.fresh()
    world.pdf.write_bytes(b"%PDF-1.5 another")
    ran = execute(world, "E4")
    after = world.entries()[-1]
    assert ran.returncode == 1 and after["equals_locked"] is False and after["interrupted"] is None
    world.clone()
    assert "E4 has not completed" in execute(world, "C1").stdout


def test_the_commands_after_the_lock_are_the_charters(m):
    charter = (ROOT / "docs/plans/v0.5.26-charter.md").read_text(encoding="utf-8")
    places = {"{R}": "R", "{F}": "F", "{K}": "K", "{D}": "D"}
    for which, (command, folder, _) in m.execute.EXECUTIONS.items():
        shown = " ".join(places.get(x, x) for x in command).removeprefix(f"{FOLDER}/")
        assert f"`{shown}`" in " ".join(charter.split()), shown
        assert (ROOT / folder / command[0]).is_file() and which in ("E4", "C1")


# -------------------------------------------------------------------------- the real bundle's files


def test_the_input_list_is_e2bs_and_names_what_the_manifest_reads(m):
    old = DOCS / "v0.5.25/e2b/inputs.json"
    assert (BUNDLE / "expected_inputs.json").read_bytes() == old.read_bytes()
    listed = json.loads((BUNDLE / "expected_inputs.json").read_text(encoding="utf-8"))
    named = m.c1.files_named((BUNDLE / "c1_manifest.csv").read_bytes())
    assert sorted(listed["c1_inputs"]) == sorted([*named, "SHA256SUMS"]) and len(named) == 10
    assert listed["pass"] is True and listed["c1_inputs_missing"] == []
    pins = json.loads((BUNDLE / "pins.json").read_text(encoding="utf-8"))
    assert pins["c1_expected_ids"] == IDS
    assert listed["pins_sha256"] == sha((BUNDLE / "pins.json").read_bytes())
    assert pins["author_commit"] == m.gen_claim.COMMIT


def test_the_evidence_of_the_real_bundle_holds(m):
    """Charter, section 4, by the same function as the lock's check. The private transcription is
    on the maintainer's machine only: elsewhere its absence is the one thing found."""
    files = m.bundle.on_disk(BUNDLE)
    found = m.check_bundle.evidence_problems(files, ROOT, ROOT)
    absent = [] if (ROOT / PRIVATE).is_file() else [PRIVATE]
    assert found == [f"not the one of the evidence list: {name}" for name in absent]
    listed = json.loads(files["evidence.json"])
    assert {k: len(listed[k]) for k in ("records", "tools", "private")} == {
        "records": 13,
        "tools": 12,
        "private": 1,
    }
    summary = json.loads((DOCS / "v0.5.25/e3b/summary.json").read_text(encoding="utf-8"))
    assert summary["matched"] == 54 and summary["unresolved"] == []
    with open(DOCS / "v0.5.25/reads/answers-final.csv", encoding="utf-8", newline="") as f:
        assert len(list(csv.DictReader(f))) == 112


def test_the_real_log_is_one_the_verifier_can_read(m):
    """After the run, a line that this reader refuses would leave the run unresolved for good."""
    data = (DOCS / "v0.5.26/run-log.jsonl").read_bytes()
    assert len(m.bundle.log_entries(data)) == data.count(b"\n")


def test_the_claim_is_generated_and_attaches_every_file(m, tmp_path):
    names = m.gen_claim.names_of(BUNDLE)
    assert (BUNDLE / "claim.yaml").read_bytes() == m.gen_claim.text(names).encode()
    loaded = load_claim(BUNDLE / "claim.yaml")
    assert {a.path for a in loaded.claim.attachments} == names - LOCKS == set(m.gen_claim.ROLES)
    assert loaded.claim.kind == "replicate" and loaded.claim.targets[0]["units"] == 54
    assert loaded.claim.definitions["disclosure"] == m.verdict.DISCLOSURE
    old = load_claim(ROOT / OLD / "claim.yaml").claim
    assert loaded.claim.id != old.id and old.id.startswith("v0.5.25")
    for wrong in (names | {"notes.txt"}, names - {"pins.json"}):
        with pytest.raises(ValueError, match=r"a role: (notes\.txt|pins\.json)$"):
            m.gen_claim.text(wrong)


def test_every_expression_asks_for_its_file_before_anything_can_fail(m):
    """Why the verifier wants every input asked for, errors or not (``effective.inputs_problem``).
    From the syntax alone: in the evaluator's order, the first thing that is not a constant is the
    reading of the one file that the expression names. No expression is evaluated."""
    import ast

    def steps(node):
        for child in ast.iter_child_nodes(node):
            yield from steps(child)
        if isinstance(node, (ast.Call, ast.BinOp, ast.UnaryOp, ast.Subscript, ast.List)):
            yield node

    with open(BUNDLE / "c1_manifest.csv", encoding="utf-8", newline="") as f:
        exprs = [row["expr"] for row in csv.DictReader(f)]
    named = [m.effective.files_of(expr) for expr in exprs]
    assert len(exprs) == 54 and max(map(len, named)) == 1 and len(set().union(*named)) == 10
    for expr, files in zip(exprs, named, strict=True):
        first = next(steps(ast.parse(expr, mode="eval").body), None)
        assert not files or (isinstance(first, ast.Call) and first.func.id in ("J", "ROWS")), expr


def test_every_file_of_the_bundle_has_lf_line_ends():
    for path in BUNDLE.rglob("*"):
        if path.is_file() and "__pycache__" not in path.parts:
            assert b"\r" not in path.read_bytes(), path


def test_nothing_after_the_freeze_opens_the_network_or_runs_the_author():
    """The modules that the run imports, by their syntax: no network module, and no process but
    ``git`` (``inputs.py``, ``record.py``) and the interpreter (``execute.py``)."""
    import ast

    allowed = {"inputs.py", "record.py", "execute.py", "check_bundle.py"}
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
