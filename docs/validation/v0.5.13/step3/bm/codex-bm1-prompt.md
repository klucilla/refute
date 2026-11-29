# Codex, block BM1: one round on the diagnostic's plan, before it runs (read only)

You are a read-only reviewer of the repository at C:\Projetos\refute (branch main). Do not edit,
run, download or write anything. The files to review are in the working tree, not yet committed:
- `docs/validation/v0.5.13/step3/bm/plan.md`, the plan;
- `docs/validation/v0.5.13/tools/bm_diag.py`, the tool;
- `docs/validation/v0.5.13/units/bm-diag.json`, its meter unit;
- `tests/test_v0513_bm_diag.py`, the tests on synthetic data (14 of 14 pass in JUnit).

## The rule this must satisfy (CLAUDE.md, Process diet 2, item 4)

A rerun is any execution that gives a case a new value of an output it already has on record (a
test status, a class, a score, a door or a criterion), on all or part of a recorded run's cases,
whatever the code, seed, threshold, input or entry mode. It needs a prior approval.

A new diagnostic may reuse exposed data without that approval only if:
- (i) it yields a quantity no recorded run yielded for those cases;
- (ii) its question, quantities and cases are logged before it runs;
- (iii) its result replaces or re-scores no recorded result, and is reported beside it as
  exploratory and post hoc.

In doubt, it is a rerun.

The maintainer's block also requires:
- only already exposed data: the 40 panel stars and the screening and panel records;
- no new star read and no MAST download (the measurement `v0513-s3-screen-2`'s cache; a missing
  file stops the work);
- at most 3,000 CPU-s;
- no change to `src/` or to any file bound by the chain.

## The recorded outputs

- **The panel's batch records** (`.cache/v0513/s3-panel/fc0affe14f512f22/star-*.json`): per
  slot and arm, `state` (pass, fail, not_assessed), `reason`, `oe_box`,
  `upper_clip_would_remove` and `input_sha256`.
- **The decision** `step3/s3-result-r.json`: counts, Wilson intervals, cluster intervals and
  `panel_passes`.
- **Manifest R:** per slot `evaluable`, `reference` and `arms`.
- **The selection log -2:** classes and A values.

## Questions (answer each with yes, no or cannot tell, and the file and line)

1. Does `bm_diag.py` avoid calling F1 (`f1_box`), and avoid computing any OE_box, pass or fail
   state, activity class, evaluability, or any count the decision records? Note any quantity
   that is in effect a recorded output under another name. In particular, is `z_white_det` or
   `z_ref_det` effectively OE_box?
2. Does it read the recorded states and OE_box values only as labels or as a distribution,
   bound to the panel run's journaled stdout?
3. Does it read only exposed data (the cache, manifest R, the records, `pools-r3.json`, manifest
   -3 and the log -2), with no network access and no download? Does a missing or different file
   fail closed?
4. Does it match the plan: the quantities, the groupings frozen at 0.5 day, the outputs?
5. Is it free of changes to any chain-bound file (`s3_panel.py`, `s3_screen.py`, the units of
   the chain, `src/`)? Does the unit declare no retry route that would allow a silent second
   run?
6. Any bug that would make a quantity wrong? For example: the parity convention against
   `s3_panel.inject`, the detrend call, the epoch-centre distances, the flare count, the chi-square
   definitions, or the binomial viability.

End with one line: `VERDICT: SURVIVED`, `WEAKENED` or `REFUTED`. List any blocking finding
first, separating "this would be a rerun" findings from tool bugs.
