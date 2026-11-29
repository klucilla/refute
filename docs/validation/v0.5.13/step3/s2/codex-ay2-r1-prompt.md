# Codex, AY2 (one round): the full CI evidence on the src/ commit of correction 3, revision 4

You are a read-only reviewer in the Refute repository (current directory). Do not modify any
file. Do not open anything under `K:\Meu Drive\Pessoal\Segurança`. You have no network.

## The decision (AY2, #218, block AY; translated)

> THE FULL CI EVIDENCE (the gate before any step of S2): when the push's run ends,
> scripts/ci_evidence.py <sha of AY1's commit> --level full must pass; from CI's JUnit or logs:
> 0 failures in the 32 jobs, and the 34 frozen IDs passing on both systems; if anything fails,
> STOP (a real failure is fixed first; any new src/ commit that changes a rule or threshold goes
> back to stop 3); one Codex round checks the evidence against line 633 of revision 4.

## The rule checked

Revision 4 (`docs/plans/v0.5.13-spec-correction-3-r4.md`), section 8, test 9, line 633: "After
the source change, the full suite runs. Only the listed IDs differ from before, each replaced,
and none is excluded." Read with section 6 (lines 470 to 475: the listing, no deselection, xfail
or skip; the failing IDs on the tests' commit are exactly the new tests plus the listed replaced
ones) and lines 492 to 494 (#227's separate JUnit, also required on the same commit).

## The evidence

- The src/ commit (AY1): `774ce6e8a76d3d48b18a9c88b8b7bc767041359f`, only `src/refute/packs/tess/screen_d5.py` changed, the
  approved patch applied byte for byte (`docs/validation/v0.5.13/step3/s2/ay1-apply.json`).
- The commit before it whose CI tested the frozen tests without the code:
  `9870b6d9c525e91b3cb297cdc2b7141fa3635621` (a fast-matrix run: two pairs fully, two with the
  recorded-value tests only).
- `docs/validation/v0.5.13/step3/s2/ay2-ci-evidence.json`, written by
  `docs/validation/v0.5.13/tools/ay2_ci_evidence.py` (read it): the output and exit code of
  `scripts/ci_evidence.py <after> --level full`; every job of both runs; from each test job's log,
  the JUnit counts printed by `scripts/junit_counts.py`, the listed test IDs and the `FAILED`
  lines; the checks.
- The frozen IDs: `tests/v0513_sc3_expected_failing.json` (34).
- The summary the tool printed (third run): `ci_evidence` exit 0 ("run 46256318246 (push): 32
  jobs, all success"); 21,844 tests, 0 failures, 0 errors, 490 skipped over the 32 jobs; the 34
  frozen IDs listed in clean jobs of each of the four pairs; before, on the two fully tested
  pairs, the failing IDs equal the 34; the same ID set before and after on those two pairs (5,461
  each).
- The unit's three runs (the journal `docs/validation/v0.5.13/log.jsonl`): the first failed in
  `gh api` (a job log holds escape sequences); the second gave the gate as above but compared
  the two recorded-value-only pairs of the fast before run as if fully tested (false checks);
  the tool was fixed in commits of its own each time, and the third is the result. The unit's
  retry class was changed from infra to checker for the third run (its commit message says why).

## What to review

1. Does the evidence show what line 633 requires: the full suite ran on the src/ commit; the
   only IDs whose outcome differs from before are the listed ones (each replaced, now passing);
   no ID was excluded (the same ID set before and after, per pair tested both times)?
2. Is the inference "listed in a job with 0 failures and 0 errors, in a file with no skip or
   xfail marker, so passed" sound for the 34 IDs on both systems (four pairs)? Is anything
   missing to say they passed?
3. Are the tool's parsing and checks right (the log line formats, the ID conversion, the before
   run being the fast matrix only, so two pairs are compared before/after)? Any way a failure
   could hide?
4. What the evidence does not cover (for example #227's separate JUnit of lines 492 to 494, not
   part of AY2), stated as a limit, not as a blocking item of AY2.

Answer briefly in English: `SURVIVED`, `WEAKENED` or `REFUTED`, then numbered findings, each
blocking or not, with file and line.
