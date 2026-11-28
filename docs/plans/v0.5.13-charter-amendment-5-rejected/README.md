# v0.5.13 charter, amendment 5 (gh calls charged by measured bytes): REJECTED

> **Rejected by the maintainer's decision Z1** (#218, block Z, recorded at comment 7240693978).
> Kept here as a record only; nothing in it applies. The meter it asks for is not built.
>
> **Labels:** `exploratory`, `method_status: not_validated`.

## The decision

The maintainer's words (Z1, in Portuguese): "Emenda 5 (medidor de bytes do gh): REJEITADA. Não
construa o medidor. Guarde o rascunho e a rodada do Codex como registro (rejeitado, com o motivo:
custo de processo desproporcional a um problema de contabilidade; a estimativa fixa só erra para
mais)."

**The reason, in English:** building and calibrating an independent ingress meter costs more process
than an accounting problem is worth, and the fixed estimate of 5 MB per `gh` call only errs upward.

**What follows from it:** each `gh` call stays charged its declared estimate. The download ceiling
is the subject of amendment 5b, proposed separately under decision Z2.

## The files

Each file is a byte-for-byte copy made by the meter's unit `store-file`; the SHA-256 is the one the
unit read before and after the copy.

| File | What it is | Bytes | SHA-256 |
| --- | --- | --- | --- |
| [`codex-r1-prompt.md`](codex-r1-prompt.md) | the prompt of Codex's single round (block Y, item Y3) | 2,499 | `24da05faf91c099c96e71b50f9a1be7cb8340f533d3f547b18eba84df9ad13da` |
| [`codex-r1-answer.md`](codex-r1-answer.md) | Codex's answer: `REFUTED`, five findings | 4,388 | `02e0cddd447e40b968bab15e8030ddbc63da8fb1ff348da446c29cb533bd940d` |
| [`amendment-5-draft-r2.md`](amendment-5-draft-r2.md) | the draft after the five findings were applied, as reported to the maintainer in block Y's stop (comment 7230962354) | 6,349 | `1f48aee370ad46f71253013890fb1eeb6d5ef517aef366c8fc0fb2301cdf9669` |
| [`amendment-5-draft-r1.md`](amendment-5-draft-r1.md) | see the note below | 6,349 | `1f48aee370ad46f71253013890fb1eeb6d5ef517aef366c8fc0fb2301cdf9669` |

**A note on the first draft.** The draft that Codex read in its round was revised in place in
`.cache/`, so its text before the round is not kept. The `.cache/` file named `amendment-5-r1-copy.md`
turned out to be a copy taken after the revision: `amendment-5-draft-r1.md` has the same bytes and
SHA-256 as `amendment-5-draft-r2.md`. It is kept, not deleted, because block Z allows no deletion
outside `.cache/`. The line numbers in Codex's answer refer to the first draft. Its proposals can be
read in the answer's replacement texts, and each one is applied in `amendment-5-draft-r2.md`.
