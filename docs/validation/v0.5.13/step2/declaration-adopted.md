# Step 2 (#227): the declaration, as adopted (AL1)

The maintainer adopted the draft `step2/declaration-draft.md` (commit `48bef057`, SHA-256
`a23140a24bfad3b5c19cfaac26112e077a5d65297fdc706e7390acc367e93d4a`, checked by the meter) at
#218, comment 7245439182 (the record of block AL), item AL1, with one change:
- the AG1 item of "External checks" is replaced by the maintainer's text;
- "The difference remains unresolved." is removed;
- the placeholders are filled with that comment and item AL1.

The draft is not edited. This text is the one placed in ROADMAP.md, after "Step 1 is met".
Labels: `exploratory`, `method_status: not_validated`.

## The adopted text

- **Step 2 is met (#227), before its checkpoint of 2026-12-05** (#218, comment 7245439182, item
  AL1). The maintainer declared #227 met by Part A's exit criterion 2, with its label:

  '#227 met by exit criterion 2 (exploratory, method_status: not_validated): the 183 frozen
  assertions passed in the final JUnit (183 tests, 0 failures, 0 errors, 0 skipped, no expected
  failure), with the order proved by the push of the evidence commit `8c22555e`. Its limits:
  - V5 and the v0.5.12 gate review exposed oracle values before field selection,
    classification and tolerance design. Expected values came from recipes, and the tolerance
    rule was frozen before generation.
  - C04's secondary phase is not asserted at one grid step (AF1), so #227's coverage of the
    secondary phase is C03 only.
  - The two AI1 launch fixes were not reviewed again by Codex (its rounds were exhausted); the
    adviser checked their diff.
  - The MES reference set uses reading A (AD1): line 182's baseline definition applies to line
    203 and excludes the primary window.
  - Five legacy fit tolerances have no demonstrated five-sigma tail and fall outside the
    `4.01e-05` family error bound.
  - The editable install reported metadata version `0.5.0` against `0.5.12` in `uv.lock`. The
    environment check resolved `refute` to the bound checkout.
  - The launch lock covers accidental errors. Deliberate operator tampering is outside its scope
    (AH1).'

  - **Part B may rely on #227 being met only with the full limits label visible wherever #227
    is cited.**
  - **The manifest:**
    - `docs/validation/v0.5.13/manifests/m227-manifest.json` (SHA-256
      `516dc54daffb01b7c63bc5328c32b80f4469827e07daa95140d5252b13bbdf0f`);
    - its README (SHA-256 `68d485eaa1e8c5025d476cfcc451351bf3a3c31b6e7a54de4362a68e8f1eabd5`);
    - the binding `m227-binding.json` (SHA-256
      `83777666e3fdf741fee67f61a17cc45ba7ee424ec2c7d2b65b49b09b66564251`).

    Its content:
    - 47 cases in the manifest; the final JUnit covers 183 frozen assertions, one test ID each,
      across C01 to C08;
    - fields by class: exact 370, model interval 75, realization-dependent 211;
    - 473 fields not asserted, each with its reason;
    - no strict expected failure.
  - **The order proof:**
    - the evidence commit `8c22555e`, pushed alone with the trailer `CI: order-proof`;
    - its record-only CI run 46180366747;
    - the receipt `docs/validation/v0.5.13/order-proofs/83777666….v2.json`, all checks
      passed.
  - **The probe:**
    - it ran once, after the approval in #218 (comment 7245089100), in run
      `m227-probe__4a848f0124b9`;
    - its record is `docs/validation/v0.5.13/step2/probe-junit.xml` and `probe-result.json`
      (commit `3c0f8b06`);
    - assertion outcomes came from the final JUnit, and the binding also required pytest to
      exit 0;
    - the post-run approval check passed and the result was unmarked (AI2).
  - **External checks:**
    - AG1 records the adviser's check of the manifest's record/key pairs in src/. AG1 said 46
      pairs; the adviser later corrected the count to 47 (18 F1, 3 F1_trap, 10 F2, 4 F3, 4 F4,
      8 U1), a counting error of the adviser's. All 47 exist in src/, each in the record where
      it is asserted; 'state' is a top-level field of every record.
    - AK1 records the adviser's check of the JUnit: 183 tests, 0 failures, 0 errors and
      0 skipped, with the manifest's 183 IDs; the copy in `step2/` identical to the run's; no
      Windows user name in the files.
  - **No `src/` change was made.**
  - **The records:**
    - the approved plan `docs/validation/v0.5.13/step2/plan-proposed-r2.md`;
    - the finding `step2/finding-spec-line-203.md`;
    - the launch's threat model `manifests/m227-launch-threat-model.md` (AH1, with AI1's
      declared limit);
    - the Codex rounds in `step2/codex/`.
  - Part A goes on to step 3 (#224).
