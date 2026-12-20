# v0.5.29: the notice and the e-mail to the author (stop (c)), and the reply period

- **Approvals and records:** NOTICE-V0529, #218 comment 7877372468 (klucilla, created 2026-12-20T00:20:24Z, not edited): [body](../notice-v0529-body.md), SHA-256 `9c98f01b4dbbadefec38665a61fbfa48da67b57d1869876adaeacb59d6a4245e`.
  SENT-V0529, #218 comment 7877431124 (klucilla, created 2026-12-20T00:24:43Z, updated 2026-12-20T00:29:05Z): [body](../sent-v0529-body.md), SHA-256 `33cb266188c92c7878e72f065bdb1c46279b1149002da37a0bcd438292753b47`. **created_at and
  updated_at differ** because the comment was first posted with the two sending times left blank ("2026-12-HH, HH:MM") and then edited by the maintainer to fill them; the
  edited version is final (its last line says so). The first version was read at 00:24:43Z and not recorded as final.
- **State "e-mail sent": 2026-12-20T00:22:22Z** (2026-12-19, 21:22:22 UTC-03:00), by the maintainer from their own account, Gmail message id `1a290d403dfb100f`, to the corresponding
  address printed in the preprint; body: the e-mail draft without its three header lines, draft SHA-256 `f2a4c04fcfdb492e5c0b669c5821c930f13cbf65ff9654d90e93c9537de85761` (the draft stays private until the release); attached: the
  sealed dossier, `refute-v0.5.29-tyc7188-c1-dossier.zip`, SHA-256 `7864b55616c1bef21303d158995f6ada3242510e9180aafaa4a6a4923659956b`. No bounce or delivery failure reported.
- **State "notice sent": 2026-12-20T00:24:07Z**, https://github.com/ipaulsmith/tyc7188-gaia-dr4-search/issues/1#issuecomment-7877422935 (comment 7877422935, by klucilla). Its
  text is that of the approved draft `issue1-notice.md` (SHA-256 `620dadec7c2c8b64a7e6f9b1d0137ed48726b04fa357b098651c3bfa0f0e1ea7`) without the final line break, which GitHub does not store; the stored body's SHA-256 is
  `7e8f5b611a542a9b3fba3cdc0be73b0bbefd52a578897742bddbf000c4957796`, and the draft equals the stored body plus one LF.
- **Reply deadline: 2027-01-19T00:22:22Z**, 30 days from the e-mail's sending (NOTICE-V0529, item 4); extended once, by up to 14 days, if the author asks with a reason within the period.
  "Period ended" and "reply received" will be recorded as their own states, each with its date. No reply does not mean agreement.
- **Next:** the `reply` annex of the dossier (`docs/right-of-reply.md`, item 5), its `ANNEX.json` SHA-256 pushed at once; then the phase waits for the author's reply or the end of
  the period; then the gate and (d). Nothing is published before both.
- **The `reply` annex** (`docs/right-of-reply.md`, item 5): added to the sealed dossier with `refute.core.seal.add_annex`; it holds `reply.json` (SHA-256 `5f7fe2b2bff6fe28034460b9cee5e6ab9ed53cf4001d61d80e0eb6581d00f722`): the claim id, X, both states with their dates, the Gmail message id, both drafts' SHA-256 and the attachment's, the stored notice's SHA-256, the deadline and the approvals. The core and the `v1` annex verify unchanged. **`ANNEX.json` SHA-256 = `bb1220566aeea597bf586dd60965c6243e544146e04fc83bf138f5031e0b8d3f`**, pushed at once in this commit's message.
