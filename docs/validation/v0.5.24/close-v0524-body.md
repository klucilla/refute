CLOSE-V0524 90215eafaf62e8fb649431b407a3665d9178f57b

v0.5.24 (Replicate C1 only, second attempt: the printed numbers of the TYC 7188-1606-1 search): the gate and the close. Each decision below has its own approval.

Disclosure (OPEN-V0524, item 0, branch (a)): the author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the author's.

1. **The report.** `docs/reports/v0.5.24-report.md`, a limits report (charter, section 10: no lock, so it cites records by SHA-256 only), is approved as committed at `90215eafaf62e8fb649431b407a3665d9178f57b` (SHA-256 `27ddc195834421b0012e08cecf33a10c405e6ad7ac1e2e4f8943fa407c709364`, 8,486 bytes). The gate checked its draft at `0b7990bbb38983fb81106813a72a67b4ca26b0e8` (SHA-256 `e5fac3e3c03a256ade31cb5d0e39466c8be6924909ea81f4e4d1be6ca910db40`, 6,933 bytes). The change from draft to final is recorded in `docs/validation/v0.5.24/errata.md`: criterion 1 gives the gate's status, and the report adds the gate, its findings and the SHA-256 of the run log's line 7. The report is not edited after this; any later correction goes in a separate dated file. **Approved.**
2. **The gate** (charter, section 10: fresh, read-only; no lock and no run, so there is no package and no sealed record). It was one new read-only Codex conversation, thread `01a26504-7669-74f2-b013-c9e3747d16e1`, never resumed and outside the round budget. It ran on a clean clone of `0b7990bb`.
   - **Prompt:** the gate-review protocol unchanged, with the phase name `v0.5.24 (Replicate C1 only, second attempt: the TYC 7188-1606-1 printed numbers; lock not reached)` and five files to check by SHA-256:
     - the draft report;
     - the run log and its line 7 (`lock_not_reached`);
     - the findings file;
     - the OPEN-V0524 body;
     - the DECIDE-V0524-R1 body.

     SHA-256 `ac72c59fddce464af23b48d93446d90c563de56a5797a07651af31ffdc7d1572`, 7,110 bytes.
   - **Answer:** SHA-256 `693211f8ed911e1992beeca790c469f7852feaaa2d3668ac2ef6039028a097c6`, 11,705 bytes. The prompt and the answer are stored in `docs/validation/v0.5.24/gate/`. The review confirmed all the hashes.
   - **Result:** `REFUTED`. Criterion 1 is `UNVERIFIABLE`: the page match still accepts a digit that the extraction puts on the next line, and whether that affects C1-33 could not be checked. Criterion 2 is NOT MET: the lock was not reached. Criteria 3 to 5 are NOT MET: not run.
   - **Findings:**
     - one critical: G-1, the lock not reached with eight blocking findings open;
     - four important: G-2, a digit on the next line still matches (criterion 1); G-3, the author's script's SHA-256 not in the checks' before-entries; G-4, the same as R3-B1 to R3-B8; G-5, the CI setup uses the network;
     - one minor: G-6, the draft report (fixed in the final version).

   **Approved.**
