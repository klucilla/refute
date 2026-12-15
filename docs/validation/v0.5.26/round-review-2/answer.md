1 BLOCKING FINDING

The blocking finding concerns the continued exposure to B1 through CI. It does not change the maintainer's decision to close with declared limits, or the assessment of the five exit criteria.

## Findings

**C1. Blocking, code. The prohibited cleanup remains reachable through this round's CI.**

- **Location:** `tests/test_v0526_run.py:989-1004,1016-1026`, `scripts/ci_plan.py:61-78,175-179`, `scripts/ci_shard.py:118-123`, `docs/backlog/v0.5.26-freeze-review-findings.md:17`.
- **Problem:** The XML, CSV, JSON and TXT additions in `4940a98f` prevent the documentation-only classification. A normal push containing that commit selects the fast matrix, whose `rest` shard includes the fixture that executes `git clean -q -ffdx`. In addition, `World.fresh()` recursively deletes directories without establishing that pytest's temporary root is inside the project. Both are covered by `CLAUDE.md:312-315,530-534`.
- **Consequence:** The prohibited operation can recur automatically after the finding was identified. I did not verify hosted execution or establish any loss of files.
- **Smallest fix:** Retain B1 in the backlog, explicitly include its CI exposure and both deletion defects, and require project-contained, guarded fixture allocation and cleanup before subsequent use. This is an extension of B1, not a sixth independent freeze blocker.

**C2. Non-blocking, documentary. The delta conversation is incorrectly attributed to the charter review.**

- **Location:** `docs/validation/v0.5.26/freeze-review/README.md:9-11`, `docs/validation/v0.5.26/errata.md:9-11`.
- **Problem:** The delta resumed `01a27452-c5b6-7cb0-bcb5-ef34465f9fb8`, the scope consultation. The charter review used `01a27465-773e-77f3-a7a2-4ecdc6b2efd5`, as recorded in `docs/plans/v0.5.26-charter-review/README.md:6`. The actual freeze and delta IDs are correct.
- **Smallest fix:** Remove “and of the charter's review” from the index and append a correction to the errata. Preserve the original answers and the decision against repeating the delta.

**C3. Non-blocking, documentary. The report attributes hashes to the wrong evidence inventory.**

- **Location:** `docs/reports/v0.5.26-report.md:31-34`.
- **Problem:** The old `evidence.json` contains ten records and the private transcription. The new inventory adds the old inventory itself, the run log and RERUN-V0525. The twelve historical tool hashes come from the execution before-entries at `96f8ddf4`. See `calibration/v0.5.26/check_bundle.py:109-125`.
- **Smallest fix:** State those three sources separately. All 13 record hashes, 12 historical tool hashes and five carried file hashes reconcile.

**C4. Non-blocking, documentary. The historical G2 disposition is too broad.**

- **Location:** `docs/reports/v0.5.26-report.md:36-38,64`, `calibration/v0.5.26/compare/effective.py:83-90`.
- **Problem:** The historical stale-log reproduction is fixed, and the delta reviewer called G2 closed. B3 subsequently established another route from incomplete execution evidence to `not_run`. The unconditional heading obscures that qualification.
- **Smallest fix:** Say that the seven historical reproductions are closed and explicitly distinguish B3's remaining non-start classification defect.

**C5. Non-blocking, documentary. The backlog does not fully reconcile the reviewers' identifiers and dispositions.**

- **Location:** `docs/backlog/v0.5.26-freeze-review-findings.md:16,26-27,36-38`.
- **Problem:** The delta answer calls its blocker **G1** (`freeze-review/delta-answer.md:26`), while the new records call it D1. Freeze N1 requested a blank-line control as well as documentation. The documentation was added, but I found no dedicated new control. M1 and M2 requested subsequent records that this round substantially supplies.
- **Smallest fix:** Define D1 as the local alias of delta G1, distinguish N1's completed wording from its outstanding control, and mark M1/M2's preservation work as addressed while retaining the stale historical wording as a limitation.

**C6. Non-blocking, documentary. Several operational assertions exceed the supplied evidence.**

- **Location:** `docs/validation/v0.5.26/errata.md:23,25-30`, `docs/reports/v0.5.26-report.md:96`.
- **Problem:** The two JUnit halves establish 181 and 272 passes. They do not establish the cause of memory consumption, the peak process count, the absence of other guard stops or every location in which cleanup ran. The original B1 answer says that no loss of real files was established. The third erratum also lacks the source commit requested by its own header.
- **Smallest fix:** Cite the guard record and source revision where available. Otherwise identify the operational details as reported observations and use “no loss of project files was established.”

**C7. Non-blocking, documentary. The recomputation proposal overstates what it removes and what Git proves.**

- **Location:** `docs/backlog/v0.5.26-freeze-review-findings.md:51-60`.
- **Problem:** D1 originates in `raw_bundle()` in the retained lock check (`check_bundle.py:205-233,302-313`). Removing admission and the recorder alone leaves that access path. Git proves commit ancestry and publication order with the applicable evidence. It cannot establish by itself when an unrecorded execution occurred or whether an earlier attempt failed. `CLAUDE.md:128-130` still requires an append-only execution log.
- **Smallest fix:** Retain the three undecided alternatives, qualify D1 as requiring separate treatment, and distinguish removal of the elaborate recorder from preservation of mandatory execution and order evidence.

## Seven requested checks

1. **Claims and criteria:** Qualified by C2 through C6. Both commit chains, bundle totals, all indexed hashes and sizes, 66 failing then passing cases, seven historical regressions, 453 distinct passing run-test cases and the 32-job CI receipt reconcile. Criteria **1 and 2 met, 3 unmet, 4 and 5 not run**.
2. **Original evidence:** All six prompts and answers match their source files byte for byte. Both CSVs and the evidence receipt match. All three XML transformations are exact. The CI receipt correctly changes from 201 to 200 bytes through line-ending normalization. All 146 CSV/XML case records reconcile.
3. **Mandatory report content:** The literal disclosure, all four earlier labels, comparison-rule timing, F10/F11 and CLOSE-V0525 item 6 acceptance, and the remaining declared limits are present. No C1 paper result is stated.
4. **Proposed label:** Accurate in substance and consistent with the earlier labels, subject to the pending gate verdict. Prefer “no scientific execution” for precision.
5. **Three paths:** All three remain undecided. Path 1 needs the qualifications in C7. Paths 2 and 3 fairly describe their principal costs and risks.
6. **Wording and privacy:** No confirmed-discovery claim, verdict about the author, personal information or user-profile path found in the additions. The preserved project-root paths contain no username.
7. **Other rules:** C1 remains applicable. The two commits change only 18 documentary and evidence files. `src/`, `calibration/` and the tests remain unchanged. The run log is empty, and no lock exists.

**Verification limits:** Offline, read-only review at `bb0f80a3`. I did not run tests or bundle tools, open author files, evaluate manifest expressions, or independently reopen the private transcription. Hosted CI and GitHub state were assessed from the supplied records. No files were changed.