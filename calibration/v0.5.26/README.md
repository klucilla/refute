# Bundle of v0.5.26: the 54 rows of claim C1, its run and its verdict

Charter: [v0.5.26-charter.md](../../docs/plans/v0.5.26-charter.md), sections 4 to 7. Conditions: [v0.5.25-conditions-r2.md](../../docs/plans/v0.5.25-conditions-r2.md), as that
charter's section 8 reads them. Standard library and `git` only for what evaluates; nothing downloads, and the author's script is never imported or run. It comes from
`calibration/v0.5.25/` at `703914d340c690ba66461c66833ae37c1828f36b`, which is not edited.

| File | What it is |
|---|---|
| `c1_manifest.csv`, `pins.json`, `expected_inputs.json`, `inputs.py`, `compare/c1.py` | **carried, byte for byte**: the 54 rows; the pins; the locked input list (E2b's output); the input check, which is E4's command; the evaluator |
| `evidence.json` | the records of v0.5.25 that this phase reuses and the tools that made them, each with its SHA-256 and its commit; the private transcription; the fields of the four outputs |
| `compare/bundle.py` | the locked bundle, read once from the lock commit and compared with the lock and the disk by raw bytes; the fixed places; the one strict reader of the log |
| `compare/run_c1.py` | **the run.** The 54 rows on the pinned commit's objects; four outputs, finalized together by one rename |
| `compare/verdict.py` | the verdict table, the disclosure, the labels of the four earlier attempts and the declared limits |
| `compare/effective.py` | the state of the run and the verdict that takes effect, rebuilt from the records |
| `record.py`, `execute.py` | the recorder: **E4** or the run, once, between its two entries in the log; the run's result stays private |
| `check_bundle.py` | the checks before the lock and before each start |
| `dossier.py` | the dossier of a complete run, its recount, and its reproduction with one command |
| `gen_claim.py`, `claim.yaml` | the claim, generated from this folder's files, with the disclosure, the labels and the declared limits in full; every file is an attachment with a role |

**Not here:** the two audits, the page check and its parts, and all that served an incomplete run. They ran in v0.5.25, stay readable at their commits, and are bound to the lock through
`evidence.json`, an attachment: that is how C-11 is met for them and for the transcription, which are not copied.

## Rules these files apply
- **The predicates** and the author's expressions are those of v0.5.25, unchanged ([its README](../v0.5.25/README.md), "Rules these files apply").
- **`SHA256SUMS`, one name per file** (charter, 5.1). A line is 64 hexadecimal digits, a space, a space or one `*`, and a POSIX path relative to the repository's root. Leading `./`
  are removed before names are compared; names are case-sensitive. Any other form, or a second line for the same file, equal or not, makes the list malformed: Refute's side. Only one
  unambiguous line that differs from the verified bytes is the author's mismatch. An empty line says nothing and is passed over. The form of the author's real file is not known, and
  nobody looks at it before the run.
- **A value the evidence cannot hold** never counts as inside, and **a truth value is never a number**: such a row is in error, or stays outside with its type recorded.
- **Fixed places.** The clone is `.cache/v0526/clone` of the working checkout; the log, the after-record, the outputs and the dossier are found from there. No option names them.
- **A non-start is only what the log says** (5.2): whole entries state it and nothing contradicts it. Anything missing, older, torn or contradictory is `unresolved`, a stop. The comparator
  itself says that it starts, right before and right after it makes its folder: what becomes of the folder later does not decide it.
- **E4 comes first, or the run proves nothing.** The admission, the verdict and the recount ask the same question of the log (`bundle.e4_problem`): one E4 before the run, under the same
  lock, with the locked bundle and inputs, that left the locked `inputs.json` and nothing else.
- **A row in error excuses no file.** Every expression asks for its file before anything in it can fail, so a run asks for all of them, and a completed row needs each of its own verified.
- **Only a complete package has a dossier** (5.3), an `INCONCLUSIVE` one included. An incomplete run has no dossier, seal or copy. Outputs that no longer match the record of the end of the
  run are `evidence_lost`, never an incomplete run.

## The verdict table (`compare/verdict.py`)
The first line that applies decides. `FRAGILE` is never given.

| # | State | Verdict |
|---|---|---|
| 1 | A failure on Refute's side (an input missing, unreadable or not the fixed one; `SHA256SUMS` unreadable or malformed; a file of C1 not compared; the bundle changed during the run), or IDs that are not exactly the 54 | `INCONCLUSIVE` |
| 2 | A file C1 read differs from its one line in the author's `SHA256SUMS` | `NOT_REPRODUCIBLE` |
| 3 | Fewer than 54 rows completed; a row in error is not completed | `INCONCLUSIVE` |
| 4 | A completed row outside its predicate | `NOT_REPRODUCED` |
| 5 | 54 of 54 completed and inside | `REPRODUCED` |

## Order after the freeze
`V` is the frozen commit that the review verified, `K` the lock commit, `D` the SHA-256 of `claim.lock.json` at `K`. Every step after the lock runs in the one clean clone of `K`, with
the project's interpreter and `-I -B`.

1. **The evidence** (charter, section 4), in the checkout of `V`: `check_bundle.py evidence --out FILE`. A difference stops the lock.
2. **(b1) The lock,** after the approval, which names `V`, where `git status --porcelain --untracked-files=all` prints nothing: `refute lock calibration/v0.5.26/claim.yaml`. `K` has the
   one parent `V` and adds only the lock's two files.
3. **The check:** `check_bundle.py lock --commit K --frozen V --e4 no --out FILE`, with `FILE` outside the clone. Its receipt gives `D`. It also says whether E4 would be admitted. That
   matters: a refused call of `execute.py` is an attempt, and the tool starts nothing after it.
4. **E4:** `execute.py E4 --approval COMMENT --commit K --lock-sha256 D`. Its two entries are then pushed.
5. **The clone again:** the first one is deleted through `scripts/cache_guard.py` and made anew at the same place. The same check with `--e4 yes`.
6. **(b2) The run:** `execute.py C1 --approval COMMENT --commit K --lock-sha256 D`. Once.
7. **The verdict that takes effect:** `compare/effective.py --commit K --lock-sha256 D --out FILE`. Exit code 4 is a stop, with one exception: if the only thing not known is what a
   complete run used, the stop comes after the seal of step 8.
8. **The dossier of a complete run:** `dossier.py build`, then `refute seal`, and the seal pushed. If what the run used is not known, the stop is here, after the seal.
9. **The recount,** a separate process: `dossier.py recount --commit K --lock-sha256 D --core SEAL --out FILE`. It makes the whole core again from the sealed records.

Another start of E4 or of the run needs the maintainer's approval with its reason and exact procedure. These locked tools do not offer one.

**Reproduce it,** as a third party: `dossier.py reproduce --commit K --lock-sha256 D --repo R --out NEW`, then `refute check-dossier NEW --against ORIGINAL`. It runs the comparator in
`NEW.run` before it knows whether the package is complete; if it is not, it writes no dossier. That comparison allows a relative difference of 1e-6 between two numbers, or an
absolute one of 1e-12 (`src/refute/core/dossier.py`). For Refute itself it is a rerun, which needs its own approval.

## What this result will not show
"The author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the author's". It is not a blind confirmation, and the comparison rule was fixed after that
reading. C1 says whether the printed numbers follow from the published files. It says nothing about the data behind those files, or about the system itself. The recorder records and measures; it
**confines nothing** and enforces no cap.

## The conditions, as this phase reads them
The old text names the stops of v0.5.25: its "(c)", the close, is **(d)** here, and (c) is now the notice and the e-mail; its "(P1)" is history, carried by section 4.

| Conditions | Read here as |
|---|---|
| C-01, C-03 | four earlier attempts, not three |
| C-06 to C-09, C-34 | met by the evidence of v0.5.25, checked by hash; the evaluator's numeric protections are tested again |
| C-10, C-12 | `src/`, `pyproject.toml`, `uv.lock`, `.github/` and `.pre-commit-config.yaml` at `V` equal those at `703914d3` |
| C-11 | the files above by raw bytes; the old tools and the transcription through `evidence.json` |
| C-18, C-39 | E4 and the run only |
| C-20 | with section 5.1; C-22, C-24, C-29, C-35 and C-37 with 5.2, 5.3 and 5.5 |
| C-26 | the caps of section 9; its stop comes after the seal of a complete run |

Where the proof of each one is: [freeze/README.md](../../docs/validation/v0.5.26/freeze/README.md).

## The findings of the earlier attempts (C-04)
The [table of v0.5.25](../v0.5.25/README.md), "The findings of the earlier attempts", holds for v0.5.22 to v0.5.24 and for HL-1 to HL-6; what changed since is below. Tests are in
[`tests/test_v0526_run.py`](../../tests/test_v0526_run.py) unless another file is named. No finding is still blocking.

| Finding | State | Why |
|---|---|---|
| v0.5.22 to v0.5.24, closed by an audit, the page check or a pack test | carried | those tools are not here; `evidence.json` binds them and their records |
| v0.5.22 to v0.5.24, closed by a mechanism of the run | kept | the same tests, on this bundle: `test_check_*`, `test_package_*`, `test_states_of_a_run`, `test_one_buffer_feeds_everything` |
| v0.5.23 R3-4 and G-5, v0.5.25 F2, a torn log | kept | `bundle.log_entries` is the one reader; `test_nothing_starts_or_is_written_on_a_log_that_is_not_whole` |
| v0.5.24 R3-B7, v0.5.25 F4, a redirected repository | kept | `test_a_repository_that_leads_elsewhere_is_refused_before_git`, `test_the_recorder_refuses_a_repository_that_leads_elsewhere` |
| v0.5.25 F1, a run that never started could get a verdict | kept | `test_starts_of_the_run_that_fail` |
| F3, each input read twice | kept | `test_each_input_is_read_once_in_the_whole_execution` |
| F5, malformed lines of `SHA256SUMS` | kept, with G1 | `test_a_malformed_line_is_never_the_authors_mismatch` |
| F6, truth values in sums and conversions | kept | `test_a_truth_value_is_never_part_of_a_number` |
| F7, F8, records that contradict each other | kept | `test_package_whose_counters_and_failures_do_not_agree`, `test_package_whose_record_lists_another_file` |
| F9, the lock check on another source tree | kept | `test_check_refuses_a_lock_of_other_code`, `test_check_refuses_to_run_with_other_code_than_the_locks` |
| F10, F11, in `src/` | no change here | fixed in v0.5.25 beyond PACK-V0525 and accepted later (CLOSE-V0525, item 6); `tests/test_claim_lock_faults.py` |
| F12, the disk cap and an unknown use | kept; the stop is after the seal | `test_nothing_starts_over_the_disk_cap_or_when_it_is_not_known`, `test_a_use_that_is_not_known_stops_after_the_seal` |
| F13, the dossier's bytes | kept; the part on incomplete runs is gone | `test_dossier_holds_the_bytes_that_were_verified`; no incomplete run has a dossier |
| F14, recorded outcomes of the tests | kept | JUnit by case, with both commits, in the freeze record |
| **G1**, one file with two names | resolved | one name per file, 5.1: [`tests/test_v0526_regressions.py`](../../tests/test_v0526_regressions.py) |
| **G2**, an older log read as "not run" | resolved | fixed places, and a non-start only when stated: the same file; `test_records_that_contradict_the_run_are_never_a_non_start` |
| **G3**, partial outputs lost or changed, and certified | resolved by removal | no dossier of an incomplete run: the same file; `test_an_interrupted_run_has_no_dossier` |
| Delta N1, a `kind` that is not a string | resolved | the reader refuses it: `test_states_of_a_run`, `FAULTS` |
| Delta N2, two dispositions not named: B1 and B2 of [block HP's second round review](../../docs/validation/v0.5.25/round-review-hp-2/README.md), in the pack | resolved | fixed in the pack's version 3, in v0.5.25; `tests/test_claim_lock_faults.py`, `tests/test_replicate_pack.py` |
| Delta N3, two disclosures | kept | the form of the author's real `SHA256SUMS` is not known (above); `src/` changed beyond PACK-V0525 (F10, F11, above) |
| Freeze N6 and the [pack review's list](../../docs/backlog/v0.5.25-pack-review-findings.md) | open in the core, not blocking | this claim's roles are fixed words in `gen_claim.py`, and `refute replicate` is not used |
| R11, the claim hash and a YAML merge | protected here; open in the core | the raw bytes of `claim.yaml` are in the lock, and the file is the generated one: `test_the_claim_changed_after_the_lock_with_the_same_hash` |
| R12, an unreadable `src/` hides a root file's change | protected here; open in the core | `test_a_root_file_is_compared_whatever_happens_to_src`; with F6 of the freeze review, below |

The freeze review of this phase found eight blocking points at `85fc99cb`. Each was corrected once, with tests in
[`tests/test_v0526_freeze_findings.py`](../../tests/test_v0526_freeze_findings.py) that fail on that commit's bundle and pass on this one.

| Finding of v0.5.26's freeze review | State | What holds now; tests |
|---|---|---|
| F1, the run was admitted after an E4 whose record contradicts the lock | resolved | `bundle.e4_problem`, before the comparator: `test_f1_*` |
| F2, a verdict from a history with no valid E4 before the run, or of another bundle | resolved | the same question in `effective.py`, so in the recount too: `test_f2_*` |
| F3, the start read from what is left of the folder | resolved | the comparator says it: `run_c1.start_of`, `test_f3_*` |
| F4, one row in error excused files that other rows need | resolved | `effective.inputs_problem`: `test_f4_*`; `test_every_expression_asks_for_its_file_before_anything_can_fail` |
| F5, the dossier's environment read from the checkout | resolved | the bytes of `K`, as the lock knows them, in `bundle.load`: `test_f5_*` |
| F6, a damaged `refute` took the receipt of the root files with it | resolved | the clone's come first, and any failure leaves a receipt: `test_f6_*` |
| F7, a change of line ends after the lock was not called `TAMPERED` | resolved | `raw_bundle` in the receipt: `test_f7_*` |
| F8, the recount's receipt without its labels | resolved | `verdict.LABELS`, and no verdict if the recount fails: `test_f8_*` |
