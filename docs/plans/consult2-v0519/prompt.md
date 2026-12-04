# CONSULT2-V0519: advice on the exposure catch-all and on whether to continue

You are a fresh, independent, read-only adviser for Refute, an open-source falsification framework
("agents propose, deterministic tests decide"). The maintainer authorized this session in
https://github.com/klucilla/refute/issues/218 (comment CONSULT2-V0519, 2026-12-04). Stay inside
that authorization.

## Your inputs and limits

- A clean checkout of `main` at `8e445e2ae21109ef0a1f232ddc76b2a5e334c9f4`:
  `/home/claude/consult2/repo`. Read anything in it. Never write, edit, stage or commit anything
  there and run nothing that writes there (no pytest caches, no `__pycache__`; if you run Python on
  a repository file, copy it to your scratch folder first and use `python3 -I -B`).
- Your only writable places: `/home/claude/consult2/scratch/` and `/home/claude/consult2/out/`.
  Write nothing anywhere else. Do not read other directories under `/home/claude`.
- Free internet research is allowed (file-format documentation: FITS, NumPy `.npy`/`.npz`,
  pickle protocols, HDF5, Parquet, SQLite, PDF streams, zip/gzip/bz2/xz/zstd/tar, Git pack files;
  TESS target-list sizes; literature on pre-registration and sunk-cost decisions). Each external
  fact you rely on carries its URL and the date you read it.
- Do NOT download or read any TESS/MAST product, light curve, target list, TOI table or TESS-EBs
  catalog, and no hidden, held-out or unexposed data. This is a design consult on text and code.
- Your answer is advice only: exploratory, not a verdict, not a rerun, not a phase; it spends no
  correction round. Never call anything "confirmed" or a "discovery".
- Stay well under 350,000 tokens.

## Where to look (all in the checkout)

