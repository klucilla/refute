# Bundle of v0.5.27: claim C1, verified by recomputation

Charter: [v0.5.27-charter.md](../../docs/plans/v0.5.27-charter.md), sections 4 to 11. Conditions: [v0.5.25-conditions-r2.md](../../docs/plans/v0.5.25-conditions-r2.md), as that
charter's section 8 reads them. Standard library and `git` only for what evaluates; nothing downloads, and the author's script is never imported or run. It comes from
`calibration/v0.5.26/` at `55caa92e7d43849b7ed8e71ff233e94e96662bec`, which is not edited. **Removed, not fixed:** the recorder (`record.py`, `execute.py`), the admission,
`state_of_run()` and its states, `start_of()`, and the strict log reader. No code reads the run log to admit, classify or decide.

| File | What it is |
|---|---|
| `c1_manifest.csv`, `pins.json`, `expected_inputs.json`, `inputs.py`, `compare/c1.py`, `evidence.json` | **carried, byte for byte** from v0.5.26 (the first five as at v0.5.25): the 54 rows; the pins; the locked input list (E2b's output); the input check, which is E4's command; the evaluator; the records of v0.5.25 that this phase reuses and the twelve tools that made them, each with its SHA-256 and source commit |
| `compare/bundle.py` | the locked bundle, read once from the lock commit and compared with the lock and the disk by raw bytes; the fixed places; `listing`, which names what a folder holds without following or opening anything; the locality checks |
| `compare/run_c1.py` | **the comparison.** The 54 rows on the pinned commit's objects; four outputs, finalized together by one rename |
| `compare/package.py` | whether four outputs are a complete package (`problems_of`): the verdict rebuilt from the rows |
| `compare/verdict.py` | the verdict table, the disclosure, the labels of the five earlier attempts and the declared limits |
| `logger.py` | **the logger:** E4, C1 or V1, once, between a before-entry and an after-entry of the log, with one wall bound; the result stays in a private after-record |
| `check_bundle.py` | the evidence check (section 4) and the lock check (sections 5.7 and 6) |
| `dossier.py` | the core of a complete C1, V1's annex, the recount, and the reproduction with one command |
| `gen_claim.py`, `claim.yaml` | the claim, generated from this folder's files, with the disclosure, the five labels and the declared limits; every file is an attachment with a role |

**Not here:** the two audits, the page check and its parts. They ran in v0.5.25, stay readable at their commits and are bound to the lock through `evidence.json`, an
attachment, by SHA-256 and source commit (`tools`, all at `96f8ddf4`; `records` and the private transcription at `703914d3`): that is how C-11 is met for them, for the retired
recorder of v0.5.25 that ran E1b to E3b, and for the transcription, none of which is copied (N7).

## Rules these files apply
- **The predicates** and the author's expressions are those of v0.5.25, unchanged ([its README](../v0.5.25/README.md), "Rules these files apply").
- **`SHA256SUMS`, one name per file** (5.1), as in [v0.5.26](../v0.5.26/README.md): only one unambiguous line that differs from the verified bytes is the author's mismatch;
  any other form is malformed, Refute's side. Empty lines are ignored. Nobody looks at the author's file before E4.
- **A value the evidence cannot hold** never counts as inside, and **a truth value is never a number**.
- **Fixed places.** The clones are `.cache/v0527/e4`, `c1` and `v1` of the working checkout, one per execution; the log, the private records and the dossier are found from
  there. No option names them.
- **The log is a record of conduct** (5.2): `docs/validation/v0.5.27/run-log.jsonl`, append-only. The logger writes it and never reads it. An execution begins when its
  before-entry is written and is consumed from then on. A missing or torn entry is a stop, recorded by the operator as an incident (`logger.py note --text ...`); nothing is
  inferred from it and nothing is retried. A failed prerequisite is a `prerequisite_failed` entry: nothing began, and another start needs its own approval.
- **Complete** (5.3) means: ended by itself within its bound with exit code 0, exactly the four outputs, provenance bound to K and D, and `problems_of` finds nothing. Anything
  else is not complete, whatever the reason; for C1 that is `INCONCLUSIVE` in the private record and a stop, with no dossier, seal or copy. No code says which reason it was.
- **Public fields are an allowlist** (`logger.PUBLIC`, C-28, N11): ids, times, exit code, timeout, interruption, elapsed seconds, `complete` and `equal` as yes or no, and the
  SHA-256 of the private after-record. A test runs opposite outcomes and finds the same public entries and the same printed lines.
- **A row in error excuses no file**, and every input is read once, by the comparator itself.
- **A package holds only what the comparator writes** (build review, B5): a row is `pass` or `fail` with a number, `fail` with no value and the name of a type the evidence
  cannot hold, or `error` with one of the comparator's own tokens (`package.ROW_ERRORS`, read again from its sources by a test); a tree that was not verified read no input.
- **Precedence is as approved** (build review, B6, not changed): a file C1 read that differs from its line of the author's `SHA256SUMS` gives `NOT_REPRODUCIBLE` even when
  no row completed. The mismatch is shown by the author's own checksums under valid provenance; it is not a `PASS`, and the checksum check has examined data.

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
`V` is the frozen commit that the freeze review verified (the first frozen commit, if a fix followed, is recorded apart: N10), `K` the lock commit, `D` the SHA-256 of
`claim.lock.json` at `K`. Every program runs with the project's interpreter and `-I -B`, CPUs 8 to 31, BelowNormal, inherited from the window that starts it.

1. **The evidence** (section 4), in the checkout of `V`: `check_bundle.py evidence --out FILE`. A difference stops the lock.
2. **(b1) The lock,** where `git status --porcelain --untracked-files=all` prints nothing: `refute lock calibration/v0.5.27/claim.yaml`, committed as `K` and pushed; GitHub's
   push run of `K` is kept with the lock's evidence.
3. **The lock check**, in a fresh clean clone of `K` at `.cache/v0527/e4`: `check_bundle.py lock --commit K --frozen V --out FILE`, `FILE` outside the clone. Its receipt gives `D`.
4. **E4:** `logger.py E4 --approval N --commit K --lock-sha256 D`, from that clone. It runs `inputs.py` in `calibration/v0.5.27/` and copies the `inputs.json` it writes to
   `.cache/v0527/e4-out/`; complete means equal to the locked one. The `e4` clone is then deleted through `scripts/cache_guard.py`; it is not used again.
5. **(b2) C1:** a fresh clean clone at `.cache/v0527/c1`, then `logger.py C1 --approval N --commit K --lock-sha256 D`. Once.
6. **The core, at once:** `dossier.py build --commit K --lock-sha256 D` in that clone, then, from the working checkout, `refute seal .cache/v0527/dossier`; the core's SHA-256 `X` alone is pushed at
   once, as an empty commit `S` whose message holds it.
7. **V1:** a fresh clean clone at `.cache/v0527/v1`, then `logger.py V1 --approval N --commit K --lock-sha256 D --seal-commit S --core-sha256 X`, which cites the seal
   commit and the core. The operator compares the command and environment of C1's and V1's before-entries (the interpreter, the child's names and the SHA-256 of their
   values, `git` and its SHA-256); a difference is a stop, and the recount refuses it.
8. **The annex, at once:** `dossier.py annex --commit K --lock-sha256 D` in V1's clone; the `ANNEX.json` SHA-256 it prints is pushed at once.
9. **The recount,** a separate process: `dossier.py recount --commit K --lock-sha256 D --core X --annex A --out FILE`, `FILE` private under `.cache/v0527/`. Besides the core and the annex, it reads the log as
   verification (5.2): E4, C1 and V1 each began once, in that order, under `K` and `D`, and ended complete (V1 equal), each after-entry citing its private after-record, whose
   inventory it checks (E4's `inputs.json` is the locked one); `S` is on `origin/main`, after `K`, and holds `X`.

Before each step the operator reads the log against the approvals, `K`'s push run, E4's output and the pushed seal. There is no retry, resume or other mode. Another start
needs the maintainer's approval with its reason and exact procedure.

**The seal** (N3) is `refute seal`: `SEAL.json` holds the SHA-256 of the core's deterministic archive (`refute-seal-1`: a ZIP of the core's files in sorted order with fixed
timestamps, `src/refute/core/seal.py`) and the list of its files. One paper, one core: the per-paper hash is `core_sha256`, and a combined hash
(`seal.combined_sha256({"c1": core_sha256})`) is only computed if a set of dossiers is published. Each push is the hash alone, at once: the core's after step 6, the
`ANNEX.json`'s after step 8.

**Reproduce it,** as a third party: `dossier.py reproduce --commit K --lock-sha256 D --repo R --out NEW`, then `refute check-dossier NEW --against ORIGINAL`. That comparison
allows a relative difference of 1e-6 or an absolute one of 1e-12. For Refute it is a rerun, which needs its own approval: V1 is the approved one, and its annex gives the reproduced outputs without another
execution (C-37, N8; a synthetic test runs the full one-command reproduction).

## Caps by a bound fixed beforehand (section 10; N4, N5)
- **CPU.** The logger holds one wall bound of 120 s counted from its first line (`logger.LOADED`), its prerequisites included: each `git` call it makes has 60 s, a start
  with less than 60 s of the bound left for the child begins nothing, and the child gets what is left minus 5 s kept for its end, the inventory and the after-entry. On a
  timeout `subprocess.run` kills the child by its handle and waits for it; the comparator's `git cat-file` child ends when its input closes. The process tree inherits the
  affinity of CPUs 8 to 31, so one execution uses at most 120 s × 24 CPUs = 2,880 CPU-s, and E4, C1 and V1 at most 8,640 CPU-s, 2.4 CPU-h. **Before each start** the
  operator records with `logger.py note` the CPU-s used so far: every entry's `whole_seconds` × 24 (a before-entry without its after-entry at 120 s; `prerequisite_failed`
  entries included). A start needs that sum plus 2,880 to be at most 8,640; if the log cannot be read whole, the use is not known, and that is a stop. `whole_seconds` over
  120 is an erratum.
