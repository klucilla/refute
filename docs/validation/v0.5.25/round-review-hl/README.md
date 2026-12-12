# Round review of block HL (#218, 2026-12-12)

The round's one Codex review (CLAUDE.md, Working mode (v0.3), item 2) of the four commits from
`94e130f7f937b67693e51f4064dd12eddc8c63b6` to `76e239b31fbb4ef3a2cc6a47fe0d16062d9392e8`, in a new read-only conversation:
effective model `gpt-6.3-astra`, effort high (the session's `turn_context`; thread `01a26929-6215-70a3-bd8c-925382117f89`).
Question: [`prompt.md`](prompt.md). Answer, unchanged: [`codex-answer.md`](codex-answer.md). One pass; the corrections below were
checked by the agent, not by Codex.

All eight findings hold. None changes a recorded outcome: E1, E2 and E3 stay as they came out, and C1-33 stays `unresolved`.

| ID | Codex | Finding | What was done |
|---|---|---|---|
| HL-1 | blocking | C1-08, C1-22 and C1-29 use `exact` where step 2 of charter section 4.3 asks for the author's comparison, which allows 1e-12 | backlog; stated in `e1/README.md` and in the reading sheet |
| HL-2 | blocking | the audit takes a tuple for a list, and a check replaced by another with the same expected value for an expression to correct | backlog; stated in `e1/README.md` |
| HL-3 | blocking | a minus sign tight after a comma, before an excerpt that starts at its number, is not seen | backlog; stated in `e3/README.md` |
| HL-4 | blocking | an exponent that goes on in another line is not covered by the reading-order check | backlog; stated in `e3/README.md` |
| HL-5 | blocking | the before-entries lack E2's eleven inputs, the disk bound's derivation and the admission; some CPU time is not measured | a note in the run log (`dev-read-4`), with what cannot be recovered; `record.py` in the backlog |
| HL-6 | blocking for a second attempt | the second attempt proposed for E3 was underspecified | corrected in `e3/README.md`; the rule itself in the backlog |
| HL-7 | non-blocking | the reading sheet overstated equivalence (C1-20; C1-14, C1-22 and C1-34; the source lines of `s1` to `s9`) | corrected in the sheet |
| HL-8 | blocking | the three result records did not carry the limits labels and the disclosure | added to the three READMEs |

HL-1 to HL-3 were reproduced by the agent on synthetic operands. HL-4 was read in the code, not reproduced: only the ordinary
split, which C-07 accepts, was run. The tools are not changed here: a changed tool only matters through a second
attempt, which is the maintainer's to approve ([backlog](../../../backlog/v0.5.25-round-review-findings.md)).
