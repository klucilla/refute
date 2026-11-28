"""Step 2 (#227), unit ``m227-schema``: exploratory, post hoc schema discovery (the maintainer's
decision AE1, #218, recorded at comment 7241935163), revised after Codex's round (REFUTED, five
findings, all applied).

    m227_schema.py

**The question:** what are the names and types of the fields that the screen's records emit?

**How.** It runs the screen of version 5 on seven NEW fixtures:
- it imports ``src/`` through the v0.5.12 evaluator ``tests/v0512_case_eval.py``, and never opens
  it for reading;
- none of the 47 cases of #223 runs;
- every seed (901 to 907) is one no case uses. Every recipe, normalized with the generator's
  defaults and without its seed, differs from every case's. Both are checked against
  ``docs/validation/v0.5.13/step2/recipes.json`` before anything runs.

Each fixture aims at the signatures of branches that emit different fields. Each aim is checked
in memory, by the record's state, and only the boolean result is published.

- S1, compute_screen: a box of 3e-3, a secondary 1.7 d away at 1e-3, a star record. Aims: F1
  assessed; F1_trap, F2, U1 and F3 computed.
- S2, compute_screen: a trapezoid of 0.03 (q 0.03, q_in 0.2), sigma 2e-5, a star record. Aims:
  F3 and F4 computed.
- S3, compute_screen: a trapezoid of 0.02 (q 0.03, q_in 0.5), sigma 2e-5, no star. Aims: F3
  unavailable beside a converged fit (F1_trap computed); F4 unavailable.
- S4, compute_screen: a box of 2e-3 with T = 0.5 d (T/P above 0.1). Aims: F2 unavailable; U1
  computed.
- S5, compute_screen with a failing gate: a box of 2.5e-3. Aim: ineligible (outcome null, empty
  core).
- S6, compute_screen: a box of 2e-3 with T = 3.0 d (no baseline). Aims: F1 not_assessed; F2 and
  U1 unavailable.
- S7, compute_screen: a trapezoid of 0.03 (q 0.03, q_in 0.15), sigma 1e-6, a star record, two odd
  fit cadences kept. Aims: F1_trap unavailable; F3 computed.

**The isolation.**
- **The streams.** Before any import beyond the standard library, the process's file descriptors
  1 and 2 go to the null device: native writes and warnings at import time go nowhere too. The
  one line of status goes out through a saved descriptor, and it is a fixed word.
- **Errors.** Any exception, anywhere, ends the run with ``refused``, and nothing is published.
  Exception messages and type names are never written.

**The output** (``$REFUTE_RUN_OUT/schema.json``), with only:
- the fixtures' fixed names and entries;
- each aim's fixed text and a boolean;
- for each fixture, each field's path and its type: ``number``, ``bool``, ``text``, ``null``,
  ``list[...]`` of those, ``dict(empty)`` or ``object``.

A path is built from dict keys only. Object classes are not named.

**The guard** (``check_output``) checks the output by position:
- every key at its place;
- every type in the vocabulary;
- every path segment an identifier of at most 48 characters, with no run of three or more digits
  except the literal ``sha256``;
- no text outside the fixed sets.

It refuses publication otherwise. The destination ``step2/schema.json`` must not exist.
``tests/test_v0513_m227_schema_guard.py`` proves the guard, without importing ``src/``.

**Allowed metadata.** The journal's pre-registered parameters (the recipes and seeds above, in the
unit file) and the launcher's telemetry (CPU, bytes, times) are metadata, not field values.

Labels: exploratory, post hoc schema discovery; method_status: not_validated.
"""

from __future__ import annotations

