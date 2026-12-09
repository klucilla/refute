# Errata of the v0.5.22 charter review records (append-only)

These are working records: not approved, published, locked or hashed. They are corrected in place,
with one dated entry here for each correction (Process diet 2, item 5).

## 2026-12-09, block FB

- **Source commit:** `b7bfe3e4b264bebae21ae590bce878d184e3aee1`.
- **Correction:** [README.md](README.md) said that every round-1 finding "was applied to the
  charter". Block FA's final review, stored here byte for byte as
  [fa-final-review-prompt.md](fa-final-review-prompt.md) and
  [fa-final-review-answer.md](fa-final-review-answer.md), found findings 1 (for C2) and 4 still open,
  and findings 5 to 11 partly open. The README now says that each finding was addressed in the text
  and lists which ones the final review found open. The disposition table is unchanged.
- **Impact:** no verdict, lock or approval depends on these records. The charter at `b7bfe3e4` was
  never approved, and the OPEN comment drafted for it was not posted.

## 2026-12-09, block FC

- **Source commit:** `f1c6af0726de936019bbafc8155a4d1bd60b8374`.
- **Corrections to [README.md](README.md),** found by block FB's final review (stored here as
  [fb-final-review-prompt.md](fb-final-review-prompt.md) and
  [fb-final-review-answer.md](fb-final-review-answer.md)):
  1. **The question.** The README said that every block FB prompt carried the maintainer's question
     verbatim. Only round 1's did; round 2's cited it by reference.
  2. **The fixes after round 2.** The README said these were wording fixes that changed no rule,
     threshold or case list. Fix (2) changed what counts as evidence of coverage. By CLAUDE.md,
     "Process diet", it should have gone back to Codex, and it did not.

  The README now states both facts.
- **Process deviation, recorded here.** In block FB the agent ran `rm -rf` twice, directly, on
  `.cache/fa/codex-fb` and `.cache/fa/codex-fb-final`, before cloning into them, instead of using
  `scripts/cache_guard.py`. Both paths were new names in that block and did not exist, so nothing
  was deleted. From block FC on, every deletion in `.cache` goes through `scripts/cache_guard.py`
  by literal path. In block FC, one such deletion (the regenerable review clone `.cache/fa/codex-fb`,
  checked by `check_in`) stopped partway on a permission error from a read-only git object file. The
  rest of that clone is left in place and is listed as out of use in the block's report.
- **Impact:** no verdict, lock or approval depends on these records. The coverage fix is reviewed
  by Codex in block FC. The charter at `f1c6af07` was never approved, and the OPEN draft for it was
  not posted.

## 2026-12-09, block FD

- **Source commit:** `88ed9b8d8f8663fb4d54b8d59cbaab51cb942952`.
- **Cleanup completed.** Block FC's partial deletion of `.cache/fa/codex-fb` was finished.
  - The read-only attribute was cleared on that literal path's files.
  - The folder was deleted through `scripts/cache_guard.py` (`check_in`).
  - The regenerable clones `.cache/fa/codex-fc` and `.cache/fa/codex-fc-final` were deleted the same
    way.
- **Superseded decision.** Block FC's private run repository, and its estimate of Actions minutes,
  are replaced by the maintainer's block FD decision: a public repository with an encrypted package.
  The block FC rows of [README.md](README.md) are left as written: they record what was reviewed then.
- **Impact:** no verdict, lock or approval depends on these records. Nothing was posted.
