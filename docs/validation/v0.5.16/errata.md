# v0.5.16 errata log

Append-only (Process diet 2, item 5): each entry is dated and gives the source commit, the
correction and its impact. Working exploratory reports are corrected in place with an entry here;
approved, published, locked or hashed records get a separate dated correction file instead.

1. **2026-12-01, source `11c9234f`.** The D1 record (revision 1) and the tools corrected in place
   after Codex's round 1 (`d1/codex-r1/`): two-tail red envelopes, a modelled valid-depth bound,
   zero coverage in the exact null, the verification grid's integer arithmetic, the design-effect
   and d2f evidence, the attempt and cap rules with a job-object launcher. **Impact:** none on any
   result; no binding run had happened (only self-tests and the seed check, run log seq 1 and 2).
