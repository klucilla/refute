"""The disposition of lock-spec section 6: one verdict per claim, from its own units only.

Precedence: (1) a demonstrated artifact defect affecting the claim -> NOT_REPRODUCIBLE;
(2) a Refute-side failure, or completed coverage below expected -> INCONCLUSIVE;
(3) full coverage: any unit outside tolerance -> NOT_REPRODUCED, none -> REPRODUCED.
"""

from __future__ import annotations

COMPLETED_PASS = {"pass"}
COMPLETED_FAIL = {"fail", "absent"}


def decide(statuses: list[str], defect: bool, refute_failure: bool) -> dict:
    expected = len(statuses)
    passed = sum(1 for s in statuses if s in COMPLETED_PASS)
    failed = sum(1 for s in statuses if s in COMPLETED_FAIL)
    completed = passed + failed
    if defect:
        verdict = "NOT_REPRODUCIBLE"
    elif refute_failure or completed < expected or expected == 0:
        verdict = "INCONCLUSIVE"
    elif failed:
        verdict = "NOT_REPRODUCED"
    else:
        verdict = "REPRODUCED"
    return {"verdict": verdict, "expected": expected, "completed": completed, "failed": failed}


def claim_verdicts(
    c1: dict | None,
    c2: dict | None,
    c3: dict | None,
    attributions: dict,
    install: dict,
    integrity: dict,
    comparator_errors: dict,
) -> dict:
    """``attributions``: command index -> {"attribution": ...}; ``install``: {"status", ...};
    ``integrity``: claim -> {"checked", "total", "pin_failures"}; ``comparator_errors``:
    claim -> exception token, for a claim the comparator could not complete."""
    out = {}
    author_cmds = {i for i, a in attributions.items() if a["attribution"] == "author"}
    other_cmds = {i for i, a in attributions.items() if a["attribution"] in ("sandbox", "unknown")}
    install_defect = install.get("status") == "failed" and install.get("attribution") == "author"
    install_other = install.get("status") == "failed" and not install_defect

    def pin_defect(claim):
        return integrity.get(claim, {}).get("pin_failures", 0) > 0

    # C1 reads only the reference tree
    if c1 is None:
        out["C1"] = decide([], False, True)
    else:
        st = [r["status"] for r in c1["rows"]]
        out["C1"] = decide(st, pin_defect("C1"), "C1" in comparator_errors)
    # C2: every path of E, with the attribution of its command
    if c2 is None:
        out["C2"] = decide([], False, True)
    else:
        st = [i["status"] for i in c2["items"]]
        cmds = {i["command"] for i in c2["items"]}
        defect = (
            pin_defect("C2")
            or install_defect
            or bool(cmds & author_cmds)
            or any(s == "reference_missing" for s in st)
        )
        refute = "C2" in comparator_errors or install_other or bool(cmds & other_cmds)
        out["C2"] = decide(st, defect, refute)
    # C3: the search command only (index 0)
    if c3 is None:
        out["C3"] = decide([], False, True)
    else:
        st = [u["status"] for u in c3["units"]]
        defect = pin_defect("C3") or install_defect or 0 in author_cmds
        refute = "C3" in comparator_errors or install_other or 0 in other_cmds
        out["C3"] = decide(st, defect, refute)
    for claim, v in out.items():
        v["integrity_checked"] = integrity.get(claim, {}).get("checked", 0)
        v["integrity_total"] = integrity.get(claim, {}).get("total", 0)
    return out
