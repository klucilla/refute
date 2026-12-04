# Codex review, v0.5.19 block DN, lock round 19 (budget round 24 of 30) (#218, #224)

Same rules as before: read only, sandbox read-only, no network, no file changes, no Python that
fetches data. The working folder is a clean checkout at commit
`08b356c7034791b5afef621c7787653cf7e98a36`. Review `git diff 740fb15d 08b356c7` (one commit).
The maintainer's PREPLOCK-V0519 comment (stored in
`docs/validation/v0.5.19/lock/sources/preplock-v0519.json`) asked for the lock inputs before the
lock approval: (a) a content scan of the Drive archive and `.cache` with `exposed_tics.py`, (b) a
disposition (schema `refute-v0519-gap-disposition-1`) for every gap still open, (c) the literal
limits label of pool rule amendment 1 §4, (d) a lock-build script that, after the approval, fetches
the TOI table and TESS-EBs, regenerates the inventory on the lock commit's parent, refuses a gap
without disposition, writes and hashes each input and stops on any difference. `runner19.py`,
`harness19.py`, its pinned files, `src/` and the adopted amendments are unchanged;
`amendment_package.py check` and `review_apply.py check` pass.

What was done:

- **Scan** (`lock/tools/scan_shards.py`): `exposed_tics.scan_extra` split into resumable shards
  (tested equal to the serial scan). Drive: 92,667 files, 64,115 TICs, 465 gaps. `.cache` (the
  block's own folder `.cache/v0519dn` excluded, never walked): 158,503 files, 601,519 TICs, 189
  gaps. The security folder is refused by the plan.
- **Unread content** (`lock/tools/gap_superset.py`): every file the scan does not read, read by
  format and by first bytes (containers recursively, FITS headers and TIC-named table columns,
  NumPy with `allow_pickle=False`, a restricted unpickler, Parquet, PDF digits including Flate
  streams and hex strings, UTF-16, cProfile output, git directories, bundles, packs and loose
  objects blob by blob; a thin bundle's pack is indexed with `--fix-thin` against this
  repository's objects and every object that pack lists is read). Bytes no rule reads are
  residual and must fall under a declared bound (`BOUNDS`, each with reason and evidence); the
  bound `installed-package-files` applies only when the file's SHA-256 equals the one its
  distribution's RECORD lists (`package_record`). Secrets are never opened (block DN rule).
  Drive: 0 residual files under no bound; `.cache`: 0; Zenodo (`zenodo_superset.py`, 8 versions,
  32 files): 0.
- **Draft** (`lock/draft/scan-draft.json`, counts and digests only, no TIC; `draft_inputs.py`):
  the inventory at `740fb15d` has 660 gaps; all 660 have a disposition (556 `superset` by
  `all_integers` on JSON/JSONL that does not parse, 2 root content `bounded`, Zenodo `bounded`,
  the excluded folder `bounded`). Inventory 638,215 TICs; dispositions add 184,510; 822,725 in
  all. Section 5 of the draft lists the bounds with their counts; section 5a has the label.
- **Label** (section 5a): `pool rule amendment 1 §4, limits 1-6: monotonic visibility assumed;
  public = the API's view; dated only to the count bracket`.
- **Lock build** (`lock/tools/build_lock.py`): preflight (HEAD = approved = origin/main, clean
  tree, no lock input yet); scan and inventory on HEAD before any fetch; dispositions; the DRN and
  target-lists indexes, the TOI table and TESS-EBs fetched twice each, byte-identical, HTTP 200,
  Content-Length when declared, pages closed by `</html>`; every TIC through
  `harness19.canonical_tic`; each file written, read back, hashed, and checked by the runner's own
  functions (`drn_sectors`, `exposure_exclusions`, the lists as `step_frame` reads them). Tests in
  `tests/test_v0519_lock_build.py` are synthetic (29 passed, JUnit), including a round trip through
  `runner19`.

## Design edges, for an explicit ruling

- **E10 (size).** The lock commit would carry `lock/exclusions/exposed.json` of about 21.9 MB
  (`sources` 13.3 MB, `tics` 7.6 MB) and 660 disposition records of 14.0 MB in all (the Drive
  root's alone 7.9 MB, 623,318 TICs). `runner19` reads both from the lock commit, so they cannot
  leave git without a runner change (not allowed in this block). CLAUDE.md says raw outputs above
  5 MB never enter git. Is this a blocker, or a maintainer decision to record at the approval
  (for example an explicit exception for lock inputs)?
- **E11 (bounds).** The path- and format-based bounds (`third-party-software`,
  `images-and-fonts`, `disk-images`, `synthetic-population`, `v0.3-ml-reproductions` (296,698
  residual members, mostly the VM's paper clones), `v052-plasmode-shards`, `v0512-demo-random`,
  `git-metadata`) and the RECORD-checked `installed-package-files`: adequate as written, or which
  need more evidence before the lock?
- **E12 (secrets).** 74 key or credential files are never opened, by the maintainer's block DN
  rule; their bound rests on name and folder only.
- **E13 (EB link).** The HLSP page names `..._lcf_...` in its text but its one matching link is
  `..._lcf-ffi_...`; the build takes the one link `EB_HREF` matches and records its URL.
- **E14 (draft vs lock).** The draft ran on `740fb15d` with `.cache/v0519dn` excluded; the lock
  build excludes its own state folder instead, so at the lock `.cache/v0519dn` (this block's
  scratch, holding the draft's TIC lists) is scanned as exposure: over-inclusion only.

## Questions

- **Q1.** Do `gap_superset.py`, `zenodo_superset.py`, `scan_shards.py`, `draft_inputs.py` and
  `build_lock.py` do what the draft says, with no path where a TIC the rules would read escapes
  both the inventory and the dispositions, and no path where `build_lock` writes a lock input the
  runner would reject or accept wrongly? `Q1: YES` or `Q1: NO`.
- **Q2.** Rule on E10 to E14: `ACCEPTABLE`, `MAINTAINER_DECISION` or `NOT_ACCEPTABLE` each, with
  the exact change if not acceptable.
- **Q3.** Is the label in section 5a a faithful short form of the six limits of pool rule
  amendment 1 §4?
- **Q4.** Does anything else still block the lock approval (charter §6.4)?

For each finding state its harm class: (a) a TIC escapes the exclusions, (b) a lock input is
wrong or unverifiable, (c) it only stops the build (fails closed), (d) wording; and whether it
blocks the lock or is hardening.

## Answer format

Start with three lines:

```
VERDICT: APPROVABLE | NOT_APPROVABLE
INPUTS: SOUND | DEFECT
BUILD: READY | NOT_READY
```

Then `Q1:` to `Q4:` with reasons; an exhaustive list of numbered blocking findings with harm
class, file and lines and the exact old and new text; then non-blocking findings with exact text.
Put no Python code block in the answer (the stored answer must pass `ruff format --check`); quote
code inline.
