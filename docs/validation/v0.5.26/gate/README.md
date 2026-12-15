# The gate of v0.5.26 (2026-12-15)

One pass, a new Codex conversation, `01a27889-3c09-7763-bead-b80df3700402`, never resumed, gpt-6.3-astra, effort high, sandbox read-only, on a clean clone of `02d0be52d05078cb0acabb413f5beebea61fa23b`. Phase name
given to it: `v0.5.26 (Replicate C1, complete packages only: the printed numbers of the TYC 7188-1606-1 search; lock not reached)`. The protocol is `.claude/commands/gate-review.md`,
unchanged. Tokens: 2,316,455 input (2,214,163 cached) and 15,725 output.

| File | Bytes | SHA-256 |
|---|---|---|
| [`prompt.md`](prompt.md) | 9,688 | `16780dd101368c27557399e019ea3a366fac0e8342b8cd280f161d6e960cd961` |
| [`answer.md`](answer.md), in Portuguese as the protocol asks | 21,550 | `d9d108e5d81653ac28f69645279dc2fa9a71e2684f30bf249a56d19b2255155d` |

**Verdict: `REFUTED`.**

| Criterion | Gate |
|---|---|
| 1. Printed numbers | MET: E3b, 54 rows, none `unresolved`; the maintainer's read, 54 "yes"; the private transcription's SHA-256 checked |
| 2. The author's checks | MET: E1b, 54 checks, none `unresolved`; the maintainer's read, 58 "yes" |
| 3. Locked before running | NOT MET: D1 and B1 to B4 open, no lock |
| 4. Run under the lock, with a verdict | NOT MET: not run |
| 5. The author first | NOT MET: not run |

It checked the 17 files it was given by SHA-256, the 13 records, the 12 tools and the five files carried byte for byte, the stored reviews against their originals, and the counts of the
JUnit XML. Its limits: `gh` could not run, so the CI of `02d0be52` is unverifiable to it; no test was run; the clone had no `.venv`.

| Gate | Severity | What | Where it is tracked |
|---|---|---|---|
| D1, B1, B3 | critical | the known blocking findings | [the backlog](../../../backlog/v0.5.26-freeze-review-findings.md), same names |
| B2, B4 | important | the same | the backlog |
| G-01 | important | another way to `not_run`: an after-record whose `exit_code` is absent | the backlog, as part of B3 (the gate calls it an extension, not a sixth blocker) |
| G-02 | important | the delta round in another conversation | the [errata](../errata.md) and the report's declared limits |
| G-03 | minor | the report still said "no file of the project was affected" | the report, corrected after the gate; the errata |
| G-04 | minor | the stale words of the freeze README and the bundle's README | the backlog, M1 and M2 |

None is a new blocking finding of the bundle. This folder keeps the review as it was given; the record in `docs/gates/` is part of the closing commit, after the maintainer's approval.
