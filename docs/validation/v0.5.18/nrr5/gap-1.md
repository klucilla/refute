# v0.5.18 NR-R5: gap 1 (the attempt `nrr5-1` wrote no result)

Labels: `exploratory`, `method_status: not_validated`. Block CY, step 5 (AMEND-V0518-1, item 2;
the D1 record, sections 5 and 9). Recorded 2026-12-02, before anyone read the run's per-star
records.

## What happened
- **The attempt.** `nrr5-1`, run-log seq 5, launched at `a5d979e4` outside business hours with 20
  workers, once, under the launcher's job-object meter. Exit code 1; wall 121.7 s; job CPU
  1,945.5 s; 25 processes; 37,156,876 bytes written; no output (`outputs: {}`); not stopped by the
  meter, no overrun.
- **The cause** (`.cache/v0518/runs/0005/stderr.txt`, 1,018 bytes, SHA-256
  070a3764dcca7a3b18c65f22647822c03ba5c5b639c7593696e59969118cef50). `tools/nrr5.py`, `run()`,
  line 448, called `write()`. `write()` opens `docs/validation/v0.5.18/nrr5/nrr5-result.json` in
  mode `x` without creating its parent folder, which did not exist. The traceback ends in
  `FileNotFoundError` on that path. The tool's tests never wrote to a missing folder, and the D1
  record's section 5 did not require the folder to exist before the launch.
- **What the line number shows** (Codex round 8, item 1). Stage A had no recorded gap. Stage B
  collection returned one entry per star, which may include worker-failure entries. The manifest
  lists all 40 `.a.json`, 40 `.b.json` and 40 `.b.started` files.
- **What was lost.** These were in memory only and were never written:
  - the report: per class and arm, planned, rejected and lost, with star-bootstrap intervals;
  - the Stage B gap list as `run()` assembled it;
  - Stage A's `oe_box_differences_reported` and `batch_records_found`;
  - the CPU summaries.
- **What remains.** Each star's `.b.json` holds its correction 5 rows and its own Stage B gaps.
  Each star's `.a.json` holds its Stage A rows.
- **What it costs.** No case was scored twice with correction 5. Nothing was downloaded. The phase's CPU, from the
  run log, is now 2,352.2 s (0.65 CPU-h of 150).

## Records kept
- **The run folder** `.cache/v0518/runs/0005/` is kept unchanged and is not read for values.
- **Its manifest**, [`run-0005-manifest.json`](run-0005-manifest.json), lists the SHA-256 and size
  of each of its 122 files (1,946,829 bytes in all). A script wrote it, reading bytes only.
- **`tools/nrr5.py`** is unchanged; its SHA-256 is in the launch receipt (run-log seq 5, `before`).

## Status
NR-R5 has no result. The launcher refuses a second `nrr5-1`, since the attempt is in the log. NR-R5
runs once (AMEND-V0518-1, item 2), so no rerun is made. The work stops here (the D1 record,
section 9: "any NR-R5 gap").

A recount of the report from the kept per-star records would re-score no case. The D1 record did
not register it, though, and its output would inform the maintainer's decision on §4. So it is
proposed to the maintainer as a procedure, fixed before any value is read; it is not run.
- **The proposed procedure.** `summarize()` and `star_bootstrap()` of `tools/nrr5.py`, unchanged,
  with their seeds `v0518-nrr5/bootstrap/<class>/<arm>`.
- **Its inputs.** Stage A: per manifest star, its index and class from manifest R and the rows of
  its `.a.json`. Stage B: the rows of its `.b.json`.
- **What it is** (Codex round 8, item 2). Verify the file hashes and parse the records. Report the
  aggregate and gaps recoverable from those files as an artifact recount. The original Stage B
  inclusion set and controller-side gaps cannot be recovered from file presence alone.
- **What it cannot rebuild.** Stage A's OE-box differences and batch-record count were never
  written; they would be reported as unavailable.
- **Its class** (Codex round 8, item 3). Verification, not a rerun: it aggregates saved case values
  without rescoring them. The maintainer's approval is still needed to proceed past the recorded
  NR-R5 gap stop.

## Decision (2026-12-02, block CZ)
The maintainer's decision D1, given in chat and recorded on #218 (comment 7359425936), approves the
recount as verification (Process diet 2, item 4), not a rerun. Its tool is `tools/nrr5_recount.py`,
launched once as `recount-1` by `tools/runlog18.py`. Its result is labelled "artifact recount
(verification)" and goes to `nrr5-recount.json`. This gap stays recorded.

## Archive (2026-12-02, block DA)
The run folder `.cache/v0518/runs/0005/` was archived to the Drive
(`K:\Meu Drive\Pessoal\Projetos\refute\v0518-cache-2026-12-02\block-da\v0518\runs\0005\`), its
122 files checked against [`run-0005-manifest.json`](run-0005-manifest.json) and against the
block's Drive manifest `MANIFEST-v0518.json`, and then deleted from the project folder (the
report, "Caps").
