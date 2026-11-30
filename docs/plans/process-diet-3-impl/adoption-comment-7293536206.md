ADOPT-PD3 905a839347ebb66b2c4c2487a7ab2b818bf925a4

1. Adopt: docs/plans/process-diet-3-final.md at 905a839347ebb66b2c4c2487a7ab2b818bf925a4 (SHA-256 49650b8f9d223dc9e17176e766105b5eda82d41c6a33f041a3859b7791dbeb87) is adopted as Process diet 3, with the editorial resolutions of its open points P1 to P15 given in item 5, and nothing else.
2. S7: option S7-a.
3. Implementation: authorized as process work outside any phase (no phase is open), in the order of the final text's section 6, touching only: CLAUDE.md, ROADMAP.md, scripts/lane.py, scripts/commit_checked.py, .github/workflows/ci.yml, calibration/OPEN-LOCKS.json, tests/test_lane*.py (including the test that nothing outside src/refute/experimental/ imports from it), CHANGELOG.md and docs/engineering/log.jsonl. Steps 1 to 4 run without a further stop, provided these deterministic checks pass in between: (a) after commit 1, a script shows that every text block of the final text, as resolved in item 5, is present in CLAUDE.md and ROADMAP.md at its stated place, and that no other line changed; then one Codex round on commit 1's diff against the final text and this comment; (b) after commit 2, scripts/ci_evidence.py <sha> --level full passes on that exact commit, and the round's one Codex review has no blocking finding. A failed check, a blocking finding, or any need to change pyproject.toml, uv.lock or a third-party dependency returns the stop to me. src/refute/experimental/ is not created now.
4. Open locks at adoption: none. v0.5.14 closed with no scientific execution, and no lock was made since the v0.5.5 pause. calibration/OPEN-LOCKS.json starts as [].
5. Editorial resolutions (placement and wording only; no new rule content):
   P1: the K6 paragraph enters CLAUDE.md as the last paragraph of "## Two lanes", starting with the bold label "What never changes.".
   P2: outside "## Two lanes", references read "Two lanes, section 2.2" and "Two lanes, section 2.3"; inside it, "section 2.2" and "section 2.3" as given.
   P3: ROADMAP.md, "How phases work", first bullet: row 1's sentence is appended word for word.
   P4: in both Process diet 2 headers (CLAUDE.md and ROADMAP.md), one sentence is added at the end: "It is amended by Process diet 3 (items 1 and 6; Process diet, lines on Codex and the caps ledger)."
   P5: Working mode (v0.3), item 1: ", for confirmatory-lane work and `free` changes," is inserted directly before " go as **direct commits to main**".
   P6: one line directly below ROADMAP.md's closed-phases table: "The engineering lane's changelog is `CHANGELOG.md`."
   P7: with S7-a, row 3's first sentence reads: "A `guarded` change uses a pull request and requires the evidence of Two lanes, section 2.2."
   P8: the table row stays as written; ROADMAP.md item 6 (as amended by S4) and section 2.3's last sentence govern rule changes.
   P9: as the final text places it.
   P10: the applicability clause stays as written; implementation item 3 reads "outside any phase (no phase is open)", as in item 3 above.
   P11: the "Applies" paragraph is the first paragraph of "## Two lanes", as the final text places it.
   P12: the S7-a text is the last paragraph of section 2.2 of "## Two lanes", after the exact-SHA sentence.
   P13: as the final text places it.
   P14: "public" in plain text (the bold only marked the reviewer's addition).
   P15: with S7-a, B7's sentence "The agent merges a `free` pull request itself once section 2.2 holds." is removed; guarded merges follow section 2.3 and the K6 paragraph.