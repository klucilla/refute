# The one delta round of the freeze review (v0.5.25)

You are in the same conversation as your freeze review. This is its **single verification round** (CLAUDE.md, Convergent reviews, items 3 and 4). There is
no further round: if a blocking finding remains, or there is a new one within this round's scope, the lock is not made.

- Reviewed commit: `1bec8b497b264e9915a65c5420b7ca86769277cc`.
- Fix commit, one commit on top of it: `f47373c06b466c8fe839b2e9f5f25860096da830`. Your working folder is a clone at that commit.
- Full diff: `git diff 1bec8b497b264e9915a65c5420b7ca86769277cc f47373c06b466c8fe839b2e9f5f25860096da830` (15 files).
- Open findings: your F1 to F14.
- Read only, offline. Do not evaluate any expression of the real manifest, and open neither the author's repository nor the preprint.

## Scope
The fixes, the diff, and the unchanged text that the diff interacts with. A finding **blocks** (Convergent reviews, item 1) "if it identifies an established
breach, a missing prerequisite, missing, invalid or unverifiable required evidence, or a concrete, plausible scenario in which the artifact as written would
produce a wrong verdict or criterion status or breach an applicable rule. Identify the relevant state, step and consequence where needed to establish the
finding." Anything else is non-blocking and goes to the backlog.

## What changed, by finding
The bundle's README has the table "The freeze review", with the tests of each. In short:

- **F1.** The recorder now takes the comparator's own boundary, its output folder, by `os.lstat` after the child has ended: absent, not started; there, started;
  not examinable, `started` is null and the run is unresolved. The start is refused if that folder is there before it.
- **F2.** One strict log reader, `bundle.log_entries`, for `execute.py`, `check_bundle.py` and `compare/effective.py`.
- **F3.** The recorder reads no input. The before-entry has the locked digests as `inputs_expected_sha256`; the after-record has the digests of the bytes used.
- **F4.** `bundle.local_repository` runs before any `git` on the author's repository: in `execute.py` before anything is logged, in `run_c1.py` before the output
  folder is made, and in `Source`.
- **F5.** `SUMS_LINE` in `run_c1.py`. Anything outside the one form is malformed, so `INCONCLUSIVE`.
- **F6.** The operands are checked in `run_c1.py`, which then calls the functions of `c1.py`. **`c1.py` did not change**, nor did any tool that ran in E1b, E2b
  and E3b (`test_the_tools_behind_the_evidence_are_those_that_ran`), so the identity of the tools behind Part 1 is kept.
- **F7, F8.** `verdict.py` and `effective.py`.
- **F9.** `check_bundle.code_problems`, and `verify_claim(..., code_root=top)`.
- **F10, F11.** `src/refute/core/claim.py`, `src/refute/core/codehash.py`, `docs/lock-format.md`.
- **F12.** `execute.py` refuses over the 2 GB cap or when the disk cannot be measured; `effective.py` exits with 4, a stop, and `dossier.py build` then needs the
  number of the maintainer's word.
- **F13.** `dossier.py`: one reading; `partial/`; `files` apart from `expected_files`; `incomplete_run`.
- **F14.** The evidence below.
- **N1 to N5** are done in the README, in `freeze/README.md` and in the embargo test. **N6** was already item 2 of `docs/backlog/v0.5.25-pack-review-findings.md`.

## The evidence (outside git until the first commit after the lock)
- `C:\Projetos\refute\.cache\hq\evidence\README.md` and `cases.csv`: every case, with its outcome before and after and the reason of each failure before.
  The JUnit XML files are `C:\Projetos\refute\.cache\hq\junit-before2.xml` and `junit-final1.xml`; their SHA-256 values are in that README.
- Before: the fix commit's two changed test files on a clone of the reviewed commit, with that clone's `src/` first on the path. The programs that those tests start
  with `python -I` import the installed `refute`, which is the fix commit's: that concerns one test, listed there as not counted.
- The recorder's cases ran on Windows and none was skipped.
- CI, the full matrix, on the fix commit: 32 of 32 jobs passed, `scripts/ci_evidence.py <fix commit> --level full` exits 0: https://github.com/klucilla/refute/actions/runs/49195080797

## Said openly
1. **The real form of the author's `SHA256SUMS` is in no committed record.** The rule of F5 was fixed without knowing it. If that file uses another form, the
   result is `INCONCLUSIVE`, never a defect of the author's. The draft of the lock's approval says so.
2. `src/` is now PACK-V0525's approved diff plus the fixes of F10 and F11. The draft of the lock's approval says so too.
3. A check of a repository followed by `git` on it is not atomic. The folder is the maintainer's own cache, on the maintainer's machine.

## What to answer
First line: `APPROVABLE` or `NOT APPROVABLE (n blocking)`. Then:
1. A table of F1 to F14: closed or open, with the reason in one line and the place (file and lines).
2. Any new blocking finding within the scope: its ID (G1, G2, ...), the condition, the place, the concrete scenario and the smallest fix.
3. Non-blocking findings, short.
4. The exact SHA of the commit that you verified, and what you did not verify.

Write in English.
