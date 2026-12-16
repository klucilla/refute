CLOSE-V0526 ae0cad79fe5ed137d8e09dea2376ca4b8aa4e31b

v0.5.26 (Replicate C1, complete packages only: the printed numbers of the TYC 7188-1606-1 search): the gate and the close. Each decision below has its own approval.

Disclosure (OPEN-V0526, item 4): "the author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the author's". This is not a blind confirmation. The comparison rule was itself fixed on 2026-12-12, after that reading.

**(a) The limits report and the close.**

1. **The report.** `docs/reports/v0.5.26-report.md`, the limits report of charter, section 10, is approved as committed at `ae0cad79fe5ed137d8e09dea2376ca4b8aa4e31b` (SHA-256 `d9208a4b0c70934da6862e31cf45dd8ed07959b661ff14ed095a353f17d170b8`, 13,311 bytes). The gate read its draft at `02d0be52d05078cb0acabb413f5beebea61fa23b` (SHA-256 `df3802f7f545bf4ca73bfd1b42395db7516a755dbdb9af423f27ad779b217d8f`, 12,816 bytes); the change from draft to final is in `docs/validation/v0.5.26/errata.md`. The report is not edited after this; a later correction goes in a separate dated file. **Approved.**
2. **The gate.** One new read-only Codex conversation, thread `01a27889-3c09-7763-bead-b80df3700402`, never resumed, on a clean clone of `02d0be52d05078cb0acabb413f5beebea61fa23b`, with the protocol unchanged. Stored in `docs/validation/v0.5.26/gate/`: the prompt, SHA-256 `16780dd101368c27557399e019ea3a366fac0e8342b8cd280f161d6e960cd961`, 9,688 bytes; the answer, SHA-256 `d9d108e5d81653ac28f69645279dc2fa9a71e2684f30bf249a56d19b2255155d`, 21,550 bytes.
   - **Result:** `REFUTED`. Criteria 1 and 2 are MET. Criterion 3 is NOT MET: the lock was not reached. Criteria 4 and 5 are NOT MET: not run.
   - **Findings:** the five known blocking findings (D1, B1 and B3 critical; B2 and B4 important); G-01 (important), a second way to `not_run`, tracked as part of B3; G-02 (important), the delta round in another conversation, in the errata; G-03 (minor), a sentence of the report, corrected after the gate; G-04 (minor), the stale words of M1 and M2. None is a new blocking finding of the bundle.

   **Approved.**
3. **Lock not reached** (charter, section 10, "The freeze review, its CI evidence, or the lock is not made"). The freeze review, thread `01a276d2-aa50-77a1-b173-8b7cd585089c`, returned `NOT APPROVABLE` at `85fc99cba0e96aea79f380957a7db02a76e83b83` with 8 blocking findings, F1 to F8. Each was fixed once, in `6160b5c8ff2d010aa067cd4d356dfa5dba8b32f0`. The one delta round, sent by mistake to thread `01a27452-c5b6-7cb0-bcb5-ef34465f9fb8` and not done again, closed the 8 and returned `NOT APPROVABLE` with 1 new one, D1. The round's final review of block 1 (thread `01a2772e-3fbc-7133-8342-9907518bd05a`) found 4 more, B1 to B4; that of block 2 (thread `01a27881-c20f-7310-96d0-08dad6b13132`) found no new one and extended B1. The index of the records is `docs/validation/v0.5.26/freeze-review/README.md`, SHA-256 `814552e03dce34520097a4a1c58faf0c6986562bdbe22036e6cfaad966fc99ff`. The run log is empty: no scientific execution. There is no lock, E4, run, verdict for C1, notice in issue #1 or e-mail to the author. **Approved.**
4. **The findings.** D1, B1 to B4, the findings that do not block and three paths (verify by recomputing the comparison; change the freeze convergence rule after a blind review; pause C1) are in `docs/backlog/v0.5.26-freeze-review-findings.md` (SHA-256 `e5bc4871dcb7475c9152bcc8ce77805a95aa344cacb3b7748f5208f58c09e9b7`). Nothing is posted in #59. The paths are recorded and not decided. Any new attempt on C1 starts from that file and cites v0.5.22, v0.5.23, v0.5.24, v0.5.25 and v0.5.26 in its pre-registration. **Approved.**
5. **The close.** v0.5.26 is closed under the advance rule, case (c), with this label: 'closed with declared limits (lock not reached: freeze review NOT APPROVABLE, 8 blocking findings fixed once, 1 new one open after the one delta round (D1) and 4 more found by the round's final review (B1 to B4); gate REFUTED: criteria 1 and 2 met, criteria 3 to 5 not met (3: lock not reached; 4 and 5: not run); no scientific execution; no verdict for C1; findings tracked in docs/backlog/v0.5.26-freeze-review-findings.md)'. Criteria 1 and 2 are ticked; criteria 3 to 5 are left unticked. The labels of v0.5.22, v0.5.23, v0.5.24 and v0.5.25 stay in the report, literally. No phase is open after this. **Approved.**

**(b) The closing commit.**

6. One commit and one push, with this comment's id in its `Lane-Approval` trailer. It contains:
   - this comment stored byte for byte as `docs/validation/v0.5.26/close-v0526-body.md`;
   - the gate's review stored unchanged in `docs/gates/v0.5.26-review.md` (the same bytes as `docs/validation/v0.5.26/gate/answer.md`), with its prompt, its record and an English translation;
   - `ROADMAP.md`: no phase open; v0.5.26 in "Previous phase record" with the label and the ticks of item 5; a row in "Closed phases";
   - `docs/STATUS.md`: the v0.5.26 line, closed, with the label;
   - `tests/test_lane.py` and the link test, run before the commit.

   Nothing in `src/`, `calibration/`, `pyproject.toml` or `uv.lock`. **Approved.**