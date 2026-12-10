Round 3 of at most 3 in this thread, under Convergent reviews, item 3 (delta round). This is the last round of the charter's budget; reaching it is a stop. Answer in English only. Read-only; do not modify files; do not use the network.

- Reviewed commit (round 2): 904d6aa7b473c5b4183de0cf597d176e0baeec31
- Current commit: e50bdfa288be309cb2dc11a361c0646a98d41799 (the working directory is a clean clone of it; `git diff 904d6aa7 e50bdfa2` works there)
- Artifact: `docs/plans/v0.5.24-charter.md` (150 lines at the current commit).
- Open blocking findings: your B3, B6, B10, B11, B12, B13 and C1 to C4 of round 2 (`docs/plans/v0.5.24-charter-review/r2-answer.md`).
- Fix evidence: documentary findings about the charter's text, so the evidence is the diff below (Convergent reviews, item 2). The map:

| Finding | Where the charter answers it |
|---|---|
| B3 (G-6) | §3: G-6 stays with engineering (CLOSE-V0523, item 3); whether the full-CI gates may rely on that CI is the maintainer's decision under Convergent reviews, item 2, at the opening, and without it those steps stay stopped; §9 (a) |
| B6 (outputs not hashable at the freeze) | §3, R3-1 row: input digests and expected output names fixed before the lock; output digests recorded and re-verified at the run |
| B10 (kernel time; stalled watchdog) | §4, the launcher: each execution counts the wall time from its start to the verification that its job is gone (one CPU, so user plus kernel time is at most wall time), or its full limit if larger; no start until the previous one is counted |
| B11 (writes outside the reservation) | §4, the launcher: each execution writes only in its own folder under `.cache/v0524/`; the reservation is held until the size after is recorded; records, sealed copies and copies into git count; §5, the CSV is copied out afterwards |
| B12 (a UNC alternate bypasses proxy and git settings) | §4, the launcher refuses non-local input and object paths, alternates included; §3, R3-7 row (the missing-object test kept as a control) |
| B13 (R3-8 evidence) | §3, R3-8 row: the exact invocation as documentary evidence, and a separate test of the new launcher |
| C1 (freeze SHA checked too late) | §9 (b1): clean checkout at the approved SHA; the lock's recorded commit and the lock commit's parent checked before the push |
| C2 (close path without a delivery) | §10: a limits report and gate record citing sealed records by SHA-256, each approved, before the release or with no lock or delivery |
| C3 (the locked rerun's approval) | §8 and §9 (b3): its own approval, on the same lock and inputs, only on the recorded trigger |
| C4 (a failed input check) | §4, Inputs: it counts as an execution and stops the next scientific step |
| N5, N6 | §5 (each artifact's upload time); §8 (the rerun's public before-entry cites the first by SHA-256) |

On B3: you asked that the maintainer resolve the affected CI gates under Convergent reviews, item 2. The charter now makes that the maintainer's own decision at the opening (OPEN-V0524), with the affected steps stopped without it. Say whether that implements your request; if B3 still blocks, say what text would.

Blocking criterion, Convergent reviews, item 1, quoted exactly:

> 1. **Blocking findings.** A finding blocks if it identifies an established breach, a missing
>    prerequisite, missing, invalid or unverifiable required evidence, or a concrete, plausible
>    scenario in which the artifact as written would produce a wrong verdict or criterion status or
>    breach an applicable rule. Identify the relevant state, step and consequence where needed to
>    establish the finding. Charter and lock-spec review prompts quote this item.

Scope of this round: the fixes, the diff and the unchanged text the diff interacts with. A newly identified blocker outside the diff must still be reported if it affects an approval or step. Blockers that affect only a later step (the lock-spec, the freeze) may be marked as such.

Output format:
- Verdict on the first line: `APPROVABLE` or `NOT APPROVABLE`.
- A status line for each open finding (B3, B6, B10 to B13, C1 to C4): `resolved` or `open`, one sentence; for `open`, the smallest edit.
- New blocking findings (D1, D2, ...), each with section and lines, state, step and consequence, smallest edit, and whether it affects only a later step.
- Non-blocking findings (N7, ...), one or two lines each.

The full diff of the charter, 904d6aa7..e50bdfa2:

```diff
diff --git a/docs/plans/v0.5.24-charter.md b/docs/plans/v0.5.24-charter.md
index 30fca8a7..394b0581 100644
--- a/docs/plans/v0.5.24-charter.md
+++ b/docs/plans/v0.5.24-charter.md
@@ -31,44 +31,45 @@ fails for the stated reason at `0c3dadea` and passes after; **R**, records of th
 | Finding | Fix | Evidence |
 |---|---|---|
 | R3-6, G-1 (C1-33's exponent sign) | revalidation matching keeps every minus sign (`-`, `−`, `⁻`); signed mantissa and exponent compared | T: manifest and script literal fixed, page `8 × 10⁵`: C1-33 is `unresolved`; then the rerun of section 5 |
-| R3-1, G-3 (digest inventory) | criterion 3 needs the exact 54 row IDs and the pinned SHA-256 of every input and output in the list fixed before the lock | T: a started run with valid output and a deleted entry, a `null` or a wrong digest: criterion 3 unmet and effective outcome `INCONCLUSIVE` |
+| R3-1, G-3 (digest inventory) | criterion 3 needs the exact 54 row IDs, the SHA-256 of every input as fixed before the lock, and every expected output (names fixed before the lock) with its SHA-256 recorded and re-verified at the run | T: a started run with valid output and a deleted entry, a `null` or a wrong digest: criterion 3 unmet and effective outcome `INCONCLUSIVE` |
 | R3-2, G-3 (bytes checked vs evaluated) | each input is read once into memory from the pinned objects, verified, and that one buffer feeds evaluation and provenance | T: a reader serving pinned bytes, then other valid bytes, then pinned bytes: value and digest come from the verified buffer |
 | R3-3, G-4 (refusal before any run) | "not run" without a launch; `INCONCLUSIVE` only for a launched run | T: a pre-launch refusal (not run, retry allowed) and a launched run with no output (`INCONCLUSIVE`, rerun of section 8) |
 | R3-4, G-5 (torn line) | ledger removed; the launcher validates the run log before any append or launch | R: no `budget.py`; T: a torn tail is kept byte for byte and blocks the next launch |
 | R3-5, G-5 (sampled disk, interrupted bound) | caps enforced and recorded from outside (section 4) | R: no polling code; T: the launcher's kill of a job with a child, and its refusal of a start above the disk reservation |
-| R3-7, G-7 (bytes counted twice) | no byte counter; no network path (section 4) | R: no download path; T: a missing PDF and a missing object in a synthetic partial clone fail closed, with no fetch |
-| R3-8, G-7 (implicit interpreter) | the launcher's inner command is `.venv\Scripts\python.exe -I -B` followed by the entry point | T: the launcher builds exactly that argument list |
+| R3-7, G-7 (bytes counted twice) | no byte counter; no network path (section 4) | R: no download path; T: a UNC alternate or remote object path is refused before launch; a missing PDF and (kept as a control) a missing object fail closed |
+| R3-8, G-7 (implicit interpreter) | the launcher's inner command is `.venv\Scripts\python.exe -I -B` followed by the entry point | R: the exact invocation in the lock-spec; a separate test that the new launcher builds exactly that list |
 | G-2 (lock not reached) | Convergent reviews | R: the freeze verdict, the verified SHA and the lock commit, or the stop record if not reached |
 | G-8 (an answer in Portuguese) | charter, lock-spec and freeze prompts ask for English; the gate keeps its protocol | R: the stored prompts and answers |
 
-**G-6** (CI setup uses the network): the maintainer's decision in CLOSE-V0523, item 3 (and CLOSE-V0522,
-G3), "a standing project matter, left to engineering work"; this phase uses CI under it, not reopened.
+**G-6** (CI setup uses the network): left to engineering work by CLOSE-V0523, item 3 (and CLOSE-V0522,
+G3). Whether the full-CI gates of sections 5 and 9 may rely on that CI is the maintainer's decision under
+Convergent reviews, item 2, at the opening (OPEN-V0524); without it, those steps stay stopped.
 
 ## 4. Scope, inputs and the reduced tool
-- **Exposure and authority:** OPEN-V0523, item 0, branch (a), re-approved as choice (0), with its
-  disclosure "the author's files were read before the lock (v0.5.22, block GA); the checks and printed
-  values are the author's" in every verdict and report.
+- **Exposure and authority:** OPEN-V0523, item 0, branch (a), re-approved as choice (0); verdict and report
+  say "the author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the author's".
 - **Inputs:** only the pinned commit's objects in `.cache/v0522/inputs/repo` and, for the revalidation,
   `.cache/v0522/inputs/pdf/tyc7188.pdf`; nothing is downloaded (this replaces v0.5.23's choice (iv)).
   Each file C1 reads is bound to the pin by its git SHA-1, recomputed from the objects; its SHA-256 is
-  fixed in the bundle's input list before the lock. A missing or invalid cached object stops the work
-  before any execution. A blob that matches its object but not a line of the author's pinned
-  `SHA256SUMS` is a result, kept for the locked verdict table, not an input failure.
+  fixed in the bundle's input list before the lock. A check that finds a missing or invalid cached
+  object counts as an execution and stops the next scientific step. A blob matching its object but not
+  the author's pinned `SHA256SUMS` is a result for the locked verdict table, not an input failure.
 - **The tool keeps only what the rules require:** hash-checked inputs, the C1 comparator and verdict
   table, the run log before and after, atomic outputs (new name, then rename), the embargo. Removed:
   `budget.py`, any in-harness measurement, the download path, the tree's export. Its entry points
   (revalidation, input check, run), inventoried in the lock-spec, start only through the launcher.
 - **The launcher, outside the tool,** runs each execution in a Windows Job Object (no breakaway; killed
   when its handle closes, also on the launcher's loss) on CPU 8, BelowNormal, `TEMP`/`TMP` in its folder,
-  proxies on a closed local port, git with `protocol.allow=never` and `GIT_NO_LAZY_FETCH=1`; it records:
-  **CPU-h:** the job's user and kernel time from its accounting; a wall-clock kill and a kernel user-time
-  limit end it at **5 minutes** per check, **15** per run (6 × 5 + 2 × 15 = 60 minutes). **Downloads:**
-  **0 bytes** by construction (no network path; section 3). **Peak disk:** the tool writes only through
-  its atomic writer, at most **50 MB** per execution; the launcher starts nothing unless the size of
-  `.cache/v0524/` plus 50 MB fits the cap, and records that size after. With no after-entry, an
-  execution counts its full limits.
-- **Where:** locally (CPUs 8 to 31, BelowNormal), no GitHub Actions; raw files and Gaia rows stay in
-  `.cache/v0524/`, never in git or public text.
+  proxies on a closed local port, git with `protocol.allow=never` and `GIT_NO_LAZY_FETCH=1`. Before a
+  start it refuses any input or object path (alternates included) that does not resolve to a local drive.
+  **CPU-h:** a wall-clock kill and a kernel user-time limit end a job at **5 minutes** per check, **15**
+  per run (6 × 5 + 2 × 15 = 60). On one CPU, user plus kernel time is at most wall time, so each
+  execution counts the wall time from its start to the launcher's verification that its job is gone
+  (or its full limit, if larger); no start until the previous one is counted. **Downloads:** **0 bytes**
+  by construction (section 3). **Peak disk:** each execution writes only in its own folder under
+  `.cache/v0524/`, at most **50 MB**; the launcher reserves 50 MB against the cap before a start and
+  holds it until it records the size after. Launcher records, sealed copies and copies into git count.
+- **Where:** locally, no GitHub Actions; raw files and Gaia rows never enter git or public text.
 - **`src/`:** `refute lock`/`verify` need the `replicate` pack (v0.5.23's diff, adapted) in `src/` and
   `pyproject.toml` (an entry point, no dependency change). As in v0.5.23, it is its own decision, with
   Codex's review of the diff attached, before the first `src/` commit (Process diet 2, item 2); it then
@@ -79,14 +80,14 @@ G3), "a standing project matter, left to engineering work"; this phase uses CI u
   **Procedure:** once, by the launcher, after the sign test passes and the inputs check: `pdf_pages.py`
   takes the page text of the cached preprint; the corrected `check_rows.py` compares it with the
   manifest `calibration/v0.5.22/c1_manifest.csv` and the author's `check_paper_numbers.py` from the
-  pinned objects, writing `calibration/v0.5.24/revalidation/revalidation.csv`; scripts and inputs by
+  pinned objects; its CSV, written in its folder, is copied to `calibration/v0.5.24/revalidation/`; scripts and inputs by
   SHA-256 in the before-entry; no expression evaluated; all 54 IDs expected; a row changes only to
   match the printed text, with its reason. **Trigger:** the opening. It is one of section 6's checks.
 - **The dependency change:** `filelock` 4.2.4 to >= 4.3.0 in `uv.lock` (only via pre-commit's
   `virtualenv` and `python-discovery`). **Reason:** 30 open Dependabot alerts, all `filelock` (GHSA),
   patched in 4.3.0; 4.3.0 uploaded to PyPI 2026-11-22 (both read 2026-12-10). **How:** on a branch,
   `uv lock --upgrade-package filelock` under `exclude-newer = "7 days"`; the commit lists each package
-  moved with its upload time; `pyproject.toml` and the ruff hook unchanged; `workflow_dispatch` runs the
+  and artifact moved with its upload time; `pyproject.toml`, ruff hook unchanged; `workflow_dispatch` runs the
   full matrix on that commit; `scripts/ci_evidence.py <sha> --level full` passes; `main` fast-forwards to
   it. Another package moved goes back to the maintainer, listed; below 4.3.0 is a stop. Dependabot
   security and version updates stay off.
@@ -94,11 +95,9 @@ G3), "a standing project matter, left to engineering work"; this phase uses CI u
 ## 6. Caps
 - **Agent blocks:** at most **4** to the close (gate outside). **Codex:** at most **3 rounds** each for
   charter and lock-spec; reaching 3 is a stop. Freeze review, gate and standing reviews are outside.
-- **Scientific executions** (each invocation reading the author's files, failed or abandoned): at most
-  **6 checks** (the revalidation and input checks) and **2 runs**; in all **1 CPU-h**, **0.2 GB**
-  downloads, **1 GB** peak disk.
-- **Time box:** **7 days** from the approval (ROADMAP.md, "How phases work", item 3). Caps rise only by
-  the maintainer's line in #218, before the work.
+- **Scientific executions** (failed or abandoned included): at most **6 checks** (revalidation and
+  input checks) and **2 runs**; in all **1 CPU-h**, **0.2 GB** downloads, **1 GB** peak disk.
+- **Time box:** **7 days** from approval (ROADMAP.md, item 3). A cap rises by the maintainer's line, beforehand.
 
 ## 7. Exit criteria (each assessed on its own)
 1. **The manifest revalidated** under section 5: exactly the 54 expected IDs, each `unchanged` or
@@ -107,8 +106,7 @@ G3), "a standing project matter, left to engineering work"; this phase uses CI u
    lock commit whose order git proves. Unmet: C1 and criteria 3 to 5 "not run", no verdict.
 3. **Run under the lock:** complete C1 output and provenance (R3-1). Unmet after a launched run:
    `INCONCLUSIVE`, unless the rerun of section 8 completes; no launch: "not run".
-4. **A verdict for C1** under the lock-spec's table, with coverage (completed of 54; "k of K inputs
-   checked"). Unmet: the reason and the available coverage recorded.
+4. **A verdict for C1** under the lock-spec's table, with coverage (of 54; "k of K inputs checked").
 5. **The result goes to the author first:** the notice in issue #1, then the e-mail, with its delivery
    recorded, before any public text. Unmet: recorded, and the result stays sealed (section 10).
 Unmet criteria: failed targets recorded; the close waits for the maintainer under the advance rule.
@@ -116,19 +114,20 @@ Unmet criteria: failed targets recorded; the close waits for the maintainer unde
 ## 8. The run and its one rerun
 The locked comparator runs offline on the pinned objects in a fresh folder under `.cache/v0524/`. If a
 launched run emits no output for a Refute-side cause in its log (killed at the limit, restart, disk
-full), it runs once more on the same inputs in a fresh folder, citing that entry; no other rerun.
+full), it runs once more under approval (b3), on the same lock and inputs, in a fresh folder; its public
+before-entry cites the first attempt's entry by SHA-256, the trigger sealed. No other rerun.
 
 ## 9. Stops (three, plus standing ones, the `src/` decision and any dependency change beyond section 5)
-- **(a) Opening:** separate approvals of this charter (commit, SHA-256), the rerun and the dependency
-  change of section 5, the choices of section 11 and the caps; the opening commit links it from ROADMAP.
-- **(b) Lock:** one #218 comment with two separate approvals, after criterion 1 is met and the freeze
+- **(a) Opening:** separate approvals of this charter (commit, SHA-256), the G-6 decision of section 3,
+  section 5's rerun and dependency change, section 11's choices, the caps; the opening commit links it.
+- **(b) Lock:** one #218 comment with three separate approvals, after criterion 1 is met and the freeze
   review of the exact commit of `main` has every known blocking finding resolved, with
-  `scripts/ci_evidence.py <sha> --level full` passing on it. **(b1) The lock**, as a pushed lock
-  commit. *Check before (b2):* that commit's SHA is recorded and the frozen commit is its parent;
-  `refute verify` `PASS`; every bundle file equal to its locked SHA-256; the input check `PASS`.
-  **(b2) The run** of section 8. A failed check returns the stop to the maintainer.
-- **(c) Close:** separate approvals of the notice and e-mail (if a result exists), then of the report,
-  gate record and other public text, each when section 10 allows it.
+  `scripts/ci_evidence.py <sha> --level full` passing on it. **(b1) The lock**, made from a clean
+  checkout at that approved SHA; before the push, the lock's recorded commit and the lock commit's
+  parent both equal it. *Check before (b2):* the pushed SHA recorded; `refute verify` `PASS`; every
+  bundle file equal to its locked SHA-256; the input check `PASS`. **(b2) The run** of section 8.
+  **(b3) Its one rerun,** only on section 8's recorded trigger. A failed check returns the stop.
+- **(c) Close:** separate approvals of the notice, the e-mail, then each public text section 10 allows.
 
 ## 10. Reviews, records, embargo and reply
 - **Reviews:** charter, lock-spec: a Codex thread each; freeze (one fix round), gate: fresh, read-only.
@@ -137,8 +136,9 @@ full), it runs once more on the same inputs in a fresh folder, citing that entry
 - **Embargo,** from the run to the release, whatever the verdict: git holds the before-entries and
   only SHA-256 values of later records; the rest stays in `.cache/v0524/` and on the Drive (checked
   manifest). **Release,** after the recorded delivery: at once if `REPRODUCED`, else 14 days later: the full entries,
-  the report `docs/reports/v0.5.24-report.md`, the gate record, the verdict, each approved. The gate reads
-  the sealed records read-only in `.cache/v0524/`.
+  the report `docs/reports/v0.5.24-report.md`, the gate record, the verdict, each approved. Before it,
+  or with no lock or delivery, only a limits report and gate record citing sealed records by SHA-256,
+  each approved. The gate reads the sealed records read-only in `.cache/v0524/`.
 
 ## 11. Choices at opening (each approved on its own in OPEN-V0524), and what is out of scope
 (0) Authority for a C1 verdict on the exposed files: branch (a), as OPEN-V0523, item 0. (i) The
```
