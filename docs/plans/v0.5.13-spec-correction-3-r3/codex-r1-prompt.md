# Codex, one round: is the diff from revision 2 to revision 3 only what AV3 allows?

You are a read-only reviewer in the Refute repository (current directory). Do not modify any
file. Do not open anything under `K:\Meu Drive\Pessoal\Segurança`.

## The maintainer's decision (AV3, #218, comment 7249436350; translated from Portuguese)

> Write revision 3 of correction 3 (revision 2 is not edited) that changes ONLY this:
> - it adds to the list of known results the result of the AV1 check, by cell;
> - it records the decisions A′ and B of AV2.
> One Codex round that checks that the diff between revision 2 and revision 3 contains only that.

The decisions of AV2 (translated):

> - A′: the choice A1 (declaring it a limit) also applies to the other six families.
> - B: #227's record is not edited, because it holds for v0.5.12's code. Every F1 assertion of
>   #227's manifest whose value the correction changes is derived again, by the corrected
>   specification, with the same independent generator (without reading src/ or the oracle), as
>   part of the tests that come before the code; the corrected code must pass them. Those the
>   correction does not change stay as they are and must pass too. A failure in them STOPS the
>   work before the new measurement.

## The files

- Revision 2 (not edited): `docs/plans/v0.5.13-spec-correction-3-r2.md`.
- Revision 3: `docs/plans/v0.5.13-spec-correction-3-r3.md`.
- The diff: `docs/plans/v0.5.13-spec-correction-3-r3/diff-from-r2.patch` (`git diff --no-index`).
- The AV1 check's record: `docs/validation/v0.5.13/step3/av1-check.json` (the table of revision 3,
  section 1, must match it); its tools `docs/validation/v0.5.13/tools/av1_check.py` and
  `av1_rules.py`.
- #227's generator: `docs/validation/v0.5.13/tools/m227_expect.py`.

## What to check

1. Every hunk of the diff belongs to one of: (a) the AV1 result added to section 1's known
   results (including the "Not done" bullet that said no rule had run); (b) the record of
   decision A′; (c) the record of decision B, and the places of revision 2 that named the open
   decision B (section 6, the CPU table of section 7, test 9 of section 8); (d) the identity of
   revision 3 (the title and the header saying what it changes). Name any hunk outside these.
2. The AV1 numbers in revision 3 (per cell: null and red-control fails under rule 2 and the
   current F1, not_assessed, median sigma_r; the counts where the shift mean exceeds R_0; CPU)
   equal `av1-check.json`, rounded as written.
3. Decisions A′ and B are recorded faithfully: nothing added that the maintainer did not decide,
   and nothing of them left out. Say if a consequential edit goes beyond what recording them
   needs, or if a place that still treats A′ or B as open was missed.
4. Nothing else of revision 2's rules, bounds, tests or measurement changed.

Answer in English, briefly: a verdict `SURVIVED`, `WEAKENED` or `REFUTED` on "the diff contains
only what AV3 allows, faithfully", then numbered findings, each marked blocking or non-blocking,
with the line of revision 3.
