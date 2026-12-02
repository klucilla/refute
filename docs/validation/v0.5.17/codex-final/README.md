# v0.5.17 the round's final Codex review (Working mode, item 2; outside the round budget)

Labels: `exploratory`, `method_status: not_validated`. Block CT (#218; OPEN-V0517).

| | |
| --- | --- |
| Reviewed | `224bce9d1dfa8456f2ea8178827b3a8173227360` (the round's commits `10141c1c..224bce9d`), in a clean detached checkout under `.cache/v0517/` |
| Prompt | [`prompt.md`](prompt.md), 1,483 bytes, SHA-256 `722cbd85c9412284ec076bdaf588b9f20cb36d7c5ec45ffcb4e5619f65cf03c7` |
| Answer, unchanged | [`answer.md`](answer.md), 3,514 bytes, SHA-256 `18bd6d2d302c4c5b93c3d94c6dbe18cd4a420a18054cf91cb855c2627e0921b8` (its links point into that temporary checkout) |
| Model | read-only sandbox, CPUs 8 to 31 (`codex_affinity.ps1 -Workdir`) |
| Thread | `01a23460-abbd-7132-b47f-c08e631eb0e7` (new) |
| Usage | 1,051,029 input tokens (963,072 cached), 7,911 output tokens (1,866 reasoning) |
| Verdict | `FIX_REQUIRED`, on the gate specification's text only; the binding chain (seqs 3 to 8, single attempts, the derivation pushed before the verification, 1,779.1 job CPU-s), the selection of G = 100 and the tool history verified |

**Applied** in `docs/plans/v0.5.17-gates-spec.md`, corrected in place (a working record; errata
log): the verification table regenerated from `verify.json` at four decimals (Codex named three
entries; the regeneration corrected every rounded value); the d2f sentence in Codex's words; the
proposed correction's slot IDs, R-a's injection, lost rows in the red gate, zero assessed rows
`INCONCLUSIVE`, coverage per gated arm; the charter's adoption conditions stated in full. No number
of a result, threshold or decision changes.
