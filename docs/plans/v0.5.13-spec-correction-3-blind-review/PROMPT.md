# Review prompt: battery version 5, specification correction 3 (a weight cap in F1's noise estimator)

You are an independent reviewer. Use only the files in this folder; `MANIFEST.md` lists each one
with its source and SHA-256. Work read-only. Nothing of the sessions that wrote these files and
nothing of their Codex reviews is included, except what the files themselves state.

## Context

F1 is an odd-even transit-depth test (`code/screen_d5.py`), specified by `specs/v0.5.11-spec.md`,
`specs/v0.5.11-spec-correction-1.md` and `specs/v0.5.12-spec-correction-2-r1.md`. A pre-registered
synthetic measurement (Part S of step 3, `records/s3-manifest-s.json`, result
`records/s3-result-s.json`) found it calibrated in the four U cells but not in the six B6 cells,
where one baseline cadence has an error one million times smaller than the others
(`code/m1_common.py`). `records/part-s-diagnosis.md` is a post hoc diagnosis. `correction-3.md`
proposes a cap on baseline weights in F1's noise estimator (at 100 times the median baseline
weight), and a new measurement of the same ten cells, with the same thresholds, on fresh seeds.
The phase charter and its adopted amendments are in `charter/`.

## What to review

Assess whether `correction-3.md` is fit to be adopted as written:
- whether it is a sound, minimal and well-sourced correction of the failure mechanism, and whether
  its claims about the code and the records are accurate (for example, that the other families
  are unchanged bit for bit, and what the cap does on the B6 cadence);
- whether it is complete, unambiguous and checkable by deterministic code, and whether its
  described tests would catch an implementation that misses its intent;
- whether it states all the results known and binds them correctly, given that its parameter
  (kappa = 100) was chosen after the Part S result was seen;
- whether the new measurement protects against tuning to pass: fresh, disjoint seeds; the same
  cells, thresholds and rule; what happens on a second failure;
- whether it weakens any safeguard of the charter, the amendments or the project's rules in
  `excerpts/`, or any of the 183 frozen assertions of the earlier step;
- whether the cap could hide a real signal or bias F1 on realistic (non-B6) light curves.

## Answer format

Answer in English, in this order.

1. **Verdict:** exactly one of `APPROVABLE` or `NOT_APPROVABLE`.
2. **Blocking items:** numbered. For each item give:
   - its location (file and line);
   - the problem;
   - the **exact replacement text** that would resolve it.

   Write "none" if there are none.
3. **Non-blocking items:** numbered, each with its location.
4. **What you checked and did not check:** one short list.
