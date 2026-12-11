# v0.5.24 lock-spec: C1 only, second attempt, run locally

> **Draft, not locked.** Block IE (#218). It details the charter
> ([`v0.5.24-charter.md`](v0.5.24-charter.md), commit `e50bdfa2`), opened by OPEN-V0524
> ([#218, comment 7599554004](https://github.com/klucilla/refute/issues/218#issuecomment-7599554004);
> body: [`open-v0524-body.md`](../validation/v0.5.24/open-v0524-body.md)). Where the two differ, the
> charter governs, except where OPEN-V0524 decides: its item 1 controls on the points it carries
> (B12 of round 1). DECIDE-V0524-R1 ([body](../validation/v0.5.24/decide-v0524-r1-body.md)) decides
> round 1's open points (sections 3 and 7). OPEN-V0524, item 1, carries round 3's findings B10, B11, C2 and D1 into this file
> as requirements (sections 7 and 10 below, marked). A byte copy is `calibration/v0.5.24/lock-spec.md`
> (a test checks they are equal). Reviews: [`v0.5.24-lock-spec-review/`](v0.5.24-lock-spec-review/README.md).

## 1. What is frozen
- **The claim:** C1 only, the 54 checks of `check_paper_numbers.py` at the pin, one manifest row each;
  paper verdicts `REPRODUCED`, `NOT_REPRODUCED`, `NOT_REPRODUCIBLE`, `INCONCLUSIVE`; `FRAGILE` never.
- **The bundle:** every file of `calibration/v0.5.24/`, each an attachment of `claim.yaml` (written by
  `gen_claim.py`, which refuses a file with no role; a test regenerates the claim byte for byte):
  - `c1_manifest.csv`: block GA's manifest, `calibration/v0.5.22/c1_manifest.csv` byte for byte
    (SHA-256 `c3b4a925…a9be`, pinned in `pins.json`), revalidated (section 3);
  - `pins.json`: the author's repository and commit, the preprint's size, MD5 and SHA-256, the
    manifest's SHA-256, the C1 script's path and blob, and the 54 expected row IDs (`c1_expected_ids`);
  - `inputs.json`: the record of the inputs check (section 4), with `c1_inputs`, the SHA-256 of every
    file C1 reads, fixed before the lock;
  - `launch.py` (section 7), `inputs.py` (section 4), `check_bundle.py` (section 8), `gen_claim.py`,
    `lock-spec.md`, `replicate-pack.diff` (section 10);
  - `compare/`: `c1.py` (v0.5.23's, its reader changed, below), `run_c1.py`, `verdict.py` (v0.5.23's
    table, unchanged), `effective.py` (sections 5, 6);
  - `revalidation/`: `pdf_pages.py` (v0.5.23's, unchanged), `check_rows.py` (the sign fix),
    `revalidate.py`, and the rerun's `revalidation.csv` and `README.md` (section 3).
- **Removed from v0.5.23** (charter, section 4; R3-4, R3-7): `budget.py` and its ledger, `fetch.py`'s
  download path and the tree's export, `compare/common.py`, `synthetic/` (the tests build their
  repositories in place). A test checks none of these names is in the bundle.
- **Exposure and disclosure** (charter, section 4; OPEN-V0524, item 0, branch (a)): every verdict and
  report carries, verbatim: "the author's files were read before the lock (v0.5.22, block GA); the
  checks and printed values are the author's". `verdict.DISCLOSURE` holds it; `verdicts.json`,
  `provenance.json` and `effective.json` write it; a test checks it against OPEN-V0524's text.

## 2. Order and the commit locked
- **Steps, in order:** criterion 1 met (section 3); the inputs fixed (section 4); this lock-spec
  reviewed (at most 3 Codex rounds in one thread); decision (0), the pack (section 10), which lands on
  `main` as commit S; `scripts/ci_evidence.py S --level full`; **the freeze review on S** (a fresh,
  read-only Codex conversation on a clean clone of S; one fix-and-verify round in the same
  conversation, Convergent reviews, item 4); stop (b).
- **The verified commit V:** S, or, after the freeze's one fix round, the commit that round verifies.
  `scripts/ci_evidence.py V --level full` passes before stop (b). The first lock may use only V.
- **(b1)** `refute lock calibration/v0.5.24/claim.yaml` from a clean checkout of V; before the push,
  the lock file's `git_commit` and the lock commit's parent both equal V, and `git_dirty` is false.
  The lock commit adds only `claim.lock.json` and `LOCK_HISTORY.md`. It is pushed; the **receipt**
  (B10 of round 1) records the pushed lock SHA (`git rev-parse origin/main` after the push, equal to
  the local one) and its parent, V. Then the check of section 8; then **(b2)**, the run (section 5).
- **Stop (b)** is one #218 comment with its approvals stated separately (charter, section 9 (b)). It
  names V. Its approval of (b2) is conditional (R2-B9): it holds only once the receipt is recorded
  after (b1), its pushed lock SHA equal to the local lock commit and its parent equal to V, and every
  check of section 8 has passed. A missing or different receipt, or a failed check, returns the work
  to the maintainer.
- **V** is the exact commit of `main` that the freeze review verified: S, or the commit its one fix
  round verified; never a later one.
- **Nothing early:** no comparator run on the author's files before (b2); the comparator is exercised
  only on synthetic repositories (section 9). A failed step returns to its stop.

## 3. The revalidation (criterion 1)
- **The fix** (R3-6, G-1): `check_rows.norm` (after NFKC, which maps `⁻` to `−`, and `−` to `-`)
  turns a minus sign before a digit, across spaces or a line break, into one marker before it drops
  any other hyphen; a value written in the excerpt must not follow a digit, a point or that marker. Signed mantissa and exponent are
  therefore compared as written: `8 × 10⁵` no longer matches the printed `8 × 10⁻⁵`.
- **The sign test** (charter, section 3, T): `tests/test_v0524_c1.py`, the revalidation cases, at the
  v0.5.23 copy (`0c3dadea`) and after the fix. JUnit (block IE): before, 14 tests, 9 passed, 5 failed
  (C1-33 on three pages without its minus, a positive exponent against a negative one, an unsigned
  value inside a signed number); after, 14 tests, 14 passed. Hyphen and line-break controls pass in
  both.
- **Effect on the manifest's excerpts** (computed on the manifest alone, no page read): all 54 values
  stay written in their excerpts; five excerpts keep a minus or hyphen they lost before (C1-31, C1-33,
  C1-36, C1-42, C1-49: `km s−1` and `7188-1606-1`), so the page must now carry it too.
- **The rerun** (OPEN-V0524, item 2), once, as the check `revalidation` of the launcher (entry-point
  paths given absolute, shown here relative to the project folder):
  `revalidation/revalidate.py --pins calibration/v0.5.24/pins.json --repo .cache/v0522/inputs/repo
  --pdf .cache/v0522/inputs/pdf/tyc7188.pdf --manifest calibration/v0.5.22/c1_manifest.csv`. It
  checks the PDF and the manifest against their pins, reads `check_paper_numbers.py` from the pinned
  objects (its path and blob pinned), runs `pdf_pages.py` as a child process (`-I -B`) into
  `pages.txt` in its folder, then `check_rows.py`; it writes `revalidation.csv` and
  `revalidate.json` (SHA-256 of every input and output). No expression is parsed or evaluated. The CSV
  is copied by the launcher to `calibration/v0.5.24/revalidation/revalidation.csv`.
- **Result of `check-2`** (block IE, after `check-1` passed): 54 rows, the exact IDs, all
  `unchanged`, none `unresolved`, none changed; exit code 0, cause `exited`. `revalidation.csv`
  (SHA-256 `497fca0e…3e6e66`) is byte for byte v0.5.23's, from the same page text
  (`4e380a8e…9940a7`). It stays on record; criterion 1 is assessed on `check-3` (below).
- **The numeric boundary** (B8 of round 1; DECIDE-V0524-R1, item 2; commit `d7f37577`):
  `check_rows.on_page` finds the excerpt's characters in order with only white space between them,
  and refuses a match where a number continues past an end of the excerpt that is a digit (a digit,
  or a decimal point and a digit, directly before or after it): `8 × 10⁻⁵` no longer matches
  `8 × 10⁻⁵⁰`. Regression tests (JUnit, `tests/test_v0524_c1.py`): before the fix 69 tests, 5
  failed (each for that reason), 64 passed; after it 69 of 69. `revalidate.py --pages-sha256` stops
  before any comparison unless `pages.txt` is the pinned page text.
- **`check-3`** (block IF, once, after that commit was pushed; the same inputs and command as
  `check-2`, plus `--pages-sha256 4e380a8e…9940a7`): 54 rows, all `unchanged`, none `unresolved`;
  **no row changed** from `check-2`; exit code 0, cause `exited`. `revalidation-check3.csv` is byte
  for byte `check-2`'s (SHA-256 `497fca0e…3e6e66`); `revalidate-check3.json` records the same page
  text. **Criterion 1 is met on `check-3`**
  ([`revalidation/README.md`](../../calibration/v0.5.24/revalidation/README.md)).

## 4. The inputs (`inputs.py`; no network path)
- **One check, through the launcher** (`inputs-check`; entry-point paths absolute, shown relative):
  `inputs.py --pins … --repo
  .cache/v0522/inputs/repo --pdf .cache/v0522/inputs/pdf/tyc7188.pdf --manifest
  calibration/v0.5.24/c1_manifest.csv`. It reads the pinned commit through one `git cat-file --batch`
  (with `protocol.allow=never`, `GIT_NO_LAZY_FETCH=1`, no system or global config) and recomputes the
  SHA-1 of the commit, every tree and every regular-file blob; it refuses `.`, `..`, `.git`, a name
  Windows cannot write as itself and two paths equal up to case; it requires a `SHA256SUMS` blob and
  the C1 script's pinned blob, the preprint's size, MD5 and SHA-256, and the manifest's SHA-256.
- **What C1 reads, fixed before the lock** (R3-1, R3-2): from the manifest's expressions, by their
  syntax alone (`c1.files_named`; nothing evaluated), the files named (`J("name", …)` reads
  `selection/out/name`, `ROWS()` reads `candidates_final.csv`), plus `SHA256SUMS`. The record's
  `c1_inputs` gives each one's SHA-256 from its verified blob; a named file absent from the tree, or an
  expression outside the closed language, fails the check. The launcher copies `inputs.json` to
  `calibration/v0.5.24/inputs.json`, committed with the bundle.
- **Result** (block IE, `check-1` of the run log): `PASS`; 1,034 tree entries, 1,014 blobs verified,
  the script blob, `SHA256SUMS`, the preprint and the manifest as pinned, no name problem; `c1_inputs`
  holds the 10 files the 54 expressions name plus `SHA256SUMS`, none missing; exit code 0, cause
  `exited`. `inputs.json` was written with CRLF line ends (SHA-256 `0fe7db25…39ae06` in the
  after-entry); git stores it with LF (`eol=lf`), the same text, SHA-256 `0f49bb72…efdb9c2`, and that
  file is the one the run reads. Every writer of the bundle now fixes `newline="\n"` (a test checks it),
  so the run's records are stored as written.
- **The bundle these two checks ran** (`check-1`, `check-2`): the files of `3cd26bf1`, named by SHA-256
  in each before-entry. Since then (block IE, before any review): `inputs.py`, `revalidate.py`,
  `run_c1.py`, `effective.py` and `launch.py` write text with LF line ends (a change of the `newline`
  argument only), and `launch.py` refuses a relative entry-point path (section 5). Neither changes
  what the two checks computed. `check-3` (block IF) ran the files of `65716bd5`, named by SHA-256 in its
  before-entry; round 2's launcher, `effective.py` and `run_c1.py` came after it (section 7,
  disclosure).
- **Nothing is written** from the author's files: blobs are hashed in memory, never exported or
  parsed. A missing or invalid object fails the check and stops the work (OPEN-V0524, item 5 (iv)).

## 5. The run (b2), local
- **Where:** the maintainer's PC; the launcher itself is started at BelowNormal on CPUs 8 to 31
  (`cmd /c start "" /B /WAIT /BELOWNORMAL /AFFINITY 0xFFFFFF00 …`), the job on CPU 8.
- **The command** (from the project folder `R`, `C:/Projetos/refute`): `.venv\Scripts\python.exe -I -B
  calibration/v0.5.24/launch.py --step run --id run-1 --question "…" --input .cache/v0522/inputs/repo
  -- --config R/calibration/v0.5.24 --repo R/.cache/v0522/inputs/repo`; the launcher runs
  `.venv\Scripts\python.exe -I -B calibration/v0.5.24/compare/run_c1.py --config … --repo …` (R3-8)
  in `.cache/v0524/run-1/`, which must not exist. The rerun (b3) uses `run-2`. The child runs in that
  folder, so every value given to an entry point is an absolute path: the launcher refuses a relative
  or absent one before anything is launched or logged (exit code 2; a test checks it). The run log
  records paths relative to `R`.
- **The comparator** (`run_c1.py`): it verifies the pinned tree (`scan_tree`), then each file C1
  reads is read once from its verified blob into memory (R3-2): that buffer is what C1 evaluates, what
  integrity compares with `SHA256SUMS` and what the provenance hashes. A buffer whose SHA-256 differs
  from `inputs.json` is `input_not_fixed` (Refute's side; no defect counted). Nothing is exported. It
  writes `c1.json`, `integrity.json`, `verdicts.json`, `provenance.json` into `results.partial/` and
  renames it to `results/` as its last act; an existing `results/` or `results.partial/` refuses it.
  It never prints a value; a row's value is kept only if it is a number, a list of integers or
  true/false.
- **B6, a buffer not fixed** (round 1): a file whose SHA-256 differs from `inputs.json` is refused at
  that check: its bytes never reach C1, the row that reads it errors (`input_not_fixed`, no value),
  and the run records `input_not_fixed` (Refute's side, `INCONCLUSIVE`, no defect counted).
- **The close** (B2, B7, R2-B3): after the run, `launch.py --close run-1 --drive <Drive folder>`,
  under the same lock of the phase, refused while the job's name still opens (R2-B5) or a stop is on
  record. It first computes the effective outcome (`compare/effective.py`) and the close's plan: the
  Drive folder and the SHA-256 and size of every file it will copy, with every byte it will write
  (the outcome, the plan, the copy, its manifest and the close record) measured against the
  reservation and the destination's free space before the first write; past either, nothing is
  copied and the close is a stop. The plan is sealed as `sealed/run-1/close-plan.json`; then it seals
  `effective.json`, copies the run's folder and sealed records to the Drive with a SHA-256 manifest,
  checks each copy against the plan, seals `close.json` and appends its hash. A close cut short is
  completed by the next `--close` with the same plan: another Drive folder is refused
  (`drive_differs`), a source that differs from the plan is a stop, and a record or copy already
  written is checked, never rewritten. No start, check or rerun is admitted before the close.
- **The effective outcome** (`compare/effective.py`; verification, not an execution). No operator
  flag enters it (B7): it reads the run log (whole) and the run's sealed after-entry, checked against
  the hash the log holds.
  - **not run** (R3-3): no before-entry (a refused start, exit code 3), or a process known never to
    have been resumed (`started: false`: `start_failed`, `launcher_lost_unstarted`): `not_run`; the
    next start is allowed under the same approval (it is still counted against the cap of 2 runs, as
    every attempt is). A start that may have resumed (`start_unconfirmed`, `started` unknown) is a
    start, and a stop. `INCONCLUSIVE` is only for a run that started.
  - **criterion 3** (R3-1, B5): `results/` holds exactly the four files; each one's SHA-256 is the one
    `provenance.json` gives and the one the sealed after-entry recorded when the job ended, re-verified
    on disk; `c1.json` holds exactly the 54 fixed IDs, once each, with a status; the provenance names
    the pinned `author_commit`; its inputs equal the SHA-256 of the bundle's `c1_manifest.csv`,
    `pins.json` and `inputs.json`; the files read are exactly the inventory of `inputs.json`,
    `SHA256SUMS` included, each with that SHA-256, and C1's files are that inventory less `SHA256SUMS`.
    A deleted entry (`SHA256SUMS` included), a `null`, a wrong digest, another author commit or an
    output that is not the sealed one leaves it unmet; this is checked before any verdict of section 6
    becomes effective.
  - **the outcome** of a run that started is the verdict of `verdicts.json` only if criterion 3 is
    met; otherwise `INCONCLUSIVE`.
  - **the rerun** (b3; charter, section 8) is eligible only for a run that started and emitted no
    output (no file under `results/` or `results.partial/`, on disk or in the sealed record) for a
    Refute-side cause the launcher established from its own evidence (section 7): `wall_limit`,
    `guard_limit`, `os_time_limit`, `launcher_lost` or `disk_full`. It needs its own approval (b3);
    it uses the same lock, bundle, inputs and command, the id `run-2` and `--prior run-1`: the launcher
    refuses it unless run-1 is closed and eligible, and unless its before-entry's lock SHA-256
    (`claim.lock.json`, which a run requires), bundle SHA-256s, inputs and command equal run-1's
    (`rerun_differs_*`, nothing appended; R2-B7); its public before-entry carries the SHA-256 of
    run-1's after-entry line and closed line in the log, the trigger sealed in run-1's records.

## 6. Disposition (`compare/verdict.py`, v0.5.23's table)
| Condition, in this order | C1 |
|---|---|
| a file the rows read: its SHA-256, from the buffer read once from the pinned commit's verified blob and equal to `inputs.json`, differs from its one well-formed line in the author's `SHA256SUMS` (read the same way) | `NOT_REPRODUCIBLE` |
| the tree not verified; a buffer not equal to `inputs.json`; `SHA256SUMS` unreadable, or with a malformed or duplicate line; a listed file not compared; the row IDs not the 54 fixed; a comparator error; a row that errors; completed rows < 54; criterion 3 unmet (section 5) | `INCONCLUSIVE` |
| 54 of 54 completed, at least one outside its predicate | `NOT_REPRODUCED` |
| 54 of 54 completed, all inside | `REPRODUCED` |

Coverage reports completed and expected (54) rows, and "k of K files read compared with
`SHA256SUMS`" (k counts every comparison made), pin failures, files not compared and unlisted files
(fixed by the commit, never counted as checked). Predicates are those of `c1.py`: `exact`, `round:d`
and `sig:k` (half-up on the decimal value, after the scale), `range:lo:hi` (inclusive).

## 7. The launcher and the caps (`launch.py`)
- **Entry points** (charter, section 4; the only ones): `inputs-check` → `inputs.py` and
  `revalidation` → `revalidation/revalidate.py` (checks, 300 s reserved each), `run` →
  `compare/run_c1.py` (900 s). The inner command is exactly `.venv\Scripts\python.exe -I -B <entry>
  <arguments>` (R3-8; a test checks the list). Every argument is an absolute path that exists, except
  `--pages-sha256`, 64 lower-case hexadecimal digits (check-3).
- **The job:** a named Windows Job Object with `KILL_ON_JOB_CLOSE` and no breakaway flag, `JOB_TIME`
  (user time), `JOB_MEMORY` (1 GiB) and `AFFINITY` (CPU 8); the process is created suspended at
  BelowNormal and assigned; the launcher writes its intent (`resuming.json`, the PID) and sends the
  PID to the guard, which alone resumes it (R2-B1, R2-B4); `started.json` is written once the guard
  says it resumed it. The job's two output streams are kept to 1 MiB each (the rest counted, not
  kept; R2-B2).
  Its environment has no inherited `GIT_*` variable (B4), `TEMP`/`TMP` in its folder, every proxy
  variable on `http://127.0.0.1:9`, git with `protocol.allow=never` and `GIT_NO_LAZY_FETCH=1`.
- **One launcher at a time** (B3): an exclusive lock on `.cache/v0524/launcher.lock`, which the
  system releases when the process ends, covers a start from the reading of the log to its last
  write, a run's close and a recovery. Records are written whole (a partial name, then a rename) and
  never overwritten; a partial file left by a lost writer is removed by the next one.
- **Before a start** the launcher refuses (exit code 3; nothing run, nothing appended): another
  launcher active; a run log not whole (a torn line is kept byte for byte, R3-4); an execution not
  yet counted, or a run not yet closed; a stop on record; a cap the reservation would pass; less free
  space than the 50 MB reservation on the project's drive; a path not on a local fixed drive (R3-7);
  a repository, named by the entry point's own `--repo` or given as an input (B4), whose `.git` is a
  file, with a `commondir`, or with any alternates file (the object store must be self-contained); an
  existing folder; a second run without `--prior` naming the first, closed and eligible or `not_run`.
- **B1 and B10, the CPU bound** (OPEN-V0524, item 1; DECIDE-V0524-R1): before each start the cap
  reserves the step's full time, 300 s or 900 s. Three cutoffs end the job: the launcher's wall-clock
  kill and the system's `JOB_TIME` limit at the reservation less 60 s (240 s or 840 s), and a
  **guard**, a second process (`launch.py --guard`, BelowNormal) started before the job with its own
  handles to it and to the launcher, at the reservation less 30 s (270 s or 870 s) from the resume,
  whatever the launcher does; it ends the job at once if the launcher's process ends. **Only the
  guard resumes the job** (R2-B1): it resumes the process whose PID it is sent only within 60 s of
  being ready and only if that process is in the job; a guard that is gone, or past that window,
  resumes nothing, so no job runs unguarded. A start whose answer never comes is `start_unconfirmed`
  (a start, and a stop). The guard reports `terminated` only after a termination call the system
  accepted and with no process of the job left; it keeps ending the job for at most 30 s
  (`TERMINATION_S`), and a job still not empty is `not_gone`, a stop. On one CPU the job's user plus
  kernel time is at most its wall time, which is at most the guard's deadline plus its termination;
  the guard measures that termination and the after-entry records it (`guard_termination_s`); 30 s
  are reserved for it, and by construction no termination past them is counted as an end: it is a
  stop. Observed: 20 synthetic trials of a 4-process job in a kernel-heavy loop, each ended by the
  guard, took at most 0.016 s (`round-3/termination-trials.json`, `termination_trials.py`). The guard
  writes `guard.json`, whole: whether it resumed the job, how the job ended, the termination time and
  the job's accounting, written bytes included. The execution is counted
  at the largest of the reservation, the wall time and the job's user plus kernel time; either
  measure past the reservation is a stop. The system's limit ends a job with `ERROR_NOT_ENOUGH_QUOTA`
  (documented) or `STATUS_QUOTA_EXCEEDED` (`0xC0000044`, observed here). Tests: the wall kill; the
  system's limit with the launcher's kill off; **the guard with the launcher's kill off and a job
  spending kernel time** (before the fix: 153.9 s of wall time at a 4 s limit; after: ended at the
  deadline, user plus kernel time within the wall time); the count at the largest of the three.
- **B2 and B11, the disk reservation** (OPEN-V0524, item 1; DECIDE-V0524-R1, item 1 (a)): 50 MB is
  reserved before a start and held, with no other start, through the last write: for a check, its
  after-entry; for a run, its close (`effective.json`, the Drive copy and its manifest). The count is
  the largest of the reservation, the bytes on disk (the folder with its `tmp/`, the copies, the
  records with a fixed 64 KiB for the log lines, and for a run its sealed records and Drive copy) and
  the bytes the job wrote as the system counts them (`job_write_bytes`, the job's I/O write transfer
  count, temporary files included). Any excess is a stop. A copy is refused by its size, before it is
  written, if it would pass the reservation or the free space of its destination drive; the Drive
  copy likewise. A before-entry longer than 32 KiB is refused before it is appended; an after-entry
  that would pass its allowance keeps a digest and count of its inventory instead, and is a stop
  (R2-B3). **The bounds** (R2-B2): the entry points write only named files, each destination checked
  by a static test (`Path('inputs.json')`, `results / name`, `partial`, `os.replace(partial,
  results)`, and for the finished revalidation `script`, `work / 'revalidate.json'`, `sys.argv[2]`,
  `argv[3]`); `inputs.json` is at most 1 MiB and each of the run's four outputs at most 4 MiB, or it
  is not written (the run is then incomplete); the job's two streams at most 1 MiB each; the log
  lines 64 KiB. So the inputs check writes at most 3.1 MiB and the run at most 18.1 MiB, twice that
  with its Drive copy at the close, within the 50 MB reservation (a test sums them). Tests: a
  transient file written and deleted past the reservation (a stop, before the fix undetected); a copy
  refused before it is written (before the fix, written); a stream kept to its cap; an output past its
  bound never written.
- **Causes** (B7), each from evidence the launcher holds: `exited`; `wall_limit` (it ended the job,
  exit code 97); `guard_limit` (the guard reports it ended the job, exit code 98); `os_time_limit`
  (the system's code above, with the user time at the limit); `disk_full` (a non-zero exit, the
  job's last error line `No space left on device` and the drive below 1 MiB free); `start_failed`
  (the process was never resumed: nothing ran); `start_unconfirmed` (a stop); `not_gone` (a stop).
  **Processes left** (R2-B5): if the launcher or the guard finds a process of the job left, the
  launcher writes `pending.json` and no inventory and no after-entry, and exits with 4; nothing can be
  closed; once the job's name no longer opens, `--recover` records `not_gone` as a stop. Tests: a
  failed start; a failure on a full-looking drive without that line is `exited`.
- **A lost launcher** (killed, or the machine restarted) leaves a before-entry with no after-entry,
  which refuses every start. `launch.py --recover ID`, under the lock, appends its after-entry once
  the job's name no longer opens (every handle closed, the guard's included, so no process is left)
  and no recorded PID is alive: a run's sealed record already written whole is completed by its hash
  (B3); otherwise, with no intent on disk, nothing was resumed: `launcher_lost_unstarted`; with the
  intent, `launcher_lost`, with the job's accounting from `guard.json` (its written bytes checked
  against the reservation), or, without it, the stop `accounting_missing` (R2-B4); counted at the full
  time and disk reservation. It starts nothing. Tests: the killed launcher takes its job;
  recovery refused while the process lives; a sealed record completed, never rewritten; a partial file
  left behind.
- **The caps** (charter, section 6): 6 checks, 2 runs, 3600 CPU-seconds (6 × 300 + 2 × 900), 1 GB of
  disk; 0 bytes downloaded (no network path). Verification is not an execution: the tests, the
  bundle check, `refute verify`, `effective.py`.
- **Paths** (R2-B6): a path is local only if it is absolute, not a UNC or device path (refused from
  its text, before any call that could reach a server), on a drive whose type, read from its letter,
  is fixed, with no symbolic link, junction or mount point on the way (each folder checked with
  `lstat` from the root down); a repository's object store has none anywhere under `objects/`
  (`pack/` and `info/` included). The entry point's paths are checked so before they are probed.
- **Disclosure:** `check-1`, `check-2` and `check-3` ran under the launcher before these fixes (B1 to
  B7, R2-B1 to R2-B7); their after-entries have no guard or written-byte count. Each used under 1 s of wall time and
  under 110 KB in its folder, and each is counted at its full 300 s and 50 MB.

## 8. The check between (b1) and (b2)
All after the lock commit is pushed, before the run (B10):
- the receipt of section 2: the pushed lock SHA, equal to the local lock commit, and its parent V,
  the commit the freeze review verified;
- `refute verify calibration/v0.5.24/claim.yaml` gives `PASS`, and the lock file records
  `git_commit` V and `git_dirty: false`;
- `check_bundle.py --root . --commit V` gives `PASS`: the files on disk, apart from `claim.lock.json`
  and `LOCK_HISTORY.md`, are exactly the attachments, which are exactly V's files of the folder, each
  with the raw bytes of its blob in V;
- the input check, through the launcher (one of the 6 checks): `inputs-check` with `--fixed
  R/calibration/v0.5.24/inputs.json` (absolute, as every entry-point path) gives `PASS` (every check
  of section 4, and `c1_inputs` equal to the fixed one).

A `FAIL` of any, or a missing or different receipt, is a stop: no run. The receipt is recorded and
verified after (b1) and before (b2) runs; (b2)'s conditional approval in stop (b) names V and these
checks (section 2).

## 9. Tests (`tests/test_v0524_c1.py`, synthetic, no network)
- **Before the fix** (charter, section 3, rows T): `v0.5.24-lock-spec-review/before-0c3dadea/` asserts
  each row's property against v0.5.23's bundle; JUnit: 11 tests, 10 failed for the stated reasons, 1
  passed (the R3-7 control); the table in the review's README pairs each with its test here.
- **Revalidation:** the sign cases of section 3 and the hyphen and line-break controls; the inputs
  check and the revalidation end to end on a synthetic PDF and a git repository built with plumbing;
  nothing compared when an input fails.
- **Inputs:** a wrong blob, a missing PDF, a changed manifest, an absent commit (a missing object
  fails closed, the control of R3-7); `c1_inputs` fixed; a named file absent; an expression outside
  the language; the bundle's `inputs.json` naming exactly the 10 files the 54 expressions name, plus
  `SHA256SUMS` (parsed in block IE from the manifest alone, before any check).
- **Comparator** (on synthetic repositories): `REPRODUCED` with criterion 3 met and nothing exported;
  each object read once, value and digest from that read (R3-2's reader);
  `NOT_REPRODUCED`; a pin failure (`NOT_REPRODUCIBLE`); bytes not fixed before the lock
  (`INCONCLUSIVE`, no defect, and the row gets no value from them; R3-2, B6); a missing row ID;
  criterion 3 unmet for a deleted entry, `SHA256SUMS` deleted, another author commit, a `null`, a
  wrong input digest, an extra file, a changed output and an output that is not the sealed one (R3-1,
  B5); results never overwritten.
- **Launcher** (Windows): the exact command; a torn log kept and refused; an uncounted execution;
  non-local inputs, remote and local alternates, inherited Git variables, paths from the entry
  point's arguments (B4); the count at the reservation; the caps; the free-space refusal; the wall
  kill; the system's limit; the guard (B1); a child ended with its job; a killed launcher and its
  recovery; one launcher at a time, a sealed record completed, a partial file (B3); a copy refused by
  size and a transient write (B2); a failed start, `disk_full` evidence, both R3-3 states and the
  rerun's link through the launch records, a failed start of a run, no operator flags (B7, B11); a
  sealed run closed; the entry points' named writes (DECIDE-V0524-R1, item 1 (a)).
- **Before and after, round 2** (B11): the same test file against the launcher, `effective.py` and
  `run_c1.py` of `966c0155` (before) and of the fix: JUnit, 87 tests, 20 failed before (each for
  the defect it targets), 67 passed; 87 of 87 after. The per-case outcomes and the revisions tested
  are in `v0.5.24-lock-spec-review/round-2/`.
- **Before and after, round 3** (R2-B1 to R2-B7, R2-B10): the new tests against the four files of
  `e3f63d7d` (`launch.py`, `effective.py`, `run_c1.py`, `inputs.py`): JUnit, 109 tests, 19 failed,
  each a new test failing by assertion for the defect it targets; 109 of 109 after. The round-2
  baselines that failed on an absent helper or a changed signature are re-driven through each
  revision's own entry points (`launch`, `main`, `effective`'s own signature) with the same fixture:
  against `966c0155` they fail by reaching the wrong outcome (a launched run made `not_run` by a
  statement; a repository named only in the entry point's arguments not checked; outputs rewritten
  after the job leaving criterion 3 met). The R3-5 pair is re-driven against v0.5.23's `budget.py`
  with the disk 10 MB under each revision's stop point (`round-3/test_before_r3_5.py`: the start
  admitted, its control refused). Per-case messages: `v0.5.24-lock-spec-review/round-3/`.
