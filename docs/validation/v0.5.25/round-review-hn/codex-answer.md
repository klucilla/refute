GPT-6 Codex

## Findings

1. **Blocking | `calibration/v0.5.25/record.py:286-306,323,351`**

   **A scientific attempt can still disappear from the log.** The recorder reads the author's objects and PDF before `folder.mkdir()`, the Git version query and the first `append()`. An existing empty `tmp` directory can survive the cleanliness check and cause `FileExistsError`. A permissions failure creating it has the same consequence. Neither entry exists, so the next invocation can admit the same attempt again. HM-1 remains incomplete under C-39.

   **Smallest fix.** Complete fallible non-scientific preparation before scientific access. Preserve both entries for preparation failures occurring after that access begins. Add a synthetic failure at that boundary.

2. **Blocking | `record.py:177-189,286-301,351-365`, `inputs.py:174-219,252-254`, `tests/test_v0525_c1.py:1259-1278`**

   **A04 is corrected within individual tools, but the recorder and child still use separate snapshots.** The recorder hashes the bundle, PDF and relevant author blobs. The child reopens them. The existing `SWAP` control actually demonstrates the opportunity for divergence. It checks the recorder's inventory and discards the child's outcome.

   A changed manifest alone should fail its pin check. However, a changed `tokens.csv` can influence E1b or E3b without matching the before-entry digest. E2b does not even record the digest of the pins it parsed. The recorder never reconciles these identities.

   **Smallest fix.** Bind the child's consumed buffers to the before-entry identities, including E2b's pins. Extend the swapping control through the child's outcome. Until then, qualify the A04 closure in the external audit README, line 21, and backlog, line 12.

3. **Blocking | `record.py:151-163,292-299,334-340`, `tests/test_v0525_c1.py:756-760`**

   **An incomplete disk-bound record can still be classified `known`.** `state_of()` examines the after-entry's CPU, combined folder and phase folder. It never examines the before-entry's disk parts. An E1b pair with a missing or null `fixed_inputs`, no interruption flag and otherwise valid after-measurements admits E2b. Indeed, `executed()` supplies no before-measurements whatsoever.

   The current writer normally marks a failed disk measurement interrupted. The remaining defect concerns incomplete historical entries, precisely A05's scenario.

   **Smallest fix.** For the second attempt, validate the required before-parts as well. Preserve the first attempt's historical exemption and distinguish a measured excess from missing evidence.

4. **Blocking | `record.py:258-264,386-398,411-424`**

   **A successful execution can have zero recorded output without any uncertainty.** If its output disappears before `output_files()` checks it, or its output directory is empty, the recorder obtains `{}`, hashes nothing and can record `known`, exit zero and no interruption. The next execution is admissible despite missing required evidence. A file changing size between listing and hashing can likewise produce inconsistent size and digest records.

   **Smallest fix.** Distinguish legitimate absence after a non-start or failure from missing required outputs after success. Record the latter as incomplete. Derive each output's size and digest from the same bytes.

5. **Non-blocking | `inputs.py:170-175,213-217`**

   The new manifest read occurs after starting `git cat-file` and before entering its cleanup `try/finally`. A read failure escapes without the normal error record or explicit `objs.close()`.

   **Smallest fix.** Move that read inside the existing protected section.

6. **Non-blocking | `docs/validation/v0.5.25/tools-hn/README.md:5-10,35-48`, `controls.csv:1`**

   “Synthetic controls only” overlooks the recorded E1 table and real run-log controls. The CSV identifies only the before commit explicitly. Its 359 distinct cases and failure messages support the reported breakdown, but do not independently establish the byte-equivalence experiments or real-folder measurements. C-05 requires both commit identities for blocking fixes by freeze.

   **Smallest fix.** Identify the documentary controls separately, name the after SHA in the subsequent review record and retain the comparison evidence. Keep the transcription digest as an expectation pending E3b.

7. **Non-blocking | `docs/plans/audit-2026-12-12-external/audit.md:1-7`, `CLAUDE.md:363-365,498`**

   The preserved Portuguese audit conflicts literally with the repository's English-only wording. Its integrity as received is valuable.

   **Smallest fix.** Record an explicit exception for verbatim external evidence. Preserve the original bytes.

**Checked and correct:** HEAD `38aadf2d` and parent verified. The real three pairs yield 5.546 recorded CPU seconds and admit E1b. Ordinary `.git` contents, empty temporary directories after creation, propagated listing errors, known overruns, the `files_named(bytes)` callers, HM's Boolean comparison correction and the 54 manifest/token identities are consistent. All 19 audit IDs are accounted for. The CSV confirms 34 failures before and 359 passes after, with three A05 preservation controls. No new hard limit, reservation, recovery or automatic repetition was introduced. I found no HN change to matching or predicate semantics. No project code ran, and no network or write operation was used.
