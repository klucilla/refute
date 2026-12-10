# v0.5.24 lock-spec: C1 only, second attempt, run locally

> **Draft, not locked.** Block IE (#218). It details the charter
> ([`v0.5.24-charter.md`](v0.5.24-charter.md), commit `e50bdfa2`), opened by OPEN-V0524
> ([#218, comment 7599554004](https://github.com/klucilla/refute/issues/218#issuecomment-7599554004);
> body: [`open-v0524-body.md`](../validation/v0.5.24/open-v0524-body.md)). Where the two differ, the
> charter governs. OPEN-V0524, item 1, carries round 3's findings B10, B11, C2 and D1 into this file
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
  The lock commit adds only `claim.lock.json` and `LOCK_HISTORY.md`. Then the check of section 8;
  then **(b2)**, the run (section 5).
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
  what the two checks computed.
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
- **The effective outcome** (`compare/effective.py --config calibration/v0.5.24 --work
  .cache/v0524/run-1 --launched yes|no --cause TOKEN --out .cache/v0524/sealed/run-1/effective.json`;
  verification, not an execution; `TOKEN` is the after-entry's cause):
  - **not run** (R3-3): with no launch (a refused start, exit code 3, no before-entry), the outcome is
    `not_run`; a later start is allowed under the same approval. `INCONCLUSIVE` is only for a launched run.
  - **criterion 3** (R3-1): `results/` holds exactly the four files, each output's SHA-256 in
    `provenance.json` re-verified on disk; `c1.json` holds exactly the 54 fixed IDs, once each, with a
    status; the provenance's inputs equal the SHA-256 of the bundle's `c1_manifest.csv`, `pins.json`
    and `inputs.json`; every file read is in `inputs.json` with exactly that SHA-256, and the rows' files
    are exactly those read; every digest is 64 hexadecimal digits. A deleted entry, a `null` or a wrong
    digest leaves it unmet.
  - **the outcome** of a launched run is the verdict of `verdicts.json` only if criterion 3 is met;
    otherwise `INCONCLUSIVE`.
  - **the rerun** (b3) is eligible only for a launched run that emitted no output (no file in
    `results/` or `results.partial/`) for a Refute-side cause: `wall_limit`, `os_time_limit`,
    `launcher_lost` or `disk_full`.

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
  <arguments>` (R3-8; a test checks the list).
- **The job:** a Windows Job Object with `KILL_ON_JOB_CLOSE` and no breakaway flag, `JOB_TIME` (user
  time), `JOB_MEMORY` (1 GiB) and `AFFINITY` (CPU 8); the process is created suspended at
  BelowNormal, assigned, then resumed. Its environment: `TEMP`/`TMP` in its folder, every proxy
  variable on `http://127.0.0.1:9`, git with `protocol.allow=never` and `GIT_NO_LAZY_FETCH=1`.
- **Before a start** the launcher refuses (exit code 3; nothing run, nothing appended): a run log not
  whole (a torn line is kept byte for byte, R3-4); an execution not yet counted; a cap the
  reservation would pass; a free space on the drive below the 50 MB reservation; an input or object
  path (alternates included) not on a local fixed drive (R3-7); an existing folder.
- **B10, the CPU bound** (OPEN-V0524, item 1): before each launch the cap reserves the step's full
  time, 300 s or 900 s. The job is ended 60 s before it, at 240 s or 840 s, twice: by the launcher's
  wall-clock kill (`TerminateJobObject`) and by the system's `JOB_TIME` limit, which holds even if the
  launcher's watchdog stalls. The system checks that limit periodically: in block IE a CPU-bound
  synthetic job with the watchdog off ran 21.45 s of user time at a 20 s limit (1.45 s past it) and
  7.5 s at a 1 s limit; the 60 s margin covers both. On one CPU, user plus kernel time is at most
  wall time. The execution is counted at the largest of the reservation, the wall time from its start
  to the launcher's check that no process of the job is left, and the job's user plus kernel time
  from its accounting; if either measure passes the reservation, the execution is a stop. Tests: the
  wall kill; the stalled watchdog ended by the system's limit; the count at the largest of the three.
- **B11, the disk reservation** (OPEN-V0524, item 1): 50 MB is reserved against the cap before a
  start and held, with no other start, until the after-entry records the size: the folder (its `tmp/`
  included), the declared copies (to `calibration/v0.5.24/`), a fixed 64 KiB for the launcher's own
  records (its two log lines and a sealed record), and, for a run, the sealed copy to the Drive (the
  folder's size again). The count is the larger of the reservation and that size; above the
  reservation the execution is a stop. A test writes past a small reservation.
- **A lost launcher** (killed, or the machine restarted) leaves a before-entry with no after-entry,
  which refuses every start. `launch.py --recover ID` appends its after-entry (`launcher_lost`,
  counted at the full time and disk reservation) once the process recorded in `ID/job.pid` is not
  alive (the job died with its last handle); it starts nothing. Tests: the killed launcher takes its
  job; recovery is refused while that process lives.
- **The caps** (charter, section 6): 6 checks, 2 runs, 3600 CPU-seconds (6 × 300 + 2 × 900), 1 GB of
  disk; 0 bytes downloaded (no network path). Verification is not an execution: the tests, the
  bundle check, `refute verify`, `effective.py`.

## 8. The check between (b1) and (b2)
All on the lock commit, before the run:
- `refute verify calibration/v0.5.24/claim.yaml` gives `PASS`, and the lock file records
  `git_commit` V and `git_dirty: false`;
- `check_bundle.py --root . --commit V` gives `PASS`: the files on disk, apart from `claim.lock.json`
  and `LOCK_HISTORY.md`, are exactly the attachments, which are exactly V's files of the folder, each
  with the raw bytes of its blob in V;
- the input check, through the launcher (one of the 6 checks): `inputs-check` with `--fixed
  R/calibration/v0.5.24/inputs.json` (absolute, as every entry-point path) gives `PASS` (every check of section 4, and `c1_inputs` equal to the
  fixed one).

A `FAIL` of any is a stop: no run.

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
  (`INCONCLUSIVE`, no defect; R3-2); a missing row ID; criterion 3 unmet for a deleted entry, a
  `null`, a wrong input digest, an extra file and a changed output (R3-1); not run against a launched
  run with no output (R3-3); results never overwritten.
- **Launcher** (Windows): the exact command; a torn log kept and refused; an uncounted execution;
  non-local inputs and alternates; the count at the reservation; the caps; the free-space refusal;
  the wall kill; the stalled watchdog; a child ended with its job; a killed launcher and its
  recovery; a write past the reservation; a sealed run.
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
- **C2:** when no result exists (no lock, no launch) or the delivery has not occurred, stop (c) may
  approve, each on its own, a limits report and a gate record that cite sealed records by SHA-256 only.
- **The report** `docs/reports/v0.5.24-report.md`, and every v0.5.24 record whose name says report,
  limits, close or gate, carries the disclosure of section 1 (a test).
- **When the lock is not reached:** the lock-spec's 3 rounds end without `APPROVABLE`, or the freeze's
  fix round leaves a blocking finding: no lock; "lock not reached" goes to the run log and the
  report; criteria 2 to 5 are "not run"; the phase closes with declared limits after the gate.
