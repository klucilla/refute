# Codex, AX4 round 1 of up to 3: the tests before the code of correction 3, revision 4

You are a read-only reviewer in the Refute repository (current directory). Do not modify any
file. Do not open anything under `K:\Meu Drive\Pessoal\Segurança`. You have no network.

## The decision (AX4, #218, block AX; translated)

> THE TESTS BEFORE THE CODE, exactly as sections 6 and 8 of revision 4 describe:
> - tests 1 to 10, the tests' independent oracle (it reads neither src/ nor av1_rules.py) and the
>   stated tolerances;
> - B1's new generator (a copy of m227_expect.py changed only in its F1 noise law) and the new
>   manifest with the 16 assertions, without editing m227_expect.py or #227's manifest; if any
>   grid of a #227 fixture has fewer than 3 bins, STOP;
> - the goldens listing (test 9) before the code;
> - fixture and timing seeds disjoint from every recorded range and from S2's;
> - run locally through scripts/run_tests_affinity.ps1 and count from the JUnit: the failing IDs
>   must be exactly those section 6 (line 475 of revision 4) defines; any extra or missing
>   failure is a STOP;
> - up to 3 Codex rounds on the tests, the oracle and the generator; then push (CI is red by
>   design between the two pushes, as revision 4 says).

## The documents

- Revision 4 (adopted): `docs/plans/v0.5.13-spec-correction-3-r4.md`, sections 4, 6 and 8; its
  correction file `docs/plans/v0.5.13-spec-correction-3-r4/correction-2026-11-29.md`.
- Correction 2, revision 1: `docs/plans/v0.5.12-spec-correction-2-r1.md`, section 4.
- The current code: `src/refute/packs/tess/screen_d5.py` (unchanged in this block).

## What to review (the last commit on main and the ones before it in this block)

1. **The oracle** `tests/v0513_sc3_oracle.py`: does it implement rules 1 and 2, the guards and
   reasons, and the recorded metrics exactly as revision 4 states, independently of `src/`?
2. **The tests** `tests/test_v0513_sc3.py` against section 8, tests 1 to 10 (B4's three bullets
   included): is each test present, correct, and does each one test what the section says? Is the
   contract in its docstring (`_noise_f1`'s fourth item, `_red_grid`) a sound interface? Are the
   tolerances stated and sensible? Is any test vacuous or impossible to pass with a correct
   implementation?
3. **The goldens**: `tests/v0513_sc3_goldens.json` and the replaced tests in
   `tests/test_v0511_screen.py`, `tests/test_v0512_correction2.py` and
   `tests/test_v0513_av1_check.py`. Is the listing complete and found by a sound method (the swap
   plugin `tests/v0513_sc3_swap.py`)? Is each replacement "a test of the same case against an
   independent correction-3 oracle"? Is any test deselected, skipped or marked xfail?
4. **The expected failing IDs** `tests/v0513_sc3_expected_failing.json` (34) against section 6's
   rule (the union of the new tests that need the corrected code and the listed replaced tests).
   The local JUnit of the F1 test files gave exactly these 34 failing and 154 passing.
5. **B1's generator** `docs/validation/v0.5.13/tools/m227_sc3_expect.py` (its diff from
   `m227_expect.py`: `docs/plans/v0.5.13-spec-correction-3-r4/m227-sc3-expect.diff`), its writer
   `m227_sc3_write.py` and the new manifest `docs/validation/v0.5.13/manifests/m227-sc3-manifest.json`:
   changed only in the F1 noise law? Does it follow B1's text (each grid's Q0,j one component,
   the split of the tail, the upper bound the largest of the four grids', both readings of every
   tie on each grid's edges, the lower bound 0, the stop on fewer than 3 bins)?
6. **The seeds** `tests/v0513_sc3_seeds.py`, the capture `tests/v0513_sc3_golden.json` (tool
   `sc3_golden.py`) and the clipping seeds `tests/v0513_sc3_clip_seeds.json` (tool
   `sc3_clip_seeds.py`).

Answer briefly in English: `SURVIVED`, `WEAKENED` or `REFUTED`, then numbered findings, each
blocking or not, with file and line.
