# CONSULT2-V0519: the answer, English translation

Translated by the agent from [`answer.md`](answer.md) (Brazilian Portuguese, stored unchanged). The
original prevails. Labels: `exploratory`, `method_status: not_validated`. Advice only: not a verdict
of Refute, not a rerun. Added in block DR (CLOSE-V0519, item 5; gate finding A5). Numbers, paths,
links and code are copied as written; decimal commas become decimal points and the thousands
separator "." becomes ",".

---

Verdict: CONTINUE_OTHER

**Summary.** Exploratory advice, not a verdict. The catch-all idea is good, but not as written. Three
points bring it down: (1) the 4-byte binary search over the whole archive empties the frame (less
than 3 % of the TICs remain, probably less than 1 %); (2) running it "at frame time" over about
251 thousand live files makes any file changed within two months render the whole frame ineligible,
and it still requires changing the already-approved runner; (3) the real archive is not 8 GB: the
draft lists another 27.5 GB unread on the Drive (24.4 GB are `.rpc` cases in float64) and 3.3 GB in
`.cache/`. I recommend continuing with an **inverted catch-all, done at the lock**: extract once the
set of all integers present in the locked encodings, freeze it with a hash and a count, with no raw
4-byte search. Before spending any Codex round, a cheap probe measures the size of that set. If the
probe or up to three Codex rounds do not close, end with `not run`.

## 1. Soundness

