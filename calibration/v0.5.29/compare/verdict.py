# ruff: noqa: E501
"""The verdict table of C1 (conditions, C-20 and C-21): one paper verdict from the recorded
rows, the integrity counters and the failures on Refute's side. It reads no file.

The first line that applies decides:

1. a failure on Refute's side, or row IDs that are not exactly the 54 fixed ones: ``INCONCLUSIVE``.
   Such failures are: an input that is missing, unreadable or not the one fixed before the lock; an
   unreadable ``SHA256SUMS``, or one with a malformed or repeated line; a file of C1 that could not
   be compared with it; a bundle that changed during the run; an error of the comparator;
2. a file C1 read, whose verified bytes differ from its one well-formed line in the author's own
   ``SHA256SUMS``: ``NOT_REPRODUCIBLE``, the only defect of the artifact that C1 can show;
3. fewer than 54 rows completed (a row in error is not completed): ``INCONCLUSIVE``;
4. a completed row outside its predicate: ``NOT_REPRODUCED``;
5. 54 of 54 completed and inside: ``REPRODUCED``.

Line 1 comes before line 2, unlike in v0.5.24: a defect of the author's is only counted under valid
provenance. ``FRAGILE`` is never given (charter, section 1). A file that ``SHA256SUMS`` does not
list is ``unlisted``: the commit fixes its bytes, it is reported, and it decides nothing.
"""

from __future__ import annotations

