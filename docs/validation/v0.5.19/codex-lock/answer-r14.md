VERDICT: NOT_APPROVABLE

**Q1: NO.** Round-13 findings 1–3 are fixed. I replayed the cutoff, earlier-positive and retry-wait cases offline. Finding 4 is partial. A finished capture is reused after an ordinary restart in the same checkout, but an interrupted capture resets its attempt history, an out-of-window cached answer can qualify, and the guard misses eligibility recorded only in the pushed history.

**Q2: NOT_ACCEPTABLE.** N6 caps attempts for the request, including attempts made before a restart. Persist each completed attempt before waiting or issuing the next request. Also persist its start before sending it. After a crash, a start without a recorded outcome cannot establish that the request failed, so it cannot authorize a retry. I reproduced **12 TAP requests across a restart** against the six-attempt limit. [N6](/C:/Projetos/refute/docs/plans/v0.5.19-pool-rule-amendment-1.md:141) · [Capture loop](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:305)

**Q3: No separate defect in the amendment texts.** Both exact-text checks passed. The remaining blockers are in the runner’s handling of interrupted and restored state. [Authoritative amendment](/C:/Projetos/refute/docs/plans/v0.5.19-pool-rule-amendment-1.md:109) · [Charter amendment](/C:/Projetos/refute/docs/plans/v0.5.19-charter-amendment-1.md:13)

## Blocking findings

1. **Harm: allow a second attempt. An interrupted TAP capture gets a fresh retry budget.** `capture` lines 315–339 accumulates attempts in memory. `step_eligibility` lines 1996–2004 writes the file only after the entire capture returns. A crash during a retry discards the previous attempts. A crash after a verified response but before the file is saved can also cause that response to be requested again. [Capture loop](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:315) · [Cache write](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:1996)

   **Old:** Start with `rec = {"url": url, "attempts": []}` and save the capture after `release_capture` returns.

   **New:** “Before sending a supporting request, durably reserve its numbered attempt in an exclusive journal. Persist the complete outcome, including raw bytes, status and timestamps, before waiting, proceeding to another sector or returning. On restart, reuse a verified answer. After a recorded failure, resume at the next attempt number with the remaining budget, original capture window and required wait. If an attempt was started and its outcome is missing, leave the sector unresolved without sending another request.” Apply the same wording in the draft in place of the claim that saving a finished capture prevents repetition.

2. **Harm: admit an ineligible star. Cached captures are accepted outside their registered window.** `step_eligibility` lines 1996–2005 selects the file by sector alone. `release_of_record` lines 497–515 checks that the retrieval time parses, but never compares it with the window. I passed a correctly hashed Sector 110 capture from the day **before** the cutoff through the real verifier and eligibility function. The sector was marked `eligible`. [Cache reuse](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:1996) · [Capture verifier](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:497)

   **Old:** `release_of_record(dates[str(s)], s)` accepts a parseable `retrieved_utc`.

   **New:** Bind the stored journal to the lock SHA, sector, exact TAP URL and capture window. Pass the expected binding to `release_of_record`. Require the accepted HTTP 200 attempt to satisfy `moment <= started <= completed <= window_end` and `started < window_end`. Require its completion and digest to match the returned answer, and verify the attempt count, waits and absence of any request after a verified answer. A stale, malformed or mismatched record leaves the sector unresolved. Do not overwrite it or use it to start a fresh budget.

3. **Harm: allow a second attempt. Pushed-only history is ignored.** `Run` does have `pushed`, defined at line 1792 and already used for panel and measurement guards. `ever_committed` at line 1665 searches the current `HEAD` history. A checkout behind `origin/main` can therefore repeat supporting requests after eligibility was pushed, or repeat a count round already pushed there. [Local history check](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:1665) · [Pushed history lookup](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:1792) · [Step guards](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:1919)

   **Old:** Both step guards use `run.exists("eligibility") or run.committed(run.rel("eligibility"))`. The missing-next-count guard uses only `run.committed(...)`.

   **New:** In both step guards, set `rel = run.rel("eligibility")` and use `run.exists("eligibility") or run.committed(rel) or run.pushed(rel)`. In `count_steps`, set `rel = run.rel(count_step(k))` and use `run.committed(rel) or run.pushed(rel)`. Test the case where the file and local commit are absent but `pushed(rel)` is present. No request should be sent.

4. **Harm: lose a record. Count rounds have the same interruption gap.** `step_count` lines 1953–1959 saves the round only after all requests complete. I reproduced an interruption after the first verified `PUBLIC` positive, followed by a restart that sent the same request again as part of `count-001`. If the replacement response is zero, the first verified positive can disappear from the eligibility decision. [Count round write](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:1953)

   **Old:** Collect the requests in `queries`, then persist them together with `run.write(...)`.

   **New:** “Reserve and persist each count attempt under the lock SHA, count step, sector and rights filter using the same start/outcome procedure as supporting requests. On restart, reuse verified answers and count recorded failures against the original retry limit. An unfinished attempt cannot authorize another request or a new round that skips it. Preserve any verified positive already recorded.” Keep the final `count-NNN` commit as the round’s push witness.

## Non-blocking findings

- **Cutoff test fixtures.** `rnd` currently gives the `PUBLIC` and unfiltered requests the same start and end when `start=CUT_1`. Use sequential timestamps so the fixture models N1. Replace the two calls using `(s, t)` with `query(sector, "PUBLIC", pub, s, middle)` and `query(sector, None, anyn, middle, t)`, where `middle` is halfway between `s` and `t`. [Test helper](/C:/Projetos/refute/tests/test_v0519_runner.py:258)
- **Expiry reason.** In `step_results`, replace “the release cutoff’s captures were not made in their window” with “eligibility and frame were not both recorded before the release-cutoff window closed.” A capture may have finished before expiry even though the step was never written. The terminal outcome is unchanged. [Runner](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:2309)

Verification was read-only and offline. I ran the two package checks and targeted in-memory reproductions. I did not rerun the full suite.

