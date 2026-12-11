"""The effective outcome of one v0.5.24 run (lock-spec, section 5, step 2). Standard library only;
it reads records and starts no process.

    python -I -B effective.py --config DIR --phase DIR --log FILE --id ID --out FILE

It is called by ``launch.py --close ID`` (which seals its record) and may be called by hand to
check one; it writes ``FILE``, a new file, and prints no value. Nothing an operator states enters
it (B7): whether the run was launched, how it ended and what it emitted come from the launcher's
own records, each verified first:

- **the run log** (``FILE`` of ``--log``) must be whole; the run's before-entry and its after-entry
  must be there, the after-entry a hash of ``sealed/ID/after.json`` under ``--phase`` that matches
  the file. A before-entry without an after-entry is not closed: refused.
- **Not run** (R3-3): no before-entry for the run, or an after-entry that says the process was
  never resumed (``started`` false: ``start_failed``, ``launcher_lost_unstarted``): the outcome is
  ``not_run``; a start not known never to have resumed (``start_unconfirmed``) is a start; nothing
  ran, and a later start is allowed under the same approval. ``INCONCLUSIVE`` is only for a run
  that started.
- **Criterion 3** (R3-1, B5) is met only if ``results/`` holds exactly the four fixed outputs, each
  with the SHA-256 that ``provenance.json`` gives and that the sealed after-entry recorded when the
  job ended (``files_sha256``), re-verified on disk; ``c1.json`` holds exactly the fixed row IDs
  (``pins.json``, ``c1_expected_ids``), each once with a status; the provenance names the pinned
  author commit; its inputs equal the SHA-256 of the bundle's ``c1_manifest.csv``, ``pins.json`` and
  ``inputs.json``; the files read are exactly the fixed inventory of ``inputs.json``
  (``SHA256SUMS`` included), each with that SHA-256; and C1's files read are that inventory less
  ``SHA256SUMS``. A deleted entry, a ``null``, a wrong digest or an output that is not the sealed
  one leaves it unmet.
- **The outcome** of a run that started is the verdict of ``verdicts.json`` only if criterion 3 is
  met; otherwise ``INCONCLUSIVE``.
- **The named rerun** (charter, section 8) is eligible only for a run that started and emitted no
  output (no file under ``results/`` or ``results.partial/``, on disk or in the sealed
  ``files_sha256``) for a Refute-side cause the launcher established: ended at its limit by the
  launcher, the guard or the system (``wall_limit``, ``guard_limit``, ``os_time_limit``), the
  launcher lost (``launcher_lost``, recorded by ``launch.py --recover``), or the disk full with the
  evidence ``launch.py`` requires (``disk_full``).

The record always carries the disclosure of OPEN-V0524, item 0, branch (a).
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import verdict  # noqa: E402

OUTPUTS = ("c1.json", "integrity.json", "verdicts.json")
CONFIG_FILES = ("c1_manifest.csv", "pins.json", "inputs.json")
RERUN_CAUSES = frozenset(
    {"wall_limit", "guard_limit", "os_time_limit", "launcher_lost", "disk_full"}
)
CAUSES = RERUN_CAUSES | {
    "exited",
    "not_gone",
    "start_failed",
    "start_unconfirmed",
    "launcher_lost_unstarted",
}
HEX = frozenset("0123456789abcdef")


class RecordError(Exception):
    """The launcher's records cannot be verified; ``args[0]`` is a fixed token."""


def _files(folder: Path) -> list[str]:
    return sorted(p.name for p in folder.iterdir()) if folder.is_dir() else []


