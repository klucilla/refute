"""v0.5.29, from the bundle to the recount: the comparator, the package, the checks before the lock,
the logger of E4, C1 and V1, the core and its seal, V1's annex and the recount (charter, sections 4
to 7).

On synthetic data only: the author's repository, the preprint, the manifest and the records of the
earlier attempt are written by this file, and the lock is made in a temporary repository. No real
input is read, and no row of the real manifest is evaluated. The programs after the lock run as the
charter runs them, ``python -I -B`` from their clone.
"""

from __future__ import annotations

import ast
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
FOLDER, OLD = "calibration/v0.5.29", "calibration/v0.5.25"
BUNDLE = ROOT / FOLDER
DOCS = ROOT / "docs" / "validation"
FOLDERS = (BUNDLE, BUNDLE / "compare")
NAMES = ("inputs", "c1", "bundle", "verdict", "run_c1", "package", "logger")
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
        return {f"results/{n}": sha((self.results / n).read_bytes()) for n in OUTPUTS}

    def problems(self, recorded=None):
        left = self.m.package.outputs_of(self.folder)
        return self.m.package.problems_of(self.snapshot, left, recorded or self.recorded())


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
        # B6 of the build review, kept as approved (charter, 5.3): a defect of the artifact, shown
        # by its own checksums under valid provenance, comes before a row that was not evaluated
        (
            given(**{i.replace("-", "_"): "error" for i in IDS}),
            {"pin_failures": 1},
            {},
            "NOT_REPRODUCIBLE",
        ),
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
    charter = (ROOT / "docs/plans/v0.5.29-charter-final.md").read_text(encoding="utf-8")
    assert list(m.verdict.LIMITS) == [f"v0.5.2{n}" for n in range(2, 9)]
    for label in m.verdict.LIMITS.values():
        assert f"'{label}'" in roadmap and f"'{label}'" in " ".join(charter.split())
    assert m.verdict.DISCLOSURE in " ".join(charter.split()) and len(m.verdict.DECLARED) == 7
    for said in ("F10 and F11 changed", "PACK-V0525", "CLOSE-V0525, item 6"):
        assert said in m.verdict.DECLARED[4] and said.split(",")[0] in roadmap
    assert m.verdict.DECLARED[5:] == list(amended_texts())  # AMEND-V0529-1
    claim = load_claim(BUNDLE / "claim.yaml").claim.definitions
    assert [claim[f"limits of {name}"] for name in m.verdict.LIMITS] == [*m.verdict.LIMITS.values()]
    assert claim["declared_limits"] == "; ".join(m.verdict.DECLARED)
    assert claim["not_blind"] == m.verdict.NOT_BLIND


def amended_texts() -> tuple[str, str]:
    """AMEND-V0529-1: the declared limit of the charter's section 3, without its markdown bold, and
    the X-01 sentence of its section 2, both taken from the charter, not retyped."""
    charter = (ROOT / "docs/plans/v0.5.29-charter-final.md").read_text(encoding="utf-8")
    head = "- **The declared limit, in every verdict and report:** "
    line = next(x for x in charter.splitlines() if x.startswith(head))
    limit = line.removeprefix(head).replace("**", "")
    x01 = re.search(r"X-01 \(C1-45 disagrees in X1\) stays recorded and not decided", charter)
    assert limit[0] == limit[-1] == '"' and x01
    return limit[1:-1], x01.group()


def test_a1_the_declared_limit_and_x01_are_literal_in_the_verdict_and_the_claim(m, tmp_path):
    """A1 of the build review: both texts, literally, in the comparator's verdict, its rebuilt
    record and the claim (its parsed value: the file itself quotes YAML's way, ``''`` for ``'``)."""
    limit, x01 = amended_texts()
    assert "This is not a blind confirmation. The comparison rule was fixed on 2026-12-12" in limit
    case = Case(m, tmp_path).run()
    problems, rebuilt = case.problems()
    for record in (case.record(), rebuilt):
        assert problems == [] and limit in record["declared_limits"]
        assert x01 in record["declared_limits"]
    claim = load_claim(BUNDLE / "claim.yaml").claim.definitions["declared_limits"]
    assert limit in claim and x01 in claim


# --------------------------------------------------------------------------------- the comparator


def test_the_comparator_reproduces_and_the_package_agrees(m, tmp_path):
    case = Case(m, tmp_path).run()
    assert case.record()["verdict"] == "REPRODUCED" and case.errors() == {}
    assert case.record()["integrity"] == CLEAN | {"checked": 2, "total": 2}
    assert [r["value"] for r in case.read("c1.json")["rows"]] == [12, 0.9961, 2, 1.0]
    assert sorted(p.name for p in case.results.iterdir()) == OUTPUTS
    problems, rebuilt = case.problems()
    assert problems == [] and rebuilt == case.record()
    assert rebuilt["disclosure"] and rebuilt["not_blind"] and len(rebuilt["limits"]) == 7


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
    """The package check compares each value again after its way through JSON. The kinds are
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
    assert case.problems(case.recorded() | {name: sha(b"gone")})[0]


@pytest.mark.parametrize("name", OUTPUTS)
def test_package_that_is_not_exactly_the_four_outputs(finished, request, name):
    root = cache_test_dir("v0529-case", request)
    for k, spoil in enumerate(
        (
            gone,
            lambda p: p.write_bytes(p.read_bytes()[:-20]),
            lambda p: p.write_bytes(b""),
            lambda p: p.write_bytes(b'{"a": 1, "a": 1}'),
            lambda p: p.write_bytes(p.read_bytes() + b"\n"),  # another file with the same content
            lambda p: p.with_name("extra.json").write_bytes(b"{}"),
            lambda p: p.rename(p.with_name(name.upper() + "x")),
        )
    ):
        case = copied(finished, root / str(k))
        recorded = case.recorded()
        spoil(case.results / name)
        assert case.problems(recorded)[0]


# ------------------------------------------------------------- a synthetic lock, from end to end

LOCKS = {"claim.lock.json", "LOCK_HISTORY.md"}
PHASE, CLONES = ".cache/v0529", ("e4", "c1", "v1")


def lines(*entries) -> bytes:
    return "".join(json.dumps(e) + "\n" for e in entries).encode()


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


def gone(place: Path) -> None:
    """``place`` deleted by ``remove_inside``, with the test folder that holds it as root."""
    root = next(p for p in Path(os.path.abspath(place)).parents if p.parent.parent == CACHE)
    remove_inside(root, place)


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
    are two commits of the earlier attempt: its tools as they ran, and its records. Its clones are
    ``.cache/v0529/e4``, ``c1`` and ``v1``."""

    def __init__(self, root: Path, files=FILES, lock_code_of=None):
        self.root = root
        self.main, self.folder = root / "main", root / "main" / FOLDER
        self.repo = self.main / ".cache/v0522/inputs/repo"
        self.pdf = self.main / ".cache/v0522/inputs/pdf/tyc7188.pdf"
        self.log = self.main / "docs/validation/v0.5.29/run-log.jsonl"
        self.dossier = self.main / PHASE / "dossier"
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

    def put(self, name, data: bytes) -> None:
        place = self.main / name
        place.parent.mkdir(parents=True, exist_ok=True)
        place.write_bytes(data)

    def after(self, which: str) -> Path:
        """The private after-record of ``which``."""
        return self.main / PHASE / f"{which}-after.json"

    def clone(self, which: str = "c1") -> Path:
        """The clone of K for ``which``, as if it had just been made."""
        top = self.main / PHASE / which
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

    def fresh(self, which: str = "c1") -> Path:
        """That clone, with nothing recorded of any execution: an empty log, and nothing else of
        the phase's folder but the clones."""
        self.log.write_bytes(b"")
        phase = self.main / PHASE
        for place in sorted(phase.iterdir()) if phase.is_dir() else []:
            if place.name not in CLONES:
                remove_inside(self.root, place)
        return self.clone(which)

    def entries(self) -> list[dict]:
        return [json.loads(x) for x in self.log.read_text(encoding="utf-8").splitlines()]


