Round 8 of 10 (block CY, the same thread). Read only. The checkout is moved to
`373b0b12f2bb9591a7978a5063dad9f681f33944`. New since your round 7 (`41f1c97e`, applied at
`a5d979e4`): run-log seq 5 and `docs/validation/v0.5.18/nrr5/` (`gap-1.md`, `run-0005-manifest.json`).

Result known: the single attempt `nrr5-1` ended with exit 1. `nrr5.py`'s `write()` opened
`docs/validation/v0.5.18/nrr5/nrr5-result.json` in mode `x` without creating the folder; the
traceback ends at `run()`, line 448. The run folder `.cache/v0518/runs/0005/` keeps every star's
`.a.json`, `.b.json` and `.b.started`. No one has read the values in those records. Do not read
them either: their bytes are listed in the manifest. The gap record proposes a recount to the
maintainer and does not run it.

Questions, from the code and records only:
1. Is `gap-1.md` exact? In particular, does reaching line 448 prove that Stage A returned no gap
   and that `_collect` returned for every star of Stage B?
2. Would the proposed recount reproduce exactly the `report` that `run()` would have written?
   The recount is `summarize()` and `star_bootstrap()` unchanged. Its inputs are each star's index
   and class from manifest R, the `.a.json` rows as Stage A's rows, and the `.b.json` rows and gaps
   as Stage B's, with every file checked against the manifest first. Check the fields `summarize`
   reads, the case where a worker failed after writing its `.b.json`, and whether rows in memory
   could differ from the rows written.
3. Is that recount verification (a read-only recount) or a rerun under Process diet 2, item 4? Is
   the maintainer's approval needed before it runs?

Answer: `GAP_RECORD_OK` or `FIX_REQUIRED` for item 1, `RECOUNT_FAITHFUL` or `NOT_FAITHFUL` for
item 2, and `VERIFICATION` or `RERUN` for item 3. Give each with its reason and any exact text to
replace. This round changes no rule, threshold or case list.
