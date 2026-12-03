# v0.5.19 block DE: Codex package round 2 (budget round 5 of 20), verification of round 1's fixes

Read only; do not modify any file. The working folder is now a clean checkout of
`5a7098afa37b185080531fd5e600ecc5ef800174`, which changes only
`docs/plans/v0.5.19-freeze-review/prompt.md` and `MANIFEST.json` from `9d9cb448` (see
`git diff 9d9cb448 5a7098af`). I applied your five findings:

1. `DECIDE-224.md` removed from the manifest and the input list; the formulas' bullet now ends
   "the scale multiplied by 5 in Manifest R's red control;" (the harness's choice is no longer named
   there); your derivation-first paragraph replaces the old one, with the file paths added.
2. Your answer paragraph replaces the old one, verbatim.
3. "Inspect the listed tests as source. Keep the review static." replaces the test-execution
   sentence; `detrend.py`, `params.py`, `types.py`, `synthetic.py` added (computed from the blobs;
   they equal your values).
4. Manifest R: hash all bytes, inspect lines 1 to 182 only (I checked: `stars` starts at line 183
   and is the last field; the 182 lines are 9,046 bytes).
5. "The two earlier rounds left #224 unmet."; the adviser-only handoff text goes into the stored
   record of these rounds (outside the package, so the reviewer does not read it), not into the
   prompt.

Check that each fix is applied faithfully, that the manifest now matches (24 files at `77ab38a7`
and `5a7098af`; the prompt entry equals the prompt at `5a7098af`), that nothing new is wrong or
inconsistent in the prompt (for example the question 3 harness item still lists "the σ_ref
estimator"; the Context and inputs sections), and that the package is faithful to the charter,
OPEN-V0519 item 3(a) and SRC-V0519 item 2 as quoted in round 1.

Answer: `APPROVABLE` or `FIX_REQUIRED` on the first line, then numbered findings with the exact
replacement text. Be concise.
