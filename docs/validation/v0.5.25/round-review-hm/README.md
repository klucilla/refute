# End-of-round review of block HM (2026-12-12)

One pass, read-only, of `b9881e5d9a87f036a439b740fd6166ae4c8224e0`: Codex (`gpt-6.3-astra`, effort high, sandbox read-only, thread
`01a26a49-f652-7f20-b9e2-78025b03db86`). The [prompt](prompt.md) and the [answer](codex-answer.md) are stored as given, except for
the end of the file.

By reading, it expects E1b to resolve the 54 rows with no manifest change, E2b to pass, and E3b to keep the 53 rows matched before. That is an
expectation, not a result.

| # | Finding | Codex | Done |
|---|---|---|---|
| 1 | `record.py`: a failure while the inputs are read leaves no entry in the log | blocking | fixed: both entries are written, with what was read and `interrupted`; an input that is not in the commit is told apart from a failure of git |
| 2 | `record.py`: the disk parts leave out the fixed inputs, the sum is not compared with the bound, and the folder's overrun leaves out the temporary files | blocking | fixed: the three are recorded (`fixed_inputs`, `within_bound`, the whole folder). The recorder does not stop on them: it only measures |
| 3 | `record.py`: a failure while the outputs or the CPU time are measured leaves no after-entry; the CPU time is read before the last measurement; no control shows that the job object comes first | blocking | fixed, with a control for each; no later execution starts after an `interrupted` one |
| 4 | `audit_b/audit_checks.py`: for C1-49 the table names the wrong branch of the author's comparison (`True` passes the author's test for a number) | blocking | fixed: the numeric comparison is shown, with the reason why it is an equality for two truth values. No outcome changes |
| 5 | the recorder takes any pushed commit and any approval number; the paths in the log are the short ones | non-blocking | the real arguments are in the log; that the clone is at the approved commit is the operator's check, stated in `record.py` and in the bundle's README |
| 6 | the descriptions say that every control failed before, and the evidence has no failure messages | non-blocking | corrected in the tests and in [tools-hm](../tools-hm/README.md); `controls.csv` has the first line of each failure |

The corrections were not read by a second review: this block has one pass.
