"""The audit, the evaluator, the input check and the recorder of v0.5.25, on synthetic operands.

Conditions C-09 (the one-to-one correspondence and the evaluator's numeric semantics), C-18 (the
inputs) and C-06 (each execution once). The script audited here is written by this file: no
expression or value of the author's is used beyond the definitions the audit itself states.
"""

from __future__ import annotations

import csv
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
    folders = [BUNDLE, BUNDLE / "audit", BUNDLE / "compare", BUNDLE / "revalidation"]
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
    ("kept [one] more pair", "J('s3_summary.json', 'plan', 'pairs')", "1", "exact", "253"),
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
]
KINDS = {1: "list", 2: "list", 4: "relation:R03", 6: "word:false", 11: "range"}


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
    assert steps == {"R04", "R08", "R10"}  # the relation and the integers that end in zeros
    plain = {k for k, r in table.items() if r["class"] == "equivalent"}
    assert plain == {"R00", "R02", "R03", "R08", "R10", "R13", "R14"}
    differs = {k for k, r in table.items() if r["author_check_differs"] == "yes"}
    assert differs == {"R05", "R07", "R09"}
    assert "times 100" in table["R05"]["transformations"]
    assert table["R08"]["author_comparison"] == "abs(found - paper) <= 0.001 * abs(paper) + 1e-12"
    assert table["R00"]["source_of_predicate"] == "the printed token"
    assert table["R10"]["source_of_predicate"].startswith("the author's script, line ")


@pytest.mark.parametrize(
    "k, changes, named",
    [
        (4, {"expr": "J('s3_summary.json', 'pairs') - 252", "printed_value": "1"}, "expression"),
        (5, {"predicate": "rel:0.0005", "scale": "1"}, "scale, predicate"),
        (8, {"predicate": "sig:3"}, "predicate"),
        (9, {"predicate": "sig:2"}, "predicate"),
        (7, {"predicate": "round:1"}, "predicate"),
        (0, {"printed_value": "2334"}, "printed_value"),
        (0, {"expr": "J('s2_summary.json', 'record')"}, "expression"),
        (13, {"expr": "distinct_ge(ROWS(), 'system', 'n_bodies', 4)"}, "expression"),
        (10, {"expr": "sqrt((1.5*(1000/17.5))**3/0.8)"}, "expression"),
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
    manifest[k]["expr"] = row["rule_expression"]  # the rule's own expression is the author's
    again, _ = audited(mods, source, manifest, specs)
    assert again[f"R{k:02d}"]["expression_equal"] == "yes"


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
    last = 'check("chance", 5, sum(x["n"] for x in s3["shifts"]))\n'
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
    assert summary["complete"] and summary["unresolved"] == [] and summary["rows"] == len(ROWS)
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


def test_each_execution_runs_once_and_in_order(mods):
    refusal = mods["record"].refusal
    done = {"id": "E1", "kind": "after", "exit_code": 0, "process_tree_cpu_seconds": 2.0}
    before = {"id": "E1", "kind": "before"}
    assert refusal("E1", []) is None
    assert refusal("E1", [{"id": "dev-read-1", "kind": "note"}]) is None
    assert refusal("E1", [before])  # an abandoned attempt counts
    assert refusal("E1", [before, done])
    assert refusal("E2", []) and refusal("E3", [before, done])
    assert refusal("E2", [before, done]) is None
    assert refusal("E2", [before, {**done, "exit_code": 1}])
    assert refusal("E2", [before, {**done, "process_tree_cpu_seconds": 1700.0}])


def test_the_commands_are_the_conditions(mods):
    path = BUNDLE.parents[1] / "docs" / "plans" / "v0.5.25-conditions-r2.md"
    text = path.read_text(encoding="utf-8")
    for which, (command, _) in mods["record"].EXECUTIONS.items():
        shown = " ".join(command).replace("{R}", "R").replace("{F}", "F")
        row = next(x for x in text.split("\n") if x.startswith(f"| **{which}**"))
        assert f"`{shown}`" in row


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
