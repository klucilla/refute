# Codex: final review of block DZ (v0.5.21), outside the round budget

Same conversation. A new working directory: a fresh clone of `main` at
`912dce982e970f11b2a2df6707a5133a77addddc`. Three untracked files were copied into it for you to
read: `public-text-draft-946d7d2b.md` (the draft your round 7 read), `public-text-draft-6ac6d8c9.md`
(the same draft after your three round-7 blocking findings were applied; not committed, it goes
back to the maintainer) and `criterion-4-template.md` (the maintainer's template for criterion 4's
comment). Review only; do not write files. Answer in English.

## The block's commits (all pushed)

1. `149c44c127f56b8bbd27f08138b983f6af436a79`: STOPPT-V0521 stored; block DY's pending records
   (your round 6 and DY final review, the CI demo times); the consult's license sources
   (`docs/plans/consult-2026-12-06/sources/licenses.md`, answering your DY final review, item 2).
2. `4f016ef59b9425ef99bc07e1bdf46812aa6cbda4`: your round 7 stored; the phase report's draft
   `docs/reports/v0.5.21-report.md`.
3. `912dce982e970f11b2a2df6707a5133a77addddc`: the cleanup of `.cache/v0521dx` and
   `.cache/v0521dy` (`docs/maintenance/cache-archive-2026-12-06-dz/`).

Also done in the block: a new item on #59 (D21-1, D21-2;
https://github.com/klucilla/refute/issues/59#issuecomment-7462183945). The root README was **not**
changed (STOPPT-V0521, item 3: your round 7 returned blocking findings).

## What to check

1. STOPPT-V0521 (`docs/validation/v0.5.21/stoppt-v0521-body.md`) followed: nothing public
   committed after a blocking round 7; whether `public-text-draft-6ac6d8c9.md` fixes your three
   round-7 findings without a new error (it will not be re-read by a budget round).
2. The report draft against the records it cites: the run-log, the hashes, the CI run and JUnit
   counts, each criterion assessed on its own with its evidence at `64cee073`, the Codex count
   (7 of 8 plus the final reviews), the caps, the limits (including STOPPT-V0521, item 4's
   exception and the #59 points), and nothing claimed that the records do not show. Criterion 4 is
   meant to stay pending.
3. The license sources record: URL, date, literal excerpts, and that the stored consult is not
   edited.
4. The cleanup: the script's guard use and refusals, that only `.cache` paths were deleted, the
   inventory, manifest and deletion log consistent (every deleted file either equal to a tracked
   file, archived with matching hashes, or regenerable).
5. The criterion-4 template against the charter, section 7, item 4.
6. Vocabulary and labels in every new file; anything a rule of CLAUDE.md or the charter forbids.

## Answer format

First line: `VERDICT: APPROVABLE` or `VERDICT: FIX_REQUIRED`. Then blocking findings (file:line,
what is wrong, the fix), then non-blocking ones. Keep it short.
