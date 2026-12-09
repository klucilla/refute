# Final review of block FC (a fresh conversation)

You are reviewing the draft charter of the v0.5.22 phase of the Refute project. Read only. Do not
edit files.

The working directory is a clone at `88ed9b8d8f8663fb4d54b8d59cbaab51cb942952` (main's tip, pushed).
`author/` holds byte copies of some of the target's files, for checking quotations.

## Files

- `docs/plans/v0.5.22-charter.md`: the charter, 150 lines at most (CLAUDE.md, Process diet 2,
  item 1).
- `docs/plans/v0.5.22-lock-spec.md`: the detail frozen at the lock.
- `docs/plans/v0.5.22-charter-sources.md`: the external facts, with their URLs and dates.
- `docs/plans/v0.5.22-charter-review/`: earlier reviews and the README.
  - `fb-final-review-answer.md` is the previous final review.
  - `fc-r1-*` and `fc-r2-*` are this block's two rounds.
- The rules that bind it: `CLAUDE.md` and `ROADMAP.md`.

## The maintainer's question (verbatim)

"Is this charter approvable AS A CHARTER (question, scope, caps, criteria, stops, reviews)? The lock
detail lives in v0.5.22-lock-spec.md and is frozen at the lock stop with its own budget of at most 5
rounds; findings that only ask for more lock detail go to the lock-spec as items, and are not
blocking for the charter."

## The maintainer's decisions

Check their implementation; do not reopen them.

**(a) Delivery.**
- Issue #1 gets only a neutral notice, the same for any result.
- The result goes by unencrypted e-mail, sent by the maintainer.
- The sealed package stays outside the public repository, with only its SHA-256 committed. Nothing of
  it becomes public before the reply period ends.
- The reply period is 14 days if any verdict is not `REPRODUCED`, and 7 days if all are.
- No encryption key.

**(b) Execution.**
- One job, with separate containers for the author's code and for Refute's comparator.
- Raw outputs never leave the runner.
- The logs print no data line, with a check that fails the job if one would appear.

**(vi) The run repository.**
- It is private during the embargo. The agent creates it at stop (b2), and the maintainer makes it
  public after the reply period, with a separate approval.
- This changes DECISIONS-2026-12-08, item 2, on this point only.
- The lock-spec records an estimate of the Actions minutes.

**Earlier decisions:**
- only C1 to C3 get verdicts;
- C4 and C5 are exploratory diagnostics;
- the caps;
- the stops;
- the choices of charter section 9.

## What to check

1. Is there any rule of CLAUDE.md or ROADMAP.md the charter breaks? In particular:
   - the vocabulary;
   - the right-of-reply period;
   - the non-negotiable rules;
   - the stops of Process diet 2, item 2;
   - the exit criteria, each assessed on its own, with what is recorded and what may still run.
2. Does any route publish the result, or any Gaia row, before the reply period ends?
3. Do the charter and the lock-spec contradict each other?
4. Are the findings of block FB's final review, and of block FC's rounds, closed?

## Answer format

- **First line:** `VERDICT: APPROVABLE` or `VERDICT: NOT APPROVABLE`, for the charter as a charter.
- **Findings:** numbered. Each one gives:
  - its severity: BLOCKING, SHOULD or NOTE;
  - its tag: `charter`, `lock detail` or `records`;
  - the file and line;
  - the smallest fix.

  A `lock detail` finding is never BLOCKING for the charter. Keep it short.
