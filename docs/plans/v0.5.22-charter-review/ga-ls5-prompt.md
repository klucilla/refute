# Block GA: lock-spec of v0.5.22, round 5 of 5 (the last of the lock budget)

Read only. Do not edit files. Do not run the author's code, Docker or anything that reaches the
network. You may run the repository's own tests with its virtual environment if you wish.

The working directory is a clean clone at `66bef98d24f50618f8bc1add71bc2957c5cfeed1`, main's tip (not
yet pushed). It is round 4's commit `15ebbd923a570c3fcc3f94204c2a5f32fbd1a73c` plus one commit that
answers your round 4 (`git diff 15ebbd92 HEAD`). Context and questions unchanged.

## What changed, per round 4 finding

1. `run_identity.rulesets_ok`: `rs.get("current_user_can_bypass") == "never"`, no default; test
   with the field absent (`test_run_identity`).
2. `host.snapshot`: an `os.open` failure after `lstat` saw a regular file returns `copy_failed`;
   test with a refused open (`test_snapshot_publishes_whole_copies_only`).
3. `host.run_one`: a failed pre-delete returns before the container (command `skipped`,
   `cleanup_failed`, every path `cleanup_failed`); `host.run` then sets `host_stop` `cleanup`
   and starts no later command (also after a failed stdout install). `container_state` reads
   `{{.State.OOMKilled}}`; `Ran.oom`; `run_one` records `oom`; `classify_command` returns
   `unknown`/`none` for `oom` before reading any log. Tests: `test_run_one_records_refute_side_failures`,
   `test_docker_waits_until_the_container_is_seen_stopped`, `test_attribution_never_reads_the_log_of_an_oom_kill`.
4. `c3.run`: a count key missing from `by_bodies` sets `missing_key`, so a non-zero search exit
   gives `absent_after_error` (`test_c3_missing_count_key_follows_the_exit_rule`).
5. `host.c4`: no copy or container when `run.json` has `host_stop` `disk`; `DISK_STOP` checked
   before each seed's copy and each container; `c4.json` `stop`. `provenance.host_stop`
   (`none`/`disk`/`cleanup`, in the scan schema) from `host.host_stop`; `b3_check` requires
   `none` in the valid cases. Tests: `test_c4_respects_the_disk_stop`, a b3 mutation.
6. `host.taint` `syn-row`: `scan.read_regular`, a new file (`O_EXCL`) renamed over `c2.json`; a
   FIFO raises `ScanError` without blocking (`test_taint_row_replaces_the_result_safely`).

Lock-spec sections 4 to 8 and 12 follow. Bundle tests: 83, 80 passed, 3 skipped (symlink and FIFO
tests on a Windows account; they run on CI's Linux jobs), 0 failed.

## Question

Do these changes close round 4's findings without opening new ones, and is the lock-spec with its
bundle now approvable for the lock stop? This is the last round of the budget: a NOT APPROVABLE
answer stops the block.

## Answer format

- **First line:** `VERDICT: APPROVABLE` or `VERDICT: NOT APPROVABLE`.
- **Findings,** numbered. Each gives its severity (BLOCKING, SHOULD or NOTE), the file and line,
  and the smallest fix. BLOCKING only for what would make the lock wrong, unsafe or untestable.

Keep it short.
