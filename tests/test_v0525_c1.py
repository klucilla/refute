"""The audit, the evaluator, the input check and the recorder of v0.5.25, on synthetic operands.

Conditions C-09 (the one-to-one correspondence and the evaluator's numeric semantics), C-18 (the
inputs) and C-06 (each execution once). The script audited here is written by this file: no
expression or value of the author's is used beyond the definitions the audit itself states.

The audit tested is ``audit_b/audit_checks.py``, the one of the second attempt. ``audit/`` is the
first attempt's record. The controls ``test_hl*`` are those of the round review's findings HL-1 to
HL-6 (``docs/backlog/v0.5.25-round-review-findings.md``), and ``test_hm*`` those of the next round's
review (``docs/validation/v0.5.25/tools-hm/``). The ``test_a04*`` and ``test_a05*`` are those of the
external audit of 2026-12-12, and ``test_hn*`` those of that block's own review
(``docs/validation/v0.5.25/tools-hn/``). Some failed before the
corrections, and the others show what had to stay: the two folders say which is which. One compares
the manifest with E1's recorded table, and one reads the first attempt's entries of the run log.
"""

from __future__ import annotations

import csv
import glob
import hashlib
import importlib
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

BUNDLE = Path(__file__).resolve().parents[1] / "calibration" / "v0.5.25"
NAMES = ("grammar", "inputs", "audit_checks", "c1", "record")


@pytest.fixture
def mods(monkeypatch):
    folders = [BUNDLE, BUNDLE / "audit_b", BUNDLE / "compare", BUNDLE / "revalidation"]
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    monkeypatch.setattr(sys, "path", [*map(str, folders), *sys.path])
    for name in NAMES:
        monkeypatch.delitem(sys.modules, name, raising=False)
    yield {name: importlib.import_module(name) for name in NAMES}
    for name in NAMES:
        sys.modules.pop(name, None)


# ------------------------------------------------------------------------------- the evaluator


def context(mods, files):
    def source(rel):
        if rel not in files:
            raise mods["c1"].InputError("missing")
        return files[rel]

    return mods["c1"].Context(source)


def value(mods, expr, **files):
    texts = {f"selection/out/{k}.json": v.encode() for k, v in files.items() if k != "rows"}
    texts["candidates_final.csv"] = files.get("rows", "system,n_bodies\na,4\n").encode()
    return mods["c1"].evaluate(expr, context(mods, texts))


def error(mods, expr, **files):
    with pytest.raises(mods["c1"].EvalError) as got:
        value(mods, expr, **files)
    return got.value.args[0]


def test_values_come_from_the_named_file_field_and_index(mods):
    data = '{"a": {"b": [1, 2.5, "x"]}, "t": true, "n": null}'
    assert value(mods, "J('f.json', 'a', 'b', 1)", f=data) == 2.5
    assert value(mods, "J('f.json', 'a', 'b')[2]", f=data) == "x"
    assert value(mods, "len(J('f.json', 'a', 'b'))", f=data) == 3
    assert value(mods, "-J('f.json', 'a', 'b', 0) + 2**3", f=data) == 7


@pytest.mark.parametrize(
    "expr, token",
    [
        ("J('f.json', 'c')", "missing_key"),
        ("J('f.json', 'a', 5)", "missing_key"),
        ("J('f.json', 'a', 'b')", "bad_path"),
        ("J('g.json', 'a')", "input_missing"),
        ("J('../f.json', 'a')", "bad_file_name"),
        ("J('f.json', 't') + 1", "not_a_number"),
        ("J('f.json', 's') + 1", "not_a_number"),
        ("-J('f.json', 't')", "not_a_number"),
        ("1 / 0", "evaluation"),
        ("2 ** 99", "exponent"),
        ("1e200 * 1e200 * 1", "not_finite"),
        ("True", "bad_constant"),
        ("open('x')", "function"),
        ("[x for x in [1]]", "node"),
        ("1 +", "syntax"),
    ],
)
def test_malformed_or_missing_values_are_errors(mods, expr, token):
    assert error(mods, expr, f='{"a": [1, 2], "t": true, "s": "3"}') == token


def test_duplicate_fields_and_non_finite_values_are_refused(mods):
    assert error(mods, "J('f.json', 'a')", f='{"a": 1, "a": 2}') == "duplicate_field"
    assert error(mods, "J('f.json', 'b')", f='{"b": 1, "c": {"a": 1, "a": 1}}') == "duplicate_field"
    for text in ("NaN", "Infinity", "-Infinity"):
        assert error(mods, "J('f.json', 'a')", f=f'{{"a": {text}}}') == "not_finite"
    assert error(mods, "J('f.json', 'a')", f='{"a": ') == "input_bad_json"
    assert error(mods, "len(ROWS())", rows="system,system\na,b\n") == "duplicate_field"
    assert error(mods, "len(ROWS())", rows="system,n_bodies\na\n") == "bad_row"
    assert error(mods, "len(ROWS())", rows="system,n_bodies\na,4,5\n") == "bad_row"
    assert error(mods, "len(ROWS())", rows="") == "no_header"


def test_aggregations_at_their_bounds(mods):
    rows = "system,n_bodies\na,4\na,4\nb,5\nc,6\n"
    assert value(mods, "len(ROWS())", rows=rows) == 4
    assert value(mods, "distinct(ROWS(), 'system')", rows=rows) == 3
    assert value(mods, "distinct_ge(ROWS(), 'system', 'n_bodies', 5)", rows=rows) == 2
    assert value(mods, "distinct_ge(ROWS(), 'system', 'n_bodies', 7)", rows=rows) == 0
    assert error(mods, "distinct(ROWS(), 'other')", rows=rows) == "evaluation"
    assert error(mods, "distinct_ge(ROWS(), 'system', 'system', 5)", rows=rows) == "evaluation"
    by = '{"d": {"3": 5, "4": 209, "7": 1}, "e": {}, "s": [{"n": 2}, {"n": 3}], "z": []}'
    assert value(mods, "sum_lt(J('f.json', 'd'), 4)", f=by) == 5
    assert value(mods, "sum_lt(J('f.json', 'd'), 3)", f=by) == 0
    assert value(mods, "counts(J('f.json', 'd'))", f=by) == [209, 0, 0, 1]
    assert value(mods, "counts(J('f.json', 'e'))", f=by) == [0, 0, 0, 0]
    assert value(mods, "sum_key(J('f.json', 's'), 'n')", f=by) == 5
    assert value(mods, "sum_key(J('f.json', 'z'), 'n')", f=by) == 0
    assert error(mods, "sum_key(J('f.json', 's'), 'm')", f=by) == "evaluation"


@pytest.mark.parametrize(
    "found, predicate, printed, scale, ok",
    [
        (5, "exact", "5", "1", True),
        (5.0, "exact", "5", "1", True),  # the author's check compares by value too
        (5.0000001, "exact", "5", "1", False),
        (True, "exact", "1", "1", False),
        ("5", "exact", "5", "1", False),
        ("false", "exact", '"false"', "1", True),
        (False, "exact", '"false"', "1", False),
        ([209, 33], "exact", "[209, 33]", "1", True),
        ([33, 209], "exact", "[209, 33]", "1", False),
        ([209], "exact", "[209, 33]", "1", False),
        ([True, 33], "exact", "[1, 33]", "1", False),
        (0.25, "round:1", "0.3", "1", True),  # a tie goes away from zero, on both signs
        (-0.25, "round:1", "-0.3", "1", True),
        (0.25, "round:1", "0.2", "1", False),
        (0.24999999, "round:1", "0.2", "1", True),
        (2.5, "round:0", "3", "1", True),
        (-2.5, "round:0", "-3", "1", True),
        (1.005, "round:2", "1.01", "1", True),  # the written decimal, not its binary neighbour
        (0.9965, "round:1", "99.7", "100", True),
        (0.99649, "round:1", "99.6", "100", True),
        (0.9955, "round:1", "99.6", "100", True),
        (0.99549, "round:1", "99.6", "100", False),
        (8.4e-5, "sig:1", "8e-05", "1", True),
        (8.5e-5, "sig:1", "8e-05", "1", False),
        (7.5e-5, "sig:1", "8e-05", "1", True),
        (-8.4e-5, "sig:1", "8e-05", "1", False),
        (9.96, "sig:2", "10", "1", True),  # one digit more after the rounding
        (99.5, "sig:2", "100", "1", True),
        (9.94, "sig:2", "9.9", "1", True),
        (0, "sig:2", "0", "1", True),
        (0.04, "range:0.04:0.39", "[0.04, 0.39]", "1", True),
        (0.39, "range:0.04:0.39", "[0.04, 0.39]", "1", True),
        (0.0399999, "range:0.04:0.39", "[0.04, 0.39]", "1", False),
        (0.3900001, "range:0.04:0.39", "[0.04, 0.39]", "1", False),
        (-0.04, "range:-0.04:0.39", "[-0.04, 0.39]", "1", True),
        (741, "rel:0.05", "780", "1", True),
        (819, "rel:0.05", "780", "1", True),
        (740.9, "rel:0.05", "780", "1", False),
        (819.1, "rel:0.05", "780", "1", False),
        (-780, "rel:0.05", "780", "1", False),
    ],
)
def test_the_predicates(mods, found, predicate, printed, scale, ok):
    assert mods["c1"].check_predicate(found, predicate, printed, scale) is ok


