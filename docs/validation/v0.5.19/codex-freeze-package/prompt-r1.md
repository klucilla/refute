# v0.5.19 block DE: Codex review of the rule freeze review package (budget round 4 of 20)

You are a read-only reviewer for Refute (`CLAUDE.md`). Do not modify any file. The working folder is a
clean checkout of `main` at `9d9cb448f244a15e623cb91faa07e1f8a626d180`. That commit adds only
`docs/plans/v0.5.19-freeze-review/prompt.md` and `docs/plans/v0.5.19-freeze-review/MANIFEST.json`
on top of `77ab38a78595073297c3cfb8596dda42fa3168c8`, the first commit in `src/` (the correction 5
port, approved as SRC-V0519). The package is the prompt that the maintainer's adviser will give to
one fresh read-only Fable session (the blind rule freeze review). You do not choose anything the
reviewer chooses (Path, option, σ_ref, the weighing of §4's points); you check the package.

The approvals, quoted verbatim from #218 (you cannot read GitHub):

OPEN-V0519 (comment 7379077007), item 3: "Under §8 I authorize, each run by the adviser on a clean
pushed SHA, read-only, at most 400,000 tokens each (about 300,000 expected): (a) one fresh Fable
freeze review (claude-fable-5-2) of §3's texts and §4's options, which chooses the Path and option
and weighs §4's three points; (b) one fresh Fable gate session at the end, with the gate protocol
and the phase name only. A second session of either needs a new authorization."

SRC-V0519 (comment 7381436630), item 2: "After the push, the freeze review authorized in OPEN-V0519
item 3(a) runs on the clean pushed SHA. Its package (prompt and manifest, as for v0.5.17) is
prepared, committed and checked by Codex before the adviser runs it. It must ask the reviewer to
settle sigma_ref (contrast scale or se_common) from the v0.5.17 derivation's own definition
(sim17.py, d2_sim.py, the D1 record), and never from which reading would let a gate pass; the
reading it settles binds, whatever it implies for the red gate."

The maintainer's block instruction adds: reviewer blind to deliberations (no Codex rounds), only the
listed files, no data, answer in English, the vocabulary APPROVABLE / APPROVABLE_WITH_CHANGES /
NOT_APPROVABLE with the exact text of any change; it reviews the charter's §3 frozen texts, the port
(the src commit, the oracle, the equivalence tests), the harness; chooses the Path (1 or 2) and the
intermediate-class option; weighs §4's three points without changing a number; decides σ_ref; the
points with no natural test (non-finite h, the spectral guard, non-positive V) are included; at most
400,000 tokens. The model is `docs/plans/v0.5.17-freeze-review/prompt.md` and `MANIFEST.json`.

## Check

1. **Fidelity.** Is `prompt.md` faithful to the charter (`docs/plans/v0.5.19-charter.md`, §§3, 4, 5,
   6.3, 8, 11), to the two approvals above and to the block instruction? Does it ask everything they
   require and nothing they do not authorize (for example, does it let the reviewer change a number,
   or choose anything beyond Path, option and σ_ref)? Is any statement in its Context section wrong?
2. **Neutrality on σ_ref and the Path.** The prompt names both σ_ref candidates with their formulas
   and points the reviewer to the derivation's definitions. Check the two formulas against
   `docs/validation/v0.5.13/tools/s3_panel.py` (`reference_terms`, `slot_depths`) and the harness's
   `sigma_ref`. Is the wording neutral (no hint of the answer, no gate effect named)? Two things are
   deliberately not listed, and I ask whether that is right:
   - `docs/plans/v0.5.17-freeze-review/RECORD.md` (a deliberation record of the v0.5.17 freeze
     review; lines 47 to 55 say that Manifest R's SE, sqrt(1/(W_odd+W_even) + σ_r²/N_eff), "is the
     σ_ref of the v0.5.16 D1 record"), and the v0.5.17 freeze review's `answer.md`;
   - the v0.5.18 D1 record and `sim18.py` (later than the v0.5.17 derivation SRC-V0519 names).
   The v0.5.16 D1 record and charter are listed because the v0.5.17 D1 record builds on them. Is the
   source list the right one for "the v0.5.17 derivation's own definition", and is it balanced?
   (`docs/validation/v0.5.17/tools/sim17.py` changed after the v0.5.17 freeze review, in comments
   only, at `5bcbe1f0`; the manifest hashes the file at `77ab38a7`.)
3. **The manifest.** Does `MANIFEST.json` match: each listed file's bytes and SHA-256 equal the blob
   at `77ab38a7` and at `9d9cb448` (for example `git cat-file -s` and
   `git show <commit>:<path> | sha256sum`, read only), and the prompt's entry equals
   `docs/plans/v0.5.19-freeze-review/prompt.md` at `9d9cb448`? Is any file the review needs missing
   (for example a module the listed code imports and the reviewer must read to answer), or any listed
   file unnecessary?
4. **Manifest R's size.** The manifest file is 3,108,298 bytes, mostly its `stars` field (per-star
   records of an earlier phase). The prompt tells the reviewer to read only its other top-level
   fields. Is that sufficient and safe for question 1 (geometry and sizing), and for the 400,000
   token budget overall (21 files, 3,691,886 bytes)?
5. **The answer format** and anything the adviser needs to run it (the checkout, the order of
   checks, where the answer is stored).

## Answer

A verdict on the first line, `APPROVABLE` or `FIX_REQUIRED`; then numbered findings, each with file
and line, blocking or not, and the exact replacement text. Be concise.
