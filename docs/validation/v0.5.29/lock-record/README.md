# v0.5.29: the lock and E4 (LOCK-V0529, item 4)

| Step | What | Result |
|---|---|---|
| (i) | `check_bundle.py evidence` in the working checkout at V' = `ad9e3e7fd5f84c9215f81b457a437f6c11df6de4` | `pass: true`, no problem; receipt byte-identical to the build's: [evidence-receipt-at-V-prime.json](evidence-receipt-at-V-prime.json), `d0dc3c44f3ec9173ff4d5e6f9a89445f03b3ebaa36fa35c8ecd873cf2f59b068` |
| (ii) | `refute lock calibration/v0.5.29/claim.yaml` in the clean checkout of V' (`git_dirty: false`); committed as K = `1973ad01d9b269bc25a76b19a7746ecf0e943843`, one parent V', adding only `claim.lock.json` and `LOCK_HISTORY.md`, trailer `Lane-Approval: 7876608550`; pushed | claim `ed11b5cec0403c89f6a0d708507bb43bf82a95ce719efad2c56c3cc77655416c`, code `b6ecfb35ff3cc147e2aad39cdc6582028a66e96c7c6dd084b4c58595e0c06438`, 16 attachments |
| (iii) | `refute verify` in a clean clone at K | `PASS`, all hashes match the lock: [refute-verify.json](refute-verify.json), `81a002073a9109e66d00d0644d51649b14af59ac27e6eca390870bceec9e2e52` |
| (iii) | `check_bundle.py lock --commit K --frozen V'` in a fresh clean clone of K at `.cache/v0529/e4`, the receipt outside it | `pass: true`, no problem, 16 files equal to the lock, raw bundle `SAME`, `refute verify` `PASS`; **D = `e35abba2bae923aa1a1f9e062105fdb14afe3c0b40c51fd0dad6b36a91020998`**: [lock-check-receipt.json](lock-check-receipt.json), `34a23f74732ee53541ec5fc738b89e52b0ed8744d513c3ef99dfb34b91fbdfe3` |
| (iv) | E4: `logger.py E4 --approval 7870234194 --commit K --lock-sha256 D` from that clone, CPUs 8 to 31, BelowNormal | exit 0, `complete: true`, 0.8 s (1.1 s whole); `inputs.json` equal byte for byte to the locked `expected_inputs.json` (`89dcd9b9cc63ba63058c84f249931ee54d1c644fa91d2a693cccbbf66c79f5b3`); the private after-record's SHA-256 `2356ff5aaf9b56ae0879ddb773a372214d4176cc47fa2559267ff33e280caa5f`; the clone deleted through `scripts/cache_guard.py` |

The log, [run-log.jsonl](../run-log.jsonl), holds the operator's note before E4 (0 CPU-s used so far), E4's before-entry and its after-entry. Every clone was checked out at K.
No other execution ran; C1 and V1 wait for (b2).

**`calibration/OPEN-LOCKS.json` has no entry for this claim.** The "Open locks" rule belongs to Two lanes (CLAUDE.md), and the lanes are on hold and not in force:
ROADMAP.md, line 159, "Process diet 3: the lanes are on hold and not in force" (PD3-HOLD, #218 comment 7311276904); `scripts/lane.py` applies the list only "once in force";
the file has been `[]` since 2026-12-05. Recorded by the maintainer's decision after doubt 2 ([records](../doubt-2/)). If the lanes come into force, the rule and the locked lock
check (`check_bundle.py`, lines 153 to 160: K adds only the two lock files) must be reconciled first ([backlog](../../../backlog/v0.5.29-freeze-review-findings.md)).
