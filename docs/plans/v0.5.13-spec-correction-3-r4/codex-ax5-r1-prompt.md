# Codex, AX5 round 1 of up to 3: the exact src/ diff of correction 3, revision 4

You are a read-only reviewer in the Refute repository (current directory). Do not modify any
file. Do not open anything under `K:\Meu Drive\Pessoal\Segurança`. You have no network.

## The decision (AX5, #218, block AX; translated)

> PREPARE THE src/ DIFF (screen_d5.py, rules 1 and 2), WITHOUT COMMITTING: apply it in a working
> tree and run the whole suite by JUnit: the IDs listed in AX4 pass, no other changes, none
> excluded; store the exact diff in docs/plans/v0.5.13-spec-correction-3-r4/src-diff-proposed.patch
> with its SHA-256; up to 3 Codex rounds on the exact diff; do not commit to src/. STOP (stop 3).

## The diff

`docs/plans/v0.5.13-spec-correction-3-r4/src-diff-proposed.patch` (SHA-256
992a16dd3567f35f34cb901ae14ddf9ed78af5384c6c6c3c7ca233d805c8be50). It is applied, uncommitted,
in the working tree's `src/refute/packs/tess/screen_d5.py`; HEAD (8e2fcc03) holds the pushed
tests.

## The rules and the tests

- Revision 4 (adopted): `docs/plans/v0.5.13-spec-correction-3-r4.md`, section 4 (rules 1 and 2,
  guards, reasons, recorded metrics, the record's form; "the screen record carries this
  correction's SHA-256 under spec_correction_3_sha256"), section 6 (what changes), section 8 (the
  tests); the correction file `correction-2026-11-29.md`.
- The tests and their contract on `screen_d5` (`_noise_f1`'s fourth item, `_red_grid`):
  `tests/test_v0513_sc3.py` (docstring); the oracle `tests/v0513_sc3_oracle.py`; the goldens
  `tests/v0513_sc3_goldens.json`.

## What was run

With the diff applied, the F1 test files (`tests/test_v0513_sc3.py`, `test_v0511_screen.py`,
`test_v0512_correction2.py`, `test_v0513_av1_check.py`, `test_v0512_223_cases.py`,
`test_v0513_m227_schema_guard.py`, `test_v0513_s3_screen.py`, `test_v0513_s3_gate.py`,
`test_v0513_au3_diag.py`): 188 passed, 0 failed (`.cache/v0513/junit-ax5-f1.xml`); before the
code the same files gave exactly the 34 listed failures. The whole suite was NOT run locally: its
CPU projection (about 10,000 to 15,000 CPU-s, from CI's shard times) is above most of the block's
free budget, and is the maintainer's choice.

## What to review

1. Does the diff implement rules 1 and 2 exactly as revision 4 states (the cap and its median,
   the capped weights' scope, the four grids from the minimum of the valid times, negative
   indices, the guards and the one changed reason, clipping once, the recorded metrics only on
   assessed records), and nothing else?
2. Bit identity where the rules do not act: does grid 0 keep correction 2's arithmetic and order
   (test 1)? Does `s2`/`m_b` stay identical when no weight is capped?
3. Is `_noise` untouched, `_noise_f1` called only by `_f1_box`, and the record's form right (the
   invalid-index path now carries coverage and `dropped`/`valid`)?
4. Any other caller or consumer in `src/`, `tests/` or `docs/validation/**/tools` that the new
   fourth return value or the new record keys could break (the whole suite was not run)?
5. Numerical safety: overflow in `_kish` or the cap, empty arrays, `np.median` on the baseline.

Answer briefly in English: `SURVIVED`, `WEAKENED` or `REFUTED`, then numbered findings, each
blocking or not, with file and line.
