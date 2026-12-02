# v0.5.18 block CX: Codex's review of the specification and its oracle (one round)

Labels: `exploratory`, `method_status: not_validated`. Block CX, step 3 (#218): the charter's §7
exploratory round on the specification, before the blind review and before any measurement.

| | |
| --- | --- |
| Reviewed | `46d564e8871f8c7fa91b08e8e47cdba5e44b9326` (the specification, its oracle and its 22 tests), in a clean detached checkout under `.cache/v0518cx/` |
| Prompt | [`prompt.md`](prompt.md), 4,417 bytes, SHA-256 `608737e7d932bba6b6c12aa5d784ed3a49eac7afd6b84b9d40e1d4dc0f4cc680` |
| Answer, unchanged | [`answer.md`](answer.md), 5,156 bytes, SHA-256 `21f96df3d1d81db10626f564f511c05a55f50aa32879eda16662363e90c5aa50` |
| Model | read-only sandbox, CPUs 8 to 31 (`codex_affinity.ps1 -Workdir`) |
| Thread | `01a23765-2ff2-7371-b700-5462a2baba37` (new) |
| Usage | 679,983 input tokens (598,400 cached), 11,609 output tokens (7,099 reasoning) |
| Verdict | `FIX_REQUIRED` |

**Applied, with Codex's texts** (none changes a target, a defect, a cap or a rule; the round
budget's count is 1 of 10):
1. Taper: c(k) = max(0, 1 − k/N_a) γ̂(k) through K, in the specification (§5) and the oracle, with
   a test.
2. h: confirmed; the sentence on evaluation outside the fitted knot range added (§4).
3. Slow component: within the approved text; the disclosure is enough. Nothing to apply.
4. Lag support: the Pont Eq. 5 claim qualified (§5, §9.3 and the test's docstring).
5. Estimator: the cadence-map and bias sentences (§5).
6. `not_assessed`: guards before K (an influence cadence outside the map), at the sample (AM2: a
   rank-deficient knot used by a sample cadence) and before the floor (finite variances and spectral
   sums, a positive spectral sum); §7 rewritten in the oracle's order.
7. D1: the Status says D1 records the estimator choices and fixes the measurement and
   uncertainty-reporting protocol; revisions follow charter §7.
8. Oracle and tests: the pseudo-inverse check's scope and tolerances (§4); input conversion and
   shapes `not_assessed` (§1), with the coercion inside the handler and a test.
9. Records: the closed form attributed to the block CW Codex review (§3, §11); §9.2, §9.4 and §9.6
   reworded.

After the fixes the oracle's tests are 25, all passing (JUnit XML: tests 25, failures 0, errors 0,
skipped 0).
