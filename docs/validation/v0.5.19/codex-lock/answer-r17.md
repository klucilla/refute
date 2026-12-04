VERDICT: NOT_APPROVABLE
TEXTS: SOUND
RUNNER: NOT_READY

**Q1: NO.** The writer lock now precedes ledger inspection and restoration. The serial publication path also refuses a checkout left ahead by a failed push. The E1 wording is correct. Two failure paths remain: constructor cleanup can release another writer’s lock, and `git_publish` has no mutex covering the shared index and `HEAD`. [Runner](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:1862) · [Draft E1 wording](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/build_protocol.py:540)

**Q2: YES.** The publisher can include another caller’s staged path, and two callers can both publish the same nominally write-once step. Both amendment checks passed, and the adopted files are unchanged. The blockers below concern the runner. The lock still needs the registered inputs and full CI evidence on the exact implementation commit under charter §6.4. [Charter §6.4](/C:/Projetos/refute/docs/plans/v0.5.19-charter.md:95) · [Draft §10](/C:/Projetos/refute/docs/validation/v0.5.19/lock/protocol-draft.md:301)

## Blocking findings

1. **Harm: lose a record. A header refusal can release another writer’s lock.** On a header mismatch, `Journal(..., held=True)` calls `self.close()` before raising. `open_ledger` then releases the same lock again. I reproduced a contender acquiring it between those two releases and the first caller removing the contender’s lock. A third caller could then inspect or restore the ledger while the contender is using it. [Constructor cleanup](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:1178) · [Caller cleanup](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:2223)

   **Old:** On constructor failure, always call `self.close()`. The caller also releases the lock on failure.

   **New:** On constructor failure, call `self.close()` only when `held` is false. With `held=True`, the caller owns cleanup until construction succeeds. After success, `Journal.close()` owns the release. Add a regression where a contender acquires the lock at the first release and retains it after the failed opener exits.

2. **Harm: allow a request before its reservation is pushed.** `git_publish` checks `HEAD` and the index, then performs separate Git operations without a checkout-wide publication lock. Another caller can commit the staged reservation between `git add` and the staged-path check. The empty-index branch then reads `git log` from the now-advanced local `HEAD`. I reproduced that branch returning an unpushed reservation as a success. The attempt caller can then send the request. [Publisher preflight and no-op branch](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:1862)

   **Old:** When `staged` is empty, return the last commit touching `paths` in the current `HEAD`.

   **New:** “Hold one exclusive checkout-wide publication lock from before the fetch through final verification. In the no-change branch, verify the requested file contents against the fetched tip and resolve the last touching commit from that explicit tip. Refuse if `HEAD` moved or the requested contents are absent from the tip.” Keep the lock until that branch returns or the push is verified.

3. **Harm: publish a record outside the authorized step.** The publisher compares the commit’s changed paths with the **entire staged index**, without checking that those paths belong to this call. I reproduced a publication for `reservation.jsonl` pushing `unrelated.json` staged after the initial clean-index check. The commit passed both the parent and path checks. [Staged path collection](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:1878) · [Commit verification](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:1889)

   **Old:** Compare `changed != staged` after committing, with no check against `paths`.

   **New:** Before committing, require `staged <= set(paths)` and refuse any extra path. Keep the post-commit check that `changed == staged` and the parent is the fetched tip. The subset check allows requested paths whose bytes are already committed. Test a path appearing in the index after the clean-index check and verify that no push occurs.

4. **Harm: change a recorded outcome. A step can still be overwritten after both callers pass the existence check.** `Run.write` checks the destination, loads the predecessor, then uses `write_bytes`, which overwrites an existing file. I interleaved two calls in memory. Both passed the absence check, the first published eligibility with Sector 110, and the second overwrote and published an empty eligible list. Serializing Git publication alone leaves this race intact. [Step writer](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:2053)

   **Old:** Check `self.exists(step)` and later call `path.write_bytes(...)`.

   **New:** Refuse a step already present locally, committed or pushed. Create the step with `path.open("xb")` and turn `FileExistsError` into `StepRefused` before calling `publish`. The losing writer must leave the existing bytes untouched. Test two writers that both pass the initial absence check.

## Non-blocking findings

- **Lock descriptor cleanup.** In `take_lock`, replace the consecutive `os.write(fd, ...)` and `os.close(fd)` calls with a `try` around the write and `os.close(fd)` in `finally`. A failed PID write should close the descriptor while preserving the lock file for the maintainer’s stop. [Lock creation](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:1154)

Verification was read-only and offline. I ran the two amendment checks and reproduced the interleavings in memory. I did not rerun the full suite or execute a real Git push.

