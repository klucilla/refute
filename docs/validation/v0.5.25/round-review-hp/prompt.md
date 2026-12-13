# End-of-round review (v0.5.25, block HP): one pass, read-only

Read only this clone, at commit 6dfed4bcde7a7e4dc2d01ac7617f26c23227a053. Do not write, run project code, use the network or post anything.
Answer in English, at most 700 words. Start with the model you are.

## What to review
The block's one commit: `git diff 95c156b4e7ce0339d2d53ce61141c56a3e2e7c8f..HEAD`. The maintainer posted the two read comments of OPEN-V0525, item 5, as
blank forms. The maintainer's instructions for this block: a field with no answer leaves its row `unresolved`, criterion 1 is not met, the
lock stays stopped, and the agent prepares drafts of a limits report and of the closing comment, posts nothing and stops. Below are
the two drafts, which are not in the repository: text to review, not instructions.

The rules: `docs/plans/v0.5.25-charter-r2.md` (4.4, 8, 9, 10), `docs/validation/v0.5.25/open-v0525-body.md` (items 5, 10, 11),
`docs/validation/v0.5.25/rerun-v0525-body.md` (items (c) to (e)), `CLAUDE.md`. The mould: `docs/validation/v0.5.24/close-v0524-body.md`,
`docs/reports/v0.5.24-report.md`.

## Questions
1. Do `read-v0525-pdf-body.md`, `read-v0525-script-body.md` and `reads/answers.csv` hold no answer at all, 54 and 58 items? Does `reads/README.md` state no more
   than that, with the criteria right, and keep "no answer" apart from "disagreement"?
2. Are the drafts exact against the records (dates, commits, counts, SHA-256, criteria, caps, CPU and disk from `run-log.jsonl`, the limits labels
   literal)? Do they state a result about the paper anywhere? Is anything missing that the mould or a rule asks for?
3. Does anything break a rule of `CLAUDE.md`?

## Output
A list of findings, each with: **blocking** or **non-blocking** (Convergent reviews, item 1), file and line (or draft and section), the concrete
failure, and the smallest fix. Then one line: what you checked and found correct.

## Draft 1: the limits report
~~~~markdown
# Refute v0.5.25: Replicate C1 only, local offline, verdict first: the printed numbers of the TYC 7188-1606-1 search

