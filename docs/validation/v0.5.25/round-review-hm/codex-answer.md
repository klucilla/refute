GPT-6 Codex

## Findings

1. **Blocking | `calibration/v0.5.25/record.py:126-140,221-274`**

   **A failed scientific read can leave no execution record.** `inputs_of()` runs while constructing the before-entry, before `append()` is called. A missing or unreadable PDF raises `OSError` without either entry. A failure after reading the PDF, such as an unsuccessful launch of Git, can likewise leave no entry. The next invocation finds no evidence of that attempt. Conversely, a failed `cat-file` command becomes `None` without distinguishing a missing object from another Git failure.

   **Smallest fix.** Record a failed attempt with the available provenance, the failed operation and measured usage when preparation fails after scientific access begins. Preserve the stop. No automatic retry or reservation.

2. **Blocking | `record.py:224-227,252-263,295-322`**

   **HL-5's disk and admission evidence is incomplete.** The measured phase folder excludes the fixed inputs under `.cache/v0522/`. The sum of the recorded parts can exceed the declared 1 GB bound without that discrepancy appearing in the admission decision. Two clones of the previously measured size plus the output allowance already exceed that bound. The folder overrun calculation also omits temporary files, although `folder_bytes` includes them.

   **Smallest fix.** Account explicitly for the fixed inputs and copies, reconcile the measured parts with the declared bound and approved 2 GB cap before authorization to start, and use the combined folder size for the overrun record. This requires accurate accounting, without a new enforcement mechanism.

3. **Blocking | `record.py:275-322`, `tests/test_v0525_c1.py:865-869`**

   **The after-entry can be lost, and the CPU control does not establish its stated property.** Output enumeration, hashing, job accounting and the final phase-folder measurement are outside the exception handler. An inaccessible output or failed job query leaves only a before-entry. CPU time is sampled before the final recursive folder measurement, and elapsed time covers only the child. The control would pass even if substantial preparation work occurred before job creation, provided the recorded earlier time remained below the total.

   **Smallest fix.** Record measurement failures as interrupted or uncertain outcomes, measure through the final disk inspection, and test that job creation precedes the recorder's Git and scientific reads. Retain the uncertainty stop.

4. **Blocking for the audit evidence | `audit_b/audit_checks.py:63-67,510-515,641-646`**

   **C1-49 will report the wrong branch of the author's comparison.** `literal("True")` returns `None` because Python's `True` is invalid JSON. The audit therefore records `paper == found`. The author's actual `isinstance` test accepts both Boolean operands as integers and applies the numeric tolerance. The two comparisons agree for these Boolean operands, so this does not change the range result. It does misstate the comparison required by charter section 4.2.

   **Smallest fix.** Recognize the Boolean range case explicitly, record the actual numeric comparison and explain its equivalence for Boolean operands. Add that assertion to the synthetic range case.

5. **Non-blocking | `record.py:102-114,239-243,329-345`, `docs/validation/v0.5.25/tools-hm/README.md:48-50`**

   **The approved commit is an operator responsibility.** Any ancestor of `origin/main` and any numeric approval identifier satisfy the recorder. Earlier successful entries are selected by execution ID alone. A serial sequence using different ancestors could therefore pass these checks. The command record also retains substituted paths.

   **Smallest fix.** State explicitly that the operator verifies the approval's exact SHA for all three starts, and record the actual arguments. No additional guard is necessary.

6. **Non-blocking | `tests/test_v0525_c1.py:7-9,379-403`, `tests/test_v0525_pages.py:3-9`, `tools-hm/README.md:5-28`**

   **The test descriptions overstate the evidence.** Of 73 named HL cases, 49 failed before and 24 already passed. The latter are useful preservation controls. The manifest comparison also reads E1's recorded table, and the title fixtures deliberately approximate the exposed layout. The committed CSV reports outcomes without failure diagnostics.

   **Smallest fix.** Describe the failing controls and preservation controls separately, distinguish documentary verification from synthetic fixtures, and identify the actual before-failure assertions for HL-5.

**Checked and correct:** At `b9881e5d9a87f036a439b740fd6166ae4c8224e0`, HL-1 through HL-4 and HL-6 address their specified defects with relevant failing controls. HL-5 is partial. By inspection, E1b should resolve all 54 rows without manifest changes, E2b should pass with unchanged cached inputs, and E3b should retain all 53 previous matches. C1-08's relation, sign checks, complete spans and `title_after` are consistent. The title exception cannot extend a completed superscript exponent with a base-level decimal under this grammar. Its exposure is honestly disclosed. C1-33 remains a prediction pending execution. The original audit and recorded output hashes are preserved. Serial order, duplicate refusal and early job creation are correct. No new recorder limit, reservation, recovery or automatic repetition was introduced. No project code ran, and no network or write operation was used.
