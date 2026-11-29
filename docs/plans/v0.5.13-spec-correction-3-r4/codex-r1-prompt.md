# Codex, round 1 of up to 3: is the diff from revision 3 to revision 4 only what AW3 asks?

You are a read-only reviewer in the Refute repository (current directory). Do not modify any
file. Do not open anything under `K:\Meu Drive\Pessoal\Segurança`.

## The maintainer's decisions (block AW, #218, recorded in comment 7249830163; translated)

**AW2, already taken:**
- Blocking B1 to B4: accepted, with the blind review's exact replacement texts
  (`result/answer.md`, section 2). Before writing B1, count deterministically in
  `m227-manifest.json` how many F1 assertions exist and which 16 rule 2 changes (sigma_r,
  sigma_odd, sigma_even in C01, C02, C06, C07, C08 and oe_box in C02); if the count is not 16 of
  86, and 167 the others, STOP.
- Non-blocking 1 to 9: applied.
  - In item 1, the floor's bias numbers (the mean rise of sigma_r^2 per cell) come from a
    read-only recount in `av1-check-cases.json`, not from the reviewer's numbers; both are shown
    side by side.
  - In item 4, Pont's section 2.9 stays as it is; only "is Pont et al.'s sliding window taken at
    four positions" becomes "approximates".
  - In item 6, these enter, each checked at its source: NAEP 2015 (the cap's form) and Hartman &
    Bakos 2016 (single grid); as the basis of the shift average, Scott 1985 and Riley 2008 (NIST
    SP 1065); and Skowron et al. 2016 as the error-floor alternative to rule 1.
  - Item 10 becomes only a note in the report (not in the revision).
- The floor `max(R_0, shift mean)` is KEPT.
  - Justification: the one-way property (no new rejection with the same weights, so the old
    counts stay upper bounds).
  - Label: a post hoc choice of the project, with no published precedent (B3).
  - Alternatives recorded as considered and not chosen: the plain mean with K = 4, the mean over
    all offsets and the maximum over the shifts, with the blind review's reasons (its section 4,
    item 1).
- The risk of a second failure by chance (the reviewer's estimate, 10 to 20 %) is recorded as a
  known risk; the handling of a second failure stays as section 7 says, unchanged.
- Decision B: B1's limitation (#227's assertions only bound sigma_r from above and do not detect
  the absence of rule 2) is DECLARED; no new two-sided assertion is asked for.
- A′ does not change.

**AW3:** write revision 4 (revision 3 is not edited) that changes ONLY this:
- it applies B1 to B4 and the non-blocking items 1 to 9 as in AW2 (the blind review's line
  numbers are revision 3's);
- it records the floor decision and the alternatives;
- it adds to the known results the literature review and the blind review of revision 3
  (verdict, blocking items and risks), citing the files stored in AW1;
- the diff from revision 3 to 4 is stored at
  `docs/plans/v0.5.13-spec-correction-3-r4/diff-from-r3.patch`.

## The files

- Revision 3 (not edited): `docs/plans/v0.5.13-spec-correction-3-r3.md`.
- Revision 4: `docs/plans/v0.5.13-spec-correction-3-r4.md`.
- The diff: `docs/plans/v0.5.13-spec-correction-3-r4/diff-from-r3.patch`.
- The blind review: `docs/plans/v0.5.13-spec-correction-3-r3-blind-review/result/answer.md`; the
  literature review: `.../package/external/literature-review.md`; README and
  `package-check.json` in the same folder.
- A mechanical check of B1 to B4's quoted blocks in revision 4:
  `docs/plans/v0.5.13-spec-correction-3-r4/brtexts-check.json` (tool
  `docs/validation/v0.5.13/tools/brtexts_check.py`).
- The counts: `docs/validation/v0.5.13/step3/aw2-m227-count.json` and
  `docs/validation/v0.5.13/step3/aw2-floor-bias.json` (tool `aw2_counts.py`); the AV1 records
  `docs/validation/v0.5.13/step3/av1-check.json` and `av1-check-cases.json`.
- The sources were read on 2026-11-29 by the author: NAEP
  (https://nces.ed.gov/nationsreportcard/tdw/weighting/2015/trimming_of_student_weights_for_the_2015_assessment.aspx),
  Hartman & Bakos (https://arxiv.org/pdf/1605.06811), Scott (https://www.stat.cmu.edu/~rnugent/PCMI2016/papers/ScottASH),
  Riley (https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication1065.pdf), Skowron
  (https://arxiv.org/abs/1604.01966), `trimWeights`
  (http://r-survey.r-forge.r-project.org/pkgdown/docs/reference/trimWeights.html). You have no
  network; judge only whether the revision's quotations are consistent with the literature review
  and plausible, and say so.

## What to check

1. Every hunk of the diff belongs to AW3's list (B1 to B4; non-blocking 1 to 9 as AW2 says; the
   floor decision and alternatives; the known results; the revision's identity). Name any hunk
   outside, and any AW2 item missing.
2. Each text of B1 to B4 is the blind review's, word for word (or explain each difference). The
   markers and placements must match the review's stated locations in revision 3.
3. The new numbers match the recount (`aw2-floor-bias.json`, `aw2-m227-count.json`) and the
   records: the floor bias per cell, the 486 bins, the 0.69, the 16 of 86 and 167.
4. The one-way argument of the floor is correct as written, wherever revision 4 states it
   (section 4, the property, B3's insert and the floor decision; section 6). Check its condition
   (all four grids valid, unchanged weights) is kept each time.
5. Nothing else of revision 3's rules, bounds, tests or measurement changed; item 10 is not
   applied in the revision.

Answer in English, briefly: a verdict `SURVIVED`, `WEAKENED` or `REFUTED` on "revision 4 is
exactly what AW3 asks, faithfully", then numbered findings, each blocking or non-blocking, with
the line of revision 4.
