# Process diet 4 (auto-close): the draft and its blind review, a record only

Labels: `exploratory`, `method_status: not_validated`. **Not adopted.** Stored as a record under
CLOSE-V0516 ([#218, comment 7325834853](https://github.com/klucilla/refute/issues/218#issuecomment-7325834853)),
item 5, and block CR (recorded in #218, comment 7325850879), step 5. No rule text in `CLAUDE.md` or
`ROADMAP.md` changes.

| File | What it is | Bytes | SHA-256 |
| --- | --- | --- | --- |
| [`process-diet-4-autoclose-draft.md`](process-diet-4-autoclose-draft.md) | the draft: an item 8 that would let an eligible phase close without the maintainer's end-of-phase comment when its binding gate returns `SURVIVED` | 5,118 | `5ddec1dee6b6275a1e1d151eea083794aa97e32ce71f805285f7173fc3395b55` |
| [`review-answer.md`](review-answer.md) | its blind review | 13,541 | `7b2dbf716f33032d668c1528f961a23bbaaa5f811bb487d41c1dd43ce32fddb8` |

Both were copied byte for byte from the adviser's folder (`.cache/v0516/pd4-review/`) by
`docs/validation/v0.5.12/tools/store_file.py`, after their SHA-256 and sizes were checked against
the values the maintainer gave in block CR.

- **Origin:** a proposal by the maintainer's adviser, made on 2026-12-01 at the maintainer's request
  (the draft's header quotes the request); base `main` at `c80110d5` (`CLAUDE.md`, `ROADMAP.md`).
- **The blind review:** one fresh Fable session, about 163,000 tokens, read-only on the repository
  at `c80110d5`. Its verdict: **`APPROVABLE_WITH_CHANGES`** (six blocking defects, each with
  verbatim replacement text; five non-blocking points).
- **The decision:** **not adopted** (CLOSE-V0516, item 5). The reason, as the maintainer gave it:
  the saving is small, as the review's non-blocking point N4 says ("Expect few eligible phases:
  v0.5.14 ... and v0.5.15 ... would both have been ineligible, and neither gate returned
  `SURVIVED`").
- Any later adoption would need the maintainer's decision in #218 citing a reviewed text; this
  record changes nothing.