def test_remove_inside_deletes_only_inside_the_test_folder(tmp_path, request):
    """B1: the fixture's deletions stay inside the test's own folder in the project's ``.cache``."""
    root, other = cache_test_dir("v0529-remove", request), tmp_path / "other"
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
    """One locked world. Each test takes its clones anew, and changes nothing else of ``main`` but
    the log and the phase's private folder."""
    return World(cache_test_dir("v0529-world", request))


def test_bundle_that_is_the_locked_one(m, made):
    top = made.fresh()
    snapshot = m.bundle.load(top, made.commit, made.lock)
    assert snapshot.parent == made.frozen and "compare/c1.py" in snapshot.digests()
    assert set(snapshot.files) - set(snapshot.digests()) == LOCKS
    assert not m.bundle.changed_since(snapshot, top)
    assert [m.bundle.main_of(made.main / PHASE / name) for name in CLONES] == [made.main] * 3


@pytest.mark.parametrize("name", [f"{PHASE}/c1-2", ".cache/v0526/clone", PHASE, "."])
def test_no_program_runs_from_another_place(m, made, name, capsys):
    """The log, the private records and the dossier are found from the clones' fixed places. From
    any other there is no answer, not another log's."""
    top = made.main / name
    with pytest.raises(m.bundle.BundleError, match="not_at"):
        m.bundle.main_of(top)
    made.fresh()
    assert m.logger.main(["C1", "--approval", APPROVAL, *made.ids], top) == 3
    assert m.dossier.main(["build", *made.ids], top) == 3
    assert made.log.read_bytes() == b"" and "not begun" in capsys.readouterr().out


def flip(path: Path) -> None:
    path.write_bytes(path.read_bytes()[:-1] + b" ")


