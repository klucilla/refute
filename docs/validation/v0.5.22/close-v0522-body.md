CLOSE-V0522 f603870efb8dac31be70049dca6087041978df65

v0.5.22 (Replicate: the TYC 7188-1606-1 search): the gate and the close. Each decision below has its own approval.

1. **The report.** `docs/reports/v0.5.22-report.md` is approved as committed at `f603870efb8dac31be70049dca6087041978df65` (unchanged since `a7c7dc679cfd4d05f4f7b644dee2d86c9dd805c3`; SHA-256 `3b98cf3b3393731e46fd5bb83def77b11563baf0bd3b88bdb1637c34fec1352e`, 9,465 bytes). It is not edited after this; any later correction goes in a separate dated file. **Approved.**
2. **The gate** (charter, section 8, adapted: no attempt ran, so there is no package and no sealed failure record; amendment 1 was never approved and does not apply). One new read-only Codex conversation (thread `01a2603c-5f22-7702-8fe4-4a4ab5e1c1e4`), never resumed and outside the round budget, ran on a clean clone of `a7c7dc67`.
   - **Prompt:** the gate-review protocol unchanged, with the phase name `v0.5.22 (Replicate: the TYC 7188-1606-1 search; lock not reached)` and five files to check by SHA-256: the report, the freeze answer, run-log line 3, the census summary and the LOCKPREP-V0522 body. SHA-256 `ba7b265f0c6f19fa11fd6ee3bc275e4f2f4e351bf9107b068bd41fa2290c8417`, 6,617 bytes.
   - **Answer:** SHA-256 `a7a50fcb5627548982ad2b49529af306786aec9b8528160c7c478d3854e8d645`, 9,686 bytes. Both are stored in `docs/validation/v0.5.22/gate/`.
   - **Result:** `REFUTED`. Criteria 1, 2, 3 and 5 NOT MET; criteria 4 and 6 MET.
   - **Findings:** four critical (the freeze review's F1 to F4), four important (F5, G1, G2, G3) and two minor (N1, G4).

   **Approved.**
3. **The findings.** All are tracked in `docs/backlog/v0.5.22-freeze-review-findings.md` (SHA-256 `d4622cb5d9ba6b272a6e86c6d43396cbb810ef4bfc9dc14e7213f5b20faa4d85`), each with file, line, scenario and the quoted answer. None is applied, and nothing is posted in #59.
   - **F1 to F5 and N1:** defects of the bundle at `580e7ca4`. Any new attempt on this target starts from them and cites this attempt in its pre-registration.
   - **G1:** the ROADMAP's link to the sources file opens a later version than the approved one. It is fixed in the closing commit: the link is pinned to `2081d8fe`, and the later additions are named.
   - **G2:** the census counters count accepted answers only, and the report's CPU and disk statement was not measured.
   - **G4:** the report's wording on C5 ("not assessed: artifact missing" prevails) and on GitHub Actions ("zero hosted scientific attempts").
   - **G2 and G4 together:** both are recorded in one dated correction file, `docs/validation/v0.5.22/report-correction-2026-12-10.md`. The report is not edited.
   - **G3:** the CI setup uses the network, and the socket block acts in pytest only. This is a standing project matter, left to engineering work.

   **Approved.**
4. **Lock not reached** (LOCKPREP-V0522, item 2). The freeze review at `580e7ca43971989841fb45510be8aafff38542f8` returned `NOT APPROVABLE`, with 5 blocking findings and 1 non-blocking. It was a new read-only Codex conversation, thread `01a25fb7-5f8f-7181-bf11-e15c4559a94e`; its answer is `docs/plans/v0.5.22-charter-review/gb-freeze-answer.md`, SHA-256 `8a88e0b5894895d32646bd342219aa1c62022b070ed4f3e8ab5d539a246b806b`.
   - **Not done:** no lock was made; `klucilla/refute-replications` was not created; the author's code was never run by Refute; there is no verdict for C1, C2 or C3.
   - **Kept as records, for a new attempt:**
     - amendment 1 (`docs/plans/v0.5.22-charter-amendment-1.md`), never approved;
     - the `replicate` pack, still a patch (`calibration/v0.5.22/replicate-pack.diff`), never applied to `src/`;
     - the lock-spec and the bundle at `580e7ca4`, with the lock-spec's five review rounds.

   **Approved.**
5. **The census** (criterion 6, `exploratory`, `method_status: not_validated`, metadata only).
   - **Logging:** before it ran (run log, entry 4, 2026-12-10T13:28:04Z) and after (entry 5).
   - **Counts** (`docs/validation/v0.5.22/census-summary.json`, SHA-256 `6d991502e3987dc2020d43a344a0b328e6a1733e89f28db8584383c5a447cdf4`):
     - 1,007 Gaia DR4 `vari_planetary_transit` sources, all crossmatched to the TIC within 5″;
     - 715 matched, 292 ambiguous, 0 unmatched;
     - 362 of the 715 matched sources have a TIC with a SPOC 2-minute light curve;
     - 137 of the 292 ambiguous sources have any TIC with one.
   - **Run:** complete, 18,247,255 bytes of accepted answers.
   - **What it does not say:** anything about the transit candidates themselves.

   **Approved.**
6. **The close.** v0.5.22 is closed under the advance rule, case (c), with the label: 'closed with declared limits (lock not reached: freeze review NOT APPROVABLE with 5 blocking findings, LOCKPREP-V0522, item 2; gate REFUTED: criteria 1, 2, 3 and 5 not met, criteria 4 and 6 met; no verdict for C1 to C3; census exploratory: 362 of 715 matched Gaia DR4 vari_planetary_transit sources with a SPOC 2-minute light curve; findings tracked in docs/backlog/v0.5.22-freeze-review-findings.md)'. The phase used no v0.5-line battery, so no earlier phase's label is carried. No phase is open after this. **Approved.**
7. **The closing commit**, one commit and one push, block 4 of 5; no cap changes. It contains:
   - this comment stored byte for byte under `docs/validation/v0.5.22/`;
   - the review stored unchanged in `docs/gates/v0.5.22-review.md`, with its prompt, its record (thread id, prompt, SHA) and an English translation;
   - `docs/validation/v0.5.22/report-correction-2026-12-10.md` (item 3: G2 and G4);
   - `ROADMAP.md`:
     - "Current phase": no phase open;
     - v0.5.22 moved to "Previous phase record", with this label: criteria 4 and 6 ticked, criteria 1, 2, 3 and 5 left unticked, and the sources link pinned (G1);
     - a row in "Closed phases";
   - `docs/STATUS.md`: the v0.5.22 line updated to closed, with the label;
   - `tests/test_lane.py` and the link test, run before the commit.

   **Approved.**