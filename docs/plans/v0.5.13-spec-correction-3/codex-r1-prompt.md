# Codex review, round 1 of up to 3: specification correction 3, a weight cap in F1's noise estimator (#218, AT2)

This is a fresh conversation. You are a read-only reviewer:
- do not edit any file;
- do not run anything that writes or uses the network;
- do not open `K:\Meu Drive\Pessoal\Segurança` or any Drive path.

This is a rule change, so it is reviewed strictly.

## Read
- **The draft:** `docs\plans\v0.5.13-spec-correction-3.md`.
- **The estimator it corrects:**
  - `docs\plans\v0.5.12-spec-correction-2-r1.md` (sections 3, 4 and 7);
  - its code, `src\refute\packs\tess\screen_d5.py`: `_noise_f1`, `_f1_box` and `_noise`.
- **The results cited:**
  - `docs\validation\v0.5.13\step3\s3-result-s.json`;
  - `docs\validation\v0.5.13\step3\part-s-diagnosis.md`;
  - `docs\validation\v0.5.12\step4\explore-candidate3.json`.
- **The recipes:** `docs\validation\v0.5.12\step1\m1_common.py` (`geometry`, `sigmas`).
- **The charter:** `docs\plans\v0.5.13-charter.md`: step 3 (lines 129 to 157) and "Stops".
- **The test that would change:** `tests\test_v0512_correction2.py`.

## The maintainer's decision AT2, as given (Portuguese)
> AT2. A CORREÇÃO DO F1 (caminho do charter). Redija a correção datada da especificação, sem aplicar:
> - a causa provável, do diagnóstico do AS4 (o peso de uma cadência da base domina s2 e o termo vermelho), rotulada como hipótese;
> - a mudança proposta no estimador de ruído, com a justificativa e as fontes (por exemplo, um piso de erro ou um teto de peso relativo); escolha a forma mais simples que se apoie na literatura, e diga as alternativas que descartou e por quê;
> - TODOS os resultados conhecidos: a parte S por célula, o diagnóstico, o registro exploratório da v0.5.12, e a emenda 6 rev3;
> - a nova medição: as MESMAS 10 células, os MESMOS limites (19 de 3.000 e 281 de 300) e a mesma regra de decisão, em sementes novas e disjuntas das já usadas; nenhum limiar muda;
> - os testes que virão antes do código, descritos (sem escrevê-los ainda).
>
> Até 3 rodadas de Codex. Commite como proposta e PARE com o SHA-256.

## Questions
1. **Does the cap remove the failure mechanism?** Is a cap at `100 · median_b(w)` on the baseline weights, applied to `m_b`, `s²`, the bin means and weights, `B`, `μ̄`, `Q₀` and `C`, likely to remove B6's anchoring? Is the arithmetic of section 5 right?
2. **Identity outside B6.** For U, S9.5, P2.4, P9.5, T2 and T6, is the claim of bit-identity exact under the code as written (`_wmean`, sums, the guards)? Could a `min` with a value no weight reaches change any float operation?
3. **Is it the simplest literature-backed form?** Are the five alternatives fairly set aside? Is any source misquoted or misattributed?
4. **Known results.** Are they complete and equal to the records (per-cell counts, the v0.5.12 rows, commits)? Is anything selective?
5. **The new measurement.** Does it keep the same 10 cells, limits and rule? Are the seeds disjoint? Are open choices A (B6's white-only regression) and B (tests with old expected values) framed correctly, and is anything else left undefined?
6. **Tests before code.** Are the eight described tests sufficient and checkable? Is anything missing?
7. **Anything that would let the result be tuned to pass**, or any loophole in the order: adoption, tests, source, CI, measurement.

## Answer
- One verdict: `SURVIVED`, `WEAKENED` or `REFUTED`.
- Then numbered findings, each with file and line, the evidence and the exact fix. Say for each whether it blocks.
- Short.
