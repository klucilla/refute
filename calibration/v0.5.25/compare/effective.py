"""Which verdict takes effect (v0.5.25 conditions, C-22 to C-24 and C-35). Standard library only.

    python -I -B calibration/v0.5.25/compare/effective.py --commit K --lock-sha256 D
        --results DIR --log FILE --after FILE --out FILE

It is verification, not an execution: it reads records and evaluates no input. ``--log`` is the
public run log, ``--after`` the run's private after-record, whose SHA-256 the log holds. It is used
after the run, and again for the recount, on the sealed dossier.

**The state**, from the records alone (``state_of_run``):

- ``not_run``: no before-entry, or an after-record that says the run never started. No verdict;
- ``unresolved``: anything the records do not settle (a before-entry with no after-entry, a torn
  line, entries that are not one pair, a record that is not the one of the log, another lock). No
  verdict, and no further work;
- ``started``: there is an outcome, below.

**The stop** (C-26) is apart from the outcome: ``stop`` says why no further work may follow without
the maintainer's word. That is an interruption, a use of CPU time or disk that the records do not
establish, or a start that they do not settle. The exit code is then 4.

**The outcome** of a run that started is the verdict rebuilt here from the recorded rows and
counters, and only if nothing is wrong with the package (``problems_of``): exactly the four outputs,
the bytes recorded when the process ended; the provenance bound to ``K``, ``D`` and every file of
the locked bundle; the 54 IDs, once each, with the predicates of the manifest; each recorded value
checked again against its predicate; the files read exactly those fixed before the lock, each with
its SHA-256; counters that add up; and a packaged verdict equal to the rebuilt one. Otherwise the
outcome is ``INCONCLUSIVE`` and criterion 4 is not met, whatever the packaged verdict says.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for _folder in (HERE, HERE.parent):
    if str(_folder) not in sys.path:
        sys.path.insert(0, str(_folder))

import csv  # noqa: E402
import io  # noqa: E402

import bundle  # noqa: E402
import c1  # noqa: E402
import inputs  # noqa: E402
import record as recorder  # noqa: E402
import run_c1  # noqa: E402
import verdict  # noqa: E402

RUN = "C1"
STOPPED = 4
NAMES = (*run_c1.OUTPUTS, "provenance.json")
TOKENS = {
    "inputs": {"tree_not_verified", "an_input_was_refused"},
    "integrity": {"sums_unreadable", "sums_malformed", "not_compared"},
    "bundle": {"changed_during_the_run"},
}


def state_of_run(log: bytes, after: bytes | None, commit: str, lock_sha256: str):
    """``(state, reason, the after-record)`` from the public log and the private record."""
    try:
        entries = bundle.log_entries(log)
    except ValueError:
        return "unresolved", "the run log is torn or not readable", None
    mine = [e for e in entries if e["id"] == RUN]
    kinds = [e["kind"] for e in mine]
    if not mine:
        return "not_run", "no before-entry", None
    if kinds != ["before", "after"]:
        return "unresolved", "the log does not hold one before-entry and one after-entry", None
    if after is None or bundle.sha256(after) != mine[1].get("record_sha256"):
        return "unresolved", "the after-record is not the one of the log", None
    try:
        record = bundle.strict_json(after)
    except ValueError:
        record = None
    if not isinstance(record, dict) or record.get("id") != RUN:
        return "unresolved", "the after-record is not readable", None
    for entry in (mine[0], record):
        if (entry.get("commit"), entry.get("lock_sha256")) != (commit, lock_sha256):
            return "unresolved", "a record names another lock", None
    if record.get("started") is False:
        return "not_run", "the comparator did not start", record
    if record.get("started") is not True:
        return "unresolved", "the records do not say whether the comparator started", None
    return "started", None, record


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


def errors_problem(integrity: dict, errors: dict) -> bool:
    """Whether the counters and the failures named do not say the same."""
    if any(v not in TOKENS.get(k, ()) for k, v in errors.items()):
        return True
    if "inputs" in errors:  # a refused input, though all of them are in the provenance
        return True
    left, token = integrity["not_compared"], errors.get("integrity")
    if token == "sums_unreadable":
        return left != integrity["total"]
    return token != "sums_malformed" and (token == "not_compared") != (left > 0)


def outputs_of(results) -> dict[str, bytes] | None:
    """The outputs, read once: every later use is of these bytes. ``None``: they cannot be read.
    A folder that is not there holds none."""
    if not isinstance(results, Path):
        return results
    try:
        return bundle.on_disk(results)
    except FileNotFoundError:
        return {}
    except (bundle.BundleError, OSError):
        return None


def stop_of(record: dict) -> str | None:
    """Why the run's after-record is a stop, whatever the verdict (C-26); ``None`` if it is not."""
    if record.get("interrupted") is not None:
        return "the run was interrupted"
    disk = record.get("disk") if isinstance(record.get("disk"), dict) else {}
    used = [record.get("process_tree_cpu_seconds"), record.get("folder_bytes")]
    used.append(disk.get("phase_folder_bytes"))
    if record.get("not_measured") or not all(map(recorder.measured, used)):
        return "what the run used is not known"
    return None