- **Bundle:** the claim regenerated byte for byte; this file's copy; the manifest equal to v0.5.22's;
  no bytecode and none of the removed files; the disclosure against OPEN-V0524; `check_bundle.py`.

## 10. The pack, records, embargo and close
- **The pack** (charter, section 4; decision (0)): `replicate-pack.diff` adds
  `src/refute/packs/replicate/__init__.py` (v0.5.23's pack, its test plan naming `runner: local`,
  `launcher`, `inputs`, `comparator`, `pins`, `lock_spec`, `author_commit`, each named file an
  attachment; no run-time component runs), `tests/test_replicate_pack.py` (a lock and verify round
  trip through the registered entry point, and on a copy of this bundle) and one entry point in
  `pyproject.toml`. Codex reviewed the diff once, in its own conversation
  (`v0.5.24-lock-spec-review/pack-review/`): `NOT APPROVABLE`, three blocking findings, fixed in the
  current diff (SHA-256 `60d1c3f860c806f2b5c44d5cbaae924e17aa837e78c24c99a7bfb2edfd711cb8`):
  every test-plan field required, no default (B1); `fullmatch` for the commit and the target key
  (B2); an attachment that cannot be examined is left to `refute verify`, which reports it `FAIL`
  with the reason (B3); and both non-blocking findings (each legacy field refused as unknown from a
  valid plan; each run-time method refuses). The rewritten pack tests against the unfixed pack:
  JUnit, 60 tests, 9 failed for those reasons (B1 six, B2 two, B3 one), 51 passed; the fixed diff has
  not been reviewed again (the maintainer set one round). `uv.lock` stays byte-identical and
  `uv lock --locked --offline` passes (a scratch clone at `72e6b547` with the diff applied,
  `filelock` 4.3.2). That clone, with its own environment (`uv sync --frozen --offline`, every
  locked package but `filelock`, whose 4.3.2 wheel was not in the cache and which no test imports),
  ran the pack's tests with those of discovery, the experimental-import guard, the v0.5.22 and
  v0.5.24 bundles and the lock format: JUnit, 307 tests, 304 passed, 3 skipped (a FIFO and two
  symbolic links, unavailable on Windows), 0 failed; `tests/test_replicate_pack.py` 60 of 60. The
  maintainer approves the diff, with Codex's review of
  it, before the first `src/` commit; S then applies it verbatim (`git diff --name-only S^ S` is
  exactly those three files and `git diff S^ S` equals the diff), and `uv sync --locked` registers it
  in the project's environment (installing `filelock` 4.3.2 there, the release OPEN-V0524, item 3,
  approved; nothing else changes).
