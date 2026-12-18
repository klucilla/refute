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
