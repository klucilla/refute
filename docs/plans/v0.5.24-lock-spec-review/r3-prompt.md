Round 3 of at most 3 in this thread (Convergent reviews, item 3: a delta round; the last). Read-only. Answer in English only.

Repository: the working directory, a clean clone now at commit d89fceab7cbaae578cf67ae87953318610445c19
(current). Round 2 reviewed e3f63d7d8c727ae2c20d2a93fbc9d759e9508f51 and returned `NOT APPROVABLE` with
R2-B1 to R2-B10 (`docs/plans/v0.5.24-lock-spec-review/r2-answer.md`, your answer, stored byte for byte;
the prompt is `r2-prompt.md`).

The full diff of this round: `git diff e3f63d7d d89fceab` (15 files, 1726 insertions, 258 deletions;
2565 lines; SHA-256 of the diff text d4ee7ab13f2341775c465b70e04cbf324d560443beccba2d96c1b82489636cd6).
Review only the fixes, the diff and the unchanged text the diff interacts with. A blocker you newly
identify outside that scope still counts if it affects an approval or step; say which.

Decisions taken (not to be reopened; check only their implementation):
- Convergent reviews, item 1, quoted exactly:

> 1. **Blocking findings.** A finding blocks if it identifies an established breach, a missing
>    prerequisite, missing, invalid or unverifiable required evidence, or a concrete, plausible
>    scenario in which the artifact as written would produce a wrong verdict or criterion status or
>    breach an applicable rule. Identify the relevant state, step and consequence where needed to
>    establish the finding. Charter and lock-spec review prompts quote this item.

- DECIDE-V0524-R1, the maintainer's decisions after round 1:
  `docs/validation/v0.5.24/decide-v0524-r1-body.md` (comment 7604348042 on #218, byte for byte). Item 1
  chose option (a) for B2's open point (detection with a bound by construction: the frozen entry points
  write only named files of bounded size, a static test; the system's count of bytes the job wrote is
  recorded and counted as the largest of reservation, folder bytes and bytes written; any excess a
  stop). Item 2 approved the B8 rerun once as `check-3`. The rest was left to the agent.

The fixes and their evidence (lock-spec sections are of `docs/plans/v0.5.24-lock-spec.md`; the table is
also in `docs/plans/v0.5.24-lock-spec-review/README.md`, "Fixes before round 3"; per-case JUnit
outcomes, the failing line of each case, tested revisions and XML SHA-256 in `round-3/junit-outcomes.md`).
Before: `tests/test_v0524_c1.py` of this commit against `launch.py`, `compare/effective.py`,
`compare/run_c1.py` and `inputs.py` of e3f63d7d: 109 tests, 19 failed (the 19 new tests, each by
assertion), 90 passed. After: 109 of 109.

