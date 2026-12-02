# Record: the v0.5.17 rule freeze review (2026-12-02)

- **What:** the rule freeze review of the charter's §6 on two exact texts, the gate rule
  (`docs/plans/v0.5.17-gates-spec.md`, §5) and the pool rule (`docs/plans/v0.5.17-pool-rule.md`,
  revision 2), authorized by OPEN-V0517 (#218, comment 7330288692), item 3(a), and run by the
  maintainer's adviser in one fresh read-only session.
- **Model:** Fable; about 294,000 tokens (as the maintainer's block CU states). **Thread ID:**
  unavailable to the agent (the session was the adviser's); the charter's §6 asks it to be stored,
  so the maintainer may add it.
- **The commit reviewed:** `fd470affae7af429d30afbcaa186e191df3f93a3`; the reviewer checked the
  SHA-256 of all 25 manifest files before reading.
- **The prompt:** [`prompt.md`](prompt.md), 4,281 bytes, SHA-256
  `f80d1696197565610ec349f67ba2b52456b55781db1dc49c6862e480b4f2f983`, with
  [`MANIFEST.json`](MANIFEST.json), 4,160 bytes, SHA-256
  `c1517df4044fe30631b17b0d4281c9ab96663eb382bf7657b96b0342abf04365`.
- **The answer:** [`answer.md`](answer.md), stored unchanged, 13,078 bytes, SHA-256
  `0388b016b795358b286c600163582bd4734f317c1d93d1dbe3781990445d5e57`. All three files were copied
  byte for byte from `.cache/v0517/freeze-review/`, their SHA-256 checked against the values block
  CU named (#218, comment 7339936754) before and after the copy. The answer is in English; no
  translation is needed.
- **Its verdicts:** `APPROVABLE_WITH_CHANGES` on the gate rule (blocking items 1 and 2) and on the
  pool rule (blocking items 3 and 4); the derivation and the selection of G = 100 judged sound; all
  four blocking items are wording; non-blocking items on both texts.
- **What it is:** a language-model review: exploratory, not a verdict of Refute's deterministic
  code. Nothing is adopted because of it; adoption needs both exit criteria, an `APPROVABLE` review
  of the exact texts, a `SURVIVED` gate or a `WEAKENED` gate with every issue tracked, and the
  maintainer's explicit final decision (the charter's §7).
- **Applied** under block CU, step 3, literally: blocking items 1 and 2 in the gate rule
  (`docs/plans/v0.5.17-gates-spec.md`, §5), blocking items 3 and 4 in the pool rule
  (`docs/plans/v0.5.17-pool-rule.md`, §§2 and 5), the seed sentence ("The seed is the SHA-256 of
  the lock commit's lowercase hex ID.") in the pool rule's §5, and the additions to the
  specification's limits paragraph in the reviewer's words (the a range, L, Gaussian contrasts,
  one 400-star pool, D = 2.00 weak in absolute terms, c_N and c_R as sample extremes, the selection
  of G = 100 not robust to a redraw, the current F1 failing these gates and correction 5 developed
  with the thresholds known). The only added words not the reviewer's are "Further limits: ".
  [`apply_check.py`](apply_check.py) rebuilds both rules from the reviewed commit and the answer's
  exact texts; its result, [`apply-check.json`](apply-check.json) (`ok: true`), shows that both
  rules equal the reconstructed texts after removing leading blockquote markers and `**` and
  collapsing whitespace. That comparison can miss changes to emphasis, indentation, paragraph
  breaks and quote boundaries; it takes the first match of each anchor (item 4's end phrase occurs
  twice in the answer; the selected span is the right one, as the round's Codex review confirmed
  by its own reconstruction and the raw diff). The rules' headers are unchanged; this record and
  the errata log carry the revision.
- **Not applied** (non-blocking, left to the confirmatory phase's lock and pre-registration, as
  the review places them): pinning `activity` and the reader by SHA-256, the TOI and EB input
  formats and retrieval wording, the TOI and target-list licence sentences, walk caps and resume.
- **The "Manifest R's sizing reference" check** (the reviewer did not read manifest R): in
  `docs/validation/v0.5.13/manifests/s3-manifest-r.json`, the `sizing` field defines the slot's
  reference SE = √(1/(W_odd + W_even) + σ_r²/N_eff), sets "mean depth = target x SE" with the targets
  of its `bands` (12.5, 22.5, 45), and says "a non-finite reference makes the slot non-evaluable".
  That SE is the σ_ref of the v0.5.16 D1 record (b = s × σ_ref, manifest R's bands), so the phrase
  holds. Two precisions: manifest R never uses the symbol σ_ref; and manifest R's own red arm added
  a different quantity, 5 √(1/W_odd + 1/W_even + σ_r² (1/N_eff,odd + 1/N_eff,even)) (its `arms` and
  `red_control_approximation`), so "R-a adding 2.00 × σ_ref" is v0.5.16's R-a, not manifest R's red
  arm. The applied text says R-a is that of the v0.5.16 charter and D1 record, which is consistent.
- **A note on the answer** (kept byte for byte): its line 22 says each S1 ratio enclosure in
  `check.json` lies in [3.99992, 4.00008]; that interval is slightly too narrow. All eight
  enclosures lie within [3.99991, 4.00009] (lowest 3.9999174, highest 4.0000826), so attainment
  still holds (the round's Codex review, `docs/validation/v0.5.17/codex-cu/`).
- **An open wording finding** (the same review): §5 of the pool rule, as applied, asks the lock to
  "fix the literal seed" while the reviewer's sentence derives the seed from the lock commit's ID.
  Not changed here, so that the texts stay the reviewed ones; the report lists Codex's proposed
  correction for the maintainer.
