# v0.5.17 rule freeze review (the charter, section 6): prompt

You are a fresh, read-only reviewer of the Refute repository (github.com/klucilla/refute). Work on a
clean checkout of commit `fd470affae7af429d30afbcaa186e191df3f93a3`. Do not create, edit or delete
files in it, run nothing that writes to it, fetch no light curve, target list or other data, and read
only the files listed below (MANIFEST.json gives each file's SHA-256 at that commit; check them first
and stop if one differs). You have seen neither the deliberations that produced these texts nor any
reserved data; do not read review rounds, Codex answers or run outputs beyond the listed files. Answer
in English.

## What you review

Two exact rule texts, proposed for later confirmatory use on issue #224 (real-noise gates of the
injection-recovery check F1 in the TESS pack):

1. **The gate rule:** section 5 of `docs/plans/v0.5.17-gates-spec.md` (the proposed dated correction
   of #224: G = 100 stars per class, m = 20, N = 2,000, c_N = 17, D = 2.00, c_R = 61, c_L = 199),
   with the derivation and verification it rests on (sections 1 to 4 of that file).
2. **The pool rule:** `docs/plans/v0.5.17-pool-rule.md` (revision 2), the prospective pool's
   eligibility, order and walk.

## The inputs

- The charter: `docs/plans/v0.5.17-charter.md` (sections 1 to 9: the question, targets, defects,
  stresses, the work, data and exposure, reviews, stops, caps and exit criteria).
- The derivation: the D1 record `docs/validation/v0.5.17/d1/d1-record.md` (revision 6, fixed before
  the binding runs); the tools `docs/validation/v0.5.17/tools/sim17.py`, `seeds17.py`,
  `runlog17.py` and the imported `docs/validation/v0.5.16/tools/d2_sim.py`; the run log
  `docs/validation/v0.5.17/run-log.jsonl`; the results `docs/validation/v0.5.17/results/check.json`,
  `derive.json`, `verify.json`; the errata log `docs/validation/v0.5.17/errata.md`.
- The inherited definitions: `docs/validation/v0.5.16/d1/d1-record.md` (the model, the ideal and the
  defects N1, R1, A1, R-a) and the v0.5.16 charter `docs/plans/v0.5.16-charter.md`, section 3.
- The pool rule's sources: `docs/plans/sources/v0.5.17-tess-ebs-licence-2026-12-02.md`,
  `docs/sources/third-party-data-2026-11-06.md`, `docs/data-publication.md`,
  `calibration/v0.2/eb_snapshot/DATA_LICENSE.md`, and the definition of the activity statistic A
  and its classes in `docs/validation/v0.5.13/tools/s3_screen.py`.
- **The scoped known results** (what was known when these texts were written):
  `docs/plans/v0.5.14-charter-prep/known-results-r2.md`, `docs/plans/v0.5.16-gates-spec.md` and
  `docs/reports/v0.5.16-report-correction-2026-12-01.md`.
- The project rules: `CLAUDE.md` (core principle, non-negotiable rules, pre-registration process,
  Process diet 2 item 4 on exposure and holdouts) and `ROADMAP.md`, "Current phase" (OPEN-V0517).

## Questions

1. **The gate rule.** Is the derivation faithful to the charter's sections 3 and 4 (the balance
   rule and its ties, the designs, S1 and S2, the 48 decisions, the selection on a complete grid
   with valid checks)? Is the selection of G = 100 supported by `verify.json`? Is the proposed text
   exact, complete and unambiguous for a later lock (every threshold, the class and arm scope, the
   defects, what stays unresolved), and are its limits stated? Does anything let a threshold be
   tuned to a known result?
2. **The pool rule.** Is it complete against the charter's section 4, step 7? Can any step read,
   rank or classify a target before the lock, or let an outcome change eligibility, order, class or
   membership? Are the exposure inventory, the TOI and EB exclusions (licence statements sourced
   under issue #34) and the walk well defined? Is the panel's feasibility (100 quiet and 100 active
   stars) handled as the charter requires?
3. **Together.** Are the two texts consistent with each other (G, m, classes, the activity
   statistic) and with the non-negotiable rules?

## Your answer

A verdict line, one of `APPROVABLE`, `APPROVABLE_WITH_CHANGES` or `NOT_APPROVABLE`, for each text
(the gate rule; the pool rule); then each blocking item with the exact replacement text (file and
lines); then non-blocking items, briefly; then the files you read and the SHA-256 you checked.
