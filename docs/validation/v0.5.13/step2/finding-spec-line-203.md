# Finding, 2026-11-28: line 203 of the frozen v0.5.11 spec admits two readings

Recorded under the maintainer's decision AD1 (#218, block AD, recorded at comment 7241818530).
Labels: `exploratory`, `method_status: not_validated`. The spec is frozen and is not edited.

**The text** (`docs/plans/v0.5.11-spec.md`, section 5):
- **Line 182:** "**The out-of-transit baseline** [choice]: the points with d(t, 0) > T (strict).
  Every box depth uses this one baseline."
- **Line 203:** "**The box depth at phase φ:** δ(φ) = x̄(baseline points with d(t, φ) > T) −
  x̄(points with d(t, φ) ≤ T/2)."

**The finding.** Read alone, line 203 admits reading B: the reference is every point with
d(t, φ) > T, so the primary's window is included. Revision 1 of step 2's plan and Codex's first
round read it that way. With line 182's defined term, it reads as A: the reference is
d(t, 0) > T and d(t, φ) > T, so the primary's window is excluded.

**What the two readings give.** For C04, the noiseless secondary depth at the selected cell is
0.00049048 under A and 0.00020499 under B. These come from the unit `c04-readings`,
`plan-proposed-r2.md`, section 2, item 3.

**The decision.** The maintainer chose reading A for step 2 (AD1), on the text alone: line 203
uses the defined term "baseline points", and line 182 says "Every box depth uses this one
baseline". The choice is frozen before the manifest and does not change after the probe.

**For a next version of the spec:** line 203 should name its reference set explicitly, for
example "x̄(points with d(t, 0) > T and d(t, φ) > T)".
