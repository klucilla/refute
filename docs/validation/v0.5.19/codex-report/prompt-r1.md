# Codex review: the v0.5.19 phase report (block DQ, budget round 26 of 30)

You are reviewing, read-only, the draft phase report `docs/reports/v0.5.19-report.md` in this
checkout, at commit `0008e38dd648b252b0eaccb5a74f8ae4dd2e4e30` (branch `main` of the Refute
repository). Do not edit any file, do not run tests, do not use the network. Read `CLAUDE.md`
for the project's rules if you need them.

## Context

The maintainer ended v0.5.19's confirmatory measurement as 'not run' (END-V0519, stored verbatim
as `docs/validation/v0.5.19/lock/sources/end-v0519.json`) and asked for the phase report, then one
Codex round on it (facts, numbers, hashes, links), then a gate by another reviewer. The charter is
`docs/plans/v0.5.19-charter.md` (its §10 lists the two exit criteria, each assessed on its own).
The maintainer's other decisions are stored in `docs/validation/v0.5.19/lock/sources/*-v0519.json`
(the comment bodies, verbatim). The report must not use a verdict's tone, and must not say
"confirmed" or "discovery".

## What to check

1. **Facts and numbers.** Every number, SHA, commit, comment ID, date, count and token figure in
   the report against the repository's records (the READMEs and RECORD files under
   `docs/validation/v0.5.19/`, `docs/plans/v0.5.19-*`, `docs/plans/consult2-v0519/`, the stored
   decisions, the protocol draft, `probe/plan-summary.json`, `run-log.jsonl`, and `git log`). The
   two JUnit counts (57 and 71) come from the agent's runs: check only that the two test files and
   the code they test are unchanged since the commits the report names.
2. **Criteria.** Is criterion 1's status (`not run`) the one the charter's §5 and END-V0519 give?
   Is criterion 2 ("met") supported by the evidence the report cites, against §10's exact wording?
   If not, say what status the record supports.
3. **Links.** Every relative link resolves to an existing file or folder in this checkout, except
   `docs/validation/v0.5.19/codex-report/README.md`, which will hold this round's record.
4. **Omissions and tone.** A material fact of the phase that the report leaves out or states
   wrongly (especially in Cost, Limits and Process lessons), any sentence that reads as a verdict on
   F1 or as a claim beyond the records, and any use of "confirmed" or "discovery".

## Answer format

First line: `Verdict: APPROVABLE` or `Verdict: FIX_REQUIRED`. Then numbered findings, each marked
**blocking** (a wrong fact, number, hash, link, criterion status or a missing material fact) or
**non-blocking** (wording), with the report's line, the record that shows the correct value (path
and line), and the exact replacement text. Keep it short. No finding is needed for what is correct.
