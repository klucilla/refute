# v0.5.19 block DP: a probe of the exposure archive (PROBE-V0519)

Labels: `exploratory`, `method_status: not_validated`. This is a measurement of counts and sizes,
not a verdict, not a rerun, and not a lock: it creates no lock, seed or ordering and runs no Codex
round. It reads no TIC list and compares nothing to any TIC.

Authorization: PROBE-V0519, [#218, comment 7423083447](https://github.com/klucilla/refute/issues/218#issuecomment-7423083447)
(by klucilla, unedited; stored as [`../lock/sources/probe-v0519.json`](../lock/sources/probe-v0519.json)),
items 2 and 3. The advice behind it is CONSULT2-V0519
([`docs/plans/consult2-v0519/`](../../../plans/consult2-v0519/RECORD.md)). This file, the script
[`probe.py`](probe.py) and its synthetic tests (`tests/test_v0519_probe.py`) are committed and pushed
before the probe runs; the result and a note follow in one later commit.

## Question

What would it cost to freeze, at the lock, every integer that the archive holds in any form the
catch-all would search? PROBE-V0519 item 2 fixes what is reported: bytes by format and container;
the files that cannot be decompressed; `M_d` (distinct decimal runs by digit count, after
zero-stripping, including the UTF-16 and float64 forms); the size of the 8-byte set; B4 (bytes of
NumPy and pickle members eligible for the 4-byte search); time and CPU. Item 3 adds the projected
chance loss and whether the frozen set fits in the lock.

## Choices (fixed before the run)

**Roots.** One reader, in this order:

1. The Drive archive `K:/Meu Drive/Pessoal/Projetos/refute`.
2. `C:/Projetos/refute/.cache`, which holds the Zenodo records' files already on disk
   (`.cache/v0519dn/zenodo/`), except the probe's own folder `.cache/v0519dp/` (its state, its
   scripts and the stored source page).
3. Git objects, all types, reachable or not, unpacked with `git cat-file`: this repository's
   store (`.git`); every store found in roots 1 and 2 (a `.git` folder, a bare repository, the
   `.git` file of a worktree or submodule), each read once by its common folder; and every git
   bundle or pack file found as a top-level file of roots 1 and 2, unpacked into a temporary bare
   repository under the probe's state folder (alternates: this repository's objects). An object
   is read once across all stores (by object ID).

