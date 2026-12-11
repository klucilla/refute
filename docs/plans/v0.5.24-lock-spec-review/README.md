# v0.5.24 lock-spec review

The Codex review of [`../v0.5.24-lock-spec.md`](../v0.5.24-lock-spec.md), under Convergent reviews
(`CLAUDE.md`): at most 3 rounds in one thread (OPEN-V0524, item 7); round 1 reviews the whole
artifact, later rounds the fixes, the diff and the text it interacts with. Each round's prompt and
answer are stored here as `rN-prompt.md` and `rN-answer.md`.

## Evidence of the charter's T rows before the fix (charter, section 3)
[`before-0c3dadea/test_before.py`](before-0c3dadea/test_before.py) asserts each T row's property
against `calibration/v0.5.23/` (unchanged since `0c3dadea`); its passing counterparts are in
`tests/test_v0524_c1.py`. JUnit (block IE, `scripts/run_tests_affinity.ps1`, 1 worker): **11 tests,
10 failed, 1 passed** (the R3-7 control):

| Row | Test (before) | Before | After (`tests/test_v0524_c1.py`) |
|---|---|---|---|
| R3-6, G-1 | the sign cases | 5 of 14 failed (C1-33 on three pages, a positive exponent, an unsigned value in a signed one) | 14 of 14 passed |
| R3-2 | `test_r3_2_the_value_comes_from_the_verified_bytes` | failed: the value came from the other bytes (3), the digest from the pinned ones | `test_r3_2_value_and_digest_come_from_the_one_verified_read` |
| R3-1 | `test_r3_1_…[deleted_entry]`, `[wrong_digest]`, `[null]` | 3 failed: criterion 3 met for a deleted entry and a wrong input digest; outcome `REPRODUCED` with a `null` | `test_criterion_3_fails_on_any_provenance_gap` (4 cases), `test_a_changed_output_fails_criterion_3` |
| R3-3 | `test_r3_3_a_refusal_before_any_launch_is_not_run` | failed: `INCONCLUSIVE` with no launch | `test_a_run_never_launched_is_not_run_never_inconclusive` |
| R3-4 | `test_r3_4_a_torn_tail_is_kept_and_blocks_the_next_launch` | failed: the step was launched after a torn line | `test_a_torn_run_log_is_kept_and_blocks_the_next_launch` |
| R3-5 | `test_r3_5_a_start_above_the_disk_reservation_is_refused` | failed: launched with 0.79 GB used and 50 MB to reserve | `test_the_caps_refuse_a_start`, `test_a_start_needs_the_free_space_it_reserves`, `test_writing_past_the_reservation_is_a_stop` |
| R3-5 (kill) | `test_r3_5_a_hung_job_with_a_child_is_ended_by_the_launcher` | failed: a job sleeping with a child ran to its end (no time limit of its own) | `test_a_job_with_a_child_is_ended_with_its_child`, `test_the_launcher_ends_a_job_at_its_wall_limit` |
| R3-7 | `test_r3_7_a_remote_alternate_is_refused_before_launch` | failed: launched with a UNC alternate | `test_a_remote_alternate_object_path_is_refused`, `test_a_non_local_input_is_refused_before_launch` |
| R3-7 (PDF) | `test_r3_7_a_missing_pdf_fails_closed_without_a_download` | failed: a download was attempted | `test_the_inputs_check_passes_and_fails_closed` (a missing PDF; no network path exists) |
| R3-7 (control) | `test_r3_7_control_a_missing_object_fails_closed` | passed | `test_the_inputs_check_passes_and_fails_closed` (an absent commit) |
| R3-8 | (R row: a record and a test after) | — | `test_the_inner_command_is_exactly_the_venv_python_isolated` |

## Rounds
*(added as they run)*

