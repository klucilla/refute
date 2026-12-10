"""The C1 disposition of the v0.5.24 lock-spec, section 6 (v0.5.23's, unchanged): one paper
verdict from C1's rows only.

Precedence: (1) a demonstrated artifact defect -> NOT_REPRODUCIBLE; (2) a Refute-side failure, or
completed rows below the frozen 54 -> INCONCLUSIVE; (3) full coverage: any row outside its
predicate -> NOT_REPRODUCED, none -> REPRODUCED. FRAGILE is never assigned (charter, section 1).

The only artifact defect C1 can demonstrate: a file the rows read whose SHA-256, recorded from the
pinned commit's verified objects, differs from a well-formed line of the author's own
``SHA256SUMS`` at that commit (a pin failure). A tree that does not verify against the pinned
commit, a file not fixed before the lock, a file not compared, or a malformed or unreadable
``SHA256SUMS`` is on Refute's side.
"""

from __future__ import annotations

# OPEN-V0523, item 0, and OPEN-V0524, item 0, branch (a): every verdict and report carries it
DISCLOSURE = (
    "the author's files were read before the lock (v0.5.22, block GA); "
    "the checks and printed values are the author's"
)
COMPLETED_PASS = {"pass"}
COMPLETED_FAIL = {"fail"}


def decide(statuses: list[str], defect: bool, refute_failure: bool, expected: int) -> dict:
    passed = sum(1 for s in statuses if s in COMPLETED_PASS)
    failed = sum(1 for s in statuses if s in COMPLETED_FAIL)
    completed = passed + failed
    if len(statuses) != expected:
        refute_failure = True  # the rows are not the frozen ones: never a full coverage
    if defect:
        verdict = "NOT_REPRODUCIBLE"
    elif refute_failure or completed < expected or expected <= 0:
        verdict = "INCONCLUSIVE"
    elif failed:
        verdict = "NOT_REPRODUCED"
    else:
        verdict = "REPRODUCED"
    return {"verdict": verdict, "expected": expected, "completed": completed, "failed": failed}


def c1_verdict(c1: dict | None, integrity: dict, errors: dict, expected: int) -> dict:
    """``c1``: the comparator's output or None; ``integrity``: {"checked", "total",
    "pin_failures", "unlisted"}; ``errors``: token per failed step; ``expected``: 54."""
    if c1 is None:
        out = decide([], False, True, expected)
    else:
        statuses = [r["status"] for r in c1["rows"]]
        out = decide(statuses, integrity.get("pin_failures", 0) > 0, bool(errors), expected)
    out.update(
        {
            "claim": "C1",
            "integrity_checked": integrity.get("checked", 0),
            "integrity_total": integrity.get("total", 0),
            "pin_failures": integrity.get("pin_failures", 0),
            "unlisted": integrity.get("unlisted", 0),
            "not_compared": integrity.get("not_compared", 0),
            "disclosure": DISCLOSURE,
        }
    )
    return out