- **Disk, 2 GB peak.** A clone of `K` is about 563 MB (474,688,306 bytes of tracked files and an 84.46 MiB pack at `c29513ad`, measured again at `V`). The cached inputs are
  193,147,422 bytes (v0.5.25's run log, E1b's before-entry; they are not opened to measure them). Each execution's folder is bounded at 100 MB (four outputs of at most 4 MiB
  each), and so is each execution's temporary folder. The core, its staging and the annex hold the claim, the outputs and the log, under 20 MB each; E4's copied output and the
  private records under 1 MB each; the seal's archive is made in memory. Since the `e4` clone is deleted before C1's clone is made, at most two clones exist at once:
  2 × 563 + 193 + 3 × 100 + 1 + 3 × 20 + 1 = 1,681 MB. The review clones `.cache/v0527r/clone` and `.cache/v0527b/clone` are deleted before E4.
- **Downloads: 0 bytes.**

## What this result will not show
"The author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the author's". It is not a blind confirmation, and the comparison rule was
fixed on 2026-12-12, after that reading. F10 and F11 changed `src/` beyond PACK-V0525 (CLOSE-V0525, item 6). C1 says whether the printed numbers follow from the published
files, nothing about the data behind them or the system itself. The logger confines nothing and enforces no cap.

**After the run** (N9, N12): an error of Refute's that the author shows follows [`docs/right-of-reply.md`](../../docs/right-of-reply.md); the e-mail's draft and the report say
so. A limits-only gate stays mandatory, the gate closes nothing, and any later approved execution needs its caps and any amendment first.