- `docs/plans/v0.5.17-pool-rule.md` (§3 the TIC frame, §4.1 exposed TICs: "A TIC is eligible
  only if the frozen inventory establishes that it is outside every prior pool and has no recorded
  prior exposure, and every gap can be ruled out for that TIC. An unbounded gap makes every
  potentially affected TIC ineligible."), and `docs/plans/v0.5.19-pool-rule-amendment-1.md`.
- `docs/plans/v0.5.19-charter.md` and `docs/plans/v0.5.19-charter-amendment-1.md` (§5 terminal
  outcomes: any terminal non-success, including `not run`, spends #224's round 3 of 3; §7 caps;
  §8 Codex budget, now 30 rounds; 25 are used).
- `docs/validation/v0.5.19/lock/protocol-draft.md` (the lock draft; §5 the exclusion lists and the
  exposure gaps; §10 still open).
- `docs/validation/v0.5.19/lock/tools/` (`exposed_tics.py`, `gap_superset.py`, `scan_shards.py`,
  `zenodo_superset.py`, `draft_inputs.py`, `build_lock.py`) and `docs/validation/v0.5.19/lock/draft/`
  (the exploratory scan draft: about 92,667 files on the Drive archive and 158,519 in `.cache/`,
  about 7.8 GB read; 661 gaps, all with dispositions; 638,643 TICs in the inventory, 875,432
  excluded with dispositions).
- `docs/validation/v0.5.19/codex-lock/` (README and the rounds; `answer-r19.md` and
  `answer-r20.md` are the last two: round 24 found 7 blocking items, all applied; round 25, the
  last allowed by the block, found 8 blocking items, not applied: INPUTS: DEFECT, BUILD: NOT_READY).
- `docs/validation/v0.5.19/tools/runner19.py` and `docs/validation/v0.5.19/tools/harness19.py`.
- `ROADMAP.md` (current phase, its history) and `CLAUDE.md` (the rules; note "results are never
  tuned to pass a gate", over-exclusion, the 5 MB rule for raw outputs).
- The v0.5.19 freeze review and its adoption (`docs/plans/v0.5.19-freeze-review/answer.md`) for
  what a pass would establish: Path 2 (only the quiet class decides), the red gate is a floor
  (L6/L7), F1 would assess about 46 % of stars.

## The proposal under review

The adviser proposed, as a replacement for perfect reader coverage, a per-TIC catch-all:

> Every file of the exposure sources (repository history blobs, the Drive archive, `.cache/`, the
> Zenodo records) is listed in the lock with its SHA-256. At frame time, for each TIC of the frozen
> frame, each listed file is checked against its hash and decompressed recursively (zip, gzip,
> bz2, xz, tar, PDF streams), and its raw bytes are searched for the TIC's locked encodings
> (decimal ASCII with digit boundaries, zero-padded to 16 digits, the UTF-16LE and UTF-16BE forms
> of both, and 4- and 8-byte binary integers, little- and big-endian). A hit, or a listed file
> whose hash changed or that is missing, makes that TIC ineligible. A file that cannot be
> decompressed keeps its locked disposition. Over-exclusion only removes stars.

The adviser's claim is that this makes Codex lock round 20's reader findings (2, 4, 6) moot and
leaves findings 1, 3, 5, 7 and 8 as real defects to fix.

## Questions

1. **Soundness.** Does the catch-all satisfy pool rule §4.1 as written ("every gap can be ruled
   out for that TIC")? Which encodings or containers would it still miss (for example float32 or
   float64 values, hexadecimal, base64, BCD, delta- or dictionary-encoded columns, HDF5 chunks
   with filters, Parquet/Arrow with snappy or zstd, SQLite pages, Git pack deltas, zstd, 7z, rar,
   encrypted archives, numbers split across lines or cells)? Which of those could plausibly hold a
   TIC in this project's files (look at what the scan draft actually found)? What must the lock fix
   for the catch-all to be deterministic and auditable (manifest, hashing, the decompression list,
   depth and size limits, the encodings, the digit-boundary rule, what "cannot be decompressed"
   means and which disposition then applies)? Are Git pack files and history blobs better searched
   as unpacked objects?
2. **Risk of draining the frame.** With binary 4- and 8-byte integers searched over about 8 GB,
   how many spurious hits should be expected for a frame of N TICs (estimate N from public
   knowledge of TESS 2-minute target lists per sector, without downloading one), and could that
   drain the frame below what Path 2 needs (100 quiet stars)? Should the binary search be limited
   (aligned only, only inside files whose format holds integer arrays, or not at all)? Give a
   recommendation with a number.
3. **Feasibility and cost** on the maintainer's machine (16 cores / 32 threads, processors 0 to 7
   left free, at most 10 workers in business hours, NumPy available, no new dependency): a design
   sketch and an estimate of wall time and CPU-h for about 8 GB plus the repository history.
4. **The eight findings of Codex lock round 20** (`answer-r20.md`): for each, is it still
   essential with the catch-all in place, answered by it, or a declared limit? Say which ones are
   real defects that could admit an exposed star, change a recorded outcome, allow a second
   attempt or lose a record.
5. **Continue or stop.** Weigh honestly: the process cost so far (count the blocks and Codex rounds
   spent on the lock since the freeze review, from the records), the remaining budget (5 Codex
   rounds), the convergence trend of Codex findings, the time window (Sector 110 or 111, release
   cutoff 2027-02-07, phase deadline 2027-02-21), and what a pass would establish (and what a
   fail or `INCONCLUSIVE` would). Compare (A) a last attempt with at most three Codex rounds and
   the catch-all, (B) ending now with the measurement `not run` (round 3 of 3), (C) any other
   option within the rules (for example pausing the phase until a calmer date inside the time box,
   or narrowing the exposure sources the lock must cover with a declared, evidenced argument).
   Give one recommendation and the smallest next step.

## Your answer

Write it in **Brazilian Portuguese** (plain language, short paragraphs, no em dashes) to
`/home/claude/consult2/out/answer.md`. Start with one line
`Verdict: CONTINUE_WITH_CATCHALL | CONTINUE_OTHER | STOP_NOT_RUN | OTHER` and a one-paragraph
summary, then the five answers, what you could not check, and the sources (URL and date read).
Keep it under about 2,500 words.

When done, reply with only: the path of the answer, its size in bytes, its SHA-256 and the
verdict line.
