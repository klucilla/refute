# Codex, block BP: one round on stage A of correction 4's calibration (read only)

Please answer in English, read only: do not edit, run, download or write anything. This is the
only round.

## The files (working tree, not yet committed)

- **The plan:** `docs/validation/v0.5.13/step3/c4a/plan.md`.
- **The oracle:** `docs/validation/v0.5.13/tools/c4a_stage_a.py` (outside `src/`).
- **The approval checker:** `docs/validation/v0.5.13/tools/c4a_approval.py`.
- **The units:** `docs/validation/v0.5.13/units/c4a-stage-a.json` and
  `docs/validation/v0.5.13/units/c4a-approval.json`.
- **The tests:** `tests/test_v0513_c4a.py`, on synthetic data only (17 of 17 pass in JUnit).

## The references

- **Rule 3:** `docs/plans/v0.5.13-spec-correction-4.md`, section 4.1. The calibration and its
  exception are in section 4.3, lines 257 to 288.
- **The blind review:** `docs/plans/v0.5.13-spec-correction-4-blind-review/result/answer.md`.
- **Correction 3's F1:** `src/refute/packs/tess/screen_d5.py` (`_f1_box`).
- **The panel's tools:** `docs/validation/v0.5.13/tools/s3_panel.py`.
- **Manifest R:** `docs/validation/v0.5.13/manifests/s3-manifest-r.json`.
- **The precedent:** `docs/validation/v0.5.13/tools/bm_diag_v2.py`.

## The maintainer's instruction (block BP, items 2 and 3, summarized)

- **The question.** Does rule 3, exactly as written, meet the panel's gates for any ν₀ in
  {2, 4, 8, 16, 32, 64}?
- **The cases.** Only manifest R's 40 stars: their null, red, white and alternating inputs,
  rebuilt and checked by SHA-256. Nothing from S2, no position from 121, no download.
- **The procedure.**
  - An oracle outside `src/` scores each case once.
  - It stores correction 3's `oe_box` and what rule 3 needs.
  - It applies the grid by arithmetic.
  - Rule 3 is implemented in full, with the inverse-V_k centring.
- **The gates, per class.** Null at most 3 and red at least 937, with zero `not_assessed` and
  correction 4's calibration-only exception exactly as written. State the active class's
  denominator.
- **No choice rule.** The output is the full table, plus a post hoc summary of the φ̂ distribution.
- **Exit 1:** no ν₀ meets every gate in both classes. Stage A ends, and no other grid, rule or
  subset is tried.
- **Exit 2:** one or more values meet every gate. The work stops, and nothing is frozen.
- **The cap:** 3,000 CPU-s, with 0 bytes of downloads.
- **The single use:** an exclusive marker, the sole launch, the meter's child, no argv, no reuse
  of an approval, no retry.
- **The tests:**
  - the per-case property "rule 3's OE_box ≤ correction 3's, with equality when φ̂ = 1";
  - seven mutations that must be caught: omitted inflation; V_k without σ_r²; ν = K − 1 (one
    pooled centre); inflating one parity only; centring on m_in; reporting without applying;
    coverage-only epochs.

## Questions (yes, no or cannot tell, with the file and line)

1. **Rule 3.** Is it implemented exactly as correction 4, section 4.1, writes it?
   - `epoch_terms` must use the same valid set, weights, epochs and in-transit selection as
     `_f1_box`.
   - Every epoch with at least one valid in-transit point counts.
   - `V_k = s2/W_k + σ_r²`, with `s2` and `σ_r` from F1's metrics.
   - The inverse-V_k centre, ν, Q and φ.
   - φ̂, both parities inflated, a threshold of 3.0, and the refusals.

   Is the self-check against F1's `oe_box` sound?
2. **The cases and the procedure.** Does it score each case once, with the panel's detrend
   repeated (the trend only)? Does it read only manifest R's 40 stars and the verified cache, with
   no S2, no position from 121 and no download?
3. **The gates.** Do `gate_counts` and the plan match the instruction and correction 4's exception
   exactly? That covers absolute counts of the 1,000 planned rows, the 23 `(TIC, slot)` pairs
   excepted for the null and red arms only, any other `not_assessed` disqualifying, and the
   denominators of 998 and 979. Is there no choice rule? Are the exits as instructed?
4. **The single use and the approval.**
   - The checker's line `APPROVE-C4A <plan SHA-256>`, and the body naming the tool, the unit, the
     checker and the commit.
   - The metered provenance of the record.
   - The sole launch, the meter's child check (`s3_panel.launcher_cmdline_problems`), the marker,
     `scientific` and `emits_case_values`.

   Can the unit run twice, or without the approval?
5. **The tests.** Do they really catch each of the seven mutations? Is the property test adequate?
   Is anything untested that matters?
6. **The output and the caps.** Is the output compact enough to stay under 5 MB (about 7,900 rows)?
   Is the 3,000 CPU-s cap with 0 downloads stated right?
7. **The scope.** Classify any finding as one of:
   - "tool or tests only";
   - "changes the question, the cases, the gates or the exits".

End with one line: `VERDICT: SURVIVED`, `WEAKENED` or `REFUTED`. List any blocking finding first.
