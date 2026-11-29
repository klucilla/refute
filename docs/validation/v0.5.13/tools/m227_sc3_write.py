"""AX4 (#218): the new manifest of correction 3, revision 4, decision B and B1: the 16 F1
assertions of #227 whose law rule 2 changes, derived again by ``m227_sc3_expect.py`` (a copy of
``m227_expect.py`` changed only in its F1 noise law), under their #227 IDs.

    m227_sc3_write.py run

**Which ones, fixed by the rules:** ``metrics.sigma_r``, ``metrics.sigma_odd`` and
``metrics.sigma_even`` in C01, C02, C06, C07 and C08, and ``metrics.oe_box`` in C02. Each must be
an interval of the new generator (refused otherwise).
**The inputs:** ``docs/validation/v0.5.13/step2/recipes.json`` (each recipe's seed removed by the
generator) and ``tests/v0512_fixtures.py``, through the generator. It reads neither ``src/`` nor
any oracle (``av1_rules.py`` and the tests' oracle included). #227's frozen manifest is read only
to copy each assertion's ID and test ID and to report its frozen interval beside the new one;
nothing of it is edited. If a grid of a fixture holds fewer than 3 bins, the generator stops
(exit 3) and nothing is written (B1).
Output: ``m227-sc3-manifest.json``. Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import m227_sc3_expect as gen  # noqa: E402

CASES = ("C01", "C02", "C06", "C07", "C08")
FIELDS = ("metrics.sigma_r", "metrics.sigma_odd", "metrics.sigma_even")
FROZEN = "docs/validation/v0.5.13/manifests/m227-manifest.json"
GENERATOR = "docs/validation/v0.5.13/tools/m227_sc3_expect.py"


def wanted() -> list[tuple[str, str]]:
    return [(c, f) for c in CASES for f in FIELDS] + [("C02", "metrics.oe_box")]


def main() -> int:
    if sys.argv[1:] != ["run"]:
        sys.stderr.write(__doc__)
        return 2
    recipes = {
        c["id"]: c for c in json.loads((gen.STEP2 / "recipes.json").read_text("utf-8"))["cases"]
    }
    frozen = {(a["case"], a["record"], a["key"]): a
              for a in json.loads((ROOT / FROZEN).read_text("utf-8"))["assertions"]}  # fmt: skip
    out = []
    try:
        for cid in CASES:
            g = gen.build(recipes[cid]["recipe"])
            f1 = gen.f1_assertions(g, cid)
            for case, key in wanted():
                if case != cid:
                    continue
                spec = f1[key]
                if spec[0] != "interval":
                    print(json.dumps({"refused": f"{cid} {key} is not an interval: {spec[0]}"}))
                    return 3
                old = frozen[(cid, "F1", key)]
                out.append({"id": old["id"], "case": cid, "record": "F1", "key": key,
                            "kind": "interval", "interval": [spec[1], spec[2]],
                            "basis": "F1 by correction 3 r4, section 6 (decision B, B1)",
                            "tail": gen.F1_TAIL[key], "test_id": old["test_id"],
                            "frozen_227_interval": old["interval"]})  # fmt: skip
    except gen.Stop as stop:
        print(json.dumps({"stop": str(stop)}))
        return 3
    doc = {
        "schema": "refute-v0513-m227-sc3-manifest-1",
        "labels": ["exploratory", "method_status: not_validated"],
        "what": "the 16 F1 assertions of #227 that rule 2 changes, derived again (correction 3 "
        "r4, section 6, decision B and B1); the other 167 stay in #227's frozen manifest",
        "generator": {"file": GENERATOR, "sha256": hashlib.sha256((ROOT / GENERATOR)
                                                                  .read_bytes()).hexdigest()},
        "inputs": {name: hashlib.sha256((gen.STEP2 / name).read_bytes()).hexdigest()
                   for name in ("recipes.json",)},  # fmt: skip
        "frozen_manifest": {"file": FROZEN,
                            "sha256": hashlib.sha256((ROOT / FROZEN).read_bytes()).hexdigest()},
        "tail_per_assertion": gen.ALPHA,
        "assertions": out,
    }  # fmt: skip
    (Path(os.environ["REFUTE_RUN_OUT"]) / "m227-sc3-manifest.json").write_text(
        json.dumps(doc, indent=1, default=lambda o: o.item()) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(
        json.dumps(
            {
                "assertions": len(out),
                "widened": int(
                    sum(bool(a["interval"][1] > a["frozen_227_interval"][1]) for a in out)
                ),  # fmt: skip
            }
        )
    )
    return 0 if len(out) == 16 else 3


if __name__ == "__main__":
    raise SystemExit(main())
