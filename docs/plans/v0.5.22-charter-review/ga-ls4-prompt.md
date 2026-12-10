# Block GA: lock-spec of v0.5.22, round 4 of at most 5

Read only. Do not edit files. Do not run the author's code, Docker or anything that reaches the
network. You may run the repository's own tests with its virtual environment if you wish.

The working directory is a clean clone at `15ebbd923a570c3fcc3f94204c2a5f32fbd1a73c`, main's tip (not
yet pushed). It is round 3's commit `281e0227c648468409ae83388758c47950ae0c1a` plus one commit that
answers your round 3 (`git diff 281e0227 HEAD`). The context, the files set at the lock stop and the
six questions of round 1 are unchanged.

## What changed, per round 3 finding

1. **Dispatch identity.** Two rulesets are locked in `workflow/` (`ruleset-tags.json`: rules
   `update` and `deletion` on `refs/tags/v0522-*`; `ruleset-branches.json`: rule `creation` on
   `refs/heads/v0522-*`; both `active`, `bypass_actors: []`). The maintainer creates them in the run
   repository before the first tag (a protection setting: the maintainer's, never the agent's).
   `run_identity.py CLONE SHA WORKFLOW [TAG RULESETS_JSON]`: with a tag it also fails `branch` when
   `refs/heads/TAG` or `refs/remotes/origin/TAG` exists, and `rulesets` unless both locked rulesets
   are present in the fetched list (each as `gh api repos/O/R/rulesets/<id>` returns it) with the
   same name, target, enforcement, include/exclude and rule types, `bypass_actors == []` and
   `current_user_can_bypass` `never`. GitHub's doc ("Available rules for rulesets", read
   2026-12-09): only users with bypass permissions can push to, delete or create a matching ref
   (`docs/plans/v0.5.22-charter-sources.md`, section 6). Test: `test_run_identity`.
2. **Reads after a halt.** `host.install` returns, recording `sandbox`, before listing the
   wheelhouse when the download container was not seen stopped. `host.taint` returns 2 after a
   halt and copies the `syn-raw` fixture from `regen/check/probe_out.txt` with `O_EXCL`. Tests:
   `test_install_reads_nothing_after_a_container_not_seen_stopped`, `test_taint_reads_the_host_copy_only`.
3. **Attribution.** `Ran.timed_out`; `run_one` records `timed_out`; `classify_command` returns
   `unknown`/`none` for `timed_out`, a negative, non-int or missing exit code before reading any
   log; `No space left on device` / `[Errno 28]` is `sandbox`. After the search command exits,
   `capture_search_logs` copies each regular `selection/out/log_s*.txt` into
   `meta/search_logs/` with `snapshot`; the classifier reads only that copy. Tests:
   `test_attribution`, `test_search_logs_are_captured_when_the_search_exits`.
4. **Snapshots.** `snapshot` writes `dest/rel.part-<hex>` (`xb`) and `os.replace`s it when whole;
   any `OSError` after the file was seen regular is `copy_failed` (also the caller's fallback),
   with the partial file removed. `copy_failed` is in `HOST_FAILURES`. `c3.run` reads a summary
   only when its recorded state is `regular`. Tests: `test_snapshot_publishes_whole_copies_only`,
   `test_c3_units`, `test_host_failures_are_never_evaluated_units`.
5. **Results.** `scan.read_regular` opens with `O_NOFOLLOW | O_NONBLOCK`, requires `S_ISREG` by
   `fstat`, reads at most `MAX_FILE + 1`; `scan_file` uses it, and `complete_results` reads
   `verdicts.json` through it before scanning and merging (the merged file is created new and
   renamed over). Stubs, `provenance.json` and `status.json` are created with `O_EXCL | O_NOFOLLOW`;
   `finish` returns 3 if either host file exists, which fails the package step (`set -e`) before
   the scan, so no package. Tests: `test_finish_never_overwrites_a_result`,
   `test_complete_results_never_opens_a_special_file` (FIFO; skipped on Windows, runs on CI Linux).
6. **(SHOULD) Caps.** The table is "planning estimates ... not guarantees". Zenodo files are read
   in blocks, at most the pinned size plus one byte. `DISK_STOP` (10 GiB growth since the first
   sample): after each author command, if exceeded, later commands are skipped (`disk_stop` in
   `meta/run.json`) and the comparator still runs. Section 7, "Caps ledger".

`claim.yaml` regenerated (69 attachments). Bundle tests: 78, 75 passed, 3 skipped (symlink and
FIFO tests on a Windows account; they run on CI's Linux jobs), 0 failed.

## Question

Do these changes close round 3's findings without opening new ones? Answer the six questions of
round 1 again for the changed parts, and the verdict for the whole. Round 5 is the last of the lock
budget; if anything still blocks, list every remaining blocking issue now with its smallest fix.

## Answer format

- **First line:** `VERDICT: APPROVABLE` or `VERDICT: NOT APPROVABLE`.
- **Findings,** numbered. Each gives its severity (BLOCKING, SHOULD or NOTE), the file and line,
  and the smallest fix. BLOCKING only for what would make the lock wrong, unsafe or untestable.

Keep it short.
