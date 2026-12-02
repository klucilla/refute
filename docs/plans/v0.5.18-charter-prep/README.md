# v0.5.18 charter preparation (block CW, #218)

Labels: `exploratory`, `method_status: not_validated`. Planning material for
[the charter draft](../v0.5.18-charter.md); nothing here is a scientific execution, reads a curve or
decides anything. Prepared under block CW (#218, comment 7347793536).

## Planning arithmetic

[`projection.py`](projection.py) evaluates closed-form binomial and Gaussian expressions; its output
is [`projection.json`](projection.json). Its assumptions are in its docstring: Gaussian contrasts, a
variance ratio b = σ_F1 / σ_true common to all rows, a design effect applied as N / 1.10, no losses,
and a cost overhead of 2 (a guess that D1's timing self-test replaces). Main values, as printed:

| Quantity | Value |
| --- | --- |
| Rates at which one class passes a gate with P ≥ 1 − 0.05/6, design effect 1.10 | p_N* 0.00442, p_R* 0.0413 |
| The same for the coverage gate, independent rows | p_L* 0.0845 |
| b window at 1 − 0.05/6, design effect 1.10, red at a = 1.5 | 0.949 to 1.023 |
| The ideal test's red rate at a = 1.5 and 1.75 | 0.0478 and 0.0317 |
| The ideal test's one-class red pass at a = 1.75 and 2.0 | 0.63 and 0.016 |
| Joint power over three binding cells at 25,000 rows per arm (α = 0.05/9), b = 0.98, 1.00, 1.01 | 0.17, 0.85, 0.17 |
| The same at 60,000 rows per arm | 0.86, 1.00, 0.84 |
| Projected CPU at 25,000 rows per arm, overhead 2 (binding, reported, NR-R5) | 23.3 + 3.3 + 2.2 = 28.8 CPU-h |

The first sizing in the file (`rows_needed_ideal_deff_1.1`, superseded) used the expected count only;
it is kept for the record. The demonstrable window is narrow: the red gate's margin comes from
v0.5.17's D = 2.00, and an F1 within a few per cent of the true variance can fail criterion 1.

The script's first run (planning only) was not pinned to CPUs 8 to 31: the affinity mask was
rejected by PowerShell. Later runs were pinned; the output of the first two runs was identical.

## Candidate designs not chosen (sources: the charter, §11)

- **(A) Phantom windows.** The empirical spread of the odd–even contrast at off-transit phases,
  each phantom window with its own masked detrend fit: the F_Red idea of Coughlin et al. 2016,
  §3.2.3 (the standard deviation of best-fit depths away from the primary and secondary events),
  used by DAVE (Kostov et al. 2019, §3.2, σ_odd-even / F_red > 4, after σ_odd-even > 4 was found
  "too harsh"), and the v0.5.14 draft's D1. Model-free, and it sees the detrend, but it costs one
  detrend fit per phantom window, and its few independent windows per star give an estimate with
  few degrees of freedom: correction 4 failed on exactly that (307 of 1,000 quiet slots with ν ≤ 4).
- **(C) Time-averaging β.** Bin the out-of-window residuals and compare their scatter with the
  white expectation (Winn et al. 2008, §3; the pink-noise σ_r of Kunimoto et al. 2025, Eqs. 2 and
  3, after Pont et al. 2006). Cheap, but baseline-only: it does not see the detrend's interpolation
  error inside masked windows, which is what failed panel R. Carter & Winn 2009, §4.4, report that
  time-averaging and residual permutation underestimated the true uncertainties by about 15 to 30 %,
  below the b window above.

## Implementations located, code not read

GitHub search on 2026-12-02 (`gh api`) located the repositories of LEO-Vetter, DAVE and Model-Shift.
No code from them was read; the charter relies on the papers only.

## Codex

The round on the draft, its prompt, answer, thread and usage are recorded in
[`codex-r1/`](codex-r1/) when it has run.
