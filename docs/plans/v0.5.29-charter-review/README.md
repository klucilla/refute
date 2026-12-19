# v0.5.29 charter: the round's final review (Amendment 1)

One read-only pass by Codex (gpt-6.3-astra, sandbox read-only, CPUs 8 to 31), in a **new conversation**, thread `01a28eeb-ddf8-7841-8f16-da25500df771` (read from the review's own events file; the consultation of step 2 used another thread, `01a28ee3-babf-7843-800e-8a0fec330b3e`, which was not resumed). Run on 2026-12-19 in a clean clone of `main` at `c6425088cb7c71b5bf4d575c796089a539d669b8` holding the three untracked drafts. The events file is not stored (it holds local paths).

| File | SHA-256 |
|---|---|
| [prompt.md](prompt.md) (18 lines: item 1 quoted, 5 lines from the charter, the item 7 checklist) | `37e9de81b893e1fb55f634c6b74ae025fd142182bcd836222cbabd0d220c2816` |
| [answer.md](answer.md) | `cdfeb15a8c17a10b361b92b26ea551e6c0e05956d15bcef73efed13421b3f60b` |
| [charter-as-reviewed.md](charter-as-reviewed.md) (the charter's bytes the reviewer read) | `ea314ba65a702959d47fd78e0d727ac4a25b1552995d448ed514ea1570e4b021` |
| [findings-as-reviewed.md](findings-as-reviewed.md) (the step 2 document's bytes the reviewer read) | `61cacd3c07dcc1930f3534b746d2bc984c50f042415223eb2d188a46e9efb82d` |

**Verdict line:** `NOT APPROVABLE (3 blocking findings)`, A1 to A3, all tagged (a). The reviewer **agrees with step 2's classification**: F1 (junction form) and F3 blocking under (b), the other 15 non-blocking; it checked the four stored test and JUnit hashes.

## Dispositions (each fixed once; the record is the diff between `charter-as-reviewed.md` and the committed charter)

| Finding | Disposition | Record |
|---|---|---|
| **A1 (a)** Eligibility after X1 needs a narrow exception after a blind review | **Not fixed: a disagreement between the reviewer and the builder, the maintainer's to decide** (Amendment 1, item 1). The builder's reading (route (a), no rule change) stands in the charter beside the reviewer's; section 3 now names A1 and states both ways forward: OPEN-V0529 records the authorization as the maintainer's decision with the disagreement named, or the phase does not open until such an exception is adopted after its blind review. | charter, section 3, last bullet |
| **A2 (a)** The failure table sends "nothing is sent" for a gate failure that comes after the notice | **Fixed.** The read of the log is done by the operator before the notice and again by the gate after the reply period; the row "the recount or the operator's read of the log before the notice fails" keeps "nothing is sent"; a new row covers a gate finding after the notice: criterion 4 unverifiable or void, criterion 5 as its own evidence shows, what was sent stays recorded, nothing is published. | charter, section 5 (the recount) and section 11 (two rows) |
| **A3 (a)** The dossier's reproduction command would still name `calibration/v0.5.27/` | **Fixed.** Change 4 of section 5 now permits the phase path of the generated reproduction command in `dossier.py`, with a test that runs the command taken from a synthetic dossier; it also permits `gen_claim.py`'s header, count of earlier attempts and authority reference (N3) and `logger.py`'s usage lines. | charter, section 5, change 4 |

## Non-blocking findings (item 6)

N1 (the wording of F3's effect) was corrected in the charter (section 3, basis (3)) and in the step 2 document, and N4 in the V1 row of section 11, because both were cheap and exact before any result; N1 to N4 are recorded in [the backlog](../../backlog/v0.5.29-charter-review-findings.md) and come back at the build round's final review.

After the review, one docstring line of the F1 test was rewrapped for ruff and the test run again on V with the same result; the stored JUnit files were set to LF line ends. The new hashes and the reason are in the step 2 document; the bytes reviewed are in `findings-as-reviewed.md`.

No second pass was run: the one mandatory pass is this one, and the fixes above are verified by the build round's final review and the freeze review (charter, section 9).
