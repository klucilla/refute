# Codex review, v0.5.19 block DN, lock round 20 (budget round 25 of 30) (#218, #224)

Same conversation, same rules: read only, sandbox read-only, no network, no file changes, no
Python that fetches data, never open a key or credential file. The working folder is a clean
checkout at commit `9387ab5f67fa8d993fc997f36c06a162bf0156ce`. Review `git diff 08b356c7 9387ab5f`
(three commits: `cd342635` tools, `02e341f2` one more tools fix, `9387ab5f` the regenerated
draft). **This is the last round the maintainer allowed in this block (PREPLOCK-V0519 item 3):
its findings will not be applied in this block.** If anything still blocks the lock, say so; the
agent then stops and reports that the commit is not lock-ready.

What changed for each blocking finding of your round 19 (`codex-lock/answer-r19.md`):

1. **Resumed shards** (`scan_shards.py`): each shard records `shard_listing`/`digest` (names,
   sizes, mtimes) before and after its scan and fails if they differ; `merge` re-plans the root
   (`check_plan`) and re-takes every shard's listing, and stops on any difference.
2. **Format readers** (`gap_superset.py`): CSV through one `csv.reader` over the stream after a
   token pass; BOM and UTF-16 before the name; malformed JSON/JSONL members get every integer
   (`all_integers`); PDF hex strings, Flate, ASCII85 (alone or chained with Flate), any other
   filter residual; integers up to 100 digits and JSON digit escapes; population `.rpc` cases read
   (magic, metadata, arrays sized to close the file; an `.rpc` without the magic is read as text);
   `.pyc`, git index and pack `.idx`/`.rev` read for tokens; PNG text chunks.
3. **Git presence** (`gap_superset.py`, `zenodo_superset.py`): no ZIP residual is dropped because
   its blob is in history; object stores deduplicated by `git rev-parse --git-common-dir` only, this
   repository's included, each read once.
4. **Secrets**: `secret()` is applied before any open in `scan_shard`, `one_file` (path and
   resolved path), archive members, `git_repo_tics` (a secret-named path's blob is never
   requested) and the Zenodo loop (a secret-named key is never downloaded). The draft's secret
   report (names and sizes only): 53 files; one, a 5-byte `DIR.txt` under
   `.cache/vm/gnupg/crls.d/`, was read as text by the scan of `08b356c7`.
5. **Bounds**: `disk-images`, `third-party-software`, `images-and-fonts`, `installed-package-files`
   and `v0512-demo-random` are `structured`: attached only by the reader that verified them, as
   `{member, bound, evidence}`, never from a name (`bound_of` skips them). Package files need the
   RECORD hash of a distribution whose (name, version) is pinned in a tracked, unmodified
   `uv.lock` beside the venv (blob equal to `HEAD:./uv.lock`); a verified file binds every residual
   of its own bytes, except a secret-named member. `synthetic-population` and `git-metadata` are
   gone. Path bounds left: `v052-plasmode-shards`, `v0.3-ml-reproductions`, `secrets-not-opened`.
6. **EB catalogue** (`build_lock.py`): exactly the link recorded in `eb-page-2026-12-04.json`, on
   `archive.stsci.edu`, no redirect (`final_url` checked); `column_tics` needs one header, one TIC
   column, constant row width and at least one row.
7. **Lock parent** (`build_lock.py`): state folder `.cache/v0519-lockbuild*` with its own
   `build.json`; all inputs staged and checked by the runner's own functions on the staged bytes;
   `git fetch origin main` and the preflight repeated before `install`; `verify --lock-commit`.

Draft (`lock/draft/scan-draft.json`, `protocol-draft.md` §5): Drive 92,667 files, 465 gaps;
`.cache` 158,519 files, 190 gaps; residual under no bound 0 in Drive, `.cache` and Zenodo;
inventory at `02e341f2` 638,643 TICs, 661 gaps, 661 dispositions, none missing; 875,432 TICs
excluded in all. Tests: `tests/test_v0519_lock_build.py`, 43 passed (JUnit), synthetic only.
`runner19.py`, `harness19.py`, its pinned files and `src/` unchanged; `amendment_package.py check`
and `review_apply.py check` pass.

Left for the maintainer at the lock approval (protocol-draft §10 item 3): E10 (the size of
`exposed.json` and the dispositions against the 5 MB rule), the path bounds, the secrets, and the
label (§5a short form or your round 19 wording).

## Questions

- **Q1.** Are your seven round 19 blocking findings resolved, with no path left where a TIC the
  rules would read escapes both the inventory and the dispositions, or where `build_lock` writes a
  lock input the runner would reject or accept wrongly? `Q1: YES` or `Q1: NO`.
- **Q2.** Did the fixes introduce a new defect of class (a) or (b)?
- **Q3.** Apart from the maintainer's decisions listed above, does anything still block the lock
  approval (charter §6.4)?

For each finding: harm class (a) a TIC escapes, (b) a lock input wrong or unverifiable, (c) fails
closed, (d) wording; and whether it blocks.

## Answer format

Start with three lines:

```
VERDICT: APPROVABLE | NOT_APPROVABLE
INPUTS: SOUND | DEFECT
BUILD: READY | NOT_READY
```

Then `Q1:` to `Q3:` with reasons, numbered blocking findings (class, file, lines, exact change),
then non-blocking findings. Put no Python code block in the answer; quote code inline.
