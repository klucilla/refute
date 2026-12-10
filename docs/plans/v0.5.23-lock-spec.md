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
  - `fetch.py` (§4) and `budget.py` (the caps, §7); `compare/c1.py` and `compare/common.py`, the blobs
    of `580e7ca4` (`2db61b98…`, `038da7d4…`, checked by a test); `compare/verdict.py`,
    `compare/run_c1.py` and `compare/effective.py`, new (§5, §6); `check_bundle.py` (§8);
  - `revalidation/` (§3); `synthetic/` (§9); `replicate-pack.diff` (§10); `lock-spec.md`;
  - `gen_claim.py` refuses a top-level file with no role, so no file of the folder is left out.
- **Exposure and disclosure** (charter §3; OPEN-V0523, item 0, branch (a)): the author's files were read
  in block GA. Every verdict and report carries, verbatim: "the author's files were read before the lock
  (v0.5.22, block GA); the checks and printed values are the author's". `verdict.DISCLOSURE` holds it;
  `verdicts.json` and `provenance.json` write it; a test checks it against OPEN-V0523's text.

## 2. Order and the commit locked
- **Commits:** R, the commit the lock-spec's Codex rounds end on; P, R plus `replicate-pack.diff`
  applied verbatim (the separate decision of §10), the commit to be locked. The deterministic check of
  P against R: `git diff --name-only R P` is exactly `pyproject.toml`,
  `src/refute/packs/replicate/__init__.py` and `tests/test_replicate_pack.py`; `git diff R P --
  calibration docs` is empty; `git diff R P` equals the diff file. Any other change returns to the
  lock-spec's review.
- **Steps, in order:** criterion 1 met (§3); decision (0) and P (§10); `scripts/ci_evidence.py P
  --level full`; **the freeze review on P** (charter §8: a fresh read-only Codex conversation on the
  bundle at the commit to be locked, the last review before the lock; any blocking finding: no lock);
  **(b1)** `refute lock calibration/v0.5.23/claim.yaml` on P; the check between (§8); **(b2)** the run
  (§5).
- A freeze review on R, before P exists, can only stop the phase: a blocking finding there ends it as
  §11 says; a clean one does not replace the freeze review on P.
- **Nothing early:** no export of the tree, no download and no comparator run on the author's files
  before (b2). A failed step returns to its stop.

## 3. The revalidation (criterion 1, done in block HB)
- **Inputs:** `.cache/v0522/inputs/pdf/tyc7188.pdf` (SHA-256 `cd845717…ef8c5`, equal to the pin) and
  `check_paper_numbers.py` of `.cache/v0522/inputs/repo` (HEAD `5c1808b2…`, clean).
- **Method,** with no manifest expression parsed or evaluated (the `expr` column is never read):
  - `revalidation/pdf_pages.py` writes the preprint's text page by page (standard library: object
    streams, page tree, ToUnicode CMaps) to `.cache/hb/` (the text never enters git);
  - `revalidation/check_rows.py` requires four conditions per row: the excerpt on the cited page; each
    printed value written in the excerpt as a whole number (a negative one with its minus sign); the
    predicate's digits or range against the written value (range bounds as signed decimals); the
    cited script line a `check(...)` whose expected literal, times the row's scale, equals the printed
    value. No condition is waived: each exception is a positive condition replacing exactly one check
    (a recorded word in the excerpt; C1-08's recorded literal 253 and a range row's literal `True`,
    both with scale 1). Tests mutate a synthetic row's scale, literal, page, word, a range's scale and
    a bound's sign, and a value's sign: each gives `unresolved`.
