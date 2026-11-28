"""Step 2 (#227), unit ``m227-complete``: the completeness check of the manifest, and the
generator's import and file guard (the approved plan, ``step2/plan-proposed-r2.md``, items 1 and
5, and section 3, unit 3).

    m227_complete.py

**Completeness** (item 5: every case, branch, entry point, fault injection and section 5 output
field appears exactly once in the map):
- the manifest's cases are the 47 of ``step2/recipes.json``, in order, each once, with the same
  entry, branches and patches;
- for each C case, the records of its entry point are exactly those the generator maps, and each
  record's fields are exactly the schema's keys of that record (``step2/schema.json``), each once,
  in exactly one of the three classes;
- each asserted field has one test ID, unique, of the form ``<probe>::test_m227[<id>]``, and one
  entry in ``assertions``; each field not asserted has a reason;
- each assertion's key is an exact key of the schema (AE2);
- the counts of the manifest equal the recount.

**The guard** (item 1: the generator never loads ``cases.json``, the oracle or ``src/``):
- the generator runs again in a clean, isolated process (``m227_guard.py``, ``-I -B``), into a
  scratch folder of this run, with the audit hook, the import refusal and the fixture wrapper
  installed before it loads (Codex manifest round 1, finding 5);
- every file it opens is one of: the generator, ``tests/v0512_fixtures.py``,
  ``step2/recipes.json``, ``step2/schema.json`` (or the bytecode cache of those two modules), the
  scratch folder, the Python installation or the virtual environment; any other file fails;
- no module of ``refute``, ``v0512_oracles`` or ``v0512_case_eval`` is imported or attempted;
- no recipe passed to ``v0512_fixtures.build`` carries a seed, from the first call;
- the regenerated manifest and README are byte-identical to the stored ones;
- each assertion's case, record, key and parameters equal its field in the map.

Writes ``$REFUTE_RUN_OUT/complete.json`` and prints it. Exit 3 on any failure.
Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
STEP2 = ROOT / "docs" / "validation" / "v0.5.13" / "step2"
GENERATOR = ROOT / "docs" / "validation" / "v0.5.13" / "tools" / "m227_expect.py"
PROBE = "docs/validation/v0.5.13/step2/probe_m227.py"
CLASSES = {"exact", "model interval", "realization-dependent"}
RECORDS = {
    "compute_screen": ["F1", "F1_trap", "F2", "U1", "F3", "F4"],
    "f1_box": ["F1"],
    "report_only": ["F1_trap", "F2", "U1", "F3", "F4"],
}
GUARD = ROOT / "docs" / "validation" / "v0.5.13" / "tools" / "m227_guard.py"
MANIFEST = ROOT / "docs" / "validation" / "v0.5.13" / "manifests" / "m227-manifest.json"
README = ROOT / "docs" / "validation" / "v0.5.13" / "manifests" / "m227-manifest-README.md"
ALLOWED = {
    "docs/validation/v0.5.13/tools/m227_expect.py",
    "tests/v0512_fixtures.py",
    "docs/validation/v0.5.13/step2/recipes.json",
    "docs/validation/v0.5.13/step2/schema.json",
}


def completeness(manifest: dict, recipes: dict, schema: dict) -> list[str]:
    bad: list[str] = []
    keys = {k for f in schema["fixtures"] for k in f["fields"]}
    by_rec: dict[str, set] = {}
    for k in keys:
        if k.startswith("records."):
            rec, _, rest = k[len("records.") :].partition(".")
            if rest:
                by_rec.setdefault(rec, set()).add(rest)
    cases, rcases = manifest["cases"], recipes["cases"]
    if [c["id"] for c in cases] != [c["id"] for c in rcases]:
        bad.append("the cases differ from recipes.json, or their order")
    if len({c["id"] for c in cases}) != len(cases):
        bad.append("a case appears twice")
    test_ids, a_ids = [], []
    recount = {k: 0 for k in CLASSES}
    asserted, not_asserted = 0, 0
    for c, r in zip(cases, rcases, strict=False):
        for k in ("entry", "branches", "patches"):
            if c.get(k) != r.get(k):
                bad.append(f"{c['id']}: {k} differs from recipes.json")
        if not c["id"].startswith("C"):
            if c.get("fields") or not c.get("note"):
                bad.append(f"{c['id']}: an N or R case with fields, or without its note")
            continue
        if list(c["fields"]) != RECORDS[c["entry"]]:
            bad.append(f"{c['id']}: the records differ from those of entry {c['entry']}")
        for rec, fields in c["fields"].items():
            if set(fields) != by_rec.get(rec, set()):
                bad.append(f"{c['id']} {rec}: the fields differ from the schema's keys")
            for key, spec in fields.items():
                if spec.get("class") not in CLASSES:
                    bad.append(f"{c['id']} {rec}.{key}: no class")
                    continue
                recount[spec["class"]] += 1
                if spec.get("assert"):
                    asserted += 1
                    tid = f"{c['id']}-{rec}-{key}"
                    if spec.get("test_id") != f"{PROBE}::test_m227[{tid}]":
                        bad.append(f"{tid}: the test ID is not the frozen form")
                    test_ids.append(spec.get("test_id"))
                    if f"records.{rec}.{key}" not in keys:
                        bad.append(f"{tid}: the key is not a key of the schema")
                else:
                    not_asserted += 1
                    if not spec.get("reason"):
                        bad.append(f"{c['id']} {rec}.{key}: not asserted, with no reason")
    fields_by = {
        (c["id"], rec, key): spec
        for c in cases
        for rec, fields in c.get("fields", {}).items()
        for key, spec in fields.items()
    }
    for a in manifest["assertions"]:
        a_ids.append(a["id"])
        if f"records.{a['record']}.{a['key']}" not in keys:
            bad.append(f"{a['id']}: the key is not a key of the schema")
        spec = fields_by.get((a["case"], a["record"], a["key"]))
        if a["id"] != f"{a['case']}-{a['record']}-{a['key']}":
            bad.append(f"{a['id']}: the ID is not built from its case, record and key")
        if spec is None or not spec.get("assert"):
            bad.append(f"{a['id']}: no asserted field of the map at its case, record and key")
            continue
        same = {k: v for k, v in spec.items() if k not in ("class", "assert")}
        mine = {k: v for k, v in a.items() if k not in ("id", "case", "record", "key")}
        if same != mine:
            bad.append(f"{a['id']}: its parameters differ from the map's field")
    if len(set(test_ids)) != len(test_ids) or len(set(a_ids)) != len(a_ids):
        bad.append("a test ID or an assertion ID appears twice")
    if sorted(a_ids) != sorted(t.split("[", 1)[1][:-1] for t in test_ids if t):
        bad.append("the assertions differ from the asserted fields")
    counts = manifest["counts"]
    if (
        counts["cases"] != len(cases)
        or counts["assertions"] != asserted
        or counts["not_asserted"] != not_asserted
        or counts["fields_by_class"] != recount
    ):
        bad.append("the manifest's counts differ from the recount")
    if manifest.get("strict_expected_failures") != []:
        bad.append("a strict expected failure is listed")
    return bad


def allowed_file(rel: str) -> bool:
    """An input of the generator, or its own bytecode cache (read, never written: -B)."""
    if rel in ALLOWED:
        return True
    p = Path(rel)
    return (
        p.parent.name == "__pycache__"
        and p.suffix == ".pyc"
        and (p.parent.parent / (p.name.split(".")[0] + ".py")).as_posix() in ALLOWED
    )


def guard(scratch: Path) -> tuple[list[str], dict]:
    """Runs the generator under ``m227_guard.py`` in a clean, isolated process."""
    bad: list[str] = []
    cmd = [sys.executable, "-I", "-B", str(GUARD), str(scratch)]
    res = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False)  # noqa: S603
    if res.returncode != 0 or not (scratch / "guard.json").exists():
        return [f"the guard process exited {res.returncode}"], {}
    g = json.loads((scratch / "guard.json").read_text(encoding="utf-8"))
    if g["exit_code"] != 0:
        bad.append(f"the generator exited {g['exit_code']}")
    extra = [f for f in g["opened_in_project"] if not allowed_file(f)]
    if extra:
        bad.append(f"the generator opened project files outside its inputs: {extra}")
    if g["opened_elsewhere"]:
        bad.append(f"files outside the project, the Python installation and the venv were "
                   f"opened: {g['opened_elsewhere']}")  # fmt: skip
    if g["forbidden_imports_attempted"] or g["forbidden_modules_loaded"]:
        bad.append("a forbidden module was imported or attempted")
    if not g["generator_uses_the_wrapped_fixtures"]:
        bad.append("the generator did not use the wrapped fixture builder")
    if g["fixtures_built_with_a_seed"] or not g["fixtures_built"]:
        bad.append("a recipe with a seed reached the fixture builder, or none was built")
    same = {}
    for name, stored in (("manifest.json", MANIFEST), ("manifest-README.md", README)):
        same[name] = (scratch / name).read_bytes() == stored.read_bytes()
        if not same[name]:
            bad.append(f"the regenerated {name} differs from the stored one")
    return bad, {**g, "byte_identical": same}


def main() -> int:
    out = Path(os.environ["REFUTE_RUN_OUT"])
    manifest_bytes = MANIFEST.read_bytes()
    manifest = json.loads(manifest_bytes)
    recipes = json.loads((STEP2 / "recipes.json").read_text(encoding="utf-8"))
    schema = json.loads((STEP2 / "schema.json").read_text(encoding="utf-8"))
    bad = completeness(manifest, recipes, schema)
    scratch = out / "regen"
    scratch.mkdir()
    gbad, info = guard(scratch)
    bad += gbad
    doc = {
        "labels": ["exploratory", "method_status: not_validated"],
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "cases": len(manifest["cases"]),
        "assertions": len(manifest["assertions"]),
        "guard": info,
        "failures": bad,
        "complete": not bad,
    }
    text = json.dumps(doc, indent=1) + "\n"
    (out / "complete.json").write_text(text, encoding="utf-8", newline="\n")
    sys.__stdout__.write(text)
    return 0 if not bad else 3


if __name__ == "__main__":
    raise SystemExit(main())
