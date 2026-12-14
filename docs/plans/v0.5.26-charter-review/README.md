# The review of the v0.5.26 charter's draft

The round's one review (CLAUDE.md, Working mode (v0.3), item 2), under Convergent reviews, item 1, on the whole draft. **`NOT APPROVABLE`, 8 blocking findings, 10 that do not
block.** All eight hold, as the agent checked in the rules and the code cited, and each was corrected once. **No second pass read the corrections,** by the maintainer's instruction of one pass.

- **Conversation:** new and read-only, thread `01a27465-773e-77f3-a7a2-4ecdc6b2efd5`, one turn. Model `gpt-6.3-astra`, effort `high`, sandbox `read-only`, Codex CLI `0.177.4`, read
  from its own session record. Processors 8 to 31, BelowNormal. Tokens: 2,652,542 input (2,488,321 cached), 9,840 output.
- **What it read:** a clean clone at `c685c6fe943d4b23e6851bfdc7c82867bbd571c4`, with the draft added as `docs/plans/v0.5.26-charter.md`, not committed: 132 lines, SHA-256
  `a52cf8acfa7dac87422ba73f52ed6ac59cb1d0007cde76e1b56e556d21e850fa`.
- **The corrected charter:** [`v0.5.26-charter.md`](../v0.5.26-charter.md), 150 lines, SHA-256 `7b14b4eec1816819d2c9bdc0f221ae8f464f3d96e8741eae8d4886acfc2fb5f0`.

| File | What | SHA-256 |
|---|---|---|
| [prompt.md](prompt.md) | the question, as sent | `b2dbf6d1231c6728a06db14ac5acaf2008cbd3e35734858e16589ded2f7a77d8` |
| [answer.md](answer.md) | the answer, unedited | `314e7621cb63193f5001f632798ccbe3e0cbc97f2d4799fd6b475251a599b4d1` |
| [fixes.diff](fixes.diff) | everything that changed from the reviewed draft to the corrected charter | `1a9553c453623bccc927304be9b50403055aad7b2c031f99bfb9b9552abd0a12` |

## The blocking findings (lines of the corrected charter)
| ID | Finding | Correction | Lines |
|---|---|---|---|
| B1 | one rule for the admission and for the state after an attempt: it stops the first run, or lets G2 back in | two rules: before an attempt, a whole log and fresh places; after it, positive evidence for a non-start | 54 to 57 |
| B2 | the table did not say what happens to criterion 3 when the lock check fails | three rows: the lock is wrong, it cannot be established, or it is right and something after it fails | 121 to 123 |
| B3 | a finished run whose output is lost later became an "incomplete" one and lost its seal | what the run left when it ended settles complete or incomplete; a later loss is a failure of the seal, criterion 4 unverifiable | 59 to 62, 128 |
| B4 | with an unknown use of CPU or disk, the recount came before the stop | the seal, due at once, then the stop, before the recount | 127 |
| B5 | the recount did not reconcile the whole dossier, so a wrong `verdict.json` could be sealed | a section on the recount: every file of the core, and all the records against each other | 68 to 70; its test, 73 |
| B6 | an incomplete run had a way to publish `INCONCLUSIVE` with no seal and a `REFUTED` gate | that way is deleted: the private record has it, and the limits report states no result | 126, 134 |
| B7 | criterion 5: only one message sent, no address, an incomplete annex, a seal that fails later | three rows | 129 to 131 |
| B8 | `refute reply-draft` asks for an arXiv number, which this preprint does not have | the agent writes the draft in private, with every item that the procedure asks for; nothing changes in `src/` | 146 to 147 |

**Added by the agent** while correcting the table: the row for the end of the time box, the blocks or a cap (132).

The findings that do not block, N1 to N10, are in [the backlog](../../backlog/v0.5.26-charter-review-findings.md).
