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
- the generator runs again, in this process, into a scratch folder of this run, under an audit
  hook that records every file it opens;
- every opened file inside the project is one of: the generator, ``tests/v0512_fixtures.py``,
  ``step2/recipes.json``, ``step2/schema.json`` or the scratch folder (the virtual environment and
  bytecode caches aside);
- no module of ``refute``, ``v0512_oracles`` or ``v0512_case_eval`` is imported;
- no recipe passed to ``v0512_fixtures.build`` carries a seed;
- the regenerated manifest and README are byte-identical to the stored ones.

Writes ``$REFUTE_RUN_OUT/complete.json`` and prints it. Exit 3 on any failure.
Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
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
ALLOWED = {
    GENERATOR.resolve(),
    (ROOT / "tests" / "v0512_fixtures.py").resolve(),
    (STEP2 / "recipes.json").resolve(),
    (STEP2 / "schema.json").resolve(),
}
FORBIDDEN_MODULES = ("refute", "v0512_oracles", "v0512_case_eval")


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
    for a in manifest["assertions"]:
        a_ids.append(a["id"])
        if f"records.{a['record']}.{a['key']}" not in keys:
            bad.append(f"{a['id']}: the key is not a key of the schema")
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


def guard(scratch: Path) -> tuple[list[str], dict]:
    bad: list[str] = []
    opened: set[Path] = set()
    state = {"on": False}

    def hook(event, args):
        if state["on"] and event == "open" and args and isinstance(args[0], str | os.PathLike):
            try:
                opened.add(Path(os.fsdecode(args[0])).resolve())
            except (OSError, ValueError):
                opened.add(Path(os.fsdecode(args[0])))

    sys.addaudithook(hook)
    before = set(sys.modules)
    seeds: list[bool] = []
    os.environ["REFUTE_RUN_OUT"] = str(scratch)
    state["on"] = True
    try:
        spec = importlib.util.spec_from_file_location("m227_expect_guarded", GENERATOR)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        real_build = mod.fx.build

        def build(recipe):
            seeds.append("seed" in recipe)
            return real_build(recipe)

        mod.fx.build = build
        code = mod.main()
    finally:
        state["on"] = False
    if code != 0:
        bad.append(f"the generator exited {code}")
    venv = (ROOT / ".venv").resolve()
    inside = [p for p in opened if str(p).startswith(str(ROOT.resolve()))]
    extra = sorted(
        str(p.relative_to(ROOT.resolve()))
        for p in inside
        if p not in ALLOWED
        and not str(p).startswith(str(venv))
        and "__pycache__" not in p.parts
        and not str(p).startswith(str(scratch.resolve()))
    )
    if extra:
        bad.append(f"the generator opened files outside its inputs: {extra}")
    new = sorted(m for m in set(sys.modules) - before if m.split(".")[0] in FORBIDDEN_MODULES)
    if new:
        bad.append(f"forbidden modules were imported: {new}")
    if any(seeds) or not seeds:
        bad.append("a recipe with a seed reached the fixture builder, or none was built")
    same = {}
    for name in ("manifest.json", "manifest-README.md"):
        same[name] = (scratch / name).read_bytes() == (STEP2 / name).read_bytes()
        if not same[name]:
            bad.append(f"the regenerated {name} differs from the stored one")
    info = {
        "files_opened_in_project": sorted(
            str(p.relative_to(ROOT.resolve())) for p in inside if p in ALLOWED
        ),
        "fixtures_built": len(seeds),
        "fixtures_built_with_a_seed": sum(seeds),
        "byte_identical": same,
    }
    return bad, info


def main() -> int:
    out = Path(os.environ["REFUTE_RUN_OUT"])
    manifest_bytes = (STEP2 / "manifest.json").read_bytes()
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
