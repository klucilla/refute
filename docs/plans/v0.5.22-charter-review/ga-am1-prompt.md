# Block GA: one round on amendment 1 of the v0.5.22 charter

Read only. Do not edit files.

The working directory is a clone at `00790c86eafee457f18a0ea4036511577185fff6`, main's tip, pushed.
`author/` holds byte copies of some of the target's files.

## What changed since your last round

- The maintainer approved the charter at `2081d8fe` in #218, OPEN-V0522. The body is stored in
  `docs/validation/v0.5.22/open-v0522-body.md`.
- Item 3 of OPEN-V0522 lists lock-spec items to close before the lock. Items 12, 13, 14 and 16
  change charter text, so they come as one dated amendment.
- That amendment is the new file `docs/plans/v0.5.22-charter-amendment-1.md`.
- The block FD final review found the same problems. It is in
  `docs/plans/v0.5.22-charter-review/fd-final-review-answer.md`, findings 1 to 3.

## The maintainer's instructions for the amendment (verbatim, translated)

- **12, the embargo's public metadata.** Use the minimum that works.
  - During the embargo, nothing about the result is committed except ONE line, "result sealed",
    with the package's hash, on a date fixed at the lock.
  - The job's steps end the same way for any verdict.
  - The encrypted artifact is padded to a fixed, declared size.
  - Whatever can still leak through metadata becomes a DECLARED LIMIT, in writing, and no longer a
    mechanism.
- **13, the gate's evidence.** After the 14 days, the evidence is approved and published first. The
  gate then reads it in the repository, under the `.claude/commands/gate-review.md` protocol,
  unchanged.
- **14, criterion 5's wording.** Delivery to the author comes before disclosure. The neutral and
  sealed records may come before it.
- **16, the time box.**
  - The phase pauses during the 14-day reply period.
  - The count of the 7 days stops at the e-mail's date and resumes at the end of the reply period.
  - The new end date is recorded before the 7 days expire.

## Question

Is amendment 1 approvable AS A CHARTER AMENDMENT? Check four things:

1. **Fit with the instructions.** Does it implement the four instructions?
2. **Rules.** Does it break any rule of `CLAUDE.md` or `ROADMAP.md`? Check in particular:
   - item 3 of "How phases work" (the time box and its extension);
   - item 4 of Process diet 2 (the before-run and after-run log entries);
   - item 7 of Process diet 2 (the safeguards);
   - the right-of-reply period;
   - the gate-review protocol.
3. **Leaks.** Is there a route that makes a verdict, or a Gaia row, public before the reply period
   ends, other than the limits it declares?
4. **Consistency.** Is it consistent with the charter text it does not replace?

Do not reopen the maintainer's decisions. Lock detail belongs to the lock-spec: a finding that only
asks for more lock detail is not BLOCKING here.

## Answer format

- **First line:** `VERDICT: APPROVABLE` or `VERDICT: NOT APPROVABLE`.
- **Findings,** numbered. Each gives:
  - its severity (BLOCKING, SHOULD or NOTE);
  - its tag (`amendment`, `lock detail` or `fact`);
  - the file and line;
  - the smallest fix.

Keep it short.
