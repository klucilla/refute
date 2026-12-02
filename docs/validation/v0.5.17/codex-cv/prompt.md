You are a read-only checker for the Refute repository (working directory: a clean detached checkout of commit `cab9402da567a07c784919ea0e4002b1be34f172`). Write nothing. This is ONE round, a check only, not a review of the design.

**The maintainer's decision to check against** (CLOSE-V0517, item 4, on GitHub issue klucilla/refute#218, verbatim):

> 4. Rule disposition: neither rule is adopted now (charter §7.2 requires an APPROVABLE review of the exact texts). The pool rule gets a dated revision 3 that fixes A1 with Codex's text ("Fix the seed derivation"; the seed is the SHA-256 of the lock commit's lowercase hex ID, recorded after the lock commit and before any TIC is ordered) and updates its header (B1); the gate specification's robustness sentence is aligned with the report (B3, "potentially sensitive to a redraw of the derivation; not measured"). Both texts go, as they then stand, to the rule freeze review of the confirmatory phase, before its lock; adoption happens only there. A separate dated correction file records B2 to B7. The freeze review's thread ID was not exposed by the adviser's tool, and is recorded as unavailable (B4).

**"Codex's text"** is the first item of `docs/validation/v0.5.17/codex-cu/answer.md` (your earlier review). The findings A1, B1 and B3 are in `docs/gates/v0.5.17-review-translation-en.md`, §3.

**Check, from git only** (`git diff ba524b60 cab9402d -- docs/plans/v0.5.17-pool-rule.md docs/plans/v0.5.17-gates-spec.md`, and the files at `cab9402d`):

1. Does revision 3 of `docs/plans/v0.5.17-pool-rule.md` apply item 4 for the pool rule (A1 with Codex's text; the header updated for B1) and **nothing else**? Is §5 now executable as written (no instruction that a lock commit must contain a value derived from its own ID)? Is the seed definition unambiguous and consistent with item 4's wording?
2. Does the change to `docs/plans/v0.5.17-gates-spec.md` apply B3 with the maintainer's words and nothing else beyond a header note naming the correction?
3. Does any text in the two files now claim adoption, approval or a review of revision 3 that did not happen?
4. Is the new errata entry (last section of `docs/validation/v0.5.17/errata.md`) accurate about what changed?

Answer in English, short. First line exactly one of `CHECKED` (item 4 applied, nothing else) or `FIX_REQUIRED`. Then at most six bullets, each with file and line, and for each needed fix the exact replacement text. Do not reopen decisions the maintainer took; do not propose design changes.
