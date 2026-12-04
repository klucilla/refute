VERDICT: NOT_APPROVABLE

**Q1: YES.** I independently reconstructed the three files from `9a5979c5` using the stored answer and APPLY-V0519. All three matched `975ed56b` byte for byte. The checker extracts the replacement text from the answer, applies the N7 header change to both pool amendment copies, and recomputes both charter citations. N3 adds no text. N6 appears in both change blocks immediately after the supporting condition’s failure rule, where it governs count and supporting requests. Both repository checks passed. I also verified the stored APPLY body hash and the answer and reviewed-package hashes it cites. [APPLY-V0519](/C:/Projetos/refute/docs/validation/v0.5.19/lock/sources/apply-v0519.json:11) · [Exact reconstruction checker](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/review_apply.py:54)

**Q2: NO.** Both round-12 transfer findings are fixed. I reproduced the truncated CAOM body being rejected with its bytes retained, and the TAP HTTP-error prefix surviving the timeout. For N6, the correct count window is the registered post-lock polling window, with requests starting strictly before the release cutoff. The supporting TAP query has its own capture window beginning at the cutoff. The new retry code fails to enforce count boundaries and answer finality on the paths below. [Runner transfers](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:427) · [N6 text](/C:/Projetos/refute/docs/plans/v0.5.19-pool-rule-amendment-1.md:141)

**Q3: No separate defect in the adoption texts.** The stale §5 runner reference is outside the operative change block. It does not alter the replacement rule or the charter pin. The maintainer can preserve the verified APPLY-only diff and correct the reference separately. The runner findings determine the combined verdict.

## Blocking findings

1. **Harm: allow an attempt outside the locked window.** `count_query` lines 626–641 starts its first POST unconditionally. `step_count` checks the clock only once before running all sector and filter requests. A later request can therefore start after an earlier request or retry crosses the cutoff. A retry can also pass the separate clock check just before the cutoff and then record its request at the cutoff. I reproduced both a first POST and a retry POST at the cutoff. [Count retry](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:626) · [Count driver](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:1908)

   **Old:** Check `now() >= cut` after a retry wait, then let `caom_query` read the request timestamp separately.

   **New:** Give `caom_query` a keyword-only `cutoff=None` and use one reading immediately before the POST:

   ```python
   requested = now()
   if cutoff is not None and requested >= cutoff:
       return None
   ```

   Use `utc_text(requested)` in the record. Pass `cutoff=cut` on the first attempt and every retry. If the first attempt is skipped, omit that query from the round. If a retry is skipped, return the last attempted query with its earlier attempts intact. Write a partially attempted round if any query ran. Refuse an empty round.

2. **Harm: admit an ineligible star.** `checked_counts` lines 687–698 reads only the final attempt’s count. A verified earlier `PUBLIC` positive followed by a recorded zero makes `retries_ok` false, but the positive itself disappears from both polling and eligibility. I reproduced a history with an earlier verified `PUBLIC=5`, a final zero in that same query record, then a later zero pair and positive pair. The sector was marked `eligible`. A valid live retry loop does not generate that history, but the committed-record reader accepts it. [Retry validation](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:644) · [Checked counts](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:687)

   **Old:** `n = count_of_query(q[0], sector, rights) if len(q) == 1 else None`

   **New:** Inspect the stored attempts before reading the final count. Preserve an earlier verified positive as seen, with unusable times, so the invalid retry cannot replace it.

   ```python
   if len(q) != 1:
       continue
   earlier = q[0].get("earlier_attempts")
   if isinstance(earlier, list):
       for attempt in earlier:
           if not isinstance(attempt, dict):
               continue
           n = count_of_query(attempt, sector, rights)
           if n is not None and n > 0:
               got[key] = (n, None, None)
               break
       if key in got:
           continue
   n = count_of_query(q[0], sector, rights)
   ```

3. **Harm: change a recorded outcome.** `retries_ok` lines 648–661 accepts a zero-second retry and treats an unrelated request as an earlier failure of the query being checked. I confirmed that a successful zero after a zero-second retry is returned with usable times. That zero can qualify for the bracket even though it violates the draft’s locked retry schedule. [Retry validation](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:648) · [Draft generator](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/build_protocol.py:374)

   **Old:** Require only `times[k][1] <= times[k + 1][0]` between attempts.

   **New:** Reject an earlier attempt whose `request` or `url` differs from `caom_request(sector, rights)` or `CAOM_URL`. Replace the return with:

   ```python
   cut = parse_utc(RELEASE_CUTOFF_UTC)
   wait = dt.timedelta(seconds=COUNT_WAIT_S)
   return all(start <= end and start < cut for start, end in times) and all(
       end + wait <= start
       for (_, end), (start, _) in zip(times, times[1:])
   )
   ```

   Update the draft’s description of `retries_ok` to state the same-request, cutoff and wait checks.

4. **Harm: allow a second attempt.** Calling `step_eligibility` again within the capture window repeats the supporting TAP requests even when eligibility is already committed. `Run.write` refuses the second write only after the requests have run. N6 makes a complete, verified supporting answer final. [Eligibility driver](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:1931) · [Late write guard](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:1802)

   **Old:** `run.final()` is followed immediately by `lock = run.lock()`.

   **New:** Before `lock = run.lock()`, add:

   ```python
   rel = run.rel("eligibility")
   if run.exists("eligibility") or run.committed(rel) or run.pushed(rel):
       raise StepRefused("eligibility already recorded: no supporting request is repeated")
   ```

   If the procedure allows restarting an unfinished eligibility step, retain each verified supporting answer durably before starting the next sector and reuse it on restart.

## Non-blocking findings

- **Stale §5 reference.** With separate authorization for this historical note, replace “the runner’s revision 10 (schema `refute-v0519-runner-8`) implements §3” with “the lock pins the runner revision that implements the adopted §3.” The current APPLY-only reconstruction correctly leaves §5 untouched. [Pool amendment §5](/C:/Projetos/refute/docs/plans/v0.5.19-pool-rule-amendment-1.md:199)
- **N5 lock checklist.** In draft §10, replace “**At the lock:** the captures of section 4” with “**At the lock:** the literal limits label required by pool rule amendment 1 §4, the captures of section 4”. The label is required at the lock, after adoption. [Draft §10](/C:/Projetos/refute/docs/validation/v0.5.19/lock/protocol-draft.md:295)

The review was read-only and offline. I ran the two repository checks and targeted in-memory reproductions. The full 169-test run was reported by the maintainer.

