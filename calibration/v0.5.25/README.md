# Bundle of v0.5.25: the 54 rows of claim C1, its run and its verdict

Charter: [v0.5.25-charter-r2.md](../../docs/plans/v0.5.25-charter-r2.md), section 4. Conditions:
[v0.5.25-conditions-r2.md](../../docs/plans/v0.5.25-conditions-r2.md). Standard library and `git` only; nothing
downloads, and the author's script is never imported or run. It comes from `calibration/v0.5.24/` at
`d89fceab`, without its launcher.

| File | What it is |
|---|---|
| `c1_manifest.csv` | the 54 rows. v0.5.24's file until E1; then changed only where E1's table says so, and in three predicates for HL-1 |
| `pins.json` | the pinned commit, script, preprint and manifest |
| `audit_b/audit_checks.py` | **E1b.** The author's 54 `check(...)` calls, parsed with `ast.parse`, against the rows |
| `audit/audit_checks.py` | E1, the first attempt's audit, as it ran. Never edited, and not used again |
| `inputs.py` | **E2b, E4.** The cached repository and preprint against the pins |
| `revalidation/page_check.py` | **E3b.** Writes the transcription of pages 1, 2, 3, 6 and 7, then matches the rows |
| `revalidation/pdf_pages.py` | the page reader: glyphs with place, size and baseline; lines, levels and gaps |
| `revalidation/grammar.py` | the grammar of a printed number, the same for an excerpt and for the page |
| `revalidation/tokens.csv` | each row's value tokens, marked with `[ ]` in its printed form |
| `compare/c1.py` | the evaluator. It evaluates nothing before the lock |
| `record.py` | runs E1b, E2b or E3b once, between its two entries in the run log, and measures it |
| `expected_inputs.json` | the locked input list: E2b's `inputs.json`, byte for byte. **E4** must give the same bytes |
| `evidence.json` | the SHA-256 of the records that criteria 1 and 2 rest on, the private transcription included, and the fields of the four outputs |
| `compare/bundle.py` | the locked bundle, read once from the lock commit and compared with the lock and the disk by raw bytes |
| `compare/run_c1.py` | **the run.** The 54 rows on the pinned commit's objects; four outputs, finalized together |
| `compare/verdict.py` | the verdict table, the disclosure and the limits labels |
| `compare/effective.py` | the verdict that takes effect, rebuilt from the records; also the recount |
| `execute.py` | runs **E4** or the run once, under the lock, and keeps the run's result out of the public log |
| `check_bundle.py` | the check between the lock and the run |
| `dossier.py` | builds the dossier; reproduces it with one command |
| `gen_claim.py`, `claim.yaml` | the claim, generated from this folder's files; every file is an attachment |

E1b, E2b and E3b are the second attempt of E1, E2 and E3. It needs the maintainer's approval in #218, which cites the commit.
The operator checks, before each start, that the clone is at that commit: the recorder takes any commit that is on `origin/main`.
The first attempt's scripts are those of the commits in the run log.
Each tool reads an input once, and the SHA-256 it records is that of the bytes it used. An execution whose CPU time or disk use is not
known, or that was interrupted, stops the next one; an unknown use is never taken for zero (`record.py`, C-26).

## Rules these files apply
- **Predicates** (charter, section 4.3): the printed token first; where it has several readings (an integer that
  ends in zeros) or prints a relation, the author's literal and comparison; else `unresolved`. An integer that does
  not end in zeros is `exact` where the author compares it exactly (a count), and otherwise a value rounded to
  the unit. `rel:<tol>` is the author's comparison, `abs(found - paper) <= tol * abs(paper) + 1e-12`, also
  with a zero tolerance (`rel:0.0`). Where a count is `exact`, the audit records that the author allows 1e-12 more.
- **The author's expression:** a row whose expression is not the author's is `unresolved`. A tuple is not a list.
- **The page:** a row is found by its context alone. Its tokens are whatever complete tokens stand there, and
  only then compared. A token that its neighbours, a line end or an unknown glyph leave open is `unresolved`. So is a
  number with a sign tight before it that is not its sign, and a number whose last line does not follow its first.
- **A numbered title after a full stop** (HL-6): in `8 x 10^-5.` at a line's end, with `3.3. Title` on the next line, the
  full stop is the end of the sentence only if the number ends in a complete exponent, the stop and the digit are at the base
  level, and the next line shows all three signs: it stands lower by more than 1.5 times the page's usual step (the median, from at
  least five steps); it starts with groups of one or two digits, each with a full stop, then a blank and a capital; and most of its
  letters have another font or size than most of the line before. If one fails, ties or cannot be known, the number
  is `unresolved`. The rule was written after E3, with C1-33's layout known; `rows.csv` shows the signs of each use.
