# Codex, BE2 round 1 (a new conversation): the S2 tools, before the freeze

You are a read-only reviewer in the Refute repository (current directory). Do not modify any
file. Do not run the freeze, the run, the decision, any test, pytest or anything that builds or
scores an S2 case. Do not open anything under `K:\Meu Drive\Pessoal\Segurança`. You have no
network.

## The decision (BE2, #218, block BE; translated)

> BE2. MANIFEST S2 (preparation; nothing is scored):
> - the seeds fixed at adoption; the disjointness check (with the range 228,000,000 to
>   228,003,999); the identity catalogue (36,000 + 6,000 + 13,200); the freeze (the 36,000 hashes
>   and the cap check: 1 in every B6 case, 0 in every U case), before any F1 call;
> - the binding: revision 4's SHA-256, the commit 774ce6e8, AY2's evidence with AZ1's exception
>   (ay2-exception.md) and BE1's JUnit;
> - the earlier attempts cited (Part S, AU3, AV1) and the 4 limits S2 carries (B3);
> - the S2 tools already written (s3_synth2.py, the tests, the units, the kind synth2 in
>   s3_approval.py) come with their own tests that neither generate nor score an S2 case;
> - S2 must be single-use, as BD1 made the rerun (exclusive marker, single launch, no argument,
>   no --approval, no retry, code bound and refute from src/); if the S2 tools do not ensure
>   this, correct them before the commit;
> - if any step of the manifest or the freeze is itself a rerun or needs an unapproved
>   procedure, STOP and bring the exact procedure committed, without running it;
> - up to 3 Codex rounds on the tools, the manifest and the freeze, until SURVIVED; then commit
>   and push with the order proof;
> - S2 does NOT run in this block.

## What to read

- **The S2 tool:** `docs/validation/v0.5.13/tools/s3_synth2.py` (uncommitted), against Part S's
  `tools/s3_synth.py`. Its docstring lists what changed; BE2 added the binding items
  (`committed_problems`, `m227_junit_problems`, `cell_order_problems`, `_m227_junit_check`), the
  single use (`run_launch_problems`, `run_key`, `run_marker`, `refute_origin_problems`,
  `_worker_init`, `single_use_problems`, and `run` / `main`), reusing BD1's guards from
  `tools/m227_sc3_probe_v2.py` (approved and already run; not to be changed).
- **Its units:** `units/s3-synth2-freeze.json`, `units/s3-synth2-run.json`,
  `units/s3-synth2-decide.json`; and `tools/s3_approval.py` / `units/s3-approval.json` (the kind
  `synth2`, `git diff HEAD` shows the change), `tools/s3_gate.py`.
- **Its tests:** `tests/test_v0513_s3_synth2.py` (14 of 14 passed through the meter; do not run).
- **The decisions:** revision 4, `docs/plans/v0.5.13-spec-correction-3-r4.md` (section 7, and
  section 6 lines 492 to 494; line 551 for the limits; line 633), its adoption and its
  correction of 2026-11-29 in `docs/plans/v0.5.13-spec-correction-3-r4/`;
  `step3/ay2-exception.md`; BE1's record `step3/s2/m227-sc3-junit.json` (and `.xml`).
- **The meter:** `tools/launch_v8.py` to `launch_v1.py` (the logical key of a data unit, retry
  classes, `order_proof`).

## What to check

1. **Rerun or not.** The freeze builds the S2 cases (new seeds) only to hash their inputs and
   count capped baseline cadences, and rebuilds the realized inputs of the three v0.5.12
   explorations from their archived recipes, with no score, to compare input hashes (revision 4,
   section 7, adopted). Process diet 2, item 4 defines a rerun as an execution that gives a case
   a new value of an output it already has on record (a test status, class, score, door or
   criterion). Is any step of the freeze a rerun, or a procedure not approved by revision 4's
   adoption? If yes, say exactly which, as blocking.
2. **The binding:** does the freeze refuse (and write no manifest) unless revision 4, the src/
   commit, AY0's and AY2's records, AZ1's exception, BE1's JUnit (183 of 183 on 774ce6e8, its XML
   matching) and Part S's cell order all hold, and does the manifest record them?
3. **Seeds, disjointness, catalogue and cap:** do the seeds follow the adopted formulas, does the
   overlap check cover every prior range (including 228,000,000 to 228,003,999), does the
   catalogue count 36,000, 6,000 and 13,200, and does the cap check require 1 in every B6 case
   and 0 in every U case, all before any F1 call (the freeze calls no F1)?
4. **Single use of the run:** can S2's cases be scored twice, or once outside a plain
   `launch_v8.py` launch of `s3-synth2-run` (an extra argument, `--approval`, a retry, a direct
   call, a second launch after any earlier attempt)? Is the code bound, refute from `src/` in the
   run and in every worker, and is the marker created exclusively before any F1 call? Does an
   incomplete run stop rather than resume?
5. **Earlier attempts and limits:** are Part S, AU3 and AV1 cited from their records and the four
   limits revision 4's words?
6. **The tests** build and score no S2 case.

Answer briefly in English: `SURVIVED`, `WEAKENED` or `REFUTED`, then numbered findings, each
blocking or not, with file and line.
