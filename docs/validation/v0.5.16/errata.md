# v0.5.16 errata log

Append-only (Process diet 2, item 5): each entry is dated and gives the source commit, the
correction and its impact. Working exploratory reports are corrected in place with an entry here;
approved, published, locked or hashed records get a separate dated correction file instead.

1. **2026-12-01, source `11c9234f`.** The D1 record (revision 1) and the tools corrected in place
   after Codex's round 1 (`d1/codex-r1/`): two-tail red envelopes, a modelled valid-depth bound,
   zero coverage in the exact null, the verification grid's integer arithmetic, the design-effect
   and d2f evidence, the attempt and cap rules with a job-object launcher. **Impact:** none on any
   result; no binding run had happened (only self-tests and the seed check, run log seq 1 and 2).
2. **2026-12-01, source `9f6ebb2e`.** The D1 record, section 7, projected D2 at "at most 0.5
   CPU-h"; the job measured 5,320 CPU-s (1.48 CPU-h) for D2 (run log seq 6), within D2's 3 CPU-h
   cap and the phase's 4. The projection scaled the self-test's pool without the 25 verification
   cells at 20,000 replicates. **Impact:** none on any result; no cap was reached.
3. **2026-12-01, source `9f6ebb2e` (run log seq 3).** The corrected D2 tool's self-test re-ran seq
   1's synthetic toy self-test on the same declared streams without a prior approval, and gave one
   toy value a new value (the white R1 pass estimate, 1.000 at seq 1, 0.995 at seq 3; the two-tail
   envelope changed it). Both entries are kept. **Impact:** none on any binding result (the toy
   design and its streams inform no decision); referred to the maintainer as a possible rerun
   without approval (CLAUDE.md, Process diet 2, item 4).
4. **2026-12-01, source `5a3d76bb`.** After the round's Codex review (`codex-round/`): the gate
   specification and the report draft corrected in place. The D2 disposition is now given by
   decision (42 and 47: N1; 53: N1 under 6-hour noise; 63 and 100: the ideal under 6-hour noise),
   not "53, 63 and 100 on the ideal"; two bounds rounded correctly (0.957, 0.939); the red gate's
   joint range across the 6-hour cells is 0.963 to 0.981 (not "0.96 to 0.97"); D3's values are
   scoped to the 1,977 of 2,000 slots it used (it kept the slots flagged evaluable at panel R's
   sizing); the heterogeneity report is recorded as not run; the CPU total is labelled logged.
   **Impact:** none on any number recorded by a tool, on criterion 1 (not met, unresolved) or on
   criterion 2 (not run). The hashed results are not edited.