- **`before` in `tokens.csv`:** C1-11 and C1-13 cite the same words on page 2 ("the numbers become ..."). For C1-13
  the column holds the words printed just before its excerpt. Found with synthetic pages made from the manifest's
  own excerpts; the words come from the page text v0.5.24 recorded.
- **Limits of the page reader:** it reads the page's own text. Text inside a figure or turned text is counted, not
  read. A structure it does not follow stops E3 with an error; it guesses nothing.

## The verdict table (`compare/verdict.py`)
The first line that applies decides. `FRAGILE` is never given.

| # | State | Verdict |
|---|---|---|
| 1 | A failure on Refute's side (an input missing, unreadable or not the fixed one; `SHA256SUMS` unreadable, malformed or with a repeated line; a file of C1 not compared; the bundle changed during the run), or IDs that are not exactly the 54 | `INCONCLUSIVE` |
| 2 | A file C1 read differs from its one line in the author's `SHA256SUMS` | `NOT_REPRODUCIBLE` |
| 3 | Fewer than 54 rows completed; a row in error is not completed | `INCONCLUSIVE` |
| 4 | A completed row outside its predicate | `NOT_REPRODUCED` |
| 5 | 54 of 54 completed and inside | `REPRODUCED` |

A run that did not start has no verdict. A run that started and is not complete, or whose records do not agree, is `INCONCLUSIVE` with
criterion 4 not met, whatever its packaged verdict says.

**A value the evidence cannot hold** (a truth value, a table, a long list) never counts as inside: a row that would pass with one is in error.
`compare/c1.py` alone would pass it without the value, and the verdict could then not be rebuilt from the records. A row outside its predicate
with such a value stays outside, with the value's type recorded. A start that the records do not settle has no verdict and stops the work.

## Order after the freeze
`V` is the frozen commit that the freeze review verified, `K` the lock commit, `D` the SHA-256 of `claim.lock.json` at `K`. Every step
after the lock runs from a clean clone of `K` in a fresh folder of `.cache/v0525/`, with the project's interpreter and `-I -B`. Two clones
are enough, and they keep the disk within the declared bound (1 GB).

1. **(b1) The lock,** after the maintainer's approval, which names `V`, in a checkout of `V` where `git status --porcelain --untracked-files=all`
   prints nothing (`refute lock` does not refuse an unclean tree for this kind of claim, and such a lock is refused later):
   `refute lock calibration/v0.5.25/claim.yaml`. `K` has the one parent `V` and adds only the lock's two files. So `V` is the tip of `main` until
   `K` is pushed. The approval is written before `K` and `D` exist; it binds them through `V` and the check below.
2. **The check, first part,** in a first clone: `check_bundle.py --commit K --frozen V --main MAIN --e4 no --out FILE`, with `FILE` outside
   the clone. Its receipt gives `D`.
3. **E4,** in the same clone: `execute.py E4 --main MAIN --approval COMMENT --commit K --lock-sha256 D`.
4. **The check, second part,** in a second clone: the same command with `--e4 yes`. If it fails, the stop returns to the maintainer.
5. **(b2) The run,** in that second clone: `execute.py C1 --main MAIN --approval COMMENT --commit K --lock-sha256 D`. Once.
6. **The verdict that takes effect:** `compare/effective.py`, with the run's `results/`, the run log and `after.json`. It evaluates nothing.
7. **The dossier:** `dossier.py build`, then `refute seal`. The recount repeats step 6 on the sealed files.

Steps 6 and 7 write to `.cache/v0525/`. Until the release, git gets only the before-entry and SHA-256 values (charter, section 11).

**Reproduce it,** as a third party: `dossier.py reproduce --commit K --lock-sha256 D --repo R --out NEW`, then
`refute check-dossier NEW --against ORIGINAL`. For Refute itself that is a rerun, which needs its own approval.

## What this result will not show
The checks and the printed values are the author's: "the author's files were read before the lock (v0.5.22, block GA); the checks and printed
values are the author's". It is not a blind confirmation, and the comparison rule was fixed after that reading. C1 says whether the printed
numbers follow from the published files. It says nothing about the data behind those files, or about the system itself.

## The findings of the earlier attempts (C-04)
Sources: the backlog files of [v0.5.22](../../docs/backlog/v0.5.22-freeze-review-findings.md),
[v0.5.23](../../docs/backlog/v0.5.23-lock-spec-findings.md), [v0.5.24](../../docs/backlog/v0.5.24-lock-spec-findings.md) and v0.5.25
([round review](../../docs/backlog/v0.5.25-round-review-findings.md), [pack](../../docs/backlog/v0.5.25-pack-review-findings.md)).
*Gone*: its mechanism is not in this design. No finding is still blocking. Tests are in `tests/test_v0525_run.py` unless another file is named.

