# v0.5.25 errata log

Append-only (Process diet 2, item 5): each entry is dated and gives the source commit, the
correction and its impact. Working exploratory reports are corrected in place with an entry here;
approved, published, locked or hashed records get a separate dated correction file instead.

## 2026-12-12: the E1 record
- Source commit: `3de83af36d68490354c66434a368d905ce00fbf8` (`e1/README.md`).
- Correction: the known defects of the audit (HL-1, HL-2) and the limits labels are added; the E1 table and summary are not touched.
- Impact: no row of E1 changes. Three rows (C1-08, C1-22, C1-29) wait for a decision on their comparison.

## 2026-12-12: the E2 and E3 records and the reading sheet
- Source commit: `76e239b31fbb4ef3a2cc6a47fe0d16062d9392e8` (`e2/README.md`, `e3/README.md`, `reading-sheet.md`).
- Correction: the limits labels; E3's known defects (HL-3, HL-4) and what a second attempt needs (HL-6); in the sheet, C1-14,
  C1-22 and C1-34 join table (b), the source lines of `s1` to `s9` are given, and C1-20 says what the author expects, not what
  the file holds (HL-7).
- Impact: no recorded outcome changes.

## 2026-12-12: the manifest after HL-1 (block HM)
- Source commit: `b668e276fda965e48868a5bb626375203fd0bdcb` (`calibration/v0.5.25/c1_manifest.csv`, SHA-256 `4605d04e...`).
- Correction: the predicate of C1-08, C1-22 and C1-29 is `rel:0.0` instead of `exact` (SHA-256 `9d7ec59c...`). Reasons, row by
  row: `tools-hm/README.md`.
- Impact: the records of E1, E2 and E3 stay as they ran, on the earlier manifest. `reading-sheet.md` cites the earlier
  manifest and is out of date until a second attempt gives a new one. No recorded outcome changes.

## 2026-12-13: a deletion outside the procedure (block HN)
- Source commit: none (`.cache/` is not in git); block HN, 2026-12-12, between `38aadf2d1cdbf491253cfaae27d3b03b1aad69ef` and
  `5330dfc1cd0b4cdd7ffce1fc86ac2d2b41967521`.
- Deviation: the agent deleted `.cache/hn/cmp/old` and `.cache/hn/cmp/new` with a direct `rm -r`, not through `cache_guard`, which
  the block asked for. Both paths were literal and inside `.cache/`.
- Impact: none on a record. The folders held synthetic inputs and outputs only, made again by the same script the same day
  (`tools-hn/comparison.json`). Deletions go only through `cache_guard`.

## 2026-12-13: a new reading sheet (block HO)
- Source commit: `421398a8` (`reading-sheet.md`, last changed there).
- Correction: `reading-sheet-b.md`, from the corrected manifest and from E1b and E3b, replaces it; the first sheet gets one line that
  says so. The second sheet lists all 54 rows in table (b), since E1b's table names a transformation in each, and the
  comparison of C1-08, C1-22 and C1-29 is no longer left for a later decision.
- Impact: no answer had been given on the first sheet. No recorded outcome changes.

## 2026-12-13: the second reading sheet and the E2b record, after the round review (block HO)
- Source commits: `cb0d53eaa835ec99ea4ed2b837ed9298852790a4` (`reading-sheet-b.md`) and `033b1a58d8ff60da5b4bca41797cfc5caae80aac`
  (`e2b/README.md`); corrected in `da4f6beb1ffc9d7100369627a9dbbee07de69df2`.
- Correction: in the sheet, what a "yes" means, the name of the author's default tolerance, E3b's outcome moved after the table, a question on
  C1-33 and the stricter readers; in the E2b record, which 11 files. Findings: `round-review-ho/README.md`.
- Impact: no answer had been given on the sheet. No output of E1b, E2b or E3b changes.

## 2026-12-13: the record of the two reads, after the round review (block HP)
- Source commit: `6dfed4bcde7a7e4dc2d01ac7617f26c23227a053` (`reads/README.md`).
- Correction: what only the agent could see (the author of the comments, their edit state, the comparison with the drafts) is now
  attributed to the agent, with its time. Finding 6 of `round-review-hp/README.md`.
- Impact: none. The stored bodies and the 112 items with no answer are the same.

## 2026-12-13: the first read comment edited after it was stored (block HP)
- Source commit: `bc7d9103f729f2826a41513152fae88cc094c408` (`reads/README.md`).
- Addition: comment 7674444411 was edited at 14:58:10Z and 15:00:04Z, after the first version was stored; the record now says what it shows
  and what it does not.
- Impact: the stored bodies do not change. Criteria 1 and 2 wait for the finished reads.

