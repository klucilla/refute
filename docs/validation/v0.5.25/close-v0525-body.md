CLOSE-V0525 dd03003b498b4fc003b0f487a51e7e09448b447c

v0.5.25 (Replicate C1 only, local offline, verdict first: the printed numbers of the TYC 7188-1606-1 search): the gate and the close. Each decision below has its own approval.

Disclosure (OPEN-V0525, item 0): "the author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the author's". This is not a blind confirmation. The comparison rule was itself fixed on 2026-12-12, after that reading.

**(a) The limits report and the close.**

1. **The report.** `docs/reports/v0.5.25-report.md`, the limits report of charter, section 9, is approved as committed at `dd03003b498b4fc003b0f487a51e7e09448b447c` (SHA-256 `bfca337e0a091bd228d498506bc05205bc52311e981ab9c44258db2cfe1056c0`, 14,634 bytes). The gate read its draft at `012563ac08230a1568a8b547e094e3258306ac7d` (SHA-256 `b21e22dcdaf8241524015f17dc6222ae56be030e3073148e12084c678f868df2`, 13,169 bytes); the change from draft to final is in `docs/validation/v0.5.25/errata.md`. The report is not edited after this; a later correction goes in a separate dated file. **Approved.**
2. **The gate.** One new read-only Codex conversation, thread `01a273f4-426b-74f3-8361-814410c0ad7b`, never resumed, on a clean clone of `012563ac08230a1568a8b547e094e3258306ac7d`, with the protocol unchanged. Stored in `docs/validation/v0.5.25/gate/`: the prompt, SHA-256 `05d3102dc04f3e1ffa566799775e98ec9035a5ceac6bd2159a4fd7a4cdb2b790`, 10,344 bytes; the answer, SHA-256 `0f3f74d5ec6d7f4b7a714cd36463d668bb6ccaa7390f29aa6db45335c04ab9c6`, 15,091 bytes.
   - **Result:** `REFUTED`. Criteria 1 and 2 are MET. Criterion 3 is NOT MET: the lock was not reached. Criteria 4 and 5 are NOT MET: not run.
   - **Findings:** three critical (G1 to G3, the same as the delta round's), three important (G4, the changes of item 6; G5 and G6, the same as R11 and R12 of the round's final review) and two minor (G7 and G8). None is new.

   **Approved.**
3. **Lock not reached** (charter, section 9, "The freeze review, or the lock is not made"). The freeze review, thread `01a27212-672f-7ec3-be96-4e0dd0ba7c4b`, returned `NOT APPROVABLE` at `1bec8b497b264e9915a65c5420b7ca86769277cc` with 14 blocking findings, F1 to F14. Each was fixed once, in `f47373c06b466c8fe839b2e9f5f25860096da830`. The one delta round closed the 14 and returned `NOT APPROVABLE` with 3 new ones, G1 to G3. The index of the records is `docs/validation/v0.5.25/freeze-review/README.md`, SHA-256 `8c319b434c679e07ec6e62b287ba43e002b1be8d563f72d0e39003eb49d3a2c0`. The run log, line 19, records `lock_not_reached` (2026-12-14T09:30:30Z; the line's bytes without the newline, SHA-256 `6b606add769b6def23f1f2cd18f9a80547f90ff6ed490966a20e532dfe2447a9`). There is no lock, E4, run, verdict for C1, notice in issue #1 or e-mail to the author. **Approved.**
4. **The findings.** G1 to G3, R11 and R12, the findings that do not block and my proposal for the next charter are in `docs/backlog/v0.5.25-freeze-review-findings.md` (SHA-256 `7cb0d272dfb867015ac832d6b5e52af0f111f709b0d931bdfcb02eb13ed6384f`). Nothing is posted in #59. The proposal is recorded and not decided. Any new attempt on C1 starts from that file and cites v0.5.22, v0.5.23, v0.5.24 and v0.5.25 in its pre-registration. **Approved.**
5. **The close.** v0.5.25 is closed under the advance rule, case (c), with this label: 'closed with declared limits (lock not reached: freeze review NOT APPROVABLE, 14 blocking findings fixed, 3 new ones open after the one delta round, G1 to G3; gate REFUTED: criteria 1 and 2 met, criteria 3 to 5 not met (3: lock not reached; 4 and 5: not run); E1b and E3b 54 of 54 rows, none unresolved; no verdict for C1; findings tracked in docs/backlog/v0.5.25-freeze-review-findings.md)'. Criteria 1 and 2 are ticked; criteria 3 to 5 are left unticked. The labels of v0.5.22, v0.5.23 and v0.5.24 stay in the report, literally. No phase is open after this. **Approved.**

**(b) The change of `src/` beyond PACK-V0525.**

6. I accept on `main` the changes that `f47373c06b466c8fe839b2e9f5f25860096da830` made to `src/refute/core/claim.py` (F10) and `src/refute/core/codehash.py` (F11), which PACK-V0525 did not cover: `docs/validation/v0.5.25/freeze-review/src-beyond-the-pack.diff`, SHA-256 `d38eb5fc1a4a3a3dc5465a552ea13a6c6fa48547aa6e48951aa816e4568ab85f`, 5,221 bytes. The full CI matrix passed on that commit, 32 of 32 jobs, as the agent read it with `scripts/ci_evidence.py` (run 49195080797). The round's final review found them "Safe to keep" (`docs/validation/v0.5.25/round-review-hr/answer.md`, SHA-256 `3582b5406daed6a30f79bfa635e197bc8db1c1535a33861d98c44e21065bc8b8`): the claim hashes and the results of the verification of the 10 locks are the same with and without them. Its findings R11 and R12 were there before these changes and stay in the backlog. This approves nothing else in `src/`. **Approved.**

**The closing commit.**

7. One commit and one push, with this comment's id in its `Lane-Approval` trailer. It contains:
   - this comment stored byte for byte as `docs/validation/v0.5.25/close-v0525-body.md`;
   - the gate's review stored unchanged in `docs/gates/v0.5.25-review.md` (the same bytes as `docs/validation/v0.5.25/gate/answer.md`), with its prompt, its record and an English translation;
   - `ROADMAP.md`: no phase open; v0.5.25 in "Previous phase record" with the label and the ticks of item 5; a row in "Closed phases";
   - `docs/STATUS.md`: the v0.5.25 line, closed, with the label;
   - one entry in `docs/validation/v0.5.25/errata.md`: the decision of item 6;
   - `tests/test_lane.py`, the v0.5.25 tests and the link test, run before the commit.

   **Approved.**