def _digest(value) -> bool:
    return isinstance(value, str) and len(value) == 64 and set(value) <= HEX


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def criterion3(config: Path, results: Path, sealed: dict | None = None) -> tuple[bool, dict | None]:
    """(criterion 3 met, the C1 verdict record if the outputs are final). ``sealed`` is the
    ``files_sha256`` of the run's sealed after-entry (paths relative to the run's folder); without
    it, only the folder and its provenance are checked."""
    names = sorted((*OUTPUTS, "provenance.json"))
    if _files(results) != names:
        return False, None
    try:
        prov = json.loads((results / "provenance.json").read_text(encoding="utf-8"))
        outputs = prov["outputs"]
        if sorted(outputs) != sorted(OUTPUTS):
            return False, None
        for name in OUTPUTS:
            if not _digest(outputs[name]) or _sha(results / name) != outputs[name]:
                return False, None
        if sealed is not None and any(
            sealed.get(f"results/{n}") != _sha(results / n) for n in names
        ):
            return False, None  # B5: the outputs are those the launcher sealed when the job ended
        v = json.loads((results / "verdicts.json").read_text(encoding="utf-8"))["verdicts"]["C1"]
        c1 = json.loads((results / "c1.json").read_text(encoding="utf-8"))
        pins = json.loads((config / "pins.json").read_text(encoding="utf-8"))
        fixed = json.loads((config / "inputs.json").read_text(encoding="utf-8"))["c1_inputs"]
        rows = c1["rows"]
        ids = [r["id"] for r in rows]
        read = prov["files_read"]
        met = (
            sorted(ids) == sorted(pins["c1_expected_ids"])
            and len(ids) == len(set(ids))
            and all(isinstance(r.get("status"), str) for r in rows)
            and prov["author_commit"] == pins["author_commit"]
            and prov["inputs"] == {n: _sha(config / n) for n in CONFIG_FILES}
            and sorted(read) == sorted(fixed)  # B5: the exact inventory, SHA256SUMS included
            and all(_digest(d) and fixed.get(rel) == d for rel, d in read.items())
            and sorted(c1["files_read"]) == sorted(set(fixed) - {"SHA256SUMS"})
        )
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return False, None
    return bool(met), v if isinstance(v, dict) and "verdict" in v else None


def launch_record(phase: Path, log: Path, exec_id: str) -> dict | None:
    """The run's sealed after-entry, verified against the run log; ``None`` if the log has no
    before-entry for it (never launched). Raises ``RecordError`` otherwise."""
    data = log.read_bytes() if log.exists() else b""
    if data and not data.endswith(b"\n"):
        raise RecordError("run_log_torn")
    try:
        entries = [json.loads(line) for line in data.split(b"\n")[:-1]]
    except ValueError:
        raise RecordError("run_log_invalid") from None
    mine = [e for e in entries if isinstance(e, dict) and e.get("id") == exec_id]
    befores = [e for e in mine if e.get("kind") == "before"]
    afters = [e for e in mine if e.get("kind") == "after"]
    if not befores:
        return None
    if len(befores) != 1 or befores[0].get("step_kind") != "run" or len(afters) != 1:
        raise RecordError("not_closed" if not afters else "run_log_entries")
    path = phase / "sealed" / exec_id / "after.json"
    if not path.is_file() or _sha(path) != afters[0].get("sealed_sha256"):
        raise RecordError("sealed_record_mismatch")
    record = json.loads(path.read_text(encoding="utf-8"))
    if record.get("id") != exec_id or record.get("cause") not in CAUSES:
        raise RecordError("sealed_record_invalid")
    return record


def effective(config: Path, phase: Path, log: Path, exec_id: str) -> dict:
    record = launch_record(phase, log, exec_id)
    base = {"id": exec_id, "disclosure": verdict.DISCLOSURE}
    # only a process known never resumed is not run; ``started`` unknown (None) is a start
    if record is None or record.get("started") is False:
        return {
            **base,
            "launched": record is not None,
            "started": False,
            "cause": None if record is None else record["cause"],
            "outcome": "not_run",
            "criterion_3_met": False,
            "rerun_eligible": False,
        }
    work = phase / exec_id
    sealed = record.get("files_sha256") or {}
    met, v = criterion3(config, work / "results", sealed)
    emitted = bool(
        _files(work / "results")
        or _files(work / "results.partial")
        or any(k.startswith(("results/", "results.partial/")) for k in sealed)
    )
    cause = record["cause"]
    return {
        **base,
        "launched": True,
        "started": True,
        "cause": cause,
        "exit_code": record.get("exit_code"),
        "outcome": v["verdict"] if met and v else "INCONCLUSIVE",
        "criterion_3_met": met,
        "output_emitted": emitted,
        "rerun_eligible": (not emitted) and cause in RERUN_CAUSES,
        "work_folder_exists": work.is_dir(),
    }


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    names = {"--config", "--phase", "--log", "--id", "--out"}
    if len(args) % 2 or set(args[::2]) != names or len(args) != 2 * len(names):
        print("usage: effective.py --config DIR --phase DIR --log FILE --id ID --out FILE")
        return 2
    opts = dict(zip(args[::2], args[1::2], strict=True))
    try:
        record = effective(
            Path(opts["--config"]), Path(opts["--phase"]), Path(opts["--log"]), opts["--id"]
        )
    except RecordError as exc:
        print(f"effective: refused, {exc.args[0]}")
        return 3
    out = Path(opts["--out"])
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "x", encoding="utf-8", newline="\n") as f:  # never overwritten
        f.write(json.dumps(record, sort_keys=True, indent=1) + "\n")
    print("effective: written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
