# Codex review, round 2 of up to 3: specification correction 3 (#218, AT2)

Same rules as round 1: you are read-only; do not open any Drive path.

## What changed since your round 1
Re-read `docs\plans\v0.5.13-spec-correction-3.md` in full, and the new generated appendix `docs\plans\v0.5.13-spec-correction-3\known-results.md`. The appendix was written by `docs\validation\v0.5.13\tools\sc3_known.py` from the committed records; no value in it was typed by hand.

Your findings, and what was done:
1. **(blocking) B6 arithmetic.**
   - Section 2 now gives the share as 1 − 3.5 × 10⁻⁸.
   - Section 5 gives your figures (0.282 %, 57.1 % of the first bin, 0.494 % of `B`) and the residual local influence.
   - The overflow guard now applies to the weight sums.
   - Section 5 adds that `s²` loses the reduced chi-square guarantee, so `s²(M−1)` becomes an approximation.
   - The effect on the rates is left open.
2. **Identity.**
   - Test 1 now fixes the field set: every existing field, with the four new ones checked apart.
   - The metrics "may change".
3. **Literature.**
   - The quadrature floor and the unweighted alternatives were corrected.
   - κ = 100 is the project's post hoc choice.
   - Pont is the antecedent of the bins.
   - The quotes were checked online on 2026-11-28; the Astier floor is astrometric, and the draft says so.
4. **(blocking) Known results.**
   - The appendix holds every Part S cell, M2, the v0.5.12 white controls, all 24 rows of `explore-candidate3` with their flags, and the two earlier candidates.
   - Section 1 identifies `explore_candidate3.py` as the separate implementation.
   - It states the flags (`sensitivity_below_281` in every red row; `null_above_nominal` for U, P2.4 and B6 at σ_r = 0, and for B6 at both red levels).
   - It gives M2's 11 and 12 of 3,000 for U and B6.
5. **(blocking) S2 and choice A.**
   - Section 7 now fixes the formulas, `c = 0…9` in Part S's order, the generators and the pairing (the only code difference allowed is the seed base).
   - A2 is a separate manifest with its own frozen rule.
   - A1 is the default.
6. **(blocking) Choice B and tests.**
   - B is now closed as a proposed rule: listed replacements, by ID, against an independent oracle with tolerances, pushed before `src/`, with no deselection or `xfail`.
   - #227's 183 assertions stay and must pass; if one would change, the work stops.
   - New tests 3 to 5: the boundary and the next float, the even-count median, and the red-term intermediates. Fixed fixtures are used, and M2 is not rerun.
7. **(blocking) Order and tuning.** Section 7 now binds S2 to:
   - the adopted SHA-256, the `src/` commit, and full CI evidence on it before the freeze;
   - no early scoring of S2 cases;
   - keeping every attempt;
   - a return to the charter's stop if any cell fails.

## Questions
1. Is each finding resolved? If not, give the exact fix.
2. Did any change introduce a new error or inconsistency?
3. Do the appendix's values match the source records?

## Answer
- One verdict: `SURVIVED`, `WEAKENED` or `REFUTED`.
- Then numbered findings, each with file and line, the evidence, the exact fix, and whether it blocks.
- Short.
