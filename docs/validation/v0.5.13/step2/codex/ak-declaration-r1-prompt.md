# Codex review, one round: the draft declaration of step 2 (#227), block AK

This is a fresh conversation. You are a read-only reviewer: do not edit any file, and do not run
anything that writes or uses the network. Do not open `K:\Meu Drive\Pessoal\Segurança`.
**Do not open `src/`, `tests/v0512_oracles.py` or any `cases*.json`.**

## Read
- **The draft:** `C:\Projetos\refute\docs\validation\v0.5.13\step2\declaration-draft.md`.
- **The pattern to follow:** `C:\Projetos\refute\ROADMAP.md`, the item "Step 1 is met (#226)",
  and the R1 label rule for #226.
- **The criterion:** `C:\Projetos\refute\docs\plans\v0.5.13-charter.md`, step 2 and "Part A's
  exit criteria" (criterion 2).
- **The evidence:**
  - `docs\validation\v0.5.13\step2\probe-result.json` and `probe-junit.xml`;
  - `docs\validation\v0.5.13\manifests\m227-binding.json` and `m227-manifest-README.md`;
  - `docs\validation\v0.5.13\order-proofs\83777666e3fdf741fee67f61a17cc45ba7ee424ec2c7d2b65b49b09b66564251.v2.json`;
  - `docs\validation\v0.5.13\manifests\m227-launch-threat-model.md`;
  - `docs\validation\v0.5.13\step2\plan-proposed-r2.md` (section 5, the declared limit);
  - `docs\validation\v0.5.13\step2\finding-spec-line-203.md`.

## The maintainer's requirements for the text (block AK3)
- "#227 met" by the charter's exit criterion 2: 183/183 in the final JUnit, the order proved by
  the push, no skip and no expected failure.
- A limits label holding at least:
  - the non-blind choice of fields and tolerances (V5 and the v0.5.12 gate review);
  - C04's secondary phase not asserted at one grid step (AF1), the secondary phase's coverage
    reduced to C03;
  - the two AI1 fixes without a new Codex review, their diff checked by the adviser;
  - reading A of the specification (AD1), with the finding on line 203.
- "method_status: not_validated" and "exploratory" where they belong.
- No word such as "confirmed" or "validated".

## Questions
1. Is every number, SHA, commit, run and path in the draft equal to the evidence?
2. Does the text meet each requirement above, and follow the V1 pattern?
3. Does the text claim anything the evidence does not support? Is any limit missing that the
   records show, for example: the 5 legacy fit tolerances outside the family error bound; the
   editable install's stale metadata; the launch's threat model?
4. Is any forbidden wording present?

## Answer
One verdict (`SURVIVED`, `WEAKENED` or `REFUTED`), then numbered findings with the exact
replacement text. Short.
