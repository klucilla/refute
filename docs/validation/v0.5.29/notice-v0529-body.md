**NOTICE-V0529: v0.5.29, stop (c), the notice in the target's issue #1 and the e-mail to the author, each on its own approval.**

1. **Where it stands** (neutral fields only; the embargo holds). Record: [run-record](https://github.com/klucilla/refute/blob/4f73c8b96abddaa02bdf6b163653abfe9244945a/docs/validation/v0.5.29/run-record/README.md).
   - C1 ran once under K = `1973ad01d9b269bc25a76b19a7746ecf0e943843` and D = `e35abba2bae923aa1a1f9e062105fdb14afe3c0b40c51fd0dad6b36a91020998`: complete.
   - The core was sealed at once: X = `257bb2e4850d0e2b4e5ccf8fbf86f8b79f58d29ed50340d60114ae35e4cf6fb6`. S = `e1d167ab39e2e430245c0be7535a5ac046bc2094`, made and pushed by the maintainer (SEAL-S-V0529); the delay is a declared deviation in the [errata](https://github.com/klucilla/refute/blob/4f73c8b96abddaa02bdf6b163653abfe9244945a/docs/validation/v0.5.29/errata.md).
   - V1 ran once: complete and equal to the sealed core byte for byte; C1's and V1's command and environment are equal.
   - The annex: A = `353e5618de78d2d2ba2abb5f5cb9aacd4fc667739cd33fec1df9b67d590bb432`, pushed at once in `01f6b4f60c80872901e5487c7c3607991feecd4a`.
   - The read-only recount passed, with no problem; the operator's read of the log found E4, C1 and V1 each once, in order, under K and D, with their approvals. `refute check-dossier` finds the core and the annex intact.
   - Nothing has been sent or published.

2. **(a) The notice in the target's issue #1** (https://github.com/ipaulsmith/tyc7188-gaia-dr4-search/issues/1), posted by the maintainer, with the text of `.cache/v0529/notice/issue1-notice.md`, SHA-256 `620dadec7c2c8b64a7e6f9b1d0137ed48726b04fa357b098651c3bfa0f0e1ea7`, which holds no result: the seal and annex hashes, the e-mail being sent, the reply period, the declared limit and X-01 literally. The invitation to show the masses of C1-45 without rounding is not in this notice: it goes only in the e-mail, which stays private. **Approved.**

3. **(b) The e-mail to the author,** sent by the maintainer from their own account to the corresponding address printed in the preprint, with the text of `.cache/v0529/notice/email.md`, SHA-256 `f2a4c04fcfdb492e5c0b669c5821c930f13cbf65ff9654d90e93c9537de85761` (kept private until the release), and the sealed dossier attached, `refute-v0.5.29-tyc7188-c1-dossier.zip`, SHA-256 `7864b55616c1bef21303d158995f6ada3242510e9180aafaa4a6a4923659956b`. It holds every item of `docs/right-of-reply.md`, item 4, the declared limit and X-01 literally, the reply period and the invitation. **Approved.**

4. **After the sending.**
   - The maintainer records here the date and time of each sending, and any bounce or delivery failure.
   - The agent then records the states "notice sent" and "e-mail sent" with their dates, and adds the `reply` annex to the dossier: the sending date, X, the deadline and both drafts' SHA-256 (`docs/right-of-reply.md`, item 5). It pushes that annex's `ANNEX.json` SHA-256 at once.
   - The reply period is 30 days from the recorded sending of the e-mail, extended once by up to 14 days if the author asks with a reason in time. "Period ended" and "reply received" are recorded as their own states, each with its date.
   - Then the gate, and then (d). Nothing is published before both.
   - The time box (charter, section 10) ends 7 days after OPEN-V0529, at 2026-12-26T16:06:20Z.