# The review of the v0.5.27 charter's draft

The round's one final review (CLAUDE.md, Working mode (v0.3), item 2), under Convergent reviews, item 1, on the whole draft. **`NOT APPROVABLE`, 11 blocking findings, 12 that do not
block.** All eleven hold, as the agent checked in the rules and the code cited, and each was corrected once. **No second pass read the corrections,** by the maintainer's instruction of one pass.

- **Conversation:** new and read-only, thread `01a28126-4119-7790-9124-3b8b4fe4dfbb` (read from the review's own events file), one turn. Model `gpt-6.3-astra`, effort `high`, sandbox
  `read-only`, Codex CLI `0.178.0-alpha.5`, read from its own session record. Processors 8 to 31, BelowNormal. Tokens: 2,448,180 input (2,284,325 cached), 10,316 output.
- **What it read:** a clean clone at `54dbcbdbd4f01fe6ee9e066e1e48d128915f13ea`, with the draft added as `docs/plans/v0.5.27-charter.md`, not committed: 148 lines, SHA-256
  `b8adc505a939b6b74f5d1e40c8c7accd5165db1fa5539f915fa57b44a2483eaa`.
- **The corrected charter:** [`v0.5.27-charter.md`](../v0.5.27-charter.md), 142 lines, SHA-256 `e67bef8efa7d7aa15f11d49143d578165649dbca586ec1a5de6d6ce6dd0e8206`.

| File | What | SHA-256 |
|---|---|---|
| [prompt.md](prompt.md) | the question, as sent | `fada731d3f1d9850fb45d4d3dbb7ae7bee786481f29fac794af53a6f7cbc6fae` |
| [answer.md](answer.md) | the answer, unedited | `6a0302ebc27bd32fb980917296f7300315eeb26c8c8bfa7fdeb89bdeade199b2` |
| [fixes.diff](fixes.diff) | everything that changed from the reviewed draft to the corrected charter | `7c2280ebbd6af2c7cd9af79d99bd2f00bd37e6b62b498883e286e2785aab2aab` |

## The blocking findings (lines of the corrected charter)
| ID | Finding | Correction | Lines |
|---|---|---|---|
| B1 | the test fixture's B1 fix still deleted inside pytest's temporary folder, outside the project in CI | fixed in the tests, not only in the text: every `World` lives in a `cache_test_dir()` folder under `.cache/test-*`, and `remove_inside()` refuses any other root (commit `ab6c93c123727b5041dde4b076aaf33888c53088`, 455 passed; [the dated record's addendum](../../validation/v0.5.26/correction-2026-12-16-b1.md)) | 55 to 56 |
| B2 | `compare/verdict.py` "unchanged" would emit four limits labels, not five | the algorithm and precedence stay; `LIMITS` and `LABELS` gain v0.5.26's label; every result-bearing artifact carries the five and the disclosure | 40 to 41 |
| B3 | the log's contents did not guarantee the record of each execution | before-entry and after-entry fields named; a private after-record with a public SHA-256; a missing or torn entry is a stop and an incident; complete outputs without an after-entry are a failure of the evidence | 43 to 46 |
| B4 | "the log is never evidence" contradicted the proof of order | only code is barred from reading it to admit, classify or decide; the operator, the recount and the gate check order against approvals, K's push run, E4's output and the seal | 45 to 46 |
| B5 | E4's `inputs.json` and C1's `run` would land inside the locked bundle | exact working directories: E4 in its own clone, its output copied out; C1 and V1 each from the root of a fresh clone, `run` outside the bundle | 63 to 67 |
| B6 | removing the admission also removed the locality checks of R and F | the stateless locality checks are kept; only the decision from the execution history goes | 39 to 40; C-18 |
| B7 | the zero-tolerance reason of criteria 1 and 2 was missing | restored | 110 |
| B8 | the table merged a wrong K with an unestablished one, and a pre-C1 failure with an incomplete C1 | three rows; 5.3 applies once C1's before-entry is written; a prerequisite's failure takes precedence | 47, 119 to 121, 131 |
| B9 | V1's completion, its comparison with the sealed core and its annex failures were not fixed | the same completion predicate for V1; compared with the sealed core; the recount checks the annex; one row for every V1 or annex failure | 51, 53 to 54, 124 |
| B10 | an `INCONCLUSIVE` package met criterion 4 even with a failed recount; error rows had no observation | only completed rows need verified inputs and an observation; errors and counters reconcile; criterion 4 needs all its requirements | 53 to 54, 131 |
| B11 | a failed core recheck invalidated criterion 5 and offered a new annex | two rows: an annex defect (criterion 5), the core's failure (criterion 4, criterion 5 on its own evidence) | 127 to 128 |

**Added by the agent** from the non-blocking N1 and N2: the opening's approvals name E4, the rule of 5.2 and 5.3, the advisers (purpose, number, cost), and each publication apart from its text
(134 to 135). The other findings that do not block are in [the backlog](../../backlog/v0.5.27-charter-review-findings.md).
