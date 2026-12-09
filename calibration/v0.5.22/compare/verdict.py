"""The disposition of lock-spec section 6: one verdict per claim, from its own units only.

Precedence: (1) a demonstrated artifact defect affecting the claim -> NOT_REPRODUCIBLE;
(2) a Refute-side failure, or completed coverage below expected -> INCONCLUSIVE;
(3) full coverage: any unit outside tolerance -> NOT_REPRODUCED, none -> REPRODUCED.

The expected coverage of each claim is frozen in the bundle (C1: the manifest's rows; C2: the
inventory's paths; C3: six values), never taken from what the comparator managed to produce, so a
claim with missing output reports, for example, 0 of 54.
"""

from __future__ import annotations

COMPLETED_PASS = {"pass"}
COMPLETED_FAIL = {"fail", "absent"}


def decide(statuses: list[str], defect: bool, refute_failure: bool, expected: int) -> dict:
    passed = sum(1 for s in statuses if s in COMPLETED_PASS)
    failed = sum(1 for s in statuses if s in COMPLETED_FAIL)
    completed = passed + failed
    if len(statuses) != expected:
        refute_failure = True  # the units are not the frozen ones: never a full coverage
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
    expected: dict,
) -> dict:
    """``attributions``: command index -> {"attribution": ...}; ``install``: {"status", ...};
    ``integrity``: claim -> {"checked", "total", "pin_failures", "unlisted"};
    ``comparator_errors``: claim -> exception token, for a claim the comparator could not
    complete; ``expected``: claim -> its frozen number of units.

    An install failure is never an artifact defect here: the wheel list is Refute's
    transcription of the author's lock, and an exit code cannot tell a missing or broken wheel
    from a fault of the image or of the transcription (lock-spec, section 6)."""
    out = {}
    author_cmds = {i for i, a in attributions.items() if a["attribution"] == "author"}
    other_cmds = {i for i, a in attributions.items() if a["attribution"] in ("sandbox", "unknown")}
    install_failed = install.get("status") == "failed"

    def pin_defect(claim):
        return integrity.get(claim, {}).get("pin_failures", 0) > 0

    # C1 reads only the reference tree
    if c1 is None:
        out["C1"] = decide([], False, True, expected["C1"])
    else:
        st = [r["status"] for r in c1["rows"]]
        out["C1"] = decide(st, pin_defect("C1"), "C1" in comparator_errors, expected["C1"])
    # C2: every path of E, with the attribution of its command
    if c2 is None:
        out["C2"] = decide([], False, True, expected["C2"])
    else:
        st = [i["status"] for i in c2["items"]]
        cmds = {i["command"] for i in c2["items"]}
        defect = (
            pin_defect("C2")
            or bool(cmds & author_cmds)
            or any(s == "reference_missing" for s in st)
        )
        refute = "C2" in comparator_errors or install_failed or bool(cmds & other_cmds)
        out["C2"] = decide(st, defect, refute, expected["C2"])
    # C3: the search command only (index 0)
    if c3 is None:
        out["C3"] = decide([], False, True, expected["C3"])
    else:
        st = [u["status"] for u in c3["units"]]
        defect = pin_defect("C3") or 0 in author_cmds
        refute = "C3" in comparator_errors or install_failed or 0 in other_cmds
        out["C3"] = decide(st, defect, refute, expected["C3"])
    for claim, v in out.items():
        v["integrity_checked"] = integrity.get(claim, {}).get("checked", 0)
        v["integrity_total"] = integrity.get(claim, {}).get("total", 0)
    return out
