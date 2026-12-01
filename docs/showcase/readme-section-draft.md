# Draft: the README section (v0.5.15)

> **DRAFT, not approved: not public text yet.** The text between the two rules below is proposed
> for the root `README.md`; it is not applied there until the maintainer approves it at the
> phase's end-of-phase stop (the charter, section 2; amendment 1). Proposed placement: the
> **first** block as the first lines of "Quick start", only if the demo meets the charter's
> section 6 (exit criterion 1: otherwise the command stays out of the README); the **second** as
> a new section after "The problem it works on today".

---

**Quick start, first lines (proposed):**

From a clean clone, after `uv sync --frozen`, see the idea work on synthetic data, offline, in
about half a minute:

```bash
uv run refute demo        # five synthetic scenarios; writes ./refute-demo/report.html
```

It generates five light curves with known injected signals (a transit-like dip, two eclipsing
binaries, a blended neighbour, pure noise), runs the search and the tests on each, and shows every
test with its status and its coverage. It is a synthetic demonstration (`exploratory`,
`method_status: not_validated`), not a verdict on any real star. It prints `DEMO MISMATCH` and
exits 1 if a class differs from the committed expectation.

**New section (proposed):**

## One locked result so far

In phase v0.5.6 Refute locked one claim, drew its 300 targets with a public random beacon after
the lock, and ran once. On public TESS Objects of Interest, the battery refuted, on the TOI's own
signal, 17 of 150 TOIs dispositioned false positive by the TFOPWG and 1 of 150 TOIs matched to
confirmed planets (one-sided Fisher exact p = 4.7e-05): the claim **survived**.

Read it with its limits: it is **agreement** with the TFOPWG on overlapping photometry, not an
independent finding of false positives; the two strata differ in depth and period; 108 and 93 of
the 150 per stratum ended `INCONCLUSIVE`; the rates describe a sample, not the TOI population; and
the battery carries the label 'WEAKENED; does not meet D1, D2, D4, T2a' with
`method_status: not_validated`. The full page, with every number's source:
[docs/showcase/v0.5.6.md](docs/showcase/v0.5.6.md).

---
