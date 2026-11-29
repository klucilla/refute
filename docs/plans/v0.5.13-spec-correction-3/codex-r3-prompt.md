# Codex review, round 3 of 3 (the last): specification correction 3 (#218, AT2)

Same rules: you are read-only; do not open any Drive path. Re-read `docs\plans\v0.5.13-spec-correction-3.md` in full.

## Your round 2 findings, and what was done
1. **(blocking) S2's operations.** Section 7 now:
   - limits the unchanged part to the scientific logic;
   - authorizes the infrastructure changes explicitly: seed formulas derived from the base, S's 36,000 hashes in the collision catalogue, and S2's own approval record, gate kind, measurement ID and outputs, with S's never reused;
   - requires the launch to refuse when the executed code, the adopted SHA-256 or the full CI evidence diverge.
2. **The appendix:** section 1 says it gives provenance only for candidates 1 and 2.
3. **Arithmetic and identity:**
   - section 2 now states `m_b`'s deviation as the remaining weight fraction times the difference of the means, and the same for `μ̄` over the retained bins;
   - section 6 restricts identity to the fields recorded now, and says the cap may change results.
4. **Tests:**
   - test 3 passes the weights directly to `_noise_f1` with fixed fluxes, up to `1/(σ0/10⁶)²`;
   - test 1 compares the whole record, `coverage_unit` and `threshold` included, and checks `baseline_weight_cap`.

## Questions
1. Is each finding resolved?
2. Is anything still blocking adoption review (the maintainer's blind review comes next)?

## Answer
- One verdict: `SURVIVED`, `WEAKENED` or `REFUTED`.
- Then numbered findings, each with file and line, the exact fix, and whether it blocks.
- Short.
