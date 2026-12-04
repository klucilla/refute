# Record: the v0.5.19 blind review of pool rule amendment 1 and charter amendment 1 (2026-12-04)

- **What:** the blind review that SOURCE-V0519 (#218, comment 7398690642), item 2, authorizes:
  one fresh read-only review of pool rule amendment 1 (through its reviewer copy
  [`amendment-blind.md`](amendment-blind.md)) and of charter amendment 1
  (`docs/plans/v0.5.19-charter-amendment-1.md`), covering both texts as AMENDPREP-V0519
  (#218, comment 7409573501), item 4, asks. Run by the maintainer's adviser.
- **Model:** Fable, `claude-fable-5-2`; about 260,000 tokens (as APPLY-V0519, #218 comment
  7410725904, item 1, states; cap 400,000). **Thread ID:** unavailable to the agent (the session
  was the adviser's); the maintainer may add it.
- **How it ran:** on the package exported from `9a5979c5d0cb9409231e19c3f60a2abf322c3f5f` into an
  empty directory (the `git archive` command of [`prompt.md`](prompt.md)). Static: no internet,
  no test run; only the files of the manifest, all checked by the adviser before the session and
  by the reviewer (the answer's last section: 16 files, sizes and SHA-256 matching the manifest).
- **The prompt:** [`prompt.md`](prompt.md), 6,727 bytes, SHA-256
  `5c423c663ac0e8adc8d10ef162ff00ead2d2b4276f65544493fe60ae26b0dd23`, with
  [`MANIFEST.json`](MANIFEST.json), 3,300 bytes, SHA-256
  `0ffe62725f3c1f3f2ddba080079fc8b93affcd8d1d92eb4a847bc2fc8b5c4329` (both as at `9a5979c5`;
  the manifest is regenerated after the changes of APPLY-V0519, so its later bytes differ).
- **The answer:** [`answer.md`](answer.md), stored unchanged, 26,094 bytes, SHA-256
  `2e3264607971202834faba0752c78cf54db1e936e79bedaccd6eff53bad054bc`, copied byte for byte from
  `.cache/amend0519/answer.md` by `docs/validation/v0.5.12/tools/store_file.py` (SHA-256 checked
  against APPLY-V0519 item 1 before the copy, and on both files after it). A Portuguese
  translation for the maintainer is [`answer.pt-BR.md`](answer.pt-BR.md); the English original
  prevails.
- **Its verdict:** `APPROVABLE_WITH_CHANGES`: one blocking finding (B1: limit 1 must also declare
  a wrong zero answer and a late filter match), nine non-blocking (N1 to N9), no number changed.
- **What the maintainer decided** (APPLY-V0519, stored in
  `docs/validation/v0.5.19/lock/sources/apply-v0519.json`): item 2, apply B1, N1, N2, N4, N5, N7,
  N8 and N9 verbatim to the authoritative amendment and the reviewer copy, and recompute both
  SHA-256 values in charter amendment 1; item 3, N3 accepted as written (external statements are
  not evidence in either direction; `t_obs_release` stays the required supporting condition);
  item 4, N6: one sentence added to the change block (an incomplete answer may be repeated within
  the locked window and retry limit; a complete, verified answer is final), checked by Codex,
  with no second blind review; item 5, the two runner findings of Codex lock round 12 are fixed;
  item 6, Codex rounds 18 to 20 at most, then the stop for adoption.
- **What it is:** a language-model review: exploratory, not a verdict of Refute's deterministic
  code. Adoption of pool rule amendment 1 and approval of charter amendment 1 are the maintainer's,
  each citing a commit SHA.
