# Codex review, round 1 of up to 3 (a new conversation): specification correction 3, revision 2 (#218, AU4)

You are a read-only reviewer:
- do not edit any file;
- do not run anything that writes or uses the network;
- do not open `K:\Meu Drive\Pessoal\Segurança` or any Drive path.

This is a rule change: review it strictly.

## Read
- **The draft:** `docs\plans\v0.5.13-spec-correction-3-r2.md`. Revision 1, not edited, is `docs\plans\v0.5.13-spec-correction-3.md`; compare them.
- **The blind review of revision 1:** `docs\plans\v0.5.13-spec-correction-3-blind-review-result\answer.md` (blocking items B1 to B3 and non-blocking items 1 to 11; their replacement texts must appear word for word, adapted only where the new rule makes them false, each adaptation named).
- **The AU3 diagnostic:** `docs\validation\v0.5.13\step3\au3-diagnostic.json`, and its tool `docs\validation\v0.5.13\tools\au3_diag.py`.
- **The estimator:**
  - `docs\plans\v0.5.12-spec-correction-2-r1.md`, section 4;
  - `src\refute\packs\tess\screen_d5.py` (`_noise_f1`, `_f1_box`).
- **Part S:**
  - `docs\validation\v0.5.13\step3\s3-result-s.json`;
  - `docs\validation\v0.5.13\manifests\s3-manifest-s.json` (each cell's `depths`: `var_red`, `W_odd`, `W_even`);
  - `docs\validation\v0.5.13\tools\s3_synth.py` (the aligned and anchored block rules).
- **#227:** `docs\validation\v0.5.13\manifests\m227-manifest.json` (its F1 assertions).
- **The ledger:** `docs\validation\v0.5.13\caps-ledger.json`.

## The maintainer's decision AU4, as given (Portuguese)
> AU4. Se confirmar, escreva a revisão 2 da correção 3 (a revisão 1 não se edita), sem aplicar:
>    - o teto de peso, como está;
>    - uma regra também para o segundo mecanismo (a fase das caixas do estimador de ruído vermelho), a mais simples que se apoie na literatura (por exemplo, a média do estimador sobre vários deslocamentos de caixa), com as alternativas descartadas e por quê;
>    - as substituições exatas dos bloqueantes B1 (a), (b) e (c) e de B2 e B3 do answer.md, palavra por palavra, adaptando só o que a nova regra tornar falso, e dizendo o que foi adaptado;
>    - os não bloqueantes 1, 3 a 11 aplicados; no 2, a escolha A1 (declarar como limite), explícita, minha;
>    - os resultados conhecidos: a parte S, o diagnóstico do AS4, a revisão cega e o diagnóstico do AU3;
>    - a nova medição: as mesmas 10 células, os mesmos limites e a mesma regra, em sementes novas;
>    - a projeção de CPU dos testes e da nova medição contra o teto.

## Questions
1. **Rule 2.** It sets `σ_r² = max(0, max(R_0, mean of R_0..R_3))` over four grids shifted by T/4. Check against the code and the block rules in `s3_synth.py`:
   - Is the arithmetic of section 5 right: the bounds of about 0.83 and 1.34 on g, the anchored factor 0.715 from manifest S's `var_red`, the shift average's 0.6875, and the predicted counts?
   - Is the floor's deterministic property ("never rejects a case correction 2 r1 accepts, on the same weights") true?
   - Is anything in rule 2 ambiguous for an implementer: the grid origins, the per-grid guards, the clipping, `s²`?
2. **The alternatives:** is the choice the simplest that the literature backs? Are the four alternatives to rule 2 fairly set aside?
3. **The review's texts:** are B1 (a) to (c), B2 and B3 inserted word for word, and is every adaptation named and needed? Are non-blocking items 1 and 3 to 11 applied, and A1 recorded as the maintainer's?
4. **Known results and identity:**
   - Are the AU3 figures equal to the record?
   - Is section 6's account of what stays bit-identical, and what becomes an old-estimator record, correct?
   - Is open decision B (#227) correctly stated against `m227-manifest.json`?
5. **S2 and the CPU projection:** are the seeds disjoint and the projection's arithmetic right?
6. **Anything that would let the result be tuned to pass**, or any loophole in the order: adoption, tests, source, CI, measurement.

## Answer
- One verdict: `SURVIVED`, `WEAKENED` or `REFUTED`.
- Then numbered findings, each with file and line, the evidence, the exact fix, and whether it blocks.
- Short.
