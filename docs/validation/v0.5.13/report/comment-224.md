## Status (v0.5.13, 2026-11-30): not met in this phase

Labels: `exploratory`, `method_status: not_validated`. This is a status note, not a verdict and
not the phase's close; the maintainer records the close.

#224 is **not met** in v0.5.13. Step 3's real-curve panel failed, and the follow-ups did not
change that:
- **Part S:** failed (`docs/validation/v0.5.13/step3/s3-result-s.json`).
- **Correction 3, revision 4, and S2:** S2 passed on synthetic data
  (`docs/validation/v0.5.13/step3/s2-decision.md`).
- **The real-curve panel (manifest R):** `panel_passes: false`
  (`docs/validation/v0.5.13/step3/s3-result-r.json`).
  - Null fails were 51 (quiet) and 79 (active), against at most 3 per class.
  - `not_assessed` was 2 (quiet) and 21 (active) per arm, against 0, so the red gate failed too,
    although both red fail counts were above 937.
- **Correction 4 and charter amendment 10, revision 2:** not adopted. Their blind review returned
  `NOT_APPROVABLE` for both
  (`docs/plans/v0.5.13-spec-correction-4-blind-review/README.md`).
- **Stage A of correction 4's calibration** (exploratory, post hoc): exit 1, no ν₀ meets every
  gate in both classes
  ([note](https://github.com/klucilla/refute/blob/main/docs/validation/v0.5.13/step3/c4a/note-2026-11-30-stage-a-exit-1.md)).
  No other grid, rule or subset is tried in this phase.

**Where it is recorded:**
- [status of correction 4 and amendment 10 rev 2](https://github.com/klucilla/refute/blob/main/docs/plans/v0.5.13-spec-correction-4-status-2026-11-30.md);
- [the draft phase report](https://github.com/klucilla/refute/blob/main/docs/reports/v0.5.13-report.md);
- the decisions on #218.

This issue stays open.