### Round 1 (thread `01a2621c-db16-75d0-a96b-de4e7968cf65`, reviewed commit `72e6b547`)
Prompt and answer: [r1-prompt.md](r1-prompt.md), [r1-answer.md](r1-answer.md). Verdict
`NOT APPROVABLE`, twelve blocking findings (B1 to B12) and three non-blocking (N1 to N3).
- **B1** (CPU bound with the launcher's watchdog stalled: the operating system limits user time
  only) and **B2** (disk: overruns are found after the writes; a transient file escapes the final
  scan) carry the charter review's B10 and B11. What Windows offers without elevation (Microsoft
  Learn, read 2026-12-10):
  - the job time limit is user-mode time, checked periodically
    ([JOBOBJECT_BASIC_LIMIT_INFORMATION](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_basic_limit_information));
  - a write-bytes limit only notifies, and "Processes in the job continue to run"
    ([JOBOBJECT_NOTIFICATION_LIMIT_INFORMATION](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_notification_limit_information));
  - job I/O rate control is not supported from Windows 10, version 1607
    ([SetIoRateControlInformationJobObject](https://learn.microsoft.com/en-us/windows/win32/api/jobapi2/nf-jobapi2-setioratecontrolinformationjobobject)).

  B1 is fixed in round 2 by a second, independent wall-clock cutoff (a guard process). So are the
  launcher's own writes under B2. One point goes to the maintainer before round 2 (Convergent
  reviews, item 2): whether a job's transient write is detected and stopped, with a bound from the
  frozen entry points, or prevented.
- **B3 to B12** are open: admission and recovery serialized (B3); Git paths derived from the entry
  arguments, inherited object-store variables cleared, alternates refused (B4); the exact input
  inventory and the sealed record checked before a verdict (B5); a buffer that fails its hash never
  reaches the evaluator (B6); the outcome and rerun trigger from verified launch records (B7); a
  numeric boundary at the end of the page match (B8); the dependency gate's receipt (B9); the pushed
  lock's receipt before (b2) (B10); comparable T-row fixtures (B11); OPEN-V0524 item 1 controlling
  the carried close decisions (B12).

### Fixes before round 2 (block IF; DECIDE-V0524-R1)
The maintainer's decisions after round 1:
[`decide-v0524-r1-body.md`](../../validation/v0.5.24/decide-v0524-r1-body.md) (comment 7604348042).
Per-case JUnit outcomes: [round-2/junit-outcomes.md](round-2/junit-outcomes.md).

| Finding | Fix (lock-spec section) | Evidence (JUnit) |
|---|---|---|
| B1 | a guard process, its own handle to the job, ends it at the reservation less 30 s whatever the launcher does; termination measured (§7) | guard test: before, 153.9 s of wall time at a 4 s limit; after, ended at the deadline |
| B2 | decision 1 (a): the job's written bytes counted; copies refused by size before writing; reservation held through the close and Drive copy; entry points write only named files (§7) | transient write and copy tests fail before, pass after; static test |
| B3 | one launcher at a time (a lock); records written whole, never overwritten; recovery completes a sealed record; a resumable close (§7, §5) | three B3 tests fail before, pass after |
| B4 | paths from the entry point's arguments; any alternates, `commondir` or `.git` file refused; inherited `GIT_*` cleared (§7) | three B4 tests fail before, pass after |
| B5 | exact inventory with `SHA256SUMS`; `author_commit`; outputs checked against the sealed after-entry (§5) | two new provenance cases and the sealed-output test fail before, pass after |
| B6 | an unfixed buffer is refused at its hash check; the row gets no value (§5) | the R3-2 test's new assertion fails before, passes after |
| B7 | causes from the launcher's evidence (`start_failed`, `guard_limit`, `disk_full` with its error line); `effective.py` reads the sealed records, no flags; the rerun's `--prior` and hash link (§5, §7) | five B7 tests fail before, pass after |
| B8 | numeric boundary at both ends of the page match; check-3 run once: 54 of 54 `unchanged`, no row changed (§3) | 5 of 69 failed before, 69 of 69 after |
| B9 | `ci_evidence.py 6576f16d --level full` (run 48654575825) before `main` moved to it (§10) | [round-2/ci-evidence-6576f16d.txt](round-2/ci-evidence-6576f16d.txt) |
| B10 | the pushed lock SHA and its parent V as a receipt before (b2); V is the freeze-verified commit (§2, §8) | records |
| B11 | before and after on the same test file; both R3-3 states through the launch records (§9) | 87 tests: 20 failed before, 87 of 87 after |
| B12 | OPEN-V0524 item 1 controls; hash-only approvals; criterion 2 unmet, 3 to 5 `not run`; the close is the maintainer's (§10, header) | records |

### Round 2 (same thread, delta `72e6b547..e3f63d7d`)
Prompt and answer: [r2-prompt.md](r2-prompt.md), [r2-answer.md](r2-answer.md). Verdict
`NOT APPROVABLE`, ten blocking findings (R2-B1 to R2-B10) and three non-blocking (R2-N1 to R2-N3,
confirmations).

### Fixes before round 3 (block IF)
Per-case JUnit outcomes: [round-3/junit-outcomes.md](round-3/junit-outcomes.md). Before: the round-3
tests against the four files of `e3f63d7d`, 109 tests, 19 failed (each new test, by assertion);
after: 109 of 109.

| Finding | Fix (lock-spec section) | Evidence |
|---|---|---|
| R2-B1 | only the guard resumes the job, within 60 s of being ready; `terminated` only after an accepted call with no process left, else `not_gone` (a stop) after at most 30 s; an unanswered resume is `start_unconfirmed` (a start, a stop) (§7) | four tests fail before, pass after; 20 synthetic termination trials, at most 0.016 s ([round-3/termination-trials.json](round-3/termination-trials.json)) |
| R2-B2 | the job's streams kept to 1 MiB each; `inputs.json` at most 1 MiB, each run output at most 4 MiB, else not written; the static test checks each write's destination; the bounds summed against the reservation (§7) | four tests fail before, pass after |
| R2-B3 | a before-entry checked before it is appended; an oversized after-entry keeps a digest and stops; the close's plan (Drive folder, inventory, every byte) measured and sealed before any write; a retry keeps the plan (§5, §7) | four tests fail before, pass after |
| R2-B4 | the intent (`resuming.json`) written before the guard may resume; recovery without it is `launcher_lost_unstarted`, with it reads `guard.json` (written bytes checked) or stops on `accounting_missing` (§7) | two tests fail before, pass after |
| R2-B5 | processes left: `pending.json`, no inventory, no after-entry; the close refused while the job's name opens; recovery records `not_gone` as a stop (§5, §7) | one test fails before, passes after |
| R2-B6 | UNC and device paths refused from their text; drive type from the letter; no reparse point on the way or under `objects/`; entry paths checked before they are probed (§7) | two tests fail before, pass after |
| R2-B7 | a run needs `claim.lock.json`; the rerun's lock SHA-256, bundle, inputs and command must equal the first attempt's (§5) | two tests fail before, pass after |
| R2-B8 | the dispatch run on `6576f16d` completed (22:38:33Z) before the push run (22:39:14Z) (§10) | [round-3/ci-order-6576f16d.json](round-3/ci-order-6576f16d.json) |
| R2-B9 | stop (b) is one comment; (b2)'s approval is conditional on the receipt and the §8 checks (§2, §8) | records |
| R2-B10 | the round-2 baselines re-driven through each revision's own entry points with the same fixture; the R3-5 pair with the disk 10 MB under each revision's stop point (§9) | against `966c0155`, three cases fail by the wrong outcome; v0.5.23's R3-5 start admitted, its control refused |

### Round 3 (same thread, delta `e3f63d7d..d89fceab`; the last)
Prompt and answer: [r3-prompt.md](r3-prompt.md), [r3-answer.md](r3-answer.md) (SHA-256
`af90ca829612fc170adff4c34f5f806414f320917a782a4b7fa7d1e75928366e`). Verdict `NOT APPROVABLE`, eight
blocking findings (R3-B1 to R3-B8) and three non-blocking (R3-N1 to R3-N3). The budget of three rounds
is spent: the lock was not reached (run log, `lock_not_reached`). The findings are recorded, not
applied, in [docs/backlog/v0.5.24-lock-spec-findings.md](../../backlog/v0.5.24-lock-spec-findings.md).

### The pack's review (separate conversation, one round)
[pack-review/r1-prompt.md](pack-review/r1-prompt.md), [pack-review/r1-answer.md](pack-review/r1-answer.md):
`NOT APPROVABLE`, B1 to B3 and N1, N2, all fixed in the current `replicate-pack.diff`, with the
before and after counts in the lock-spec, section 10. Not reviewed again.
