"""Step 2 (#227), unit ``m227-recipes``: the recipe-only input of the manifest (the approved plan,
``docs/validation/v0.5.13/step2/plan-proposed-r2.md``, section 2, item 1).

    m227_recipes.py

It reads ``docs/validation/v0.5.12/step2/cases.json`` in this process only and writes
``$REFUTE_RUN_OUT/recipes.json`` with, for each of its cases, only ``id``, ``recipe``,
``branches``, ``entry`` and ``patches``. Every other key (``expect``, ``oracle_values``,
``documented``, ``title``, ``kind``) and the file's header are dropped. It prints only the number
of cases, the seeds the recipes use and the output's SHA-256; it prints no recipe and no value of
any other key. Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
CASES = ROOT / "docs" / "validation" / "v0.5.12" / "step2" / "cases.json"
KEEP = ("id", "recipe", "branches", "entry", "patches")


def main() -> int:
    doc = json.loads(CASES.read_text(encoding="utf-8"))
    cases = [{k: c[k] for k in KEEP} for c in doc["cases"]]
    out = {
        "schema": "refute-v0513-m227-recipes-1",
        "labels": ["exploratory", "method_status: not_validated"],
        "source": "docs/validation/v0.5.12/step2/cases.json, keys " + ", ".join(KEEP),
        "cases": cases,
    }
    data = (json.dumps(out, indent=1) + "\n").encode("utf-8")
    (Path(os.environ["REFUTE_RUN_OUT"]) / "recipes.json").write_bytes(data)
    seeds = sorted({c["recipe"]["seed"] for c in cases if "seed" in c["recipe"]})
    print(json.dumps({"cases": len(cases), "seeds_used": seeds,
                      "sha256": hashlib.sha256(data).hexdigest()}))  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
