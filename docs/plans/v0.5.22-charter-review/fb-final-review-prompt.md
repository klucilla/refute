# Codex final review of block FB (#218)

You are the second agent of the Refute project (read-only sandbox). The working directory is a clean
clone of `main` at `f1c6af0726de936019bbafc8155a4d1bd60b8374`, plus `author/`, which holds byte copies
of some files of the target repository at its pinned commit.

Review the block's two commits: `git diff b7bfe3e4..f1c6af07`.
- `b6ed66a5`: stores block FA's final review byte for byte, corrects the review README in place, and
  adds an errata entry.
- `f1c6af07`: restructures `docs/plans/v0.5.22-charter.md` (a charter of at most 150 lines) and adds
  `docs/plans/v0.5.22-lock-spec.md` (the detail that the lock stop freezes). It updates the sources
  file and stores two Codex rounds, which ended with round 2 `APPROVABLE`. The three SHOULD findings
  of round 2 were applied after that round.

Rules are in `CLAUDE.md` and `ROADMAP.md`.

**The maintainer's decisions.** Check their implementation only; do not reopen them:
- Only C1 to C3 get paper verdicts. C4 and C5 are exploratory diagnostics.
- The charter / lock-spec split.
- The caps (5 blocks; 5 Codex rounds per lock; 7 days; no dry-run cap).
- The three stops.
- The section 9 defaults.

**Check:**
1. **The charter as a charter** (question, scope, caps, criteria, stops, reviews). Is it within 150
   lines, consistent with `CLAUDE.md` and `ROADMAP.md`, and does it state for each criterion what is
   recorded and what may still run?
2. **Round 2's three SHOULD findings,** applied after the round
   (`docs/plans/v0.5.22-charter-review/fb-round-2-answer.md`): are they applied correctly, and did the
   fixes introduce a new problem?
3. **The records.**
   - Are the stored review files identical to what the README says?
   - Is the README's account of block FA's round-1 status and of block FB's rounds accurate?
   - Is the errata entry correct?
4. **Vocabulary.** Only paper verdicts. Never "confirmed", "discovery", "bound" or "not bound" about
   the stars.
5. **Anything in the lock-spec that contradicts the charter.** Lock detail that is only open is not a
   finding: it is frozen at the lock stop.

**Answer format:**
- The first line is `VERDICT: APPROVABLE` or `VERDICT: NOT APPROVABLE`, for the charter as a charter.
- Then numbered findings, each with severity (BLOCKING / SHOULD / NOTE), a tag (`charter`,
  `lock detail` or `records`), file and line, and the smallest fix.

Keep it short. Do not edit files.
