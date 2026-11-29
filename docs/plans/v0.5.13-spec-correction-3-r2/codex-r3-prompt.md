# Codex review, round 3 of 3 (the last): specification correction 3, revision 2 (#218, AU4)

Same rules: you are read-only; do not open any Drive path. Re-read `docs\plans\v0.5.13-spec-correction-3-r2.md` in full.

## Your round 2 findings, and what was done
1. **(blocking) K.** The criterion is now the largest deviation from 2/3 over every φ, using `h(frac(φ + j/K))`: 12.5 %, 5.56 % and 3.125 % for K = 2, 3 and 4. K = 4 is the smallest K under 5 %.
2. **(blocking) The index guard and the tests.**
   - An invalid index is non-finite or has an absolute value of 2^53 or more, and gives `not_assessed` with "noise unavailable (baseline or bins)". The change from the current "numerical failure: ValueError" is declared as the one change of reason (sections 4 and 8).
   - Test 1 first requires both codes to assess its fixtures.
   - Test 6 requires `pass` from the old code and `not_assessed` from the new, and adds the invalid-index case.
3. **(blocking) S2.**
   - The S2 metrics are required in every `pass` or `fail` row and may be absent only in `not_assessed`. The decision refuses if `baseline_points_capped` is missing or differs from the freeze's count.
   - A resume reuses only complete, hash-checked records, runs only batches with neither a marker nor a record, and stops on a marker without a valid record.
4. **(blocking) #227's trigger.**
   - Sections 6 and 8 both use "would fail under its frozen assertion".
   - The oracle checks #227's fixed inputs before the `src/` commit; a changed value still inside its interval is listed, not a stop.
   - The separate 183-ID JUnit and the full CI are on the same commit.
5. "50 % lines" is removed; the AR(1) column reads "at least grid 0's (by construction)". The metrics may change only when the clipped `σ_r²` exceeds `max(0, R_0)`.
6. The note distinguishes the review's check (with and without the cap) from AU3 (no cap).

## Questions
1. Is each finding resolved?
2. Did any change introduce an error?
3. Is anything still blocking the fresh blind review?

## Answer
- One verdict: `SURVIVED`, `WEAKENED` or `REFUTED`.
- Then numbered findings, each with file and line, the exact fix, and whether it blocks.
- Short.
