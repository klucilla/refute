"""AX4 (#218): the seed search for B4's three clipping fixtures (correction 3, revision 4, section
8, test 6), with the tests' oracle only (``tests/v0513_sc3_oracle.py``); no ``src/`` F1 runs.

    sc3_clip_seeds.py run

**The fixture:** the M1 recipe, family U, white noise (``m1_common.curve(g, "U", seed)``), for
seed in ``tests/v0513_sc3_seeds.py``'s ``CLIP_SEARCH`` range, in increasing order.
**The classes** (the oracle's unclipped ``R_j`` of the four grids):
- (i) ``R_0 < 0 <`` the shift mean;
- (ii) ``R_0 > 0``, at least one ``R_j < 0`` (j >= 1), and the shift mean above ``R_0``;
- (iii) every ``R_j < 0``.
**The rule:** the first seed of each class; the search stops when all three are found, and
refuses (exit 3) if the range ends first. Output: ``v0513_sc3_clip_seeds.json`` (the seeds, every
``R_j`` as ``float.hex``, and the number of seeds examined). Labels: exploratory,
method_status: not_validated.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "docs" / "validation" / "v0.5.12" / "step1"))
import m1_common as mc  # noqa: E402

import v0513_sc3_oracle as oracle  # noqa: E402
import v0513_sc3_seeds as seeds  # noqa: E402


def classify(rs: list[float]) -> str | None:
    mean = sum(rs) / len(rs)
    if rs[0] < 0 < mean:
        return "i"
    if rs[0] > 0 and min(rs[1:]) < 0 and mean > rs[0]:
        return "ii"
    if max(rs) < 0:
        return "iii"
    return None


def main() -> int:
    if sys.argv[1:] != ["run"]:
        sys.stderr.write(__doc__)
        return 2
    g = mc.geometry()
    found: dict[str, dict] = {}
    examined = 0
    lo, hi = seeds.CLIP_SEARCH
    for seed in range(lo, hi + 1):
        examined += 1
        t, f, s = mc.curve(g, "U", seed)
        nz = oracle.noise(t, f, 1.0 / s**2, mc.P, mc.T0, mc.T)
        if "why" in nz:
            continue
        rs = [gr["R"] for gr in nz["grids"]]
        c = classify(rs)
        if c and c not in found:
            found[c] = {"seed": seed, "R": [float(r).hex() for r in rs]}
        if len(found) == 3:
            break
    doc = {"schema": "refute-v0513-sc3-clip-seeds-1",
           "labels": ["exploratory", "method_status: not_validated"],
           "rule": "the first seed of each class in CLIP_SEARCH, increasing; M1 recipe, U, white",
           "examined": examined, "numpy": np.__version__, "classes": found}  # fmt: skip
    print(json.dumps({"examined": examined, "found": {k: v["seed"] for k, v in found.items()}}))
    if len(found) < 3:
        return 3
    (Path(os.environ["REFUTE_RUN_OUT"]) / "v0513_sc3_clip_seeds.json").write_text(
        json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
