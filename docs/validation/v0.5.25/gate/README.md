# The gate of v0.5.25 (2026-12-14)

One pass, a new Codex conversation, `01a273f4-426b-74f3-8361-814410c0ad7b`, never resumed, gpt-6.3-astra, effort high, sandbox read-only, on a clean clone of `012563ac08230a1568a8b547e094e3258306ac7d`. Phase name given to it:
`v0.5.25 (Replicate C1 only, local offline, verdict first: the printed numbers of the TYC 7188-1606-1 search; lock not reached)`. The protocol is `.claude/commands/gate-review.md`, unchanged.

| File | Bytes | SHA-256 |
|---|---|---|
| [`prompt.md`](prompt.md) | 10,344 | `05d3102dc04f3e1ffa566799775e98ec9035a5ceac6bd2159a4fd7a4cdb2b790` |
| [`answer.md`](answer.md), in Portuguese as the protocol asks | 15,091 | `0f3f74d5ec6d7f4b7a714cd36463d668bb6ccaa7390f29aa6db45335c04ab9c6` |

**Verdict: `REFUTED`.**

| Criterion | Gate |
|---|---|
| 1. Printed numbers | MET: the gate compared the 54 rows of E3b with the private transcription itself, 54 of 54 |
| 2. The author's checks | MET: 54 rows, 58 of 58 items of the maintainer's read |
| 3. Locked before running | NOT MET: G1 to G3 open, no lock |
| 4. Run under the lock, with a verdict | NOT MET: not run |
| 5. The author first | NOT MET: not run |

It found all the SHA-256 values it was given to be right, and says that the limits report "representa adequadamente essa situação". Its limits: no network, so neither GitHub nor the CI was checked by it, and no test
was run.

| Gate | Severity | What | Where it is tracked |
|---|---|---|---|
| G1, G2, G3 | critical | the delta round's G1 to G3 | [the backlog](../../../backlog/v0.5.25-freeze-review-findings.md), same names |
| G4 | important | `src/` changed beyond PACK-V0525 (F10, F11), not approved | the maintainer's decision at the close; declared in [the report](../../../reports/v0.5.25-report.md) |
| G5, G6 | important | R11 and R12 of the round's final review | the backlog |
| G7 | minor | Delta N1: a log line whose `kind` is a list or an object | the backlog |
| G8 | minor | the bundle's README leaves out two dispositions and speaks of a lock | the backlog (Delta N2) and the [errata](../errata.md) |

None is new. This folder keeps the review as it was given; the record in `docs/gates/` is part of the closing commit, after the maintainer's approval.
