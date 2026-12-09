# Final review of block FD (a fresh conversation)

You are reviewing the draft charter of the v0.5.22 phase of the Refute project. Read only. Do not
edit files.

The working directory is a clone at `2ce80b72ad788dce42f21c74a0ce3e3e7ea97c78`, main's tip, pushed.
`author/` holds byte copies of some of the target's files, for checking quotations.

## Files

- `docs/plans/v0.5.22-charter.md`: the charter. It may have at most 150 lines (CLAUDE.md, Process
  diet 2, item 1).
- `docs/plans/v0.5.22-lock-spec.md`: the detail frozen at the lock.
- `docs/plans/v0.5.22-charter-sources.md`: external facts, with their URLs and dates.
- `docs/plans/v0.5.22-charter-review/`: the earlier reviews and the README.
  - `fc-final-review-answer.md` is the previous final review.
  - `fd-r1-*` is this block's single round.
- The rules that bind the charter: `CLAUDE.md` and `ROADMAP.md`.

## The maintainer's question (verbatim)

"Is this charter approvable AS A CHARTER (question, scope, caps, criteria, stops, reviews)? The lock
detail lives in v0.5.22-lock-spec.md and is frozen at the lock stop with its own budget of at most 5
rounds; findings that only ask for more lock detail go to the lock-spec as items, and are not
blocking for the charter."

## The maintainer's decisions

Check their implementation; do not reopen them.

- **(vi) The run repository** `klucilla/refute-replications` is public.
  - It uses standard GitHub-hosted runners only, at zero cost.
  - The agent creates it at stop (b2), under that stop's approval.
  - The sealed package leaves the runner encrypted to the maintainer's OpenPGP public key. The
    maintainer generates that key at the lock stop with the GnuPG of Git for Windows. Only the public
    key enters the lock-spec, and the private key never leaves the maintainer's PC.
  - Artifact retention is short.
- **(vii) One job,** with separate containers.
  - The log and the job summary show no verdict and no data line, and a failing check enforces this.
  - A job that runs to the end succeeds, whatever the verdicts.
- **(ii) Delivery.**
  - A neutral notice goes in issue #1, the same for any result.
  - The e-mail is unencrypted and sent by the maintainer.
  - The notice and the e-mail are approved separately.
- **(iii) Reply period.** There is one reply period of 14 days, for any result.
- **(viii) The embargo.** It runs until the reply period ends.
  - The public run log and the commits carry only hashes, seal times and "result sealed".
  - The report, the gate record and the verdicts are committed after the reply period.
  - The gate runs locally on the sealed package, checked by its hash.
- **Earlier decisions:** only C1 to C3 get verdicts; C4 and C5 are exploratory diagnostics; the caps;
  the stops.

## What to check

1. **Rules.** Does the charter break any rule of `CLAUDE.md` or `ROADMAP.md`? Check in particular:
   - the vocabulary;
   - the right-of-reply period;
   - the non-negotiable rules;
   - the stops of Process diet 2, item 2;
   - the exit criteria, each assessed on its own, with what is recorded and what may still run.
2. **Leaks.** Does any route make a verdict, or a Gaia row, public before the reply period ends?
3. **Consistency.** Do the charter and the lock-spec contradict each other?
4. **Earlier findings.** Are the findings of block FC's final review and of block FD's round closed?

## Answer format

- **First line:** `VERDICT: APPROVABLE` or `VERDICT: NOT APPROVABLE`, for the charter as a charter.
- **Findings,** numbered. Each gives:
  - its severity (BLOCKING, SHOULD or NOTE);
  - its tag (`charter`, `lock detail`, `records` or `fact`);
  - the file and line;
  - the smallest fix.

  Use the tag `fact` only for a factual error, meaning a statement that a source contradicts. A `lock
  detail` finding is never BLOCKING.

Keep it short.
