Round 2 of at most 3 in this thread, under Convergent reviews, item 3 (delta round). Answer in English only. Read-only; do not modify files; do not use the network.

- Reviewed commit (round 1): 26b24f925a9581fb0539b05cc510ee1ca22a141e
- Current commit: 904d6aa7b473c5b4183de0cf597d176e0baeec31 (the working directory is a clean clone of it; `git diff 26b24f92 904d6aa7` works there)
- Artifact: `docs/plans/v0.5.24-charter.md` (150 lines at the current commit).
- Open blocking findings: your B1 to B15 of round 1 (stored unchanged in `docs/plans/v0.5.24-charter-review/r1-answer.md`).
- Fix evidence: these are documentary findings about the charter's text, so the evidence is the diff below (Convergent reviews, item 2). The map from each finding to the changed text:

| Finding | Where the charter answers it |
|---|---|
| B1 (`src/` approved after its first commit) | §4 `src/`: its own decision before the first `src/` commit, with Codex's diff review, then on `main` (v0.5.23's shape); §9 (b) has (b1) and (b2) only |
| B2 (dependency change gated too late) | §5: on a branch, full matrix by `workflow_dispatch`, `ci_evidence --level full` on that SHA, then fast-forward; other packages go back to the maintainer; upload times listed |
| B3 (G-6, CI uses the network) | §3: the maintainer's decision in CLOSE-V0523, item 3, quoted; not reopened |
| B4 (revalidation procedure) | §5: the full pipeline, its pinned inputs and its output |
| B5 (`unresolved` row) | §7, criterion 1 |
| B6 (digest test) | §3, R3-1 row |
| B7 (read-once test) | §3, R3-2 row |
| B8 (cache vs author checksum) | §4, Inputs |
| B9 (launch and recovery) | §3, R3-3 and R3-4 rows |
| B10 (CPU ceiling) | §4, the launcher: a Job Object, a wall-clock kill and a kernel user-time limit; §3, R3-5 row |
| B11 (disk cap) | §4, the launcher: a 50 MB bound per execution and a reservation before each start; §3, R3-5 row |
| B12 (zero downloads) | §4, the launcher and the entry-point inventory; §3, R3-7 row |
| B13 (interpreter; G-2; G-8) | §3, the R3-8, G-2 and G-8 rows |
| B14 (run before the lock commit) | §9 (b1), the check before (b2); §7, criterion 2 |
| B15 (delivery; gate access; close) | §7, criterion 5 and the line after it; §10, Release; §11 (iii) |

Notes on two findings:
- B3 (G-6): Working mode (v0.3), item 2, says decisions the maintainer already took are not reopened with Codex; Codex only checks their implementation. The maintainer's close comment CLOSE-V0523, item 3, stored byte for byte at `docs/validation/v0.5.23/close-v0523-body.md` (line 26), records: "G-6: the CI setup uses the network, the same as v0.5.22's G3. This is a standing project matter, left to engineering work." (also `docs/validation/v0.5.22/close-v0522-body.md`, line 19). Every earlier lock used the same CI under `scripts/ci_evidence.py --level full`. Check whether the charter implements that decision correctly; if you still consider it blocking, say so explicitly, so the maintainer decides under Convergent reviews, item 2.
- B10 to B12: the launcher is outside the tool and uses a Windows Job Object through `ctypes` (standard library; the project already does so in `src/refute/packs/ml/sandbox.py`); no Administrator step and no new dependency. Fixture detail goes to the lock-spec (your N2).

Blocking criterion, Convergent reviews, item 1, quoted exactly:

> 1. **Blocking findings.** A finding blocks if it identifies an established breach, a missing
>    prerequisite, missing, invalid or unverifiable required evidence, or a concrete, plausible
>    scenario in which the artifact as written would produce a wrong verdict or criterion status or
>    breach an applicable rule. Identify the relevant state, step and consequence where needed to
>    establish the finding. Charter and lock-spec review prompts quote this item.

Scope of this round: the fixes, the diff and the unchanged text the diff interacts with. A newly identified blocker outside the diff must still be reported if it affects an approval or step.

