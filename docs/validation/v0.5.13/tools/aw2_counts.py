"""AW2 (#218): two read-only counts for revision 4 of specification correction 3. Verification, not
a rerun: no F1 runs, nothing is scored. Labels: exploratory, post hoc, method_status:
not_validated.

    aw2_counts.py m227    # writes aw2-m227-count.json
    aw2_counts.py bias    # writes aw2-floor-bias.json

**m227:** in ``docs/validation/v0.5.13/manifests/m227-manifest.json``, every asserted field
(``"assert": true``) of every case and record; the F1 ones (record ``F1``); and the set fixed by
rule in the blind review's B1: ``metrics.sigma_r``, ``metrics.sigma_odd`` and
``metrics.sigma_even`` in C01, C02, C06, C07 and C08, and ``metrics.oe_box`` in C02. It reports
how many of these are asserted F1 fields (expected 16 of 86) and how many assertions remain
(expected 167), and lists every asserted F1 field by name and case.

**bias:** from ``docs/validation/v0.5.13/step3/av1-check-cases.json``, per cell and role (and
both roles together), over the cases assessed by both F1s: the relative rise of the mean
``sigma_r^2`` (rule 2 against the current ``src/`` F1), the mean of the per-case ratio, the
median grid-0 bin count, and the ratio of the mean shift mean to the mean ``R_0``.
"""

from __future__ import annotations

import json
import os
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
M227 = "docs/validation/v0.5.13/manifests/m227-manifest.json"
CASES = "docs/validation/v0.5.13/step3/av1-check-cases.json"
RULE2_CASES = ("C01", "C02", "C06", "C07", "C08")
RULE2_FIELDS = ("metrics.sigma_r", "metrics.sigma_odd", "metrics.sigma_even")


def m227() -> dict:
    man = json.loads((ROOT / M227).read_text(encoding="utf-8"))
    asserted, f1 = [], []
    for case in man["cases"]:
        for record, fields in case["fields"].items():
            for name, spec in fields.items():
                if isinstance(spec, dict) and spec.get("assert") is True:
                    row = {"case": case["id"], "record": record, "field": name,
                           "class": spec.get("class"), "test_id": spec.get("test_id")}  # fmt: skip
                    asserted.append(row)
                    if record == "F1":
                        f1.append(row)
    wanted = {(c, f) for c in RULE2_CASES for f in RULE2_FIELDS} | {("C02", "metrics.oe_box")}
    changed = [r for r in f1 if (r["case"], r["field"]) in wanted]
    missing = sorted(wanted - {(r["case"], r["field"]) for r in changed})
    by_field = Counter(r["field"] for r in f1)
    return {
        "manifest": M227,
        "manifest_counts_assertions": man["counts"]["assertions"],
        "asserted": len(asserted),
        "asserted_test_ids_distinct": len({r["test_id"] for r in asserted}),
        "f1_asserted": len(f1),
        "rule2_changed": len(changed),
        "rule2_changed_missing": missing,
        "others": len(asserted) - len(changed),
        "expected": {"rule2_changed": 16, "f1_asserted": 86, "others": 167},
        "as_expected": len(changed) == 16 and len(f1) == 86
        and len(asserted) - len(changed) == 167 and not missing,
        "rule2_changed_test_ids": [r["test_id"] for r in changed],
        "f1_asserted_by_field": dict(sorted(by_field.items())),
        "f1_asserted_by_case": dict(sorted(Counter(r["case"] for r in f1).items())),
        "f1_noise_fields_outside_the_rule": [
            r["test_id"] for r in f1
            if r["field"] in (*RULE2_FIELDS, "metrics.oe_box")
            and (r["case"], r["field"]) not in wanted
        ],
    }  # fmt: skip


def bias() -> dict:
    doc = json.loads((ROOT / CASES).read_text(encoding="utf-8"))
    cols = doc["columns"]
    ix = {c: i for i, c in enumerate(cols)}
    out = {}
    for cid, roles in doc["cells"].items():
        cell = {}
        groups = {**roles, "all": roles["null"] + roles["red"]}
        for role, rows in groups.items():
            ok = [r for r in rows if r[ix["state"]] != "not_assessed"
                  and r[ix["cur_state"]] != "not_assessed"]  # fmt: skip
            new = np.array([r[ix["sigma_r"]] ** 2 for r in ok])
            cur = np.array([r[ix["cur_sigma_r"]] ** 2 for r in ok])
            r0 = np.array([r[ix["red_r0"]] for r in ok])
            sm = np.array([r[ix["red_shift_mean"]] for r in ok])
            bins0 = [r[ix["red_bins"]][0] for r in ok]
            pos = cur > 0
            cell[role] = {
                "n": len(ok),
                "mean_sigma_r2_rise": float(new.mean() / cur.mean() - 1.0),
                "mean_of_case_ratio_rise": float(np.mean(new[pos] / cur[pos]) - 1.0),
                "cases_with_cur_sigma_r2_zero": int((~pos).sum()),
                "median_grid0_bins": float(np.median(bins0)),
                "mean_shift_mean_over_mean_r0": float(sm.mean() / r0.mean()),
            }
        out[cid] = cell
    return {"cases_file": CASES, "cells": out}


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) == 2 else ""
    if mode not in ("m227", "bias"):
        sys.stderr.write(__doc__)
        return 2
    doc = {"schema": f"refute-v0513-aw2-{mode}-1",
           "labels": ["exploratory", "post hoc", "method_status: not_validated"],
           "decision": "AW2 (#218)", "kind": "verification, not a rerun",
           **(m227() if mode == "m227" else bias())}  # fmt: skip
    name = "aw2-m227-count.json" if mode == "m227" else "aw2-floor-bias.json"
    (Path(os.environ["REFUTE_RUN_OUT"]) / name).write_text(
        json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n"
    )
    summary = {k: v for k, v in doc.items() if k not in ("rule2_changed_test_ids", "cells")}
    if mode == "bias":
        summary = {c: {r: round(v["mean_sigma_r2_rise"] * 100, 3) for r, v in roles.items()}
                   for c, roles in doc["cells"].items()}  # fmt: skip
    print(json.dumps(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