## 2026-12-13: the final version of the two reads (block HP)
- Source commit: `7e6687d6668aecbca82539bb21dbd56ddc1ffb67` (`reads/README.md`).
- Correction: the maintainer filled in both comments by editing them and decided that the final versions are the reads. They are stored as
  `read-v0525-pdf-final-body.md` and `read-v0525-script-final-body.md`, and `reads/README.md` is written again on them. The last version of that file
  was also wrong in one point: it said that at 15:00:11Z the date was still as in the form. It was filled in (2026-12-13). Only the
  line on C1-33 was not.
- Impact: criteria 1 and 2 go from "not met", on the blank forms, to met. No output of E1b, E2b or E3b changes.

## 2026-12-13: after the second round review (block HP)
- Source commit: `b4c963094df9def8899cd79bcbcea6a0813a49a6` (`pack/README.md`, `reads/README.md`).
- Correction: `pack/README.md` gave version 2 of the patch as the one to approve; it is version 3. It also placed every run at `3c180bec`; the first ones
  were at `7a154ff3`. Its count of "2 of 60" runs without the patch left out 15 more that passed (2 of 75). `reads/README.md` now says how the version of 15:00:04Z can be rebuilt.
- Impact: none on a criterion. Nothing is applied in `src/`.

## 2026-12-13: after the review of version 3 of the pack's patch (block HP)
- Source commit: `9ab20d5060b65a38796b6fd346b74bf592b985fa` (`pack/README.md`).
- Correction: `pack/README.md` gave version 3 of the patch as the one to approve; it is version 4. It also said that nothing which was not `PASS` becomes `PASS`, which
  holds, but version 3 still gave `PASS` in two cases where it should not: a claim with a repeated key, and code with a directory that could not be listed.
- Impact: none on a criterion. Nothing is applied in `src/`.

## 2026-12-13: a test run that used almost all of the machine's memory (block HP)
- Source commit: none (a local run); block HP, 2026-12-13, about 18:20 to 18:28 local time (UTC-3), before
  `d26292e2ebe452aa9a0d8dac0dd10276a23d71f3`.
- Deviation: the agent ran the whole suite in the disposable clone with 16 test files at once, each with its own process pool. 66 Python
  processes held 57 GB of committed memory, and 3.5 GB of virtual memory were free. The maintainer noticed it. The run was stopped: the agent
  ended only the processes it had started, by their PIDs, and 46.9 GB were free again.
- Impact: none on a record. The whole suite was not completed with version 4 of the pack's patch (`pack/README.md`).
- New limit, the maintainer's, from block HQ on: at most 10 Python processes at a time in business hours (Monday to Friday, 8:00 to 18:00) and 20
  outside them, children and pools included; a run is ended when the free virtual memory falls below 20 GB; never again several test
  files in parallel, each with its own pool.

## 2026-12-13: the `Lane-Approval` line of the pack's commit (block HQ)
- Source commits: `d8aac0f217855ea66a47a9ca1e5002f27a4ed54a` and `0f8a3c4a86d3a4e1da935259ea6d9b17583536b0`.
- Deviation: both messages cite the approval, `Lane-Approval: 7682420576`, in a paragraph of its own before the co-author line. `git` reads trailers from the
  last paragraph only, so it does not list this one as a trailer. The line is in the message and names the right comment.
- Impact: none. The lane rule is not in force, and the history is not rewritten. From the next commit on, both lines are in the last paragraph.

## 2026-12-13: the project's environment was synchronized once (block HQ)
- Source commit: none (a local action), after `0f8a3c4a86d3a4e1da935259ea6d9b17583536b0` was prepared.
- Action: `uv sync --locked --offline`, once, in the project's folder, so that the environment knows the pack's entry point. A dry run before it showed only
  the project itself. The list of installed packages was the same before and after, and `uv.lock` did not change.
- Impact: none on a dependency. It is recorded because the block's rules did not name it.

## 2026-12-13: the code of PACK-V0525 changed after the freeze review (block HQ)
- Source commit: `1bec8b497b264e9915a65c5420b7ca86769277cc` (`src/refute/core/claim.py`, `src/refute/core/codehash.py`).
- Correction: commit `0f8a3c4a86d3a4e1da935259ea6d9b17583536b0` is the diff that PACK-V0525 approved, byte for byte. The freeze review then found two gaps in those
  two files (F10, F11), and this block's instruction is to fix a blocking finding once. So the `src/` of the frozen commit is the approved diff plus that fix,
  which the maintainer has not approved line by line. The draft of the lock's approval says so.