@pytest.mark.parametrize(
    "found, predicate, printed, scale",
    [
        (float("nan"), "round:1", "1", "1"),
        (float("inf"), "rel:0.05", "1", "1"),
        (float("nan"), "exact", "1", "1"),
        (True, "round:0", "1", "1"),
        ("1", "sig:1", "1", "1"),
        ([1], "round:0", "1", "1"),
        (1, "exact", "1", "100"),
        (1, "rel:0.05", "1", "100"),
        (1, "near:1", "1", "1"),
        (1, "exact", "NaN", "1"),
        (1, "exact", "one", "1"),
    ],
)
def test_a_predicate_that_cannot_be_applied_is_an_error(mods, found, predicate, printed, scale):
    with pytest.raises(mods["c1"].EvalError):
        mods["c1"].check_predicate(found, predicate, printed, scale)


# ----------------------------------------------------------------------------------- the audit


def script_text(mods, body: str) -> str:
    a = mods["audit_checks"]
    head = "import csv\nimport json\nimport math\n\nFAILS = []\n"
    return head + a.CHECK_DEF + a.LOAD_DEF + a.COUNTS_DEF + a.ROWS_WITH + body


BODY = """
SEP = 114.0
PLX, MASS = 17.5, (2.0, 0.8)
dist = 1000 / PLX
s2, s3 = (load("s%d_summary.json" % i) for i in (2, 3))
below = sum(v for k, v in s2["by"].items() if int(k) < 4)


def period(sep, mass):
    '''A one-line function.'''
    return math.sqrt((sep * dist) ** 3 / mass)


check("records", 2333, s2["records"])
check("kinds", [209, 33, 1, 1], counts(s2["by"]))
check("pair list", [5, 7], [s2["kinds"][k] for k in ("x", "y")])
check("pairs", 252, s3["pairs"])
check("first pass", 253, s3["plan"]["pairs"])
check("kept", 0.996, s3["frac"], 0.0005)
check("strict", "false", s3["strict"])
check("distance", 57, dist, 0.01)
check("separation", 6450, SEP * dist, 0.001)
check("expected", 8e-5, s3["expected"], 0.05)
check("period", 780, period(1.5, MASS[0]), 0.05)
check("difference", True, 0.04 <= math.hypot(-1.5 - (-2.5), 0.1) <= 0.39)
check("none", 0, below)
check("systems", 35, len({r["system"] for r in rows if int(r["n_bodies"]) >= 5}))
check("chance", 5, sum(x["n"] for x in s3["shifts"]))
check("planted", 4120, s2["kept"] * 20)
check("types", [1065, 240], [s2["types"]["a"], s2["types"]["b"]])
"""
ROWS = [
    ("there are [2333] records", "J('s2_summary.json', 'records')", "1", "exact", "2333"),
    (
        "[209] with four, [33] with five, [one] with six and [one] with seven",
        "counts(J('s2_summary.json', 'by'))",
        "1",
        "exact",
        "[209, 33, 1, 1]",
    ),
    (
        "there are [5] and [7]",
        "[J('s2_summary.json', 'kinds', 'x'), J('s2_summary.json', 'kinds', 'y')]",
        "1",
        "exact",
        "[5, 7]",
    ),
    ("leaves [252] pairs", "J('s3_summary.json', 'pairs')", "1", "exact", "252"),
    ("kept [one] more pair", "J('s3_summary.json', 'plan', 'pairs')", "1", "rel:0.0", "253"),
    ("keeps [99.6%] of these", "J('s3_summary.json', 'frac')", "100", "round:1", "99.6"),
    ("it [fails] the rule", "J('s3_summary.json', 'strict')", "1", "exact", '"false"'),
    ("at [57] pc", "1000/17.5", "1", "round:0", "57"),
    ("which is [6450] au", "114.0*(1000/17.5)", "1", "rel:0.001", "6450"),
    ("the number is [8 × 10^−5]", "J('s3_summary.json', 'expected')", "1", "sig:1", "8e-05"),
    ("near [780] yr", "sqrt((1.5*(1000/17.5))**3/2.0)", "1", "rel:0.05", "780"),
    ("([0.04] to [0.39] over", "hypot(-1.5+2.5, 0.1)", "1", "range:0.04:0.39", "[0.04, 0.39]"),
    ("[none] is lost", "sum_lt(J('s2_summary.json', 'by'), 4)", "1", "exact", "0"),
    ("the [35] systems", "distinct_ge(ROWS(), 'system', 'n_bodies', 5)", "1", "exact", "35"),
    ("[5] by chance", "sum_key(J('s3_summary.json', 'shifts'), 'n')", "1", "exact", "5"),
    ("of the [4120] planted", "J('s2_summary.json', 'kept') * 20", "1", "rel:0.0", "4120"),
    (
        "[1065] of one type and [240] of the other",
        "[J('s2_summary.json', 'types', 'a'), J('s2_summary.json', 'types', 'b')]",
        "1",
        "exact",
        "[1065, 240]",
    ),
]
KINDS = {1: "list", 2: "list", 4: "relation:R03", 6: "word:false", 11: "range", 16: "list"}


def case(mods, body=BODY, rows=ROWS):
    source = script_text(mods, body)
    lines = [n for n, x in enumerate(source.split("\n"), 1) if x.startswith("check(")]
    manifest, specs = [], []
    for k, (marked, expr, scale, predicate, printed) in enumerate(rows):
        manifest.append(
            {
                "id": f"R{k:02d}",
                "check_line": str(lines[k] if k < len(lines) else 999),
                "page": "1",
                "printed_form": marked.replace("[", "").replace("]", ""),
                "expr": expr,
                "scale": scale,
                "predicate": predicate,
                "printed_value": printed,
                "note": "",
            }
        )
        spec = {"id": f"R{k:02d}", "kind": KINDS.get(k, "value"), "before": "", "basis": "why"}
        specs.append({**spec, "word": "fails" if k == 6 else "", "marked": marked})
    return source, manifest, specs


def audited(mods, *args):
    table, info = mods["audit_checks"].audit(*args)
    return {r["id"]: r for r in table}, info


def replaced(mods, old, new):
    """The audit after one change of the synthetic script."""
    assert BODY.count(old) == 1
    return audited(mods, *case(mods, BODY.replace(old, new)))


def unresolved(table) -> list[str]:
    return [k for k, r in table.items() if r["class"] == "unresolved"]


def test_every_row_is_resolved_and_classed(mods):
    table, info = audited(mods, *case(mods))
    assert {k: r["reason"] for k, r in table.items() if r["reason"]} == {}
    assert info["checks"] == len(table) == len(ROWS) and info["structure_problems"] == []
    assert all(r["expression_equal"] == "yes" and not r["manifest_change"] for r in table.values())
    steps = {k for k, r in table.items() if r["rule_step"] == "2"}
    # the relation and the integers that end in zeros
    assert steps == {"R04", "R08", "R10", "R15", "R16"}
    plain = {k for k, r in table.items() if r["class"] == "equivalent"}
    assert plain == {"R02", "R08", "R10", "R15", "R16"}  # the same expression and comparison
    differs = {k for k, r in table.items() if r["author_check_differs"] == "precision"}
    assert differs == {"R05", "R07", "R09"}
    assert "times 100" in table["R05"]["transformations"]
    assert table["R08"]["author_comparison"] == "abs(found - paper) <= 0.001 * abs(paper) + 1e-12"
    assert table["R00"]["source_of_predicate"] == "the printed token"
    assert table["R10"]["source_of_predicate"].startswith("the author's script, line ")


