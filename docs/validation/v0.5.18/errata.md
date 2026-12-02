# v0.5.18 errata log

Append-only (Process diet 2, item 5): each entry is dated and gives the source commit, the
correction and its impact. Working exploratory reports are corrected in place with an entry here;
approved, published, locked or hashed records get a separate dated correction file instead.

- **2026-12-02, block CY (AMEND-V0518-1, item 1).** Source: the specification, oracle and tests at
  `60edeb47`. Correction: the pseudo-inverse self-check's absolute tolerance 1e-15 → 1e-12 (the
  blind review's B1; at 1e-15 it reported a false oracle defect on quiet curves under AM2), with
  the reviewer's test; §9 replaced by the review's B2 (signs and four limits added); §7 states the
  self-check tolerances, §8 the per-case V / Var(c) of the synthetic cells. Impact: no measurement
  of this phase existed; the binding cells (no detrend) are unaffected by B1; NR-R5 and R6-dt
  (AM2) would otherwise have lost rows to the false self-check. Record:
  [`docs/plans/v0.5.18-blind-review/`](../../plans/v0.5.18-blind-review/RECORD.md).
