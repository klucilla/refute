Round 2 of at most 3 in this thread (Convergent reviews, item 3: a delta round). Read-only. Answer in English only.

Repository: the working directory, a clean clone now at commit e3f63d7d8c727ae2c20d2a93fbc9d759e9508f51
(current). Round 1 reviewed 72e6b54732bc9b495f25f7ea9bb630f07a6cce5b and returned `NOT APPROVABLE` with
B1 to B12 (`docs/plans/v0.5.24-lock-spec-review/r1-answer.md`, your answer, stored byte for byte).

The full diff of this round: `git diff 72e6b547 e3f63d7d` (22 files, 3801 lines, SHA-256 of the diff
text c72366f265a90a19422896a96ad6d4d4168c62df5248b7c495292f71e2c38828). Review only the fixes, the
diff and the unchanged text the diff interacts with. A blocker you newly identify outside that scope
still counts if it affects an approval or step; say which.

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
  stop). Item 2 approved the B8 rerun once as `check-3`. B1, the rest of B2, and B3 to B12 were left to
  the agent.

The fixes and their evidence (lock-spec sections cited are of `docs/plans/v0.5.24-lock-spec.md`; the
table is also in `docs/plans/v0.5.24-lock-spec-review/README.md`, "Fixes before round 2"; per-case JUnit
outcomes, tested revisions and XML SHA-256 in `round-2/junit-outcomes.md` there):

| Finding | Fix | Evidence |
|---|---|---|
| B1 | `launch.py`: a guard process (`--guard`), started before the job with its own handle to the named job, ends it at the reservation less 30 s whatever the launcher does, and at once if the launcher's process ends; it is never ready without both handles; it measures its termination (`guard_termination_s`). §7 | `test_b1_...`: kill disabled, a kernel-heavy job; before (966c0155): ended by the system's limit after 153.9 s wall at a 4 s limit; after: `guard_limit`, wall ≤ 4 s |
| B2 | decision 1 (a): `job_write_bytes` from the job's I/O accounting (class 8, WriteTransferCount) counted; copies refused by size and destination free space before writing; a run's reservation held through `--close` (effective.json, Drive copy, manifest); static test of the entry points' writes. §7, §5 | transient-write and copy tests fail before, pass after |
| B3 | an exclusive lock (`.cache/v0524/launcher.lock`) over start, close and recovery; records written whole then renamed, never overwritten; recovery requires the named job not to open and no recorded PID alive, and completes a run's sealed record by its hash; `--close` resumable. §7, §5 | three B3 tests fail before, pass after |
| B4 | checked paths derived from the entry point's arguments (`entry_paths`); a repository with any alternates, a `commondir` or a `.git` file refused; inherited `GIT_*` removed from the child's and the launcher's git environments. §7 | three B4 tests fail before, pass after |
| B5 | `effective.criterion3`: exact inventory incl. `SHA256SUMS`, `author_commit`, the four result files equal to the sealed after-entry's `files_sha256`. §5 | two new provenance cases and the sealed-output test fail before, pass after |
| B6 | `run_c1.Source`: an unfixed buffer raises `InputError("not_fixed")` at its hash check; never stored or evaluated. §5 | the R3-2 test's new assertion (row value None, status error) fails before, passes after |
| B7 | causes from the launcher's evidence (`start_failed` when never resumed; `guard_limit` by exit code 98 and the guard's report; `os_time_limit` by the system's code with user time at the limit; `disk_full` only with the job's last error line and the drive below 1 MiB); `effective.py` takes no operator flags and reads the run log and sealed after-entry; a second run needs `--prior` naming a closed, eligible (or `not_run`) first run, and its before-entry carries the SHA-256 of the first run's after and closed log lines. §5, §7 | five B7 tests fail before, pass after |
| B8 | `check_rows.on_page`: no number continues past a digit end of the excerpt (a digit, or a point and a digit); `revalidate.py --pages-sha256`. check-3 ran once through the launcher after the fix was committed and pushed (`d7f37577`, `65716bd5`): 54 of 54 `unchanged`, no row changed, CSV byte for byte check-2's. §3 | 69 tests: 5 failed before, 69 of 69 after |
| B9 | `scripts/ci_evidence.py 6576f16d --level full` (run 48654575825, created 21:43:36Z) before `main` moved to it (push run 48664556070, 22:39:14Z). §10 | `round-2/ci-evidence-6576f16d.txt` |
| B10 | the pushed lock SHA and its parent V as a receipt; (b2)'s separate approval names it; V the freeze-verified commit. §2, §8 | records |
| B11 | before and after on the same test file (launcher, effective.py, run_c1.py of 966c0155 vs the fix); both R3-3 states through the launch records. §9 | 87 tests: 20 failed before, 67 passed; 87 of 87 after |
| B12 | the header and §10: OPEN-V0524 item 1 controls; hash-only approvals; criterion 2 unmet, 3 to 5 `not run`; the close is the maintainer's. | records |

Disclosed, not a fix: `check-3` ran under the launcher of `65716bd5`, before the B1 to B7 fixes, so its
after-entry has no guard or written-byte count (lock-spec §7, "Disclosure"; §4). The pack's diff
(`replicate-pack.diff`) changed since 72e6b547 to fix its own review's three blockers (§10).

Check in particular:
1. Does each fix resolve its finding as round 1 stated it, and is its evidence valid (a test that fails
   for the stated reason before and passes after, or the exact records)?
2. B1: is the CPU reservation now an upper bound through termination with the launcher's watchdog
   stalled, and is the 30 s termination allowance supported?
3. B2 under decision 1 (a): does the written-byte count, held reservation and copy refusal implement
   the decision?
4. B3 and B7: can two launchers, a launcher and a recovery, or a close and a start still release a
   reservation twice or mislabel an outcome? Is the rerun's trigger verified and linked as charter §8
   requires?
5. Does the diff introduce a new path to a wrong verdict, criterion status or rule breach?

Output format:
- Verdict on the first line: `APPROVABLE` (no blocking finding) or `NOT APPROVABLE`.
- Then the blocking findings, numbered R2-B1, R2-B2, ..., each with: the lock-spec section (or file and
  line), the round-1 finding it concerns if any, the scenario (state, step, consequence), and the
  smallest edit that would resolve it.
- Then the non-blocking findings, numbered R2-N1, ..., each in one or two lines.
Do not modify any file. Do not use the network.