@pytest.mark.parametrize(
    "k, changes, named",
    [
        (4, {"printed_value": "1"}, "printed_value"),
        (5, {"predicate": "rel:0.0005", "scale": "1"}, "scale, predicate"),
        (8, {"predicate": "sig:3"}, "predicate"),
        (9, {"predicate": "sig:2"}, "predicate"),
        (7, {"predicate": "round:1"}, "predicate"),
        (0, {"printed_value": "2334"}, "printed_value"),
        (11, {"predicate": "range:0.04:0.4"}, "predicate"),
    ],
)
def test_a_row_that_differs_from_the_rule_is_named(mods, k, changes, named):
    source, manifest, specs = case(mods)
    right = dict(manifest[k])
    manifest[k].update(changes)
    table, _ = audited(mods, source, manifest, specs)
    row = table[f"R{k:02d}"]
    assert row["class"] != "unresolved" and row["manifest_change"].startswith(named)
    assert unresolved(table) == []
    fixed = {"scale": row["rule_scale"], "predicate": row["rule_predicate"]}
    assert fixed == {key: right[key] for key in fixed}
    assert json.loads(row["rule_value"]) == json.loads(right["printed_value"])


# ------------------------------------------------------------ the review's findings, HL-1 and HL-2


def test_hl1_the_authors_zero_tolerance_is_kept_where_the_rule_takes_the_authors_check(mods):
    source, manifest, specs = case(mods)
    for k in (4, 15):  # the relation, and an integer that ends in a zero
        manifest[k]["predicate"] = "exact"
    table, _ = audited(mods, source, manifest, specs)
    for name in ("R04", "R15"):
        assert (table[name]["rule_step"], table[name]["rule_predicate"]) == ("2", "rel:0.0"), name
        assert table[name]["manifest_change"] == "predicate", name
    # the author compares two lists with ==, which allows nothing
    assert (table["R16"]["rule_step"], table["R16"]["rule_predicate"]) == ("2", "exact")
    assert table["R16"]["author_comparison"] == "equality (paper == found)"


def test_hl1_a_count_records_what_the_authors_comparison_allows(mods):
    table, _ = audited(mods, *case(mods))
    small = {k for k, r in table.items() if r["author_check_differs"] == "1e-12"}
    assert small == {"R00", "R03", "R12", "R13", "R14"}  # numbers under ``exact``, by step 1
    for name in small:
        assert "1e-12" in table[name]["transformations"], name
        assert table[name]["class"] == "justified translation", name
        assert table[name]["author_comparison"].endswith("<= 0.0 * abs(paper) + 1e-12"), name


def test_hl1_the_two_predicates_at_the_boundary(mods):
    check = mods["c1"].check_predicate
    for found, by_author in ((253, True), (253.0000000000005, True), (253.000000000002, False)):
        assert check(found, "rel:0.0", "253", "1") is by_author, found
        assert check(found, "exact", "253", "1") is (found == 253), found


RECORD = BUNDLE.parents[1] / "docs" / "validation" / "v0.5.25" / "e1" / "table.csv"


def read_csv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_hl1_the_manifest_changes_in_three_predicates_only():
    """Against what E1's recorded table gives each row."""
    rows, changed = read_csv(BUNDLE / "c1_manifest.csv"), {}
    for row, given in zip(rows, read_csv(RECORD), strict=True):
        assert row["id"] == given["id"]
        for name, rule in (("expr", "rule_expression"), ("scale", "rule_scale")):
            assert row[name] == given[rule], row["id"]
        assert row["printed_value"] == given["rule_value"], row["id"]
        if row["predicate"] != given["rule_predicate"]:
            changed[row["id"]] = (given["rule_step"], given["rule_predicate"], row["predicate"])
    assert changed == {k: ("2", "exact", "rel:0.0") for k in ("C1-08", "C1-22", "C1-29")}
    digest = hashlib.sha256((BUNDLE / "c1_manifest.csv").read_bytes()).hexdigest()
    pins = json.loads((BUNDLE / "pins.json").read_text(encoding="utf-8"))
    assert pins["c1_manifest"]["sha256"] == digest


def test_hl2_a_tuple_is_not_a_list(mods):
    old = '[s2["kinds"][k] for k in ("x", "y")]'
    table, _ = replaced(mods, old, '(s2["kinds"]["x"], s2["kinds"]["y"])')
    assert unresolved(table) == ["R02"] and table["R02"]["reason"]
    table, _ = replaced(mods, old, '[s2["kinds"]["x"], s2["kinds"]["y"]]')
    assert unresolved(table) == []


@pytest.mark.parametrize(
    "old, new, rows",
    [  # the expected value is the same
        ('check("pairs", 252, s3["pairs"])', 'check("pairs", 252, s3["x"])', ["R03", "R04"]),
        ('253, s3["plan"]["pairs"])', '253, s3["pairs"] + 1)', ["R04"]),
        ('check("records", 2333, s2["records"])', 'check("records", 2333, 2333)', ["R00"]),
        ('s3["expected"], 0.05)', 's3["other"], 0.05)', ["R09"]),
        ("<= 0.39)", "<= 0.39)  # the same", []),
        ("math.hypot(-1.5", "math.hypot(-1.4", ["R11"]),
    ],
)
def test_hl2_a_check_replaced_by_another_one_is_unresolved(mods, old, new, rows):
    table, _ = replaced(mods, old, new)
    assert unresolved(table) == rows
    assert all(table[k]["reason"] for k in rows)


@pytest.mark.parametrize(
    "k, expr",
    [
        (4, "J('s3_summary.json', 'pairs') + 1"),
        (0, "J('s2_summary.json', 'record')"),
        (13, "distinct_ge(ROWS(), 'system', 'n_bodies', 4)"),
        (10, "sqrt((1.5*(1000/17.5))**3/0.8)"),
    ],
)
def test_hl2_a_row_with_another_expression_is_unresolved(mods, k, expr):
    source, manifest, specs = case(mods)
    manifest[k]["expr"] = expr
    table, _ = audited(mods, source, manifest, specs)
    assert unresolved(table) == [f"R{k:02d}"]
    assert table[f"R{k:02d}"]["expression_equal"] == "no"


def test_an_integer_is_a_count_or_a_rounded_value_as_the_author_compares_it(mods):
    source, manifest, specs = case(mods)
    for k, predicate, kept in (
        (7, "round:0", True),
        (7, "sig:2", True),
        (7, "sig:1", False),
        (7, "exact", False),  # the author allows 1%: the value is not a count
        (3, "exact", True),
        (3, "round:0", False),  # the author compares exactly: it is one
    ):
        rows = [dict(r) for r in manifest]
        rows[k]["predicate"] = predicate
        table, _ = audited(mods, source, rows, specs)
        assert (table[f"R{k:02d}"]["manifest_change"] == "") is kept, (k, predicate)


def test_missing_duplicate_and_substituted_checks(mods):
    source, manifest, specs = case(mods)
    all_rows = [r["id"] for r in manifest]
    last = 'check("types", [1065, 240], [s2["types"]["a"], s2["types"]["b"]])\n'
    table, info = audited(mods, source.replace(last, ""), manifest, specs)
    assert unresolved(table) == all_rows and info["structure_problems"]
    table, info = audited(mods, source + last, manifest, specs)
    assert unresolved(table) == all_rows and info["checks"] == len(manifest) + 1
    doubled = [dict(r) for r in manifest]
    doubled[1]["check_line"] = doubled[0]["check_line"]
    assert unresolved(audited(mods, source, doubled, specs)[0]) == all_rows
    assert unresolved(audited(mods, source, manifest[:-1], specs)[0]) == all_rows[:-1]
    swapped = [dict(r) for r in manifest]
    lines = [swapped[3]["check_line"], swapped[0]["check_line"]]
    swapped[0]["check_line"], swapped[3]["check_line"] = lines
    assert unresolved(audited(mods, source, swapped, specs)[0]) == all_rows
    table, _ = replaced(mods, 'check("pairs", 252, s3["pairs"])', 'check("pairs", 251, s3["x"])')
    assert unresolved(table) == ["R03", "R04"]  # its own row, and the row that depends on it


@pytest.mark.parametrize(
    "old, new",
    [
        ("below = sum", "under = sum"),
        ('s3["expected"], 0.05)', 's3[str("expected")], 0.05)'),
        ('s3["expected"], 0.05)', 's3["expected"], dist)'),
        ('s3["expected"], 0.05)', "max(1, 2), 0.05)"),
        ('s3["expected"], 0.05)', "math.log(2), 0.05)"),
        ('s3["expected"], 0.05)', 's3["expected"] if dist else 1, 0.05)'),
        ('s3["expected"], 0.05)', 's3["expected"], tol=0.05)'),
        ("int(k) < 4", "int(k) <= 4"),
        ('if int(r["n_bodies"]) >= 5', 'if r["n_bodies"] >= "5"'),
        ("return math.sqrt", "sep = sep + 1\n    return math.sqrt"),
        ("def period(sep, mass):", "def period(sep, mass=1.0):"),
        ("dist = 1000 / PLX", "dist = 1000 / PLX\ndist = 1000 / PLX"),
    ],
)
def test_a_construct_that_is_not_static_is_unresolved(mods, old, new):
    table, info = replaced(mods, old, new)
    assert unresolved(table) and info["checks"] == len(ROWS)
    assert all(table[k]["reason"] for k in unresolved(table))


