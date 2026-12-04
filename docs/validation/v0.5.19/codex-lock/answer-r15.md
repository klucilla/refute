VERDICT: NOT_APPROVABLE  
TEXTS: SOUND  
RUNNER: NOT_READY

**Q1: NO.** The pushed-history guards and TAP window validation resolve round-14 findings 2 and 3. With an intact ledger, the runner also reuses verified answers, carries forward the retry budget and declines to repeat an unfinished request. Findings 1 and 4 remain open because a missing or rolled-back ledger can reset that history. The new reservation write also allows a request to cross the cutoff before it is sent.

**Q2: NOT_ACCEPTABLE.** Excluding a count round that lacks the required push witness by the cutoff is consistent with the amended rule. An unfinished request may also leave its sector unresolved. Two declared limits go further than N6 permits. Cache loss can authorize another attempt, and an unfinished count can be discarded while a later round supplies the sector’s eligibility bracket. The changes below address both paths without changing the amendment.

**Q3: No separate blocker for adoption of the texts.** The three files are unchanged from `975ed56b`, and both exact-text checks passed. The maintainer’s adoption and charter approval can be recorded at the stop. The runner and draft require a later lock review before use. [Pool rule amendment](/C:/Projetos/refute/docs/plans/v0.5.19-pool-rule-amendment-1.md:109) · [Charter amendment](/C:/Projetos/refute/docs/plans/v0.5.19-charter-amendment-1.md:13)

## Blocking findings

1. **Harm: allow a second attempt. Local ledger loss or rollback resets N6 finality.** `open_ledger` uses the local cache, and `Journal` initializes an absent or empty ledger without an independent record of its prior state. A restored, valid prefix also passes the hash-chain check. In memory, I replayed a verified answer successfully with the full ledger, then restored the header-only prefix and observed a second POST for the same request. The pushed-step guard cannot help before the step is committed. [Ledger opening](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:2046) · [Journal initialization](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:1104) · [Declared cache limit](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/build_protocol.py:475)

   **Old:** “The ledgers live in the run’s local cache until the round or the eligibility is committed; a lost cache cannot be detected before then.”

   **New:** “Before sending a request, persist its numbered start in an authoritative attempt record outside the disposable run cache. Persist its outcome there before any further request for the same logical query. On restart, check the cached ledger against that record, or reconstruct it from that record. If the authoritative record is unavailable or continuity cannot be established, send no request and stop for the maintainer. A missing, empty or shorter local ledger never authorizes a fresh budget.”

2. **Harm: allow an attempt outside the locked window. The reservation write sits between the cutoff check and dispatch.** `caom_query` checks the clock before `on_start`, which appends and fsyncs the reservation. `capture` likewise computes its remaining time from the pre-reservation reading and starts the transfer deadline after the append. I advanced the clock during the append and reproduced both a CAOM POST after the release cutoff and a TAP GET after the capture window closed. [CAOM dispatch](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:659) · [TAP dispatch](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:341)

   **Old:** Check the window, append `start`, then dispatch using the pre-append timestamp.

   **New:** “Reserve the attempt, then read the clock immediately before dispatch. If the window has closed, durably close the reservation as `not sent` and return without calling the poster or getter. Otherwise record that reading as the request time and compute the TAP deadline from the time remaining after the reservation.” Replay must distinguish `not sent` from an attempt whose outcome is missing.

3. **Harm: admit an ineligible star. A later bracket can replace an unfinished count with an unknown outcome.** `count_query` returns a count-less record for a persisted start with no outcome. `step_count` only stops polling sectors with a checked positive, and `sector_eligibility` can skip the unfinished round. I passed an unfinished `PUBLIC` request followed by a valid zero pair and a positive pair through the runner. The sector was marked `eligible`. A crash between receiving the first positive and persisting its outcome can produce that history. [Unfinished query record](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:711) · [Polling selection](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:2081) · [Eligibility loop](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:909)

   **Old:** “The query is recorded unfinished, with no count, in its round, which keeps its number.”

   **New:** “Record a started count with no outcome as `attempt_state: unfinished`. Preserve all verified counts already recorded. An unfinished query that could precede or form part of the first verified public round leaves the sector unresolved. Skip any unsent companion and stop polling that sector. A later round cannot supply a replacement bracket.” Use the structured state in both `step_count` and `sector_eligibility`. Keep ordinary recorded transfer failures on the existing retry path.

## Non-blocking findings

- **Journal error reporting.** In `chain_of`, replace `if rec.get("prev") != last:` with `if not isinstance(rec, dict) or rec.get("prev") != last:`. A JSON scalar already stops the operation, but it raises `AttributeError` instead of the documented journal refusal. [Journal parser](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:1144)

Verification was read-only and offline. I ran both amendment checks and exercised the reported paths with in-memory inputs. I did not rerun the full test suite.

