"""Correction 3, revision 4, section 6 (lines 492 to 494): #227's 183 assertions on the src/
commit, in a separate JUnit: the 16 F1 assertions derived again under decision B
(``docs/validation/v0.5.13/manifests/m227-sc3-manifest.json``) and the other 167 of #227's frozen
manifest (``docs/validation/v0.5.13/manifests/m227-manifest.json``), one test ID each, named
``test_m227[<assertion id>]`` as in #227's probe.

**Outside automatic discovery.** The project collects only ``tests``, and this file's name does not
match ``test_*.py``. It runs only when named by ``docs/validation/v0.5.13/tools/m227_sc3_probe.py``
(the unit ``m227-sc3-probe``), which sets ``REFUTE_M227SC3_RUN`` and the bound SHA-256 values;
every test fails without them.

**Nothing is edited.** ``step2/probe_m227.py``, both manifests and ``step2/recipes.json`` are read,
each once, at import. The assertion list is #227's, in its order, with each of the 16 replaced by
the assertion of the same ID in the new manifest. Collection refuses unless the 16 IDs are a
subset of #227's, the new manifest names #227's manifest and the recipes by the SHA-256 of the
bytes read here, and the list holds 183 distinct IDs.

**What it runs and checks:** the same as #227's probe (``step2/probe_m227.py``): each case of
``step2/recipes.json`` once through ``tests/v0512_case_eval.py``, imported only inside a test, and
the checks by kind (``equal``, ``count``, ``rel``, ``interval``, ``phase``, ``cell``, ``legacy``),
copied from that file unchanged.

Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import copy
import hashlib
import json
import math
import os
import sys
from pathlib import Path

import pytest

S2 = Path(__file__).resolve().parent
ROOT = S2.parents[4]
MANIFESTS = ROOT / "docs" / "validation" / "v0.5.13" / "manifests"
STEP2 = ROOT / "docs" / "validation" / "v0.5.13" / "step2"
M227_BYTES = (MANIFESTS / "m227-manifest.json").read_bytes()
M227_SHA256 = hashlib.sha256(M227_BYTES).hexdigest()
SC3_BYTES = (MANIFESTS / "m227-sc3-manifest.json").read_bytes()
SC3_SHA256 = hashlib.sha256(SC3_BYTES).hexdigest()
RECIPES_BYTES = (STEP2 / "recipes.json").read_bytes()
RECIPES_SHA256 = hashlib.sha256(RECIPES_BYTES).hexdigest()
M227 = json.loads(M227_BYTES)
SC3 = json.loads(SC3_BYTES)
RECIPES = {c["id"]: c for c in json.loads(RECIPES_BYTES)["cases"]}
_NEW = {a["id"]: a for a in SC3["assertions"]}
_IDS_227 = [a["id"] for a in M227["assertions"]]
assert len(_NEW) == 16 and set(_NEW) <= set(_IDS_227), "the 16 are not a subset of #227's IDs"
assert SC3["frozen_manifest"]["sha256"] == M227_SHA256, "the new manifest names another #227"
assert SC3["inputs"]["recipes.json"] == RECIPES_SHA256, "the new manifest names other recipes"
ASSERTIONS = [_NEW.get(a["id"], a) for a in M227["assertions"]]
assert len(ASSERTIONS) == 183 and len({a["id"] for a in ASSERTIONS}) == 183, "not 183 IDs"
_CACHE: dict = {}
PHASE_TOL = 1e-9


@pytest.fixture(scope="session", autouse=True)
def _started_by_the_wrapper():
    assert os.environ.get("REFUTE_M227SC3_RUN") == "1", "not started by m227_sc3_probe.py"
    yield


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
    assert M227_SHA256 == os.environ.get("REFUTE_M227SC3_M227_SHA256"), "not the bound #227"
    assert SC3_SHA256 == os.environ.get("REFUTE_M227SC3_SC3_SHA256"), "not the bound new manifest"
    assert RECIPES_SHA256 == os.environ.get("REFUTE_M227SC3_RECIPES_SHA256"), "not the recipes"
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
