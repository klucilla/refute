"""The effective outcome of one v0.5.23 run (lock-spec, section 5, step 3). Standard library only;
it imports no network module and starts no process.

    python -I -B effective.py --work DIR --cause TOKEN --out FILE

``DIR`` is the run's work folder; it may not exist (a fetch stopped before creating it).
``TOKEN`` is the terminal cause the run log shows: ``none`` (the steps ended by themselves),
``process_killed``, ``machine_restarted`` or ``disk_full`` (the Refute-side causes of the charter's
named rerun),
``cap_reached`` (the launcher stopped a step) or ``other``. It writes ``FILE``, a new file (its
folder is created if needed; the sealed folder, or the Drive when the run's volume is full), and
prints no value.

- **Files final:** ``results/`` holds exactly the four outputs, and ``provenance.json`` names the
  SHA-256 of the other three as they are on disk. The outcome is then the verdict of
  ``verdicts.json``; otherwise it is ``INCONCLUSIVE``.
- **Criterion 3** (complete C1 output and its provenance) is met only if the files are final,
  ``c1.json`` has one row record with a status per expected row, and every SHA-256 in
  ``provenance.json`` (inputs, files read, outputs) is a 64-digit hexadecimal digest.
- **Output emitted:** ``results/`` or ``results.partial/`` holds any file. The named rerun is
  eligible only if no output was emitted and the cause is one of the three Refute-side causes.

The record always carries the disclosure of OPEN-V0523, item 0, branch (a).
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import verdict  # noqa: E402

OUTPUTS = ("c1.json", "integrity.json", "verdicts.json")
RERUN_CAUSES = frozenset({"process_killed", "machine_restarted", "disk_full"})
CAUSES = RERUN_CAUSES | {"none", "cap_reached", "other"}
HEX = frozenset("0123456789abcdef")


def _files(folder: Path) -> list[str]:
    return sorted(p.name for p in folder.iterdir()) if folder.is_dir() else []


def _digest(value) -> bool:
    return isinstance(value, str) and len(value) == 64 and set(value) <= HEX


def final_files(results: Path) -> tuple[dict, dict, dict] | None:
    """(verdict of C1, provenance, c1 output) of a final ``results/`` folder, or None."""
    if _files(results) != sorted((*OUTPUTS, "provenance.json")):
        return None
    try:
        prov = json.loads((results / "provenance.json").read_text(encoding="utf-8"))
        for name in OUTPUTS:
            if hashlib.sha256((results / name).read_bytes()).hexdigest() != prov["outputs"][name]:
                return None
        v = json.loads((results / "verdicts.json").read_text(encoding="utf-8"))["verdicts"]["C1"]
        c1 = json.loads((results / "c1.json").read_text(encoding="utf-8"))
    except (OSError, ValueError, KeyError, TypeError):
        return None
    if not (isinstance(v, dict) and "verdict" in v and isinstance(c1, dict)):
        return None
    return v, prov, c1


def criterion3(v: dict, prov: dict, c1: dict) -> bool:
    rows = c1.get("rows")
    if not isinstance(rows, list) or len(rows) != v.get("expected"):
        return False
    if not all(isinstance(r, dict) and isinstance(r.get("status"), str) for r in rows):
        return False
    hashes = [*prov.get("inputs", {}).values(), *prov.get("outputs", {}).values()]
    hashes += list(prov.get("reference_files_read", {}).values())
    return bool(hashes) and all(_digest(h) for h in hashes)


def effective(work: Path, cause: str) -> dict:
    if cause not in CAUSES:
        raise ValueError("unknown cause")
    final = final_files(work / "results")
    emitted = bool(_files(work / "results") or _files(work / "results.partial"))
    return {
        "outcome": final[0]["verdict"] if final else "INCONCLUSIVE",
        "files_final": final is not None,
        "criterion_3_met": bool(final) and criterion3(*final),
        "output_emitted": emitted,
        "rerun_eligible": (not emitted) and cause in RERUN_CAUSES,
        "work_folder_exists": work.is_dir(),
        "cause": cause,
        "disclosure": verdict.DISCLOSURE,
    }


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    opts = dict(zip(args[::2], args[1::2], strict=True))
    record = effective(Path(opts["--work"]), opts["--cause"])
    out = Path(opts["--out"])
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "x", encoding="utf-8") as f:  # never overwritten
        f.write(json.dumps(record, sort_keys=True, indent=1) + "\n")
    print("effective: written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
