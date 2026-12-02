You are a read-only reviewer for the Refute repository (working directory: a clean detached checkout of commit `46d564e8871f8c7fa91b08e8e47cdba5e44b9326`). Write nothing, run nothing that writes. This is ONE round (v0.5.18, block CX, step 3): a review of a specification and its oracle before a blind review and before any measurement. No result of this phase exists.

**Read:**
- `docs/plans/v0.5.18-charter.md` (the approved charter; §3 is the approved design B′, §4 the synthetic measurement, §6 the work, §7 the reviews);
- `docs/validation/v0.5.18/approvals/OPEN-V0518.md` (the maintainer's approval; where it differs from the charter, it rules: rounds, the N1/R1 bounds reported not binding, α, caps, the item-4 stop);
- `docs/plans/v0.5.18-f1-correction-5.md` (the specification under review);
- `docs/validation/v0.5.18/tools/f1c5.py` (its oracle) and `tests/test_v0518_f1c5.py` (its tests: 22, all passing);
- for reference: `src/refute/packs/tess/screen_d5.py` (`f1_box`, F1 at 774ce6e8, unchanged), `src/refute/packs/tess/detrend.py` (`detrend_parts`, `_fit_quadratic`), `docs/validation/v0.5.13/tools/s3_panel.py` lines 434–448 (AM2).

**Questions** (answer each by number):

1. **Taper.** §5 uses c(k) = (1 − k/B) γ̂(k) with B = N_a (the sample size, the full span) and a separate lag support K (the largest within-segment lag of one epoch's influence set), and obtains positive semi-definiteness by clipping the negative eigenvalues of a circulant embedding, not from the taper. Does this satisfy the charter's "positive-semidefinite and Bartlett-tapered"? If a different bandwidth is required by the approved text, say which and why.
2. **h.** Is §3's closed form h = q/g + Sᵀu, u_i = q_i (y_i − 2 μ_p(i)) / g_i, the gradient of F1's contrast with respect to the raw flux through g and the weights g²/σ², with the fit selections and clips fixed? Is §4's S (each knot's last least-squares samples fixed, its pseudo-inverse, the linear blend) the trend's linear map, and do the tests (central differences with the fit fixed; the real pipeline where no clip flips) check it?
3. **Slow component.** The charter says "raw normalized out-of-window flux after per-segment slow-component removal". The specification uses the pipeline's own slow component: AM2's trend under AM2 (x = F − g), the sample's per-segment mean without detrending. The AM2 choice followed a look at oracle metrics on the unit tests' toy curves (no binding stream, no rejection counted); the Status says so. Is the choice within the approved text, and is the disclosure enough?
4. **Lag support and sample.** Is K's definition (in-transit cadences plus, under AM2, the kept samples of the knots they use) correct for hᵀΣ̂h, and is the claim that without detrending the form equals Pont et al.'s per-epoch sum (2006, Eq. 5) right for the binding sector at P from 1 to 6 days? Is the sample right (F1's baseline cadences; under AM2, less fallback cadences)?
5. **Estimator.** Pairwise-normalized γ̂ within segments, M(k) ≥ 100 at every lag, γ̂(0) > 0, a cadence map with tolerance 0.25 step: any defect, or any case where the oracle departs from §5?
6. **not_assessed.** Does §7's list and order match the oracle exactly, and is every invalid fit or estimate `not_assessed` (charter §3)?
7. **D1.** The charter (§3) leaves to D1 the smoother, lag support, gap and missing-pair handling, and the capture of fit samples, rank handling, knot blend and cadence map; the specification fixes them now and says D1 only records them. Is anything D1 would still have to choose?
8. **Oracle against the specification.** Any line where `f1c5.py` does something §§1–8 do not say, or says something it does not do? Does any test draw a binding stream, count rejections, read real data or use the network?
9. **Records.** Are the labels (the carried ones literally as in the charter's header), the sources and the declared limits (§9) accurate? Does the specification claim any adoption, approval or result that did not happen?

Answer in English, short. First line exactly one of `APPROVABLE` (no fix needed before the blind review) or `FIX_REQUIRED`. Then the nine numbered answers, each at most four lines, with file and line for each finding and, for each needed fix, the exact replacement text. Do not reopen decisions the maintainer took (OPEN-V0518, the charter); do not propose a different design.
