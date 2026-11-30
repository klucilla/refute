"""A read-only recount of stage A's record against the panel's (block BR, item 2, #218):
verification, not a rerun. It reads two committed records and writes only its report.

    unit br-recount:  {python} -I -B docs/validation/v0.5.13/tools/br_recount.py

From ``step3/c4a/c4a-stage-a.json`` it counts, per class and arm, the correction 3 states
(``state3``) that stage A recomputed, and compares the fails and ``not_assessed`` with the panel's
recorded result ``step3/s3-result-r.json``. From the same rows it counts the cases that pass under
correction 3 and fail under rule 3 at any value of the grid, and recounts stage A's gate table
from the rows' state strings. Exit 0 when the recount equals both records, 1 otherwise.
Exploratory, post hoc, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
STEP3 = ROOT / "docs" / "validation" / "v0.5.13" / "step3"
STAGE_A = STEP3 / "c4a" / "c4a-stage-a.json"
PANEL = STEP3 / "s3-result-r.json"
CLASSES = ("quiet", "active")
ARMS = ("null", "red", "white", "alternating")


def load(p: Path) -> tuple[dict, str]:
    data = p.read_bytes()
    return json.loads(data.decode("utf-8")), hashlib.sha256(data).hexdigest()


def main() -> int:
    stage, stage_sha = load(STAGE_A)
    panel, panel_sha = load(PANEL)
    rows = stage["rows"]
    grid = stage["rows_grid_order"]
    exceptions = {(p[0], p[1]) for p in stage["gates"]["exception_pairs"]}
    recount, bad = {}, []
    for cls in CLASSES:
        recount[cls] = {}
        for arm in ARMS:
            sel = [r for r in rows if r["class"] == cls and r["arm"] == arm]
            got = {
                "rows": len(sel),
                "fail": sum(1 for r in sel if r["state3"] == "fail"),
                "not_assessed": sum(1 for r in sel if r["state3"] == "not_assessed"),
            }
            rec = panel["classes"][cls][arm]
            got["panel_fail"], got["panel_not_assessed"] = rec["fail"], rec["not_assessed"]
            got["equal"] = got["fail"] == rec["fail"] and got["not_assessed"] == rec["not_assessed"]
            if not got["equal"]:
                bad.append(f"{cls} {arm}: correction 3 recount differs from the panel")
            recount[cls][arm] = got
    pass3_fail4 = [
        {"tic": r["tic"], "slot": r["slot"], "arm": r["arm"], "states": r["states"]}
        for r in rows
        if r["state3"] == "pass" and "F" in r["states"]
    ]
    table = {}
    for k, nu0 in enumerate(grid):
        per = {}
        for cls in CLASSES:
            for arm in ("null", "red"):
                sel = [r for r in rows if r["class"] == cls and r["arm"] == arm
                       and (r["tic"], r["slot"]) not in exceptions]  # fmt: skip
                per[f"{cls}_{arm}"] = {
                    "fail": sum(1 for r in sel if r["states"][k] == "F"),
                    "not_assessed": sum(1 for r in sel if r["states"][k] == "N"),
                }
                stored = stage["table"][str(nu0)][cls][arm]
                if (per[f"{cls}_{arm}"]["fail"], per[f"{cls}_{arm}"]["not_assessed"]) != (
                    stored["fail"],
                    stored["not_assessed"],
                ):
                    bad.append(f"nu0={nu0} {cls} {arm}: the table recount differs")
        table[str(nu0)] = per
    report = {
        "schema": "refute-v0513-br-recount-1",
        "labels": ["exploratory", "post hoc", "verification, not a rerun",
                   "method_status: not_validated"],
        "stage_a": {"path": "docs/validation/v0.5.13/step3/c4a/c4a-stage-a.json",
                    "sha256": stage_sha, "rows": len(rows)},
        "panel": {"path": "docs/validation/v0.5.13/step3/s3-result-r.json", "sha256": panel_sha},
        "correction_3_recount_vs_panel": recount,
        "pass_under_correction_3_fail_under_rule_3": len(pass3_fail4),
        "pass3_fail4_cases": pass3_fail4,
        "table_recount": table,
        "problems": bad,
        "equal": not bad,
    }  # fmt: skip
    out = Path(os.environ.get("REFUTE_RUN_OUT", "."))
    (out / "br-recount.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8",
                                         newline="\n")  # fmt: skip
    print(json.dumps({"equal": not bad, "pass3_fail4": len(pass3_fail4), "problems": bad}))
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())