import json
import math
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
RECIPES = ROOT / "docs" / "validation" / "v0.5.13" / "step2" / "recipes.json"
DEST = ROOT / "docs" / "validation" / "v0.5.13" / "step2" / "schema.json"
LABEL = "exploratory, post hoc schema discovery"
SCHEMA = "refute-v0513-m227-schema-2"
STAR = {"disposition": None, "radius_rsun": 2.0, "radius_err_rsun": 0.1}
P, T0, T, SIGMA = 3.7, 1326.3, 2.5 / 24.0, 1e-4  # tests/v0512_fixtures.py defaults
FIXTURES = [
    {
        "name": "S1",
        "entry": "compute_screen",
        "recipe": {
            "model": "box",
            "depth": 3e-3,
            "seed": 901,
            "star": STAR,
            "secondary": {"offset_days": 1.7, "depth": 1e-3},
        },
        "aims": {
            "F1 assessed": ("F1", ("pass", "fail")),
            "F1_trap computed": ("F1_trap", ("computed",)),
            "F2 computed": ("F2", ("computed",)),
            "U1 computed": ("U1", ("computed",)),
            "F3 computed": ("F3", ("computed",)),
        },
    },
    {
        "name": "S2",
        "entry": "compute_screen",
        "recipe": {
            "model": "trapezoid",
            "trapezoid": {"depth": 0.03, "q": 0.03, "q_in": 0.2, "f0": 1.0},
            "sigma": 2e-5,
            "seed": 902,
            "star": STAR,
        },
        "aims": {
            "F3 computed": ("F3", ("computed",)),
            "F4 computed": ("F4", ("computed",)),
        },
    },
    {
        "name": "S3",
        "entry": "compute_screen",
        "recipe": {
            "model": "trapezoid",
            "trapezoid": {"depth": 0.02, "q": 0.03, "q_in": 0.5, "f0": 1.0},
            "sigma": 2e-5,
            "seed": 903,
        },
        "aims": {
            "F3 unavailable": ("F3", ("unavailable",)),
            "F4 unavailable": ("F4", ("unavailable",)),
            "F1_trap computed": ("F1_trap", ("computed",)),
        },
    },
    {
        "name": "S4",
        "entry": "compute_screen",
        "recipe": {"model": "box", "depth": 2e-3, "seed": 904, "duration": 0.5},
        "aims": {
            "F2 unavailable": ("F2", ("unavailable",)),
            "U1 computed": ("U1", ("computed",)),
        },
    },
    {
        "name": "S5",
        "entry": "compute_screen:failing_gate",
        "recipe": {"model": "box", "depth": 2.5e-3, "seed": 905},
        "aims": {"compute_screen ineligible": ("extras", ("ineligible",))},
    },
    {
        "name": "S6",
        "entry": "compute_screen",
        "recipe": {"model": "box", "depth": 2e-3, "seed": 906, "duration": 3.0},
        "aims": {
            "F1 not_assessed": ("F1", ("not_assessed",)),
            "F2 unavailable": ("F2", ("unavailable",)),
            "U1 unavailable": ("U1", ("unavailable",)),
        },
    },
    {
        "name": "S7",
        "entry": "compute_screen",
        "recipe": {
            "model": "trapezoid",
            "trapezoid": {"depth": 0.03, "q": 0.03, "q_in": 0.15, "f0": 1.0},
            "sigma": 1e-6,
            "seed": 907,
            "star": STAR,
            "mods": [{"name": "drop_odd_fit_but", "keep": 2}],
        },
        "aims": {
            "F1_trap unavailable": ("F1_trap", ("unavailable",)),
            "F3 computed": ("F3", ("computed",)),
        },
    },
]
NAMES = {f["name"] for f in FIXTURES}
ENTRIES = {f["entry"] for f in FIXTURES}
AIMS = {a for f in FIXTURES for a in f["aims"]}
TYPES = {"number", "bool", "text", "null", "dict(empty)", "object"}
_ELEM = "number|bool|text|null|list|dict|object"
LIST = re.compile(rf"^list\[({_ELEM}|empty)(,({_ELEM}))*\]$")
IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{0,47}$")
DIGITS = re.compile(r"[0-9]{3,}")


def segment_ok(seg: str) -> bool:
    base = seg[:-2] if seg.endswith("[]") else seg
    return bool(IDENT.match(base)) and not DIGITS.search(base.replace("sha256", ""))


def kind(x) -> str:
    if x is None:
        return "null"
    numpy_bool = type(x).__module__ == "numpy" and type(x).__name__ in ("bool_", "bool")
    if isinstance(x, bool) or numpy_bool:
        return "bool"
    if hasattr(x, "shape") and type(x).__module__ == "numpy":
        return "list" if getattr(x, "shape", ()) != () else "number"
    if isinstance(x, int | float):
        return "number"
    if isinstance(x, str):
        return "text"
    if isinstance(x, dict):
        return "dict"
    if isinstance(x, list | tuple):
        return "list"
    return "object"


def shape(obj, path: str, out: dict) -> None:
    """Fill out[path] = type for every leaf; paths come from dict keys only."""
    k = kind(obj)
    if k == "dict":
        if not obj:
            out[path] = "dict(empty)"
        for key in sorted(obj, key=str):
            if not (isinstance(key, str) and segment_ok(key)):
                raise ValueError("refused")
            shape(obj[key], f"{path}.{key}" if path else key, out)
    elif k == "list":
        items = list(obj.tolist()) if hasattr(obj, "tolist") else list(obj)
        elems = sorted({kind(e) for e in items}) or ["empty"]
        out[path] = "list[" + ",".join(elems) + "]"
        for e in items:
            if kind(e) == "dict":
                shape(e, f"{path}[]", out)
    elif k == "object":
        out[path] = "object"
        if hasattr(obj, "__dict__"):
            shape(vars(obj), f"{path}[]", out)
    else:
        out[path] = k