| Finding | Fix | Evidence |
|---|---|---|
| R2-B1 | Only the guard resumes the job: the launcher creates the process suspended in the job, writes its intent (`resuming.json`), sends the PID on the guard's stdin; the guard resumes it only within `READY_S` (60 s) of printing `ready` and only if the process is in the job (`IsProcessInJob`), so a guard that is gone or late resumes nothing. Its deadline starts at the resume. It reports `terminated` only after a `TerminateJobObject` call the system accepted and with no active process, retrying for at most `TERMINATION_S` (30 s); otherwise `not_gone`, which the launcher maps to a stop. An answer that never comes is `start_unconfirmed` (`started: null`): a start, never `not_run`, never rerun-eligible, a stop. The guard writes `guard.json` whole (resumed, outcome, termination time, accounting incl. written bytes). §7 | four tests (`test_r2_b1_*`): a late PID never resumed; a guard gone after `ready` (driven by replacing the guard process through the launcher's own `launch`): before, the job ran; an unanswered resume: before, exited 0; the guard's report with a process left: before, `terminated 0.505`. 20 synthetic trials (4 processes in a kernel loop) ended by the guard: at most 0.016 s (`round-3/termination-trials.json`, `termination_trials.py`) |
| R2-B2 | the job's stdout and stderr read through pipes, each kept to `STREAM_CAP` (1 MiB), the rest counted (`streams_dropped`); `inputs.json` at most 1 MiB, each of the run's four outputs at most 4 MiB, else not written (`OutputTooLargeError`; the run then stops with no `results/`); the static test asserts each write's destination expression (`ast.unparse`); a test sums the bounds of the steps still to run, with the run's Drive copy, against `DISK_RESERVE`. §7 | four tests fail before, pass after |
| R2-B3 | a before-entry longer than `BEFORE_BOUND` (32 KiB) refused before it is appended; an after-entry past `AFTER_BOUND` keeps a digest and count of its inventory and is a stop; `--close` computes the plan first (Drive folder, inventory with SHA-256 and size, every byte it will write), checks it against the reservation and the destination's free space before any write (past either: nothing copied, a stop), seals `close-plan.json`, and a retry must use the same Drive folder (`drive_differs`) with sources equal to the plan. §5, §7 | four tests fail before, pass after |
| R2-B4 | the intent is on disk before the guard may resume; `--recover`: no intent, `launcher_lost_unstarted`; intent with `guard.json`, `launcher_lost` with its accounting (written bytes checked against the reservation); intent without it, the stop `accounting_missing`; the intent's PID is among the PIDs that must be dead. §7 | two tests fail before, pass after |
| R2-B5 | processes left (launcher or guard): `pending.json`, no inventory, no after-entry, exit 4; `--close` refused while the job's name opens; `--recover` records `not_gone` as a stop once it no longer opens. §5, §7 | one test fails before, passes after |
| R2-B6 | `is_local`: UNC and device paths refused from their text; the drive type read from its letter; `lstat` from the root down refuses a symbolic link, junction or mount point; no `resolve()`. `check_repo`: no reparse point anywhere under `objects/` (`os.walk` with `lstat`). `entry_paths` calls `is_local` before `exists()`. §7 | two tests fail before, pass after (a probe recorder on `os.lstat`, `os.stat`, `Path.exists`, `Path.is_dir`, `Path.resolve`; a junction at `objects/pack`) |
| R2-B7 | a run requires `claim.lock.json` (`not_locked`); its before-entry records `lock_sha256`; a rerun's `lock_sha256`, `bundle_sha256`, `inputs` and `command` must equal the first attempt's before-entry (`rerun_differs_*`, nothing appended). §5 | two tests fail before, pass after |
| R2-B8 | the dispatch run 48654575825 on 6576f16d completed (last job 22:38:33Z) before the push run 48664556070 was created (22:39:14Z). §10 | `round-3/ci-order-6576f16d.json` (GitHub REST API) |
| R2-B9 | stop (b) is one #218 comment naming V; (b2)'s approval there is conditional on the receipt recorded after (b1) and on every §8 check passing. §2, §8 | records |
| R2-B10 | round 2's baselines re-driven through each revision's own entry points with the same fixture (version-detecting helpers in the test file): R3-3 (a launched run ended at its limit: 966c0155's `effective` gives `not_run` for the operator's statement "not launched"), B4 via `main` (a repository named only in the entry point's `--repo`, no `--input`: 966c0155 runs the job), B5 via the launcher (outputs and provenance rewritten consistently after the job: 966c0155 keeps criterion 3 met; its control, met before the rewrite, passes). R3-5: `round-3/test_before_r3_5.py` against v0.5.23's `budget.py`, the disk 10 MB under its stop point (0.8 GB) and a step needing 50 MB: admitted (fails); its control at 10 MB over: refused (passes); the v0.5.24 side at 10 MB under the cap: refused, at 50 MB under: admitted. §9 | `round-3/junit-outcomes.md`: each case's failing line and message |

Disclosed, not a fix: `check-1` to `check-3` ran under earlier launchers (lock-spec §7, "Disclosure").
The pack's diff is unchanged since round 2.

Check in particular:
1. Does each fix resolve its round-2 finding as stated, and is its evidence valid (a test that fails
   for the stated reason before and passes after, or the exact records)?
2. R2-B1/R2-B4: can a job now run without a guard, or a resumed job be recorded as not run, or its
   written bytes be lost without a stop?
3. R2-B3/R2-B5: can a close now write past the reservation, change its Drive folder, or inventory a
   live job?
4. Does the diff introduce a new path to a wrong verdict, criterion status or rule breach?

Output format:
- Verdict on the first line: `APPROVABLE` (no blocking finding) or `NOT APPROVABLE`.
- Then the blocking findings, numbered R3-B1, R3-B2, ..., each with: the lock-spec section (or file and
  line), the round-2 finding it concerns if any, the scenario (state, step, consequence), and the
  smallest edit that would resolve it.
- Then the non-blocking findings, numbered R3-N1, ..., each in one or two lines.
Do not modify any file. Do not use the network.
