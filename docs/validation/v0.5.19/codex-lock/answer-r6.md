VERDICT: NOT_APPROVABLE

**Q1: NO.**

- **(a) Implementation gap remains.** The runner now verifies commit order and the push witnesses for a usable zero-to-positive bracket. But a genuine positive response with an invalid local timestamp is discarded before it can invalidate a later zero. The runner can then accept a subsequent positive as the first. Preserve the verified response as prior evidence and leave the sector unresolved when its timing is ambiguous. [runner19.py](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:387)
- **(b) Monotonic visibility is still a separate evidence gap.** With the implementation fixed, the bracket dates an observed transition under ELIG’s anonymous-API definition. To establish that it was the **first** public appearance under §2, obtain MAST confirmation for this view or dated API history that rules out an earlier appearance and withdrawal. Section 10 identifies the issue. Declaring the assumption documents it. [Pool rule §2](/C:/Projetos/refute/docs/plans/v0.5.17-pool-rule.md:33) · [Protocol §10](/C:/Projetos/refute/docs/validation/v0.5.19/lock/protocol-draft.md:203)

## Blocking findings

1. **Harm: admit an ineligible star.** `checked_counts` drops a response whose request time is after its completion time, even if the locked request, HTTP status, body and digest establish a positive count. If the companion fails, a sequence of that positive, a later `0/0`, and then `5/5` can pass. **Fix:** separate response verification from timestamp validation. A verified positive with unusable timing cannot qualify the sector and must prevent a later zero from establishing eligibility. [runner19.py](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:387) · [runner19.py](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:461)

2. **Harm: lose a record.** `caom_count_of` now runs outside the transfer exception handler. A JSON body such as `{"status":"COMPLETE","data":1}` raises `TypeError`, aborting the round before any of its query records are written. A truncated HTTP read can also carry bytes in `IncompleteRead.partial`, which the transfer handling drops. **Fix:** make the parser return `None` unless the body contains exactly the expected count row, and retain the bytes and digest from incomplete reads while marking the response unusable. Write the round with those failed queries included. [runner19.py](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:316) · [runner19.py](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:350) · [runner19.py](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:1575)

3. **Harm: lose a record.** A pushed start with an unavailable or late witness correctly makes no scorer call, but the terminal reason exists only in the command output. If the API recovers before `results`, the saved journal still contains only its header. It cannot distinguish exhausted witness retries from an interruption for another reason. **Fix:** append and push an enumerated unscored closure on that branch, distinguishing an unavailable witness from a late one, and carry the reason into `results`. Keep the start single-use. [runner19.py](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:1848) · [runner19.py](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:1906)

4. **Harm: lose a record.** The first sizing cap stop now records its CPU. However, a second `panel` command issued before `results` runs sizing again from the walk’s CPU total. The existing panel step is checked only when the runner tries to write, after the new CPU has been spent and discarded. **Fix:** refuse an existing or already-pushed panel step before sizing. Bind the result to the panel stop that supplied its terminal reason and CPU charge. [runner19.py](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:1757) · [runner19.py](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:1924)

## Non-blocking findings

- The backlog item for checking the cutoff before each POST can remain there. A count completed or witnessed after cutoff cannot qualify a sector.

## Answers to Q2–Q4

- **Q2.** **1** is fixed for a failed companion, with the invalid-timestamp path still open. **2** is resolved for verified observations and their commit and push order. **3** is partly resolved by retaining readable HTTP error bodies and non-UTF-8 bytes, with the parser and partial-read paths still open. **4** is resolved for the pushed and local-only start cases reviewed. **5** prevents scoring without a timely witness, but its unscored reason needs a durable record. **6** is resolved by pinning the extractor. **7** records the initial cap stop but still permits repeat sizing before finalization.
- **Q3.** Yes. Moving the count parser outside the exception boundary can abort a whole round, and the new unscored and sizing-stop branches leave the record-loss paths above.
- **Q4.** Section 10 captures the remaining external visibility question and the exposure dispositions. Require evidence before treating the bracket as a first appearance under §2. Add the implementation fixes above as lock prerequisites. The settled sectors, cutoffs and CPU policy need no new decision.

Static review at `b1c9058d07a758691f4c48e40c2406066574439f`. L1 and L2 remain verbatim, all 26 displayed hashes match, and the diff leaves the frozen harness, pinned files and `src/` unchanged. I did not rerun the 101 tests, access the network or modify files.