def check_output(doc) -> None:
    """Refuse anything that is not, at its position, a fixed key, a fixed text, a type token, a
    key path or a boolean aim result."""

    def bad():
        raise ValueError("refused")

    if not isinstance(doc, dict) or set(doc) != {"schema", "labels", "fixtures"}:
        bad()
    if doc["schema"] != SCHEMA or doc["labels"] != [LABEL, "method_status: not_validated"]:
        bad()
    if not isinstance(doc["fixtures"], list) or len(doc["fixtures"]) != len(FIXTURES):
        bad()
    for item in doc["fixtures"]:
        if not isinstance(item, dict) or set(item) != {"name", "entry", "aims", "fields"}:
            bad()
        if item["name"] not in NAMES or item["entry"] not in ENTRIES:
            bad()
        aims = item["aims"]
        if not isinstance(aims, dict) or not set(aims) <= AIMS:
            bad()
        if not all(type(v) is bool for v in aims.values()):
            bad()
        fields = item["fields"]
        if not isinstance(fields, dict):
            bad()
        for path, typ in fields.items():
            if not isinstance(path, str) or not isinstance(typ, str):
                bad()
            if not all(segment_ok(s) for s in path.split(".")):
                bad()
            if typ not in TYPES and not LIST.match(typ):
                bad()


def normalized(recipe: dict) -> str:
    r = {k: v for k, v in recipe.items() if k != "seed"}
    defaults = {"period": P, "t0": T0, "duration": T, "model": "null", "sigma": SIGMA, "mods": []}
    for k, v in defaults.items():
        r.setdefault(k, v)

    def enc(x):
        if isinstance(x, float) and math.isnan(x):
            return "NaN"
        return x

    return json.dumps(r, sort_keys=True, default=enc, allow_nan=True)


def overlaps() -> bool:
    doc = json.loads(RECIPES.read_text(encoding="utf-8"))
    recipes = [c["recipe"] for c in doc["cases"]]
    seeds = {r["seed"] for r in recipes if "seed" in r}
    norms = {normalized(r) for r in recipes}
    return any(f["recipe"]["seed"] in seeds or normalized(f["recipe"]) in norms for f in FIXTURES)


def state_of(result: dict, record: str):
    if record == "extras":
        ex = result["extras"]
        return "ineligible" if ex.get("outcome") is None and not ex.get("core") else "other"
    rec = result["records"].get(record) or {}
    return rec.get("state")


def default_runner(fixture: dict) -> dict:
    sys.path.insert(0, str(ROOT / "tests"))
    import v0512_case_eval as ev  # noqa: PLC0415

    if fixture["entry"] != "compute_screen:failing_gate":
        case = {"recipe": fixture["recipe"], "entry": fixture["entry"], "patches": []}
        recs, extras = ev.records(case)
        return {"records": recs, "extras": extras}
    from types import SimpleNamespace  # noqa: PLC0415

    import v0512_fixtures as fx  # noqa: PLC0415
    from refute.core.verdict import Severity, TestResult, TestStatus  # noqa: PLC0415

    s = ev.screen()
    fixture_ = fx.build(fixture["recipe"])
    flat = SimpleNamespace(time=fixture_["t"], flux=fixture_["f"], flux_err=fixture_["s"])
    cand = SimpleNamespace(
        period=fixture_["period"], t0=fixture_["t0"], duration=fixture_["duration"]
    )
    gate = [
        TestResult("snr", TestStatus.FAIL, Severity.GATE, "gate", coverage=10, coverage_unit="u")
    ]
    rec = s.compute_screen(flat, cand, gate, None)
    extras = {"outcome": rec["outcome"], "core": rec["core"]}
    return {"records": {"F1": rec["core"].get("F1"), **rec["report_only"]}, "extras": extras}


def run(fixtures=FIXTURES, runner=None) -> dict:
    runner = runner or globals()["default_runner"]
    out = {"schema": SCHEMA, "labels": [LABEL, "method_status: not_validated"], "fixtures": []}
    for fx_ in fixtures:
        result = runner(fx_)
        fields: dict = {}
        shape(result, "", fields)
        aims = {aim: state_of(result, rec) in states for aim, (rec, states) in fx_["aims"].items()}
        out["fixtures"].append(
            {"name": fx_["name"], "entry": fx_["entry"], "aims": aims, "fields": fields}
        )
    check_output(out)
    return out


def main() -> int:
    status = os.fdopen(os.dup(1), "w", encoding="utf-8")
    null = os.open(os.devnull, os.O_WRONLY)
    os.dup2(null, 1)
    os.dup2(null, 2)
    sys.stdout = sys.stderr = open(os.devnull, "w", encoding="utf-8")  # noqa: SIM115
    try:
        import logging  # noqa: PLC0415
        import warnings  # noqa: PLC0415

        logging.disable(logging.CRITICAL)
        warnings.simplefilter("ignore")
        if DEST.exists() or overlaps():
            status.write("refused\n")
            status.flush()
            return 1
        doc = run()
        data = json.dumps(doc, indent=1, sort_keys=True) + "\n"
        (Path(os.environ["REFUTE_RUN_OUT"]) / "schema.json").write_text(
            data, encoding="utf-8", newline="\n"
        )
    except BaseException:  # noqa: BLE001 - nothing of an error is written
        status.write("refused\n")
        status.flush()
        return 1
    status.write('{"status": "ok"}\n')
    status.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
