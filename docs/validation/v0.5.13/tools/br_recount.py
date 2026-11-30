"""A read-only recount of stage A's record against the panel's (block BR, item 2, #218):
verification, not a rerun. It reads two committed records and writes only its report.

    unit br-recount:  {python} -I -B docs/validation/v0.5.13/tools/br_recount.py

From ``step3/c4a/c4a-stage-a.json`` it counts, per class and arm, the correction 3 states
(``state3``) that stage A recomputed, and compares the fails and ``not_assessed`` with the panel's
recorded result ``step3/s3-result-r.json``. From the same rows it counts the cases that pass under
correction 3 and fail under rule 3 at any value of the grid. From the rows' state strings alone it
recomputes stage A's whole table (rows, scored denominators, fails and ``not_assessed`` of every
arm, the gate booleans), the qualifying values and the exit, and compares them with the record.
It runs only under the meter (``REFUTE_RUN_OUT``). Exit 0 when the recount equals both records,
1 otherwise. Exploratory, post hoc, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
STEP3 = ROOT / "docs" / "validation" / "v0.5.13" / "step3"
STAGE_A = STEP3 / "c4a" / "c4a-stage-a.json"
PANEL = STEP3 / "s3-result-r.json"
CLASSES = ("quiet", "active")
ARMS = ("null", "red", "white", "alternating")
GATED = ("null", "red")  # the arms the gates read, and the only ones the exception removes
GRID = (2, 4, 8, 16, 32, 64)
NULL_MAX, RED_MIN = 3, 937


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
    # Codex BR round 1: validate the grid and the rows, then recompute every cell, the gate
    # booleans, the qualifying values and the recorded exit from the rows alone
    if grid != list(GRID) or stage.get("grid") != list(GRID):
        bad.append("the grid is not {2, 4, 8, 16, 32, 64}")
    for r in rows:
        if (
            r.get("class") not in CLASSES
            or r.get("arm") not in ARMS
            or not re.fullmatch(f"[PFN]{{{len(GRID)}}}", str(r.get("states", "")))
        ):
            bad.append(f"a malformed row: {r.get('tic')} {r.get('slot')} {r.get('arm')}")
            break
    gates = stage["gates"]
    if (gates.get("null_max_fail"), gates.get("red_min_fail"), gates.get("not_assessed")) != (
        NULL_MAX,
        RED_MIN,
        0,
    ):
        bad.append("the record's gates are not the plan's")
    table, meeting = {}, []
    for k, nu0 in enumerate(grid):
        got = {}
        for cls in CLASSES:
            per = {}
            for arm in ARMS:
                sel = [r for r in rows if r["class"] == cls and r["arm"] == arm]
                scored = [
                    r for r in sel if not (arm in GATED and (r["tic"], r["slot"]) in exceptions)
                ]
                states = [r["states"][k] for r in scored]
                per[arm] = {
                    "rows": len(sel),
                    "scored": len(scored),
                    "fail": states.count("F"),
                    "not_assessed": states.count("N"),
                }
            null_ok = per["null"]["fail"] <= NULL_MAX and per["null"]["not_assessed"] == 0
            red_ok = per["red"]["fail"] >= RED_MIN and per["red"]["not_assessed"] == 0
            got[cls] = {**per, "null_ok": null_ok, "red_ok": red_ok}
        got["meets_every_gate"] = all(got[c]["null_ok"] and got[c]["red_ok"] for c in CLASSES)
        if got != stage["table"][str(nu0)]:
            bad.append(f"nu0={nu0}: the table recount differs from the record's")
        if got["meets_every_gate"]:
            meeting.append(nu0)
        table[str(nu0)] = got
    if meeting != stage.get("meets_every_gate"):
        bad.append("the qualifying values differ from the record's")
    want_exit = "exit 2" if meeting else "exit 1"
    if not str(stage.get("exit", "")).startswith(want_exit):
        bad.append(f"the record's exit is not {want_exit}")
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
        "meets_every_gate_recount": meeting,
        "exit_recount": want_exit,
        "problems": bad,
        "equal": not bad,
    }  # fmt: skip
    run_out = os.environ.get("REFUTE_RUN_OUT")
    if not run_out:
        print(json.dumps({"refused": "not a metered launch (no REFUTE_RUN_OUT)"}))
        return 1
    out = Path(run_out)
    (out / "br-recount.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8",
                                         newline="\n")  # fmt: skip
    print(json.dumps({"equal": not bad, "pass3_fail4": len(pass3_fail4), "problems": bad}))
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())
