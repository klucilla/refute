**WEAKENED**

Criterion 2 is supported: 183/183 frozen IDs passed exactly once in the final JUnit, with zero failures, errors, skips or expected failures. The three SHA-256 values, both commits, both run IDs and the checkpoint match the local records. The draft follows V1’s structure, includes both required labels and contains no forbidden wording.

1. **Lines 56 to 57, AG1 count.** The adviser’s record says 46, while the frozen manifest contains 47 distinct `(record, key)` pairs. Replace with: “AG1 records the adviser’s check of 46 record/key pairs in `src/`. The manifest lists 47 distinct pairs. The difference remains unresolved.”

2. **Line 39, probe scope.** Replace with: “47 cases in the manifest. The final JUnit covers 183 frozen assertions, one test ID each, across C01 to C08.”

3. **Lines 53 to 54, decision rule.** Replace with: “Assertion outcomes came from the final JUnit. The binding also required pytest to exit 0. The post-run approval check passed and the result was unmarked (AI2).”

4. **Lines 22 to 29, limits label.** Keep the AF1 and AI1 bullets. Replace the exposure and AD1 bullets and add the three omitted limits:

   - “V5 and the v0.5.12 gate review exposed oracle values before field selection, classification and tolerance design. Expected values came from recipes, and the tolerance rule was frozen before generation.”
   - “The MES reference set uses reading A (AD1): line 182’s baseline definition applies to line 203 and excludes the primary window.”
   - “Five legacy fit tolerances have no demonstrated five-sigma tail and fall outside the `4.01e-05` family error bound.”
   - “The editable install reported metadata version `0.5.0` against `0.5.12` in `uv.lock`. The environment check resolved `refute` to the bound checkout.”
   - “The launch lock covers accidental errors. Deliberate operator tampering is outside its scope (AH1).”

5. **Lines 70 to 74, R1 pattern.** Include this in the proposed ROADMAP entry: “Part B may rely on #227 being met only with the full limits label visible wherever #227 is cited.” Fill the adoption comment and item placeholders when the maintainer adopts the declaration.