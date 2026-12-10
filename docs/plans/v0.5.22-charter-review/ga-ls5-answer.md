VERDICT: NOT APPROVABLE

1. **BLOCKING · C4 ignores the cleanup stop.** The main loop records `host_stop=cleanup`, but C4 only checks for `disk`. After a successful search and a later cleanup failure, C4 still reaches the seed copy and can start author code, contrary to the lock-spec. Require `host_stop=none` before C4 starts and test the cleanup case. [host.py](/C:/Projetos/refute/calibration/v0.5.22/package/host.py:789) · [Lock-spec](/C:/Projetos/refute/docs/plans/v0.5.22-lock-spec.md:138)

2. **BLOCKING · Exit zero overrides the OOM flag.** The classifier checks exit zero before `oom`. With `oom=True` and exit zero, the in-memory check returned `REPRODUCED` for C2 and C3 given full passing coverage. Evaluate timeout, OOM and invalid exit status first, and apply the same success check before C4 starts. [attribution.py](/C:/Projetos/refute/calibration/v0.5.22/compare/attribution.py:86) · [host.py](/C:/Projetos/refute/calibration/v0.5.22/package/host.py:792)

3. **NOTE · Verification.** The ruleset field, snapshot-open failure, C3 missing-key handling, C4 disk stop and `syn-row` file handling close their round 4 findings. I reproduced both remaining blockers with in-memory mocks. All 36 selected offline tests passed, as did `git diff --check` and `git apply --check`. Hosted cases remain unverified.

The five-round budget is exhausted. Block GA stops at the lock review.