def problems_of(snapshot: bundle.Snapshot, results, recorded: dict | None):
    """``(what is wrong with the package, the rebuilt verdict or None)``. ``results``: the folder,
    or its files as ``outputs_of`` gave them. ``recorded``: the SHA-256 of every file that the run
    had made when the process ended; ``None`` only for a reproduction, which has no such record."""
    files = outputs_of(results)
    if files is None:
        return ["the outputs are not readable"], None
    if sorted(files) != sorted(NAMES):
        return ["the outputs are not exactly the four"], None
    out: list[str] = []
    digests = {name: bundle.sha256(data) for name, data in files.items()}
    if recorded is not None:
        # in both directions: a file that was there at the end and is gone now counts too
        if recorded != {f"run/results/{n}": x for n, x in digests.items()}:
            out.append("the outputs are not those of the end of the run")
    try:
        data = {name: bundle.strict_json(text) for name, text in files.items()}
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
            return [*out, "the fields of the outputs are not those of the schema"], None
        text = snapshot.files["c1_manifest.csv"].decode("utf-8")
        manifest = {r["id"]: r for r in csv.DictReader(io.StringIO(text, newline=""))}
        ids = [r["id"] for r in rows]
        expected = pins["c1_expected_ids"]
        named = sorted(set(fixed) - {run_c1.SUMS})
        for wrong, what in (
            (
                (prov["commit"], prov["lock_sha256"]) != (snapshot.commit, snapshot.lock_sha256),
                "lock",
            ),
            (prov["bundle_sha256"] != snapshot.digests(), "bundle"),
            (prov["author_commit"] != pins["author_commit"], "author commit"),
            (prov["files_read"] != fixed, "files read"),
            (prov["outputs"] != {n: digests[n] for n in run_c1.OUTPUTS}, "outputs"),
            (claim["claim"] != RUN or claim["files_read"] != named, "files C1 read"),
            (sorted(ids) != sorted(expected) or len(set(ids)) != len(ids), "row IDs"),
            (counters_problem(integrity, len(named)), "integrity counters"),
            (errors_problem(integrity, errors), "comparator errors"),
            ("bundle" in errors, "the bundle changed during the run"),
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


def effective(snapshot, results, log: bytes, after: bytes | None) -> dict:
    state, reason, record = state_of_run(log, after, snapshot.commit, snapshot.lock_sha256)
    out = {
        "claim": RUN,
        "commit": snapshot.commit,
        "lock_sha256": snapshot.lock_sha256,
        "state": state,
        "reason": reason,
        "outcome": None,
        "criterion_4_met": False,
        "problems": [],
        "verdict": None,
        "stop": reason if state == "unresolved" else None,
        "disclosure": verdict.DISCLOSURE,
        "not_blind": verdict.NOT_BLIND,
        "limits": verdict.LIMITS,
    }
    if record is not None:
        out["stop"] = stop_of(record)
    if state != "started":
        return out
    problems = []
    if record.get("exit_code") != 0 or record.get("interrupted") is not None:
        problems.append("the run did not end by itself with exit code 0")
    hashes = record.get("outputs_sha256")
    found, rebuilt = problems_of(snapshot, results, hashes if isinstance(hashes, dict) else {})
    problems += found
    return out | {
        "outcome": "INCONCLUSIVE" if problems else rebuilt["verdict"],
        "criterion_4_met": not problems,
        "problems": problems,
        "verdict": rebuilt,
    }


def dumps(record: dict) -> bytes:
    return (json.dumps(record, sort_keys=True, indent=1, ensure_ascii=False) + "\n").encode("utf-8")


def main(argv=None, top: Path = bundle.TOP) -> int:
    names = ("--commit", "--lock-sha256", "--results", "--log", "--after", "--out")
    opts = inputs.options(list(sys.argv[1:] if argv is None else argv), names)
    if opts is None:
        print("usage: effective.py " + " ".join(f"{n} X" for n in names))
        return 2
    try:
        snapshot = bundle.load(top, opts["--commit"], opts["--lock-sha256"])
    except bundle.BundleError as exc:
        print(f"effective: refused, the bundle is not the locked one ({exc.args[0]})")
        return 3
    after = Path(opts["--after"])
    log = Path(opts["--log"]).read_bytes()
    record = effective(
        snapshot, Path(opts["--results"]), log, after.read_bytes() if after.is_file() else None
    )
    with open(opts["--out"], "xb") as f:  # never overwritten
        f.write(dumps(record))
    print("effective: written" + (f"; STOP: {record['stop']}" if record["stop"] else ""))
    return STOPPED if record["stop"] else 0


if __name__ == "__main__":
    sys.exit(main())
