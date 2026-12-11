"""R2-B10, R3-5: the disk-admission pair, re-driven against v0.5.23's ``budget.py``.

Round 2 compared the old fixture's download reservation with a different after-state. Here both
sides use the same behavioral fixture: the disk already used is 10 MB under the revision's own stop
point, and the next step needs 50 MB of disk. v0.5.24's counterpart is
``tests/test_v0524_c1.py::test_r2_b10_r3_5_a_start_whose_reservation_passes_the_disk_cap_is_refused``.

v0.5.23 stops at ``STOP_FRACTION * CAPS["disk_bytes"]`` (0.8 GB of 1 GB) and has no disk reservation
for a step (its ``reserve`` argument is a download reservation, 0 for a step that downloads
nothing). The first test is expected to FAIL here: the start is admitted. The control is expected to
pass: at 10 MB over the stop point, v0.5.23 refuses, so the refusal path is reachable with this
fixture. ``calibration/v0.5.23/`` is unchanged since ``0c3dadea``. Run outside ``tests/`` (not
collected by CI) with ``scripts/run_tests_affinity.ps1 -Tests <this file>``; counts from its JUnit
file. Synthetic data only; no network.
"""

from __future__ import annotations

import importlib
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
OLD = ROOT / "calibration" / "v0.5.23"
MODULES = ("c1", "common", "verdict", "run_c1", "effective", "budget")
MARKER = "open('launched.txt', 'w').write('x')"
STEP_DISK = 50_000_000  # what the next step writes


@pytest.fixture
def budget(monkeypatch):
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    for name in MODULES:
        monkeypatch.delitem(sys.modules, name, raising=False)
    monkeypatch.syspath_prepend(str(OLD))
    yield importlib.import_module("budget")
    for name in MODULES:
        sys.modules.pop(name, None)


def _launched_after(budget, tmp_path: Path, used: int) -> bool:
    """One recorded attempt with ``used`` disk bytes, then a step that writes a marker."""
    phase, work = tmp_path / "phase", tmp_path / "work"
    work.mkdir()
    budget.append(phase, {"kind": "start", "attempt": "a", "reserve_bytes": 0})
    budget.append(phase, {"kind": "end", "attempt": "a", "cpu_seconds": 1.0,
                          "disk_peak": used, "bytes_received": 0})  # fmt: skip
    cwd = os.getcwd()
    os.chdir(work)
    try:
        budget.run_step(phase, "compare", work, [], 0, [sys.executable, "-c", MARKER])
    finally:
        os.chdir(cwd)
    return (work / "launched.txt").exists()


def _stop_point(budget) -> int:
    return int(budget.STOP_FRACTION * budget.CAPS["disk_bytes"])


def test_r3_5_a_start_whose_disk_need_passes_the_stop_point_is_refused(budget, tmp_path):
    used = _stop_point(budget) - 10_000_000
    assert used + STEP_DISK > _stop_point(budget)
    assert not _launched_after(budget, tmp_path, used), "admitted: the step's disk is not reserved"


def test_r3_5_control_a_start_over_the_stop_point_is_refused(budget, tmp_path):
    assert not _launched_after(budget, tmp_path, _stop_point(budget) + 10_000_000)