A path whose real path leaves its root is not opened (counted). A store whose common folder or
alternate object folder leaves the roots (and this repository's store) is not read (counted).
`K:/Meu Drive/Pessoal/Segurança` is outside every root, and the guard names it too.

**The guard, before any open.** It is applied to every path and its real path, every archive member
name, every git tree entry (a guarded folder guards everything below it) and every path of a git
index. A name is guarded when a component, casefolded, contains `gnupg`, `keyring`, `credential`,
`secret`, `token`, `private-keys` or `seguran`, or equals `.ssh` or `ssh`, or when the last
component matches `gap_superset.SECRET_NAME` (key, certificate, keystore and credential file names,
`.env`, `.netrc`, `known_hosts`, `authorized_keys`, cloud-init seed files). A guarded item is
recorded only as a count and a size; its bytes are never read. A git object that no name reaches (a
dangling blob) is read: there is no name to guard.

**Containers, by magic bytes (not by file name).**

| Expanded | Recorded as partial (count, bytes, reason) |
| --- | --- |
| zip, gzip, bzip2, xz, tar (`ustar`), PDF streams whose first filter is FlateDecode; top-level git bundles and packs (git phase) | zstd, 7z, rar, lz4, snappy (no reader in the environment; no new package); an encrypted zip member; an unsupported zip method; a decompression error (the bytes read before it are kept and searched); a PDF stream with another first filter; a bundle or pack inside a container; a depth or size cap |

Every layer is also searched raw before it is expanded. Format labels (bytes by format): numpy,
pickle, parquet, hdf5, sqlite, fits, png, jpeg, gif, arrow, matlab, elf, pe, the containers above,
`text` (no NUL byte in the first 512 bytes) and `binary`.

**Depth and caps.** Nesting depth 8; a member is expanded up to 4 GiB; a top-level file (or git
object) up to 32 GiB in all. A member up to 512 MiB stays in memory; a larger one is spooled to the
state folder and deleted as soon as it is read.

**Encodings.** Every value is an integer of 1 to 10^10 − 1 (1 to 10 significant digits).

| Family | What is read |
| --- | --- |
| A, decimal | maximal runs of ASCII digits, leading zeros stripped; the same in UTF-16 LE and BE at both alignments (in a chunk that holds a NUL byte); a decimal mantissa with an exponent (`1.2345e+08`) when its value is an integer; every path and archive member name, as UTF-8. A run of more than 10 significant digits is counted by length (11 to 19, 20 or more), not kept. |
| F, float64 | every 8-byte window, both byte orders, any alignment, whose IEEE value is an integer in range |
| I, int64 | every 8-byte window, both byte orders, any alignment, whose integer value is in range |
| B, 4-byte | every 4-byte window, both byte orders, any alignment, value above 0, only in layers whose format is numpy or pickle; kept in one 2^32-bit bitmap per worker (see the amendment below) |

A layer is read in chunks of 32 MiB, with 4 KiB carried into the next chunk, so a run or a window
across a chunk boundary is read whole.

**What is reported** (in `probe-result.json`, counts and sizes only):

- bytes by format and by container (distinct content: a file once per SHA-256, a git object once
  per ID; gross also); partial layers with their reasons; guarded items; read errors;
- `M_d`, d = 1 to 10, for **A ∪ F** (decimal, UTF-16 and float64: item 2's definition) and for
  **U = A ∪ F ∪ I ∪ B** (every form the catch-all would freeze);
- the 8-byte set **F ∪ I**, by digit count and in total;
- B4, the bytes of numpy and pickle layers (distinct content; gross also);
- the projected chance loss `loss_d = M_d / (9 × 10^(d−1))`, d = 7 to 10, for U and for A ∪ F;
- the frozen set U written as a `tics` list in `build_lock.py`'s format (`json.dumps(..., indent=1)`):
  its exact plain size, its zlib level-6 size (git's default level; counting stops once it passes
  the limit of the fit test), whether one record of at most 100 MiB holds it, how many such
  records it needs, and the memory the unchanged runner would need to read it;
- wall time and CPU of the run and of the merge.

Nothing else is written: no value, no list of paths. The working state (each unit's sorted value
sets and the workers' 4-byte bitmaps, under `.cache/v0519dp/state/`) is never committed or
printed, and it is deleted after the merge; the deleted paths are listed.

**Machine.** Python from `.venv` only; launched through `scripts/launch_pinned.ps1` (processors
8 to 31, processors 0 to 7 left free, priority BelowNormal). Workers: 10 on weekdays from 08:00 to
18:00 local time, 20 otherwise; Drive units in flight (downloads): 2 and 6. A batch submits work
for at most 25 minutes, then drains; a unit holds at most 64 MiB or 400 files (or one larger
file), a git unit at most 2,000 objects or 256 MiB. Resume is by content: at each start, every
file of a finished unit is hashed again, and a unit whose content changed is read again. CPU is
counted as the workers' CPU plus the CPU of every git process (Windows: `GetProcessTimes`) plus
the coordinator's. The cap is 3 CPU-h; at 80 % (8,640 s) the run stops, writes its status and the
maintainer is told. A probe that did not finish has no result.

## Decision rule (PROBE-V0519 item 3)

> continue to the inverted catch-all at the lock only if B4 is at most 0.5 GB, the projected
> chance loss for 9-digit TICs is at most 20 %, and the frozen set fits in the lock without
> changing runner19.py. Otherwise I end the phase with the measurement 'not run' (round 3 of 3),
> the reason recorded as procedural.

Applied mechanically by `probe.decide` inside `probe.py merge`:

1. **B4**: distinct-content bytes of numpy and pickle layers ≤ 500,000,000 (0.5 GB, decimal).
2. **Loss**: `loss_9 = M_9(U) / (9 × 10^8) ≤ 0.20`. U, not A ∪ F: the catch-all would freeze every
   form it searches, so its chance loss is the loss of U; U contains A ∪ F, so this is the
   stricter reading. Both are reported.
3. **Fit**: `runner19.exposure_exclusions` reads each gap's disposition record (a JSON list of
   positive integers, with no size limit) from the lock commit, and `build_lock.py` writes one
   record per gap. The set fits if (a) U, written as `tics` lists in `build_lock.py`'s format,
   needs no more records of at most 100 MiB − 64 KiB than the draft has gap records (read by the
   merge from `../lock/draft/scan-draft.json`), (b) U's zlib level-6 size plus this
   repository's current pack size (`git count-objects -v`) is at most 10^9 bytes, and (c) the
   unchanged runner can hold it: `|U|` times the peak bytes per value of what
   `exposure_exclusions` does with a record (its bytes, `json.loads`, the set of its `tics`;
   measured by `tracemalloc` on 10^6 nine-digit values during the merge) is at most half of this
   machine's physical memory. Source for (a) and (b): GitHub's documentation,
   [`sources/github-large-files.json`](sources/github-large-files.json) (URL, retrieval time,
   SHA-256 of the page, and the two sentences used: a file above 100 MiB is blocked; a repository
   ideally stays below 1 GB).

**CONTINUE** if 1, 2 and 3 all hold; otherwise **STOP**. A probe stopped at the CPU cap or by an
error gives no result, and the agent stops for the maintainer.

## Amendment before any run (2026-12-04)

Made after the rule commit `0d3dde74a5001e835d7cf752c185add19869013d` and before the probe read
any real data (no plan, no run). A benchmark of the kernel on synthetic bytes only (64 MiB each of
random bytes, digit-rich text, a float64 array read as a NumPy layer, and zlib output) gave 52, 84,
4,563 and 52 s of CPU per GiB: the 4-byte family, sorted per chunk and stored per unit, would
have used up the 3 CPU-h cap with a few GiB of NumPy layers. The 4-byte family is now kept in one
2^32-bit bitmap per worker process (a file in the state folder, set without sorting) and OR-ed
into U at the merge; the same benchmark then gives 156 s of CPU per GiB for the NumPy layer.
Nothing else changes: not the roots, the guard, the encodings, what is reported or the decision
rule. One consequence: a unit read again (its content changed between two invocations, or it
failed part way) leaves in the bitmap the 4-byte values it read the first time, so U can only
grow, by values the archive held when they were read.
