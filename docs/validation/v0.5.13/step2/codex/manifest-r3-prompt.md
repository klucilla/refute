# Codex review, round 3 of 3 (the last): the #227 manifest, after the fixes of round 2

Same rules: read-only; do not open `src/`, `tests/v0512_oracles.py`, any `cases*.json` or probe
result; do not open `K:\Meu Drive\Pessoal\Segurança`. This is the last round: by the maintainer's
rule, if it is not `SURVIVED`, the work stops and goes to the maintainer.

Your round 2 was `REFUTED` (blocking: 1, 2, 6). What changed (read the files):

1. **State.** F2 and U1 of C05, C06 and C07 assert `state == "computed"` (kind `equal`; the probe
   requires a text equal to it). C07's F3 empty-metrics exclusion names its legacy unavailable
   state. (`tools/m227_expect.py`, `classify`.)
2. **Baseline ties and cancellation.** `baseline_variants` enumerates every subset of the
   cadences on d(t,0) = T (one mask each, at most 8); each mask gets its own cells and its own
   bin DP with free-edge enumeration. `bin_extremes` centres the flux on the baseline mean before
   the bin sums. Every bound is the envelope over all variants (`noise_laws` in each case of the
   manifest is now their envelope and count). Please recompute C05's and C06/C07's primary MES
   lower bound at cell 0 against your 16-mask values (2,240,477.13 and 5,821.8481).
   - **The family error bound** counts only the 69 checks with a stated tail and the AF1
     selection (`family_error_bound`); the five legacy fit tolerances are named outside it.
3. **2T** is tested on the grid's geometry (8 steps, relative margin 1e-9).
6. **The order proof.** The manifest and its README now live in
   `docs/validation/v0.5.13/manifests/` (`m227-manifest.json`, `m227-manifest-README.md`).
   - A binding record, `manifests/m227-binding.json`, is written by `tools/m227_bind.py` (unit
     `m227-bind`). It runs after the code push and binds:
     - the manifest's SHA-256;
     - the pushed source commit;
     - the identity hashes;
     - the commands;
     - the case and test IDs;
     - the strict xfails;
     - the approval trigger.
   - The evidence commit holds only those three files.
   - `units/m227-probe.json` names the binding in `order_proof`, and sets
     `PYTEST_ADDOPTS=-o xfail_strict=true`.
   - `tools/m227_probe.py` refuses unless:
     - its argument is a #218 comment URL;
     - every bound hash matches;
     - HEAD descends from the source commit.

     It decides `pass` only if every frozen ID occurs once, with the probe's class name, all
     pass, the suite totals agree and pytest exits 0.
7. **The schema audit** checks that every published value is a type token and lists each
   unexplained segment with its full paths (`step2/schema-audit.json`).

Current outputs: `manifests/m227-manifest.json` (183 assertions), `step2/complete.json`,
`step2/collect.json` (183 IDs; 0 of 5,368 in the default collection), `step2/schema-audit.json`.
The binding does not exist yet: it is written after the code push, so review `m227_bind.py`.

## Questions
1. Are round 2's blocking findings 1, 2 and 6 resolved? Recompute the bounds you checked.
2. Is anything still blocking the pre-registration (the manifest push with `CI: order-proof`)?

## Answer
One verdict (`SURVIVED`, `WEAKENED` or `REFUTED`), then numbered findings with file and line,
evidence, the exact fix, and whether each blocks. Short.
