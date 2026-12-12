# Round review of block HK (#218, 2026-12-12)

The round's one Codex review (CLAUDE.md, Working mode (v0.3), item 2) of commit
`d49aead9bc1bde050cc0c5257ac1d9c90faa7cf5`, in a new read-only conversation: effective model `gpt-6.3-astra`,
effort high (the session's `turn_context`; CLI 0.177.1, thread `01a2688e-0962-7b10-aff3-eb7fbed7e676`).
Question: [`prompt.md`](prompt.md). Answer, unchanged: [`codex-answer.md`](codex-answer.md). It recommended
fixing ten findings before the opening and gave two for the backlog. **There was no second round:** the
corrections below were checked by the agent, not by Codex.

The agent checked each finding at its source; **all twelve hold, and all twelve are corrected.** This block may
commit only new files, so the corrected texts are new files, and the first versions stay as committed:
[`v0.5.25-charter-r2.md`](../v0.5.25-charter-r2.md), [`v0.5.25-conditions-r2.md`](../v0.5.25-conditions-r2.md)
and [`v0.5.25-charter-check-r2.md`](../v0.5.25-charter-check-r2.md). **Only the r2 files are proposed for approval.**

| ID | Finding | Correction |
|---|---|---|
| HK-1 | C-09 attributed "no author code runs" to CLAUDE.md | it now cites the charter, section 1 |
| HK-2 | the check counted as "covered by the text" conditions whose detail is only in the conditions file | a new status, "Partly", and a new count |
| HK-3 | C1-23 had two deciding rules: token-forced, and the author's check if different | the override is removed: the printed token decides |
| HK-4 | C-18 asked for a git SHA-1 of the preprint, which is no git object | repository objects and the preprint have their own checks |
| HK-5 | C-12 asked for an unchanged `pyproject.toml` and for a new entry point in it | unchanged except for the approved entry point; Actions pins included |
| HK-6 | E4 had no procedure, reason or trigger; E1 to E3 no exact command | the table "Named executions" of the conditions file |
| HK-7 | C1-09 and C1-10 could count "one with six" twice | every token maps to its own occurrence; a control removes "one with seven" |
| HK-8 | no defined status or next step for several failures | a table in the charter, section 9 |
| HK-9 | criterion 5 could be met by the sending alone; a completed `REFUTED` gate looked sufficient to publish | the complete reply annex, bounces, and a **passed** gate |
| HK-10 | R0's tests of duplicate IDs, invalid numbers, substituted outputs and the 11 inputs were dropped undeclared | restored in C-09 and C-19 to C-23 |
| HK-11 | peak disk was only measured at the end | a bound fixed beforehand; an unknown use is a stop (C-26) |
| HK-12 | no check of retrievable sealed evidence, nor of the one-command dossier | added to C-29 and C-37 |

## Three more corrections, found while applying these

1. **The order of the executions.** The audit can change the manifest, and the input check reads the manifest, so
   the audit is now E1 and the input check E2. Each verifies its own input's pin before using it.
2. **The recount** evaluates no input: it checks the outputs against the seal and rebuilds the verdict from the
   recorded rows. It is verification (CLAUDE.md, Process diet 2, item 4), so it left the count of executions.
3. **Details of R0 and of the consultation of 2026-12-12** that the first version had shortened are back in C-04, C-07,
   C-10 and C-11.

## Effect on doubt 1

The decision stands: one precedence (printed token, then the author's check, then `unresolved`). Its record
([`v0.5.25-charter-review/README.md`](../v0.5.25-charter-review/README.md)) reports that both advisers kept C1-23's
rounding only if it equals the author's check. That is superseded by HK-3: under the precedence itself, `99.6%` admits
one reading, so the printed digits decide, and a different author's check is recorded, not used. No output value
was read for this correction.
