"""The phase caps of v0.5.23 (charter, section 4; lock-spec, section 7). Standard library only.

Every step of a run (``fetch.py fetch``, ``compare/run_c1.py``) calls :func:`refusal` before it
writes anything: the cumulative totals recorded so far under the phase folder (the parent of the
run's work folder, ``.cache/v0523/``) are summed, and the step refuses to start when any total has
reached 80% of its cap. Recorded totals:

- CPU seconds: ``python_cpu_seconds`` and ``git_cpu_seconds`` of every ``fetch.json``, and
  ``python_cpu_seconds`` of every ``provenance.json`` (in ``results/`` or ``results.partial/``);
- bytes received: ``bytes_received`` of every ``fetch.json``;
- disk: the bytes now under the phase folder, plus the cached inputs read in place
  (``.cache/v0522/inputs``). Nothing under the phase folder is deleted during the phase, so the
  last figure is the peak.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

CAPS = {"cpu_seconds": 3600.0, "bytes_received": 200_000_000, "disk_bytes": 1_000_000_000}
STOP_FRACTION = 0.8


def tree_bytes(root: Path) -> int:
    if root.is_file():
        return root.stat().st_size
    total = 0
    for dirpath, _dirs, names in os.walk(root):
        for name in names:
            try:
                total += os.lstat(Path(dirpath) / name).st_size
            except OSError:
                pass
    return total


def _records(phase: Path, name: str):
    for dirpath, _dirs, names in os.walk(phase):
        if name in names:
            try:
                yield json.loads((Path(dirpath) / name).read_text(encoding="utf-8"))
            except (OSError, ValueError):
                yield {}


def usage(phase: Path, inputs: list[Path] = ()) -> dict:
    cpu = 0.0
    received = 0
    for rec in _records(phase, "fetch.json"):
        cpu += float(rec.get("python_cpu_seconds", 0)) + float(rec.get("git_cpu_seconds", 0))
        received += int(rec.get("bytes_received", 0))
    for rec in _records(phase, "provenance.json"):
        cpu += float(rec.get("python_cpu_seconds", 0))
    disk = (tree_bytes(phase) if phase.exists() else 0) + sum(
        tree_bytes(p) for p in inputs if p.exists()
    )
    return {"cpu_seconds": round(cpu, 3), "bytes_received": received, "disk_bytes": disk}


def refusal(phase: Path, inputs: list[Path] = ()) -> str | None:
    """None if the step may start; else the token of the first cap reached (``cap_<name>``)."""
    used = usage(phase, inputs)
    for name, cap in CAPS.items():
        if used[name] >= STOP_FRACTION * cap:
            return "cap_" + name
    return None
