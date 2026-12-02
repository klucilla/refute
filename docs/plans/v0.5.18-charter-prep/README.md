# v0.5.18 charter preparation (block CW, #218)

Labels: `exploratory`, `method_status: not_validated`. Planning material for
[the charter draft](../v0.5.18-charter.md); nothing here is a scientific execution, reads a curve or
decides anything. Prepared under block CW (#218, comment 7347793536).

## Planning arithmetic

[`projection.py`](projection.py) evaluates closed-form binomial and Gaussian expressions; its output
is [`projection.json`](projection.json). Its assumptions are in its docstring: Gaussian contrasts, a
variance ratio b = σ_F1 / σ_true common to all rows, a design effect applied as N / 1.10, no losses,
and a cost overhead of 2 (a guess that D1's timing self-test replaces).

**Panel-level sizing (the charter's criterion 1, after Codex's round).** Section `panel` of the
output reads v0.5.17's recorded G = 100 rates (`docs/validation/v0.5.17/results/verify.json`; cells
white, 6 h, 6 h + S1, 6 h + S2) as planning alternatives, at α = 0.05/12 per bound:

| Quantity | Value |
| --- | --- |
| Zero-failure floor (all replicates pass, lower bound ≥ 0.95) | 107 replicates per cell |
| Joint power ≥ 0.80 over the four cells, joint pass only | about 150 replicates per cell |
| The same with the N1 bound ≤ 0.05 (6 h + S1 binds) | about 1,500 replicates per cell |
| CPU per replicate at one curve per case (0.173 CPU-s, overhead 2), null and red at a = 1.5 | 0.77 CPU-h |
| Total for W, R6 and R6 + S1 (S2, N1 and R1 re-score), at 150 and 1,500 replicates | 346 and 3,459 CPU-h |

Shared star curves (20 slots and both arms on one curve) may cost far less; D1 times it first.

**Row-level values (superseded as the criterion by Codex's round; kept as planning context):**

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
The script grew in four steps (power, the b window, the panel sizing); the stored output is the
last run's.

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

The round on the first draft (`1f24fcd5`), its prompt, answer, thread, usage and what was applied:
[`codex-r1/`](codex-r1/README.md).
