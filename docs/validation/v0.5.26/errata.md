# v0.5.26 errata log

Append-only (Process diet 2, item 5): each entry is dated and gives the source commit, the
correction and its impact. Working exploratory reports are corrected in place with an entry here;
approved, published, locked or hashed records get a separate dated correction file instead.

## 2026-12-15: the delta round in the wrong conversation
- **Source:** the delta round of the freeze review, run on 2026-12-14 at `6160b5c8ff2d010aa067cd4d356dfa5dba8b32f0`.
- **What happened:** Convergent reviews, item 4, wants the one delta round in the freeze review's own conversation, `01a276d2-aa50-77a1-b173-8b7cd585089c`. It was sent to
  `01a27452-c5b6-7cb0-bcb5-ef34465f9fb8`, the conversation of the consultation on this phase's scope and of the charter's review: the agent took the thread id from its notes
  and not from the review's own record. The reviewer noticed it and judged F1 to F8 from the prompt, the diff and the evidence.
- **Correction:** none. The delta round is one, and the maintainer decided that it is not done again. From now on the id is read from the review's own events file before a
  conversation is resumed.
- **Impact:** the round's outcome stands as given (F1 to F8 closed, one new blocking finding), with this limit: the reviewer of the delta round did not have its own first answer in the
  conversation. Either way the lock is not made.

## 2026-12-15: `git clean -ffdx` in a test fixture
- **Source:** `tests/test_v0526_run.py`, `World.clone()`, from `7c94e87c2f6ac5c9c44c2953dcb24277342ce81c`.
- **What happened:** the fixture runs `git clean -q -ffdx` in the clone of a synthetic repository that the test itself makes under pytest's temporary folder. CLAUDE.md says
  "never with `git clean -x`", and the maintainer repeats it for this block. The round's final review found it (B1).
- **Correction:** none in this phase: `calibration/` and the code stay as they are, and the finding is in
  [the backlog](../../backlog/v0.5.26-freeze-review-findings.md).
- **Impact:** no file of the project was affected: the command only ever ran in a repository made by the test, under `.cache/hq/` on this machine and in the runner's temporary folder in CI.

## 2026-12-15: test runs stopped by the memory guard
- **Source:** block 1, the local test runs through `.cache/hq/guard.py` (free virtual memory at least 20 GB).
- **What happened:** on 2026-12-14 at 20:39 the guard stopped one run of `tests/test_v0526_run.py` (`v26z`) after 3.2 minutes, when free virtual memory reached 20.0 GB. The memory was
  taken by other programs of the machine, not by the run, whose peak was 6 Python processes.
- **Correction:** the same file was run again in two halves, 181 and 272 cases, all passed (`v26aa`, `v26ab`). No other run of the block was stopped.
- **Impact:** none on any record: a test run is not a scientific execution, and the counts come from the JUnit XML of the two halves.

## 2026-12-15: corrections to the three entries above, from the round's final review of block 2
- **Source:** the three entries above, in `4940a98fb18a3fea64e53e9da7991d9e3995d886`; the review is [round-review-2](round-review-2/README.md), findings C1, C2 and C6.
- **The delta round's conversation.** `01a27452-c5b6-7cb0-bcb5-ef34465f9fb8` is the conversation of the consultation on this phase's scope only. The charter's review ran in
  `01a27465-773e-77f3-a7a2-4ecdc6b2efd5` ([record](../../plans/v0.5.26-charter-review/README.md)). The words "and of the charter's review" above are wrong; the freeze review's index
  is corrected in place.
- **`git clean -ffdx`.** The local runs gave pytest a temporary root inside the project, `.cache/hq/tmp-<run>` (the `--basetemp` of the agent's test launcher, which is not in git). In CI the
  fixture runs in the runner's temporary folder on every push that runs the tests, and `World.fresh()` also deletes folders under that root without a guard. What is established is
  narrower than the entry says: no loss of a project file was established. Both defects are in B1 in [the backlog](../../backlog/v0.5.26-freeze-review-findings.md).
- **The memory guard.** The peak of 6 Python processes, the free memory of 20.0 GB and the fact that no other run of the block was stopped come from the guard's own record,
  `.cache/hq/guard.jsonl`, which is not in git. That the memory was taken by other programs is the agent's observation, not a measurement. The source of the entry is the test run of
  `tests/test_v0526_run.py` in the working tree that became `6160b5c8ff2d010aa067cd4d356dfa5dba8b32f0`.
- **Impact:** none on any outcome; the counts still come from the JUnit XML.

## 2026-12-15: the limits report, from the draft that the gate read to the final text
- **Source:** `docs/reports/v0.5.26-report.md` at `02d0be52d05078cb0acabb413f5beebea61fa23b` (SHA-256 `df3802f7f545bf4ca73bfd1b42395db7516a755dbdb9af423f27ad779b217d8f`), the draft that the gate read.
- **Correction:** the gate's result added under "The gate", and `REFUTED` put in the proposed label; the header no longer says "draft"; and, from the gate's G-03, the words "no file of
  the project was affected" removed from the declared limits, where "no loss of a project file was established" stays.
- **Impact:** none on any criterion or finding. The report is not a working report after the maintainer approves it; a later correction goes in a separate dated file.