DISCLOSURE = (
    "the author's files were read before the lock (v0.5.22, block GA); "
    "the checks and printed values are the author's"
)
NOT_BLIND = (
    "This is not a blind confirmation. The comparison rule was itself fixed on 2026-12-12, after "
    "that reading."
)
# ROADMAP.md, literally; with DECLARED, every result of the phase carries them (charter, section 2)
LIMITS = {
    "v0.5.22": "closed with declared limits (lock not reached: freeze review NOT APPROVABLE with 5 "
    "blocking findings, LOCKPREP-V0522, item 2; gate REFUTED: criteria 1, 2, 3 and 5 not met, "
    "criteria 4 and 6 met; no verdict for C1 to C3; census exploratory: 362 of 715 matched Gaia DR4 "
    "vari_planetary_transit sources with a SPOC 2-minute light curve; findings tracked in "
    "docs/backlog/v0.5.22-freeze-review-findings.md)",
    "v0.5.23": "closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT "
    "APPROVABLE, 7/7/6 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (C1-33 exponent sign), "
    "criteria 2 to 5 not met; revalidation 54 of 54 unchanged; no verdict for C1; findings tracked "
    "in docs/backlog/v0.5.23-lock-spec-findings.md)",
    "v0.5.24": "closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT "
    "APPROVABLE, 12/10/8 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (page match across a line "
    "break, G-2), criteria 2 to 5 not met (2: lock not reached; 3 to 5: not run); revalidation 54 "
    "of 54 unchanged (check-3); no verdict for C1; findings tracked in "
    "docs/backlog/v0.5.24-lock-spec-findings.md)",
    "v0.5.25": "closed with declared limits (lock not reached: freeze review NOT APPROVABLE, 14 "
    "blocking findings fixed, 3 new ones open after the one delta round, G1 to G3; gate "
    "REFUTED: criteria 1 and 2 met, criteria 3 to 5 not met (3: lock not reached; 4 and "
    "5: not run); E1b and E3b 54 of 54 rows, none unresolved; no verdict for C1; findings"
    " tracked in docs/backlog/v0.5.25-freeze-review-findings.md)",
    "v0.5.26": (
        "closed with declared limits (lock not reached: freeze review NOT APPROVABLE, 8 blocking find"
        "ings fixed once, 1 new one open after the one delta round (D1) and 4 more found by the round"
        "'s final review (B1 to B4); gate REFUTED: criteria 1 and 2 met, criteria 3 to 5 not met (3: "
        "lock not reached; 4 and 5: not run); no scientific execution; no verdict for C1; findings tr"
        "acked in docs/backlog/v0.5.26-freeze-review-findings.md)"
    ),
    "v0.5.27": (
        "closed with declared limits (lock not reached: build review 9 blocking findings, correct"
        "ions attempted for 8 and B6 kept as approved, 4 still open at the freeze; freeze review "
        "NOT APPROVABLE with 8 blocking findings (F1 to F8), no correction or delta round by the "
        "maintainer's decision; gate REFUTED: criteria 1 and 2 met, criteria 3 to 5 not met (3: l"
        "ock not reached; 4 and 5: not run); no scientific execution; no verdict for C1; C1 pause"
        "d (OPEN-V0527, item 6); findings tracked in docs/backlog/v0.5.27-freeze-review-findings."
        "md)"
    ),
    "v0.5.28": (
        "closed, exploratory only (exit criteria 1 and 2 met: RR1 ran once, inputs equal byte for"
        " byte; X1 ran once, exit 0, 54 of 54 rows evaluated: 53 agree, 1 disagrees (C1-45), 0 no"
        "t decided; integrity 10 of 10; comparator_errors empty; gate SURVIVED, 2 minor documenta"
        "ry findings corrected; declared limit: a physical disk peak of about 1.08 GB during RR1 "
        "with the driver review's clone present, above the 1 GB cap on the conservative reading, "
        "about 540 MB for the scientific executions alone; post hoc, method_status: not_validated"
        "; no lock, no verdict, no claim; C1 paused for confirmatory work; finding tracked in doc"
        "s/backlog/v0.5.28-exploratory-findings.md)"
    ),
}
# the declared limits of the v0.5.25 report that go with them (charter, section 2), and the change
# that OPEN-V0526, item 4, wants said
DECLARED = [
    "C1-33 matched under a rule written with its layout known",
    "C1-49's 0.17 is printed, not compared",
    "the form of the author's real SHA256SUMS is not known",
    "the two read comments were edited before they were final",
    "the fixes of F10 and F11 changed src/ beyond PACK-V0525, accepted in CLOSE-V0525, item 6",
    # AMEND-V0529-1: the declared limit of section 3 and the X-01 sentence of section 2, literally
    "the author's files were read before the lock (v0.5.22, block GA); the checks and printed "
    "values are the author's. This is not a blind confirmation. The comparison rule was fixed on "
    "2026-12-12, after that reading; v0.5.28 (X1) evaluated the 54 rows before this lock: 53 "
    "agree, C1-45 disagrees; the fixes of F1 and F3 were chosen after X1.",
    "X-01 (C1-45 disagrees in X1) stays recorded and not decided",
]
# what goes with every result, wherever it is written
LABELS = {
    "disclosure": DISCLOSURE,
    "not_blind": NOT_BLIND,
    "limits": LIMITS,
    "declared_limits": DECLARED,
}
COUNTERS = ("checked", "total", "pin_failures", "unlisted", "not_compared")
STATUSES = ("pass", "fail", "error")


def c1_verdict(rows: list[dict], integrity: dict, errors: dict, expected_ids: list[str]) -> dict:
    """``rows``: each with ``id`` and ``status``; ``integrity``: the five counters; ``errors``: a
    token per failure on Refute's side."""
    passed = sum(1 for r in rows if r["status"] == "pass")
    failed = sum(1 for r in rows if r["status"] == "fail")
    completed, expected = passed + failed, len(expected_ids)
    ids_ok = expected > 0 and sorted(r["id"] for r in rows) == sorted(expected_ids)
    unsure = errors or integrity["not_compared"] > 0  # whether or not ``errors`` says so too
    if unsure or not ids_ok or len(set(expected_ids)) != expected:
        verdict = "INCONCLUSIVE"
    elif integrity["pin_failures"] > 0:
        verdict = "NOT_REPRODUCIBLE"
    elif completed < expected:
        verdict = "INCONCLUSIVE"
    elif failed:
        verdict = "NOT_REPRODUCED"
    else:
        verdict = "REPRODUCED"
    return {
        "claim": "C1",
        "verdict": verdict,
        "expected": expected,
        "completed": completed,
        "failed": failed,
        "integrity": {name: integrity[name] for name in COUNTERS},
        **LABELS,
    }
