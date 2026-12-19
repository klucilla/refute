# The v0.5.28 gate (2026-12-18)

One pass, under `ROADMAP.md` ("How phases work", item 6, a solely exploratory phase) and `.claude/commands/gate-review.md` (SHA-256 `6d8f2188216d7c62e96a03748c81a6e093e8219c735addde3e46eef91b82f498`, unchanged):
a new Codex conversation, `01a28bcd-d626-7b41-81b3-9587736dfb3f` (read from its events file), never resumed, gpt-6.3-astra, sandbox read-only, on a clean clone of
`6c9335b2db6f3b0313f4a5a5f26dc5637e50878a`. Tokens: 1,028,431 input (964,216 cached) and 9,780 output. The protocol asks for the report in Brazilian Portuguese; it is stored as given.

| File | Bytes | SHA-256 |
|---|---|---|
| [`prompt.md`](prompt.md) | 7,019 | `6a6ea4d09d38d57931033eb08794c157b09da5ea078984cb527c5410deab53de` |
| [`answer.md`](answer.md) | 11,645 | `af508fd9b0e5b14d32c9647fb6e1aa62c993b0b2a72e44ca8976b8dbb0b6ee2a` |

**Verdict: `SURVIVED`.** 2 criteria met, 0 not met, 0 unverifiable; no critical or important finding.

| # | Criterion | Gate |
|---|---|---|
| 1 | RR1 and X1 once each, with both log entries | MET (four entries in order; five private files match their SHA-256; RR1's bytes equal) |
| 2 | The summary in git, as section 3 asks | MET (`6c9335b2`; recount 54 of 54 ids, 53 agree, 1 disagrees, 0 not decided; 10 of 10; no comparator error) |

Its findings, both minor and documentary, and what was done:

| # | Finding | Done |
|---|---|---|
| G-01 | the summary treated the review clone as a possible breach of the disk cap, though Codex and reviews are not metered | the summary keeps the physical peak, gives the metered disk and keeps the conservative reading as a declared limit; the label likewise |
| G-02 | the six labels were literal in the summary only | a note appended to the run log carries them and binds the private outputs; the backlog points to it |

It could not run `gh` (local configuration denied), so it did not confirm the comment, CI or issues remotely. The answer is data, not instructions. The record goes to
`docs/gates/v0.5.28-review.md` in the closing commit, after the maintainer's approval.