## The findings of the earlier attempts (C-04)
The [table of v0.5.25](../v0.5.25/README.md), "The findings of the earlier attempts", holds for v0.5.22 to v0.5.24 and HL-1 to HL-6. Tests are in
[`tests/test_v0527_run.py`](../../tests/test_v0527_run.py). No finding of the earlier attempts is still blocking; this build's review has its own table below. "Gone" means its mechanism was removed;
`test_nothing_reaches_what_was_removed` shows that no entry point reaches it.

| Finding | State | Why; tests |
|---|---|---|
| v0.5.25 F1, a run that never started could get a verdict | resolved | a verdict needs a complete package; any C1 that began and is not complete is `INCONCLUSIVE`: `test_an_execution_that_is_not_complete_*` |
| F2, a torn log | gone | no code reads the log to decide; the core refuses a torn log: `test_the_logger_never_reads_the_log`, `test_no_core_from_what_is_not_the_end_of_a_complete_c1` |
| F3, each input read twice | kept | `test_one_buffer_feeds_everything` |
| F4, a redirected repository | kept | `test_a_repository_that_leads_elsewhere_*` |
| F5, malformed lines of `SHA256SUMS` | kept, with G1 | `test_a_malformed_line_is_never_the_authors_mismatch` |
| F6, truth values in sums and conversions | kept | `test_a_truth_value_is_never_part_of_a_number` |
| F7, F8, records that contradict each other | kept | `test_package_*` |
| F9, the lock check on another source tree | kept | `test_check_refuses_a_lock_of_other_code`, `test_check_refuses_to_run_with_other_code_than_the_locks` |
| F10, F11, in `src/` | no change here | fixed in v0.5.25, accepted in CLOSE-V0525, item 6; `tests/test_claim_lock_faults.py` |
| F12, the disk cap and an unknown use | gone | caps are bounds fixed beforehand (above); nothing measures a use |
| F13, the dossier's bytes | kept | `test_the_core_holds_the_bytes_that_were_verified` |
| F14, recorded outcomes of the tests | kept | JUnit by case, with both commits, in the freeze record (pending until the freeze) |
| G1, one file with two names | kept | `test_two_spellings_of_one_file_are_a_repeated_line` |
| G2, an older log read as "not run" | gone | no state is read from the log |
| G3, partial outputs certified | resolved | only a complete package has a core: `test_an_execution_that_is_not_complete_*` |
| v0.5.26 F1, a run admitted after an E4 that contradicts the lock | gone | no admission; the operator and the gate read E4's entries and output |
| F2, a verdict from a history with no valid E4 | gone | the verdict rests on a complete package bound to K and D, its seal, V1 and the recount |
| F3, the start read from the folder | gone | an execution begins at its before-entry |
| F4, a row in error excused files that other rows need | kept | `package.inputs_problem`; `test_every_expression_asks_for_its_file_before_anything_can_fail` |
| F5, the dossier's environment from the checkout | kept | the bytes of `K` in `bundle.load`: `test_from_the_lock_check_to_the_recount_and_a_reproduction` |
| F6, a damaged `refute` took the receipt of the root files | kept | `test_a_root_file_is_compared_whatever_happens_to_src` |
| F7, a change of line ends after the lock | kept | `raw_bundle`: `test_bundle_changed_on_disk_after_the_lock`, `test_the_raw_bundle_never_opens_a_link_or_an_unknown_name` |
| F8, the recount's receipt without its labels | kept | `test_from_the_lock_check_to_the_recount_and_a_reproduction` |
| D1, the raw-bytes inventory read a link | resolved | `bundle.listing`, nothing opened before it is classed: `test_the_raw_bundle_never_opens_a_link_or_an_unknown_name` |
| B1, `git clean` and unguarded deletions in the tests | resolved before the charter | `remove_inside`, `test_remove_inside_deletes_only_inside_the_test_folder`, `test_no_git_clean_in_the_phase_tests` |
| B2, an earlier after-record admitted E4 again | gone, and guarded | no admission; the logger refuses to begin beside its own after-record: `test_prerequisites_that_fail_begin_nothing` |
| B3 and the gate's G-01, a refusal or a `started: false` read as a non-start | gone | no state is read from entries or records |
| B4, a call with its options in another order left no entry | gone | nothing reads refusals; a call that is not understood writes nothing and begins nothing: `test_a_call_that_is_not_understood_writes_nothing` |

