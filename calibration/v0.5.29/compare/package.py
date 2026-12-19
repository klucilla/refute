# ruff: noqa: E501
"""Whether a package of four outputs is complete (charter, section 5.3; conditions, C-22, C-23 and C-35).

It reads no file and evaluates no input: it is given the outputs, read once, and the locked
bundle's snapshot. It never reads the run log, and it classifies no execution: whether an
execution that is not complete was interrupted, refused or timed out is not decided by code.

**A package is complete** if the execution ended by itself within its timeout with exit code 0
(the logger's part) and left exactly the four outputs, whose bytes agree (``problems_of``): the
provenance bound to ``K``, ``D`` and every file of the locked bundle; the 54 IDs, once each, with
the predicates of the manifest; each recorded value checked again against its predicate; each file
read with the SHA-256 fixed before the lock; counters that add up; and a packaged verdict equal to
the one rebuilt here from the rows. A complete package may well be ``INCONCLUSIVE``.
"""

from __future__ import annotations

import csv
import io
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for _folder in (HERE, HERE.parent):
    if str(_folder) not in sys.path:
        sys.path.insert(0, str(_folder))

import bundle  # noqa: E402
import c1  # noqa: E402
import run_c1  # noqa: E402
import verdict  # noqa: E402

CLAIM = "C1"
NAMES = sorted(f"{run_c1.RESULTS}/{n}" for n in (*run_c1.OUTPUTS, "provenance.json"))
TOKENS = {
    "inputs": {"tree_not_verified", "an_input_was_refused"},
    "integrity": {"sums_unreadable", "sums_malformed", "not_compared"},
    "bundle": {"changed_during_the_run"},
}
ROW_KEYS = {"id", "predicate", "value", "status"}  # and one more: ``error_class`` or ``value_type``
# every token the comparator can give a row: its ``EvalError``s, and ``input_`` with the reason of
# an input that gave no bytes (a test reads them from the sources)
ROW_ERRORS = {
    "bad_constant", "bad_file_name", "bad_path", "bad_row", "call", "duplicate_field",
    "evaluation", "exponent", "function", "input_bad_json", "missing_key", "name", "no_header",
    "node", "not_a_number", "not_finite", "not_recordable", "operator", "predicate",
    "printed_value", "subscript", "syntax",
}  # fmt: skip
ROW_ERRORS |= {
    f"input_{reason}"
    for reason in (
        "absent", "alternate_objects", "bad_commit", "bad_oid", "missing_object", "not_fixed",
        "not_local", "not_utf8", "object_hash", "redirected", "short_object", "tree_not_verified",
        "unreadable", "unsafe_tree",
    )
}  # fmt: skip


def row_problem(row: dict, want: dict) -> str | None:
    """A recorded row against its line of the manifest, in a form the comparator writes; its value
    is compared again."""
    if not isinstance(row, dict) or row.get("predicate") != want["predicate"]:
        return "predicate"
    status, value, more = row.get("status"), row.get("value"), set(row) - ROW_KEYS
    if status == "error":
        token, kind = row.get("error_class"), row.get("value_type")
        # F3: a value the evidence cannot hold that would pass is written as ``not_recordable``
        # with its type named (``run_c1.rows_of``); the row stays an error
        named = (
            token == "not_recordable" and isinstance(kind, str) and kind not in ("", "int", "float")
        )
        extra = {"error_class", "value_type"} if named else {"error_class"}
        return None if value is None and more == extra and token in ROW_ERRORS else "error"
    if status not in ("pass", "fail"):
        return "status"
    if value is None:  # a value of a type the evidence does not hold; it never passes
        kind = row.get("value_type")
        named = (
            more == {"value_type"} and isinstance(kind, str) and kind not in ("", "int", "float")
        )
        return None if status == "fail" and named else "value"
    if more:
        return "value"
    try:
        inside = c1.check_predicate(value, want["predicate"], want["printed_value"], want["scale"])
    except (c1.EvalError, ArithmeticError, ValueError, TypeError):
        return "value"
    return None if inside == (status == "pass") else "status"


def counters_problem(integrity, files: int) -> bool:
    if not isinstance(integrity, dict) or sorted(integrity) != sorted(verdict.COUNTERS):
        return True
    if any(isinstance(v, bool) or not isinstance(v, int) or v < 0 for v in integrity.values()):
        return True
    parts = integrity["checked"] + integrity["unlisted"] + integrity["not_compared"]
    total = integrity["total"]
    return parts != total or total != files or integrity["pin_failures"] > integrity["checked"]


def errors_problem(integrity: dict, errors: dict, missing: set[str], read: dict) -> bool:
    """Whether the counters, the inputs read, those that gave no bytes and the failures named do not
    agree. A tree that was not verified gives no bytes at all."""
    if any(v not in TOKENS.get(k, ()) for k, v in errors.items()):
        return True
    if errors.get("inputs") == "tree_not_verified" and read:
        return True
    if bool(missing) != ("inputs" in errors):
        return True
    left, token = integrity["not_compared"], errors.get("integrity")
    if run_c1.SUMS in missing and token != "sums_unreadable":
        return True
    if token == "sums_unreadable":
        return left != integrity["total"]
    if left < len(missing):  # each of them is a file that C1 asked for
        return True
    return token != "sums_malformed" and (token == "not_compared") != (left > 0)


