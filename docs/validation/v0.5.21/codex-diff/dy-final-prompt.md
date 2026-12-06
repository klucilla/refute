# Codex: final review of block DY (v0.5.21), outside the round budget

Same conversation, a new working directory: a fresh clone of `main` at
`64cee073c881099ea458c89581a8ede56a80c5d7`. Review only; do not write files. Answer in English.

## The block's commits (all pushed)

1. `01948a81a4d6eafeac6bf04f6b28bfac5a0e00fb`: DY step 1 records (DIRECTION-2026-12-06,
   STOPA-V0521, the strategic consult, your final review of block DX).
2. `3eb997a3c047841bb1271a897fe63237edae173f`: the src/ and tests/ commit of the demo's visual
   side (STOPA-V0521, item 3).
3. `64cee073c881099ea458c89581a8ede56a80c5d7`: run 2 (run-log seq 2, its peak disk, the sampler as
   text) and your round 5 stored.

## What to check

1. **Your round-5 blocking finding** (`docs/validation/v0.5.21/codex-diff/dy-r5-answer.md`): is
   it fixed in `3eb997a3` without changing any rule, threshold, class, value, test of the plan or
   `expected.json`? Run 2 was on the round-5 patch (SHA-256 6934312a…, recorded in seq 2); the
   committed diff differs from it only by the round-5 fix and the presentation it touches. Say
   whether anything in that difference could change a class or a value in `run.json` (it should
   be presentation only: `pages.py`, `text.py`, `tests/test_demo_pages.py`).
2. STOPA-V0521, item 1 (a to e) against the committed pages code and tests: technical details in
   one closed block, the short label line on every scene and section; scene 4's shields with plain
   names and the six static states without script; the seal in Portuguese with the map in one
   place and a test; the robot and the open, empty vault; the period in the seal's sentence and the
   keyboard focus.
3. The labels and vocabulary in the pages (synthetic, `exploratory`, `method_status:
   not_validated`, not a verdict on any real star, `fast_plan_dict()` not a v0.5-line battery; no
   forbidden word; zero coverage stays INCONCLUSIVE and never "held").
4. The records of `64cee073`: run-log seq 2 consistent with seq 1 (same command, tool hash, classes,
   run.json and report.md hashes), the peak-disk record and the commit message's claims.
5. Anything in the three commits that a rule of CLAUDE.md or the charter
   (`docs/plans/v0.5.21-charter.md`) forbids.

## Answer format

First line: `VERDICT: APPROVABLE` or `VERDICT: FIX_REQUIRED`. Then blocking findings (file:line,
what is wrong, the fix), then non-blocking ones. Keep it short.
