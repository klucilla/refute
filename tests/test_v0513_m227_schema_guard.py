"""The guard of step 2's schema unit (#227; the maintainer's decision AE1, #218 comment 7241935163,
revised after Codex's round): the output holds only fixed names, boolean aims, key paths and
types, never a value, even when a run writes to its streams or raises. It imports nothing from
``src/``. Exploratory, ``method_status: not_validated``."""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "docs" / "validation" / "v0.5.13" / "tools" / "m227_schema.py"
_spec = importlib.util.spec_from_file_location("m227_schema", TOOL)
sch = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sch)

SECRET_NUMBER = 0.123456789
SECRET_TEXT = "a reason text 987"


class Secret987Class:
    def __init__(self):
        self.inner = SECRET_NUMBER


def record():
    return {
        "state": "computed",
        "reason": SECRET_TEXT,
        "coverage": 42,
        "metrics": {"MES_sec": SECRET_NUMBER, "flag": True, "phase": None},
        "series": [1.0, 2.0],
        "arr": np.array([SECRET_NUMBER]),
        "np_scalar": np.float64(SECRET_NUMBER),
        "np_bool": np.bool_(True),
        "nested": [{"inner": SECRET_NUMBER}],
        "obj": Secret987Class(),
        "empty": {},
        "spec_correction_2_sha256": "f" * 64,
    }


def fake_runner(fixture):
    print(SECRET_TEXT, SECRET_NUMBER)
    recs = {name: record() for name in ("F1", "F1_trap", "F2", "U1", "F3", "F4")}
    return {"records": recs, "extras": {"outcome": "retained", "core": {"F1": record()}}}


def test_the_output_holds_only_paths_types_and_booleans():
    doc = sch.run(runner=fake_runner)
    text = json.dumps(doc)
    for leak in (str(SECRET_NUMBER), "987", "a reason text", "retained", "42", "Secret", "ffff"):
        assert leak not in text
    fields = doc["fixtures"][0]["fields"]
    assert fields["records.F2.metrics.MES_sec"] == "number"
    assert fields["records.F2.metrics.flag"] == "bool"
    assert fields["records.F2.metrics.phase"] == "null"
    assert fields["records.F2.state"] == "text"
    assert fields["records.F2.series"] == "list[number]"
    assert fields["records.F2.arr"] == "list[number]"
    assert fields["records.F2.np_scalar"] == "number"
    assert fields["records.F2.np_bool"] == "bool"
    assert fields["records.F2.nested[].inner"] == "number"
    assert fields["records.F2.obj"] == "object"
    assert fields["records.F2.empty"] == "dict(empty)"
    assert fields["records.F2.spec_correction_2_sha256"] == "text"
    assert all(type(v) is bool for f in doc["fixtures"] for v in f["aims"].values())


def test_a_key_that_carries_a_value_refuses_the_run():
    def runner(fixture):
        return {"records": {"F2": {"secret_987": 1.0}}, "extras": {}}

    with pytest.raises(ValueError):
        sch.run(runner=runner)


def test_an_exception_refuses_the_run_without_its_message():
    def runner(fixture):
        raise ValueError(SECRET_TEXT)

    with pytest.raises(ValueError) as info:
        sch.run(runner=runner)
    assert info.type is ValueError


def good_doc():
    return sch.run(runner=fake_runner)


@pytest.mark.parametrize(
    "mutate",
    [
        lambda d: d["fixtures"][0]["fields"].__setitem__("a.b", "computed"),
        lambda d: d["fixtures"][0]["fields"].__setitem__("a.b", 3.5),
        lambda d: d["fixtures"][0]["fields"].__setitem__("a.b", True),
        lambda d: d["fixtures"][0]["fields"].__setitem__("a b.c", "number"),
        lambda d: d["fixtures"][0]["fields"].__setitem__("a.secret_987", "number"),
        lambda d: d["fixtures"][0]["fields"].__setitem__("a.123", "number"),
        lambda d: d["fixtures"][0]["fields"].__setitem__("a.b", "object:Secret987"),
        lambda d: d["fixtures"][0]["fields"].__setitem__("a.b", "S1"),
        lambda d: d["fixtures"][0]["aims"].__setitem__("F2 computed", "yes"),
        lambda d: d["fixtures"][0]["aims"].__setitem__("an invented aim", True),
        lambda d: d["fixtures"][0].__setitem__("error", "error:ValueError"),
        lambda d: d["fixtures"][0].__setitem__("name", "compute_screen"),
        lambda d: d.__setitem__("note", "x"),
        lambda d: d.__setitem__("schema", sch.LABEL),
    ],
)
def test_the_guard_refuses_out_of_place_content(mutate):
    doc = good_doc()
    mutate(doc)
    with pytest.raises(ValueError):
        sch.check_output(doc)


def test_the_fixtures_are_new_designs_with_new_seeds():
    doc = json.loads(sch.RECIPES.read_text(encoding="utf-8"))
    recipes = [c["recipe"] for c in doc["cases"]]
    seeds = {r["seed"] for r in recipes if "seed" in r}
    norms = {sch.normalized(r) for r in recipes}
    for f in sch.FIXTURES:
        assert f["recipe"]["seed"] not in seeds
        assert sch.normalized(f["recipe"]) not in norms
    assert not sch.overlaps()


DRIVER = """
import importlib.util, os, sys, warnings
spec = importlib.util.spec_from_file_location("m", {tool!r})
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
m.DEST = m.Path({dest!r})
def runner(fixture):
    os.write(1, b"SENTINEL_FD1 0.123456789")
    os.write(2, b"SENTINEL_FD2 0.123456789")
    print("SENTINEL_PRINT", file=sys.__stderr__)
    warnings.warn("SENTINEL_WARNING")
    if {raise_!r}:
        raise ValueError("SENTINEL_ERROR 0.123456789")
    return {{"records": {{"F1": {{"state": "pass"}}}}, "extras": {{"outcome": None, "core": {{}}}}}}
m.default_runner = runner
sys.exit(m.main())
"""


@pytest.mark.parametrize("raise_", [False, True])
def test_the_process_streams_carry_only_a_fixed_word(tmp_path, raise_):
    driver = tmp_path / "driver.py"
    driver.write_text(
        DRIVER.format(tool=str(TOOL), dest=str(tmp_path / "absent.json"), raise_=raise_),
        encoding="utf-8",
    )
    env = dict(os.environ, REFUTE_RUN_OUT=str(tmp_path))
    proc = subprocess.run(
        [sys.executable, "-I", "-B", str(driver)], capture_output=True, env=env, timeout=120
    )
    out, err = proc.stdout.decode(), proc.stderr.decode()
    assert "SENTINEL" not in out + err
    assert "0.123456789" not in out + err
    assert err == ""
    if raise_:
        assert out.strip() == "refused"
        assert not (tmp_path / "schema.json").exists()
    else:
        assert out.strip() == '{"status": "ok"}'
        written = (tmp_path / "schema.json").read_text(encoding="utf-8")
        assert "SENTINEL" not in written