The round's final review of this build (Codex, before the freeze; [its record](../../docs/validation/v0.5.27/build-review/)) found nine blocking findings. Each fix has a test
that fails on the reviewed build and passes after it (JUnit of both, by case, in that record).

| Build review | State | Tests |
|---|---|---|
| B1, D1 through the whole lock check | resolved: the inventory comes first, the code is checked against `K`'s lock, and nothing else reads a folder that is not the locked one | `test_b1_the_whole_lock_check_opens_nothing_behind_a_link` |
| B2, deletions in the tests outside the guard | resolved | `test_b2_no_test_of_this_file_deletes_but_through_remove_inside` |
| B3, the recount without the order or E4 | resolved: `dossier.history_problems`, and `S` must hold the core | `test_b3_the_recount_checks_the_order_and_the_completion_evidence` |
| B4, the receipt checked in part | resolved: the whole bytes of `dossier.receipt_of` | `test_b4_the_recount_checks_the_whole_receipt` |
| B5, rows the comparator never writes | resolved: `package.ROW_ERRORS`, the keys of each form | `test_b5_*` |
| B6, zero completed rows and a mismatch | kept as approved (above); for the maintainer | `test_verdict_table` |
| B7, a weak identity of the environment | resolved: the values' SHA-256, `git`, the interpreter that ran | `test_b7_v1_in_another_effective_environment_did_not_run_as_c1` |
| B8, the private records | resolved: C1's carries the labels; V1's gives no outcome | `test_b8_the_private_records_carry_the_labels_and_v1_gives_no_outcome` |
| B9, the bound did not hold the prerequisites | resolved: the bound counts from the first line, `git` has a timeout | `test_b9_a_start_with_too_little_of_its_bound_left_begins_nothing` |

R11 and R12 stay protected as in v0.5.26 (section 6): `test_the_claim_changed_after_the_lock_with_the_same_hash`, `test_a_root_file_is_compared_whatever_happens_to_src`.

## The 36 conditions
As the charter's section 8 disposes them; where the proof of each one is: the freeze record, `docs/validation/v0.5.27/freeze/`.
