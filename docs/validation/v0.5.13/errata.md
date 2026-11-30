# v0.5.13 errata log

This log is append-only. Each entry is dated and gives the source commit, the correction and its
impact. It follows Process diet 2, item 5.

## 2026-11-27: docs/STATUS.md, the header's sentence on links

- **Source:** `docs/STATUS.md`. The header, written with the draft README (`f3d1843`) and merged
  in `d8987228` (PR klucilla/refute#229), said: "Its relative links were written for the
  repository root and are kept as they were: read them from the root (...)."
- **Why it was wrong:** that stopped being true when M2 re-prefixed the moved links (`c897e40`,
  #218 comment 7204660147, item M2). The sentence was left unchanged then, because M3's check
  allowed only link changes in that commit.
- **The correction,** approved by the maintainer (#218, comment 7207651312, item D3), in its own
  commit: "Its relative links were re-prefixed on 2026-11-26 to work from this folder (#218,
  comment 7204660147, item M2); only their targets changed."
- **Impact:** a statement about the file's links. No moved line, link target, result or record
  changes.

## 2026-11-27: ROADMAP.md, the abbreviation of the charter's SHA-256

- **Source:** `ROADMAP.md`, line 80, written when the phase opened (`61055e1b`). It abbreviated
  the charter's SHA-256 as `2832dc48…c230c813`.
- **Why it was wrong:** the full SHA-256, cited in the maintainer's approval (#218, comment
  7204660147, item 5), is `2832dc4870b0fb094e724a3ff6d6fb6c5710f2da5827791b8fa102c06230c813`.
  Its abbreviation is `2832dc48…6230c813`; one character was mistyped.
- **The correction,** under the maintainer's decision G3 (#218, comment 7219180143): the line now
  reads `2832dc48…6230c813`. The approved and hashed records that carry the same error are not
  edited. They are listed in
  [correction-2026-11-27-charter-sha-abbreviation.md](correction-2026-11-27-charter-sha-abbreviation.md).
- **Impact:** a typed abbreviation. No file, hash, approval or result changes.

## 2026-11-27: i4/README.md, a code block that CI's formatter rewrote

- **Source:** `docs/validation/v0.5.13/i4/README.md`, written in `8f855c5e`. The proposal's two
  patterns were in a code block marked `python`. CI's `ruff format --check .` formats Python code
  blocks inside Markdown, and it would have rewritten that block. So every test job of run
  46029454065 (on `8843e1b5`) failed at the format step, before any test ran.
- **The correction:** the block is marked `text`. Its content is unchanged.
- **Impact:** no test result. The local checks had run ruff on the Python files only, not on
  `ruff format --check .`. The fix is pushed in the next batch (fix forward).

## 2026-11-30: docs/reports/v0.5.13-report.md, the proposed limits label

- **Source:** the draft phase report (a working report, not approved), as written in
  `162d450cdd5101b70c7c1119fb24daf8340fea9b`. Its proposed label named #224 and steps 4 and 5, not
  criterion 6, and its open item 1 asked the maintainer whether it should.
- **The correction,** under the maintainer's decision in block BS (#218, block recorded in comment
  7267291617):
  - the proposed label now reads "closed with declared limits (#224 not met: F1 fails the
    real-curve null gate; criterion 6 not met: X8 and X2-r21 recorded late; steps 4 and 5 not
    run)";
  - open item 1 is marked answered by the maintainer (block BS, 2026-11-29). The formal record is
    in the closing comment.
- **Impact:** the label only. No criterion's marking, figure, record or result changes. The gate's
  verdict is added to the label at the close.

## 2026-11-30: docs/reports/v0.5.13-report.md, block BU's corrections

The draft phase report (a working report, not approved), as written in
`76ac68c89a90f23e30bb1f0a27ca7f4f8c3ccb14`, the commit both gate reviews read. Each correction
below is the maintainer's decision in block BU, item 2 (#218, block recorded in comment
7278600121), from the findings of the binding Fable gate (`docs/gates/v0.5.13-review.md`) and of
Codex's second opinion (`docs/gates/v0.5.13-review-codex.md`). None changes a verdict, a lock, an
anchored byte or a recorded result.

### BU2a. #224's history: the `src/` change and #227 on the new code

