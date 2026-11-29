# Codex, block BO3, round 1 (a new conversation): specification correction 4, proposed (read only)

Please answer in English. You are a read-only reviewer: do not edit, run, download or write
anything.

The file is `docs/plans/v0.5.13-spec-correction-4.md`, not yet committed. It follows the format of
`docs/plans/v0.5.13-spec-correction-3-r4.md`. The current F1 is
`src/refute/packs/tess/screen_d5.py` (`f1_box`, `_f1_box` and `_noise_f1`). The panel's tools are
`docs/validation/v0.5.13/tools/s3_panel.py`.

## The maintainer's instruction (block BO, item BO3, translated)

- The F1 change that the diagnostic's evidence (BO2) and the literature support. It must be
  derived ONLY from exposed data: the panel's 40 stars and the synthetic data. If a parameter is
  calibrated, the correction says how it is frozen before any new star.
- All the known results (Part S, AU3, AV1, S2, BI2, the panel and the diagnostic), with the
  earlier attempts cited.
- The follow-up measurement:
  - the synthetic measurement again (new disjoint seeds, the same cells and rules);
  - the panel with new DEV-T stars from position 121 (amendment 10), under the same rules (null at
    most 3 of 1,000, red at least 937, zero `not_assessed`);
  - what happens on a new failure.
- The tests before the code, and the declared limits.

## The evidence

- `docs/validation/v0.5.13/step3/bm/bo2-report.md`;
- `docs/validation/v0.5.13/step3/bm/bm-diagnostic-v2.json`;
- `docs/validation/v0.5.13/step3/s3-result-r.json`;
- `docs/validation/v0.5.13/step3/s2-decision.md`;
- `docs/validation/v0.5.13/step3/s3-result-s2.json`;
- `docs/validation/v0.5.13/manifests/s3-manifest-r.json`;
- `docs/validation/v0.5.13/step3/approval.md` (AM2).

## Questions (yes, no or cannot tell, with the file and line)

1. **The rule.** Is rule 3 (section 4.1) well defined and implementable in `_f1_box`? That covers
   `m_k`, `W_k`, `V_k`, ν, φ, φ̂ and the refusals. Is it consistent with how F1 now forms `m_in`,
   `w_par` and `n_eff`? Does `max(1, ·)` really guarantee that it never lowers correction 3's
   variance?
2. **The evidence.** Is the hypothesis in section 2 a fair reading of BO2? Is rule 3 actually
   supported by it? Is anything in BO2 overstated in section 1?
3. **The calibration.** Does section 4.3 keep the calibration on exposed data only (the panel's 40
   stars, S2's development seeds)? Is the choice rule frozen before it runs (the grid, "the
   largest ν₀ meeting every gate"), with an exit if none does, and a freeze before any position
   from 121 is read? Is it correctly described as a rerun needing its own approval?
4. **The arithmetic** (section 5). Are Φ(2) ≈ 0.977, the gate at Φ(1.53), the t quantiles and the
   epoch counts read from manifest R right? Is the conclusion against a pure t threshold and a
   uniform factor sound?
5. **The known results** (section 1). Are they complete and correct against the records? That
   covers Part S, AU3, AV1, S2, BI2, the screening, the panel and the diagnostic. Are the earlier
   attempts all cited?
6. **The follow-up** (section 7). Is it as instructed: S3 with new disjoint seeds and the same
   cells and rules; R2 from position 121 under the same rules? Is the new-failure path stated?
7. **The tests** (section 8). Are they sufficient to catch a wrong or missing rule 3?
8. **The declared limits and open decisions** (section 9). Are they honest? Is D3's arithmetic
   (0.95⁴⁰ ≈ 13 %) right, and is option (b) a selection change only?
9. **The vocabulary and the scope.** Does the correction stay within its scope, with no claim of
   validation, confirmation or discovery, and no change to a threshold or a cell?

End with one line: `VERDICT: SURVIVED`, `WEAKENED` or `REFUTED`. List any blocking finding first.
