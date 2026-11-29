**SURVIVED**

Os quatro bloqueios da rodada 2 foram resolvidos. **A revisão cega pode seguir com autorização separada.** Restam ajustes de redação sem efeito sobre a regra.

1. **K — resolvido.** Os desvios máximos em relação a `2/3` conferem. `K = 4` é o menor que atende ao limite de 5%. Nenhum ajuste. [Linha 258](/C:/Projetos/refute/docs/plans/v0.5.13-spec-correction-3-r2.md:258)

2. **Guard e testes — resolvido.** O limite de `2^53`, o novo motivo e a transição `pass` → `not_assessed` estão especificados. **Ajuste não bloqueante:** no teste de índice inválido, usar épocas válidas e um índice inválido na grade 0 para exercitar o guard de caixas nos dois códigos. [Linha 196](/C:/Projetos/refute/docs/plans/v0.5.13-spec-correction-3-r2.md:196) · [Linha 509](/C:/Projetos/refute/docs/plans/v0.5.13-spec-correction-3-r2.md:509)

3. **S2 — resolvido.** A métrica do teto é obrigatória em `pass` e `fail`, e a retomada só executa lotes sem marcador nem registro. **Ajuste não bloqueante:** explicitar que um registro inválido interrompe a retomada mesmo sem marcador, como já faz o executor de S. [Linha 424](/C:/Projetos/refute/docs/plans/v0.5.13-spec-correction-3-r2.md:424) · [Linha 442](/C:/Projetos/refute/docs/plans/v0.5.13-spec-correction-3-r2.md:442) · [Executor de S](/C:/Projetos/refute/docs/validation/v0.5.13/tools/s3_synth.py:547)

4. **#227 — resolvido.** As seções 6 e 8 param diante de uma falha sob a asserção congelada. Valores alterados dentro do intervalo são listados, e o JUnit dos 183 IDs fica vinculado ao mesmo commit do CI completo. Nenhum ajuste. [Linha 386](/C:/Projetos/refute/docs/plans/v0.5.13-spec-correction-3-r2.md:386) · [Linha 520](/C:/Projetos/refute/docs/plans/v0.5.13-spec-correction-3-r2.md:520)

5. **Projeções e clipping — não bloqueia.** A tabela de AR(1) agora faz a comparação correta com a grade 0. **Ajuste:** nas linhas 233 e 396, atualizar a referência antiga à média bruta. Na linha 362, trocar “changes … on every input” por “may change … on assessed inputs”. Mesmo com aumento do termo vermelho após o clipping, `oe_box` pode permanecer zero se as médias ímpar e par forem iguais. [Linha 233](/C:/Projetos/refute/docs/plans/v0.5.13-spec-correction-3-r2.md:233) · [Linha 362](/C:/Projetos/refute/docs/plans/v0.5.13-spec-correction-3-r2.md:362) · [Linha 396](/C:/Projetos/refute/docs/plans/v0.5.13-spec-correction-3-r2.md:396)

6. **AU3 — resolvido.** A nota distingue corretamente a comparação da revisão cega do diagnóstico AU3, executado sem teto. As cinco substituições obrigatórias continuam literais. Nenhum ajuste. [Linha 313](/C:/Projetos/refute/docs/plans/v0.5.13-spec-correction-3-r2.md:313)

