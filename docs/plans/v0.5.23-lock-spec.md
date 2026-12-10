# v0.5.23 lock-spec: C1 only, run locally

> **Draft, not locked.** Block HB (#218). It details the charter
> ([`v0.5.23-charter.md`](v0.5.23-charter.md), commit `5f903916`), opened by OPEN-V0523
> ([#218, comment 7591158752](https://github.com/klucilla/refute/issues/218#issuecomment-7591158752);
> body: [`open-v0523-body.md`](../validation/v0.5.23/open-v0523-body.md)). Where the two differ, the
> charter governs. A byte copy is `calibration/v0.5.23/lock-spec.md` (a test checks they are equal).

## 1. What is frozen
- **The claim:** C1 only, the 54 checks of `check_paper_numbers.py` at the pin, one manifest row each;
  paper verdicts `REPRODUCED`, `NOT_REPRODUCED`, `NOT_REPRODUCIBLE`, `INCONCLUSIVE`; `FRAGILE` never.
- **The bundle:** every file of `calibration/v0.5.23/`, each an attachment of `claim.yaml` (written
  by `gen_claim.py`; a test regenerates it byte for byte):
  - `c1_manifest.csv`: block GA's manifest, byte for byte (SHA-256 `c3b4a925…a9be`), revalidated (§3);
  - `pins.json`: the author's repository and commit, the preprint's size, MD5 and SHA-256, and the
    frozen expected coverage, `c1_expected_rows: 54`;
  - `fetch.py` (§4); `compare/c1.py` and `compare/common.py`, the blobs of `580e7ca4`
    (`2db61b98…`, `038da7d4…`, checked by a test); `compare/verdict.py` and `compare/run_c1.py`, new (§5, §6);
  - `revalidation/` (§3); `synthetic/` (§9); `replicate-pack.diff` (§10); `lock-spec.md`.
- **Exposure and disclosure** (charter §3; OPEN-V0523, item 0, branch (a)): the author's files were read
  in block GA. Every verdict and report carries, verbatim: "the author's files were read before the lock
  (v0.5.22, block GA); the checks and printed values are the author's". `verdict.DISCLOSURE` holds it;
  `verdicts.json` and `provenance.json` write it; a test checks it against OPEN-V0523's text.

## 2. Order and the commit locked
- **Commits:** R, the commit the freeze review reads; P, R plus `replicate-pack.diff` applied verbatim
  (the separate decision of §10), the only commit between R and the lock. Before (b1) a deterministic
  check: `git diff --name-only R P` is exactly `pyproject.toml`, `src/refute/packs/replicate/__init__.py`
  and `tests/test_replicate_pack.py`; `git diff R P -- calibration/v0.5.23 docs/plans` is empty; `git
  diff R P` equals the diff file. Any other change returns to the freeze review.
- **Steps, in order:** criterion 1 met (§3); the freeze review on R with no blocking finding; decision
  (0) and P (§10), with `scripts/ci_evidence.py P --level full`; **(b1)** `refute lock
  calibration/v0.5.23/claim.yaml` on P; the check between (§8); **(b2)** the run (§5).
- **Nothing early:** no fetch, no export of the tree and no comparator run on the author's files before
  (b2). A failed step returns to its stop.

## 3. The revalidation (criterion 1, done in block HB)
- **Inputs:** `.cache/v0522/inputs/pdf/tyc7188.pdf` (SHA-256 `cd845717…ef8c5`, equal to the pin) and
  `check_paper_numbers.py` of `.cache/v0522/inputs/repo` (HEAD `5c1808b2…`, clean).
- **Method,** with no manifest expression parsed or evaluated:
  - `revalidation/pdf_pages.py` writes the preprint's text page by page (standard library: object
    streams, page tree, ToUnicode CMaps) to `.cache/hb/` (the text never enters git);
  - `revalidation/check_rows.py` compares strings only: the excerpt on the cited page; the printed
    value written in the excerpt; the predicate's digits or range against the written value; the cited
    script line is a `check(...)` whose expected literal equals the printed value.
- **Result:** `revalidation/revalidation.csv` (with each row's page, line, scale and predicate), 54 rows,
  all `unchanged`, none `unresolved`; inputs and hashes in `revalidation/README.md`. A value counts as
  written only as a whole number (not the 7 inside "7188"). Thirteen rows differ from bare digits for a
  recorded reason: numbers written as words (C1-09, C1-10, C1-12, C1-20, C1-27, C1-30, C1-31, C1-36),
  superscript exponents (C1-33, C1-43), and block GA's translations (C1-08 "one more pair" for the
  script's 253; C1-23 99.6% at scale 100 for the literal 0.996; C1-49 the range only). Three integers
  with trailing zeros are read as their non-zero digits: C1-39 `6450` `sig:3`, C1-46 `780` `sig:2`,
  C1-48 `300 000` `sig:1`. All 54 IDs stay expected.

## 4. The fetch (`fetch.py`; N1)
- **The tree:** written from git objects whose SHA-1 the script recomputes (the commit, every tree,
  every blob), never from a working copy. A first pass reads names and modes only: `.`, `..`, `.git`, a
  name Windows cannot write as itself (a reserved character, a trailing dot or space, a device name) or
  two paths equal up to case stop the export (`unsafe_tree`). Symbolic links and submodules are
  recorded, not written. The tree goes to its own folder, renamed to `reference/` once complete, then
  made read-only; a failed attempt's folder is left as it is (nothing is deleted). Its per-file SHA-256
  go to `fetch.json`.
- **Sources:** the objects of `.cache/v0522/inputs/repo` if they verify (its names already pass: §8's
  check gave `PASS` in block HB); otherwise one shallow fetch of the pinned commit from the author's
  repository into the work folder (git with one thread; the bytes it leaves, failed fetches included,
  count as received).
- **The preprint:** the cached copy if its size, MD5 and SHA-256 match the pins; else a download from
  Zenodo, kept only once it matches.
- **N1:** `fetch.json` is rewritten atomically after each step; a file once verified is never deleted or
  rewritten, and a later failure removes only its own partial file. Test
  `test_n1_a_later_failure_keeps_the_verified_file_and_its_record`: JUnit before the fix 1 test, 1
  failure; after it 1 test, 1 passed (block HB).
- **Measured** in `fetch.json`: the Python process's CPU seconds, each git process's wall seconds (one
  thread, so a bound on its CPU), every byte received, the work folder's bytes.

## 5. The run (b2), local
- **Where:** the maintainer's PC, CPUs 8 to 31, BelowNormal, inherited by child processes:
  `cmd /c start "" /B /WAIT /BELOWNORMAL /AFFINITY 0xFFFFFF00 .venv\Scripts\python.exe -I -B <script> …`.
  The folder `.cache/v0523/run-1/` (for the rerun, `.cache/v0523/run-2/`) must not exist before it.
- **Step 1, fetch:** `calibration/v0.5.23/fetch.py fetch --pins calibration/v0.5.23/pins.json --work
  .cache/v0523/run-1 --repo .cache/v0522/inputs/repo --pdf .cache/v0522/inputs/pdf/tyc7188.pdf`.
- **Step 2, compare, offline:** `calibration/v0.5.23/compare/run_c1.py --config calibration/v0.5.23
  --work .cache/v0523/run-1`. It imports no network or process module (a test checks), writes a new
  `results/` folder (an existing one stops it before anything is written), hashes files in chunks with
  no size cap, and never prints a value.
- **Outputs:** `results/c1.json` (per row: status, the value only if a number, a list of integers or
  true/false), `integrity.json`, `verdicts.json`, then `provenance.json` (the SHA-256 of the manifest,
  the pins, `fetch.json`, every file read and every output; CPU seconds; the disclosure).

## 6. Disposition (`compare/verdict.py`)
| Condition, in this order | C1 |
|---|---|
| a file the rows read differs from the author's `SHA256SUMS` at the pin (pin failure) | `NOT_REPRODUCIBLE` |
| the tree not verified or changed after the fetch, a comparator error, a row that errors, or completed rows < 54 | `INCONCLUSIVE` |
| 54 of 54 completed, at least one outside its predicate | `NOT_REPRODUCED` |
| 54 of 54 completed, all inside | `REPRODUCED` |

Coverage reports completed and expected (54) rows; integrity coverage reports "k of K files read
checked against `SHA256SUMS`", pin failures and unlisted files (fixed by the commit, never counted as
checked). A row's predicates are those of `c1.py`: `exact`, `round:d` and `sig:k` (half-up on the
decimal value, after the scale), `range:lo:hi` (inclusive).