@pytest.mark.parametrize(
    "addition",
    [
        "def check(label, paper, found, tol=0.0):\n    pass\n",
        "load = dict\n",
        "len = abs\n",
        "if SEP:\n    SEP = 1.0\n",
        "for i in range(3):\n    pass\n",
        "SEP += 1\n",
        "import numpy as math\n",
        "again = check\n",
        "check('x', 1, 1) or None\n",
        "s2['records'] = 1\n",
        "s2.update(records=1)\n",
        "other = s2.pop('records')\n",
        "print(s2.pop('records'))\n",
        "print(dist := 2)\n",
    ],
)
def test_a_script_whose_structure_is_not_the_one_read_resolves_no_row(mods, addition):
    source, manifest, specs = case(mods)
    table, info = audited(mods, source + addition, manifest, specs)
    assert len(unresolved(table)) == len(ROWS) and info["structure_problems"]


@pytest.mark.parametrize(
    "old, new",
    [
        ("<= tol * abs(paper) + 1e-12", "<= tol * abs(paper) + 1e-3"),
        ("ok = paper == found", "ok = True"),
        ('("4", "5", "6", "7")', '("7", "6", "5", "4")'),
        ('"selection/out/" + name', '"other/" + name'),
        ('open("candidates_final.csv"', 'open("candidates.csv"'),
    ],
)
def test_another_definition_than_the_one_read_resolves_no_row(mods, old, new):
    source, manifest, specs = case(mods)
    assert source.count(old) == 1
    table, _ = audited(mods, source.replace(old, new), manifest, specs)
    assert len(unresolved(table)) == len(ROWS)


@pytest.mark.parametrize(
    "k, marked",
    [
        (0, "there are [2334] records"),
        (1, "[209] with four, [33] with five, [one] with six and [two] with seven"),
        (4, "kept [two] more pair"),
        (5, "keeps [99.5%] of these"),
        (6, "it [meets] the rule"),
        (9, "the number is [8 × 10^5]"),
        (11, "([0.04] to [0.38] over"),
        (12, "[few] is lost"),
    ],
)
def test_tokens_that_are_not_the_authors_value_are_unresolved(mods, k, marked):
    source, manifest, specs = case(mods)
    specs[k]["marked"] = marked
    manifest[k]["printed_form"] = marked.replace("[", "").replace("]", "")
    table, _ = audited(mods, source, manifest, specs)
    assert unresolved(table) == [f"R{k:02d}"]


def test_nothing_of_the_script_runs(mods, tmp_path):
    source, manifest, specs = case(mods)
    mark = tmp_path / "ran"
    trap = f"open({str(mark)!r}, 'w').write('x')\n"
    table, _ = audited(mods, source + trap, manifest, specs)
    assert len(unresolved(table)) == len(ROWS) and not mark.exists()
    end = 'print("%d failed" % len(FAILS) if FAILS else "ok")\nsys.exit(1 if FAILS else 0)\n'
    table, _ = audited(mods, source + end, manifest, specs)
    assert unresolved(table) == []


# ---------------------------------------------------------------- the inputs, from a repository


def make_repo(path: Path, files: dict[str, bytes]) -> str:
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    for who in ("AUTHOR", "COMMITTER"):
        env |= {f"GIT_{who}_NAME": "synthetic", f"GIT_{who}_EMAIL": "synthetic@example.invalid"}
        env[f"GIT_{who}_DATE"] = "2026-12-12T00:00:00+0000"
    env |= {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}

    def git(*args, data=None):
        done = subprocess.run(
            ["git", *args], cwd=path, env=env, input=data, check=True, capture_output=True
        )
        return done.stdout.decode().strip()

    path.mkdir(parents=True)
    git("init", "-q")
    nested: dict = {}
    for rel, data in files.items():
        *folders, name = rel.split("/")
        node = nested
        for folder in folders:
            node = node.setdefault(folder, {})
        node[name] = data

    def tree(entries):
        lines = ""
        for name, x in sorted(entries.items()):
            if isinstance(x, dict):
                lines += f"040000 tree {tree(x)}\t{name}\n"
            else:
                lines += f"100644 blob {git('hash-object', '-w', '--stdin', data=x)}\t{name}\n"
        return git("mktree", data=lines.encode())

    return git("commit-tree", tree(nested), "-m", "x")