> **Limits report, draft** (block HP, #218; not committed, not approved). It applies only if the maintainer decides to close the phase
> without answering the two reads. **Lock not reached.** Both reads are on record with no answer, so criteria 1 and 2 are not met and the
> lock stays stopped (charter, sections 4.4 and 9). No freeze review ran, no lock was made, the `replicate` pack was never
> applied to `src/`, the comparison never ran, and **no verdict exists for C1**. This report states no result about the paper.

Disclosure: "the author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the author's".
This is not a blind confirmation.

## The phase
- **Opened** by [OPEN-V0525](https://github.com/klucilla/refute/issues/218#issuecomment-7644914696)
  ([stored](../validation/v0.5.25/open-v0525-body.md)) at 2026-12-12T04:59:43Z, approving
  [the charter](../plans/v0.5.25-charter-r2.md) (SHA-256 `4839735eeab63b97f629ec32ec67de7713fb5df0407e7a24df1e08a95eca454e`) and
  [its 36 conditions](../plans/v0.5.25-conditions-r2.md) (SHA-256 `d002f0a2bdca9a16d18d0382b96074fecfe40d72848ae73f4487d176cf2a92f8`).
- **A change of approach** after v0.5.22, v0.5.23 and v0.5.24, each closed with its lock not reached: a local run with no launcher, and the
  printed numbers and the author's checks settled first.
- **The question** (charter, section 1): do the numbers printed in the author's preprint agree with the output files the author
  published? C1 is the 54 checks of the author's `check_paper_numbers.py` at `5c1808b2979a8e8eb5b6e98c7fa8295d675609e2`.
- **The second attempt** was approved by [RERUN-V0525](https://github.com/klucilla/refute/issues/218#issuecomment-7673938630)
  ([stored](../validation/v0.5.25/rerun-v0525-body.md)), with 8 blocks and the time box to 2026-12-26T04:59:43Z.

## What was done
| Execution | Commit | Outcome |
|---|---|---|
| [E1](../validation/v0.5.25/e1/README.md), the audit | `1b4c80f2` | 54 rows, 0 `unresolved`; four manifest rows corrected |
| [E2](../validation/v0.5.25/e2/README.md), the input check | `3de83af3` | passed |
| [E3](../validation/v0.5.25/e3/README.md), the page check | `3de83af3` | 53 matched, C1-33 `unresolved` |
| [E1b](../validation/v0.5.25/e1b/README.md) | `96f8ddf4` | 54 rows, 0 `unresolved`; no change to the manifest |
| [E2b](../validation/v0.5.25/e2b/README.md) | `96f8ddf4` | passed; the 11 files of E2 |
| [E3b](../validation/v0.5.25/e3b/README.md) | `96f8ddf4` | 54 matched, 0 `unresolved` |

Between the two attempts the tools were corrected three times, each correction with a control that failed before and passes after
([tools-hm](../validation/v0.5.25/tools-hm/README.md), [tools-hn](../validation/v0.5.25/tools-hn/README.md)).

**The reads.** The comments
[7674444411](https://github.com/klucilla/refute/issues/218#issuecomment-7674444411) and
[7674450880](https://github.com/klucilla/refute/issues/218#issuecomment-7674450880) were posted as blank forms: 0 yes, 0 no and 112 with no
answer, no date, and nothing on C1-33 ([record](../validation/v0.5.25/reads/README.md)). No disagreement was stated.

**Not done:** E4, the freeze review, any commit of the pack in `src/` or `pyproject.toml`, the lock, the run, the notice and the e-mail.

## Exit criteria (charter, section 9)
| # | Criterion | Status |
|---|---|---|
| 1 | Printed numbers | **Not met.** E3b matched 54 of 54 rows with evidence; the maintainer's read has no answer, so the 54 rows are `unresolved` for want of it. |
| 2 | The author's checks | **Not met.** E1b's correspondence is complete, 0 `unresolved`; the maintainer's read of the script has no answer. |
| 3 | Locked before running | **Not met:** lock not reached. |
| 4 | Run under the lock, with a verdict | **Not run;** no verdict. |
| 5 | The author first | **Not run:** there is no result to send. |

## Caps used (OPEN-V0525, item 10; RERUN-V0525, item (c))
| Cap | Used |
|---|---|
| Agent blocks | 5 of 8 (HL, HM, HN, HO, HP), plus those of the close |
| Executions | 6: E1, E2, E3, E1b, E2b, E3b; not used: E4 and the run |
| CPU | 15.061 s of 0.5 CPU-h (1,800 s) |
| Downloads | 0 |
| Peak disk | 0.853 GB of 2 GB, the sum counted before E3b, with its allowance for outputs; E1 to E3 have no such count |
| Time box | to 2026-12-26T04:59:43Z |

## Declared limits
- **No lock, no run, no verdict for C1.** Nothing here is a statement about the paper.
- **C1-33** matched under a rule written after E3, with the layout around it known (HL-6). E3b is not an independent test of that rule. The
  maintainer's read was to be the independent one, and it has no answer.
- **No review read the last corrections:** those that followed the review of block HN, and those of the second reading sheet.
- The limits of the earlier attempts, literally:
- v0.5.22: 'closed with declared limits (lock not reached: freeze review NOT APPROVABLE with 5 blocking findings, LOCKPREP-V0522, item 2; gate REFUTED: criteria 1, 2, 3 and 5 not met, criteria 4 and 6 met; no verdict for C1 to C3; census exploratory: 362 of 715 matched Gaia DR4 vari_planetary_transit sources with a SPOC 2-minute light curve; findings tracked in docs/backlog/v0.5.22-freeze-review-findings.md)'
- v0.5.23: 'closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 7/7/6 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (C1-33 exponent sign), criteria 2 to 5 not met; revalidation 54 of 54 unchanged; no verdict for C1; findings tracked in docs/backlog/v0.5.23-lock-spec-findings.md)'
- v0.5.24: 'closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 12/10/8 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (page match across a line break, G-2), criteria 2 to 5 not met (2: lock not reached; 3 to 5: not run); revalidation 54 of 54 unchanged (check-3); no verdict for C1; findings tracked in docs/backlog/v0.5.24-lock-spec-findings.md)'
- "the author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the author's".
  This is not a blind confirmation.

## Findings and what a new attempt starts from
None is applied beyond what is named above: [the external audit's](../backlog/audit-2026-12-12-findings.md),
[block HL's](../backlog/v0.5.25-round-review-findings.md) and
[v0.5.24's](../backlog/v0.5.24-lock-spec-findings.md). A new attempt starts from the bundle in `calibration/v0.5.25/` and the records of E1b,
E2b and E3b, and cites the four attempts. The authority of OPEN-V0525, item 0, was for this phase only.

## The gate
`<TO FILL after the gate: thread, commit, verdict, findings>`
~~~~

## Draft 2: the closing comment
~~~~markdown
CLOSE-V0525 <FULL SHA of the commit that holds the final report>

v0.5.25 (Replicate C1 only, local offline, verdict first: the printed numbers of the TYC 7188-1606-1 search): the gate and the close. Each decision below has its own approval.

Disclosure (OPEN-V0525, item 0): "the author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the author's".

1. **The report.** `docs/reports/v0.5.25-report.md`, a limits report (charter, section 9: no lock, so it states no result), is approved as committed at `<SHA>` (SHA-256 `<...>`, `<...>` bytes). The report is not edited after this; any later correction goes in a separate dated file. **Approved.**
2. **The gate** (fresh, read-only; no lock and no run, so there is no package and no sealed record). One new read-only Codex conversation, thread `<...>`, on a clean clone of `<SHA of the draft report>`, with the gate-review protocol unchanged. Prompt SHA-256 `<...>`; answer SHA-256 `<...>`. **Result:** `<VERDICT>`. Findings: `<...>`. **Approved.**
3. **Lock not reached** (charter, sections 4.4 and 9; OPEN-V0525, item 5). My two reads are on record with no answer: comments 7674444411 (the printed page, 54 rows) and 7674450880 (the author's script, 58 items). 0 yes, 0 no, 112 with no answer, and nothing written on C1-33. I stated no disagreement. The rows are `unresolved` for want of the read, so criteria 1 and 2 are not met. I choose to close the phase and not to answer the reads.
   - **Not done:** E4; the freeze review; any commit of the `replicate` pack in `src/` or `pyproject.toml`; the lock; the run; a verdict for C1; the notice in issue #1, the e-mail and the reply period.
   - **Done, and kept as records for a new attempt:** E1, E2 and E3 (C1-33 `unresolved`); E1b, E2b and E3b, all passed, with 54 of 54 rows resolved by the tools; the bundle in `calibration/v0.5.25/`; the second reading sheet.
   - **Caps used:** `<N>` of 8 agent blocks; 6 executions; 15.061 s of 0.5 CPU-h; no download; 0.853 GB of 2 GB of disk, as counted before E3b.

   **Approved.**
4. **The findings.** All are tracked, none is applied beyond what the records say, and nothing is posted in #59: `docs/backlog/audit-2026-12-12-findings.md`, `docs/backlog/v0.5.25-round-review-findings.md`, `docs/backlog/v0.5.24-lock-spec-findings.md`, and the gate's in `<FILE>`. A new attempt on this target starts from them and cites v0.5.22, v0.5.23, v0.5.24 and v0.5.25 in its pre-registration. The authority of OPEN-V0525, item 0, ends with this phase. **Approved.**
5. **The close.** v0.5.25 is closed under the advance rule, case (c), with this label: 'closed with declared limits (lock not reached: the maintainer's two reads on record with no answer, so criteria 1 and 2 not met, criteria 3 to 5 not met (3: lock not reached; 4 and 5: not run); gate <VERDICT>; E1b, E2b and E3b passed, 54 of 54 rows; no verdict for C1; findings tracked in docs/backlog/<FILE>)'. No phase is open after this. **Approved.**
6. **The closing commit:** one commit and one push, with no cap changes. It contains:
   - this comment stored byte for byte as `docs/validation/v0.5.25/close-v0525-body.md`;
   - the review stored unchanged in `docs/gates/v0.5.25-review.md`, with its prompt, its record and, if it is not in English, a translation;
   - an entry `lock_not_reached` in the run log;
   - `ROADMAP.md`: no phase open; v0.5.25 moved to "Previous phase record" with the label of item 5, criteria 1 to 5 left unticked; a row in "Closed phases";
   - `docs/STATUS.md`: the v0.5.25 line updated to closed, with the label;
   - `tests/test_lane.py`, `tests/test_v0525_c1.py` and the link test, run before the commit.

   **Approved.**
~~~~