## 7. Records and embargo (charter §10)
- **Run log** `docs/validation/v0.5.23/run-log.jsonl`, append-only. Before each execution, public: the
  question, the bundle commit and lock file SHA-256, the inputs' pins, the choices, the machine time.
- **After each execution:** the after-entry (provenance, coverage, outcome, CPU, bytes, disk) is written
  to `.cache/v0523/sealed/` and copied to the maintainer's Drive with a checked SHA-256 manifest; the
  public log carries only its SHA-256. Outputs, times, statuses and delivery dates stay sealed until the
  release of charter §10; nothing of them goes into commit messages, issues or the STATUS line.
- **A rerun** (§7 of the charter) has its own public before-entry, which cites the first attempt by the
  SHA-256 of its sealed after-entry only; the reason for the rerun stays in the sealed log (the
  non-blocking finding of the charter's round 3, accepted as stated).
- **The report** `docs/reports/v0.5.23-report.md` and any limits report carry the disclosure of §1
  verbatim; `test_every_v0523_report_carries_the_disclosure` fails a commit of one that does not.
- **Caps** (charter §4): at most 2 executions, 1 CPU-h, 0.2 GB received, 1 GB peak under `.cache/v0523/`.
  The check of §8 and the synthetic tests are verification, not executions.

## 8. The check between (b1) and (b2)
All on the locked commit, before step 1 of §5:
- `refute verify calibration/v0.5.23/claim.yaml` gives `PASS` (claim, every attachment and the code
  hash equal to the lock), and the lock file records `git_commit` P and `git_dirty: false`;
- `fetch.py check --pins calibration/v0.5.23/pins.json --repo .cache/v0522/inputs/repo --pdf
  .cache/v0522/inputs/pdf/tyc7188.pdf` gives `PASS`: the pinned commit and its trees with recomputed
  SHA-1, every name writable as itself, the `SHA256SUMS` blob, the preprint's size, MD5 and SHA-256
  (no other file's content is read).

A `FAIL` of either is a stop: no run.

## 9. Synthetic cases and tests (`tests/test_v0523_c1.py`, no network)
`synthetic/build_repo.py` builds a git repository from `synthetic/tree/` with fixed authors and dates
(commit `84acb48e…`, the one both synthetic `pins.json` name). Cases: `reproduced` (7 rows, REPRODUCED,
integrity 2 of 3 checked, 1 unlisted) and `not-reproduced` (one printed value changed, NOT_REPRODUCED);
built in the tests: a pin failure (NOT_REPRODUCIBLE), a reference changed after the fetch, and an absent
commit with a failed fetch (both INCONCLUSIVE); trees with a case collision, a device name or a
trailing dot (the export stops, the check fails, nothing is left in `reference/`). Also: N1, the check
of §8, the measurements, results never overwritten, the frozen manifest and its 54 IDs, the
revalidation record and its README, the reused blobs, the disclosure (in verdicts and in any v0.5.23
report), this file's copy, the claim's regeneration, no bytecode in the bundle.

## 10. The pack in `src/` (a separate decision, charter §6)
`refute lock` resolves a claim through an installed pack, and none resolves `kind: replicate`.
`replicate-pack.diff` adds `src/refute/packs/replicate/__init__.py` (v0.5.22's pack, adapted: the test
plan names `runner: local`, `fetch`, `comparator`, `pins`, `lock_spec`, `author_commit`; every named
file must be an attachment; no run-time component runs), its test and one entry point in
`pyproject.toml`. Its tests include a lock and verify round trip, through the registered entry
point, of a synthetic replicate claim that lists itself as an attachment, and of a copy of this
bundle's claim. An entry point of the project itself is not a dependency change: `uv.lock` stays
byte-identical and `uv lock --locked --offline` passes (both checked in block HB on a scratch clone).
- **Steps:** the maintainer approves the diff, with Codex's review, before the first `src/` commit; P
  is committed; `uv sync --locked --offline` re-installs the project so that the entry point is
  registered, and `refute packs` lists `replicate`; then `ci_evidence P --level full`. Never merged
  with (b1).

## 11. When the lock is not reached
If the lock-spec's 3 Codex rounds end without `APPROVABLE`, or the freeze review has any blocking
finding: no lock; "lock not reached" goes to the run log and the report; criteria 2 to 5 are "not run";
the phase closes with declared limits after the gate (charter §5).
