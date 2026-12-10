# Codex review, round 2 of at most 3: the v0.5.23 lock-spec and its bundle (block HB, #218)

Same conversation as round 1. The working directory is now a fresh clean clone at
`35d10b6f8db37a53239975170c40d86ea7a01679`, which fixes round 1's findings (round 1 reviewed
`42ca6546`). Please answer in English.

**Question (answer exactly this):** Is this lock-spec and its bundle ready to be frozen as specified?
Answer APPROVABLE or NOT APPROVABLE; list blocking findings separately from non-blocking ones.

**Round 1's findings and their fixes** (see `git diff 42ca6546 35d10b6f`):
1. Freeze review on the wrong commit: lock-spec §2 now puts the freeze review on P (R plus the pack
   diff, the commit to be locked), after decision (0) and `ci_evidence P --level full`; a freeze review
   on R can only stop the phase (§2, §11).
2. Incomplete cache passing the check: `fetch.py` `check()` now hashes every blob of the pinned tree
   (recomputed SHA-1, never written or parsed); the tree has no network path any more (`fetch_commit`
   removed; lock-spec §4 explains why charter §3 is met: a failing cache is a stop before any run).
   Test: `test_the_check_fails_when_a_blob_is_missing`.
3. Bundle bytes and inventory: new `check_bundle.py` (lock-spec §8): disk files minus the two lock files
   = attachments = P's files; raw bytes against P's blobs. `gen_claim.py` refuses a top-level file
   with no role. Test: `test_the_bundle_check`.
4. Permissive revalidation: `revalidation/check_rows.py` now requires four conditions per row; each
   exception is a positive condition replacing exactly one check (`WORDS`, `TRANSLATED`, range rows);
   the literal is compared after the row's scale. The record was regenerated from the same inputs (still
   54 unchanged). Tests: `test_the_revalidation_leaves_a_mutated_row_unresolved` (scale, literal, page,
   word).
5. Local read failure as NOT_REPRODUCIBLE: `compare/run_c1.py` compares the SHA-256 recorded from the
   verified objects with well-formed `SHA256SUMS` lines; unreadable, malformed or duplicate lines, or a
   file not compared, give INCONCLUSIVE; `checked` counts every comparison; `SHA256SUMS` is in
   provenance. Tests: `test_a_malformed_sha256sums_is_inconclusive`, `test_author_sums_...`,
   `test_integrity_counts_every_comparison`.
6. Partial outputs: `run_c1.py` writes `results.partial/` and renames it to `results/` last; new
   `compare/effective.py` decides the effective outcome and the rerun's eligibility (any emitted output:
   no rerun), with the disclosure; lock-spec §5 step 3 and §7 (sealed after-entry contents). Tests:
   `test_an_interrupted_comparator_leaves_no_results_folder`, `test_the_effective_outcome`.
7. Caps: new `budget.py`: cumulative CPU (Python, and `git cat-file` via `GetProcessTimes`), bytes
   received (failed downloads included) and disk (phase folder plus the cached inputs); each step
   refuses to start at 80% of a cap (lock-spec §7). Test: `test_a_step_refuses_to_start_at_a_cap`.
Non-blocking: the pack validates the runner's type (`replicate-pack.diff`); the disclosure test covers
every v0.5.23 record named report, limits, close or gate, and §7 states the phase has one report.

**Facts recorded in this block (you cannot rerun them here):** `tests/test_v0523_c1.py` 38 of 38
passed; the pack's tests with the diff applied on a scratch clone, its environment created offline
from `uv.lock`, 46 of 46 (with `test_pack_discovery.py`), `uv.lock` byte-identical; the revalidation
exited 0 (54 unchanged); the new `fetch.py check` gave `PASS` on `.cache/v0522/inputs`. No manifest
expression was evaluated, and no export of the author's tree or comparator run on the author's files
took place.

The same context and maintainer decisions as round 1 apply. Do not create, edit or delete files. Do not
run tests or any network command. For each finding give the file and line, the problem, a scenario
where it bites, and the smallest fix.
