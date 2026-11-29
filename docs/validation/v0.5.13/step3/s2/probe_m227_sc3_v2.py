"""Correction 3, revision 4, section 6 (lines 492 to 494): #227's 183 assertions on the src/
commit, in a separate JUnit: the 16 F1 assertions derived again under decision B
(``docs/validation/v0.5.13/manifests/m227-sc3-manifest.json``) and the other 167 of #227's frozen
manifest (``docs/validation/v0.5.13/manifests/m227-manifest.json``), one test ID each, named
``test_m227[<assertion id>]`` as in #227's probe.

**Version 2 (BD1, #218).** It replaces ``probe_m227_sc3.py`` (commit ``506d6f32``, kept unedited
as a record; its approval was voided by BD0 after Codex's BC1 round). It changes only:
- **the single use** (BC1, finding 5), as in #227's probe (``step2/probe_m227.py``, ``_claim``):
  a session fixture, before the first case, requires the run's single-use credential and the
  wrapper's consumption marker, created exclusively before pytest started and bound to the src/
  commit and to the SHA-256 of the three files of this procedure (this probe, the wrapper
  ``tools/m227_sc3_probe_v2.py`` and the unit ``units/m227-sc3-probe-v2.json``), and claims the
  run exclusively (``<marker>.claim``, mode ``"x"``); the marker must name the unit's only
  launch in the meter's journal, still open; a direct or repeated pytest call fails every test
  before any case;
- **the code that runs** (BC1, finding 3): the same fixture, before the first case, refuses unless
  ``src/`` in the working tree equals the src/ commit's, with no untracked or ignored file other
  than ``__pycache__`` bytecode (never read: this run's bytecode prefix is its own folder), and
  ``refute`` is imported from this checkout's ``src/refute`` (``refute.__file__`` and
  ``refute.__path__``);
- **the overlay rows** (BC1, finding 2): collection refuses unless the new manifest holds exactly
  16 assertion rows with 16 distinct IDs, all among #227's 183.

**Outside automatic discovery.** The project collects only ``tests``, and this file's name does not
match ``test_*.py``. It runs only when named by
``docs/validation/v0.5.13/tools/m227_sc3_probe_v2.py`` (the unit ``m227-sc3-probe-v2``).
``--collect-only`` runs no fixture and no case.

**Nothing is edited.** ``step2/probe_m227.py``, both manifests and ``step2/recipes.json`` are read,
each once, at import. The assertion list is #227's, in its order, with each of the 16 replaced by
the assertion of the same ID in the new manifest. Collection also refuses unless the new manifest
names #227's manifest and the recipes by the SHA-256 of the bytes read here, and the list holds 183
distinct IDs.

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
import re
import subprocess
import sys
from pathlib import Path

import pytest

S2 = Path(__file__).resolve().parent
ROOT = S2.parents[4]
MANIFESTS = ROOT / "docs" / "validation" / "v0.5.13" / "manifests"
STEP2 = ROOT / "docs" / "validation" / "v0.5.13" / "step2"
SRC_COMMIT = "774ce6e8a76d3d48b18a9c88b8b7bc767041359f"  # named by the maintainer (BD1)
PROBE_REL = "docs/validation/v0.5.13/step3/s2/probe_m227_sc3_v2.py"
WRAPPER_REL = "docs/validation/v0.5.13/tools/m227_sc3_probe_v2.py"
UNIT_REL = "docs/validation/v0.5.13/units/m227-sc3-probe-v2.json"
UNIT_NAME = "m227-sc3-probe-v2"
M227_BYTES = (MANIFESTS / "m227-manifest.json").read_bytes()
M227_SHA256 = hashlib.sha256(M227_BYTES).hexdigest()
SC3_BYTES = (MANIFESTS / "m227-sc3-manifest.json").read_bytes()
SC3_SHA256 = hashlib.sha256(SC3_BYTES).hexdigest()
RECIPES_BYTES = (STEP2 / "recipes.json").read_bytes()
RECIPES_SHA256 = hashlib.sha256(RECIPES_BYTES).hexdigest()
M227 = json.loads(M227_BYTES)
SC3 = json.loads(SC3_BYTES)
RECIPES = {c["id"]: c for c in json.loads(RECIPES_BYTES)["cases"]}
_IDS_227 = [a["id"] for a in M227["assertions"]]
_ROW_IDS = [a["id"] for a in SC3["assertions"]]
assert len(_ROW_IDS) == 16 and len(set(_ROW_IDS)) == 16, "not 16 overlay rows with distinct IDs"
assert set(_ROW_IDS) <= set(_IDS_227), "the 16 are not a subset of #227's IDs"
_NEW = {a["id"]: a for a in SC3["assertions"]}
assert SC3["frozen_manifest"]["sha256"] == M227_SHA256, "the new manifest names another #227"
assert SC3["inputs"]["recipes.json"] == RECIPES_SHA256, "the new manifest names other recipes"
ASSERTIONS = [_NEW.get(a["id"], a) for a in M227["assertions"]]
assert len(ASSERTIONS) == 183 and len({a["id"] for a in ASSERTIONS}) == 183, "not 183 IDs"
_CACHE: dict = {}
PHASE_TOL = 1e-9


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def binding_key(src_commit: str, files: dict) -> str:
    """The consumption key: the SHA-256 of the canonical JSON of the src/ commit and the three
    files' SHA-256 (the same function as the wrapper's)."""
    doc = {"src_commit": src_commit, "files": dict(sorted(files.items()))}
    return _sha(json.dumps(doc, sort_keys=True, separators=(",", ":")).encode("utf-8"))


@pytest.fixture(scope="session", autouse=True)
def _claim():
    """Before the first case is evaluated: this pytest process must be the run that
    ``m227_sc3_probe_v2.py`` started (its single-use credential and its consumption marker,
    bound to the src/ commit and the three files), it claims the run exclusively, and the code
    it will run is the checkout's ``src/``, equal to the src/ commit's."""
    token = os.environ.get("REFUTE_M227SC3_TOKEN", "")
    key = os.environ.get("REFUTE_M227SC3_KEY", "")
    assert token and re.fullmatch(r"[0-9a-f]{64}", key), "not started by m227_sc3_probe_v2.py"
    marker = S2 / f"m227-sc3-probe-v2-consumed-{key[:16]}.json"
    m = json.loads(marker.read_bytes())
    tsha = _sha(token.encode("utf-8"))
    assert m.get("key") == key and m.get("token_sha256") == tsha, "not this launch"
    files = m.get("files") or {}
    assert sorted(files) == sorted((PROBE_REL, WRAPPER_REL, UNIT_REL)), "not this procedure"
    assert m.get("src_commit") == SRC_COMMIT, "the marker names another src/ commit"
    assert binding_key(SRC_COMMIT, files) == key, "the marker's key is not its binding"
    assert files[PROBE_REL] == _sha(Path(__file__).read_bytes()), "not this probe's bytes"
    log = ROOT / "docs" / "validation" / "v0.5.13" / "log.jsonl"
    entries = [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines() if x.strip()]
    launches = [e for e in entries if e.get("event") == "before" and e.get("unit") == UNIT_NAME]
    assert len(launches) == 1, "not the unit's only launch"
    assert launches[0].get("attempt_id") == m.get("attempt_id"), "the marker names another launch"
    assert not any(
        e.get("event") in ("after", "abandoned") and e.get("attempt_id") == m.get("attempt_id")
        for e in entries
    ), "the unit's launch is not open"
    tree = subprocess.run(  # noqa: S603
        ["git", "diff", "--quiet", SRC_COMMIT, "--", "src/"],  # noqa: S607
        cwd=ROOT,
        capture_output=True,
        check=False,
    )
    untracked = subprocess.run(  # noqa: S603
        ["git", "ls-files", "--others", "--", "src/"],  # noqa: S607
        cwd=ROOT,
        capture_output=True,
        check=False,
    )
    assert tree.returncode == 0, "src/ in the working tree differs from the src/ commit"
    stray = [
        p
        for p in untracked.stdout.decode().replace("\\", "/").splitlines()
        if p.strip()
        and not ("__pycache__" in p.split("/")[:-1] and p.endswith(".pyc"))  # never read here
    ]
    assert untracked.returncode == 0 and not stray, "untracked or ignored files in src/"
    import refute  # noqa: PLC0415 - checked before the first case, never at collection

    want = (ROOT / "src" / "refute").resolve()
    assert Path(refute.__file__).resolve() == want / "__init__.py", "refute is not src/refute"
    assert [Path(p).resolve() for p in refute.__path__] == [want], "refute's path is not src/"
    with open(marker.with_suffix(".claim"), "x", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps({"pid": os.getpid(), "token_sha256": tsha}) + "\n")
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
