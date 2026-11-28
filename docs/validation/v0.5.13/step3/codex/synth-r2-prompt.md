# Codex review, round 2: manifest S of step 3 (#224)

This is the same conversation, with the same limits.

**What changed, at `HEAD`:**
- **Finding 1, prior identity.**
  - `prior_values()` now follows nested keys, including `seeds.null` and `seeds.sensitivity`.
  - `explore_job()` and `explore_jobs()` rebuild the realized inputs of the three v0.5.12 explorations from their archived recipes (`explore_candidate.py`, `explore_candidate2.py` and `explore_candidate3.py`, including candidate 3's red cells), with no score.
  - The freeze compares every S case with them, and refuses with no manifest on a collision, a duplicate, an overlap or an exploration that yielded no cases.
  - The three exploration files are added to `code_sha256` and to the units' identities.
- **Finding 2, seed provenance:** no change. The approved plan, section 2 ("The seeds. Disjoint ranges, frozen in the manifest before any F1 call: per cell and per arm (null, white control, red control); disjoint from M1 …"), and section 8, item 1 ("the seed ranges are disjoint by cell and by arm role"), set fixed disjoint ranges for Part S.
  - Section 8, item 4's base seed (the approval commit) belongs to the real panel's slots (section 3: "the per-slot seed derived from the base seed").
  - The maintainer approved that plan (AM). If you still read a conflict, name the exact sentence; it then goes to the maintainer as a question, not as a change.
- **Finding 3:** a control pair's background is drawn once (`background()`), and both arms are built from it (`arm()`). The arithmetic is unchanged, so the hashes must be equal; the re-freeze checks that.
- **Finding 4:** `s3_gate.check` requires the comment to postdate the passed receipt's `utc`.
- **Finding 5, the batches.** Each batch:
  - rebuilds and checks all its inputs before its first F1 call;
  - appends each scored row to `<batch>.partial.jsonl`;
  - checks, in each worker, that the manifest's bytes still have the gated SHA-256.

  The part dispatches no further wave after a refusal and takes one snapshot of the worker limit.
- **Finding 6, the decision:**
  - it requires the ten expected cell IDs, the three roles and exactly 3,000, 300 and 300 checked rows per cell, from one snapshot of the manifest's bytes;
  - it cites M2's white-only regression (`m2-summary.json` and its SHA-256, recorded in the manifest).
- **Finding 7, the re-freeze:**
  - the first freeze is pinned as `step3/codex/synth-r1-manifest.json`;
  - `freeze --expect <pinned>` (unit `s3-synth-freeze-r2`) refuses, with no manifest, unless every cell's depths and ordered input hashes, by arm, are equal;
  - the re-freeze runs after your rounds.

## Questions
1. Are findings 1 and 3 to 7 resolved? Is finding 2 answered by the approved plan's text?
2. Is any new deviation introduced?
3. Anything that still blocks the order-proof push of manifest S, once the re-freeze has passed?

## Answer
One verdict (`SURVIVED`, `WEAKENED` or `REFUTED`), then numbered findings with file and line, and the exact fix. Say for each whether it blocks. Short.
