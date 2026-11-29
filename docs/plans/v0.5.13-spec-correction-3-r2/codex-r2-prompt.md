# Codex review, round 2 of up to 3: specification correction 3, revision 2 (#218, AU4)

Same rules as round 1: you are read-only; do not open any Drive path. Re-read `docs\plans\v0.5.13-spec-correction-3-r2.md` in full.

## Your round 1 findings, and what was done
1. **(blocking) The floor's condition.**
   - Section 4 now states that the property holds only when all four grids are valid, and that a case can go from `pass` or `fail` to `not_assessed`; section 6 repeats it.
   - Section 4 fixes the index `floor((t − (t_min + j·T/4))/T)` with negative indices included, the reason for an unformable index (`not_assessed`, never an exception), `s²` computed once over the whole baseline with the capped weights, and one clipping after every grid and the mean are valid.
   - Test 6 checks the transition.
2. **(blocking) K = 4.**
   - Section 4 now justifies it by a declared criterion of phase coverage: the shift average's dependence on the unknown phase, ±9 % for K = 2 against ±2.4 % for K = 4, with a criterion of under ±5 %.
   - It says that K = 2 would also pass both block cells on paper.
   - The transit-locked estimate and the finer-K equivalence are marked as approximations.
3. **The projections.**
   - The bounds are on the expected g (the 50 % lines), not the probability of passing.
   - The white part is `s²(1/W_odd + 1/W_even)`, about 2.5 % and 1.8 %.
   - The aligned cell is 8/293 by the model, with the review's 296 named as its own.
   - The AR(1) "+2 %" and "±1" are removed.
4. **(blocking) B1 (b) and (c)** are restored word for word. The updates are separate notes. A′ (A1's extension to the other six families) is an explicit open decision.
5. **(blocking) The tests and #227.**
   - The tests' push freezes the IDs, fixtures, oracle and tolerances.
   - The red set on the listing's commit is exactly the union of new and replaced tests.
   - The approved `src/` commit needs full CI and a separate JUnit with exactly the 183 frozen IDs.
   - A successor set (decision B (i)) needs its own approval and intervals derived independently of seen values.
6. **(blocking) S2.**
   - The cap check is computed from the frozen inputs at the freeze and compared with F1 only where the metric exists.
   - Adoption names the reviewed SHA-256, and the run is bound to the approved diff and the manifest's SHA-256.
   - No early scoring by any implementation.
   - A resume reuses only batches proved unscored.
7. **188 ms** is a cost scenario. Identity is conditioned on an assessed result, intact weights and equality after clipping. "About half" is removed, and historical results stay bound to their estimator.

## Questions
1. Is each finding resolved?
2. Did any change introduce an error?
3. Is anything still blocking a fresh blind review?

## Answer
- One verdict: `SURVIVED`, `WEAKENED` or `REFUTED`.
- Then numbered findings, each with file and line, the exact fix, and whether it blocks.
- Short.