@pytest.mark.parametrize(
    "name, spoil",
    [
        ("c1_manifest.csv", gone),
        ("c1_manifest.csv", lambda p: p.write_bytes(p.read_bytes().replace(b"\n", b"\r\n"))),
        ("pins.json", flip),
        ("compare/c1.py", flip),
        ("claim.yaml", flip),
        ("claim.lock.json", flip),
        ("LOCK_HISTORY.md", gone),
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
        (lambda f: gone(f / "inputs.py"), "attachments"),
        (lambda f: crlf(f / "inputs.py"), "attachments"),  # ``refute verify`` hashes it with LF
        (lambda f: (f.parents[1] / "uv.lock").write_bytes(b"x"), "environment"),
        (lambda f: gone(f.parents[1] / "pyproject.toml"), "environment"),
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
    gone(top / FOLDER / "extra")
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
    assert m.package.problems_of(snapshot, m.package.outputs_of(top / "run"), None)[0]


def refute(*args):
    return CliRunner().invoke(app, [str(a) for a in args])


# ------------------------------------------------- the logger, the core, the annex, the recount


def program(top: Path, name: str, *args, env=None) -> subprocess.CompletedProcess:
    """A program of the bundle as the charter runs it: ``python -I -B``, from the clone ``top``."""
    argv = [sys.executable, "-I", "-B", f"{FOLDER}/{name}", *map(str, args)]
    return subprocess.run(argv, cwd=top, capture_output=True, text=True, env=env)


def logged(world, which, *more, patch=None, top=None, env=None) -> subprocess.CompletedProcess:
    """The logger from the clone of ``which``; ``patch``: Python run before it, to change a
    constant."""
    top = top or world.main / PHASE / which.lower()
    args = [which, "--approval", APPROVAL, *world.ids, *map(str, more)]
    if patch is None:
        return program(top, "logger.py", *args, env=env)
    code = f"import sys; sys.path.insert(0, {FOLDER!r}); import logger\n{patch}\n"
    code += f"sys.exit(logger.main({args!r}))"
    argv = [sys.executable, "-I", "-B", "-c", code]
    return subprocess.run(argv, cwd=top, capture_output=True, text=True, env=env)


def through(world, e4=True, seal=True, v1_env=None) -> tuple[str, str]:
    """E4, C1, its core built and sealed, its hash pushed in an empty commit, V1, and its annex,
    each program from its own clone, in the charter's order: ``(core, annex)``, the two hashes
    that are pushed at once. ``seal=False``: V1 cites K as its seal commit."""
    if e4:
        world.clone("e4")
        ran = logged(world, "E4")
        assert ran.returncode == 0, ran.stdout + ran.stderr
    top = world.clone("c1")
    ran = logged(world, "C1")
    assert ran.returncode == 0, ran.stdout + ran.stderr
    ran = program(top, "dossier.py", "build", *world.ids)
    assert ran.returncode == 0, ran.stdout + ran.stderr
    assert refute("seal", world.dossier).exit_code == 0
    core = json.loads((world.dossier / "SEAL.json").read_text(encoding="utf-8"))["core_sha256"]
    pushed = world.commit
    if seal:
        run_git(world.main, "commit", "--allow-empty", "-q", "-m", f"C1 core {core}")
        run_git(world.main, "update-ref", "refs/remotes/origin/main", "HEAD")
        pushed = run_git(world.main, "rev-parse", "HEAD")
    v1 = world.clone("v1")
    ran = logged(world, "V1", "--seal-commit", pushed, "--core-sha256", core, env=v1_env)
    assert ran.returncode == 0, ran.stdout + ran.stderr
    ran = program(v1, "dossier.py", "annex", *world.ids)
    assert ran.returncode == 0, ran.stdout + ran.stderr
    annex = sha((world.dossier / "annexes/v1/ANNEX.json").read_bytes())
    assert ran.stdout.strip().endswith(annex)
    return core, annex


def recount(m, world, top, tmp_path, core, annex, name="recount.json"):
    argv = ["recount", *world.ids, "--core", core, "--annex", annex, "--out", str(tmp_path / name)]
    code = m.dossier.main(argv, top)
    receipt = json.loads((tmp_path / name).read_text(encoding="utf-8"))
    assert (code == 0) is receipt["pass"] is (receipt["problems"] == []) and code in (0, 4)
    return code, receipt


BEFORE = {"id", "kind", "machine_time", "question", "command", "working_folder", "approval"}
BEFORE |= {"commit", "lock_sha256", "inputs_expected_sha256", "bundle_sha256", "environment"}
BEFORE |= {"bound_seconds"}


def test_from_the_lock_check_to_the_recount_and_a_reproduction(m, made, tmp_path):
    """Sections 5 and 7 in their order: the lock check and E4 from ``e4``, C1 and its core from
    ``c1``, V1 and its annex from ``v1``, then the recount; and the one-command reproduction
    (N8)."""
    e4 = made.fresh("e4")
    assert program(e4, "check_bundle.py", "evidence", "--out", tmp_path / "e.json").returncode == 0
    ran = program(e4, "check_bundle.py", "lock", "--commit", made.commit, "--frozen", made.frozen,
                  "--out", tmp_path / "lock.json")  # fmt: skip
    assert ran.returncode == 0, ran.stdout
    assert json.loads((tmp_path / "lock.json").read_bytes())["lock_sha256"] == made.lock
    ran = logged(made, "E4")
    assert (ran.returncode, ran.stdout) == (0, "E4: ended; complete True\n"), ran.stderr
    e4_out = (made.main / PHASE / "e4-out/inputs.json").read_bytes()
    assert e4_out == (made.folder / "expected_inputs.json").read_bytes()
    core, annex = through(made, e4=False)
    entries = made.entries()
    assert [(e["id"], e["kind"]) for e in entries] == [
        (which, kind) for which in ("E4", "C1", "V1") for kind in ("before", "after")
    ]
    for before, after in zip(entries[::2], entries[1::2], strict=True):
        assert set(after) <= m.logger.PUBLIC and after["complete"] is True
        assert after["exit_code"] == 0 and after["timed_out"] is False
        assert set(before) - {"seal_commit", "core_sha256"} == BEFORE
        assert (before["commit"], before["lock_sha256"]) == (made.commit, made.lock)
        assert before["environment"]["flags"] == {"isolated": 1, "dont_write_bytecode": True}
        assert after["record_sha256"] == sha(made.after(after["id"]).read_bytes())
    assert entries[5]["equal"] is True and entries[4]["core_sha256"] == core
    c1 = m.bundle.load(made.main / PHASE / "c1", made.commit, made.lock)
    assert entries[2]["bundle_sha256"] == c1.digests()
    private = json.loads(made.after("C1").read_text(encoding="utf-8"))
    assert (private["outcome"], private["problems"]) == ("REPRODUCED", [])
    assert private["coverage"] == {"expected": 4, "completed": 4, "failed": 0}
    text = made.log.read_text(encoding="utf-8")
    assert str(Path.home()) not in text and "REPRODUCED" not in text

    top = made.main / PHASE / "c1"
    code, receipt = recount(m, made, top, tmp_path, core, annex)
    assert code == 0 and receipt["verdict"] == "REPRODUCED", receipt["problems"]
    assert (receipt["coverage"], receipt["inputs_checked"]) == ("4/4", "2 of 2")
    assert (
        receipt["limits"] == m.verdict.LIMITS and receipt["declared_limits"] == m.verdict.DECLARED
    )
    verdict = json.loads((made.dossier / "verdict.json").read_text(encoding="utf-8"))
    assert (verdict["verdict"], verdict["coverage"]) == ("REPRODUCED", "4/4")
    readme = (made.dossier / "README.md").read_text(encoding="utf-8")
    for said in (made.commit, made.lock, m.verdict.DISCLOSURE, *m.verdict.LIMITS.values()):
        assert said in readme
    for said in amended_texts():  # A1 of the build review: literally, in the dossier
        assert said in readme and said in verdict["declared_limits"]
        assert said in receipt["declared_limits"]
    log = made.log.read_bytes()
    assert (made.dossier / "logs/run-log.jsonl").read_bytes() == b"".join(log.splitlines(True)[:4])
    assert (made.dossier / "annexes/v1/logs/run-log.jsonl").read_bytes() == log
    for wrong in ({"core": "0" * 64}, {"annex": "0" * 64}):
        given = {"core": core, "annex": annex} | wrong
        code, receipt = recount(m, made, top, tmp_path, **given, name=f"{sorted(wrong)[0]}.json")
        assert code == 4 and "pushed" in receipt["problems"][0] and receipt["verdict"] is None
    assert program(made.main / PHASE / "v1", "dossier.py", "annex", *made.ids).returncode == 3
    assert program(top, "dossier.py", "annex", *made.ids).returncode == 4  # not V1's clone
    assert program(top, "dossier.py", "build", *made.ids).returncode == 4  # V1 is in the log now

    again = ["reproduce", *made.ids, "--repo", made.repo, "--out", tmp_path / "two"]
    command = re.search(r"python -I -B (\S+) reproduce", readme).group(1)  # A3: the dossier's own
    assert command == f"{FOLDER}/dossier.py" and (top / command).is_file()
    ran = program(top, command.removeprefix(f"{FOLDER}/"), *again)
    assert ran.returncode == 0 and "REPRODUCED" not in ran.stdout, ran.stdout + ran.stderr
    assert refute("check-dossier", tmp_path / "two", "--against", made.dossier).exit_code == 0
    assert run_git(top, "status", "--porcelain", "--ignored") == "?? run/"


def test_opposite_outcomes_leave_the_same_public_entries(m, made, request):
    """N11 (C-28): a C1 that reproduces and one that does not give the same public fields with the
    same values and print the same line; only their private after-records differ."""
    other = World(
        cache_test_dir("v0529-other", request), files=FILES | {ONE: b'{"n": 13, "frac": 0.9961}'}
    )
    seen, varying = [], {"machine_time", "elapsed_seconds", "whole_seconds", "record_sha256"}
    for world in (made, other):
        world.fresh()
        ran = logged(world, "C1")
        after = world.entries()[-1]
        assert set(after) <= m.logger.PUBLIC
        private = json.loads(world.after("C1").read_text(encoding="utf-8"))
        neutral = {k: v for k, v in after.items() if k not in varying}
        seen.append((ran.returncode, ran.stdout, ran.stderr, neutral, private["outcome"]))
        for word in ("REPRODUCED", "INCONCLUSIVE"):
            assert word not in json.dumps(after)
    assert seen[0][:4] == seen[1][:4] and [s[4] for s in seen] == ["REPRODUCED", "NOT_REPRODUCED"]


PREREQUISITES = {
    "a file in the clone": ("C1", lambda w, top: (top / "more.txt").write_bytes(b""), "not clean"),
    "its output folder": ("C1", lambda w, top: (top / "run").mkdir(), "there already"),
    "the temporary folder": ("C1", lambda w, top: (w.main / PHASE / "tmp-c1").mkdir(), "there"),
    "its after-record": ("C1", lambda w, top: w.after("C1").write_bytes(b"{}"), "there already"),
    "E4's copy": ("E4", lambda w, top: (w.main / PHASE / "e4-out").mkdir(), "there already"),
    "another commit": (
        "C1",
        lambda w, top: run_git(top, "checkout", "-q", "--detach", w.frozen),
        "not at the lock commit",
    ),
    "a changed bundle": ("C1", lambda w, top: flip(top / FOLDER / "pins.json"), "not clean"),
    "the clone of E4": ("C1", None, "not the clone of C1"),
    "no sealed core": ("V1", None, "FileNotFoundError"),
}


@pytest.mark.parametrize("what", PREREQUISITES)
def test_prerequisites_that_fail_begin_nothing(made, what):
    """Section 11 and B2: one ``prerequisite_failed`` entry, and no before-entry; nothing else is
    written and nothing runs. Another start would need its own approval."""
    which, change, reason = PREREQUISITES[what]
    top = made.fresh("e4" if what == "the clone of E4" else which.lower())
    if change:
        change(made, top)
    more = ["--seal-commit", made.commit, "--core-sha256", "0" * 64] if which == "V1" else []
    ran = logged(made, which, *more, top=top)
    assert ran.returncode == 3 and reason in ran.stdout, ran.stdout + ran.stderr
    assert [(e["id"], e["kind"]) for e in made.entries()] == [(which, "prerequisite_failed")]
    left = {p.name for p in (made.main / PHASE).iterdir()} - set(CLONES)
    assert left <= {"tmp-c1", "C1-after.json", "e4-out"} and not (top / "run" / "results").exists()


def test_a_call_that_is_not_understood_writes_nothing(m, made, capsys):
    """B4: a call that is not understood writes nothing and begins nothing. Options in another order
    are understood: that call reaches the prerequisites, and in this interpreter, which does not run
    with ``-I``, is refused there."""
    top, ids = made.fresh(), list(made.ids)
    for argv in (
        [],
        ["E1b", "--approval", APPROVAL, *ids],
        ["C1", "--approval", "yes", *ids],
        ["C1", "--approval", APPROVAL],
        ["V1", "--approval", APPROVAL, *ids],
        ["C1", "--approval", APPROVAL, *ids, "--log", "x"],
        ["note"],
        ["note", "--text"],
    ):
        assert m.logger.main(argv, top) == 2
    assert made.log.read_bytes() == b"" and "usage" in capsys.readouterr().out
    assert m.logger.main(["C1", *ids[2:], *ids[:2], "--approval", APPROVAL], top) == 3
    assert "-I -B" in capsys.readouterr().out
    assert [e["kind"] for e in made.entries()] == ["prerequisite_failed"]


def test_the_logger_never_reads_the_log(m, made):
    """Section 5.2: whatever the log holds, the logger appends to it and decides nothing from it."""
    made.fresh()
    garbage = b'{"id": "C1", "kind": "after", "complete": true}\n{"id": "C1", "kind": "bef'
    made.log.write_bytes(garbage)
    assert logged(made, "C1").returncode == 0
    assert made.log.read_bytes().startswith(garbage)
    source = (BUNDLE / "logger.py").read_text(encoding="utf-8")
    assert len(re.findall(r"\bLOG\b", source)) == 2 and 'open(main / LOG, "ab")' in source


STRAY = (  # the comparator, with one file more in its package
    "import sys; sys.path.insert(0, 'calibration/v0.5.29/compare'); import run_c1\n"
    "real = run_c1.write\n"
    "def stray(folder, name, data):\n"
    "    (folder / 'stray').write_bytes(b'')\n"
    "    return real(folder, name, data)\n"
    "run_c1.write = stray\n"
    "sys.exit(run_c1.main(sys.argv[1:]))"
)
NOT_COMPLETE = {
    "a timeout": "logger.BOUND, logger.MINIMUM = logger.RESERVE, -1000",
    "an exit code": "logger.EXECUTIONS['C1'] = (['-c', 'raise SystemExit(5)'], '', 'run', 'x')",
    "a stray file": f"logger.EXECUTIONS['C1'][0][:1] = ['-c', {STRAY!r}]",
}


@pytest.mark.parametrize("how", NOT_COMPLETE)
def test_an_execution_that_is_not_complete_is_inconclusive_and_has_no_core(m, made, how):
    """Section 5.3 (v0.5.25 F1, G3): whatever the reason, it is not complete, its outcome is
    ``INCONCLUSIVE`` in the private record, and no core is made of it."""
    top = made.fresh()
    ran = logged(made, "C1", patch=NOT_COMPLETE[how])
    after = made.entries()[-1]
    assert ran.returncode == 1 and after["complete"] is False, ran.stdout + ran.stderr
    assert after["timed_out"] is (how == "a timeout") and set(after) <= m.logger.PUBLIC
    private = json.loads(made.after("C1").read_text(encoding="utf-8"))
    assert private["outcome"] == "INCONCLUSIVE" and private["problems"]
    assert m.dossier.main(["build", *made.ids], top) == 4 and not made.dossier.exists()


LOST = {
    "a stray file": lambda w, top: (top / "run/results/stray").write_bytes(b""),
    "an output changed": lambda w, top: flip(top / "run/results/c1.json"),
    "an output gone": lambda w, top: gone(top / "run/results/c1.json"),
    "no after-record": lambda w, top: gone(w.after("C1")),
    "another after-record": lambda w, top: flip(w.after("C1")),
    "a torn log": lambda w, top: w.log.write_bytes(w.log.read_bytes()[:-1]),
    "an entry after C1's": lambda w, top: w.log.write_bytes(
        w.log.read_bytes() + lines({"id": "operator", "kind": "note"})
    ),
}


@pytest.mark.parametrize("how", LOST)
def test_no_core_from_what_is_not_the_end_of_a_complete_c1(m, made, how, capsys):
    """v0.5.25 F2, F13: the core is made only of the outputs that C1 left, as its private
    after-record lists them, and of a log that ends with that record's entries."""
    top = made.fresh()
    assert logged(made, "C1").returncode == 0
    LOST[how](made, top)
    assert m.dossier.main(["build", *made.ids], top) == 4 and not made.dossier.exists()
    assert "a stop" in capsys.readouterr().out


def test_the_core_holds_the_bytes_that_were_verified(m, made, monkeypatch):
    """The outputs change right after they are read: the core has what was read, and its rows and
    its inputs are those of that reading."""
    top = made.fresh()
    assert logged(made, "C1").returncode == 0
    real, results = m.bundle.on_disk, top / "run" / "results"
    kept = {n: (results / n).read_bytes() for n in ("c1.json", "provenance.json")}

    def swapping(folder):
        found = real(folder)
        if folder == top / "run":
            changed = json.loads(kept["c1.json"])
            changed["rows"][0] |= {"value": 13, "status": "fail"}
            (results / "c1.json").write_bytes(dumps(changed))
        return found

    monkeypatch.setattr(m.bundle, "on_disk", swapping)
    assert m.dossier.main(["build", *made.ids], top) == 0
    assert (results / "c1.json").read_bytes() != kept["c1.json"]
    for name, data in kept.items():
        assert (made.dossier / "results" / name).read_bytes() == data
    verdict = json.loads((made.dossier / "verdict.json").read_text(encoding="utf-8"))
    assert (
        verdict["tests"][0] == {"name": "R1", "status": "PASS"}
        and verdict["key_values"]["R1"] == 12
    )


def test_v1_that_is_not_the_sealed_core_byte_for_byte_has_no_annex(m, made, tmp_path):
    """5.5: a complete V1 whose outputs are not those of the sealed core is ``equal: false`` in
    public, and no annex is made of it. Here V1 reads a repository without one of the inputs."""
    top = made.fresh()
    assert logged(made, "C1").returncode == 0
    assert m.dossier.main(["build", *made.ids], top) == 0
    assert refute("seal", made.dossier).exit_code == 0
    core = json.loads((made.dossier / "SEAL.json").read_text(encoding="utf-8"))["core_sha256"]
    other, oid = tmp_path / "other-repo", blob_id(FILES[ONE])
    shutil.copytree(made.repo, other)
    (other / ".git/objects" / oid[:2] / oid[2:]).rename(tmp_path / "object")
    v1 = made.clone("v1")
    patch = f"logger.REPO = {other.as_posix()!r}"  # ``main / REPO`` is then ``other``
    ran = logged(made, "V1", "--seal-commit", made.commit, "--core-sha256", core, patch=patch)
    after = made.entries()[-1]
    assert ran.returncode == 1 and (after["complete"], after["equal"]) == (True, False), ran.stdout
    assert m.dossier.main(["annex", *made.ids], v1) == 4
    assert not (made.dossier / "annexes").exists()


@pytest.fixture(scope="module")
def annexed(made):
    """One complete C1, its sealed core and V1's annex, kept beside the world:
    ``(core, annex, kept)``."""
    made.fresh()
    core, annex = through(made)
    kept = made.root / "annexed"
    shutil.copytree(made.dossier, kept / "dossier")
    for which in ("E4", "C1", "V1"):
        (kept / "private").mkdir(exist_ok=True)
        shutil.copy2(made.after(which), kept / "private" / made.after(which).name)
    return core, annex, kept


def restored(world, kept: Path) -> Path:
    """The dossier and the private after-records as ``annexed`` left them."""
    top = world.fresh()
    shutil.copytree(kept / "dossier", world.dossier)
    for path in (kept / "private").iterdir():
        shutil.copy2(path, world.main / PHASE / path.name)
    return top


def changed_json(name: str, change):
    def spoil(dossier: Path) -> None:
        data = json.loads((dossier / name).read_text(encoding="utf-8"))
        change(data)
        (dossier / name).write_bytes(dumps(data))

    return spoil


SUBSTITUTED = {
    "verdict.json": changed_json("verdict.json", put("verdict", value="NOT_REPRODUCED")),
    "coverage": changed_json("verdict.json", put("coverage", value="3/4")),
    "a limit": changed_json("verdict.json", lambda d: d["limits"].popitem()),
    "inputs": changed_json("data/manifest.json", lambda d: d["files"][0].update(sha256="0" * 64)),
    "README.md": lambda d: flip(d / "README.md"),
    "a claim file": lambda d: flip(d / "claim/pins.json"),
    "an environment file": lambda d: flip(d / "environment/uv.lock"),
    "a row": changed_json("results/c1.json", put("rows", 0, "value", value=13)),
    "the log": lambda d: (d / "logs/run-log.jsonl").write_bytes(b""),
    "the log's last entry": lambda d: (d / "logs/run-log.jsonl").write_bytes(
        (d / "logs/run-log.jsonl").read_bytes().replace(b'"complete": true', b'"complete": false')
    ),
    "a file added": lambda d: (d / "notes.txt").write_bytes(b"x"),
    "a file removed": lambda d: gone(d / "environment/pyproject.toml"),
    "an output removed": lambda d: gone(d / "results/integrity.json"),
}


@pytest.mark.parametrize("what", SUBSTITUTED)
def test_the_recount_refuses_a_core_that_contradicts_itself(
    m, made, annexed, tmp_path, request, what
):
    """The manifest and the seal are made anew after the change, and V1's annex is added again:
    ``refute check-dossier`` and the seal find nothing, and the recount does, from the sealed
    records alone."""
    from refute.core import seal
    from refute.core.dossier import write_manifest

    top = restored(made, annexed[2])
    staged = cache_test_dir("v0529-annex", request)
    ignored = shutil.ignore_patterns("ANNEX.json")
    shutil.copytree(made.dossier / "annexes/v1", staged, ignore=ignored)
    for place in (made.dossier / "SEAL.json", made.dossier / "annexes"):
        remove_inside(made.root, place)
    SUBSTITUTED[what](made.dossier)
    write_manifest(made.dossier)
    assert refute("seal", made.dossier).exit_code == 0
    assert refute("check-dossier", made.dossier).exit_code == 0
    seal.add_annex(made.dossier, "v1", staged)
    core = json.loads((made.dossier / "SEAL.json").read_text(encoding="utf-8"))["core_sha256"]
    annex = sha((made.dossier / "annexes/v1/ANNEX.json").read_bytes())
    code, receipt = recount(m, made, top, tmp_path, core, annex)
    found = [p for p in receipt["problems"] if not p.startswith("the annex")]
    assert code == 4 and any(p.startswith(("not the file that", "the sealed")) for p in found)


AFTER_THE_SEAL = {
    "a file changed": lambda d: flip(d / "results/c1.json"),
    "a file added": lambda d: (d / "more.txt").write_bytes(b""),
    "a file removed": lambda d: gone(d / "README.md"),
    "no seal": lambda d: gone(d / "SEAL.json"),
    "an annex file changed": lambda d: flip(d / "annexes/v1/results/c1.json"),
    "an annex log changed": lambda d: flip(d / "annexes/v1/logs/run-log.jsonl"),
    "an annex file added": lambda d: (d / "annexes/v1/more.txt").write_bytes(b""),
}


@pytest.mark.parametrize("what", [*AFTER_THE_SEAL, "no annex", "no dossier"])
def test_the_recount_refuses_a_dossier_changed_after_its_seal(m, made, annexed, tmp_path, what):
    core, annex, kept = annexed
    top = restored(made, kept)
    assert recount(m, made, top, tmp_path, core, annex, "first.json")[0] == 0
    if what in AFTER_THE_SEAL:
        AFTER_THE_SEAL[what](made.dossier)
    else:
        remove_inside(made.root, made.dossier / ("annexes" if what == "no annex" else ""))
    code, receipt = recount(m, made, top, tmp_path, core, annex, "later.json")
    assert code == 4 and receipt["problems"] and receipt["verdict"] is None


REMOVED = {"consumption", "state_of_run", "admission", "start_of", "log_entries", "e4_problem"}
REMOVED |= {"Job", "effective", "execute", "STARTING", "STARTED", "PAIR", "KINDS", "identity"}


def test_nothing_reaches_what_was_removed(m, made, tmp_path, capsys):
    """C-04: the mechanisms of v0.5.25 and v0.5.26 that are gone are named by no module of the
    bundle, and no entry point has an option for the log, a record, the outputs or a stop."""
    for path in [*BUNDLE.glob("*.py"), *(BUNDLE / "compare").glob("*.py")]:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        named = {
            getattr(n, "id", getattr(n, "attr", getattr(n, "name", None))) for n in ast.walk(tree)
        }
        named |= {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
        assert not named & REMOVED, (path, named & REMOVED)
    assert not {p.name for p in BUNDLE.rglob("*.py")} & {"record.py", "execute.py", "effective.py"}
    top, out = made.fresh(), str(tmp_path / "out")
    lock = ["lock", "--commit", made.commit, "--frozen", made.frozen, "--out", out]
    for name in ("--main", "--log", "--after", "--results", "--stop-approval", "--e4"):
        more = [name, "x"]
        assert m.dossier.main(["build", *made.ids, *more], top) == 2
        assert m.dossier.main(["annex", *made.ids, *more], top) == 2
        recounted = ["recount", *made.ids, "--core", "x", "--annex", "x", "--out", out]
        assert m.dossier.main([*recounted, *more], top) == 2
        assert m.check_bundle.main(["evidence", "--out", out, *more], top) == 2
        assert m.check_bundle.main([*lock, *more], top) == 2
        assert m.logger.main(["C1", "--approval", APPROVAL, *made.ids, *more], top) == 2
    assert list(m.logger.EXECUTIONS) == ["E4", "C1", "V1"]
    assert not Path(out).exists() and made.log.read_bytes() == b""
    assert "usage" in capsys.readouterr().out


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
@pytest.mark.parametrize("spoil", [flip, gone])
def test_a_record_lost_or_changed_in_the_checkout(m, made, name, spoil):
    top = made.fresh()
    spoil(top / name)
    assert problems_with(m, made, top) == [f"not the one of the evidence list: {name}"]


# ------------------------------------------------------------------- the check before the lock


def checked(m, world, tmp_path, name, commit=None, frozen=None, top=None):
    top, out = top or world.clone("e4"), tmp_path / f"{name}.json"
    argv = ["lock", "--commit", commit or world.commit, "--frozen", frozen or world.frozen]
    code = m.check_bundle.main([*argv, "--out", str(out)], top)
    receipt = json.loads(out.read_text(encoding="utf-8"))
    assert receipt["pass"] is (code == 0) is (receipt["problems"] == [])
    return code, receipt


def test_the_lock_check_refuses_evidence_that_does_not_hold(m, made, tmp_path):
    made.fresh("e4")
    private = made.main / PRIVATE
    kept = private.read_bytes()
    try:
        flip(private)
        code, receipt = checked(m, made, tmp_path, "lock")
        assert code == 1 and f"not the one of the evidence list: {PRIVATE}" in receipt["problems"]
    finally:
        private.write_bytes(kept)


def test_check_of_a_good_lock(m, made, tmp_path):
    made.fresh("e4")
    code, receipt = checked(m, made, tmp_path, "good")
    assert code == 0, receipt
    assert receipt["lock_sha256"] == made.lock and receipt["refute_verify"] == "PASS"
    assert receipt["files_equal_to_the_lock"] == len(m.gen_claim.ROLES)
    results = [f["result"] for files in receipt["root_files"].values() for f in files.values()]
    assert results == ["SAME"] * 4 and receipt["raw_bundle"] == {"result": "SAME", "files": {}}
    assert made.log.read_bytes() == b""  # the check writes no entry and reads none


@pytest.mark.parametrize("where", ["compare", "."])
def test_the_raw_bundle_never_opens_a_link_or_an_unknown_name(m, made, monkeypatch, where):
    """D1: a folder of the bundle that is a junction, and a name that the lock does not know, are
    ``TAMPERED`` by their presence alone; nothing in them or behind them is opened. A bundle that
    is itself a stand-in is not entered at all."""
    top = made.fresh("e4")
    folder, opened = top / FOLDER, []
    real = m.check_bundle.bytes_of
    monkeypatch.setattr(m.check_bundle, "bytes_of", lambda p: (opened.append(p), real(p))[1])
    files = m.bundle.committed(top, made.commit)[0]
    try:
        (folder / "stray.txt").write_bytes(b"x")
        moved(folder / where)
        raw = m.check_bundle.raw_bundle(top, files)
    finally:
        remove_inside(made.root, folder / where)
        remove_inside(made.root, made.root / "away")  # where ``moved`` puts it
    if where == ".":
        assert raw["result"] == "UNREADABLE" and opened == []
        assert set(raw["files"]) == set(files) | {"."}
    else:
        assert raw["result"] == "TAMPERED"
        inside = {n for n in files if n.startswith("compare/")}
        assert set(raw["files"]) == {"compare", "stray.txt", *inside}
        assert not [p for p in opened if "compare" in Path(p).parts or Path(p).name == "stray.txt"]


def test_check_refuses_a_lock_of_other_code(m, tmp_path, request):
    """The lock was made with the code of another checkout, the one whose ``refute`` runs here: the
    code of K is not the one it records."""
    world = World(cache_test_dir("v0529-world", request), lock_code_of=ROOT)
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
    gone(top / "src")
    (top / "src").write_bytes(b"not a folder")


SOURCES = {
    "whole": lambda top, monkeypatch: None,
    "absent": lambda top, monkeypatch: gone(top / "src"),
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
        gone(top / name)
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
    # the raw check refuses it first, and then nothing else reads the folder (B1)
    assert code == 1 and "claim.yaml of the bundle: TAMPERED" in receipt["problems"]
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
    world = World(cache_test_dir("v0529-world", request))
    run_git(world.main, "reset", "-q", "--soft", world.frozen)
    world.put("docs/record.md", b"a record\n")
    world.commit = commit_all(world.main)
    code, receipt = checked(m, world, tmp_path, "more")
    assert code == 1 and any("something else" in p for p in receipt["problems"])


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
    """Why the verifier wants every input asked for, errors or not (``package.inputs_problem``).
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
    named = [m.package.files_of(expr) for expr in exprs]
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
    ``git`` (``inputs.py``, ``bundle.py``, ``check_bundle.py``) and the interpreter
    (``logger.py``)."""
    import ast

    allowed = {"inputs.py", "bundle.py", "logger.py", "check_bundle.py"}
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


def test_what_is_carried_is_byte_for_byte_that_of_v0527():
    """Charter, section 5: the comparison path is V's (``calibration/v0.5.27/``, not edited since
    V), byte for byte; in ``verdict.py``, the docstring and everything from ``COUNTERS =`` on."""
    v = ROOT / "calibration/v0.5.27"
    for name in ("c1_manifest.csv", "pins.json", "expected_inputs.json", "inputs.py"):
        assert (BUNDLE / name).read_bytes() == (v / name).read_bytes()
    for name in ("compare/c1.py", "compare/run_c1.py", "evidence.json"):
        assert (BUNDLE / name).read_bytes() == (v / name).read_bytes()
    ours, theirs = ((x / "compare/verdict.py").read_text(encoding="utf-8") for x in (BUNDLE, v))
    assert ours.partition("\nCOUNTERS = ")[2] == theirs.partition("\nCOUNTERS = ")[2] != ""
    docstring = re.compile(r'""".*?"""', re.S)  # after the file's ruff line
    assert docstring.search(ours).group() == docstring.search(theirs).group()


def test_the_commands_and_the_bound_are_the_charters(m):
    charter = (ROOT / "docs/plans/v0.5.29-charter-final.md").read_text(encoding="utf-8")
    charter = " ".join(charter.split())
    places = {"{R}": "R", "{P}": "F", "{K}": "K", "{D}": "D"}
    for command, folder, _, _ in m.logger.EXECUTIONS.values():
        shown = " ".join(places.get(x, x) for x in command).replace("{F}", FOLDER)
        assert f"`{shown}`" in charter, shown
        assert (ROOT / folder / command[0].replace("{F}", FOLDER)).is_file()
    assert m.logger.BOUND == 120 and "120-second timeout" in charter and m.logger.RESERVE < 120


# ------------------------------------- the round's final review of the build: B1 to B9 (B6 apart)

WATCH: dict = {"on": False, "opened": []}


def _audit(event: str, args: tuple) -> None:
    """Every file this process opens while ``WATCH["on"]``: what a check read, links included."""
    if WATCH["on"] and event == "open" and isinstance(args[0], (str, os.PathLike)):
        WATCH["opened"].append(Path(os.path.abspath(args[0])))


sys.addaudithook(_audit)


@pytest.mark.parametrize("where", ["compare", "."])
def test_b1_the_whole_lock_check_opens_nothing_behind_a_link(m, made, tmp_path, where):
    """D1 through the whole lock check, not only its inventory: a folder of the bundle that is a
    junction, and a name the lock does not know, are refused, and no reader of the check opens
    anything in them or behind them, the lock file of a bundle that is a stand-in included."""
    top = made.fresh("e4")
    folder, away = Path(os.path.abspath(top / FOLDER)), made.root / "away"
    try:
        (folder / "stray.txt").write_bytes(b"x")
        moved(folder / where)
        WATCH.update(on=True, opened=[])
        try:
            code, receipt = checked(m, made, tmp_path, "linked", top=top)
        finally:
            WATCH["on"] = False
    finally:
        remove_inside(made.root, folder / where)
        remove_inside(made.root, away)
    assert code == 1 and receipt["raw_bundle"]["result"] != "SAME"
    hidden = [folder] if where == "." else [folder / "compare", folder / "stray.txt"]
    behind = [p for p in WATCH["opened"] if any(p.is_relative_to(h) for h in [*hidden, away])]
    assert behind == []


DELETING = {"unlink", "rmtree", "rmdir", "removedirs"}


def test_b2_no_test_of_this_file_deletes_but_through_remove_inside():
    """B1 of v0.5.26, every way: outside ``remove_inside`` no test deletes a file or a folder."""
    tree = ast.parse(Path(__file__).read_text(encoding="utf-8"))
    guard = next(n for n in tree.body if getattr(n, "name", None) == "remove_inside")
    inside = {id(n) for n in ast.walk(guard)}
    calls = [
        n.lineno
        for n in ast.walk(tree)
        if isinstance(n, ast.Call)
        and id(n) not in inside
        and (
            getattr(n.func, "attr", getattr(n.func, "id", None)) in DELETING
            or (
                getattr(n.func, "attr", None) == "remove"
                and getattr(n.func.value, "id", "") == "os"
            )
        )
    ]
    assert calls == []


HISTORIES = {
    "no E4": ({"e4": False}, None),
    "a seal commit that does not hold the core": ({"seal": False}, None),
    "a private record changed": ({}, "C1"),
    "E4's private record changed": ({}, "E4"),
}


@pytest.mark.parametrize("what", HISTORIES)
def test_b3_the_recount_checks_the_order_and_the_completion_evidence(m, made, tmp_path, what):
    """5.2 and 5.6: the recount reads the log as verification: E4, C1 and V1 each began once, in
    that order, under K and D, complete, each after-entry citing its private after-record, and V1
    citing a pushed commit that holds the core's hash."""
    made.fresh()
    given, changed = HISTORIES[what]
    core, annex = through(made, **given)
    if changed:
        flip(made.after(changed))
    code, receipt = recount(m, made, made.main / PHASE / "c1", tmp_path, core, annex)
    assert code == 4 and receipt["verdict"] is None


def annex_json(name: str, change):
    def spoil(staged: Path) -> None:
        data = json.loads((staged / name).read_text(encoding="utf-8"))
        change(data)
        (staged / name).write_bytes(dumps(data))

    return spoil


def v1_not_equal(staged: Path) -> None:
    log = (staged / "logs/run-log.jsonl").read_bytes().splitlines(True)
    log[-1] = log[-1].replace(b'"equal": true', b'"equal": false')
    (staged / "logs/run-log.jsonl").write_bytes(b"".join(log))


ANNEX_CHANGED = {
    "a receipt with no files": annex_json("equality.json", put("files", value={})),
    "a receipt with another digest": annex_json(
        "equality.json", put("files", "results/c1.json", value="0" * 64)
    ),
    "a receipt without its files": annex_json("equality.json", lambda d: d.pop("files")),
    "V1 not equal in its own entry": v1_not_equal,
}


@pytest.mark.parametrize("what", ANNEX_CHANGED)
def test_b4_the_recount_checks_the_whole_receipt(m, made, annexed, tmp_path, request, what):
    """5.6: the annex is made anew with its ``ANNEX.json`` after the change, so that only what it
    says can be refused: the whole equality receipt, and V1's own ``equal``."""
    from refute.core import seal

    core, _, kept = annexed
    top = restored(made, kept)
    staged = cache_test_dir("v0529-annex", request)
    ignored = shutil.ignore_patterns("ANNEX.json")
    shutil.copytree(made.dossier / "annexes/v1", staged, ignore=ignored)
    ANNEX_CHANGED[what](staged)
    remove_inside(made.root, made.dossier / "annexes")
    seal.add_annex(made.dossier, "v1", staged)
    annex = sha((made.dossier / "annexes/v1/ANNEX.json").read_bytes())
    code, receipt = recount(m, made, top, tmp_path, core, annex)
    assert code == 4 and receipt["verdict"] is None


def agreeing(case, change) -> None:
    """``change`` the four records at once, then bring every digest and the packaged verdict up to
    date: only what the records say of each other is left to be refused."""
    data = {name: case.read(name) for name in OUTPUTS}
    change(data)
    record = case.m.verdict.c1_verdict(
        data["c1.json"]["rows"],
        data["integrity.json"],
        data["verdicts.json"]["comparator_errors"],
        [r[0] for r in ROWS],
    )
    data["verdicts.json"]["verdicts"]["C1"] = record
    for name in ("c1.json", "integrity.json", "verdicts.json"):
        data["provenance.json"]["outputs"][name] = sha(dumps(data[name]))
    for name in OUTPUTS:
        (case.results / name).write_bytes(dumps(data[name]))


def row(data, k: int, **values) -> None:
    kept = {key: data["c1.json"]["rows"][k][key] for key in ("id", "predicate")}
    data["c1.json"]["rows"][k] = kept | values


def unverified_tree(data) -> None:
    """``tree_not_verified``, yet one input verified and the rows that read it completed."""
    data["verdicts.json"]["comparator_errors"] = {
        "inputs": "tree_not_verified",
        "integrity": "not_compared",
    }
    data["provenance.json"]["files_read"].pop(ONE)
    data["integrity.json"].update(checked=1, not_compared=1, pin_failures=0, unlisted=0)
    for k in (0, 1):  # the two rows that read ONE
        row(data, k, status="error", value=None, error_class="input_tree_not_verified")


CONTRADICTIONS = {
    "a fail with an integer it did not record": lambda d: row(
        d, 0, status="fail", value=None, value_type="int"
    ),
    "a completed row with an error token": lambda d: d["c1.json"]["rows"][0].update(
        error_class="evaluation"
    ),
    "an error token the comparator never writes": lambda d: row(
        d, 0, status="error", value=None, error_class="whatever"
    ),
    "an unverified tree with verified inputs": unverified_tree,
}


@pytest.mark.parametrize("what", CONTRADICTIONS)
def test_b5_a_package_whose_rows_or_errors_cannot_be_the_comparators(finished, request, what):
    case = copied(finished, cache_test_dir("v0529-case", request))
    assert case.problems()[0] == []
    agreeing(case, CONTRADICTIONS[what])
    problems, rebuilt = case.problems()
    assert problems and rebuilt is None


def test_b5_the_row_tokens_are_those_the_comparator_writes(m):
    """Every error token a row can hold, read from the calls of the comparator's own sources."""
    said: dict[str, set] = {"EvalError": set(), "InputError": set()}
    for name in ("compare/c1.py", "compare/run_c1.py", "inputs.py", "compare/bundle.py"):
        for n in ast.walk(ast.parse((BUNDLE / name).read_text(encoding="utf-8"))):
            kind = getattr(
                getattr(n, "func", None), "attr", getattr(getattr(n, "func", None), "id", "")
            )
            if isinstance(n, ast.Call) and kind in said and n.args:
                if isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str):
                    said[kind].add(n.args[0].value)
    reasons = said["InputError"] | {"unreadable"}  # ``run_c1.Source`` names an OSError so
    assert m.package.ROW_ERRORS == said["EvalError"] | {f"input_{r}" for r in reasons}


def test_b7_v1_in_another_effective_environment_did_not_run_as_c1(m, made, tmp_path):
    """OPEN-V0527, item 5: the same names with another value (here the executable search path) are
    another environment; and the command is the interpreter that ran."""
    made.fresh()
    env = dict(os.environ) | {"PATH": str(made.root) + os.pathsep + os.environ["PATH"]}
    core, annex = through(made, v1_env=env)
    before = [e for e in made.entries() if e["kind"] == "before"]
    assert {e["command"][0] for e in before} == {m.logger.shown(sys.executable, made.main)}
    code, receipt = recount(m, made, made.main / PHASE / "c1", tmp_path, core, annex)
    assert code == 4 and "the annex: V1 did not run as C1 did" in receipt["problems"]


def test_b8_the_private_records_carry_the_labels_and_v1_gives_no_outcome(m, made):
    made.fresh()
    through(made)
    records = {w: json.loads(made.after(w).read_text(encoding="utf-8")) for w in ("C1", "V1")}
    assert {k: records["C1"].get(k) for k in m.verdict.LABELS} == m.verdict.LABELS
    assert not {"outcome", "coverage"} & set(records["V1"]) and records["V1"]["equal"] is True
    made.fresh()
    assert logged(made, "C1", patch=NOT_COMPLETE["an exit code"]).returncode == 1
    record = json.loads(made.after("C1").read_text(encoding="utf-8"))
    assert record["outcome"] == "INCONCLUSIVE"
    assert {k: record.get(k) for k in m.verdict.LABELS} == m.verdict.LABELS


def test_b9_a_start_with_too_little_of_its_bound_left_begins_nothing(m, made):
    """Section 10: the bound counts from the logger's first line; a start that could not give the
    child most of it begins nothing, and its entry says how long the logger ran."""
    made.fresh()
    ran = logged(made, "C1", patch="logger.LOADED -= logger.BOUND")
    assert ran.returncode == 3 and "bound" in ran.stdout, ran.stdout + ran.stderr
    entries = made.entries()
    assert [(e["id"], e["kind"]) for e in entries] == [("C1", "prerequisite_failed")]
    assert entries[0]["whole_seconds"] >= m.logger.BOUND


# ------------------------------- v0.5.29: the fixes of F1 and F3 (step 2, under Amendment 1) and A3


@pytest.mark.parametrize("where", ["compare", "."])
def test_f1_a_junction_in_the_e4_clone_is_never_a_passing_lock_check(made, tmp_path, where):
    """F1 (b): a folder of the bundle in the clone of K made for E4 replaced by a junction to the
    same folder of another fresh clean clone of K, the one edit after the lock that it must detect.
    At V the lock check followed it and passed (step 2's JUnit); here it checks the clone it was
    started from, whose inventory refuses the junction."""
    e4 = made.fresh("e4")
    other = made.clone("c1")  # another fresh clean clone of K
    place = Path(os.path.abspath(e4 / FOLDER / where))
    remove_inside(made.root, place)
    link(Path(os.path.abspath(other / FOLDER / where)), place)
    out = tmp_path / "lock.json"
    try:
        ran = program(e4, "check_bundle.py", "lock", "--commit", made.commit,
                      "--frozen", made.frozen, "--out", out)  # fmt: skip
    finally:
        remove_inside(made.root, place)  # the junction only; its target is not followed
        made.clone("e4")
    receipt = json.loads(out.read_bytes())
    assert receipt["pass"] is False and ran.returncode == 1, (
        f"the lock check passed a clone whose {where} is a junction to another clone"
    )
    assert receipt["raw_bundle"]["result"] == ("UNREADABLE" if where == "." else "TAMPERED")


def test_f3_an_exact_list_with_an_integer_valued_float_leaves_a_complete_package(m, tmp_path):
    """F3 (b): an integer-valued float compared with ``exact`` inside a list; the comparator writes
    the row as ``error`` / ``not_recordable`` with its ``value_type``. At V its own package was
    refused (step 2's JUnit); here the package is complete and its verdict, rebuilt from the rows,
    is the comparator's ``INCONCLUSIVE``: the row stays an error."""
    row_five = ("R5", "[J('s1_summary.json', 'one'), 2]", "1", "exact", "[253, 2]")
    files = FILES | {ONE: json.dumps({"n": 12, "frac": 0.9961, "one": 253.0}).encode()}
    case = Case(m, tmp_path, files=files, rows=[*ROWS, row_five]).run()
    row = case.read("c1.json")["rows"][4]
    assert row["status"] == "error" and row["error_class"] == "not_recordable"
    assert row["value_type"] == "list" and row["value"] is None
    assert case.record()["verdict"] == "INCONCLUSIVE"
    problems, rebuilt = case.problems()
    assert problems == [], f"the comparator's own package is refused: {problems}"
    assert rebuilt == case.record()


@pytest.mark.parametrize("kind", ["", "int", "float", None, 3])
def test_f3_an_error_row_names_no_other_type_and_no_other_token(m, kind):
    """The F3 form only: ``not_recordable`` with the name of a type the evidence cannot hold."""
    want = {"predicate": "exact"}
    row = {"id": "R", "predicate": "exact", "value": None, "status": "error"}
    assert m.package.row_problem(row | {"error_class": "not_recordable"}, want) is None
    named = row | {"error_class": "not_recordable", "value_type": kind}
    assert m.package.row_problem(named, want) == "error"
    other = row | {"error_class": "evaluation", "value_type": "list"}
    assert m.package.row_problem(other, want) == "error"


def test_a3_the_dossiers_reproduction_command_names_this_bundle(m):
    """A3 of the charter review: the reproduction command the dossier prints is this bundle's."""
    assert f"python -I -B {FOLDER}/dossier.py reproduce" in m.dossier.README
    assert "v0.5.27" not in m.dossier.README