- **Wrong:** the history, titled "every attempt, in order", left out the `src/` commit
  `774ce6e8a76d3d48b18a9c88b8b7bc767041359f` (approval 7254908070, full CI run 46256318246) and
  the approved #227 rerun on it (approval BC voided, version 2 run under approval 7258020703, the
  16 values derived again, 183/0/0/0). Criterion 1's row said "No pin and no `src/` change"
  without saying that this held for step 1 only. Nothing said that the F1 that failed the panel
  is still on `main` (Fable, important finding 1).
- **Correction:** two entries are added as items 3 and 4 (later items renumbered 5 to 9), with a
  sentence on the F1 on `main`, and the heading reads "history and related checks, in order". Criterion 1's row now limits the statement to step 1 and names the
  two later `src/` commits; criterion 2's row says that its evidence predates the `src/` change
  and points to item 4.
- **Impact:** completeness of the history. No marking changes.

### BU2b. The statement amendment 6, revision 3 requires

- **Wrong:** the report did not state the charter's cap of 40 DEV-T stars, its raise to 120, the
  date, and how many panel stars come from each pool, as line 81 of the amendment requires (Fable,
  important finding 2).
- **Correction:** item 6 of the history states them: adopted 2026-11-28 (ROADMAP commit
  `9f02e7fb3c8bab69c331f566693d07d973b424b7`); 3 DEV-H and 37 DEV-T stars, counted from the
  `selected` entries of `manifests/s3-screening-log-2.json`.
- **Impact:** a commitment of an adopted amendment is met. No marking changes.

### BU2c. The v0.5.12 package work done while the phase was open

- **Wrong:** "Slips and deviations" did not mention the package work (`124bdd92`, `3dbb713c`,
  `dbf960a6`, the TestPyPI and PyPI runs, the tag and release v0.5.12), approved item by item
  (D4, D5, E5, F2, F3, J4, J5) without an amendment to the charter: work outside the charter, its
  stop 9 (Fable, important finding 3; Codex, important finding 4).
- **Correction:** a paragraph lists each item with its commit, time and decision, and the README
  PR #229 with its merge time (before the opening). Its consumption is split as far as the
  journal allows by the read-only unit `bu2-maint-split` (record
  `report/bu2-maint-split.json`), which states what cannot be split.
- **Impact:** a declared deviation. The caps' totals do not change.

### BU2d. The charter's amendments, listed in the report

- **Wrong:** the report's header referred to the amendments "as ROADMAP.md lists them", and
  ROADMAP.md is out of date (Fable, important finding 4).
- **Correction:** a section "The charter's amendments" lists amendments 1 to 10 (with 5b), with
  their statuses, source documents and decisions, and commit and SHA-256 references where listed;
  the header points to it. ROADMAP.md and
  `docs/STATUS.md` are left for the closing commit (open item 4).
- **Impact:** the report's references. No marking changes.

### BU2e. The stale sentence on the label

- **Wrong:** "The proposed label does not name this criterion", left after block BS made the
  label name criterion 6 (Fable and Codex, minor).
- **Correction:** deleted. The bullet now says that the section 8 reconciliation at the seal did
  not run.
- **Impact:** an internal contradiction removed.

### BU2f. The count of the errata

- **Wrong:** "three entries of 2026-11-27"; the log had four entries (Fable, minor).
- **Correction:** "four entries before block BU (three of 2026-11-27 and one of 2026-11-30), and
  block BU's entries of 2026-11-30".
- **Impact:** a count.

### BU2g. Criteria 4 and 5: the marking's wording

- **Wrong:** "not run", while both gate reviews mark them NOT MET.
- **Correction:** "NOT MET (not run)", as block BU states it.
- **Impact:** the wording follows the gate; the criteria's state does not change.

### BU2h. Criterion 6: X11 and the seal's reconciliation

- **Wrong:** the criteria table did not say that X11 has no detection time (Fable, minor).
- **Correction:** the row says so; the list of failed targets also states that the
  reconciliation at the seal did not run (BU2e).
- **Impact:** completeness. The marking does not change.

### BU2i. Declared limits of the records

- **Wrong:** not declared: `approval_or_trigger` `null` in the journal's entries of the approved
  scientific runs and the panel's `case_outputs: 0` (a limit of the meter); and the maintainer's
  approvals and the agent's records coming from the same GitHub account (Fable, minor).
