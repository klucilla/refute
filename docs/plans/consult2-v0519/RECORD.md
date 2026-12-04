# CONSULT2-V0519: stored record (#218, #224)

The maintainer's adviser ran CONSULT2-V0519 as one fresh, read-only Fable session
(`claude-fable-5-2`, about 237,000 tokens) on a clean checkout of
`8e445e2ae21109ef0a1f232ddc76b2a5e334c9f4`. PROBE-V0519
([#218, comment 7423083447](https://github.com/klucilla/refute/issues/218#issuecomment-7423083447),
by klucilla, 2026-12-04T20:17:11Z, unedited; stored in
`docs/validation/v0.5.19/lock/sources/probe-v0519.json`) records it and names the two files below by
SHA-256 and size. Block DP copied them byte for byte from the adviser's hand-off folder
(`.cache/consult2/`) after checking both values, then deleted that folder.

| File | Bytes | SHA-256 |
| --- | --- | --- |
| [`prompt.md`](prompt.md) | 8,058 | `b1f734d2cb1af96e00be35e0bcc83ee085f0a270bf41d03c5ab55a0b585f0194` |
| [`answer.md`](answer.md) | 16,130 | `7b66f0caa8a3511b3d96588b6734de87b588a87b72ed1e766808d7a7eeb4d605` |

The answer is advice only: exploratory, not a verdict, not a rerun. Its verdict line is
`Verdict: CONTINUE_OTHER`. It is written in Brazilian Portuguese, as its prompt asked; it is kept as
written. Both files are stored records: they are never edited, reformatted or re-encoded. A
correction is a new file.

PROBE-V0519 item 1 withdraws the per-TIC catch-all with a raw 4-byte search that the prompt
reviewed; item 2 authorizes the exploratory probe that the answer's last section proposes, and
item 3 fixes its decision rule ([`docs/validation/v0.5.19/probe/`](../../validation/v0.5.19/probe/README.md)).