- **Run log** `docs/validation/v0.5.24/run-log.jsonl`, append-only: each before-entry (question,
  command, the SHA-256 of every bundle file, each input file's SHA-256 and size and a repository's
  `HEAD` commit, reservations, machine time) and each check's
  after-entry are public; a run's after-entry is sealed in `.cache/v0524/sealed/ID/` and the log gets
  only its SHA-256.
- **Embargo** (charter, section 10): from the run to the release, outputs, times, statuses and
  delivery dates stay in `.cache/v0524/` and in a Drive copy with a checked SHA-256 manifest; nothing
  of them goes into commits, issues or the STATUS line. **D1:** no public text that discloses the
  result before the delivery to the author is recorded (criterion 5); the release follows at once if
  `REPRODUCED`, otherwise 14 days after the recorded delivery.
- **C2 and D1, as OPEN-V0524, item 1, decides** (it controls here; B12): when no result exists
  (no lock, no launch) or the delivery has not occurred, stop (c) may approve, each on its own, a
  limits report and a gate record that cite sealed records by SHA-256 only; neither needs the notice
  or the email first, and neither is a disclosure under criterion 5. A text that discloses the result
  is published only after the delivery is recorded.
- **The report** `docs/reports/v0.5.24-report.md`, and every v0.5.24 record whose name says report,
  limits, close or gate, carries the disclosure of section 1 (a test).
- **When the lock is not reached:** the lock-spec's 3 rounds end without `APPROVABLE`, or the freeze's
  fix round leaves a blocking finding: no lock; "lock not reached" goes to the run log and the
  report; criterion 2 is unmet and criteria 3 to 5 are `not run`; the close is the maintainer's,
  under the advance rule.
- **The dependency gate** (OPEN-V0524, item 3; B9): `filelock` 4.2.4 → 4.3.2 is `950b08ce`; its
  branch's tip `6576f16d` (a test fix on top) passed `scripts/ci_evidence.py 6576f16d --level full`
  (run 48654575825, `workflow_dispatch`, created 2026-12-10T21:43:36Z, 32 test jobs, all success),
  and that run **completed** (its last job at 22:38:33Z) before `main` was fast-forwarded to it (its
  `push` run 48664556070, created 22:39:14Z, 41 s later; R2-B8). The dispatch run on `950b08ce` alone
  (48641683061) failed on the platform-dependent test that `6576f16d` fixes. Records:
  `v0.5.24-lock-spec-review/round-2/ci-evidence-6576f16d.txt` and `round-3/ci-order-6576f16d.json`
  (read from the GitHub API on 2026-12-10).