- **Result:** `revalidation/revalidation.csv` (each row's page, line, scale and predicate), 54 rows,
  all `unchanged`, none `unresolved`, none changed; inputs and hashes in `revalidation/README.md`.
  Written as words: C1-08, C1-09, C1-10, C1-12, C1-20, C1-27, C1-30, C1-31, C1-36 (a value counts as
  written only as a whole number: not the 7 inside "7188"). Scale 100 for C1-23 (0.996 is printed as
  99.6%), 1 for every other row. C1-49 is a range row. Notes explain the superscripts (C1-33, C1-43)
  and the significant digits of C1-39, C1-46 and C1-48. All 54 IDs stay expected.

## 4. The fetch (`fetch.py`; N1)
- **The tree:** written from the objects of `.cache/v0522/inputs/repo`, whose SHA-1 the script
  recomputes (the commit, every tree, every blob), never from a working copy. A first pass reads
  names and modes only: `.`, `..`, `.git`, a name Windows cannot write as itself (a reserved character,
  a trailing dot or space, a device name) or two paths equal up to case stop the export
  (`unsafe_tree`). Symbolic links and submodules are recorded, not written. The tree goes to its own
  folder, renamed to `reference/` once complete, then made read-only; a failed export's folder is left
  as it is (nothing is deleted). Its per-file SHA-256 go to `fetch.json`.
- **No network path for the tree** (charter §3, "reused only if it passes the same checks"): §8's check
  requires every object of the pinned tree in the cache before (b2); a cache that fails it is a stop
  under charter §6, before any run. Fetching the tree over the network would need a new lock-spec.
  The one `git cat-file` process runs with `GIT_NO_LAZY_FETCH=1` and `protocol.allow=never`, so a cache
  configured as a partial clone cannot fetch a missing object either (a test, with a control in which a
  plain `git cat-file` does fetch it).
- **The preprint:** the cached copy if its size, MD5 and SHA-256 match the pins; else a download from
  Zenodo (`download_files`), kept only once it matches, its bytes counted even when it fails.
- **N1:** `fetch.json` is rewritten atomically after each step; a file once verified is never deleted or
  rewritten, and a later failure removes only its own partial file. Test
  `test_n1_a_later_failure_keeps_the_verified_file_and_its_record`: JUnit before the fix 1 test, 1
  failure; after it 1 test, 1 passed (block HB).
- **Recorded** in `fetch.json` after each step: the Python process's CPU seconds, the `git cat-file`
  process's, every byte received and the work folder's bytes. The caps are enforced from outside (§7).

## 5. The run (b2), local
- **Where:** the maintainer's PC, CPUs 8 to 31, BelowNormal, inherited by child processes:
  `cmd /c start "" /B /WAIT /BELOWNORMAL /AFFINITY 0xFFFFFF00 .venv\Scripts\python.exe -I -B <script> …`.
  The folder `.cache/v0523/run-1/` (for the rerun, `.cache/v0523/run-2/`) must not exist before it.
- **The launcher:** steps 1 and 2 run through `calibration/v0.5.23/budget.py --phase .cache/v0523
  --step NAME --work .cache/v0523/run-1 --input .cache/v0522/inputs/repo --input
  .cache/v0522/inputs/pdf/tyc7188.pdf [--reserve-bytes N] -- <the step's command>`, which measures the
  step from outside and stops it at a cap (§7).
- **Step 1, fetch** (`--step fetch --reserve-bytes` the pinned preprint size):
  `calibration/v0.5.23/fetch.py fetch --pins calibration/v0.5.23/pins.json --work .cache/v0523/run-1
  --repo .cache/v0522/inputs/repo --pdf .cache/v0522/inputs/pdf/tyc7188.pdf`.
- **Step 2, compare, offline** (`--step compare`), started once step 1 has ended by itself (exit code 0
  or 1): `calibration/v0.5.23/compare/run_c1.py --config calibration/v0.5.23 --work
  .cache/v0523/run-1`. It imports no network or process module (a test checks) and never prints a
  value. It writes into `results.partial/` and renames it to `results/` as its last act.
- **Step 3, the effective outcome:** `calibration/v0.5.23/compare/effective.py --work
  .cache/v0523/run-1 --cause TOKEN --out .cache/v0523/sealed/run-1/effective.json`. The work folder may
  not exist; when `.cache/` cannot be written (a full disk), `--out` names a file in the Drive folder of
  §7 instead. `TOKEN` is the terminal cause the run log shows: `none`, `process_killed`,
  `machine_restarted`, `disk_full`, `cap_reached`, `other`. The record holds:
  - **`files_final`:** `results/` holds exactly the four outputs and `provenance.json` gives the
    SHA-256 of the other three as they are on disk. The outcome is then the verdict in
    `verdicts.json`; otherwise `INCONCLUSIVE`, Refute's side (charter §5).
  - **`criterion_3_met`:** the files are final, `c1.json` has one row record with a status for each
    expected row, and every SHA-256 in `provenance.json` is a 64-digit digest. Final files alone do
    not meet charter §5, criterion 3 (for example a run whose tree vanished: INCONCLUSIVE, with final
    files, criterion 3 not met).
  - **`rerun_eligible`** (charter §7): true only if the cause is `process_killed`,
    `machine_restarted` or `disk_full` and no comparator output was emitted. Any file in `results/` or
    `results.partial/` counts as emitted output.
  - If step 1 does not end by itself, step 2 does not start, and step 3 is run with the cause.
- **Outputs:**
  - `c1.json`: per row, the status, and the value only if it is a number, a list of integers or
    true/false.
  - `integrity.json` and `verdicts.json`.
  - `provenance.json`: the SHA-256 of the manifest, the pins, `fetch.json`, `SHA256SUMS`, every file
    read and every output, the Python CPU seconds, and the disclosure.

## 6. Disposition (`compare/verdict.py`)
| Condition, in this order | C1 |
|---|---|
| a file the rows read: its SHA-256, recorded from the pinned commit's verified objects, differs from its one well-formed line in the author's `SHA256SUMS`, whose bytes have the SHA-256 recorded from the pinned blob (pin failure) | `NOT_REPRODUCIBLE` |
| the tree not verified or changed after the fetch; `SHA256SUMS` unreadable, changed, or with a malformed or duplicate line; a listed file not compared; a comparator error; a row that errors; completed rows < 54; an incomplete run (§5, step 3) | `INCONCLUSIVE` |
| 54 of 54 completed, at least one outside its predicate | `NOT_REPRODUCED` |
| 54 of 54 completed, all inside | `REPRODUCED` |

Coverage reports completed and expected (54) rows. Integrity coverage reports "k of K files read
compared with `SHA256SUMS`" (k counts every comparison made, failed ones included), pin failures,
files not compared, and unlisted files (fixed by the commit, never counted as checked). A path listed
twice is never evidence: it is not compared, and the line makes C1 `INCONCLUSIVE`; when the
`SHA256SUMS` bytes are not the pinned ones, no pin failure is counted. A row's predicates are those of
`c1.py`: `exact`, `round:d` and `sig:k` (half-up on the decimal value, after the scale), `range:lo:hi`
(inclusive).

## 7. Records and embargo (charter §10)
- **Run log** `docs/validation/v0.5.23/run-log.jsonl`, append-only. Before each execution, public: the
  question, the bundle commit and lock file SHA-256, the inputs' pins, the choices, the machine time.
- **After each execution,** whatever its end, the sealed folder `.cache/v0523/sealed/run-N/` receives:
  - the after-entry: the exit code of each step, the terminal cause, provenance, coverage, CPU, bytes
    and disk, and the SHA-256 of every file below;
  - `effective.json` (§5, step 3), the ledger `.cache/v0523/ledger.jsonl` as it stands, `fetch.json`;
  - every file of `results/` or `results.partial/`, complete or partial.

  The whole folder is copied to the maintainer's Drive with a SHA-256 manifest of source and
  destination; the copy is checked against the manifest before the after-entry's SHA-256 is written
  to the public log. If `.cache/` cannot be written, step 3 writes to the Drive folder directly and the
  files that exist are copied from the run folder. The public log carries only the after-entry's
  SHA-256. Outputs, times, statuses and delivery dates stay sealed until the release of charter §10;
  nothing of them goes into commit messages, issues or the STATUS line.
- **A rerun** (§7 of the charter) has its own public before-entry, which cites the first attempt by the
  SHA-256 of its sealed after-entry only; the reason for the rerun stays in the sealed log (the
  non-blocking finding of the charter's round 3, accepted as stated).
- **The report:** the phase has one report, `docs/reports/v0.5.23-report.md`, also when it closes with
  limits. It carries the disclosure of §1 verbatim, and so does every other v0.5.23 record whose name
  says report, limits, close or gate. `test_every_v0523_report_carries_the_disclosure` fails a commit
  of one that does not.
- **Caps** (charter §4), enforced from outside the step by the launcher `budget.py` (§5):
  - **The caps:** at most 2 executions, 1 CPU-h, 0.2 GB received and 1 GB of peak disk. An execution
    starts with a fetch: a third `fetch` start is refused (`cap_executions`).
  - **Measured from outside:** on Windows each step runs in a Job Object, whose accounting covers the
    step and every process it starts (`git cat-file`); the disk is the phase folder `.cache/v0523/`
    plus the inputs read in place, polled every 0.5 s, its high-water kept; the bytes received come
    from `fetch.json`, counted at no less than the reserved bound (the pinned preprint size).
  - **The ledger** `.cache/v0523/ledger.jsonl`, append-only and synced line by line: a `start` entry
    before the step, a `progress` entry about every 5 s (CPU so far, disk high-water), an `end`
    entry. An attempt with no `end` (a launcher killed, a machine restart) counts as its last
    `progress` plus 10 s on every CPU allowed; nothing is ever unknown. The job is created with
    kill-on-close, so a killed launcher takes its step with it (a test).
  - **The stop:** a step does not start (exit code 3, nothing run) when the ledger's totals plus its
    reservation reach 80% of a cap; during a step the job is terminated when its CPU or the disk
    reaches the allowance left (`stopped`, cause `cap_reached`). Either is a stop.
  - **Peak disk:** nothing under `.cache/v0523/` is deleted during the phase.
  - **Verification, not executions:** the checks of §8 and the synthetic tests.

## 8. The check between (b1) and (b2)
All on the lock commit, before step 1 of §5:
- `refute verify calibration/v0.5.23/claim.yaml` gives `PASS` (claim, every attachment and the code
  hash equal to the lock), and the lock file records `git_commit` P and `git_dirty: false`;
- `check_bundle.py --root . --commit P` gives `PASS`. The files on disk, apart from `claim.lock.json`
  and `LOCK_HISTORY.md`, are exactly the attachments, which are exactly P's files of the folder.
  Every file's raw bytes have the SHA-256 of its blob in P, so a line-ending change fails here even
  where the lock's text hashing would not see it;
- `fetch.py check --pins calibration/v0.5.23/pins.json --repo .cache/v0522/inputs/repo --pdf
  .cache/v0522/inputs/pdf/tyc7188.pdf` gives `PASS`. It checks:
  - the pinned commit, every tree and every regular-file blob present, with recomputed SHA-1 (blobs
    are hashed, never written or parsed); symbolic links are recorded, never exported or read;
  - no lazy fetch (§4);
  - every name writable as itself;
  - a `SHA256SUMS` blob;
  - the preprint's size, MD5 and SHA-256.

  This check, in this form, gave `PASS` on these inputs in block HB, at the commit that follows
  `35d10b6f`.

A `FAIL` of any is a stop: no run.

## 9. Synthetic cases and tests (`tests/test_v0523_c1.py`, no network)
`synthetic/build_repo.py` builds a git repository from `synthetic/tree/` with fixed authors and dates
(commit `84acb48e…`, the one both synthetic `pins.json` name). Cases: `reproduced` (7 rows, REPRODUCED,
integrity 2 of 3 checked, 1 unlisted) and `not-reproduced` (one printed value changed, NOT_REPRODUCED);
built in the tests:
- a pin failure (NOT_REPRODUCIBLE);
- INCONCLUSIVE outcomes: a reference changed after the fetch; a commit absent from the cache; a
  malformed `SHA256SUMS`;
- unsafe trees (a case collision, a device name, a trailing dot): the export stops, the check fails,
  and nothing is left in `reference/`;
- a missing blob, which fails the check, also when the cache is a partial clone whose promisor
  remote holds it (no lazy fetch);
- a path listed twice in `SHA256SUMS` (never a pin failure) and checksum bytes not the pinned ones;
- a comparator interrupted before its last write: no `results/`, output emitted, no rerun;
- the effective outcome's branches, through the command line when the work folder was never created,
  and final files that do not meet criterion 3 (rows missing, or a file read without its digest);
- the launcher: a refusal at a cap runs nothing; a third execution is refused; reservations and an
  attempt with no `end` count; a step measured from outside; a step terminated at the CPU allowance
  and a killed launcher taking its step with it (Windows);
- revalidation mutations of a range row (scale, a bound's sign);
- the bundle check (a line-ending change, a file left out).

Also tested:
- N1, the measurements, and results never overwritten;
- the frozen manifest and its 54 IDs;
- the revalidation record, its README and its mutation cases;
- the reused blobs;
- the disclosure, in verdicts and in any v0.5.23 report;
- this file's copy, the claim's regeneration, and no bytecode in the bundle.

## 10. The pack in `src/` (a separate decision, charter §6)
`refute lock` resolves a claim through an installed pack, and none resolves `kind: replicate`.
`replicate-pack.diff` adds `src/refute/packs/replicate/__init__.py` (v0.5.22's pack, adapted: the test
plan names `runner: local`, `fetch`, `comparator`, `pins`, `lock_spec`, `author_commit`; every named
file must be an attachment; no run-time component runs), its test and one entry point in
`pyproject.toml`. Its tests include a lock and verify round trip, through the registered entry
point, of a synthetic replicate claim that lists itself as an attachment, and of a copy of this
bundle's claim. An entry point of the project itself is not a dependency change: `uv.lock` stays
byte-identical and `uv lock --locked --offline` passes (both checked in block HB on a scratch clone).
- **Steps:**
  1. The maintainer approves the diff, with Codex's own review of the diff (a stored prompt and
     answer), before the first `src/` commit.
  2. P is committed and checked against R (§2).
  3. `uv sync --locked --offline` re-installs the project, so that the entry point is registered, and
     `refute packs` lists `replicate`.
  4. `ci_evidence P --level full`, then the freeze review on P (§2).

  Never merged with (b1).

## 11. When the lock is not reached
If the lock-spec's 3 Codex rounds end without `APPROVABLE`, or a freeze review (on R or on P) has any
blocking finding: no lock; "lock not reached" goes to the run log and the report; criteria 2 to 5 are "not run";
the phase closes with declared limits after the gate (charter §5).