- Impact: a claim with a key that is not a string is now refused. The 21 claim files of the repository have none, and each reads as before. The code hash of a tree
  that can be read whole is computed as before.

## 2026-12-13: the bundle after the freeze review (block HQ)
- Source commit: `1bec8b497b264e9915a65c5420b7ca86769277cc` (`calibration/v0.5.25/README.md`, `freeze/README.md`).
- Correction: the README closed v0.5.24's R3-B7 (a redirected `.git`) with a check that did not cover it, and said that two clones keep the disk within 1 GB. They do
  not. Both are corrected, with the other findings F1 to F14 (`calibration/v0.5.25/README.md`).
- Impact: none on a recorded outcome. The tools that ran in E1b, E2b and E3b are the same files, byte for byte. No lock existed.

## 2026-12-14: where the freeze review's records are (block HR)
- Source commit: `f47373c06b466c8fe839b2e9f5f25860096da830` (`freeze/README.md`, `calibration/v0.5.25/README.md`).
- Correction: both files say that the review, its evidence and the outcomes before and after are stored "by the first commit after the lock". **There is no lock.**
  They are stored in [`freeze-review/`](freeze-review/README.md). The table of the bundle's README leaves the delta review's word open for F1 to F14: it closed all of them, and found G1 to G3.
  That README also does not name the two blocking points (B1 and B2) of the second round review of block HP; their dispositions are in
  [`round-review-hp-2/README.md`](round-review-hp-2/README.md).
- Impact: none on a recorded outcome. The two files are not edited: they are part of the commit that the review verified.

## 2026-12-14: what the change of `claim.py` refuses (block HR)
- Source commit: `f47373c06b466c8fe839b2e9f5f25860096da830` (this log, the entry of 2026-12-13, "the code of PACK-V0525 changed after the freeze review").
- Correction: that entry says "the 21 claim files of the repository". They are 21 YAML files under `calibration/`: 15 claims and 6 lists of targets. Ten claims have a lock. It also names one refusal only.
  What the change refuses and the code before it let through: a binary key (the other kinds that are not strings were refused already, later and with another message); one key written once plainly and
  once with YAML's `!!value` tag; and two merges in one mapping when they are written in two ways (two plain `<<` were refused already). "The code hash is computed as before" is about the method: the hash of Refute's own code is another one, since the two changed files are part of it.
- Impact: none of the 21 files has any of them. The round's final review compared the 10 locks with and without the change: each gives the same claim hash and the same result in `refute verify`
  (`round-review-hr/README.md`).

## 2026-12-14: the draft limits report and the freeze review's record, after the round's final review (block HR)
- Source commit: `ff9be9e5aeccb24fd9f9a8502225661a997ea247` (`docs/reports/v0.5.25-report.md`, `freeze-review/README.md`, `docs/backlog/v0.5.25-freeze-review-findings.md`).
- Correction: the report now says that the comparison rule was fixed after the files were read, gives C1-49's "printed, not compared", the three comparisons changed before E1b, every cap and who read the CI. The other two
  say more exactly what the reproduction shows, what today's rule does with an interrupted run, and which earlier findings are still open. Findings R1 to R10 of `round-review-hr/README.md`.
- Impact: no criterion's status changes.

## 2026-12-14: the limits report, from draft to final (block HR)
- Source commit: `012563ac08230a1568a8b547e094e3258306ac7d` (`docs/reports/v0.5.25-report.md`, SHA-256 `b21e22dcdaf8241524015f17dc6222ae56be030e3073148e12084c678f868df2`, the draft that the gate read).
- Correction: the final version adds the gate and its findings, the proposed label and the gate's status of each criterion. It also says what the change of `claim.py` refuses as the entry above
  does; the draft named one kind of key only. Nothing else changes.
- Impact: none. The gate agrees with the draft on all five criteria.

## 2026-12-14: the changes of `claim.py` and `codehash.py` accepted (the closing commit)
- Source commit: `dd03003b498b4fc003b0f487a51e7e09448b447c` (`docs/reports/v0.5.25-report.md`, "Declared limits", and the entry of 2026-12-13, "the code of PACK-V0525 changed
  after the freeze review").
- Correction: both say that the maintainer had not approved what `f47373c06b466c8fe839b2e9f5f25860096da830` changed in `src/refute/core/claim.py` (F10) and
  `src/refute/core/codehash.py` (F11) beyond PACK-V0525. By CLOSE-V0525, item 6 (#218, comment 7696911762, stored in `close-v0525-body.md`), the maintainer
  accepts the two changes on `main`. The decision approves nothing else in `src/`; R11 and R12 stay in the backlog.
- Impact: no criterion's status changes. The report is not edited.
