# Draft: the README section (v0.5.15)

> **Approved public text** (phase v0.5.15): the maintainer approved this README text in [#218, comment 7320700446](https://github.com/klucilla/refute/issues/218#issuecomment-7320700446) (END-V0515, item 1), as the blob of commit `5406a6461d378713d75112e8ad79ab52328e2037` with SHA-256 `6e3105a664f7f9c6c0da5c7a2653fb5f496b6b62fe2fc94bb7f1788c11ceae84`.
> Placement, as proposed and approved: the first block as the first lines of "Quick
> start", the second as a new section after "The problem it works on today". It is
> applied verbatim to the root `README.md`; since then only this note has changed.

---

**Quick start, first lines (proposed):**

From a clean clone, after `uv sync --frozen`, see the idea work on synthetic data, offline, in
about 20 seconds (18.2 s on CI's ubuntu job and 20.3 s on the maintainer's PC, with two workers):

```bash
uv run refute demo        # five synthetic scenarios; writes ./refute-demo/report.md and report.html
```

It generates five light curves: four with a known injected signal (a transit-like dip, two
eclipsing binaries, a blended neighbour) and one control with noise and a slow trend only. It runs
the search and the tests on each and shows every test with its status and its coverage. It is a
synthetic demonstration (`exploratory`, `method_status: not_validated`), not a verdict on any real
star. It prints `DEMO MISMATCH` and exits 1 if a class differs from the committed expectation.

**New section (proposed):**

## v0.5.6 part B: a locked confirmation on public TOIs

In phase v0.5.6 Refute locked one claim, drew its 300 targets from one frame's confirmation half
with a public random beacon after the lock, and ran once. On those TESS Objects of Interest, the
battery recorded matched `REFUTED` events (on the TOI's own signal) for 17 of 150 TOIs
dispositioned false positive by the TFOPWG and for 1 of 150 TOIs matched to confirmed planets
(one-sided Fisher exact p = 4.7e-05). The claim, an aggregate statement about that sample,
**survived**; it says nothing about any single TOI.

Read it with its limits: it is **agreement** with the TFOPWG on overlapping photometry, not an
independent finding of false positives; the two strata differ in depth and period; 108 of 150 in
the planet stratum and 93 of 150 in the FP stratum ended `INCONCLUSIVE`; the rates describe a
sample, not the TOI population; and the battery carries the label 'WEAKENED; does not meet D1, D2,
D4, T2a' with `method_status: not_validated`. The full page, with every number's source:
[docs/showcase/v0.5.6.md](docs/showcase/v0.5.6.md).

---