| Finding | State | Why |
|---|---|---|
| v0.5.22 F1, incomplete evidence accepted before a run | resolved | `check_bundle.py` and `effective.py` require exact sets and equal hashes, never "all that are present": `test_check_*`, `test_package_*` |
| v0.5.22 F2, a network failure blamed on the author | gone | nothing is downloaded and no command of the author runs |
| v0.5.22 F3, a killed command counted as coverage | gone; its rule kept | no command runs; a row in error is never completed: `test_verdict_table` |
| v0.5.22 F4, a missing published file | resolved | an input that is absent is Refute's side here, because E2b and E4 found it: `test_an_input_that_is_not_the_fixed_one` |
| v0.5.22 F5, `8.9` read as `8` | resolved | no value is converted before its comparison: `test_v0525_c1.py`, the evaluator's tests |
| v0.5.22 N1 | gone | no download |
| v0.5.22 G1, a link at a later version | resolved | the opening cites the charter by commit and SHA-256 |
| v0.5.22 G2, unmeasured caps | resolved | CPU time and disk are measured in each entry (`record.py`, `execute.py`) |
| v0.5.22 G3, v0.5.23 G-6, v0.5.24 G-5, CI's setup uses the network | decided | OPEN-V0525: the setup is not a test; tests run with sockets disabled and need no real input |
| v0.5.22 G4, report wording | gone | C2 to C5 are out of scope |
| v0.5.23 R3-1 and G-3, an incomplete digest inventory | resolved | the inventory must equal the locked list, else criterion 4 is not met and the outcome `INCONCLUSIVE`: `test_package_*` |
| v0.5.23 R3-2 and G-3, bytes evaluated are not those checked | resolved | one buffer per input: `test_one_buffer_feeds_everything` |
| v0.5.23 R3-3 and G-4, a refusal before the start | resolved | it is "not run", without a verdict: `test_states_of_a_run` |
| v0.5.23 R3-4 and G-5, a torn log line | resolved | a torn log is `unresolved` and stops: `test_states_of_a_run` |
| v0.5.23 R3-5 and G-5, the use of an interrupted attempt | resolved | it is never estimated: an unknown or interrupted use is a stop (C-26) |
| v0.5.23 R3-6 and G-1, the lost minus sign | resolved | `revalidation/grammar.py`; `test_v0525_pages.py`; E3b and the maintainer's read |
| v0.5.23 R3-7 and G-7, bytes counted twice | gone | no download |
| v0.5.23 R3-8 and G-7, the inner interpreter implicit | resolved | `execute.py` starts `sys.executable -I -B` and the entry says so |
| v0.5.23 G-2, v0.5.24 G-1, the lock-spec's budget | gone | there is no lock-spec and no series of rounds (charter, section 7) |
| v0.5.23 G-8, an answer not in English | resolved | the stored answers of this phase are in English |
| v0.5.24 R3-B1 to R3-B5, the launcher's guard, recovery, drains, bounds and close | gone | there is no launcher. Limits are declared and measured, and not enforced by code (charter, section 5) |
| v0.5.24 R3-B6, a hash with no record behind it | resolved | `after.json` goes into the dossier, and its SHA-256 is in the log: `test_dossier_*` |
| v0.5.24 R3-B7, a redirected `.git` | resolved | `inputs.py` refuses a path that is not local and alternate objects, and recomputes every SHA-1: `test_v0525_c1.py` |
| v0.5.24 R3-B8 and G-4, the run not bound to the lock | resolved | `K` and `D` come from the receipt of `check_bundle.py`, tied to the approved `V`, and the bundle is checked against them by raw bytes before anything is evaluated: `test_bundle_*` |
| v0.5.24 R3-N1 to R3-N3 | no action asked | they confirm earlier fixes |
| v0.5.24 G-2, a digit on the next line | resolved | the paired controls of C-07 in `test_v0525_pages.py`; E3b |
| v0.5.24 G-3, an input's SHA-256 missing before the start | resolved | every before-entry lists them |
| v0.5.24 G-6, the draft report | gone | it was fixed in that report |
| v0.5.25 HL-1 to HL-6 | resolved | [tools-hm](../../docs/validation/v0.5.25/tools-hm/README.md); E1b, E2b and E3b ran with the corrected tools |
| v0.5.25, the pack: B1 to B5 of each review | resolved | [pack](../../docs/validation/v0.5.25/pack/README.md); `tests/test_replicate_pack.py` |
| v0.5.25, the pack: the backlog's items 1 to 5 | open, not blocking | they touch no file or path of this claim: its attachments are in plain ASCII, with roles, and `refute replicate` is not used |

Tests: `tests/test_v0525_c1.py` (C-09, C-18, C-06), `tests/test_v0525_pages.py` (C-07) and `tests/test_v0525_run.py` (what comes after the
freeze), all synthetic. The proof of each condition: [freeze/README.md](../../docs/validation/v0.5.25/freeze/README.md).
