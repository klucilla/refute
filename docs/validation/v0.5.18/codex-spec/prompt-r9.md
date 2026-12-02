Round 9 of 10 (block CZ, the same thread). Read only. The checkout is moved to
`f72ca5bc13095e8712d9fd549174feb5a72b5885`. New since your round 8 (`373b0b12`, applied at
`b71ad7a9`): `docs/validation/v0.5.18/tools/nrr5_recount.py`, the `recount-1` entry in
`tools/runlog18.py`'s `CHAIN`, `tests/test_v0518_recount.py` and a decision note in `nrr5/gap-1.md`.

The maintainer's decision D1 (given in chat, recorded verbatim on #218, comment 7359425936):
"The NR-R5 recount is approved as verification (Process diet 2, item 4: a read-only recount), not
a rerun: a new tool reads the stored per-star records of .cache/v0518/runs/0005/ (after checking
each against the committed SHA-256 manifest) and aggregates them with nrr5.py's summarize() and the
original seeds, without calling the oracle or F1. It reports the completeness of every star's
records and any star whose inclusion in Stage B cannot be established; such a star is listed, not
silently counted. The result is labelled "artifact recount (verification)"; gap 1 stays recorded."

The recount has not run, and no one has read the per-star records' values. Do not read them.
Review the tool and its protocol only, before it runs:
1. Does it implement D1 exactly? Check the hash check before any parse; that no oracle or F1 can
   run; `summarize()` and the seeds, guarded by seq 5's receipt; per-star completeness; and the
   rule for Stage B inclusion "established by the records", with not-established stars listed and
   entering `summarize()` as missing rows.
2. Is the inclusion rule right? A star's Stage B inclusion counts as established when its three
   files check, its Stage A rows are exactly the manifest's slots × arms, and its Stage B rows are
   a duplicate-free subset with each missing row named by a Stage B gap. Is any case counted
   silently, or excluded wrongly?
3. Launcher: `recount-1` with no prerequisite (nrr5-1 ended with exit 1). It reads manifest R,
   `s3-result-r.json` and the run manifest as committed blobs, and pins `nrr5.py`, `seeds18.py`
   and the recount tool. The recount reads the working run log, because the launcher has just
   appended its `before` line. Is anything missing, or able to refuse after that `before` line?
4. Tests: do they cover the paths that matter?

Answer: `APPROVE_RUN` or `FIX_REQUIRED`, with the exact texts to replace. Per Process diet, a fix
goes back to you only if it changes a rule, a threshold or a case list.
