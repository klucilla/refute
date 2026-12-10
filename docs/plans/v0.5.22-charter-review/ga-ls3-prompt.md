# Block GA: lock-spec of v0.5.22, round 3 of at most 5

Read only. Do not edit files. Do not run the author's code, Docker or anything that reaches the
network. You may run the repository's own tests with its virtual environment if you wish.

The working directory is a clean clone at `281e0227c648468409ae83388758c47950ae0c1a`, main's tip (not
yet pushed). It is round 2's commit `c71e0af42faa4dc86135d17ccc4234b83fccc673` plus one commit that
answers your round 2 (`git diff c71e0af4 HEAD`). The context, the files set at the lock stop and the
six questions of round 1 are unchanged.

## What changed, per round 2 finding

1. **Dispatch identity.** Runs are dispatched only with `--ref` set to a tag (`v0522-b2` for the
   nine synthetic runs, `v0522-run-1` and `v0522-run-2` for the real attempts), created by the
   agent at the commit `run_identity.py` passed and never moved. `run_identity.py` takes an
   optional `TAG` and fails (`tag`) unless the tag points at the checked SHA; `b3_check.py`
   requires `dispatch_tag` `v0522-b2` and every run's `head_branch` equal to it. Lock-spec
   section 7, "Run identity". Tests: `test_run_identity` (tag cases), `test_b3_check_requires_the_evidence`.
2. **Containment.** `host.docker` names each container (no `--rm`); on a timeout it kills the
   client, then `docker kill` and `docker wait`; after every container `container_state`
   (`docker inspect`, else `docker ps -a --filter name=`) must show it not running, or never
   created, before `docker rm -f` and before the host touches anything; unknown state counts as
   running. A container not seen stopped writes `meta/halted.json`: its command's paths are
   `halted`, no later command, C4 copy or install runs, `containers_stopped` (new containment
   key, in the scan schema) is false so the comparator does not run; a comparator not seen stopped
   makes `host.py finish` return 3 (no package). `regular_tree` now checks `.git` too; the C4 copy
   uses `symlinks=True` and is checked again. Lock-spec section 7, "Containers", "The scratch
   boundary". Test: `test_docker_waits_until_the_container_is_seen_stopped`.
3. **Embargo.** `replicate.yml`, package step: a real run logs the bare `scan-refused`; only a
   synthetic case logs the code. Section 7, "Log check"; section 8, item 2.
4. **Scan and verdict completeness.** `complete_results` stubs only files that are missing
   (`os.path.lexists`); a present file is never replaced, so a schema violation reaches the final
   scan; a present `verdicts.json` that fails the scan is not merged. `scan.py` requires `C1`,
   `C2` and `C3` in `verdicts`. Tests: `test_a_present_invalid_result_is_never_replaced`,
   `test_a_tainted_comparator_result_is_refused_through_the_full_path` (the row written after the
   comparator and before `complete_results`, `finish` and the scan), two new scan mutations.
5. **C2 regeneration.** `host.run_one`: a failed pre-delete (or a failed stdout install) gives
   `cleanup_failed` and the path is not copied; a container never started gives `not_started`
   (command `skipped`, stdout not installed); `halted` as above. `compare/common.HOST_FAILURES`;
   C2 items and C3 units with those states are `not_run` (not completed, INCONCLUSIVE). Section 4,
   rules 3 and 4; section 5. Tests: `test_run_one_records_refute_side_failures`,
   `test_host_failures_are_never_evaluated_units`.
6. **Target integrity.** `host.fetch` raises on another `HEAD` (and on a synthetic tree off its
   sums): `fetched` false, nothing installed or run. `compare/run.c3_inputs` lists C3's inputs from
   the reference tree (`selection/raw/**`, top-level `selection/*.py`, `selection/run_all.sh`), so
   omitted files count as `unlisted`. Sections 2 and 6. Tests: `test_fetch_never_runs_another_tree`,
   `test_c3_inputs_come_from_the_tree_not_from_the_sums`.
7. **(SHOULD) Caps.** Section 7, "Caps ledger": a table of pre-dispatch bounds per real attempt
   (downloads at most 0.83 GB, peak disk at most 4.7 GB), from the image's Docker Hub record
   (380.5 MB compressed, amd64), the GitHub trees of the pin (121.7 MB, 1 014 files) and of tag
   `v1` (79.5 MB), the wheel sizes in the author's `uv.lock` (82.2 MB, 13 wheels), `pins.json`
   (Zenodo 21.0 MB) and a local depth-1 clone of Refute (80.3 MB packed); the sampled figures are
   labelled estimates. The ledger charges the real attempts only: the synthetic runs read no
   scientific data and emit no case value, so under CLAUDE.md ("Process diet": caps count
   scientific executions only) they are recorded at stop (b2) but not charged.
8. **(SHOULD) C4.** `c4_patch.apply(selection, seed, pinned)`: the base is the reference tree's
   pinned script; the copy's script must be a regular file and is replaced with `O_EXCL`. A seed
   counts in `c4_runs` only when both containers started and stopped. `compare/c4.py` returns
   `not_run` when no seed reported. Section 9. Tests: `test_c4_patch_base_is_the_pinned_script`,
   `test_c4_reports_not_run_when_no_seed_ran`.

The bundle tests: 72, 70 passed, 2 skipped (symlink tests, on a Windows account without symlink
rights; they run on CI's Linux jobs), 0 failed.

## Question

Do these changes close round 2's findings without opening new ones? Answer the six questions of
round 1 again for the changed parts, and the verdict for the whole. Note: rounds 4 and 5 remain in
the lock budget; please put every remaining blocking issue in this answer.

## Answer format

- **First line:** `VERDICT: APPROVABLE` or `VERDICT: NOT APPROVABLE`.
- **Findings,** numbered. Each gives its severity (BLOCKING, SHOULD or NOTE), the file and line,
  and the smallest fix. BLOCKING only for what would make the lock wrong, unsafe or untestable.

Keep it short.