Output format:
- Verdict on the first line: `APPROVABLE` or `NOT APPROVABLE`.
- Then a status line for each of B1 to B15: `resolved` or `open`, with one sentence; for `open`, the smallest edit.
- Then any new blocking findings (C1, C2, ...), each with section and lines, the state, step and consequence, and the smallest edit.
- Then non-blocking findings (N5, N6, ...), one or two lines each.

The full diff of the charter, 26b24f92..904d6aa7:

```diff
diff --git a/docs/plans/v0.5.24-charter.md b/docs/plans/v0.5.24-charter.md
index 69664ccf..30fca8a7 100644
--- a/docs/plans/v0.5.24-charter.md
+++ b/docs/plans/v0.5.24-charter.md
@@ -6,12 +6,11 @@
 > Otherwise as v0.5.23 ([charter at `5f903916`](https://github.com/klucilla/refute/blob/5f903916a5da393ab786e605b31182d48cef4d6e/docs/plans/v0.5.23-charter.md)).
 
 ## 1. Question and verdict
-Do the preprint's printed numbers agree with the author's published output files? **C1** is the 54
-checks of the author's `check_paper_numbers.py` at the pin, one manifest row each, read or computed from
-the pinned files (or the script's literals), compared with the printed text exactly after rounding to
-the printed digits, or as inside a printed range. One paper verdict: `REPRODUCED`, `NOT_REPRODUCED`,
-`NOT_REPRODUCIBLE` or `INCONCLUSIVE` (Refute's side); no `FRAGILE`. Nothing recomputed from Gaia, no
-re-run search, no claim that the outputs are correct; no code of the author runs.
+Do the preprint's printed numbers agree with the author's published output files? **C1**: the 54 checks
+of the author's `check_paper_numbers.py` at the pin, one manifest row each, from the pinned files (or the
+script's literals), compared exactly with the printed text after rounding to its digits, or as inside a
+printed range. One verdict: `REPRODUCED`, `NOT_REPRODUCED`, `NOT_REPRODUCIBLE` or `INCONCLUSIVE` (Refute's side);
+no `FRAGILE`. Nothing recomputed from Gaia, no claim the outputs are correct; no author code runs.
 
 ## 2. Target and the earlier attempts (cited, Process diet 2, item 4)
 - **Target:** [ipaulsmith/tyc7188-gaia-dr4-search](https://github.com/ipaulsmith/tyc7188-gaia-dr4-search)
@@ -25,126 +24,127 @@ re-run search, no claim that the outputs are correct; no code of the author runs
   findings in [`docs/backlog/v0.5.23-lock-spec-findings.md`](../backlog/v0.5.23-lock-spec-findings.md). No verdict in either.
 
 ## 3. What this attempt corrects
-`calibration/v0.5.24/` starts from `calibration/v0.5.23/` at `0c3dadea`, reduced (section 4). Evidence
-(Convergent reviews, item 2; offline synthetic fixtures; JUnit counts): **T**, a test failing for the
-stated reason at `0c3dadea` and passing on the new code; **R**, records that the component is absent at
-the freeze commit, with a test of what replaces it.
+`calibration/v0.5.24/` starts from `calibration/v0.5.23/` at `0c3dadea`, reduced. Evidence (Convergent
+reviews, item 2; offline synthetic fixtures, detailed in the lock-spec; JUnit counts): **T**, a test that
+fails for the stated reason at `0c3dadea` and passes after; **R**, records of the component's absence.
 
 | Finding | Fix | Evidence |
 |---|---|---|
-| R3-6, G-1 (C1-33's exponent sign) | revalidation matching keeps every minus sign (`-`, `−`, `⁻`) and compares signed mantissa and exponent | T: page `8 × 10⁵` against excerpt `8 × 10⁻⁵` does not match; then the rerun of section 5 |
-| R3-1, G-3 (digest inventory) | criterion 3 needs the pinned SHA-256 of every file C1 reads (list fixed before the lock), each equal; a missing, `null` or different one leaves it unmet and the outcome `INCONCLUSIVE` | T: an entry deleted; a `null` digest |
-| R3-2, G-3 (bytes checked vs evaluated) | each input is read once into memory from the pinned git objects, SHA-1 recomputed and SHA-256 checked, and C1 evaluates that buffer | T: a reader that returns other bytes on a second read changes nothing |
-| R3-3, G-4 (refusal before any run) | no run started gives "not run", no verdict; `INCONCLUSIVE` only after a run started under (b2) | T: the disposition with no start record |
-| R3-4, G-5 (torn ledger line) | ledger removed; the run-log checker stops on a malformed line | R: no `budget.py`; test: a torn line fails the check |
-| R3-5, G-5 (sampled disk, interrupted bound) | polling removed; caps recorded from outside (section 4) | R: no polling code; test: every file created in a synthetic run still exists at the end |
-| R3-7, G-7 (bytes counted twice) | no byte counter; downloads 0 by construction | R: no download path; test: no network module imported, git with `protocol.allow=never` |
-| R3-8, G-7 (implicit interpreter) | the launcher command names `.venv\Scripts\python.exe -I -B` | T: a test reads the lock-spec's command |
-| G-2 (lock not reached); G-8 (an answer in Portuguese) | Convergent reviews; every prompt asks for English, answers stored unchanged | R: this phase's review records |
+| R3-6, G-1 (C1-33's exponent sign) | revalidation matching keeps every minus sign (`-`, `−`, `⁻`); signed mantissa and exponent compared | T: manifest and script literal fixed, page `8 × 10⁵`: C1-33 is `unresolved`; then the rerun of section 5 |
+| R3-1, G-3 (digest inventory) | criterion 3 needs the exact 54 row IDs and the pinned SHA-256 of every input and output in the list fixed before the lock | T: a started run with valid output and a deleted entry, a `null` or a wrong digest: criterion 3 unmet and effective outcome `INCONCLUSIVE` |
+| R3-2, G-3 (bytes checked vs evaluated) | each input is read once into memory from the pinned objects, verified, and that one buffer feeds evaluation and provenance | T: a reader serving pinned bytes, then other valid bytes, then pinned bytes: value and digest come from the verified buffer |
+| R3-3, G-4 (refusal before any run) | "not run" without a launch; `INCONCLUSIVE` only for a launched run | T: a pre-launch refusal (not run, retry allowed) and a launched run with no output (`INCONCLUSIVE`, rerun of section 8) |
+| R3-4, G-5 (torn line) | ledger removed; the launcher validates the run log before any append or launch | R: no `budget.py`; T: a torn tail is kept byte for byte and blocks the next launch |
+| R3-5, G-5 (sampled disk, interrupted bound) | caps enforced and recorded from outside (section 4) | R: no polling code; T: the launcher's kill of a job with a child, and its refusal of a start above the disk reservation |
+| R3-7, G-7 (bytes counted twice) | no byte counter; no network path (section 4) | R: no download path; T: a missing PDF and a missing object in a synthetic partial clone fail closed, with no fetch |
+| R3-8, G-7 (implicit interpreter) | the launcher's inner command is `.venv\Scripts\python.exe -I -B` followed by the entry point | T: the launcher builds exactly that argument list |
+| G-2 (lock not reached) | Convergent reviews | R: the freeze verdict, the verified SHA and the lock commit, or the stop record if not reached |
+| G-8 (an answer in Portuguese) | charter, lock-spec and freeze prompts ask for English; the gate keeps its protocol | R: the stored prompts and answers |
+
+**G-6** (CI setup uses the network): the maintainer's decision in CLOSE-V0523, item 3 (and CLOSE-V0522,
+G3), "a standing project matter, left to engineering work"; this phase uses CI under it, not reopened.
 
 ## 4. Scope, inputs and the reduced tool
-- **Exposure and authority:** as OPEN-V0523, item 0, branch (a), re-approved as choice (0); every
-  verdict and report carries the disclosure "the author's files were read before the lock (v0.5.22,
-  block GA); the checks and printed values are the author's".
-- **Inputs:** only the pinned commit's objects in `.cache/v0522/inputs/repo` and, for the revalidation
-  only, `.cache/v0522/inputs/pdf/tyc7188.pdf`; a failed input check stops the work (no download is
-  planned; this replaces v0.5.23's choice (iv), the preprint from Zenodo). Each file C1 reads is bound
-  to the pin by its git SHA-1, recomputed from the objects; its SHA-256, computed from those bytes, is
-  fixed in the bundle's input list before the lock and must agree with `SHA256SUMS` where that lists
-  the file. Computing them is a counted check.
-- **The tool keeps only what the rules require:** the pinned, hash-checked inputs; the C1 comparator
-  and its verdict table; the run log, before and after; atomic outputs (written once to a new name,
-  then renamed); the embargo. Removed: `budget.py`, any measurement inside the harness, the download
-  path, the tree's export to disk. G-6 (the CI setup uses the network) stays tracked, out of scope.
-- **Caps recorded from outside, in the run log** (Convergent reviews, item 5). **CPU-h:** each
-  execution's process tree runs on one CPU (affinity mask CPU 8), BelowNormal, so its CPU time is at
-  most its wall time; a launcher outside the tool ends it by its own PID at a wall-clock limit of **5
-  minutes** per check and **20 minutes** per run. The limits sum to 4 × 5 + 2 × 20 = 60 minutes,
-  so 1 CPU-h holds by construction; an execution with no recorded end counts its full limit.
-  **Downloads:** **0 bytes** by construction (no network path; section 3), recorded with the reason;
-  this replaces "bytes recorded from outside", as nothing is downloaded. **Peak disk:** nothing under
-  `.cache/v0524/` is deleted, truncated or overwritten in the phase, so its size after each step
-  (sealed copies included), recorded in the after-entry, bounds the peak.
+- **Exposure and authority:** OPEN-V0523, item 0, branch (a), re-approved as choice (0), with its
+  disclosure "the author's files were read before the lock (v0.5.22, block GA); the checks and printed
+  values are the author's" in every verdict and report.
+- **Inputs:** only the pinned commit's objects in `.cache/v0522/inputs/repo` and, for the revalidation,
+  `.cache/v0522/inputs/pdf/tyc7188.pdf`; nothing is downloaded (this replaces v0.5.23's choice (iv)).
+  Each file C1 reads is bound to the pin by its git SHA-1, recomputed from the objects; its SHA-256 is
+  fixed in the bundle's input list before the lock. A missing or invalid cached object stops the work
+  before any execution. A blob that matches its object but not a line of the author's pinned
+  `SHA256SUMS` is a result, kept for the locked verdict table, not an input failure.
+- **The tool keeps only what the rules require:** hash-checked inputs, the C1 comparator and verdict
+  table, the run log before and after, atomic outputs (new name, then rename), the embargo. Removed:
+  `budget.py`, any in-harness measurement, the download path, the tree's export. Its entry points
+  (revalidation, input check, run), inventoried in the lock-spec, start only through the launcher.
+- **The launcher, outside the tool,** runs each execution in a Windows Job Object (no breakaway; killed
+  when its handle closes, also on the launcher's loss) on CPU 8, BelowNormal, `TEMP`/`TMP` in its folder,
+  proxies on a closed local port, git with `protocol.allow=never` and `GIT_NO_LAZY_FETCH=1`; it records:
+  **CPU-h:** the job's user and kernel time from its accounting; a wall-clock kill and a kernel user-time
+  limit end it at **5 minutes** per check, **15** per run (6 × 5 + 2 × 15 = 60 minutes). **Downloads:**
+  **0 bytes** by construction (no network path; section 3). **Peak disk:** the tool writes only through
+  its atomic writer, at most **50 MB** per execution; the launcher starts nothing unless the size of
+  `.cache/v0524/` plus 50 MB fits the cap, and records that size after. With no after-entry, an
+  execution counts its full limits.
 - **Where:** locally (CPUs 8 to 31, BelowNormal), no GitHub Actions; raw files and Gaia rows stay in
   `.cache/v0524/`, never in git or public text.
-- **The lock and `src/`:** `refute lock`/`verify` need the `replicate` pack (v0.5.23's diff, adapted) in
-  `src/` and `pyproject.toml` (an entry point, no dependency change), committed only on the branch
-  `v0.5.24-freeze` with the bundle, so the freeze review sees one exact commit; nothing in `src/` reaches
-  `main` before (b0), this charter's `src/` stop (Process diet 2, item 2). `main` does not move between
-  the freeze commit and (b0): the input check, revalidation and dependency change come before it; the
-  freeze review's records stay in `.cache/v0524/` until the lock commit.
+- **`src/`:** `refute lock`/`verify` need the `replicate` pack (v0.5.23's diff, adapted) in `src/` and
+  `pyproject.toml` (an entry point, no dependency change). As in v0.5.23, it is its own decision, with
+  Codex's review of the diff attached, before the first `src/` commit (Process diet 2, item 2); it then
+  lands on `main` directly, and the freeze review reads that commit of `main`.
 
 ## 5. Named rerun and planned dependency change (both before the lock)
-- **The revalidation rerun.** The 54 rows were revalidated in v0.5.23 (54 unchanged); redoing it is a
-  rerun (Process diet 2, item 4). **Reason:** G-1/R3-6. **Procedure:** the corrected `check_rows.py`,
-  once, on the cached preprint and the manifest of block GA; no expression evaluated; all 54 row IDs
-  stay expected; a row changes only to match the printed text, with its reason. **Trigger:** the
-  opening. It counts as one of the 4 checks of section 6.
-- **The dependency change.** `filelock` 4.2.4 to >= 4.3.0 in `uv.lock` (it enters only through
-  pre-commit, via `virtualenv` and `python-discovery`). **Reason:** 30 open Dependabot alerts, all
-  `filelock` (GHSA), first patched in 4.3.0 (one in 4.2.12), read 2026-12-10; PyPI upload of 4.3.0:
-  2026-11-22 (read 2026-12-10). **How:** `uv lock --upgrade-package filelock` under `exclude-newer =
-  "7 days"`; only `filelock` changes, and the commit lists anything uv must move with it;
-  `pyproject.toml` and the ruff hook version unchanged; before the freeze commit, with
-  `scripts/ci_evidence.py <sha> --level full` on that commit. A resolution below 4.3.0, or any other
-  package moved beyond what must follow, is a stop. Dependabot security and version updates stay off.
+- **The revalidation rerun** (Process diet 2, item 4; v0.5.23 had 54 unchanged). **Reason:** G-1/R3-6.
+  **Procedure:** once, by the launcher, after the sign test passes and the inputs check: `pdf_pages.py`
+  takes the page text of the cached preprint; the corrected `check_rows.py` compares it with the
+  manifest `calibration/v0.5.22/c1_manifest.csv` and the author's `check_paper_numbers.py` from the
+  pinned objects, writing `calibration/v0.5.24/revalidation/revalidation.csv`; scripts and inputs by
+  SHA-256 in the before-entry; no expression evaluated; all 54 IDs expected; a row changes only to
+  match the printed text, with its reason. **Trigger:** the opening. It is one of section 6's checks.
+- **The dependency change:** `filelock` 4.2.4 to >= 4.3.0 in `uv.lock` (only via pre-commit's
+  `virtualenv` and `python-discovery`). **Reason:** 30 open Dependabot alerts, all `filelock` (GHSA),
+  patched in 4.3.0; 4.3.0 uploaded to PyPI 2026-11-22 (both read 2026-12-10). **How:** on a branch,
+  `uv lock --upgrade-package filelock` under `exclude-newer = "7 days"`; the commit lists each package
+  moved with its upload time; `pyproject.toml` and the ruff hook unchanged; `workflow_dispatch` runs the
+  full matrix on that commit; `scripts/ci_evidence.py <sha> --level full` passes; `main` fast-forwards to
+  it. Another package moved goes back to the maintainer, listed; below 4.3.0 is a stop. Dependabot
+  security and version updates stay off.
 
 ## 6. Caps
 - **Agent blocks:** at most **4** to the close (gate outside). **Codex:** at most **3 rounds** each for
   charter and lock-spec; reaching 3 is a stop. Freeze review, gate and standing reviews are outside.
 - **Scientific executions** (each invocation reading the author's files, failed or abandoned): at most
-  **4 checks** (the revalidation and input checks) and **2 runs**; in all **1 CPU-h**, **0.2 GB**
+  **6 checks** (the revalidation and input checks) and **2 runs**; in all **1 CPU-h**, **0.2 GB**
   downloads, **1 GB** peak disk.
 - **Time box:** **7 days** from the approval (ROADMAP.md, "How phases work", item 3). Caps rise only by
   the maintainer's line in #218, before the work.
 
 ## 7. Exit criteria (each assessed on its own)
-1. **The manifest revalidated** under section 5: all 54 rows with an outcome. Unmet: the unresolved
-   rows recorded; no lock; the phase closes with limits.
-2. **Locked before running:** the bundle frozen and locked, in an order git proves, after the freeze
-   review with every known blocking finding resolved. Unmet: C1 and criteria 3 to 5 "not run", no
-   verdict; the phase closes with limits, with no notice and no reply period.
-3. **Run under the lock:** complete C1 output and provenance (R3-1). Unmet after a run started under
-   (b2): `INCONCLUSIVE`, unless the rerun of section 8 completes; no run started: "not run".
+1. **The manifest revalidated** under section 5: exactly the 54 expected IDs, each `unchanged` or
+   corrected with its evidence and reason. Any `unresolved` row: unmet, and (b1) stays stopped.
+2. **Locked before running:** freeze review with every known blocking finding resolved, then a pushed
+   lock commit whose order git proves. Unmet: C1 and criteria 3 to 5 "not run", no verdict.
+3. **Run under the lock:** complete C1 output and provenance (R3-1). Unmet after a launched run:
+   `INCONCLUSIVE`, unless the rerun of section 8 completes; no launch: "not run".
 4. **A verdict for C1** under the lock-spec's table, with coverage (completed of 54; "k of K inputs
    checked"). Unmet: the reason and the available coverage recorded.
-5. **The result goes to the author first:** the notice in issue #1, then the e-mail, before any public
-   text. Unmet: recorded, and the result stays sealed (section 10).
+5. **The result goes to the author first:** the notice in issue #1, then the e-mail, with its delivery
+   recorded, before any public text. Unmet: recorded, and the result stays sealed (section 10).
+Unmet criteria: failed targets recorded; the close waits for the maintainer under the advance rule.
 
 ## 8. The run and its one rerun
-The locked comparator runs offline on the pinned objects in a fresh folder under `.cache/v0524/`. If it
-emits no output and its log shows a Refute-side cause (killed at the limit, restart, disk full), it runs
-once more on the same inputs in a fresh folder, citing the first run's log entry; no other rerun.
+The locked comparator runs offline on the pinned objects in a fresh folder under `.cache/v0524/`. If a
+launched run emits no output for a Refute-side cause in its log (killed at the limit, restart, disk
+full), it runs once more on the same inputs in a fresh folder, citing that entry; no other rerun.
 
-## 9. Stops (three, besides the standing ones and a dependency change beyond section 5)
+## 9. Stops (three, plus standing ones, the `src/` decision and any dependency change beyond section 5)
 - **(a) Opening:** separate approvals of this charter (commit, SHA-256), the rerun and the dependency
   change of section 5, the choices of section 11 and the caps; the opening commit links it from ROADMAP.
-- **(b) Lock:** one #218 comment with three separate approvals, after criterion 1 is met and the freeze
-  review of the exact commit of `v0.5.24-freeze` has every known blocking finding resolved. **(b0) The
-  `src/` pack:** that exact commit lands on `main` by fast-forward. *Check before (b1):* `main`'s tip is
-  the reviewed SHA and `scripts/ci_evidence.py <sha> --level full` passes. **(b1) The lock.** *Check
-  before (b2):* `refute verify` `PASS`, every bundle file equal to its locked SHA-256, the input check
-  `PASS`. **(b2) The run** of section 8. A failed check returns the stop to the maintainer.
+- **(b) Lock:** one #218 comment with two separate approvals, after criterion 1 is met and the freeze
+  review of the exact commit of `main` has every known blocking finding resolved, with
+  `scripts/ci_evidence.py <sha> --level full` passing on it. **(b1) The lock**, as a pushed lock
+  commit. *Check before (b2):* that commit's SHA is recorded and the frozen commit is its parent;
+  `refute verify` `PASS`; every bundle file equal to its locked SHA-256; the input check `PASS`.
+  **(b2) The run** of section 8. A failed check returns the stop to the maintainer.
 - **(c) Close:** separate approvals of the notice and e-mail (if a result exists), then of the report,
   gate record and other public text, each when section 10 allows it.
 
 ## 10. Reviews, records, embargo and reply
-- **Reviews:** charter and lock-spec, one Codex thread each; the freeze review, fresh and read-only on
-  the commit to be locked, with its one fix-and-verify round; the gate, fresh, on the report's commit.
+- **Reviews:** charter, lock-spec: a Codex thread each; freeze (one fix round), gate: fresh, read-only.
 - **Run log:** `docs/validation/v0.5.24/run-log.jsonl`, append-only: before each execution its question,
-  inputs, choices and machine time; after it, the external cap record, provenance, coverage, outcome.
-- **Embargo,** from the run to the release, whatever the verdict: the public repository carries the
-  before-entries and, for later records, only their SHA-256; the rest stays in `.cache/v0524/` and on
-  the Drive (SHA-256 manifest, checked). **Release,** after a recorded delivery of the e-mail, when the
-  verdict is `REPRODUCED` or 14 days have passed: the full entries, `docs/reports/v0.5.24-report.md`,
-  the gate record and the verdict, each approved. Before it, only a limits report and gate record that
-  cite sealed records by SHA-256.
+  inputs, choices and machine time; after it, the launcher's cap record, provenance, coverage, outcome.
+- **Embargo,** from the run to the release, whatever the verdict: git holds the before-entries and
+  only SHA-256 values of later records; the rest stays in `.cache/v0524/` and on the Drive (checked
+  manifest). **Release,** after the recorded delivery: at once if `REPRODUCED`, else 14 days later: the full entries,
+  the report `docs/reports/v0.5.24-report.md`, the gate record, the verdict, each approved. The gate reads
+  the sealed records read-only in `.cache/v0524/`.
 
 ## 11. Choices at opening (each approved on its own in OPEN-V0524), and what is out of scope
-(0) The authority for a C1 verdict on the exposed files: branch (a), as in OPEN-V0523, item 0.
-(i) The manifest of block GA, reused after the rerun of section 5. (ii) A neutral notice in issue #1,
-then the result by e-mail, both posted and sent by the maintainer. (iii) A reply period of **14 days**
-if the verdict is not `REPRODUCED`. (iv) Inputs from the existing cache only; no download. (v) The
-embargo of section 10. (vi) The freeze review and the gate in fresh, separate conversations.
-**Out of scope:** C2 to C5, the census, the author's code, Gaia queries, containers, encryption, the
-group's nature, v0.5.22's open findings (tracked), #224, Part B, v0.6, releases, Zenodo, the lanes.
+(0) Authority for a C1 verdict on the exposed files: branch (a), as OPEN-V0523, item 0. (i) The
+manifest of block GA, reused after section 5's rerun. (ii) A neutral notice in issue #1, then the
+result by e-mail, both by the maintainer. (iii) A reply period of **14 days** from the recorded delivery
+if not `REPRODUCED`. (iv) Inputs from the existing cache only. (v) The embargo of section 10. (vi) The
+freeze review and the gate in fresh, separate conversations. **Out of scope:** C2 to C5, the census,
+the author's code, Gaia queries, containers, encryption, the group's nature, G-6, v0.5.22's open
+findings (tracked), #224, Part B, v0.6, releases, Zenodo, the lanes.
```