3. **The findings.** All are tracked in `docs/backlog/v0.5.24-lock-spec-findings.md` (SHA-256 `f3e5b3159e5be637dd7dfcb5e9aeb128f416171e7b22ae1e5bf94edf4f851556`), each with its file, problem and scenario: R3-B1 to R3-B8 from the lock-spec's round 3, and G-1 to G-6 from the gate, mapped to them. None is applied, and nothing is posted in #59.
   - **R3-B1 to R3-B8, G-1 and G-4:** defects of the bundle at `d89fceab7cbaae578cf67ae87953318610445c19` (its launcher, `effective.py`, `run_c1.py` and `inputs.py`). Any new attempt on this target starts from them and cites v0.5.22, v0.5.23 and v0.5.24 in its pre-registration.
   - **G-2 and G-3:** defects of the revalidation and of its records (the page match across a line break; the script's SHA-256 only in the after-entries). A new attempt starts from them too.
   - **G-5:** the CI setup uses the network, the same as v0.5.22's G3 and v0.5.23's G-6. This is a standing project matter, left to engineering work.
   - **G-6:** fixed in the final report.
   - **B1 to B12 and R2-B1 to R2-B10** (rounds 1 and 2): fixed in `e3f63d7d` and `d89fceab`, each with its before and after evidence in `docs/plans/v0.5.24-lock-spec-review/`; kept as records.

   **Approved.**
4. **Lock not reached** (charter, section 6: at most 3 Codex rounds for the lock-spec; reaching 3 is a stop, never a budget increase). Thread `01a2621c-db16-75d0-a96b-de4e7968cf65` returned `NOT APPROVABLE` in all three rounds:
   - round 1 at `72e6b547`, with 12 blocking findings (B1 to B12);
   - round 2 at `e3f63d7d`, with 10 blocking findings (R2-B1 to R2-B10);
   - round 3 at `d89fceab`, with 8 blocking findings (R3-B1 to R3-B8). Its answer is `docs/plans/v0.5.24-lock-spec-review/r3-answer.md`, SHA-256 `af90ca829612fc170adff4c34f5f806414f320917a782a4b7fa7d1e75928366e`.

   The run log, line 7, records `lock_not_reached` (2026-12-11T01:05:28Z; the line's bytes without the newline, SHA-256 `f5269c2d695a7156e30ef8efb2081ae555cf34b0dbd72f59a906cc82b2a83fb2`).
   - **Not done:**
     - no freeze review;
     - no commit of the `replicate` pack in `src/` or `pyproject.toml` (the PACK-V0524 stop was not reached; the diff stays a patch, `calibration/v0.5.24/replicate-pack.diff`, SHA-256 `60d1c3f860c806f2b5c44d5cbaae924e17aa837e78c24c99a7bfb2edfd711cb8`);
     - no lock and no run (0 of 2 runs);
     - no verdict for C1;
     - no notice in issue #1, no e-mail, no reply period.
   - **Done in the phase:**
     - 3 of 6 checks, all through the launcher: `check-1` (the inputs check), `check-2` (the named revalidation rerun, OPEN-V0524, item 2) and `check-3` (the B8 rerun approved by DECIDE-V0524-R1, item 2). They are counted at their full reservation: 900 of 3,600 CPU-seconds (1.202 s measured) and 150 MB of the 1 GB disk cap. Nothing was downloaded;
     - the planned dependency change (OPEN-V0524, item 3): `filelock` 4.2.4 to 4.3.2 (`950b08ce`). `scripts/ci_evidence.py 6576f16d --level full` passed (run 48654575825) before `main` moved to that commit;
     - the Linux CI fix (`c1b7e264`): one launcher test runs only on Windows, like the others.
   - **Kept as records, for a new attempt:**
     - the bundle at `d89fceab` (`calibration/v0.5.24/`), with the `replicate` pack still a patch;
     - the lock-spec and its three rounds, with the fix tables and the per-case JUnit outcomes;
     - the revalidation records (`check-2`, `check-3`).

   **Approved.**
5. **The revalidation** (criterion 1).
   - **The record:** `check-3` ran once through the launcher, after the B8 fix was committed and pushed (`d7f37577`, `65716bd5`). The result: 54 of 54 rows `unchanged`, none unresolved, none corrected; its CSV is byte for byte `check-2`'s; no expression was evaluated.
   - **The gate's status:** criterion 1 is `UNVERIFIABLE`. The page match still accepts a digit that the extraction puts on the next line, and whether that affects C1-33 could not be checked (G-2). The author's script's SHA-256 is not in the checks' before-entries (G-3).
   - **Limit stated:** `check-1` to `check-3` ran under launchers earlier than the round-2 and round-3 fixes. Their after-entries have no guard record or written-byte count (lock-spec, section 7, "Disclosure").
   - **How it is recorded:** criterion 1 is left unticked. The record is kept as it is, and its limits are stated.

   **Approved.**
6. **The close.** v0.5.24 is closed under the advance rule, case (c), with this label: 'closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 12/10/8 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (page match across a line break, G-2), criteria 2 to 5 not met (2: lock not reached; 3 to 5: not run); revalidation 54 of 54 unchanged (check-3); no verdict for C1; findings tracked in docs/backlog/v0.5.24-lock-spec-findings.md)'. The phase used no v0.5-line battery, so no earlier phase's label is carried. No phase is open after this. **Approved.**
7. **The closing commit:** one commit and one push, with no cap changes. It contains:
   - this comment stored byte for byte as `docs/validation/v0.5.24/close-v0524-body.md`;
   - the review stored unchanged in `docs/gates/v0.5.24-review.md` (the same bytes as `docs/validation/v0.5.24/gate/answer.md`), with:
     - its prompt (`docs/gates/v0.5.24-review-prompt.md`);
     - its record (thread id, prompt and SHA-256);
     - an English translation;
   - `ROADMAP.md`:
     - "Current phase": no phase open;
     - v0.5.24 moved to "Previous phase record" with the label of item 6, criteria 1 to 5 left unticked;
     - a row in "Closed phases";
   - `docs/STATUS.md`: the v0.5.24 line updated to closed, with the label;
   - `tests/test_lane.py`, `tests/test_v0524_c1.py` and the link test, run before the commit.

   **Approved.**