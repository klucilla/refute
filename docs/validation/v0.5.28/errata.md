# v0.5.28 errata log

Append-only (Process diet 2, item 5): each entry is dated and gives the source commit, the
correction and its impact. Working exploratory reports are corrected in place with an entry here;
approved, published, locked or hashed records get a separate dated correction file instead.

## 2026-12-18: the memory floor of the closing commit of v0.5.27

- **Source commit:** `c9e048981d667dd03daf78bd7ebcc0a273360aa6` (v0.5.27 closed).
- **What happened:** the lane and link tests run before that commit started more than one Python
  process (up to 4, counting children), but ran under the 10 GB floor of free virtual memory, which the
  maintainer's work rules give to single-process tasks only. The floor for more than one Python
  process is 20 GB. The lowest free memory seen during those tests was 14.8 GB, so the right floor
  would have stopped the step before the commit.
- **Correction:** none to the commit, which is kept as pushed: the tests passed (JUnit: `test_lane`
  192, `test_lane_experimental_imports` 6, `test_md_links` 4, none failed) and the commit's content is
  what CLOSE-V0527, item (e)1, approved. The agent's commit script now uses the 20 GB floor for those
  tests; the opening commit of v0.5.28 waited until free memory was above 20 GB.
- **Impact:** a breach of a machine rule, recorded here; no record, test result or verdict changes.

## 2026-12-18: the disk peak during RR1

- **Source commit:** `1141aa7e639567fe0b20afcc5d5b9b2e0073bb95` (RR1 and X1 recorded).
- **What happened:** the round's one Codex pass on the driver ran in its own clean clone of the
  repository, `.cache/v0528/codex-drv` (about 540 MB). That clone was still on disk when RR1 ran,
  beside the clone of `V` used by RR1 and X1 (about 540 MB), so `.cache/v0528` held about 1.08 GB
  during RR1. The review clone was deleted through `scripts/cache_guard.py` before X1; during X1 the
  phase's disk was the clone of `V` and 11,724 bytes of outputs. RR1's after-entry in the run log
  gives the machine figures but not this peak.
- **Correction:** none to any record. On the conservative reading, in which the review clone counts
  toward the charter's cap of 1 GB of disk at the peak (section 4), the cap was exceeded during RR1.
  It is a declared limit of the phase, named in the exploratory summary.
- **Impact:** no output, count or log entry changes; RR1's and X1's results are as recorded.

## 2026-12-18: corrections after the gate

- **Source commit:** `6c9335b2db6f3b0313f4a5a5f26dc5637e50878a` (the summary the gate read).
- **G-01 (minor):** the summary treated the clone of the driver's Codex review as a possible breach of
  the disk cap, though CLAUDE.md meters scientific executions only and never Codex or reviews.
  Corrected in place: the summary keeps the physical peak (about 1.08 GB during RR1), gives the
  disk that counts (about 540 MB), and keeps the conservative reading the maintainer asked to record
  as a declared limit; the proposed label says the same.
- **G-02 (minor):** the six limits labels were literal in the summary only. A note appended to the
  run log (its fifth entry; no execution) carries them literally and binds them to the private
  outputs by SHA-256; the backlog points to it. No earlier entry changed.
- **Also:** the summary's proposed label now has the gate's result, a section on the gate, and the
  run log's fifth entry named.
- **Impact:** no result, count, output or earlier log entry changes.
