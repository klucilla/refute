# v0.5.19 block DD: Codex round 2 (of the charter's budget of 20), on the fixes of round 1

Read only; do not modify any file. This resumes your round 1 (verdict `FIX_REQUIRED`). The working
folder is a clean checkout of `main` at `162d2df0c6adc653c8024618c78074f806f12329` with the uncommitted port patch applied again
(`src/refute/packs/tess/screen_d5.py`, `tests/test_v0519_f1c5_port.py`, the test file added with
intent-to-add). The harness fixes are committed in `162d2df0c6adc653c8024618c78074f806f12329` (`git diff 6addb7da 162d2df0c6adc653c8024618c78074f806f12329`).

What I applied, by your item:

1. **Blocking, port parameters.** `f1_c5`'s first parameter is `t` again (the oracle's name), with a
   keyword-call test against the oracle. The label copies stay; the departures are now documented in
   the port's section comment, its docstring and the test file's header (label copies, `_c5_*` names,
   imports inside the helpers, `F1_THRESHOLD`/`F1_UNIT` read live, no `parts`, `trend_at` or
   `contrast_fixed_fit`).
3. **More `not_assessed` paths.** Added, each compared with the oracle record for record: `gamma(0)`
   (a flat level per segment, 1.0 and 1.5), the numerical catch (AM2 with `sector="x"`), the isolated
   singleton and the isolated duplicate pair, both rank guards (timestamp clusters), the real 100-pair
   limit (a 3-day regular curve, P = 0.3 d), and the trend and pseudo-inverse self-checks by fault
   injection on `fit_state` / `_c5_fit_state` (the same perturbation in both). Not reached, as you
   found: non-finite `h`, the spectral guard, non-positive `V`; the non-finite `V` branch is redundant.
4. **Blocking, `not run`.** `decide` accepts `measurement="not run"` (`MEASUREMENT_STATES`). Then no
   gate is computed (`None`), zero-assessed reasons are not added, the counts (stars, planned rows,
   rows missing) are kept, and the check is `INCONCLUSIVE` with the reasons when an upstream cause or a
   short deciding quota explains it, and `not run` otherwise. The docstring says the runner passes
   every admitted TIC, with empty rows where it has none. Tests cover both cases and the counts.
5. **Seeds and walk.** `fullmatch` for the commit, the seed and a TIC's text (a TIC is stripped and
   made an integer, so surrounding space never reaches a digest; a seed or commit with a newline is
   refused, tested). A new `WalkStop` exception passes through `walk`'s read handler and its cutoff;
   tested from both. The lock-time items (namespace, derivations, product lookup, version and retry
   rules, recording the derived seed before ranking) go to the stop report as runner duties.
6. **Runner duties.** Listed in the stop report (panel assembly and hash, bound files, product
   acquisition and verification, bitmask, captures, eligibility, exclusions, exposure and caps
   ledgers, measurement records).
7. **Harness tests.** A fixed Manifest R geometry and injected-input SHA-256 fixture (values computed
   once against the pinned `s3_panel.py` and pasted); the 0.20 ceiling at exactly 0.20 (a float found
   by `nextafter` whose red depth, computed as the harness computes it, is 0.2; the next float up is
   an `invalid depth` loss), in both bands; the aggregate check at the red (60/61) and coverage
   (199/200) boundaries under both paths.

The sigma_ref reading, the Path and the intermediate-class option stay for the freeze review.

Please check:
- that each fix is right and complete, and that the port is still equivalent to the oracle on every
  input (parameter names included);
- that `decide`'s `not run` handling matches the charter's section 5 (is a `not run` check with no
  cause the right record, or should it be something else?);
- that the new tests test what they claim (none tautological, none passing for the wrong reason).

## Answer

A verdict on the first line, `APPROVABLE` or `FIX_REQUIRED`; then numbered findings, each with file and
line, blocking or not, and the exact fix. Be concise.
