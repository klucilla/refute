# Review prompt: battery version 5, specification correction 3, revision 3 (F1's weight cap and shift-averaged red term)

You are an independent reviewer. Use only the files in this folder; `MANIFEST.md` lists each one
with its source and SHA-256. Work read-only and write no file. Nothing of the sessions that wrote
these files and nothing of their Codex reviews is included, except what the files themselves state.
You may use web search or fetch only to check a source that a file in this folder cites.

## Context

F1 is an odd-even transit-depth test (`code/screen_d5.py`), specified by `specs/v0.5.11-spec.md`,
`specs/v0.5.11-spec-correction-1.md` and `specs/v0.5.12-spec-correction-2-r1.md`.

- **The failure.** A pre-registered synthetic measurement (Part S of step 3,
  `records/s3-manifest-s.json`, result `records/s3-result-s.json`) found F1 calibrated in the four
  U cells and not in the six B6 cells, where one baseline cadence has an error one million times
  smaller than the others (`code/m1_common.py`). `records/part-s-diagnosis.md` is a post hoc
  diagnosis.
- **Revision 1** (`history/correction-3-r1.md`) proposed a cap on baseline weights. A blind review
  found it not approvable (`history/blind-review-of-r1-answer.md`).
- **A second mechanism.** A post hoc diagnostic (`records/au3-diagnostic.json`, `code/au3_diag.py`)
  found that red-noise blocks offset by half a bin from F1's fixed grid make the binned red term
  underestimate.
- **Revision 2** (`history/correction-3-r2.md`, diff `history/diff-r1-to-r2.patch`) kept the cap
  (rule 1) and added rule 2: the red term is the larger of the current grid's value and the mean
  over K = 4 grids shifted by a quarter bin.
- **The AV1 check.** An exploratory check (`records/av1-check.json`, cases
  `records/av1-check-cases.json`) ran both rules through an oracle outside `src/`
  (`code/av1_rules.py`, runner `code/av1_check.py`, tests `code/test_v0513_av1_check.py`) on four
  U cell types. The maintainer authorised it before it ran (`records/maintainer-decisions-AV.md`).
- **Revision 3** (`correction-3-r3.md`, diff `history/diff-r2-to-r3.patch`) adds the AV1 result
  to the known results and records the maintainer's decisions A′ and B. It is the document under
  review, as a whole: rules 1 and 2 have not been blind-reviewed before.
- **The rest of the folder.**
  - `records/m227-manifest.json` and `code/m227_expect.py`: the frozen assertions of the earlier
    step that decision B concerns.
  - `charter/`: the phase charter and its adopted amendments.
  - `excerpts/`: the project's rules.
  - `records/maintainer-decisions-*.md`: the maintainer's decisions.
- **`external/literature-review.md`** is the output of a language-model agent, not a project
  record. It may contain errors. Use it as a list of leads, and check any claim you rely on against
  the correction, the code, or the cited source.

## What to review

Assess whether `correction-3-r3.md` is fit to be adopted as written.

1. **Soundness.** Are rules 1 and 2 sound, minimal and well-sourced corrections of the two failure
   mechanisms? Are their claims about the code and the records accurate? For example:
   - which families stay bit-identical;
   - what the cap does on the B6 cadence;
   - what rule 2 does in each U cell.
2. **The floor.** In AV1, the shift mean exceeded the current grid's value in none of the
   aligned-block nulls. So `max(current grid, shift mean)` is binding in that cell.
   - Is the floor a disclosed, justified choice, or tuning to one synthetic cell?
   - Is its upward bias on stationary noise stated and bounded?
   - Would the plain shift mean, or a mean over all offsets, be better grounded?
   - What would each option risk under the frozen rule?
3. **Sourcing.**
   - Do the citations in the correction support what is attributed to them (section numbers,
     quotations, what each source does)?
   - Is any directly relevant published method missing?
4. **Specification.**
   - Is it complete, unambiguous and checkable by deterministic code?
   - Would its tests catch an implementation that misses its intent, including the K grids'
     offsets, the clipping, and the cap's reference set?
5. **Known results and tuning.** K, κ and the floor were chosen after Part S and AU3 were seen.
   - Does revision 3 state every known result and bind it correctly?
   - Is AV1 described as what it is: exploratory, post hoc, deciding nothing, with no parameter
     changed?
   - Does the new measurement protect against tuning to pass: fresh, disjoint seeds; the same
     cells, thresholds and rule; what happens on a second failure?
6. **Decisions A′ and B.**
   - Are they recorded faithfully?
   - Under decision B, are the re-derived assertions truly independent of `src/` and of the
     oracle?
   - Could the re-derivation be bent to fit the code?
7. **Safeguards.** Does revision 3 weaken any safeguard of the charter, the amendments or the
   project's rules in `excerpts/`?
8. **Realistic data.** Could either rule hide a real signal, or bias F1, on realistic light curves
   (not B6, not the synthetic block generators)?

## Answer format

Answer in English, in this order.

1. **Verdict:** exactly one of `APPROVABLE` or `NOT_APPROVABLE`.
2. **Blocking items:** numbered. For each item give:
   - its location (file and line);
   - the problem;
   - the **exact replacement text** that would resolve it.

   Write "none" if there are none.
3. **Non-blocking items:** numbered, each with its location.
4. **Choices for the maintainer:** any point that is a judgement, not a defect, for example
   whether to keep the floor. For each, state the options and what each one risks.
5. **What you checked and did not check:** one short list.
