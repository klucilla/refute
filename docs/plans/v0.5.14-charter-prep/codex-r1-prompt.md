# Codex, round 1 of up to 3: review of the v0.5.14 charter DRAFT (read only)

You are a read-only reviewer for the Refute repository (working directory: this checkout, at
commit `65188e107b3c7dca9ee31da268b8dfc417db5343` on `main`). Change nothing. Answer in English.

## What to review

`docs/plans/v0.5.14-charter.md`, a DRAFT charter for the next phase, with its prep folder
`docs/plans/v0.5.14-charter-prep/` (`cost_basis.py` and `cost-basis.json`, `known_results.py` and
`known-results.md`, `projection.py` and `projection.json`).

The maintainer's instructions for this draft are the block recorded in
`.cache/v0513/block-bw.md` (item 2 is the charter; item 3 is this review). Read it first.

## The rules it must respect

- `CLAUDE.md` (Process diet 2, items 1, 2, 4, 5 and 7; the non-negotiable rules; the operating
  rules) and `ROADMAP.md` ("How phases work": the advance rule, the amendment of 2026-11-21, items
  3 and 6).
- The v0.5.13 record: `docs/plans/v0.5.13-charter.md` (step 3 is #224), the approved report
  `docs/reports/v0.5.13-report.md`, correction 4 `docs/plans/v0.5.13-spec-correction-4.md` and its
  blind review `docs/plans/v0.5.13-spec-correction-4-blind-review/result/answer.md`, amendment 10
  revision 2, stage A's note `docs/validation/v0.5.13/step3/c4a/note-2026-11-30-stage-a-exit-1.md`.
- The code: `src/refute/packs/tess/detrend.py`, `src/refute/packs/tess/screen_d5.py` (`f1_box`,
  `_noise_f1`), `docs/validation/v0.5.13/tools/s3_panel.py`, `s3_synth2.py`, and
  `tests/v0512_fixtures.py`.

## Questions (answer each)

1. **Feasibility by design.** Can #224's frozen limits (panel, per class: null ≤ 3 of 1,000, red ≥
   937 of 1,000, zero `not_assessed`; S2/S3 cells: null ≤ 19 of 3,000, red ≥ 281 of 300) be met by
   design under D3 (a) and the frozen red-control sizing? Answer yes, no, or unknown, with the
   reason. If no, say exactly why; the draft will record it as the main risk and change no limit.
2. **E1 (section 5.2).** Is the phantom-window design sound and fully fixed before data (no free
   choice left to pick after seeing results)? Check the τ̂² estimator (section 5.2.2) for bias under
   its stated model, the degrees-of-freedom rule, the short-period rule, the independence claim,
   the S2 part (no detrend; the uninjected curve), and the viability criterion (5.2.6) with its
   denominators. Is E1 correctly a rerun needing pre-authorization (b)?
3. **Branch A (section 5.3).** Is the linear-operator model of the interpolation error correct for
   `detrend.py` as written (knots, windows, blending, clip rounds, the knot skip, the upper clip)?
   Is the scope of the `src/` change (where the term enters `f1_box`) right? Are the named
   deterministic checks of item 5 complete and in order under Process diet 2, item 2 (a
   pre-registration checkpoint never merged with the step after it unless the check between them is
   named)? Is E2's futility stop and model check well defined?
4. **Branch B (section 5.4).** Does it follow the advance rule's infeasibility record (Codex and an
   independent review, the maintainer's approval) and change no limit?
5. **Pre-authorizations and stops (sections 7 and 8).** Do they match the block's items (a) to (d)?
   Are (a2) and (e) correctly marked as additions? Is any stop of Process diet 2, item 2 removed?
6. **Caps (section 9).** Do the figures in section 9 match `projection.json`, and does
   `projection.py` compute them correctly from `cost-basis.json`? Is the basis honest (the overhead
   counted; amendment 9's reading)? Any item missing?
7. **Known results (section 3 and `known-results.md`).** Are the figures in section 3 faithful to
   the records they cite? Is any known result missing that a later pre-registration must cite?
8. **Anything that tunes a result to pass a gate,** a forking path, an unexposed-data read, or a
   rule of CLAUDE.md broken.

## The answer's form

1. **Verdict:** `APPROVABLE` or `NOT_APPROVABLE` (as text of a draft charter; the approval itself is
   the maintainer's).
2. **The answer to question 1** (feasibility by design), in one paragraph.
3. **Blocking items:** each with the section and line, the problem, and the exact replacement text.
4. **Non-blocking items.**
5. **What you checked and what you did not check.**
