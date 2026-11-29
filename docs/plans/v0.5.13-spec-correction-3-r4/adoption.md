# Adoption of specification correction 3, revision 4

Recorded under the maintainer's decision AX2 (#218, block AX, recorded in comment 7250216935).
Labels: `exploratory`, `method_status: not_validated`. Battery version 5 stays not adopted for
confirmatory use.

## The adoption

- **The maintainer's comment:** https://github.com/klucilla/refute/issues/218#issuecomment-7250204519
  (2026-11-29T03:41:50Z, author `klucilla`). It is the charter's stop 4. In the comment's own words, "This approves only the adoption. The first src/ commit (stop 3) and S2's manifest (stop 5) keep their own approvals."
- **The document adopted:** `docs/plans/v0.5.13-spec-correction-3-r4.md`.
  - Commit `990de9cd4b84a19f7c6ba38249dd22ebb94b036c`.
  - SHA-256 `72fa6ab6baafd2f87f82cab0e4ef9751b0ec82184a963324a0d5350259129481`.
- **The check before anything else (AX0):** the unit `ax0-check` computed the SHA-256 of
  `git show HEAD:docs/plans/v0.5.13-spec-correction-3-r4.md` as
  `72fa6ab6baafd2f87f82cab0e4ef9751b0ec82184a963324a0d5350259129481`. The value in the
  comment is the same.

## The two blind reviews, stored

1. **Of revision 3:** `NOT_APPROVABLE`, with 4 text-only blocking items. Revision 4 applies them word
   for word: [`v0.5.13-spec-correction-3-r3-blind-review/`](../v0.5.13-spec-correction-3-r3-blind-review/README.md),
   `result/answer.md` SHA-256 `e14c0c2f2104756f225b6b853dd49e81549900f11aa74eb2bdcf8336a4a52ef1`.
2. **Round 2, on revision 4:** `APPROVABLE`, with no blocking items and 3 non-blocking items:
   [`v0.5.13-spec-correction-3-r4-blind-review/`](../v0.5.13-spec-correction-3-r4-blind-review/README.md),
   `result/answer.md` SHA-256 `8eec355ebe10c60451ff0ee17ca47f503083ece931c8664460b989422c7a6b1c`.

## What follows

- **Revision 4 is not edited.** The 3 non-blocking items of round 2 are in the dated correction
  file `correction-2026-11-29.md` in this folder.
- **The work that remains,** each step with its own approval, in the order of revision 4's header:
  1. the tests of section 8, pushed before the source;
  2. the exact `src/` diff, reviewed by Codex, for the maintainer's approval (stop 3);
  3. full CI evidence;
  4. the new measurement S2 (stop 5).
