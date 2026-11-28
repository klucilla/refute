# Codex review, one round: the plan of step 3 (#224), block AL2

This is a fresh conversation. You are a read-only reviewer: do not edit any file, and do not run
anything that writes or uses the network. Do not open `K:\Meu Drive\Pessoal\Segurança`.

## Read
- **The plan:** `C:\Projetos\refute\docs\validation\v0.5.13\step3\plan-proposed.md`.
- **The charter:** `C:\Projetos\refute\docs\plans\v0.5.13-charter.md`:
  - step 3, "Step 3. #224", all of it;
  - section 6 (data and exposure);
  - section 8 (the meter, the MAST reads, the order proof, the retry classes);
  - section 9 (stops, checkpoints);
  - the cost table near line 517.
- **The amendments:** `docs\plans\v0.5.13-charter-amendment-3-extension.md` and
  `-amendment-4-checkpoints.md`.
- **The cost basis:**
  - `docs\validation\v0.5.12\log.jsonl` (the units `m1`, `m2-inputs`, `m2`, `m2-control`);
  - `docs\validation\v0.5.12\step4\m2-summary.json` and `control-summary.json`;
  - `docs\validation\v0.5.12\step1\m1_common.py`;
  - `docs\validation\v0.5.12\step4\explore_candidate3.py`;
  - `src\refute\packs\tess\detrend.py` and `params.py` (`DetrendParams`).
- **The cap:** `docs\validation\v0.5.13\caps-ledger.json` (`charged`).

## The maintainer's requirements (AL2)
- Follow the charter and its amendments for step 3, and the calendar to the checkpoint of
  2026-12-11.
- Before any execution, project step 3's CPU cost from a small resumable measurement or from
  similar prior runs.
- Compare the projection with what is left of the cap, after the reserves for the reason map
  (1 CPU-h) and for the seal and final review (1.5 CPU-h).
- If it does not fit, do not reduce the scope: stop with the options.
- The machine use: in business hours at most 10 workers and 2 downloads; outside them, 20 and 6;
  BelowNormal; resumable batches of at most 30 minutes; processors 0 to 7 free.

## Questions
1. Does the plan follow the charter's step 3 wording exactly, for both the synthetic families and
   the real panel? Name any deviation, omission or invented rule.
2. Is the CPU projection sound?
   - its basis (M2 is about 42 ms per case);
   - the unmeasured detrending range;
   - the routine-unit overhead;
   - the arithmetic against the cap and the reserves.

   Is anything big missing?
3. Is the order of work and stops right: the cost probe, the manifests, the order proofs, the MAST
   reads only after the pushed screening manifest, the seeds from the approval commit?
4. Are the pools (DEV-H and DEV-T) defined well enough to be derived and frozen, and is the exposure
   reconciliation sufficient?
5. Anything that blocks approval.

## Answer
One verdict (`SURVIVED`, `WEAKENED` or `REFUTED`), then numbered findings with file and line, the
evidence, and the exact fix. Say for each whether it blocks. Short.
