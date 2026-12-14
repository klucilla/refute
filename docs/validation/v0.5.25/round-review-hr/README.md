# The round's final review: blocks HQ and HR (2026-12-14)

One pass (CLAUDE.md, Working mode (v0.3), item 2): a new Codex conversation, `01a273ea-d291-7a31-83fc-ed2e92eebdd9`, gpt-6.3-astra, effort high, sandbox read-only, on a clean clone of
`ff9be9e5aeccb24fd9f9a8502225661a997ea247`. Range: `d26292e2ebe452aa9a0d8dac0dd10276a23d71f3..ff9be9e5aeccb24fd9f9a8502225661a997ea247`.
[Request](prompt.md), SHA-256 `8c6dd63890715a0a0d055f82961984bc0d98c9630ae7cf9c7522ab265c29d4ac`; [answer](answer.md), SHA-256 `3582b5406daed6a30f79bfa635e197bc8db1c1535a33861d98c44e21065bc8b8`.

**Result:** 10 documentary findings, one of them blocking for the close (R1), and 2 findings of code, not blocking. By the block's instructions the documents were corrected and the code was not touched.

| # | Finding | Severity | What was done |
|---|---|---|---|
| R1 | the report did not say that the comparison rule was fixed after the files were read, nor that C1-49's `0.17` is not compared | blocking | both added to the report |
| R2 | the report left out the three comparisons changed before E1b | not blocking | added |
| R3 | "no recorded outcome changed" was too broad: the assessment of criteria 1 and 2 changed with the final reads | not blocking | corrected; the edited comments and the change of `src/` are now in the list of deviations |
| R4 | the errata called 21 YAML files "claim files" and named one refusal of F10 only | not blocking | a new errata entry, with one precision: some keys that are not strings were refused before too |
| R5 | the table of caps was incomplete | not blocking | completed. The longest execution is 2.435 s, as the review says, or 3.107 s with the recorder |
| R6 | the CI result had no source | not blocking | attributed to the agent, with the run |
| R7 | the record of the freeze review gave the wrong source for one original digest, and did not say that the reasons in the CSV are cut | not blocking | corrected |
| R8 | the description of the reproduction said more than the cases do | not blocking | corrected: the logs and the after-records are written by the cases, and `refute seal` does not run |
| R9 | the proposal for the next charter described today's rule wrongly | not blocking | the table now separates the interruption, the incomplete output and the ambiguous start, and says which digest is public |
| R10 | "none is applied" was too broad for the earlier lists | not blocking | corrected, with a link to the disposition table |
| R11 | two spellings of one key, one of them through YAML's merge, hide a change from the claim hash | code, high priority | [the backlog](../../../backlog/v0.5.25-freeze-review-findings.md) |
| R12 | with `src/` absent or not a folder, a change in the files at the root is not reported | code | the backlog |

**The two changes of `src/` beyond PACK-V0525** (F10 and F11, `claim.py` and `codehash.py`): "Safe to keep both changes on `main`, subject to the maintainer's explicit decision". The review compared the
21 YAML files and the 10 locks with and without them, on Windows with Python 3.12.15 and 3.13.16: the claim hashes and the results of the verification are the same. The 10 locks give `TAMPERED` for code alone in both
cases, as they did before: their claims were locked with earlier versions of the code. It did not check the CI, GitHub or Linux.

**No review has read the corrections made after this one,** except the gate, which reads the corrected report.
