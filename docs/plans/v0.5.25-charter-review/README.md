# v0.5.25 charter: doubts consulted in block HK (#218, 2026-12-12)

Rule of this block: a real doubt gets one new Codex conversation and one Fable 5.2 subagent, with the same
question and the same material; the agent decides with both answers and records the decision. At most 2
doubts. **One doubt was consulted.** There was no round of review of the charter.

## Doubt 1: what fixes the comparison rule of the interpreted rows

- **Question and material:** [`d1-prompt.md`](d1-prompt.md), read by both in a clean clone at
  `4646980a7a5f8e415f366faa25e930ce042ba4c3`. Fable got the same text after a short preamble: read-only, no
  code, no network, no posting, read only that clone, and state the model.
- **The doubt in one line:** in C1-39, C1-46, C1-48, C1-08, C1-23 and C1-49 the comparison is partly Refute's
  reading, fixed after the author's files had been read; what rule removes that choice and keeps the 54 rows?

| | Codex | Fable |
|---|---|---|
| Answer (unchanged) | [`d1-codex-answer.md`](d1-codex-answer.md) | [`d1-fable-answer.md`](d1-fable-answer.md) |
| Effective model | `gpt-6.3-astra`, effort high | `claude-fable-5-2` |
| Source of the model | the session's `turn_context` (CLI 0.177.1, thread `01a2687f-e7c9-7cf0-8d96-98077ff2efed`, sandbox read-only) | the model field of the subagent's transcript |
| Recommends | the author's own check as the predicate, for all 54 rows, with an audit of its correspondence to the printed text | one precedence: the printed token where it admits a single reading; else the author's check; else `unresolved` |

**Both agree:** no predicate rule undoes the exposure, so the authority must be approved anew with the
disclosure; a uniform typographic rule of Refute's is still Refute's choice; C1-08 returns to the author's
count of 253, with C1-06's 252 as a recorded dependency; C1-23 keeps its rounding only if it is equivalent to
the author's check; C1-49 is range-only and the printed `0.17` is declared untested; C1-39, C1-46 and C1-48
stay open until the author's `check` definition is read; all 54 IDs stay expected, and an unjustified row is
`unresolved`.

**They differ** on rows whose printed token admits one reading (`99.6%`, `135`). Codex lets the author's check
decide there too, and asks for adjudication before the lock if its tolerance permits a disagreement with the
printed statement. Fable keeps the printed token.

## Decision (the agent's, for the maintainer's approval with the charter)

**The precedence, as charter section 4.3.** Reasons:
1. The question of C1 is whether the **printed numbers** agree with the files. Codex's version would narrow it
   to whether the author's checks pass, which a loose tolerance could satisfy while a printed digit is wrong.
2. It leaves no choice to Refute: the printed token or the author's script decides each row, and both predate
   Refute's reading.
3. Codex's concern is kept: an author's check looser than a token-forced predicate is recorded as a difference,
   read by the maintainer (4.4) before the lock.

**Limits, stated plainly.** The precedence was itself fixed on 2026-12-12, after the files had been read in
block GA; the charter's section 3 says so. No predicate was evaluated for this decision. Whether C1-39, C1-46
and C1-48 resolve is not known: it depends on the author's `check` definition, which E2 reads statically. If one
row stays `unresolved`, the lock stays stopped (charter, section 9, criteria 1 and 2).

Not treated as a doubt: whether this charter needs review rounds. The maintainer decided it (block HK), and
CLAUDE.md's Process diet makes the number of Codex rounds a budget, not a duty to review a charter in rounds.