def files_of(expr: str) -> set[str]:
    """The files that one expression of the manifest reads, from its syntax: nothing is evaluated."""
    text = io.StringIO(newline="")
    csv.writer(text).writerows([["expr"], [expr]])
    return set(c1.files_named(text.getvalue().encode("utf-8")))


def inputs_problem(read: dict, asked: list, fixed: dict, rows: list[dict], manifest: dict) -> bool:
    """Whether C1 did not ask for exactly the files fixed for it, a file read is not the one fixed,
    or a completed row needs a file that was not read. A row in error excuses nothing: every
    expression of the manifest asks for its file before anything in it can fail."""
    if any(fixed.get(n) != x for n, x in read.items()) or not set(read) <= {*asked, run_c1.SUMS}:
        return True
    if asked != sorted(set(fixed) - {run_c1.SUMS}):
        return True
    done = [manifest[r["id"]]["expr"] for r in rows if r["status"] != "error"]
    return not set().union(*map(files_of, done)) <= set(read)


def outputs_of(run: Path) -> dict[str, bytes] | None:
    """What an execution left in its folder ``run``, read once: every later use is of these bytes.
    ``None``: it cannot be read, or something in it is a link. A folder that is not there holds
    none."""
    try:
        return bundle.on_disk(run)
    except FileNotFoundError:
        return {}
    except (bundle.BundleError, OSError):
        return None


def problems_of(snapshot: bundle.Snapshot, files: dict[str, bytes] | None, recorded: dict | None):
    """``(what is wrong with the package, the rebuilt verdict or None)``. ``recorded``: the SHA-256
    of every file of the package when its execution ended (the private after-record), compared in
    both directions; ``None`` when it is not asked."""
    if files is None:
        return ["the outputs are not readable"], None
    if sorted(files) != NAMES:
        return ["the outputs are not exactly the four"], None
    if recorded is not None and recorded != {n: bundle.sha256(d) for n, d in files.items()}:
        return ["the outputs are not those of the end of the execution"], None
    digests = {name.rpartition("/")[2]: bundle.sha256(data) for name, data in files.items()}
    out: list[str] = []
    try:
        data = {name.rpartition("/")[2]: bundle.strict_json(x) for name, x in files.items()}
        prov, claim = data["provenance.json"], data["c1.json"]
        packaged, errors = (
            data["verdicts.json"]["verdicts"],
            data["verdicts.json"]["comparator_errors"],
        )
        integrity, rows = data["integrity.json"], claim["rows"]
        pins = bundle.strict_json(snapshot.files["pins.json"])
        fixed = bundle.strict_json(snapshot.files["expected_inputs.json"])["c1_inputs"]
        schema = bundle.strict_json(snapshot.files["evidence.json"])["outputs_schema"]
        if {name: sorted(record) for name, record in data.items()} != schema:
            return ["the fields of the outputs are not those of the schema"], None
        text = snapshot.files["c1_manifest.csv"].decode("utf-8")
        manifest = {r["id"]: r for r in csv.DictReader(io.StringIO(text, newline=""))}
        ids, expected = [r["id"] for r in rows], pins["c1_expected_ids"]
        read, asked = prov["files_read"], claim["files_read"]
        missing = {*asked, run_c1.SUMS} - set(read)
        bound = (prov["commit"], prov["lock_sha256"]) == (snapshot.commit, snapshot.lock_sha256)
        for wrong, what in (
            (not bound, "lock"),
            (prov["bundle_sha256"] != snapshot.digests(), "bundle"),
            (prov["author_commit"] != pins["author_commit"], "author commit"),
            (prov["outputs"] != {n: digests[n] for n in run_c1.OUTPUTS}, "outputs"),
            (claim["claim"] != CLAIM, "claim"),
            (sorted(ids) != sorted(expected) or len(set(ids)) != len(ids), "row IDs"),
            (inputs_problem(read, asked, fixed, rows, manifest), "files read"),
            (counters_problem(integrity, len(asked)), "integrity counters"),
            (errors_problem(integrity, errors, missing, read), "comparator errors"),
        ):
            if wrong:
                out.append(f"the provenance or the records do not agree: {what}")
        if not out:
            bad = {i: row_problem(r, manifest[i]) for i, r in zip(ids, rows, strict=True)}
            out += [f"row {i}: its {why} does not agree" for i, why in bad.items() if why]
        if out:
            return out, None
        rebuilt = verdict.c1_verdict(rows, integrity, errors, expected)
        if packaged != {CLAIM: rebuilt}:
            return ["the packaged verdict is not the one its rows give"], None
    except (ValueError, KeyError, TypeError, AttributeError, IndexError) as exc:
        return [*out, f"the records are not readable ({type(exc).__name__})"], None
    return [], rebuilt


def dumps(record: dict) -> bytes:
    return (json.dumps(record, sort_keys=True, indent=1, ensure_ascii=False) + "\n").encode("utf-8")
