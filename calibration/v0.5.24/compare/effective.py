"""The effective outcome of one v0.5.24 run (lock-spec, section 5, step 2). Standard library only;
it reads records and starts no process.

    python -I -B effective.py --config DIR --work DIR --launched yes|no --cause TOKEN --out FILE

``DIR`` (``--work``) is the run's folder under ``.cache/v0524/``; it may not exist. ``--launched``
says whether the launcher started the run (its before-entry and a job); ``--cause`` is the cause
the launcher's after-entry records: ``exited``, ``wall_limit``, ``os_time_limit``, ``disk_full``,
``not_gone``, or ``launcher_lost`` (an after-entry written by ``launch.py --recover``).
It writes ``FILE``, a new file, and prints no value.

- **Not run** (R3-3): with no launch, the outcome is ``not_run``; nothing ran and a later start is
  allowed under the same approval. ``INCONCLUSIVE`` is only for a launched run.
- **Criterion 3** (R3-1) is met only if ``results/`` holds exactly the four fixed outputs, each with
  the SHA-256 ``provenance.json`` gives, re-verified on disk; ``c1.json`` holds exactly the fixed
  row IDs (``pins.json``, ``c1_expected_ids``), each once with a status; the provenance's inputs
  equal the SHA-256 of the bundle's ``c1_manifest.csv``, ``pins.json`` and ``inputs.json``; every
  file read is in ``inputs.json`` with exactly that SHA-256; and every digest is 64 hexadecimal
  digits. A deleted entry, a ``null`` or a wrong digest leaves it unmet.
- **The outcome** of a launched run is the verdict of ``verdicts.json`` only if criterion 3 is
  met; otherwise ``INCONCLUSIVE``.
- **The named rerun** (charter, section 8) is eligible only for a launched run that emitted no
  output (no file in ``results/`` or ``results.partial/``) for a Refute-side cause: ended at the
  limit (``wall_limit``, ``os_time_limit``), the launcher lost (killed, or the machine restarted),
  or the disk full.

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
RERUN_CAUSES = frozenset({"wall_limit", "os_time_limit", "launcher_lost", "disk_full"})
CAUSES = RERUN_CAUSES | {"exited", "not_gone"}
HEX = frozenset("0123456789abcdef")


def _files(folder: Path) -> list[str]:
    return sorted(p.name for p in folder.iterdir()) if folder.is_dir() else []


def _digest(value) -> bool:
    return isinstance(value, str) and len(value) == 64 and set(value) <= HEX


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def criterion3(config: Path, results: Path) -> tuple[bool, dict | None]:
    """(criterion 3 met, the C1 verdict record if the outputs are final)."""
    if _files(results) != sorted((*OUTPUTS, "provenance.json")):
        return False, None
    try:
        prov = json.loads((results / "provenance.json").read_text(encoding="utf-8"))
        outputs = prov["outputs"]
        if sorted(outputs) != sorted(OUTPUTS):
            return False, None
        for name in OUTPUTS:
            if not _digest(outputs[name]) or _sha(results / name) != outputs[name]:
                return False, None
        v = json.loads((results / "verdicts.json").read_text(encoding="utf-8"))["verdicts"]["C1"]
        c1 = json.loads((results / "c1.json").read_text(encoding="utf-8"))
        pins = json.loads((config / "pins.json").read_text(encoding="utf-8"))
        fixed = json.loads((config / "inputs.json").read_text(encoding="utf-8"))["c1_inputs"]
        rows = c1["rows"]
        ids = [r["id"] for r in rows]
        met = (
            sorted(ids) == sorted(pins["c1_expected_ids"])
            and len(ids) == len(set(ids))
            and all(isinstance(r.get("status"), str) for r in rows)
            and prov["inputs"] == {n: _sha(config / n) for n in CONFIG_FILES}
            and bool(prov["files_read"])
            and all(_digest(d) and fixed.get(rel) == d for rel, d in prov["files_read"].items())
            and sorted(c1["files_read"]) == sorted(set(prov["files_read"]) - {"SHA256SUMS"})
        )
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return False, None
    return bool(met), v if isinstance(v, dict) and "verdict" in v else None


def effective(config: Path, work: Path, launched: bool, cause: str) -> dict:
    if cause not in CAUSES:
        raise ValueError("unknown cause")
    record = {"cause": cause, "launched": launched, "disclosure": verdict.DISCLOSURE}
    if not launched:
        return {**record, "outcome": "not_run", "criterion_3_met": False, "rerun_eligible": False}
    met, v = criterion3(config, work / "results")
    emitted = bool(_files(work / "results") or _files(work / "results.partial"))
    return {
        **record,
        "outcome": v["verdict"] if met and v else "INCONCLUSIVE",
        "criterion_3_met": met,
        "output_emitted": emitted,
        "rerun_eligible": (not emitted) and cause in RERUN_CAUSES,
        "work_folder_exists": work.is_dir(),
    }


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) % 2:
        print("usage: options come in pairs")
        return 2
    opts = dict(zip(args[::2], args[1::2], strict=True))
    if opts.get("--launched") not in ("yes", "no"):
        print("usage: --launched yes|no")
        return 2
    record = effective(
        Path(opts["--config"]), Path(opts["--work"]), opts["--launched"] == "yes", opts["--cause"]
    )
    out = Path(opts["--out"])
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "x", encoding="utf-8", newline="\n") as f:  # never overwritten
        f.write(json.dumps(record, sort_keys=True, indent=1) + "\n")
    print("effective: written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
