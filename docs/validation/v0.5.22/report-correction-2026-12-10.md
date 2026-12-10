# v0.5.22 report: correction of 2026-12-10 (G2 and G4)

**Decided by:** CLOSE-V0522, item 3
([#218, comment 7589265948](https://github.com/klucilla/refute/issues/218#issuecomment-7589265948);
stored as [close-v0522-body.md](close-v0522-body.md)).

**The report:** [docs/reports/v0.5.22-report.md](../../reports/v0.5.22-report.md), approved as
committed at `f603870efb8dac31be70049dca6087041978df65`, SHA-256
`3b98cf3b3393731e46fd5bb83def77b11563baf0bd3b88bdb1637c34fec1352e`. It is not edited. This file
corrects it; where the two differ, this file holds.

**The source:** the gate's findings G2 and G4
([docs/gates/v0.5.22-review.md](../../gates/v0.5.22-review.md); tracked in
[docs/backlog/v0.5.22-freeze-review-findings.md](../../backlog/v0.5.22-freeze-review-findings.md)).
The line numbers are those of the report at `a7c7dc67`.

**Impact:** no count, criterion, verdict or label changes. The census's counts, its result (362 of
715) and criterion 6's assessment stand as recorded.

## G2. The census counters and the caps statement

**Line 107,** "29 requests, no failure, 18,247,255 bytes received", reads:

> 29 answers accepted into the cache, no failure, 18,247,255 bytes in those accepted answers.

- **Why:** the script's `requests_sent` and `bytes_received`
  (`docs/validation/v0.5.22/tools/census.py`) count only the answers it accepted and cached.
- **What they may leave out:** any `EXECUTING` poll of an asynchronous job, retries and discarded
  bytes. The total traffic was not measured.
- **The same reading applies** to the 18,247,255 bytes in the Caps section (line 120) and in run log
  entry 5.

**Lines 119 to 122** (Caps, "Local") read:

> about 0.09 GB of 0.5 GB of downloads (71,491,962 bytes for the lock-spec inputs, run log entry 2,
> and 18,247,255 bytes of the census's accepted answers, entry 5); CPU-h and peak disk were not
> measured.

- **The fetches:** one fetch for the lock-spec inputs and the census's metadata requests.
- **What stays on disk:** about 18 MB of census answers in `.cache/v0522/census/` and 193,147,422
  bytes of lock-spec inputs in `.cache/v0522/inputs/`. Those are on-disk sizes after the runs, not a
  measured peak.
- **What is not shown:** that the 2 CPU-h and 2 GB caps were kept is not proven by measurement. No
  cap was raised.

## G4. C5's state and the hosted attempts

**Line 86,** criterion 4 ("C4 and C5: not run (cause: criterion 1)"), reads:

> **C4: not run** (cause: criterion 1). **C5: not assessed: artifact missing**: `check1/` does not
> exist at the author's pinned commit `5c1808b2` (`calibration/v0.5.22/c5_spec.json`; charter, criterion 4).
> C5's state does not depend on the lock.

The gate assessed criterion 4 as MET on that basis.

**Line 117,** "0 of 2 attempts; nothing ran on GitHub Actions", reads:

> 0 of 2 attempts: zero hosted scientific attempts.

- **Why:** Refute's own CI ran on GitHub Actions (for example
  [run 48535826406](https://github.com/klucilla/refute/actions/runs/48535826406), cited at lines 47
  and 48 of the report).
- **The distinction:** that run is not a scientific attempt. `klucilla/refute-replications` was not
  created.
