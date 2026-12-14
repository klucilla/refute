# ruff: noqa: E501
"""Which verdict takes effect (charter, sections 5.2 and 5.3; conditions, C-22 to C-24 and C-35).

    python -I -B calibration/v0.5.26/compare/effective.py --commit K --lock-sha256 D --out FILE

It is verification, not an execution: it reads records and evaluates no input. It runs from the
clone in which the run was made. The log, the run's private after-record and the outputs come from
their fixed places (``bundle.main_of``), never from an option; the recount gives the sealed ones.

**The state** comes from the official log and the after-record whose SHA-256 it holds:

| State | What establishes it | Outcome | Criterion 4 |
|---|---|---|---|
| ``not_run`` | whole entries say that nothing started, and nothing contradicts them | none | not run |
| ``unresolved`` | anything else that is missing, stale, torn or contradictory, no entry included; a run with no valid E4 before it; a start that is not said | none | unverifiable |
| ``incomplete`` | it started, and the after-record does not say a complete package | ``INCONCLUSIVE`` | unmet |
| ``evidence_lost`` | it was complete, and the outputs are not those recorded | none | unverifiable |
| ``complete`` | it was complete, and the outputs are those recorded and agree | the table's | due: the seal, then the recount |

Every state but ``complete`` is a stop. So is, **after the seal**, a complete run whose use of CPU
time or disk is not known (C-26). The exit code is then 4.

**A package is complete** (C-22) if the process ended by itself with exit code 0 and left exactly
the four outputs, whose bytes the recorder found to agree when it ended (``problems_of``): the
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
import inputs  # noqa: E402
import record as recorder  # noqa: E402
import run_c1  # noqa: E402
import verdict  # noqa: E402

RUN = "C1"
STOPPED = 4
NAMES = sorted(f"{run_c1.RESULTS}/{n}" for n in (*run_c1.OUTPUTS, "provenance.json"))
TOKENS = {
    "inputs": {"tree_not_verified", "an_input_was_refused"},
    "integrity": {"sums_unreadable", "sums_malformed", "not_compared"},
    "bundle": {"changed_during_the_run"},
}
CRITERION_4 = {
    "not_run": "not run",
    "unresolved": "unverifiable",
    "incomplete": "unmet",
    "evidence_lost": "unverifiable",
    "complete": "due: the seal, then the recount",
}


def state_of_run(snapshot: bundle.Snapshot, log: bytes | None, after: bytes | None, there):
    """``(state, reason, the after-record)``. ``there``: whether the run's output folder is there;
    ``None`` if that is not known."""
    own = (snapshot.commit, snapshot.lock_sha256)

    def unresolved(reason):
        return "unresolved", reason, None

    def this_lock(entry):
        return (entry.get("commit"), entry.get("lock_sha256")) == own

    try:
        entries = bundle.log_entries(log or b"")
    except ValueError:
        return unresolved("the run log is torn or not readable")
    mine = [e for e in entries if e["id"] == RUN and e["kind"] != "note"]
    kinds = [e["kind"] for e in mine]
    if not mine:
        return unresolved("the log has no entry of the run, which does not show that it never ran")
    if set(kinds) == {"refused"}:
        if after is not None or there is not False or not all(map(this_lock, mine)):
            return unresolved("the log has a refused start, and something contradicts it")
        return "not_run", "the start was refused", None
    if kinds[0] == "before":  # the calls refused since then started nothing
        mine = [e for e in mine if e["kind"] != "refused"]
    if [e["kind"] for e in mine] != ["before", "after"]:
        return unresolved("the log does not hold one before-entry and one after-entry")
    if after is None or bundle.sha256(after) != mine[1].get("record_sha256"):
        return unresolved("the after-record is not the one of the log")
    try:
        record = bundle.strict_json(after)
    except ValueError:
        record = None
    if not isinstance(record, dict) or record.get("id") != RUN:
        return unresolved("the after-record is not readable")
    if not this_lock(mine[0]) or not this_lock(record):
        return unresolved("a record names another lock")
    if bundle.differs(RUN, mine[0], record, snapshot):
        return unresolved("the run's two records do not agree with the lock or with each other")
    wrong = bundle.e4_problem(snapshot, entries[: entries.index(mine[0])])
    if wrong:
        return unresolved(f"the run had no right to start: {wrong}")
    said, started = record.get("stdout"), record.get("started")
    if not isinstance(started, bool) or not isinstance(said, str):
        return unresolved("the records do not say whether the comparator started")
    if run_c1.start_of(said, False) is not started:
        return unresolved("what the comparator said of its start is not what the record says")
    hashes = record.get("outputs_sha256")
    if not started:
        if there is not False or hashes != {} or record.get("exit_code") == 0:
            return unresolved("the after-record says that nothing started, and is contradicted")
        return "not_run", "the comparator did not start", record
    if record.get("exit_code") != 0 or record.get("interrupted") is not None:
        return "incomplete", "the run did not end by itself with exit code 0", record
    if not isinstance(hashes, dict) or sorted(hashes) != [f"{recorder.RUN}/{n}" for n in NAMES]:
        return "incomplete", "the run did not leave exactly the four outputs", record
    if record.get("package_problems") != []:
        return "incomplete", "the outputs did not agree when the run ended", record
    return "complete", None, record


def row_problem(row: dict, want: dict) -> str | None:
    """A recorded row against its line of the manifest; its value is compared again."""
    if not isinstance(row, dict) or row.get("predicate") != want["predicate"]:
        return "predicate"
    status, value = row.get("status"), row.get("value")
    if status == "error":
        token = row.get("error_class")
        return None if value is None and isinstance(token, str) and token else "error"
    if status not in ("pass", "fail"):
        return "status"
    if value is None:  # a value of a type the evidence does not hold; it never passes
        named = isinstance(row.get("value_type"), str) and row["value_type"]
        return None if status == "fail" and named else "value"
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


def errors_problem(integrity: dict, errors: dict, missing: set[str]) -> bool:
    """Whether the counters, the inputs that gave no bytes and the failures named do not agree."""
    if any(v not in TOKENS.get(k, ()) for k, v in errors.items()):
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
    """What the run left, read once: every later use is of these bytes. ``None``: it cannot be
    read. A folder that is not there holds none."""
    try:
        return bundle.on_disk(run)
    except FileNotFoundError:
        return {}
    except (bundle.BundleError, OSError):
        return None


def problems_of(snapshot: bundle.Snapshot, files: dict[str, bytes] | None, recorded: dict | None):
    """``(what is wrong with the package, the rebuilt verdict or None)``. ``recorded``: the SHA-256
    of every file that the run had made when the process ended, compared in both directions;
    ``None`` while there is no such record yet."""
    if files is None:
        return ["the outputs are not readable"], None
    if sorted(files) != NAMES:
        return ["the outputs are not exactly the four"], None
    digests = {name.rpartition("/")[2]: bundle.sha256(data) for name, data in files.items()}
    made = {f"{recorder.RUN}/{run_c1.RESULTS}/{n}": x for n, x in digests.items()}
    if recorded is not None and recorded != made:
        return ["the outputs are not those of the end of the run"], None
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
            (claim["claim"] != RUN, "claim"),
            (sorted(ids) != sorted(expected) or len(set(ids)) != len(ids), "row IDs"),
            (inputs_problem(read, asked, fixed, rows, manifest), "files read"),
            (counters_problem(integrity, len(asked)), "integrity counters"),
            (errors_problem(integrity, errors, missing), "comparator errors"),
        ):
            if wrong:
                out.append(f"the provenance or the records do not agree: {what}")
        if not out:
            bad = {i: row_problem(r, manifest[i]) for i, r in zip(ids, rows, strict=True)}
            out += [f"row {i}: its {why} does not agree" for i, why in bad.items() if why]
        if out:
            return out, None
        rebuilt = verdict.c1_verdict(rows, integrity, errors, expected)
        if packaged != {RUN: rebuilt}:
            return ["the packaged verdict is not the one its rows give"], None
    except (ValueError, KeyError, TypeError, AttributeError, IndexError) as exc:
        return [*out, f"the records are not readable ({type(exc).__name__})"], None
    return [], rebuilt


def use_unknown(record: dict) -> bool:
    disk = record.get("disk") if isinstance(record.get("disk"), dict) else {}
    used = [record.get("process_tree_cpu_seconds"), record.get("folder_bytes")]
    used.append(disk.get("phase_folder_bytes"))
    return bool(record.get("not_measured")) or not all(map(recorder.measured, used))


def effective(snapshot, log: bytes | None, after: bytes | None, files, there) -> dict:
    """``files``: what the run left, by its name in the output folder (``outputs_of``)."""
    state, reason, record = state_of_run(snapshot, log, after, there)
    problems, rebuilt, outcome = [], None, None
    if state == "complete":
        problems, rebuilt = problems_of(snapshot, files, record["outputs_sha256"])
        if problems:
            state, reason = "evidence_lost", "the outputs are not the complete ones of the record"
        else:
            outcome = rebuilt["verdict"]
            if use_unknown(record):
                reason = "what the run used is not known: the seal is due, then a stop"
    elif state == "incomplete":
        outcome = "INCONCLUSIVE"
    return {
        "claim": RUN,
        "commit": snapshot.commit,
        "lock_sha256": snapshot.lock_sha256,
        "state": state,
        "outcome": outcome,
        "criterion_4": CRITERION_4[state],
        "problems": problems,
        "verdict": rebuilt,
        "stop": reason,
        **verdict.LABELS,
    }


def evidence(top: Path) -> tuple:
    """The log, the after-record, the outputs and whether their folder is there, each from its fixed
    place and read once. A record that is there and cannot be read is empty bytes, never absent."""
    main, run = bundle.main_of(top), top / recorder.RUN

    def read(name: str) -> bytes | None:
        place = main / name
        if recorder.there(place) is False:
            return None
        try:
            return place.read_bytes()
        except OSError:
            return b""

    there = recorder.there(run)
    return read(recorder.LOG), read(recorder.AFTER), outputs_of(run), there


def dumps(record: dict) -> bytes:
    return (json.dumps(record, sort_keys=True, indent=1, ensure_ascii=False) + "\n").encode("utf-8")


def main(argv=None, top: Path = bundle.TOP) -> int:
    names = ("--commit", "--lock-sha256", "--out")
    opts = inputs.options(list(sys.argv[1:] if argv is None else argv), names)
    if opts is None:
        print("usage: effective.py " + " ".join(f"{n} X" for n in names))
        return 2
    try:
        snapshot = bundle.load(top, opts["--commit"], opts["--lock-sha256"])
        given = evidence(top)
    except bundle.BundleError as exc:
        print(f"effective: refused, not the locked bundle in its clone ({exc.args[0]})")
        return 3
    record = effective(snapshot, *given)
    with open(opts["--out"], "xb") as f:  # never overwritten
        f.write(dumps(record))
    print("effective: written" + (f"; STOP: {record['stop']}" if record["stop"] else ""))
    return STOPPED if record["stop"] else 0


if __name__ == "__main__":
    sys.exit(main())
