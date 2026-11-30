# Process diet 3: implementation records (block CD)

Process work outside any phase, under the maintainer's adoption ADOPT-PD3
([#218, comment 7293536206](https://github.com/klucilla/refute/issues/218#issuecomment-7293536206))
and block CD ([#218, comment 7293568992](https://github.com/klucilla/refute/issues/218#issuecomment-7293568992)).
These are the records and tools of the deterministic checks the adoption names (item 3); they are
not rule text.

- [`adoption-comment-7293536206.md`](adoption-comment-7293536206.md): the adoption comment's body
  as the API returned it, checked by [`verify_adopt.py`](verify_adopt.py) (exactly one ADOPT-PD3
  comment, by klucilla, never edited, first line `ADOPT-PD3 905a8393…`).
- [`pd3_resolved.py`](pd3_resolved.py): the adopted texts, read from the final text's blob at
  `905a839347ebb66b2c4c2487a7ab2b818bf925a4` and the stored adoption comment (both SHA-256
  checked), with the resolutions P1 to P15 applied, each step citing its point.
- [`commit1_apply.py`](commit1_apply.py): applied them to `CLAUDE.md` and `ROADMAP.md` (commit 1,
  `4c9f8a650d3bb7cf8dffbd95d8007acfdf80ef23`).
- [`commit1_check.py`](commit1_check.py) and its report [`commit1-check.json`](commit1-check.json):
  adoption item 3 (a), run on commit 1 against its parent: every text at its stated place, no other
  line changed, the "## Two lanes" lines verbatim, and round 2's fidelity normalization; all pass.
