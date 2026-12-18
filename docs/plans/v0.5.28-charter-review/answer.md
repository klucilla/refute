3 BLOCKING FINDINGS

## Blocking

**B1. Lines 11–16. RR1 contaminates the bundle X1 must verify.**

`inputs.py:263` writes `inputs.json` in its working directory, specified as `calibration/v0.5.27/`. This adds a file to the bundle. `bundle.py:235–250` rejects additional files. Consequently, even a successful RR1 prevents X1 from starting.

**Smallest fix:** Run RR1 from a separate `.cache/v0528/rr1/` working directory, using absolute paths to the unchanged script, pins, manifest, R and F.

**B2. Lines 19, 22–24. The required exploratory record is incomplete.**

Process diet 2 item 4 requires the diagnostic's quantity and cases to be logged before execution, its result reported as exploratory and post hoc beside earlier results, and the report to link the log. The prescribed record does not explicitly require these. Moreover, the unchanged JSON writers do not carry the labels promised at line 7 (`run_c1.py:257–273`, `inputs.py:255–263`).

**Smallest fix:** Require the before-entry to identify the quantity and 54 cases by pinned manifest reference, the summary to link the log and earlier records and say `post hoc`, and a labelled record binding each private output by SHA-256.

**B3. Lines 23–24, 30–31. Failure and exit semantics conflict.**

A failed RR1 stops the phase before X1, yet criterion 1 requires both log entries and criterion 2 requires a summary. A row disagreement can also qualify as “a difference” despite closure being independent of row outcomes. `run_c1.py:216–220,253–261,310–313` can record row or comparator errors and still exit zero.

**Smallest fix:** Distinguish execution failures, integrity failures and scientific disagreements. Require inspection of `comparator_errors` independently of exit code. Specify which records and summary remain permitted after each stop, mark skipped X1 explicitly, and assess each criterion independently as required by item 1.

## Non-blocking

**Lines 27–31.** Resource caps and time box are explicit. State the cumulative cap stop, round-budget stop and mandatory phase-report approval stop explicitly. Standing rules already retain them.

## Other conclusions

- **RR1:** Properly named and justified as an E2b rerun, subject to charter approval and B1.
- **X1:** A new diagnostic on the supplied execution history. I did not independently inspect historical logs. Recomputed provenance hashes alone do not establish a repeated scientific comparison.
- **Verdicts and publication:** `compare()` generates a verdict-shaped token, but the charter expressly denies it Refute verdict status, acceptance and publication. No public claim is authorized.

Read-only review completed. No project execution, cache access or manifest evaluation.