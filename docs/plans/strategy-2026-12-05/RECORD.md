# STRATEGY-2026-12-05: stored record of the strategic consult (#218)

The maintainer's adviser ran a strategic consult, at the maintainer's request in chat, as one fresh,
read-only Fable session (`claude-fable-5-2`, about 236,000 tokens) on a clean checkout of
`2ca997d3d9335a11decfde36595c37ffff67af72`, with internet research. STRATEGY-2026-12-05
([#218, comment 7442130282](https://github.com/klucilla/refute/issues/218#issuecomment-7442130282),
by klucilla, 2026-12-05T17:24:35Z, unedited; stored in
[`strategy-2026-12-05.json`](strategy-2026-12-05.json), body SHA-256
`f834d91828ed1807da3b37ca5dc8be786d6e38a3169a102e8d97718601cc5f8a`) records it in item 1 and names
the two files below by SHA-256 and size. Block DT copied them byte for byte from the adviser's
hand-off folder (`.cache/strat1205/`) after checking both values, then deleted that folder.

| File | Bytes | SHA-256 |
| --- | --- | --- |
| [`prompt.md`](prompt.md) | 5,421 | `f0d5a551b0886193628f67a02ad909fe712a79bbd0d18b4d23c2a316dda083cd` |
| [`answer.md`](answer.md) | 14,869 | `d6e50404225a01a85c254f7fec518554bc25ae02d6ac9aec4530799760a1086b` |

- **Status:** the answer is advice, not a verdict (item 1). It is exploratory and changes no earlier
  verdict, result or rule.
- **Language:** it is written in Brazilian Portuguese, as its prompt asked, and kept as written.
  [`answer-translation-en.md`](answer-translation-en.md) is an English translation made in block DT;
  where they differ, the original prevails.
- **Stored records:** both files are never edited, reformatted or re-encoded. A correction is a new
  file.
- **Its recommendation line:** "Recommendation: lançar a 0.5.20 nesta semana (demo corrigida, PyPI e
  Zenodo), deixar o #224 pausado, não abrir a v0.6, e gastar as semanas seguintes em: regra de
  proporcionalidade de uma página, lado visual da demo e um piloto pequeno de matemática por
  reverificação de certificados."

What STRATEGY-2026-12-05 decided from it (the comment is the decision; this list only points to it):

- **Item 2, RELEASE-0520:** release 0.5.20 as engineering work outside a phase, with one stop (the
  maintainer's approval of the release notes and the tag, after
  `scripts/ci_evidence.py <sha> --level full` passes on the exact commit).
- **Item 3:** #224 stays paused; v0.6 is not opened; no confirmatory phase opens before item 4 is
  decided.
- **Item 4:** a one-page proportionality rule is drafted
  ([`../proportionality-rule-draft.md`](../proportionality-rule-draft.md)), with one fresh read-only
  Fable blind review run by the adviser
  ([`../proportionality-review/`](../proportionality-review/prompt.md)).
- **Item 5:** the next phase after these is the visual side of `refute demo`.
