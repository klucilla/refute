# Codex review, block FC, round 1 of at most 2 (same conversation as block FB)

The working directory is a new clone at `f1c6af0726de936019bbafc8155a4d1bd60b8374` (main's tip, with
the charter you found APPROVABLE in round 2, plus three SHOULD fixes). Uncommitted changes from block
FC are in:
- `docs/plans/v0.5.22-charter.md`
- `docs/plans/v0.5.22-lock-spec.md`
- `docs/plans/v0.5.22-charter-sources.md`
- `docs/plans/v0.5.22-charter-review/`

`author/` holds byte copies of some of the target's files.

Block FB's final review (a fresh conversation, NOT APPROVABLE) is stored in
`docs/plans/v0.5.22-charter-review/fb-final-review-answer.md`. Read it.

## The maintainer's question (verbatim, as in block FB)

"Is this charter approvable AS A CHARTER (question, scope, caps, criteria, stops, reviews)? The lock
detail lives in v0.5.22-lock-spec.md and is frozen at the lock stop with its own budget of at most 5
rounds; findings that only ask for more lock detail go to the lock-spec as items, and are not
blocking for the charter."

## The maintainer's new decisions in block FC

Check their implementation only; do not reopen them.

**(a) Delivery.**
- Issue #1 gets only a neutral notice, the same for any result: "The result is ready; which e-mail
  would you like it sent to?"
- The result goes by e-mail, unencrypted. The maintainer sends it from the maintainer's mailbox; the
  agent prepares the text and the attachment.
- The sealed package stays out of the public repository, on the maintainer's PC and Drive. Only its
  SHA-256 is committed, and none of it becomes public before the reply period ends.
- The reply period is 14 days if any verdict is not `REPRODUCED`, and 7 days if all are.
- No encryption key.

**(b) Execution.**
- One job, with separate containers for the author's code and for Refute's comparator.
- Raw outputs, which hold Gaia columns, never leave the runner.
- The logs print no data line: only counts, hashes and status words. A check fails the job if a data
  line appears.

**(vi) The run repository.**
- `klucilla/refute-replications` is created private at stop (b2), with no encryption. The maintainer
  makes it public after the reply period, with a separate approval.
- This changes DECISIONS-2026-12-08, item 2, on this point only. It is approved separately at opening.
- Actions minutes count against the free quota. The lock-spec records an estimate.

**The earlier decisions stand:**
- only C1 to C3 get verdicts;
- C4 and C5 are exploratory diagnostics;
- the caps;
- the three stops;
- the section 9 defaults.

## What changed, against block FB's final review

- **Finding 1 (BLOCKING):** charter, choice (ii), criterion 5, stop (c) and section 10; lock-spec,
  section 8, item 7.
- **Finding 2:** criteria 1 and 4 now record the reason, and say what may still run.
- **Finding 3:** lock-spec section 6, "integrity coverage", with the precedence and the zero-coverage
  row aligned.
- **Finding 4:** lock-spec section 7, "Failures of the author's side never stop the trusted steps".
- **Finding 5:** the review README and `errata.md` are corrected.
- **Decisions (b) and (vi):**
  - charter section 3 ("Where it runs") and stop (b2)'s check, which now also asserts the repository
    is private and a failing log check;
  - lock-spec section 7: one job, the log check, the minutes estimate, and sources for the private
    runner, billing and artifacts;
  - lock-spec section 8: a private artifact, with no encryption.

## Answer format

- First line: `VERDICT: APPROVABLE` or `VERDICT: NOT APPROVABLE` (for the charter as a charter).
- Numbered findings, each with:
  - severity (BLOCKING / SHOULD / NOTE);
  - a tag: `charter`, `lock detail` or `records`;
  - file and line;
  - the smallest fix.

  A `lock detail` finding is never BLOCKING for the charter.
- Then the status of block FB's final-review findings 1 to 5.

Keep it short. Do not edit files.
