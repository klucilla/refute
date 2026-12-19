# Bundle of v0.5.29: claim C1, the last attempt, under Amendment 1

Charter: [v0.5.29-charter-final.md](../../docs/plans/v0.5.29-charter-final.md), sections 5 to 13; eligibility after X1:
[determination-final.md](../../docs/plans/v0.5.29-eligibility/determination-final.md), adopted in OPEN-V0529, item (c). Conditions:
[v0.5.25-conditions-r2.md](../../docs/plans/v0.5.25-conditions-r2.md), as section 8 of the [v0.5.27 charter](../../docs/plans/v0.5.27-charter.md) reads them, with the changes of
this charter's section 8. Standard library and `git` only for what evaluates; nothing downloads, and the author's script is never imported or run. It is copied from
`calibration/v0.5.27/` at `V = 6d48396fd5898c5aa0f6ee4aeb39ba52a3b539b1`, which is not edited; only the changes of the charter's section 5 were made.

## What differs from V's folder, file by file (charter, section 5)

| File | Against `calibration/v0.5.27/` at V | Why |
|---|---|---|
| `c1_manifest.csv`, `pins.json`, `expected_inputs.json`, `inputs.py`, `compare/c1.py` | **byte for byte** | the five carried files (as at v0.5.25) |
| `compare/run_c1.py` | **byte for byte** (its docstring keeps V's path) | the comparison |
| `evidence.json` | **byte for byte** | the records of v0.5.25 that this phase reuses, by SHA-256 and source commit |
| `compare/verdict.py` | **byte for byte** in the docstring and from `COUNTERS =` to the end (the table and its precedence) | `LIMITS` gains v0.5.27's and v0.5.28's labels, literally as in ROADMAP.md; `DECLARED` gains the declared limit of the charter's section 3 and the X-01 sentence of its section 2, both literally (change 3, as AMEND-V0529-1 amends it) |
| `compare/package.py` | `row_problem`: an error row with the token `not_recordable` may name its `value_type` (not `int` or `float`) | **F3 (b)**: the comparator writes that form (`run_c1.rows_of`), and V refused its own package (change 1) |
| `check_bundle.py` | `main`'s default `top` is the clone the checker was started from, `Path(os.path.abspath(__file__)).parents[2]`, not the resolved `bundle.TOP` | **F1 (b)**: a junction in the clone is then refused by the existing inventory (change 2) |
| `compare/bundle.py` | `FOLDER`, `PHASE` and the docstring's folder | phase names (change 4) |
| `logger.py` | the log's path, the clones' folder and the usage lines | phase names (change 4) |
| `dossier.py` | the dossier's title and the phase path of its reproduction command | phase names; A3 of the charter review (change 4) |
| `gen_claim.py`, `claim.yaml` | the claim's id, date, header, the earlier attempts and the authority; `claim.yaml` regenerated | phase metadata; N3 of the charter review (change 4) |
| `README.md` | rewritten | this file (change 4) |

Tests: [`tests/test_v0529_run.py`](../../tests/test_v0529_run.py), from `tests/test_v0527_run.py` at V with this phase's folders (change 5). `test_what_is_carried_is_byte_for_byte_that_of_v0527`
compares the byte-for-byte files and the verdict table with `calibration/v0.5.27/`; the two (b) tests of [step 2](../../docs/plans/v0.5.29-findings-under-amendment-1.md) are
ported as `test_f1_*` and `test_f3_*`; `test_a3_*` runs the reproduction command taken from a synthetic dossier; `test_a1_*` and the dossier flow check the two
literal texts of AMEND-V0529-1, taken from the charter, in the verdict, the claim and the dossier.

| File | What it is |
|---|---|
| `compare/bundle.py` | the locked bundle, read once from the lock commit and compared with the lock and the disk by raw bytes; the fixed places; `listing`, which names what a folder holds without following or opening anything; the locality checks |
| `compare/run_c1.py` | **the comparison.** The 54 rows on the pinned commit's objects; four outputs, finalized together by one rename |
| `compare/package.py` | whether four outputs are a complete package (`problems_of`): the verdict rebuilt from the rows |
| `compare/verdict.py` | the verdict table, the disclosure, the labels of the seven earlier attempts and the declared limits |
| `logger.py` | **the logger:** E4, C1 or V1, once, between a before-entry and an after-entry of the log, with one wall bound; the result stays in a private after-record |
| `check_bundle.py` | the evidence check and the lock check |
| `dossier.py` | the core of a complete C1, V1's annex, the recount, and the reproduction with one command |
| `gen_claim.py`, `claim.yaml` | the claim, generated from this folder's files, with the disclosure, the seven labels and the declared limits; every file is an attachment with a role |

## Rules these files apply (unchanged from V unless said)
- **The predicates** and the author's expressions are those of v0.5.25 ([its README](../v0.5.25/README.md), "Rules these files apply"); rule 4.3, the manifest and C1-45 are not changed.
- **`SHA256SUMS`, one name per file**: only one unambiguous line that differs from the verified bytes is the author's mismatch; any other form is malformed, Refute's side.
- **A value the evidence cannot hold** never counts as inside, and **a truth value is never a number**. If it would pass, the row is `error` / `not_recordable`, with its type named; the package admits that form (F3), and the row stays an error.
- **Fixed places.** The clones are `.cache/v0529/e4`, `c1` and `v1` of the working checkout, one per execution; the log, the private records and the dossier are found from there.
- **The log is a record of conduct:** `docs/validation/v0.5.29/run-log.jsonl`, append-only. The logger writes it and never reads it. An execution begins when its before-entry is written. A failed prerequisite is a `prerequisite_failed` entry: nothing began.
- **Complete** means: ended by itself within its bound with exit code 0, exactly the four outputs, provenance bound to K and D, and `problems_of` finds nothing. Anything else is not complete; for C1 that is `INCONCLUSIVE` in the private record and a stop, with no dossier, seal or copy.
- **Public fields are an allowlist** (`logger.PUBLIC`): ids, times, exit code, timeout, interruption, elapsed seconds, `complete` and `equal` as yes or no, and the SHA-256 of the private after-record.
- **Precedence (B6, confirmed in the charter's 5.7):** a file C1 read whose verified bytes differ from its one well-formed line in the author's `SHA256SUMS` gives `NOT_REPRODUCIBLE` even with zero completed rows; that is examined evidence. Zero examined evidence is line 1: `INCONCLUSIVE`.

## The verdict table (`compare/verdict.py`, V's)
The first line that applies decides. `FRAGILE` is never given.

| # | State | Verdict |
|---|---|---|
| 1 | A failure on Refute's side (an input missing, unreadable or not the fixed one; `SHA256SUMS` unreadable or malformed; a file of C1 not compared; the bundle changed during the run), or IDs that are not exactly the 54 | `INCONCLUSIVE` |
| 2 | A file C1 read differs from its one line in the author's `SHA256SUMS` | `NOT_REPRODUCIBLE` |
| 3 | Fewer than 54 rows completed; a row in error is not completed | `INCONCLUSIVE` |
| 4 | A completed row outside its predicate | `NOT_REPRODUCED` |
| 5 | 54 of 54 completed and inside | `REPRODUCED` |

## What V does, stated so that no closed charter's promise is carried (charter, section 5)
- **The lock check's inventory** lists the bundle's folder without following links. A redirected bundle folder (the folder itself a junction) is `UNREADABLE`; a link or an
  unknown name inside it, a redirected inner folder such as `compare/` included, is `TAMPERED` by its presence; either way the check refuses (N2 of the charter review).
- **F1's declared limit:** the checker imports its own modules (`bundle`, `c1`, `inputs`) from the clone before that inventory, and the evidence command reads the folder's
  plain files. The clones are fresh, made by the operator; no claim is made against a hostile local actor.
- **Private after-records** (F6): C1's holds the output inventory, the package check's problems, the provenance, the tails of stdout and stderr, the outcome, the coverage and
  the labels; V1's holds the same without outcome or coverage, and `equal`; E4's holds the inventory of `inputs.json` and its problems, and no provenance.
- **The recount** (F4) checks the seal, the core's list and digests, K, D, the pin, the bundle's hashes, E4's established inputs, the 54 IDs, each row's evidence, the verdict
  and coverage rebuilt from the rows, and V1's annex and equality; of the log it checks the order of the before-entries. The pairing of after-entries, every approval and the
  push evidence are read by the operator before each step and again before the notice, and by the gate after the reply period.

## Order after the freeze (charter, sections 7 and 13)
`V'` is the frozen commit that the freeze review verified, `K` the lock commit (its one parent `V'`, adding only the two lock files), `D` the SHA-256 of `claim.lock.json` at
`K`. Every program runs with the project's interpreter and `-I -B`, CPUs 8 to 31, BelowNormal.

1. **The evidence**, in the checkout of `V'`: `check_bundle.py evidence --out FILE`. A difference stops the lock.
2. **(b1) The lock,** where `git status --porcelain --untracked-files=all` prints nothing: `refute lock calibration/v0.5.29/claim.yaml`, committed as `K` and pushed.
3. **The lock check**, in a fresh clean clone of `K` at `.cache/v0529/e4`: `check_bundle.py lock --commit K --frozen V' --out FILE`, `FILE` outside the clone. Its receipt gives `D`.
4. **E4:** `logger.py E4 --approval N --commit K --lock-sha256 D`, from that clone; its `inputs.json` is copied to `.cache/v0529/e4-out/`; complete means equal to the locked
   one. The `e4` clone is then deleted through `scripts/cache_guard.py`.
5. **(b2) C1:** a fresh clean clone at `.cache/v0529/c1`, then `logger.py C1 --approval N --commit K --lock-sha256 D`. Once.
6. **The core, at once:** `dossier.py build --commit K --lock-sha256 D` in that clone, then `refute seal .cache/v0529/dossier`; the core's SHA-256 `X` alone is pushed at
   once, as an empty commit `S`.
7. **V1:** a fresh clean clone at `.cache/v0529/v1`, then `logger.py V1 --approval N --commit K --lock-sha256 D --seal-commit S --core-sha256 X`. The operator compares the
   command and environment of C1's and V1's before-entries; a difference is a stop.
8. **The annex, at once:** `dossier.py annex --commit K --lock-sha256 D` in V1's clone; the `ANNEX.json` SHA-256 is pushed at once.
9. **The recount,** read only: `dossier.py recount --commit K --lock-sha256 D --core X --annex A --out FILE`, `FILE` private under `.cache/v0529/`.

There is no retry, resume or other mode. **Reproduce it,** as a third party: `dossier.py reproduce --commit K --lock-sha256 D --repo R --out NEW`, then
`refute check-dossier NEW --against ORIGINAL`; for Refute that is a rerun, and V1 is the approved one.

## Caps (charter, section 10; bounds fixed beforehand, not enforced by code)
- **CPU, 2.4 CPU-h:** one wall bound of 120 s per execution, CPUs 8 to 31, so at most 120 s × 24 = 2,880 CPU-s each and 8,640 CPU-s for E4, C1 and V1. Before each start the
  operator records with `logger.py note` the CPU-s used so far.
- **Disk, 4 GB at the physical peak,** every clone the phase holds at once counted: a clone of `K` is about 563 MB (measured for v0.5.27; measured again at the freeze), the
  cached inputs 193,147,422 bytes, each execution's folder at most 100 MB, the core, its staging and the annex under 20 MB each. The build review's and the freeze review's
  clones are deleted once their reviews are stored; the `e4` clone before C1's is made; so at most two clones of `K` exist during the run: 2 × 563 + 193 + 3 × 100 + 1 + 3 ×
  20 + 1 = 1,681 MB, and at most three clones (two review clones and the working one) before the lock.
- **Downloads: 0 bytes.**

## What this result will not show
"the author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the author's. **This is not a blind confirmation.** The comparison
rule was fixed on 2026-12-12, after that reading; v0.5.28 (X1) evaluated the 54 rows before this lock: 53 agree, C1-45 disagrees; the fixes of F1 and F3 were chosen after
X1." X-01 (C1-45 disagrees in X1) stays recorded and not decided. **Every report of the phase, generated or written, carries these two texts literally** (the
determination's conditions of withdrawal; AMEND-V0529-1): the verdict, the claim and the dossier take them from `DECLARED`, and a report written by hand quotes them. C1 says whether the printed numbers follow from the published files, nothing about the data behind them or the system itself. Its eligibility as a confirmation rests
on the narrow exception of `determination-final.md`, with its conditions of withdrawal.

## The findings of the earlier attempts (C-04)
The classification under Amendment 1 is [step 2's](../../docs/plans/v0.5.29-findings-under-amendment-1.md), with which the charter's round final review agreed. Earlier
dispositions stay as in [v0.5.27's README](../v0.5.27/README.md), "The findings of the earlier attempts".

| Finding | Amendment 1 | State here |
|---|---|---|
| v0.5.27 F1 (and build B1), a junction in the clone of K passes the lock check | **(b), blocking** | fixed (change 2): `test_f1_a_junction_in_the_e4_clone_is_never_a_passing_lock_check` fails at V (step 2's JUnit) and passes here |
| v0.5.27 F3, the comparator's own package refused for a `not_recordable` row | **(b), blocking** | fixed (change 1): `test_f3_an_exact_list_with_an_integer_valued_float_leaves_a_complete_package` fails at V and passes here |
| v0.5.27 F2, F4 to F8; build B3, B5, B9; v0.5.26 D1, B1 to B4 | non-blocking | not fixed; stated where the charter asks (above: the inventory, the private records, the recount) |

R11 and R12 stay protected as in v0.5.26 (charter, section 6): `test_the_claim_changed_after_the_lock_with_the_same_hash`, `test_a_root_file_is_compared_whatever_happens_to_src`.
