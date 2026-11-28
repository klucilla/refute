"""Step 2 (#227), unit ``m227-schema-audit``: a read-only check of the schema unit's published
output and its records (AF2; Codex manifest round 1, finding 7). It runs nothing of the schema
unit and replaces no recorded result: a recount, not a rerun.

    m227_schema_audit.py

**The question.** Could a value have reached ``step2/schema.json``, the schema run's streams or its
journal entries through a key, a text or an error?

**The checks:**
1. **Every path segment's origin.** Each segment of every published path is either written,
   as a whole word, in the spec (``docs/plans/v0.5.11-spec.md`` or
   ``docs/plans/v0.5.12-spec-correction-2-r1.md``), or one of the evaluator's structural keys
   read from ``tests/v0512_case_eval.py`` (``records``, ``extras``, ``outcome``, ``core``,
   ``gate_unchanged``), or listed as unexplained. An unexplained segment is a finding for the
   maintainer; it is printed as the key name only.
2. **The streams.** The schema run's ``stdout.txt`` is exactly the fixed status line and its
   ``stderr.txt`` is empty.
3. **The journal.** The ``before`` and ``after`` entries of the schema unit's run: their keys, and
   whether any text of theirs carries a schema path segment that is not also in the unit's own
   committed question or choices.
4. **The aims.** The published aims, as booleans, each with its fixture (S1, S3 and S4 have one
   unmet aim each, reported at block AE's stop).

Writes ``$REFUTE_RUN_OUT/schema-audit.json`` and prints it. Exit 3 if a check fails.
Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
V = ROOT / "docs" / "validation" / "v0.5.13"
SPECS = [
    ROOT / "docs" / "plans" / "v0.5.11-spec.md",
    ROOT / "docs" / "plans" / "v0.5.12-spec-correction-2-r1.md",
]
EVAL = ROOT / "tests" / "v0512_case_eval.py"
STRUCTURAL = ("records", "extras", "outcome", "core", "gate_unchanged")
STATUS = '{"status": "ok"}\n'


def main() -> int:
    out = Path(os.environ["REFUTE_RUN_OUT"])
    schema = json.loads((V / "step2" / "schema.json").read_text(encoding="utf-8"))
    spec_text = "\n".join(p.read_text(encoding="utf-8") for p in SPECS)
    eval_text = EVAL.read_text(encoding="utf-8")
    segs: set[str] = set()
    for fx_ in schema["fixtures"]:
        for path in fx_["fields"]:
            for s in path.split("."):
                segs.add(s[:-2] if s.endswith("[]") else s)
    in_spec, structural, unexplained = [], [], []
    for s in sorted(segs):
        if re.search(rf"(?<![A-Za-z0-9_]){re.escape(s)}(?![A-Za-z0-9_])", spec_text):
            in_spec.append(s)
        elif s in STRUCTURAL and f'"{s}"' in eval_text:
            structural.append(s)
        else:
            unexplained.append(s)
    runs = sorted((ROOT / ".cache" / "v0513" / "runs").glob("m227-schema__*"))
    streams = []
    for r in runs:
        so = (r / "stdout.txt").read_text(encoding="utf-8") if (r / "stdout.txt").exists() else None
        se = (r / "stderr.txt").read_text(encoding="utf-8") if (r / "stderr.txt").exists() else None
        streams.append({"run": r.name, "stdout_is_status": so == STATUS, "stderr_empty": se == ""})
    unit = json.loads((V / "units" / "m227-schema.json").read_text(encoding="utf-8"))
    own = f"{unit.get('question', '')} {unit.get('choices', '')}"
    journal = []
    for line in (V / "log.jsonl").read_text(encoding="utf-8").splitlines():
        e = json.loads(line)
        if e.get("unit") != "m227-schema":
            continue
        text = json.dumps(e)
        leaked = sorted(
            s for s in segs
            if len(s) > 3 and s not in own and re.search(rf"(?<![A-Za-z0-9_]){re.escape(s)}"
                                                         rf"(?![A-Za-z0-9_])", text)
        )  # fmt: skip
        journal.append({"event": e.get("event"), "keys": sorted(e), "segments_in_text": leaked})
    aims = {f["name"]: f["aims"] for f in schema["fixtures"]}
    # Every published value is a type token, and every unexplained segment is listed with each
    # full path where it occurs (Codex manifest round 2, finding 7).
    types = {"number", "bool", "text", "null", "dict(empty)", "object"}
    elem = "number|bool|text|null|list|dict|object"
    list_re = re.compile(rf"^list\[({elem}|empty)(,({elem}))*\]$")
    bad_values = sorted(
        {v for f in schema["fixtures"] for v in f["fields"].values()
         if not (v in types or list_re.match(v))}
    )  # fmt: skip
    where = {
        s: sorted({p for f in schema["fixtures"] for p in f["fields"] if s in p.split(".")})
        for s in unexplained
    }
    bad = []
    if len(runs) != 1:
        bad.append(f"{len(runs)} runs of the schema unit, not one")
    if not all(x["stdout_is_status"] and x["stderr_empty"] for x in streams):
        bad.append("a stream of the schema run is not the fixed status")
    if any(j["segments_in_text"] for j in journal):
        bad.append("a journal entry of the schema run carries a schema segment")
    if bad_values:
        bad.append("a published value is not a type token")
    doc = {
        "labels": ["exploratory", "method_status: not_validated"],
        "segments": len(segs),
        "segments_in_spec": len(in_spec),
        "segments_structural": structural,
        "segments_unexplained": unexplained,
        "unexplained_paths": where,
        "values_not_type_tokens": bad_values,
        "streams": streams,
        "journal": journal,
        "aims": aims,
        "failures": bad,
        "ok": not bad,
    }
    text = json.dumps(doc, indent=1) + "\n"
    (out / "schema-audit.json").write_text(text, encoding="utf-8", newline="\n")
    sys.stdout.write(text)
    return 0 if not bad else 3


if __name__ == "__main__":
    raise SystemExit(main())
