CLOSE-V0523 46346260e9d44f2200e324fce9562fcaa9d5083d

v0.5.23 (Replicate C1 only: the printed numbers of the TYC 7188-1606-1 search): the gate and the close. Each decision below has its own approval.

Disclosure (OPEN-V0523, item 0, branch (a)): the author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the author's.

1. **The report.** `docs/reports/v0.5.23-report.md` is approved as committed at `46346260e9d44f2200e324fce9562fcaa9d5083d` (SHA-256 `c6f68d54592fcc7c2b241fdb3aaffe33d7bb244b9b1be51f98a1dadbb03d340e`, 7,223 bytes). The gate checked its draft at `9338912c84100de287d998a804b53a2d58ad9672` (SHA-256 `48ff36ea3366cc723b6be18416580faa96ab4c988b1e9ac153c01c83ed1ffc94`, 5,600 bytes). The change from draft to final is recorded in `docs/validation/v0.5.23/errata.md`: criterion 1 gives the gate's status, and the report adds the gate, the caps used and the findings link. The report is not edited after this; any later correction goes in a separate dated file. **Approved.**
2. **The gate** (charter, section 8, adapted: no lock and no run, so there is no package and no sealed record). It was one new read-only Codex conversation, thread `01a260e0-b445-7563-8130-8cc3b3b60ee3`, never resumed and outside the round budget. It ran on a clean clone of `9338912c`.
   - **Prompt:** the gate-review protocol unchanged, with the phase name `v0.5.23 (Replicate C1 only: the TYC 7188-1606-1 printed numbers; lock not reached)` and four files to check by SHA-256:
     - the draft report;
     - the run log and its line 1;
     - the findings file;
     - the OPEN-V0523 body.

     SHA-256 `1a810e1f0339088b3d6bceee383650237ffbf956814ee8573697e1239f1c562f`, 6,899 bytes.
   - **Answer:** SHA-256 `77a1ac273daefe5bc48748a74fc8bac0eb2c039b9cad5d6b5509d5bff1fb428e`, 12,369 bytes. The prompt and the answer are stored in `docs/validation/v0.5.23/gate/`. The review confirmed all the hashes.
   - **Result:** `REFUTED`. Criterion 1 is `UNVERIFIABLE`: the revalidation drops the sign of C1-33's exponent. Criterion 2 is NOT MET: the lock was not reached. Criteria 3 to 5 are NOT MET: not run.
   - **Findings:**
     - two critical: G-1, the status of criterion 1; G-2, the lock not reached;
     - four important: G-3 to G-5, the same as R3-1 to R3-5; G-6, the CI setup uses the network;
     - two minor: G-7, the same as R3-7 and R3-8; G-8, round 1's answer stored in Portuguese.

   **Approved.**
3. **The findings.** All are tracked in `docs/backlog/v0.5.23-lock-spec-findings.md` (SHA-256 `4d639dd0056246cc6d865404a84f2d096259ded1040ad2fc1ddcc974fc17e103`), each with its file, problem and scenario: R3-1 to R3-8 from the lock-spec's round 3, and G-1 to G-8 from the gate, mapped to them. None is applied, and nothing is posted in #59.
   - **R3-1 to R3-8, G-1, G-3 to G-5 and G-7:** defects of the bundle at `0c3dadea07877ef77d7ac3b6c5b89ff46b237d26`. Any new attempt on this target starts from them and cites v0.5.22 and v0.5.23 in its pre-registration.
   - **G-6:** the CI setup uses the network, the same as v0.5.22's G3. This is a standing project matter, left to engineering work.
   - **G-8:** round 1's answer stays as stored. An English translation may be added later, with approval, as a new file.

   **Approved.**
4. **Lock not reached** (charter, section 4: at most 3 Codex rounds for the lock-spec; reaching 3 is a stop, never a budget increase). Thread `01a260af-49dd-7e20-b7cb-a3b105036464` returned `NOT APPROVABLE` in all three rounds:
   - round 1 at `42ca6546`, with 7 blocking findings;
   - round 2 at `35d10b6f`, with 7 blocking findings;
   - round 3 at `0c3dadea`, with 6 blocking findings. Its answer is `docs/plans/v0.5.23-lock-spec-review/r3-answer.md`, SHA-256 `4c158ac473c716d44c7790f7c024ff1e8ca4e3bb475317b1c027d9380be45cbc`.

   The run log, entry 1, records `lock_not_reached`.
   - **Not done:**
     - no freeze review;
     - no commit of the `replicate` pack in `src/` or `pyproject.toml`;
     - no lock and no run;
     - no scientific execution in the phase (0 of 2 runs, 0 CPU-h, nothing downloaded);
     - no verdict for C1;
     - no notice in issue #1, no e-mail, no reply period.
   - **Kept as records, for a new attempt:**
     - the bundle at `0c3dadea` (`calibration/v0.5.23/`), with the `replicate` pack still a patch (`replicate-pack.diff`);
     - the lock-spec and its three rounds;
     - the revalidation record.

   **Approved.**
5. **The revalidation** (criterion 1).
   - **The record:** 54 of 54 rows unchanged, none unresolved, none corrected; no expression was evaluated (`calibration/v0.5.23/revalidation/`).
   - **The gate's status:** criterion 1 is `UNVERIFIABLE`. The method drops the sign of C1-33's exponent, so C1-33's `unchanged` does not attest the printed sign (G-1, R3-6).
   - **How it is recorded:** criterion 1 is left unticked. The record is kept as it is, and its limit is stated.

   **Approved.**
6. **The close.** v0.5.23 is closed under the advance rule, case (c), with this label: 'closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 7/7/6 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (C1-33 exponent sign), criteria 2 to 5 not met; revalidation 54 of 54 unchanged; no verdict for C1; findings tracked in docs/backlog/v0.5.23-lock-spec-findings.md)'. The phase used no v0.5-line battery, so no earlier phase's label is carried. No phase is open after this. **Approved.**
7. **The closing commit:** one commit and one push, with no cap changes. It contains:
   - this comment stored byte for byte as `docs/validation/v0.5.23/close-v0523-body.md`;
   - the review stored unchanged in `docs/gates/v0.5.23-review.md` (the same bytes as `docs/validation/v0.5.23/gate/answer.md`), with:
     - its prompt (`docs/gates/v0.5.23-review-prompt.md`);
     - its record (thread id, prompt and SHA-256);
     - an English translation;
   - `ROADMAP.md`:
     - "Current phase": no phase open;
     - v0.5.23 moved to "Previous phase record" with the label of item 6, criteria 1 to 5 left unticked;
     - a row in "Closed phases";
   - `docs/STATUS.md`: the v0.5.23 line updated to closed, with the label;
   - `tests/test_lane.py`, `tests/test_v0523_c1.py` and the link test, run before the commit.

   **Approved.**
