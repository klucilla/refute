# The v0.5.27 gate (2026-12-18)

One pass, under `ROADMAP.md` ("How phases work", the gate) and `.claude/commands/gate-review.md` (SHA-256 `6d8f2188216d7c62e96a03748c81a6e093e8219c735addde3e46eef91b82f498`, unchanged):
a new Codex conversation, `01a28927-0d43-73c0-89c4-637a35054fd1` (read from its events file), never resumed, gpt-6.3-astra, sandbox read-only, on a clean clone of
`70c45e902a3804cffd15535502f28ece799a3f5f`. Tokens: 1,684,659 input (1,593,982 cached) and 16,469 output. The protocol asks for the report in Brazilian Portuguese; it is stored as given.

| File | Bytes | SHA-256 |
|---|---|---|
| [`prompt.md`](prompt.md) | 8,513 | `b16bf060266473a20149ba3d5bf98c9276d6507ccc904f7e0af99cc3fa78c22e` |
| [`answer.md`](answer.md) | 27,432 | `508ea21c7a7fc3691cf0eaed5bd48b3eff32ddfb633f818f55689761dfdca0c1` |

**Verdict: `REFUTED`.** 2 criteria met, 3 not met, 0 unverifiable.

| # | Criterion | Gate |
|---|---|---|
| 1 | Printed numbers | MET (E3b 54 of 54; 15 of 15 file hashes, the private transcription and 112 of 112 answers checked) |
| 2 | The author's checks | MET (E1b, 54 ids, none unresolved) |
| 3 | Locked before running | NOT MET (8 blocking findings open; no lock) |
| 4 | Run under the lock, with a verdict | NOT MET (not run) |
| 5 | The author first | NOT MET (not run) |

It confirms that F1 to F8 stay open at `70c45e90` and that nothing after `V` changed the implementation. Its own findings, all documentary, and what was done:

| # | Finding | Done |
|---|---|---|
| G-01 (important) | the commit and push of `37338d4f` went on after the memory guard had stopped the required link test; the later rerun does not restore the order | kept as recorded in the errata; the report's declared limits name it; commits now go on only on the JUnit counts |
| G-02 (minor) | the report said the run log holds one note; it holds two | corrected in the report |
| G-03 (minor) | the report's list of corrections lacked the untested push and the round review's corrections | completed |
| G-04 (minor) | the backlog's F7 lacked B5's failure on `ROW_ERRORS` | added |
| G-05 (minor) | the bundle's README at `V` still shows B1, B3, B5 and B9 as resolved | the report states that table is the assessment before the freeze; the bytes of `V` are kept |

The record goes to `docs/gates/v0.5.27-review.md` in the closing commit, after the maintainer's approval.