**Does it meet §4.1?** Only as a declared limit, not as proof. §4.1 asks that "every gap can be ruled
out for that TIC". The catch-all rules out the gap only if the TIC, if it is in the file, is in one
of the searched encodings. That is a `bounded` record with evidence, never `superset`. Sufficiency
remains the maintainer's judgement at the lock approval (protocol draft, §5). Two sentences of the
rule weigh against the proposed version: §4's heading says "each list frozen, hashed and counted in
the lock", and a per-TIC evaluation at frame time leaves no counted list in the lock. Done at the
lock, the catch-all is only the rule the draft already uses for JSON that does not parse ("every run
of digits"), extended to all files. I see no rule change in that.

**What it still misses, and what is plausible in this project:**

- **float64 and exponential notation (plausible, include).** `np.loadtxt` returns float64 by default
  (I checked locally, NumPy 2.5.3) and `np.savetxt` writes `'%.18e'` by default: TIC 123456789
  becomes `1.234567890000000000e+08`, which the digit search does not find. The archive has `.npy`,
  `.npz`, `.pkl` and the `.rpc` files with `<f8` and `<i8` arrays. Include float64 LE and BE
  (8 bytes, negligible risk of a chance hit) and a rule for a mantissa with an exponent.
- **Zero padding at another width (plausible).** The proposal covers only plain decimal and 16
  digits. Replace it with: a maximal run of ASCII digits, leading zeros removed, numeric comparison.
  It covers any width.
- **int32 in NumPy, pickle and FITS (plausible).** Pickle writes integers below 2^31 as `BININT`,
  4 bytes little-endian (I checked locally). A `<i4` field of a structured array and a FITS `J`
  column are also 4 bytes. See answer 2 for the treatment.
- **Base64 (possible).** There are 2 `.b64` files, and the project itself stores answers in base64
  inside JSON. Treat long base64 runs as a container layer.
- **Git packs and loose objects (certain).** The content is deflated and may be a delta of another
  object; a raw search finds nothing. Yes, history must be searched as unpacked objects.
- **PDF and images.** Octal escapes, text split in `TJ` arrays, fonts with their own encoding and
  chart pixels are left out. A declared limit, like the current `images-and-fonts`.
- **Parquet, Feather, ORC, HDF5, `.mat`, SQLite.** Parquet has a dictionary and
  `DELTA_BINARY_PACKED`; SQLite stores integers in 1, 2, 3, 4, 6 or 8 bytes big-endian (a TIC below
  2^23 takes 3 bytes). The draft found 23 `.parquet` (74 kB), 4 `.feather`, 7 `.hdf5` (14 kB), 16
  `.orc` and 777 `.mat`, all in `.cache/` and tiny, looking like test data of installed packages. I
  saw no SQLite, zstd, 7z or rar in the list of suffixes. A declared limit per format, with the
  count.
- **Hexadecimal, BCD, numbers split across lines or cells, a thousands separator:** unlikely for
  identifiers here. Declare.
- **Not covered by any search:** the 75 secret files never opened and, more importantly, sources the
  list does not enumerate (issue comments, CI artifacts, the VMs' disks). The catch-all does not
  answer that.

**What the lock must fix:**

1. Manifest: canonical path, size and SHA-256 of each file, computed **in the same read** that
   extracts (no resumption by mtime). Secrets enter only by name and size. The manifest exceeds
   5 MB: it stays out of git, with its SHA-256 in the lock.
2. Containers by **magic**, not by suffix: zip (includes npz, whl, pth), gzip, bz2, xz, tar, PDF
   zlib, Git objects. All from the standard library.
3. Maximum depth (I suggest 8), an expansion cap per member and in total, and the rule of
   overlapping chunks for large files.
4. The encodings and the boundary rule (above).
5. "Does not decompress" = a recognized format with no reader (zstd, 7z, rar, snappy, encrypted
   member), an error mid-stream or a cap reached. What came out is searched, `partial` is recorded,
   and the file needs a declared limit with evidence; without it, the lock build stops.
6. Git: `git cat-file --batch-all-objects` in each repository (commits, trees, tags and blobs,
   including unreachable ones), deduplicated by ID. Loose packs and bundles are indexed in a
   temporary repository in `.cache/`; if that fails, item 5 applies. Before requesting a blob, check
   **all** its names in the trees against the secrets rule.

## 2. Risk of emptying the frame

**N.** The Sector 56 page says 13,000 targets were selected for 2-minute cadence; the repository's records
give 13,000 (S107) and 10,802 (S108). I estimate 11 to 13 thousand per sector, up to about 24
thousand raw with two sectors, before exclusions.

**4 bytes.** In high-entropy bytes, each 4-byte window matches a given TIC with probability 2^-32.
With two endiannesses and unaligned windows, the expected hits per TIC are λ = 2B/2^32, or 0.47 per
GB.

| High-entropy bytes | λ | TICs that survive |
|---|---|---|
| 8 GB | 3.7 | 2.4 % |
| about 12 GB (the float64 `.rpc` files alone give some 9 effective GB) | 5.6 | 0.4 % |
| 0.5 GB | 0.23 | 79 % |
| 0.2 GB | 0.09 | 91 % |

With N = 12 thousand, between 45 and 290 TICs remain; with 24 thousand, between 90 and 580. The
charter (§7) estimates about 220 usable TICs for 100 quiet stars. **Yes, it empties below what
Path 2 needs.** "Aligned only" divides λ by four, still loses more than half and has no definition inside
containers.

**Recommendation with a number.** No raw 4-byte search over the archive. Search 4 bytes (LE and BE,
unaligned) **only** inside files or members whose magic is NumPy or pickle, and read whole integer
columns of FITS tables through the format reader. Fix in the lock the total B4 of those bytes with
a cap of **0.5 GB** (expected chance loss of at most 21 %). The draft suggests some 0.2 GB (loss near
9 %). 8-byte integers and floats may be searched everywhere: about 10^-8 chance hits per TIC in
40 GB.

**Decimal costs too.** Every run of digits counts, including pieces of hexadecimal hashes and of
numbers with a point. The loss for a TIC of d digits is about M_d / (9 x 10^(d-1)), with M_d the
number of distinct runs of that length. I did not measure M_d. The 657 JSON and JSONL gaps alone
already give 218 thousand integers. With 10^7 distinct runs of 9 digits the loss would be near 1 %;
of 8 digits, near 10 %; TICs of 7 digits or fewer may almost all disappear. This does not empty the
frame, but it biases it towards high TICs: a limit to declare.

## 3. Feasibility and cost

**Design.** Do not search per TIC (N patterns over 40 GB does not close). Invert: one pass per file,
in a `ProcessPoolExecutor` with 10 processes on processors 8 to 31, below-normal priority.

1. Read in blocks, update the SHA-256, generate the layers (raw and decompressed).
2. In each layer, with NumPy: a digit mask, boundaries by `diff`, vectorized conversion of the runs
   with up to 10 significant digits; the same on the UTF-16 planes; 8-byte windows with the high
   bytes zeroed (int64) or with an integer exponent (float64).
3. `np.unique` per file, one result record per SHA-256 (that is the resumption), a final merge into
   one sorted file, with a hash and a count.

**Cost (an estimate, not measured).** About 39 GB raw plus 5 to 10 GB of layers and Git objects. At
20 to 40 MB/s per process: 1 to 3 CPU-h. A wall clock of 1 to 4 hours, dominated by the Drive read
(the previous scan summed 7,160 s of wall time in the shards for 4.8 GB). It fits in the
exploration cap of 5 CPU-h.

**The real problem is the size of the set.** With 10^7 to 10^8 integers it does not fit in JSON
records in git, and `runner19.exposure_exclusions` reads the TICs from the lock commit. Either the
set fits (with exception E10 widened), or the runner gains a read of an external file by SHA-256,
which reopens the review of a runner that round 18 approved. Only the probe says which of the two.

## 4. The eight findings of round 20

| # | With the catch-all | A real defect? |
|---|---|---|
| 1. Resumption and stale coverage | **Still essential.** The new design solves it if it uses identity by content and a single result for the inventory and the dispositions. | Yes: it can admit an exposed star; the loose state folder allows reusing an old build. |
| 2. Format readers | **Answered** for UTF-16, deep pickle and long integers; NumPy `<i4` only with answer 2's 4-byte rule. The PDF octal escape becomes a declared limit. | It stops being one, with those two residues. |
| 3. Named FITS without a gap | **Answered in fact:** the header's TIC is ASCII decimal. I partly disagree with the adviser: it stays real only if the old code keeps deciding. Fixing it is one line. | Today yes; with the catch-all, harmless. |
| 4. Git and Zenodo | **Half.** Git: answered by unpacked objects and a content search. The discovery of Zenodo IDs only in `HEAD` is not answered. | The Zenodo part yes (an omitted source). Small: extract `zenodo.<id>` in the same pass. |
| 5. Do-not-open rule | **Essential, and it gets sharper:** reading every byte needs a single guarded reader. | Yes, but of another kind: it violates the maintainer's rule, it does not admit a star. |
| 6. Package origin | **Answered:** package files are searched like any other. The rest (fixtures in Parquet, HDF5, ORC) is the "local RECORD only" limit that Codex itself offers. | It becomes a declared limit. |
| 7. Quotes in the EB catalogue | Unrelated. **Essential.** `strict=True` and two tests. | Yes: it can admit a catalogued binary. |
| 8. `verify` accepts an empty lock | Unrelated. **Essential.** | Yes: a swapped or omitted input passes unchecked; it can admit a star and lose a record. |

The adviser's claim stands as: 2 and 6 yes, 4 by half, 3 also disappears, and 1, 5, 7 and 8 remain.
The catch-all opens new surfaces (manifest, decompression, storage of the set) that Codex will look
at from scratch.

## 5. Continue or stop

**Cost so far (from the records).** Since the freeze review: 9 blocks (DF to DN) and 20 Codex rounds
on the lock (budget 6 to 25), between 2026-12-03 and 2026-12-04. 5 rounds remain.

**Trend.** Blocking findings per round: 7, 6, 8, 7, 7, 4, 2, 4, 4, 3, 6, 2, 4, 4, 3, 2, 4, 0, 7, 8.
Each new theme restarts near 7. The eligibility evidence did not converge in 10 rounds and ended in
a rule amendment. The runner took 8 rounds to reach zero. The current theme went from 7 to 8. At the
historical rate, three rounds for a new design is less likely than likely. What plays in its favour:
the inverted design swaps about 2,000 lines of readers for a few hundred. That is my judgement.

**Window.** Sector 110 ended on 2026-11-26. By the records, the bulk scripts come out 12 to 45 days
after the end: between 2026-12-08 and 2027-01-10. The lock must come before. If S110 is lost, S111
remains (end on 2026-12-22, estimated release between 2027-01-03 and 2027-02-05, cutoff on
2027-02-07): a single sector, a short margin.

**What a result establishes.** Approval: F1 passes v0.5.17's gates on 100 quiet stars, worded as L6
requires, with the red gate as a floor (L7), F1 assessing about 46 % of the stars, with the limits
label. Failure: #224 unmet, F1 off real data. `INCONCLUSIVE`: the same formal cost, with no
information about F1.

**The options.**

- **(B) Stop now.** It spends round 3 of 3 for certain. An (A) that fails spends the same thing.
  Stopping only saves effort. What has already been spent should not enter the account.
- **(A) as proposed.** I do not recommend it, for the three defects of the summary.
- **(C) Pause.** It costs little, but the lock has to precede the sector's release; pausing beyond a
  few days trades S110 for S111.
- **(C) Narrow the sources.** §4.1 speaks of "permitted ledgers, manifests, run logs and other
  permitted ID records", not of every byte on the disk. It is legitimate to declare, with evidence,
  that virtual environments and third-party clones are not exposure records. But LOCKPREP item 4
  already fixed that a gap is never presumed harmless; reopening that costs more than the probe.

**Single recommendation.** Continue with the inverted catch-all, at the lock, with no raw 4 bytes,
preceded by a probe with a decision rule written beforehand. At most three Codex rounds; without
`APPROVABLE` at the third, end with `not run`.

**Smallest next step.** A comment by the maintainer authorizing an exploratory probe (question and
choices recorded beforehand, up to 3 CPU-h): a script of a few hundred lines, with the guarded
reader, over the same roots. It queries zero TICs and reports only: bytes per format and per
container, M_d per number of digits, the size of the 8-byte set, B4, files that do not decompress,
time and CPU. A rule fixed beforehand: continue if B4 is at most 0.5 GB, if the projected loss for
9-digit TICs is at most 20 % and if the set fits without changing the runner (or the maintainer
accepts that change in writing). Otherwise, (B).

## What I could not verify

- No file of the Drive or of `.cache/`: the real entropy, M_d, B4 and the size of the set are
  estimates.
- The overlap between the 875,432 TICs already excluded and sectors 110 and 111 (I opened no target
  list).
- Whether the TICs exceed 2^31, and the maximum number of digits.
- Whether `shard_wall_s` is a sum or a clock, hence the Drive's real speed.
- CI of commit `9387ab5f` and the current use of the exploration cap.
- Exposure sources outside the four listed.
- I did not read the answers of rounds 1 to 18; I used the README's table.
- I used no literature on sunk cost; answer 5's argument is only the symmetry of cost between (B)
  and an (A) that fails.

## Sources (read on 2026-12-04)

- Sector 56, 13,000 2-minute targets: https://heasarc.gsfc.nasa.gov/docs/tess/sector56_summary.html
- Extended mission, "approximately 20,000 targets per sector": https://heasarc.gsfc.nasa.gov/docs/tess/the-tess-extended-mission.html
- Git pack format (deflated data, deltas on a base object): https://git-scm.com/docs/gitformat-pack
- Parquet encodings (PLAIN little-endian, RLE_DICTIONARY, DELTA_BINARY_PACKED): https://parquet.apache.org/docs/file-format/data-pages/encodings/
- SQLite format (big-endian integers of 1, 2, 3, 4, 6 and 8 bytes): https://www.sqlite.org/fileformat.html
- `numpy.savetxt`, `fmt='%.18e'`: https://numpy.org/doc/stable/reference/generated/numpy.savetxt.html
- Checked locally, with no URL: `pickle.dumps(123456789, protocol=4)` uses `BININT`; `np.loadtxt`
  returns float64.
- From the checkout `8e445e2a`: `docs/validation/v0.5.19/lock/draft/scan-draft.json`,
  `lock/protocol-draft.md` §§4, 5 and 10, `codex-lock/README.md` and `answer-r20.md`,
  `docs/plans/v0.5.17-pool-rule.md`, `v0.5.19-charter.md`, `v0.5.19-pool-rule-amendment-1.md`,
  `v0.5.19-freeze-review/answer.md`, `tools/runner19.py` (`exposure_exclusions`),
  `lock/tools/gap_superset.py` (`rpc_tics`), `ROADMAP.md`.