- **Correction:** a paragraph "Declared limits of the records" under "Slips and deviations".
- **Impact:** declared limits; no record changes.

### BU2j. The proposed label

- **Before:** "closed with declared limits (#224 not met: F1 fails the real-curve null gate;
  criterion 6 not met: X8 and X2-r21 recorded late; steps 4 and 5 not run)".
- **Correction,** exactly as block BU gives it: "closed with declared limits (gate REFUTED:
  criteria 3 to 6 not met; #224 not met: F1 fails the real-curve null gate and the zero
  not_assessed requirement; criterion 6: X8 and X2-r21 recorded late; steps 4 and 5 not run)".
- **Impact:** the label only.

### BU2k. The gate

- **Wrong:** the header said "No seal, no gate", and open item 2 said the gate had not run; both
  reviews have since run.
- **Correction:** a section "Gate" gives both verdicts (`REFUTED`, criteria 1 and 2 MET, 3 to 6
  NOT MET), the links of their records in `docs/gates/`, and a sentence that neither verdict
  changes with the close. The header and open item 2 now say that the gate ran. The header also
  says the draft was corrected under block BU.
- **Impact:** the report's state follows the records. No verdict changes.

### BU4. Codex's round on these corrections: text fixes

- **Source:** the draft as committed in `dd9fdb3164da936d399e5f772feb7fe436fabab0`. Codex's one
  round of block BU, item 4 (`report/codex-bu-r1-answer.md`) returned `WEAKENED`, with seven
  findings, all text; none changes a criterion's marking or the label.
- **Corrections,** applied without another round, as block BU allows for text:
  1. the heading of #224's history and its cross-references say "item", not "attempt";
     criterion 1's row says "The two `src/` changes during the phase were";
  2. the CI of `774ce6e8`: the 32 expected test jobs, plus a successful `plan` job and one
     skipped job;
  3. the package work adds D5's run 45932597261 (`startup_failure`), E5's TestPyPI run
     45997324235 (comment 7216128796), F3's PyPI run 46023627248, and the release's publication
     time from the J5 receipt;
  4. the split's totals are given by inclusion, not as bounds of the real consumption, with what
     the rules miss (journal lines 732 and 760) and what is not apportioned;
  5. how to reproduce the split (the journal lines it read, and which are in git);
  6. amendment 1's wording (the charter-eligible route (d1) cohort, provisionally 307 TICs), and
     BU2d's description of the list;
  7. the gate's checkouts "using the same gate protocol", in place of "only the protocol and the
     phase name".
- **Impact:** text only.

## 2026-11-30: the close (block BV)

The maintainer's decision recorded in #218, comment 7281328672 (unedited; its first line names the
report's SHA-256 `794a472b412632dd37f5b3c8dd7d4041c6ab455cd34866b9b02ff574306e1647`, which the
meter read as the report's blob at `cb6ba7ee9999242457d9dff1ceeb851d92875e4d`, unit
`bd3-blob-sha`). Block BV is recorded in comment 7281369290. This is the last entry for the report:
from its approval on, a correction to it is a separate dated file (Process diet 2, item 5).

- **`docs/reports/v0.5.13-report.md`** (source: `cb6ba7ee`): the title drops "(draft)", the status
  note at the top records the approval and the close with the label (item 1), and the heading and
  sentence that introduce the label say "adopted" in place of "proposed". The label's own text and
  everything else are unchanged.
- **`ROADMAP.md`:** "Current phase" says that no phase is open, that the next phase (a follow-up of
  #224 on the detrend's interpolation error) needs its own charter and approval, and that Part B
  stays blocked. The phase's record stays in `ROADMAP.md` as "Previous phase record", with the
  label and Part A's exit criteria (only 1 and 2 ticked); a row is added to "Closed phases". The
  stale lines (the 2026-12-11 progress report, step 3 "in progress", the proposals line saying the
  phase is open) are marked. The record is not moved to `docs/history/roadmap-archive.md`: the
  decision's item 4 allows no other file.
- **`docs/STATUS.md`:** the sentence "The next phase, v0.5.13, is proposed only; its charter is a
  draft, not approved." is replaced by the close and its label.
- **Impact:** the records follow the decision. No verdict, lock, anchored byte or recorded result
  changes; both gate reviews stay `REFUTED`.
