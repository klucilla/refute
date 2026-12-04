VERDICT: NOT_APPROVABLE  
TEXTS: SOUND  
RUNNER: NOT_READY

**Q1: NO.** The adopted amendment blobs match ADOPT2-V0519, and both amendment checks passed. The runner now checks the clock after the reservation push, closes an unfinished count and excludes its sector from later polling and eligibility. The JSON scalar fix also works. Two paths still undermine the authoritative record: restoration can overwrite a ledger before acquiring its writer lock, and a later publication can carry an earlier failed outcome push to `main`. [ADOPT2-V0519](/C:/Projetos/refute/docs/validation/v0.5.19/lock/sources/adopt2-v0519.json:11)

**Q2.**

| Edge | Ruling | Reason |
|---|---|---|
| **E1** | **ACCEPTABLE** | The pushed open start is durable evidence of a used attempt with unknown outcome. If the round is never resumed, it supplies no eligibility evidence. No closing push is needed solely to relabel it. |
| **E2** | **NOT_ACCEPTABLE** | The cache can hold the mutex, but the runner must acquire it before validating or restoring the ledger. Finding 1 gives the change. |
| **E3** | **NOT_ACCEPTABLE** | Stopping for the maintainer is sound. The current stop is enforced when reopening that ledger, and a different step can still push the local commit. Finding 2 gives the change. |
| **E4** | **ACCEPTABLE** | A reservation that crosses the window boundary closes as `not sent`. I verified that neither the initial call nor replay dispatches it. |
| **E5** | **ACCEPTABLE** | ADOPT2 authorizes the attempt-record pushes. A single non-code order-proof commit is eligible for record-only CI. The count round’s own push remains its witness. Finding 2 is needed to guarantee the single-commit boundary. |

**Q3: No defect in the adopted texts.** The two findings below block lock approval. The draft’s existing checklist still applies, including the literal limits label, exposure dispositions, lock captures and full CI evidence on the exact pushed implementation commit. [Draft §10](/C:/Projetos/refute/docs/validation/v0.5.19/lock/protocol-draft.md:301) · [Charter §6.4](/C:/Projetos/refute/docs/plans/v0.5.19-charter.md:95)

## Blocking findings

1. **Harm: lose a record. Ledger restoration can overwrite an active writer’s file.** In `runner19.py` lines 2156–2174, `open_ledger` reads history and restores a missing file with `path.write_bytes(blob)` before `Journal` takes the exclusive lock. I reproduced the interleaving in memory. Two callers saw a missing local file. The first restored it, acquired the lock and pushed a new start. The delayed caller overwrote the live file with the old blob, then received the lock refusal. The active journal can subsequently append an outcome whose predecessor is missing from the working file. [Restoration order](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:2156)

   **Old:** Check the pushed record and restore the working file, then construct `Journal` to take the lock.

   **New:** “Acquire the request’s exclusive writer lock before reading, validating or restoring its working ledger. Under that same lock, compare the local history and file with the pushed blob, restore a missing file if permitted, and open the journal. Keep the lock through append and publication. A caller that cannot acquire it leaves the ledger file untouched.”

   Add a test that pauses a contender just before restoration and verifies that it cannot change a ledger held by another writer.

2. **Harm: lose a record. A subsequent publication can bypass the failed-push stop and lose the original push boundary.** `git_publish` lines 1839–1860 commits staged files and pushes `HEAD:main`, without first requiring `HEAD` to equal freshly fetched `origin/main`. A count outcome can be committed locally and fail to push. After the cutoff, `step_eligibility` can open a different ledger and publish its first reservation without inspecting that count outcome. The push then includes both commits. I reproduced the parent chain with the real publisher function and simulated Git operations. The current failed-push test retries the same ledger, which does refuse. [Publisher](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:1839) · [Eligibility entry point](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:2267) · [Failed-push test](/C:/Projetos/refute/tests/test_v0519_runner.py:1284)

   **Old:** Stage the requested paths, commit and push `HEAD:main`, then check ancestry.

   **New:** “Serialize runner publications in the checkout. Before staging, fetch `origin/main` and require `HEAD` to equal it and the index to be clean. Refuse any local-only or divergent commit before publishing another record. Verify that the new commit’s parent is that fetched tip and its changed paths are exactly the requested paths. Push that exact commit as one fast-forward update. A failed push stops subsequent runner publications while the commit remains local-only.”

   Test the transition from a committed-but-unpushed count outcome to eligibility in the same checkout. It must refuse before publishing a supporting reservation or sending a TAP request.

## Non-blocking findings

- **Make E1 explicit in the draft.** Replace “a round not committed before the eligibility step, or one interrupted after the release cutoff, is not used” with “A round without its own qualifying push witness contributes no eligibility evidence. An open start retained in the pushed attempt record counts as an unfinished, used attempt even if that round is never resumed.” [Draft generator](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/build_protocol.py:528)

Verification was read-only and offline. I ran both amendment checks and targeted in-memory reproductions. I did not rerun the full suite or send a real push.

