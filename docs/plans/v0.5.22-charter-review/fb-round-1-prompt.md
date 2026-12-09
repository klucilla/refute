# Codex review, block FB, round 1 of at most 3: the v0.5.22 charter

You are the second agent of the Refute project (read-only sandbox). The working directory is a clone
of `main` at `b6ed66a5c28e12d1155bdf30ebcbb402925c1cc2`, plus three uncommitted files and a folder:

- `docs/plans/v0.5.22-charter.md`: the charter draft, restructured in this block (at most 150 lines).
- `docs/plans/v0.5.22-lock-spec.md`: a new file, the detail that the lock stop will freeze.
- `docs/plans/v0.5.22-charter-sources.md`: the sources record, with cross-references updated.
- `author/`: byte copies of some files of the target repository at its pinned commit.

Context: block FA's draft (commit `b7bfe3e4`) was found NOT APPROVABLE by a final review, stored in
`docs/plans/v0.5.22-charter-review/fa-final-review-answer.md`. Read it. The project rules are in
`CLAUDE.md` and `ROADMAP.md` (Process diet 2 and 3; "Exploratory and confirmatory work").

## The maintainer's question (verbatim)

"Is this charter approvable AS A CHARTER (question, scope, caps, criteria, stops, reviews)? The lock
detail lives in v0.5.22-lock-spec.md and is frozen at the lock stop with its own budget of at most 5
rounds; findings that only ask for more lock detail go to the lock-spec as items, and are not
blocking for the charter."

## Decisions already taken by the maintainer (check their implementation only; do not reopen them)

- Only C1, C2 and C3 get paper verdicts. C4 (seed sensitivity of s6 and s7) and C5 (decidability of
  the comparison) are exploratory diagnostics: logged before they run, reported beside the verdicts,
  with no verdict and changing none.
- C5's outputs: the 0.6 and 1.3 km/s cases; the critical light share of D; the fraction of a fixed
  grid of D's light share on which the comparison changes side, never stated as a probability; the
  inputs ranked by finite difference; and the structural limit (the test can exclude, never
  demonstrate). C5 runs only if `check1/` exists at the lock.
- The defaults of the charter's section 9, choices (i) to (vi), each approved separately at opening.
- The caps: 5 agent blocks; at most 5 Codex rounds per lock with no amendment; a 7-day time box; no
  cap on dry runs (CLAUDE.md forbids metering CI).
- The three stops: opening; lock, with the creation of `klucilla/refute-replications` and the first
  run of third-party code as separate approvals in the same stop, with a named deterministic check
  between them; close.

## What to check

1. Is the charter approvable as a charter? Check the question, scope, caps, criteria (each assessed
   on its own, with what is recorded and what may still run when it fails), stops, reviews and out of
   scope against `CLAUDE.md` and `ROADMAP.md`. Check that it is at most 150 lines.
2. Does the charter, with the lock-spec, address each of the five BLOCKING findings of block FA's
   final review, at least as design that the lock stop can freeze? Say, per finding, "closed",
   "closed in design, detail open in the lock-spec" or "open".
3. A premise to verify: the maintainer's direction names "another job" for Refute's comparator. The
   lock-spec, section 7, proposes separate containers in one job instead, because the comparator
   needs the author's raw outputs (with Gaia columns), and moving them between jobs would need a
   workflow artifact, which anyone signed in can download in a public repository. Is that premise
   right? Is there a way to use two jobs without a public artifact of raw outputs (and without any
   secret, since the repository has none)? Answer with facts you can cite.
4. Any contradiction between the charter and the lock-spec, or with the vocabulary rules (paper
   verdicts only; never "confirmed", "discovery", "bound" or "not bound" about the stars).

## Answer format

- First line: `VERDICT: APPROVABLE` or `VERDICT: NOT APPROVABLE` (for the charter as a charter).
- Then findings, numbered, each with: severity (BLOCKING / SHOULD / NOTE), **tag** (`charter` or
  `lock detail`), file and line, the problem, and the smallest fix.
- A finding tagged `lock detail` is never BLOCKING for the charter.
- Then the per-finding status of block FA's five BLOCKING findings (item 2), and the answer to item 3.
Keep it short. Do not edit files.