def blob_id(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def write_csv(path: Path, rows: list[dict]) -> None:
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def program_case(mods, tmp_path):
    source, manifest, specs = case(mods)
    script = source.encode()
    files = {"SHA256SUMS": b"", "check_paper_numbers.py": script, "candidates_final.csv": b"a\n1\n"}
    files |= {f"selection/out/s{n}_summary.json": b"{}" for n in (2, 3)}
    commit = make_repo(tmp_path / "repo", files)
    path, specs_path, pdf = tmp_path / "m.csv", tmp_path / "tokens.csv", tmp_path / "p.pdf"
    write_csv(path, manifest)
    write_csv(specs_path, specs)
    pdf.write_bytes(b"%PDF-1.5 synthetic")
    data = pdf.read_bytes()
    pins = {
        "author_commit": commit,
        "check_script": {"path": "check_paper_numbers.py", "blob": blob_id(script)},
        "c1_manifest": {"sha256": hashlib.sha256(path.read_bytes()).hexdigest()},
        "c1_expected_ids": [r["id"] for r in manifest],
        "preprint": {
            "bytes": len(data),
            "md5": hashlib.md5(data).hexdigest(),
            "sha256": hashlib.sha256(data).hexdigest(),
        },
    }
    return pins, tmp_path / "repo", pdf, path, specs_path


def test_the_audit_reads_only_the_pinned_script(mods, tmp_path):
    pins, repo, _, manifest, specs = program_case(mods, tmp_path)
    run, refused = mods["audit_checks"].run, mods["inputs"].InputError
    out = tmp_path / "e1"
    out.mkdir()
    summary = run(pins, repo, manifest, specs, out)
    assert (
        summary["manifest_changes"] == {}
        and summary["complete"]
        and summary["unresolved"] == []
        and summary["rows"] == len(ROWS)
    )
    with open(out / "table.csv", encoding="utf-8", newline="") as f:
        assert len(list(csv.DictReader(f))) == len(ROWS)
    for change in (
        {"check_script": {"path": "check_paper_numbers.py", "blob": "0" * 40}},
        {"check_script": {"path": "other.py", "blob": pins["check_script"]["blob"]}},
        {"author_commit": "1" * 40},
        {"c1_manifest": {"sha256": "0" * 64}},
        {"c1_expected_ids": pins["c1_expected_ids"][:-1]},
    ):
        with pytest.raises(refused):
            run({**pins, **change}, repo, manifest, specs, out)


def test_the_audit_program_never_overwrites(mods, tmp_path, capsys):
    pins, repo, _, manifest, _ = program_case(mods, tmp_path)
    (tmp_path / "pins.json").write_text(json.dumps(pins), encoding="utf-8")
    argv = ["--pins", str(tmp_path / "pins.json"), "--repo", str(repo)]
    argv += ["--manifest", str(manifest), "--out", str(tmp_path / "e1")]
    assert mods["audit_checks"].main(argv) == 1  # the bundle's marked forms are other rows
    assert "complete=False" in capsys.readouterr().out
    with pytest.raises(FileExistsError):
        mods["audit_checks"].main(argv)
    assert mods["audit_checks"].main(argv[:-2]) == 2


@pytest.mark.parametrize(
    "more, code", [({}, 0), ({"manifest_changes": {"R01": "predicate"}}, 1), ({"unresolved": 1}, 1)]
)
def test_hl1_an_audit_that_asks_for_another_manifest_does_not_pass(
    mods, tmp_path, monkeypatch, more, code
):
    """The manifest is an approved input of the second attempt: no correction comes after it."""
    done = {"complete": True, "error": None, "unresolved": [], "manifest_changes": {}}
    if more.get("unresolved"):
        more = {"unresolved": ["R01"]}
    monkeypatch.setattr(mods["audit_checks"], "run", lambda *_: done | more)
    (tmp_path / "pins.json").write_text("{}", encoding="utf-8")
    argv = ["--pins", str(tmp_path / "pins.json"), "--repo", "R", "--manifest", "M"]
    assert mods["audit_checks"].main([*argv, "--out", str(tmp_path / "e1")]) == code


def test_the_input_check_passes_and_fails_closed(mods, tmp_path):
    pins, repo, pdf, manifest, _ = program_case(mods, tmp_path)
    check = mods["inputs"].check
    record = check(pins, repo, pdf, manifest)
    assert record["pass"], record
    assert "selection/out/s3_summary.json" in record["c1_inputs"]
    assert not check(pins, repo, tmp_path / "absent.pdf", manifest)["pass"]
    assert not check({**pins, "author_commit": "1" * 40}, repo, pdf, manifest)["pass"]
    script = {**pins["check_script"], "blob": "0" * 40}
    assert not check({**pins, "check_script": script}, repo, pdf, manifest)["pass"]
    for field in ("bytes", "md5", "sha256"):
        other = {**pins["preprint"], field: 1 if field == "bytes" else "0"}
        assert not check({**pins, "preprint": other}, repo, pdf, manifest)["pass"], field
    manifest.write_bytes(manifest.read_bytes() + b"\n")
    assert not check(pins, repo, pdf, manifest)["pass"]


def test_places_that_are_not_local_are_refused(mods, tmp_path):
    pins, repo, pdf, manifest, _ = program_case(mods, tmp_path)
    inputs = mods["inputs"]
    for place in ("//host/share/repo", "\\\\host\\share\\repo", "https://example.invalid/r"):
        with pytest.raises(inputs.InputError) as got:
            inputs.local(place)
        assert got.value.args == ("not_local",)
    info = repo / ".git" / "objects" / "info"
    info.mkdir(exist_ok=True)
    (info / "alternates").write_text(str(tmp_path), encoding="utf-8")
    record = inputs.check(pins, repo, pdf, manifest)
    assert not record["pass"] and record["error"] == "alternate_objects"


# --------------------------------------------------------------------------------- the recorder


def executed(which, **other):
    """The two entries of an execution that completed, with everything the recorder measured."""
    after = {"id": which, "kind": "after", "exit_code": 0, "interrupted": None, "folder_bytes": 10}
    after |= {"process_tree_cpu_seconds": 2.0, "disk": {"phase_folder_bytes": 10}}
    parts = {"outputs_and_temporary_files": 1, "phase_folder_now": 1, "fixed_inputs": 1}
    return [{"id": which, "kind": "before", "disk": {"made_of_bytes": parts}}, after | other]


def first_attempt(**other):
    """E1, E2 and E3 as they ran: E3's exit code was 1. ``other`` changes E2's after-entry."""
    return [*executed("E1"), *executed("E2", **other), *executed("E3", exit_code=1)]


def test_each_execution_of_the_attempt_runs_once_and_in_order(mods):
    refusal = mods["record"].refusal
    first, (before, done) = first_attempt(), executed("E1b")
    assert list(mods["record"].EXECUTIONS) == ["E1b", "E2b", "E3b"]
    assert refusal("E1b", first) is None  # the first attempt's entries stay and stop nothing
    assert refusal("E1b", [{"id": "dev-read-1", "kind": "note"}]) is None
    assert refusal("E1b", [before])  # an abandoned attempt counts
    assert refusal("E1b", [before, done])
    assert refusal("E2b", first) and refusal("E3b", [*first, before, done])
    assert refusal("E2b", [*first, before, done]) is None
    assert refusal("E2b", executed("E1b", exit_code=1))
    assert refusal("E2b", executed("E1b", process_tree_cpu_seconds=1700.0))
    assert refusal("E3b", [before, done, *executed("E2b")]) is None


def test_the_commands_are_the_conditions(mods):
    """The same commands as the first attempt's, except for the folder of the new audit."""
    path = BUNDLE.parents[1] / "docs" / "plans" / "v0.5.25-conditions-r2.md"
    text = path.read_text(encoding="utf-8")
    for which, (command, _) in mods["record"].EXECUTIONS.items():
        shown = " ".join(command).replace("{R}", "R").replace("{F}", "F")
        row = next(x for x in text.split("\n") if x.startswith(f"| **{which[:2]}**"))
        assert f"`{shown.replace('audit_b/', 'audit/')}`" in row


CALL = """
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
import record
from pathlib import Path
record.MASK = 1
exec(sys.argv[4])
more = ["12345"] if record.run.__code__.co_varnames[2] == "approval" else []
sys.exit(record.run(sys.argv[2], Path(sys.argv[3]), *more))
"""


def recorded(mods, tmp_path, which, later=False, no_pdf=False, patch="", pages=None):
    """One execution of the recorder, as a program, in a clone of a synthetic checkout. ``pages``:
    the preprint, the manifest, the marked forms and their pins, for the page check."""
    name = next(x for x in mods["record"].EXECUTIONS if x.startswith(which))
    pins, repo, pdf, manifest, specs = program_case(mods, tmp_path)
    if pages:
        pdf, manifest, specs = pages[:3]
        pins |= pages[3]
    main, bundle = tmp_path / "main", tmp_path / "main" / "calibration" / "v0.5.25"
    for path in sorted(BUNDLE.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts:
            (bundle / path.relative_to(BUNDLE)).parent.mkdir(parents=True, exist_ok=True)
            (bundle / path.relative_to(BUNDLE)).write_bytes(path.read_bytes())
    (bundle / "pins.json").write_text(json.dumps(pins), encoding="utf-8")
    (bundle / "c1_manifest.csv").write_bytes(manifest.read_bytes())
    (bundle / "revalidation" / "tokens.csv").write_bytes(specs.read_bytes())
    log = main / mods["record"].LOG
    log.parent.mkdir(parents=True)
    past = []
    for earlier in mods["record"].EXECUTIONS:
        if earlier == name:
            break
        past += executed(earlier)
    log.write_bytes("".join(json.dumps(x) + "\n" for x in past).encode())
    (main / ".gitignore").write_text(".cache/\n", encoding="utf-8")
    cached = main / mods["record"].REPO
    cached.parent.mkdir(parents=True)
    repo.rename(cached)
    (main / mods["record"].PDF).parent.mkdir(parents=True)
    pdf.rename(main / mods["record"].PDF)

    def git(*args, at=main):
        who = ["-c", "user.name=synthetic", "-c", "user.email=synthetic@example.invalid"]
        flags = [*who, "-c", "core.autocrlf=false", "-c", "commit.gpgsign=false"]
        done = subprocess.run(["git", *flags, *args], cwd=at, check=True, capture_output=True)
        return done.stdout.decode().strip()

    def commit():
        git("add", "-A")
        git("commit", "-q", "--allow-empty", "-m", "x")
        git("update-ref", "refs/remotes/origin/main", "HEAD")
        return git("rev-parse", "HEAD")

    git("init", "-q")
    tip = commit()
    clone = main / ".cache" / "v0525" / "clone"
    clone.parent.mkdir(parents=True)
    git("clone", "-q", "--no-local", str(main), str(clone))
    if later:
        commit()
    if no_pdf:
        (main / mods["record"].PDF).unlink()
    program = [sys.executable, "-I", "-B", "-c", CALL, str(clone / "calibration" / "v0.5.25")]
    ran = subprocess.run([*program, name, str(main), patch], capture_output=True, text=True)
    entries = [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines()][len(past) :]
    return ran, entries, clone / "calibration" / "v0.5.25", tip


windows = pytest.mark.skipif(os.name != "nt", reason="the recorder measures with a job object")


@windows
def test_hl5_the_entries_hold_the_inputs_the_disk_and_the_admission(mods, tmp_path):
    ran, (before, after), folder, tip = recorded(mods, tmp_path, "E2")
    assert ran.returncode == 0 and before["commit"] == tip, ran.stderr
    # every input the execution reads and that its own output lists, by SHA-256, before it starts
    listed = json.loads((folder / "inputs.json").read_text(encoding="utf-8"))["c1_inputs"]
    given = {k.rpartition(" ")[2]: v for k, v in before["inputs_sha256"].items()}
    assert listed and {k: given.get(k) for k in listed} == listed
    assert {"check_paper_numbers.py", mods["record"].PDF} <= set(given)
    disk = before.get("disk", {})
    parts = disk.get("made_of_bytes", {})
    assert parts and sum(parts.values()) == disk["sum_bytes"] <= disk["bound_bytes"]
    assert disk["bound_bytes"] <= disk["cap_bytes"]
    assert after["disk"]["phase_folder_bytes"] >= parts["phase_folder_now"] > 0
    admission = before.get("admission", {})
    assert admission["cpu_seconds_used"] == 2.0 and admission["cap_cpu_seconds"] == 1800
    assert admission["cpu_seconds_used"] + admission["cpu_seconds_allowed_here"] <= 1800


@windows
def test_hl5_the_cpu_time_of_the_first_steps_is_counted(mods, tmp_path):
    _, (_, after), _, _ = recorded(mods, tmp_path, "E2")
    first = after.get("cpu_seconds_before_the_job_object")
    assert first is not None and 0 <= first <= after["process_tree_cpu_seconds"]


@windows
def test_hl5_each_execution_records_what_it_reads(mods, tmp_path):
    ran, (before, after), folder, _ = recorded(mods, tmp_path, "E1")
    assert ran.returncode == 0 and after["exit_code"] == 0, ran.stderr
    given = {k.rpartition(" ")[2] for k in before["inputs_sha256"]}
    assert given == {"check_paper_numbers.py", mods["record"].PDF}
    assert before.get("approval") == "12345"
    assert (
        after["outputs_sha256"]["e1/table.csv"]
        == hashlib.sha256((folder / "e1" / "table.csv").read_bytes()).hexdigest()
    )


@windows
def test_a_later_commit_on_main_does_not_stop_the_approved_one(mods, tmp_path):
    ran, entries, _, tip = recorded(mods, tmp_path, "E2", later=True)
    assert ran.returncode == 0, ran.stdout
    assert [e["commit"] for e in entries] == [tip, tip]


@pytest.mark.skipif(os.name != "nt", reason="the job object is a Windows one")
def test_the_recorder_measures_its_process_tree():
    code = (
        f"import sys; sys.path.insert(0, {str(BUNDLE)!r}); sys.dont_write_bytecode = True\n"
        "import record, subprocess\n"
        "record.MASK = 1\n"
        "job = record.Job()\n"
        "start = job.cpu_seconds()\n"
        "subprocess.run([sys.executable, '-I', '-c', 'sum(range(2 * 10**7))'], check=True)\n"
        "state = job.state()\n"
        "print(job.cpu_seconds() - start > 0.1, state['affinity_mask'], state['priority'])\n"
    )
    done = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True)
    assert done.stdout.split() == ["True", "0x1", "BelowNormal"], done.stderr


# ------------------------------------------------- the round review of block HM, findings 1 to 4


@windows
def test_hm1_an_execution_that_cannot_read_an_input_is_in_the_log(mods, tmp_path):
    ran, entries, folder, _ = recorded(mods, tmp_path, "E2", no_pdf=True)
    assert [e["kind"] for e in entries] == ["before", "after"], ran.stderr
    before, after = entries
    assert len(before["inputs_sha256"]) > 2  # what was read before the failure
    assert before["interrupted"] == after["interrupted"] == "reading the inputs: FileNotFoundError"
    assert after["exit_code"] is None and ran.returncode == 1
    assert after["process_tree_cpu_seconds"] > 0 and not (folder / "inputs.json").exists()
    earlier = executed("E1b")
    assert mods["record"].refusal("E2b", earlier + entries)  # it counts: no second start
    assert mods["record"].refusal("E3b", earlier + entries)


@windows
def test_hm1_an_input_that_is_not_in_the_commit_is_recorded_as_absent(mods, tmp_path):
    patch = "record.inputs.c1_files = lambda _: ['selection/out/absent.json']"
    _, (before, after), _, _ = recorded(mods, tmp_path, "E2", patch=patch)
    given = {k.rpartition(" ")[2]: v for k, v in before["inputs_sha256"].items()}
    assert given["selection/out/absent.json"] is None and given["SHA256SUMS"]
    assert before["interrupted"] is None and after["exit_code"] == 0


@windows
def test_hm2_the_disk_parts_hold_the_fixed_inputs_and_the_bound_is_compared(mods, tmp_path):
    _, (before, _), folder, _ = recorded(mods, tmp_path, "E2")
    disk, inputs = before["disk"], folder.parents[3] / "v0522" / "inputs"
    real = sum(p.stat().st_size for p in inputs.rglob("*") if p.is_file())
    assert disk["made_of_bytes"].get("fixed_inputs") == real > 0
    assert disk["within_bound"] is True


@windows
def test_hm2_a_sum_over_the_bound_is_shown_and_the_folder_counts_temporary_files(mods, tmp_path):
    patch = "record.PEAK_DISK_BOUND = 10; record.FOLDER_BYTES = 10"
    _, (before, after), _, _ = recorded(mods, tmp_path, "E2", patch=patch)
    assert before["disk"]["within_bound"] is False
    assert after["exit_code"] == 0  # it is a measurement: nothing is stopped by it
    assert after["over_a_declared_limit"] == ["folder"]


BOOM = """
whole = record.files_under
def files_under(path):
    if path.name == "inputs.json":
        raise PermissionError
    return whole(path)
record.files_under = files_under
"""


@windows
@pytest.mark.parametrize(
    "patch, why",
    [
        (BOOM, "measuring the outputs: PermissionError"),
        ("def f(self): raise OSError\nrecord.Job.cpu_seconds = f", "measuring the CPU time"),
    ],
)
def test_hm3_a_measurement_that_fails_leaves_an_after_entry(mods, tmp_path, patch, why):
    ran, entries, _, _ = recorded(mods, tmp_path, "E2", patch=patch)
    assert [e["kind"] for e in entries] == ["before", "after"], ran.stderr
    assert entries[1]["interrupted"].startswith(why) and ran.returncode == 1
    earlier = executed("E1b")
    assert mods["record"].refusal("E3b", earlier + entries)  # the exit code alone is not enough


def test_hm3_the_job_object_comes_before_every_read(mods, tmp_path, monkeypatch):
    record, seen = mods["record"], []
    real = record.git
    monkeypatch.setattr(record, "Job", lambda: seen.append("job"))
    monkeypatch.setattr(record, "entries", lambda log: seen.append("log") or [])
    monkeypatch.setattr(record, "git", lambda *a: seen.append("git") or real(*a))
    more = ["1"] if record.run.__code__.co_varnames[2] == "approval" else []
    assert record.run("E3b", tmp_path, *more) == 3  # refused: there is no E1b
    assert seen[0] == "job" and {"log", "git"} <= set(seen)


def test_hm4_the_range_row_shows_the_authors_numeric_comparison(mods):
    table, _ = audited(mods, *case(mods))
    row = table["R11"]
    assert row["author_comparison"] == "abs(found - paper) <= 0.0 * abs(paper) + 1e-12"
    assert "True and False" in row["transformations"] and row["author_check_differs"] == "no"
    assert table["R06"]["author_comparison"] == "equality (paper == found)"


# ------------------------------------- the external audit, A05: what is not measured is not zero


@pytest.mark.parametrize("cpu", [None, "absent", "2.0", True, float("nan"), float("inf"), -1.0])
def test_a05_cpu_time_that_is_not_a_measurement_is_a_stop(mods, cpu):
    past = first_attempt(process_tree_cpu_seconds=cpu)
    if cpu == "absent":
        del past[3]["process_tree_cpu_seconds"]
    reason = mods["record"].refusal("E1b", past)
    assert reason is not None and "E2" in reason and "unknown" in reason


@pytest.mark.parametrize("cpu", [None, "absent"])
def test_a05_cpu_time_that_is_not_known_is_not_counted_as_zero(mods, cpu):
    past = first_attempt(process_tree_cpu_seconds=cpu)
    if cpu == "absent":
        del past[3]["process_tree_cpu_seconds"]
    assert mods["record"].cpu_used(first_attempt()) == 6.0
    assert mods["record"].cpu_used(past) is None


@pytest.mark.parametrize(
    "other",
    [
        {"folder_bytes": None},
        {"disk": {"phase_folder_bytes": None}},
        {"disk": None},
        {"folder_bytes": None, "over_a_declared_limit": ["folder"]},
    ],
)
def test_a05_a_disk_use_that_was_not_measured_is_a_stop(mods, other):
    """Also with exit code 0, no interruption and a CPU time: the audit's third scenario."""
    reason = mods["record"].refusal("E2b", executed("E1b", **other))
    assert reason is not None and "E1b" in reason and "unknown" in reason


@pytest.mark.parametrize("which", ["E1", "E2", "E3"])
def test_a05_an_execution_with_no_after_entry_was_interrupted(mods, which):
    past = [e for e in first_attempt() if (e["id"], e["kind"]) != (which, "after")]
    reason = mods["record"].refusal("E1b", past)
    assert reason is not None and which in reason and "interrupted" in reason


def test_a05_an_interruption_of_the_first_attempt_is_a_stop(mods):
    reason = mods["record"].refusal("E1b", first_attempt(interrupted="time"))
    assert reason is not None and "E2" in reason and "interrupted" in reason


@pytest.mark.parametrize("which", [1, 2, 3])
def test_a05_entries_that_are_not_one_pair_are_a_stop(mods, which):
    """An after-entry twice, a before-entry twice, an after-entry alone."""
    past = first_attempt()
    past = {1: [*past, past[3]], 2: [past[2], *past], 3: past[:2] + past[3:]}[which]
    reason = mods["record"].refusal("E1b", past)
    assert reason is not None and "E2" in reason and "unknown" in reason


def test_a05_a_known_use_over_a_limit_is_no_stop(mods):
    """OPEN-V0525, item 10: an overrun found afterwards is an erratum, and not an unknown use."""
    past = executed("E1b", over_a_declared_limit=["folder"], folder_bytes=200_000_000)
    assert mods["record"].refusal("E2b", past) is None


def test_a05_the_first_attempts_own_entries_stop_nothing(mods):
    record = mods["record"]
    past = record.entries(BUNDLE.parents[1] / record.LOG)
    past = [e for e in past if e["id"] not in record.EXECUTIONS]
    assert {"E1", "E2", "E3"} <= {e["id"] for e in past}
    assert record.refusal("E1b", past) is None
    assert 5 < record.cpu_used(past) < 6


def a_tree(tmp_path: Path) -> Path:
    top = tmp_path / "top"
    (top / "a" / "b").mkdir(parents=True)
    (top / "a" / "b" / "deep").write_bytes(b"12345")
    (top / "a" / "empty").write_bytes(b"")
    (top / "one").write_bytes(b"1")
    return top


def test_a05_the_files_of_a_folder_and_their_sizes(mods, tmp_path):
    top, files_under = a_tree(tmp_path), mods["record"].files_under
    assert files_under(top) == {"top/a/b/deep": 5, "top/a/empty": 0, "top/one": 1}
    assert files_under(top / "one") == {"one": 1}
    assert mods["record"].folder_bytes(top) == 6


def test_a05_a_folder_that_cannot_be_read_is_an_error(mods, tmp_path, monkeypatch):
    top, real = a_tree(tmp_path), os.scandir

    def scandir(path="."):
        if os.path.basename(os.fspath(path)) == "b":
            raise PermissionError("synthetic")
        return real(path)

    monkeypatch.setattr(os, "scandir", scandir)
    if hasattr(getattr(glob, "_StringGlobber", None), "scandir"):  # pathlib's own, Python 3.13
        monkeypatch.setattr(glob._StringGlobber, "scandir", staticmethod(scandir))
    with pytest.raises(PermissionError):
        mods["record"].folder_bytes(top)


def test_a05_a_folder_that_is_not_there_is_an_error(mods, tmp_path):
    with pytest.raises(FileNotFoundError):
        mods["record"].folder_bytes(tmp_path / "absent")


@pytest.mark.skipif(os.name != "nt", reason="a junction is a Windows link")
def test_a05_a_link_is_not_followed(mods, tmp_path):
    import _winapi

    top, other = a_tree(tmp_path), tmp_path / "other"
    other.mkdir()
    (other / "elsewhere").write_bytes(b"123456789")
    _winapi.CreateJunction(str(other), str(top / "link"))
    assert mods["record"].folder_bytes(top) == 6


NO_INPUTS = """
whole = record.folder_bytes
def folder_bytes(path):
    if path.name == "inputs":
        raise PermissionError
    return whole(path)
record.folder_bytes = folder_bytes
"""


@windows
def test_a05_a_disk_part_that_cannot_be_measured_is_null_and_stops(mods, tmp_path):
    ran, (before, after), folder, _ = recorded(mods, tmp_path, "E2", patch=NO_INPUTS)
    disk = before["disk"]
    assert disk["made_of_bytes"]["phase_folder_now"] > 0
    assert disk["made_of_bytes"].get("fixed_inputs", "absent") is None
    assert disk["sum_bytes"] is None and disk["within_bound"] is None  # never a partial sum
    assert before["interrupted"] and after["exit_code"] is None and ran.returncode == 1
    assert not (folder / "inputs.json").exists()
    assert mods["record"].refusal("E3b", [*executed("E1b"), before, after])


@windows
def test_a05_the_entries_say_what_is_known(mods, tmp_path):
    _, (before, after), _, _ = recorded(mods, tmp_path, "E2")
    assert before["admission"].get("earlier_executions") == {"E1b": "known"}
    assert after.get("consumption") == "known" and after["not_measured"] == []


@windows
@pytest.mark.parametrize(
    "patch, unknown",
    [
        (BOOM, ["the outputs", "the phase folder"]),
        ("def f(self): raise OSError\nrecord.Job.cpu_seconds = f", ["the CPU time"]),
    ],
)
def test_a05_a_failed_measurement_is_unknown_and_never_a_number(mods, tmp_path, patch, unknown):
    ran, (before, after), _, _ = recorded(mods, tmp_path, "E2", patch=patch)
    assert after.get("consumption") == "unknown" and ran.returncode == 1
    assert [x.partition(":")[0] for x in after["not_measured"]] == unknown
    if "the CPU time" in unknown:
        assert after["process_tree_cpu_seconds"] is None and after["outputs_bytes"]
    else:
        assert after["outputs_bytes"] is None and after["folder_bytes"] is None
        assert after["disk"]["phase_folder_bytes"] is None
    reason = mods["record"].refusal("E3b", [*executed("E1b"), before, after])
    assert "E2b" in reason and "unknown" in reason


@windows
def test_a05_an_execution_that_did_not_start_was_interrupted(mods, tmp_path):
    _, (_, after), _, _ = recorded(mods, tmp_path, "E2", no_pdf=True)
    assert after.get("consumption") == "interrupted" and after["not_measured"] == []


# ------------------------------------ the external audit, A04: what is hashed is what is used


class Swapped(type(Path())):
    """A path whose file is another one after its first whole reading."""

    def read_bytes(self):
        data = Path(self).read_bytes()
        Path(self).write_bytes(self.later)
        return data


def swapped(path: Path, later: bytes) -> Path:
    out = Swapped(path)
    out.later = later
    return out


def test_a04_the_audit_uses_the_manifest_it_hashed(mods, tmp_path):
    pins, repo, _, manifest, specs = program_case(mods, tmp_path)
    with open(manifest, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        row["predicate"] = "abs:99"
    write_csv(tmp_path / "other.csv", rows)
    given = swapped(manifest, (tmp_path / "other.csv").read_bytes())
    out = tmp_path / "e1"
    out.mkdir()
    summary = mods["audit_checks"].run(pins, repo, given, specs, out)
    assert manifest.read_bytes() == given.later  # the file did change after the first reading
    with open(out / "table.csv", encoding="utf-8", newline="") as f:
        assert not [r["id"] for r in csv.DictReader(f) if r["refute_predicate"] == "abs:99"]
    assert summary["manifest_changes"] == {} and summary["unresolved"] == []
    assert summary["manifest_sha256"] == pins["c1_manifest"]["sha256"]


def test_a04_the_audit_records_every_input_it_read(mods, tmp_path):
    pins, repo, _, manifest, specs = program_case(mods, tmp_path)
    out = tmp_path / "e1"
    out.mkdir()
    summary = mods["audit_checks"].run(pins, repo, manifest, specs, out)
    assert summary.get("tokens_sha256") == hashlib.sha256(specs.read_bytes()).hexdigest()
    table = hashlib.sha256((out / "table.csv").read_bytes()).hexdigest()
    assert summary["table_sha256"] == table
    (tmp_path / "pins.json").write_text(json.dumps(pins), encoding="utf-8")
    argv = ["--pins", str(tmp_path / "pins.json"), "--repo", str(repo)]
    mods["audit_checks"].main([*argv, "--manifest", str(manifest), "--out", str(tmp_path / "x")])
    written = json.loads((tmp_path / "x" / "summary.json").read_text(encoding="utf-8"))
    digest = hashlib.sha256((tmp_path / "pins.json").read_bytes()).hexdigest()
    assert written.get("pins_sha256") == digest


def test_a04_the_input_check_names_the_files_of_the_manifest_it_hashed(mods, tmp_path, monkeypatch):
    """The manifest given is not the pinned one, and the pinned one takes its place after the
    first reading: the check may not pass with the files of the one and the hash of the other."""
    pins, repo, pdf, manifest, _ = program_case(mods, tmp_path)
    pinned, real = manifest.read_bytes(), mods["inputs"].c1_files
    manifest.write_bytes(b"\n".join(pinned.split(b"\n")[:2]) + b"\n")

    def c1_files(given):
        names = real(given)
        manifest.write_bytes(pinned)
        return names

    monkeypatch.setattr(mods["inputs"], "c1_files", c1_files)
    record = mods["inputs"].check(pins, repo, pdf, manifest)
    assert manifest.read_bytes() == pinned
    assert not record["manifest_ok"] and not record["pass"]


SWAP = """
whole = record.folder_bytes
def folder_bytes(path):
    manifest = Path(sys.argv[1]) / "c1_manifest.csv"
    manifest.write_bytes(b"\\n".join(manifest.read_bytes().split(b"\\n")[:2]) + b"\\n")
    return whole(path)
record.folder_bytes = folder_bytes
"""


@windows
def test_a04_the_recorder_lists_the_files_of_the_manifest_it_hashed(mods, tmp_path):
    _, (before, _), folder, _ = recorded(mods, tmp_path, "E2", patch=SWAP)
    with open(tmp_path / "main/calibration/v0.5.25/c1_manifest.csv", "rb") as f:
        approved = f.read()
    assert (folder / "c1_manifest.csv").read_bytes() != approved
    digest = hashlib.sha256(approved).hexdigest()
    assert before["bundle_sha256"]["c1_manifest.csv"] == digest
    given = {k.rpartition(" ")[2] for k in before["inputs_sha256"]}
    assert {f"selection/out/s{n}_summary.json" for n in (2, 3)} <= given


# ------------------------------------------------- the round review of block HN, findings 1 to 5


@windows
def test_hn1_a_failed_preparation_comes_before_any_input_is_read(mods, tmp_path):
    """An empty ``tmp`` is invisible to git, so the clone is clean, and it cannot be made again."""
    patch = (
        "(Path(sys.argv[1]) / 'tmp').mkdir()\n"
        "def read_inputs(*a): print('an input was read')\n"
        "record.read_inputs = read_inputs"
    )
    ran, entries, _, _ = recorded(mods, tmp_path, "E2", patch=patch)
    assert ran.returncode == 1 and "FileExistsError" in ran.stderr and entries == []
    assert "an input was read" not in ran.stdout


@windows
def test_hn1_a_log_that_cannot_be_written_comes_before_any_input_is_read(mods, tmp_path):
    patch = (
        "import os; os.chmod(Path(sys.argv[3]) / record.LOG, 0o444)\n"
        "def read_inputs(*a): print('an input was read')\n"
        "record.read_inputs = read_inputs"
    )
    ran, entries, _, _ = recorded(mods, tmp_path, "E2", patch=patch)
    (tmp_path / "main" / mods["record"].LOG).chmod(0o666)
    assert ran.returncode == 1 and "PermissionError" in ran.stderr and entries == []
    assert "an input was read" not in ran.stdout


CHANGED = """
whole = record.read_inputs
def read_inputs(*given):
    path = Path(sys.argv[1]) / NAME
    path.write_bytes(path.read_bytes().replace(b"\\n", b"\\r\\n"))
    return whole(*given)
record.read_inputs = read_inputs
"""


@windows
@pytest.mark.parametrize(
    "which, name", [("E1", "revalidation/tokens.csv"), ("E1", "pins.json"), ("E2", "pins.json")]
)
def test_hn2_an_input_that_is_not_the_recorded_one_is_a_stop(mods, tmp_path, which, name):
    """The same content with other line ends: the execution itself passes with it."""
    patch = CHANGED.replace("NAME", repr(name))
    if name == "pins.json":  # written on one line by the test: a blank at its end
        patch = patch.replace('.replace(b"\\n", b"\\r\\n")', ' + b" "')
    ran, (before, after), folder, _ = recorded(mods, tmp_path, which, patch=patch)
    used = hashlib.sha256((folder / name).read_bytes()).hexdigest()
    assert after["exit_code"] == 0 and before["bundle_sha256"][name] != used
    assert after.get("inputs_not_as_recorded") == [name]
    assert after["inputs_used_sha256"][name] == used
    assert after["interrupted"] and ran.returncode == 1


@windows
@pytest.mark.parametrize("which, number", [("E1", 4), ("E2", 6)])
def test_hn2_the_inputs_used_are_those_recorded(mods, tmp_path, which, number):
    ran, (before, after), _, _ = recorded(mods, tmp_path, which)
    given, used = before["bundle_sha256"] | before["inputs_sha256"], after["inputs_used_sha256"]
    assert len(used) >= number and {k: given[k] for k in used} == used
    assert after["inputs_not_as_recorded"] == [] and ran.returncode == 0, after


@pytest.mark.parametrize(
    "part", ["outputs_and_temporary_files", "phase_folder_now", "fixed_inputs"]
)
@pytest.mark.parametrize("how", ["null", "absent", "no disk"])
def test_hn3_a_disk_part_that_is_not_in_the_before_entry_is_a_stop(mods, part, how):
    before, after = executed("E1b")
    if how == "null":
        before["disk"]["made_of_bytes"][part] = None
    elif how == "absent":
        del before["disk"]["made_of_bytes"][part]
    else:
        del before["disk"]
    reason = mods["record"].refusal("E2b", [before, after])
    assert reason is not None and "E1b" in reason and "unknown" in reason


@windows
def test_hn2_the_page_check_passes_through_the_recorder(mods, tmp_path, monkeypatch):
    """The whole of E3b on synthetic pages of the 54 rows: its exit code, outputs and inputs."""
    for name in ("pdf_pages", "page_check", "test_v0525_pages"):  # put back, or taken out, after
        monkeypatch.setitem(sys.modules, name, None)
        del sys.modules[name]
    made = importlib.import_module("test_v0525_pages")

    case = tmp_path / "pages"
    case.mkdir()
    made.the_54_rows(case, {"page_check": importlib.import_module("page_check")}, 61)
    specs = tmp_path / "specs.csv"
    specs.write_bytes((BUNDLE / "revalidation" / "tokens.csv").read_bytes())
    pins = json.loads((case / "pins.json").read_text(encoding="utf-8"))
    given = (case / "p.pdf", case / "m.csv", specs, pins)
    ran, (before, after), folder, _ = recorded(mods, tmp_path, "E3", pages=given)
    assert ran.returncode == 0 and after["exit_code"] == 0, (ran.stderr, after)
    assert after["consumption"] == "known" and after["interrupted"] is None
    assert sorted(after["outputs_sha256"]) == sorted(
        p.relative_to(folder).as_posix() for p in (folder / "e3").iterdir()
    )
    known = before["bundle_sha256"] | before["inputs_sha256"]
    used = after.get("inputs_used_sha256", {})
    assert len(used) == 4 and {k: known[k] for k in used} == used


GONE = """
whole = record.output_files
def output_files(made):
    made.unlink()
    return whole(made)
record.output_files = output_files
"""


@windows
def test_hn4_an_output_that_is_not_there_after_exit_code_0_is_a_stop(mods, tmp_path):
    ran, (before, after), _, _ = recorded(mods, tmp_path, "E2", patch=GONE)
    assert after["exit_code"] == 0 and after["outputs_sha256"] == {}
    assert after["not_measured"] and after["consumption"] == "unknown" and ran.returncode == 1
    assert after["inputs_not_as_recorded"] == []  # nothing is known about them
    assert "pins.json: its record does not say" in after["not_measured"]
    assert mods["record"].refusal("E3b", [*executed("E1b"), before, after])


GROWS = """
whole, done = record.files_under, []
def files_under(path):
    found = whole(path)
    if path.name == "inputs.json" and not done:
        done.append(1)
        with open(path, "ab") as f:
            f.write(b"   ")
    return found
record.files_under = files_under
"""


@windows
def test_hn4_the_size_and_the_digest_are_of_the_same_bytes(mods, tmp_path):
    _, (_, after), folder, _ = recorded(mods, tmp_path, "E2", patch=GROWS)
    data = (folder / "inputs.json").read_bytes()
    assert data.endswith(b"   ")
    assert after["outputs_sha256"]["inputs.json"] == hashlib.sha256(data).hexdigest()
    assert after["outputs_bytes"]["inputs.json"] == len(data)


def test_hn5_a_manifest_that_cannot_be_read_is_an_error_of_the_record(mods, tmp_path):
    class Unreadable(type(Path())):
        def read_bytes(self):
            raise PermissionError("synthetic")

    pins, repo, pdf, manifest, _ = program_case(mods, tmp_path)
    record = mods["inputs"].check(pins, repo, pdf, Unreadable(manifest))
    assert record["error"] == "PermissionError" and not record["pass"]
