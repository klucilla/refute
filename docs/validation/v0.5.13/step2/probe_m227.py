"""Step 2 (#227), the probe: every assertion of the frozen branch-to-assertion manifest
(``docs/validation/v0.5.13/manifests/m227-manifest.json``), one test ID each.

**Outside automatic discovery.** The project collects only ``tests`` (``testpaths`` in
``pyproject.toml``), and this file's name does not match ``test_*.py``. It runs only when named
explicitly, by the unit ``m227-probe``, once, after the maintainer approves the probe in #218 and
the receipt check passes (the approved plan, ``step2/plan-proposed-r2.md``, section 3).

**What it runs.** Each case of ``step2/recipes.json`` (with its seed: the real #223 case), once,
through the v0.5.12 evaluator ``tests/v0512_case_eval.py``, imported only inside the test, so
that collection runs no case and imports no ``src/`` module.

**The manifest's identity.** The file is read once at import; every test first checks that the
SHA-256 of those bytes equals the binding's (``manifests/m227-binding.json``), and fails
otherwise (AH2, item 4).

**The checks, by the manifest's kind:**
- ``equal``: a text equal to the expected one (the state ``computed`` of F2 and U1 where the
  legacy test does not check it);
- ``count``: an integer within the frozen range (both roundings of a tie);
- ``rel``: ``|value - expected| <= rtol * |expected|`` (``rtol`` 0 is equality);
- ``interval``: within the frozen interval;
- every value is a real number (int, float or a numpy real scalar; never a bool or a text);
- ``phase``: the phase lies in ``[0, 1)``; the returned cell, ``j = round(phase / step)`` with
  ``|phase - j step| <= 1e-9`` and ``0 <= j < n_cells`` (no wraparound), is one of the frozen
  cells;
- ``cell``: the value at the returned cell (read from ``phase_key`` in the same record) within
  that cell's frozen interval; a cell outside the frozen ones fails (AF1);
- ``legacy``: the v0.5.12 rule, ``|value - expected| <= max(atol, rtol * |expected|)``.

Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import copy
import hashlib
import json
import math
import sys
from pathlib import Path

import pytest

STEP2 = Path(__file__).resolve().parent
ROOT = STEP2.parents[3]
MANIFEST_PATH = STEP2.parent / "manifests" / "m227-manifest.json"
BINDING_PATH = STEP2.parent / "manifests" / "m227-binding.json"
# The manifest is read ONCE; its SHA-256 is computed on those same bytes, and every test fails
# unless it equals the binding's (AH2, item 4). Collection needs no binding (m227-collect runs
# before it exists); the check runs in each test.
MANIFEST_BYTES = MANIFEST_PATH.read_bytes()
MANIFEST_SHA256 = hashlib.sha256(MANIFEST_BYTES).hexdigest()
MANIFEST = json.loads(MANIFEST_BYTES)
RECIPES = {
    c["id"]: c for c in json.loads((STEP2 / "recipes.json").read_text(encoding="utf-8"))["cases"]
}
ASSERTIONS = MANIFEST["assertions"]
_CACHE: dict = {}
PHASE_TOL = 1e-9


def _records(case_id: str) -> dict:
    if case_id not in _CACHE:
        sys.path.insert(0, str(ROOT / "tests"))
        import v0512_case_eval as ev  # noqa: PLC0415 - imported only when a test runs

        c = copy.deepcopy(RECIPES[case_id])
        recs, _ = ev.records({"recipe": c["recipe"], "entry": c["entry"], "patches": c["patches"]})
        _CACHE[case_id] = recs
    return _CACHE[case_id]


def _get(record, key: str):
    cur = record
    for part in key.split("."):
        assert isinstance(cur, dict) and part in cur, f"missing key {key}"
        cur = cur[part]
    return cur


def _number(value) -> float:
    """A real number: a Python int or float, or a numpy integer or floating scalar. Booleans,
    texts and every other type fail (no coercion)."""
    numpy_real = type(value).__module__ == "numpy" and (
        type(value).__name__.startswith(("float", "int", "uint"))
    )
    assert not isinstance(value, bool), "a boolean where a number is expected"
    assert isinstance(value, int | float) or numpy_real, "not a number"
    x = float(value)
    assert math.isfinite(x), "not finite"
    return x


def _cell(phase, step: float, n_cells: int) -> int:
    """The grid cell of a reported phase: phi_j = j (T/4)/P, j in [0, n_cells), phase in [0, 1)."""
    x = _number(phase)
    assert 0.0 <= x < 1.0, "the phase is outside [0, 1)"
    j = round(x / step)
    assert abs(x - j * step) <= PHASE_TOL, "the phase is not a grid phase"
    assert 0 <= j < n_cells, "the cell index is outside the grid"
    return int(j)


@pytest.mark.parametrize("a", ASSERTIONS, ids=[a["id"] for a in ASSERTIONS])
def test_m227(a):
    bound = json.loads(BINDING_PATH.read_bytes())["manifest"]["sha256"]
    assert MANIFEST_SHA256 == bound, "the manifest this test loaded is not the bound one"
    record = _records(a["case"]).get(a["record"])
    assert isinstance(record, dict), "the record is absent"
    value = _get(record, a["key"])
    kind = a["kind"]
    if kind == "equal":
        assert isinstance(value, str) and value == a["expected"]
    elif kind == "count":
        x = _number(value)
        assert x == round(x), "not an integer"
        assert a["range"][0] <= x <= a["range"][1]
    elif kind == "rel":
        x = _number(value)
        assert abs(x - a["expected"]) <= a["rtol"] * abs(a["expected"])
    elif kind == "interval":
        x = _number(value)
        assert a["interval"][0] <= x <= a["interval"][1]
    elif kind == "phase":
        assert _cell(value, a["grid_step"], a["n_cells"]) in a["cells"]
    elif kind == "cell":
        j = _cell(_get(record, a["phase_key"]), a["grid_step"], a["n_cells"])
        assert str(j) in a["by_cell"], f"the returned cell {j} is outside the frozen cells"
        lo, hi = a["by_cell"][str(j)]
        assert lo <= _number(value) <= hi
    elif kind == "legacy":
        x = _number(value)
        assert abs(x - a["expected"]) <= max(a["atol"], a["rtol"] * abs(a["expected"]))
    else:
        pytest.fail(f"unknown kind {kind}")
