# Codex: final review of block ED (v0.5.21), outside the round budget

Same conversation. A new working directory: a fresh clone of `main` at
`d60705be64299fb2231c377cd827e2de0f93ca4d` (pushed), clean. Review only; do not write files.
Answer in English.

## Scope

1. **Block ED's commit** `d60705be64299fb2231c377cd827e2de0f93ca4d`: the final phase report
   `docs/reports/v0.5.21-report.md` (committed blob 25275 bytes, SHA-256
   `7cd488dcfe53e515309055689c076f97f70febc1d5ff417582408dd57efe7183`), the errata entry of
   2026-12-09, and your round 8 stored (`docs/validation/v0.5.21/codex-diff/ed-r8-*.md`).
2. **The seven commits of blocks EA, EB and EC**, which had no final review (the maintainer's
   message for each said not to run Codex): `2c5b0051` (the approved README section),
   `e07c5aa0`, `71b0a1a2` (the report draft's record of it; one word changed), `cee98812`
   (DECISIONS-2026-12-08 and the general audit stored under `docs/plans/audit-2026-12-08/`, with
   English translations), `529e2ad6` (the public text corrections of DECISIONS-2026-12-08, item 3,
   in `README.md`, `README-pypi.md`, `docs/STATUS.md`), `346902da` (ROADMAP lines, the report draft
   and its errata), `33058389` (the date-dependent tests of `tests/v059/test_prototype.py`).

The inputs of round 8 that you cannot check from the clone (the maintainer's chat statement on
criterion 4, the #218 read, CI of `33058389`, block EC's JUnit) are unchanged.

## What to check

1. Whether your three round-8 blocking findings and two non-blocking points are fixed in
   `d60705be`, with no new error.
2. For the seven earlier commits: each change against the decision that authorizes it, stored
   byte for byte under `docs/validation/v0.5.21/` (PUBTEXT-V0521, item 1: the README section
   inserted as approved; DECISIONS-2026-12-08, item 3: the corrections applied exactly as
   written; CAP-V0521); the stored decisions and audit files against their stated hashes where
   given; block EC's change confined to the tests (no published record or `prototype_run.py`
   edited) and its monkeypatching sound.
3. Anything a rule of CLAUDE.md or the charter forbids: vocabulary, labels, records edited that
   must not be, public text beyond what was approved.

## Answer format

First line: `VERDICT: APPROVABLE` or `VERDICT: FIX_REQUIRED`. Then blocking findings (file:line,
what is wrong, the fix), then non-blocking ones. Keep it short.
