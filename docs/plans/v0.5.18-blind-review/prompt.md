# v0.5.18 blind review of F1 correction 5's specification (the charter, section 7): prompt

You are a fresh, read-only reviewer of the Refute repository (github.com/klucilla/refute). Work on a
clean checkout of commit `60edeb47c4d7b9b633a07a51cb25fd24bb441b93`. Do not create, edit or delete files in it, run nothing that
writes to it, and fetch no light curve, target list or other data. Read only the files listed below;
`MANIFEST.json` gives each file's SHA-256 at that commit: check them first and stop if one differs.
You have seen neither the deliberations that produced these texts nor any reserved data; do not read
review rounds, Codex answers, preparation folders (such as `docs/plans/v0.5.18-charter-prep/`) or
run outputs beyond the listed files. You may run read-only Python (`python3 -I -B`), and the
oracle's tests, which use synthetic arrays only, with exactly
`python -B -m pytest -p no:cacheprovider tests/test_v0518_f1c5.py` (no cache, no bytecode); you may
use web search or fetch, but only to check a source a listed file cites or to look for published methods
that bear on the questions; cite each web source with its URL and the date you read it. Answer in
English.

## What you review

The specification `docs/plans/v0.5.18-f1-correction-5.md`: F1 correction 5, a red-noise-aware
variance for F1, the odd-even transit-depth test of the TESS pack (issue #224). It keeps F1's signed
contrast and threshold 3 and replaces its variance with V = max(V_white, hᵀΣ̂h): h, the contrast's
derivative with respect to the raw flux (through the detrend when there is one), and Σ̂, an
estimated covariance of the raw flux. With it: its oracle `docs/validation/v0.5.18/tools/f1c5.py`
and the oracle's tests `tests/test_v0518_f1c5.py`. Nothing has been measured with it: no binding or
reported run of this phase exists. It is not adopted; adoption belongs to a later confirmatory
phase's freeze review.

## The inputs

- **The approved plan:** the charter `docs/plans/v0.5.18-charter.md` (§3 is the approved design B′;
  §4 the synthetic measurement it will face; §5 the reported Panel R rerun; §§7 to 10 reviews,
  stops, caps and exit criteria) and the maintainer's approval
  `docs/validation/v0.5.18/approvals/OPEN-V0518.md`. Where the approval differs from the charter,
  the approval rules: the round count, the N1 and R1 bounds reported and not binding, α per bound,
  the caps (150 CPU-h), and the stop before any binding run when the projection exceeds the cap.
  `ROADMAP.md`, "Current phase", records the opening.
- **The code the oracle builds on** (unchanged by this phase): `src/refute/packs/tess/screen_d5.py`
  (`f1_box`, F1 at 774ce6e8), `src/refute/packs/tess/detrend.py` and `params.py` (the detrend AM2
  uses), `src/refute/packs/tess/synthetic.py` (`sector_times`), and
  `docs/validation/v0.5.13/tools/s3_panel.py`, `detrend_every_cadence` (AM2, lines 434 to 448).
- **The inherited definitions** (the gates and the binding model): `docs/plans/v0.5.17-gates-spec.md`
  (§5: the six proposed gates), `docs/validation/v0.5.17/d1/d1-record.md` (§§1 and 2: the binding
  model, designs, pool and draw), `docs/validation/v0.5.17/tools/sim17.py`,
  `docs/validation/v0.5.16/d1/d1-record.md` (the model, the ideal test and the defects N1, R1, A1,
  R-a), `docs/validation/v0.5.16/tools/d2_sim.py` (the synthetic sector and noise) and
  `docs/plans/v0.5.16-charter.md`, §3.
- **The scoped known results** (what was known when the specification was written):
  `docs/plans/v0.5.14-charter-prep/known-results-r2.md`, `docs/plans/v0.5.16-gates-spec.md`,
  `docs/reports/v0.5.16-report-correction-2026-12-01.md`, `docs/reports/v0.5.17-report.md` and
  `docs/reports/v0.5.17-report-correction-2026-12-02.md`; Panel R's result
  `docs/validation/v0.5.13/step3/s3-result-r.json` and the BM diagnostic's report
  `docs/validation/v0.5.13/step3/bm/bo2-report.md`; the 2026-11-30 direction reviews,
  `docs/plans/direction-2026-11-30/README.md`, `RECORD.md` and the three
  `*-answer-translation-en.md` files there (agent translations; the originals prevail). The
  specification's Status also states one choice made after looking at the oracle's metrics on the
  unit tests' toy curves.
- **The project rules:** `CLAUDE.md` (core principle, non-negotiable rules, pre-registration
  process, Process diet 2 items 4 and 7).

## Questions

1. **Fidelity.** Does the specification implement the charter's §3 (B′) as approved, with nothing
   added that the approved text excludes? Where it fixes now what §3 leaves to D1, is each choice
   within the approved text, stated exactly, and free of tuning to a known result?
2. **The derivative.** Are §3's closed form of h and §4's linear map S correct for F1's contrast
   through AM2 with the fit's selections and clips held fixed? Do the tests check them (central
   differences with the fit fixed; the real pipeline where no clip flips)?
3. **The covariance.** Is §5 sound: the sample, the slow-component removal, the cadence map, the
   lag support K, the pairwise estimator with at least 100 pairs per lag, the Bartlett taper with
   B = N_a, and positive semi-definiteness by spectral clipping of a circulant embedding? Does it
   capture the red noise of the binding model (AR(1), τ = 6 h, against a 2.5 h box) that F1's white
   variance misses? Are §9's declared limits complete and correctly signed?
4. **Determinism and completeness.** Is every step exact enough for deterministic code and a later
   source-equivalence check, with no choice left open? Does the oracle do exactly what §§1 to 8 say?
   Are §7's `not_assessed` reasons complete, and does nothing PASS without coverage?
5. **Likely behaviour.** Qualitatively, and without running a binding stream: is correction 5 likely
   to meet the charter's §4 gates in the binding cells (W, R6, R6 + S1, R6 + S2), and where would it
   most likely fail? Is anything in the design likely to make the measurement uninformative?
6. **Safeguards.** Does anything weaken a safeguard of the charter, the approval or the project's
   rules (pre-registration order, hidden data, rerun approval, labels, results never tuned to pass a
   gate)?

## Your answer

A verdict line, one of `APPROVABLE`, `APPROVABLE_WITH_CHANGES` or `NOT_APPROVABLE`, for the
specification; then each blocking item with its location (file and lines) and the exact replacement
text; then non-blocking items, briefly; then your answer to question 5; then the files you read and
the SHA-256 you checked.
