# Amendment 1 (reproduced blockers) of Convergent reviews: the record

A proposed rule change, not adopted. No phase is open. It follows the precedent of
[`docs/plans/convergent-reviews/`](../convergent-reviews/README.md) (ADOPT-CR). Under its own text
it binds nothing before its adoption is recorded; the blind review below ran under the current rules.

| File | What it is | SHA-256 |
|---|---|---|
| [`proposal.md`](proposal.md) | the proposal: the text copied byte for byte from the consultation of 2026-12-19 ([Fable's answer](../consult-2026-12-19/fable-answer.md), section 3), its reason, what changes and stays, the author's reading of F1 to F8, the sources (commit `4f728da2b1cc64a5a1ad6126de9851ad4e4242c2`) | `cf5a9f3aeab6002c1face51045f928daff697a399ddfbaaed5bf0ea34c478482` |
| [`blind-review-prompt.md`](blind-review-prompt.md) | the blind review's prompt, as sent | `a0245ca6117bd5d7823500acf7fc2af684921570356ae669f87c64842ebaed6f` |
| [`blind-review-answer.md`](blind-review-answer.md) | its answer, as written by Codex | `e82b1bde210c93bb79dab5b4a396a280276305b806d87a9e45ecd18a440f6223` |
| [`final-text.md`](final-text.md) | the final text: the proposal's text with the answer's six edits applied once, exactly as written | `82945b2826291ad55972dc8fd4f482bea988a900610abe6292e825581d0f4cdf` |

## The blind review

- **One pass**, 2026-12-19: Codex (the configured default model, `gpt-6.3-astra`, reasoning `high`),
  a new conversation, sandbox read-only, CPU affinity 8 to 31, thread
  `01a28e66-61fc-7133-9778-f9272280984e`.
- It ran in a clean, shallow, sparse clone of `main` at `4f728da2b1cc64a5a1ad6126de9851ad4e4242c2`
  holding three files only: `CLAUDE.md`, `ROADMAP.md` and `proposal.md`, each checked equal by
  SHA-256 to the same file on `main`. It received neither the earlier consultations nor the author's
  reasoning. Its events show only reads of those three files, and the clone was unchanged afterwards.
- **Verdict:** `ADOPT WITH THESE EDITS`, six edits. Each was applied once, exactly as written, by a
  script that takes the strings from the answer and checks that each replaced phrase occurs exactly
  once in the text; [`final-text.md`](final-text.md) lists each edit with its reason.

## What the edits change, as the author reads them

Recorded for the maintainer's decision; nothing here changes the final text.

- Edits 1 and 3 to 6 widen the categorical limb (any requirement in force, not only one the charter
  names), add procedural breaches to the consequences of a test, keep the existing release condition
  of a stopped step, restore the coverage rule's wording in the checklist, and add a tag for
  non-blocking findings.
- Edit 2 adds to (a) a second route: "a complete, checkable trace from a concrete, plausibly reachable
  state" to a wrong verdict, a wrong criterion status or a breach of a listed rule, with no executable
  reproduction. This route is close to the fourth limb of item 1 today and to the text Codex proposed
  in the consultation; under it, findings such as F1, F4 and F5 of v0.5.27 could again block by
  trace. The sentence that keeps "a scenario with no test" non-blocking now applies only to a
  scenario that does not meet that route.

## Final text v2 (2026-12-19)

The maintainer did not post ADOPT-RA1: edit 2 of the blind review reopened, without the exclusions of
route (b), the limb that stopped the earlier phases. On the maintainer's instruction,
[`final-text-v2.md`](final-text-v2.md) is the final text with two changes, each recorded there with
its reason; [`final-text.md`](final-text.md) is unchanged.

- **Change 1:** the text that edit 2 put in is replaced, word for word, by the maintainer's text. The
  trace route now applies "only where a (b) test cannot be written without real, protected or
  unexposed data", and the trace starts from the reviewed commit and from inputs the documented
  procedure accepts, with the same excluded starts as (b).
- **Change 2, formatting only:** item 7's marker is written `7\.` after a blank line, so that Markdown
  renders it as 7 and not as 2 (the diff review's note). No word changes.

v2 goes to a second blind review, as in ADOPT-CR. PR #233 is updated only after it.

## The second blind review and final text v3 (2026-12-19)

- **One pass:** Codex (the configured default model, `gpt-6.3-astra`, reasoning `high`), a new
  conversation (no earlier thread resumed), sandbox read-only, CPU affinity 8 to 31, thread
  `01a28ea3-ba8a-7530-9119-0b6dc29ff9bc`. It ran in a clean, shallow, sparse clone of `main` at
  `f667872db8dfcbd684a22ed19b6d08e610a71db6` holding only `CLAUDE.md`, `ROADMAP.md` and
  `final-text-v2.md`, each checked equal by SHA-256 to `main`; it did not receive the proposal, the
  first blind review or the consultations. Its events show only reads, and the clone was unchanged.
- [`blind-review-2-prompt.md`](blind-review-2-prompt.md): SHA-256
  `5ea08d93731e3a75393b38d8a648d846548f996d26bd5badab2b448544efb4e7`.
- [`blind-review-2-answer.md`](blind-review-2-answer.md): SHA-256
  `de1e8b69e263de02268c73086bffb1d784bcacb6b1793c49f401a0dfa4e765d8`. **Verdict:** `ADOPT WITH
  THESE EDITS`, three edits.
- [`final-text-v3.md`](final-text-v3.md): v2 with the three edits applied once, exactly as written,
  by a script that takes the strings from the answer and checks each old phrase occurs exactly once.

As the author reads them, for the maintainer's decision (nothing here changes v3): edit 1 removes
v2's condition "only where a (b) test cannot be written without real, protected or unexposed data"
("whether or not a (b) test can be written"); the trace keeps v2's required start and the exclusions
of (b). Edits 2 and 3 admit, in both routes, the post-lock edit that the lock must detect, even when
that edit is a planted link or another excluded start, and keep "No second independent fault".
