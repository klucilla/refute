"""The effective outcome of one v0.5.23 run (lock-spec, section 5, step 3). Standard library only;
it imports no network module and starts no process.

    python -I -B effective.py --work DIR --cause TOKEN

``TOKEN`` is the terminal cause the run log shows: ``none`` (the steps ended by themselves),
``process_killed``, ``machine_restarted`` or ``disk_full`` (the Refute-side causes of the charter's
named rerun), or ``other``. It writes ``work/effective.json`` (a new file) and prints no value:

- **complete:** ``results/`` holds exactly the four outputs, and ``provenance.json`` names the
  SHA-256 of the other three as they are on disk: the outcome is the verdict of ``verdicts.json``;
- **otherwise** the outcome is ``INCONCLUSIVE``. Comparator output was emitted if ``results/`` or
  ``results.partial/`` holds any file; the named rerun is eligible only if none was emitted and the
  cause is one of the three Refute-side causes.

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
CAUSES = RERUN_CAUSES | {"none", "other"}


def _files(folder: Path) -> list[str]:
    return sorted(p.name for p in folder.iterdir()) if folder.is_dir() else []


def complete_verdict(results: Path) -> dict | None:
    """The C1 verdict of a complete ``results/`` folder, or None."""
    if _files(results) != sorted((*OUTPUTS, "provenance.json")):
        return None
    try:
        prov = json.loads((results / "provenance.json").read_text(encoding="utf-8"))
        for name in OUTPUTS:
            if hashlib.sha256((results / name).read_bytes()).hexdigest() != prov["outputs"][name]:
                return None
        v = json.loads((results / "verdicts.json").read_text(encoding="utf-8"))["verdicts"]["C1"]
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return v if isinstance(v, dict) and "verdict" in v else None


def effective(work: Path, cause: str) -> dict:
    if cause not in CAUSES:
        raise ValueError("unknown cause")
    v = complete_verdict(work / "results")
    if v is not None:
        return {
            "outcome": v["verdict"],
            "complete": True,
            "rerun_eligible": False,
            "cause": cause,
            "disclosure": verdict.DISCLOSURE,
        }
    emitted = bool(_files(work / "results") or _files(work / "results.partial"))
    return {
        "outcome": "INCONCLUSIVE",
        "complete": False,
        "output_emitted": emitted,
        "rerun_eligible": (not emitted) and cause in RERUN_CAUSES,
        "cause": cause,
        "disclosure": verdict.DISCLOSURE,
    }


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    opts = dict(zip(args[::2], args[1::2], strict=True))
    work = Path(opts["--work"])
    out = work / "effective.json"
    record = effective(work, opts.get("--cause", "none"))
    with open(out, "x", encoding="utf-8") as f:  # never overwritten
        f.write(json.dumps(record, sort_keys=True, indent=1) + "\n")
    print("effective: written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
