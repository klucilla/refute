VERDICT: NOT APPROVABLE

O charter tem **145 linhas**. A pergunta, os três stops, as seis escolhas de abertura, as revisões independentes e o escopo excluído estão definidos. Só C1–C3 recebem vereditos sobre o artigo. C4 e C5 são diagnósticos, C5 depende de `check1/`, e o texto não classifica as estrelas.

## Achados

1. **BLOCKING · `charter`** · [Critérios 1–5](</C:/Projetos/refute/.cache/fa/codex-fb/docs/plans/v0.5.22-charter.md:75>). O critério 2 deixa sem desfecho a tentativa sem saída quando o rerun é inelegível e pode registrar como `not run` um diagnóstico já executado. O critério 3 não explicita o registro e o trabalho permitido quando falta um veredito, e o 4 não distingue uma ausência esperada de uma execução omitida. **Correção mínima:** declarar esses desfechos, preservar resultados independentes e registrar motivo, cobertura e o que ainda pode rodar em cada falha. [Process diet 2, regra de critérios](</C:/Projetos/refute/.cache/fa/codex-fb/CLAUDE.md:98>)

2. **BLOCKING · `charter`** · [Caps](</C:/Projetos/refute/.cache/fa/codex-fb/docs/plans/v0.5.22-charter.md:61>). “A cap is raised” permite ler a autorização de uma linha como aplicável ao teto de Codex e ao prazo de sete dias. **Correção mínima:** limitar essa frase aos tetos de recursos e manter o prazo sob a regra do `ROADMAP.md`. A ausência de quota para dry runs está correta. [Regra do prazo](</C:/Projetos/refute/.cache/fa/codex-fb/ROADMAP.md:51>)

3. **SHOULD · `charter`** · [Escopo](</C:/Projetos/refute/.cache/fa/codex-fb/docs/plans/v0.5.22-charter.md:29>) e [execução hospedada](</C:/Projetos/refute/.cache/fa/codex-fb/docs/plans/v0.5.22-charter.md:53>). C1 também recalcula valores a partir de insumos impressos. C2 precisa comportar as seis partes executadas diretamente. “Network installs only” e “only the comparator’s outputs and hashes” deixam implícitos os downloads verificados e a proveniência que o lock-spec inclui. **Correção mínima:** explicitar essas entradas, a execução offline e o conteúdo autorizado do pacote. [Checker do autor](</C:/Projetos/refute/.cache/fa/codex-fb/author/check_paper_numbers.py:95>)

4. **SHOULD · `lock detail`** · [C3 e tabela de disposição](</C:/Projetos/refute/.cache/fa/codex-fb/docs/plans/v0.5.22-lock-spec.md:101>). A chave é `["elbadry/dedup"]["by_bodies"]`. A tabela diz cinco valores para duas contagens e quatro classes, e suas regras de cobertura zero e defeito demonstrado podem se sobrepor. **Correção mínima:** corrigir a chave, definir a unidade de cobertura e fixar a precedência por claim. [Checker do autor](</C:/Projetos/refute/.cache/fa/codex-fb/author/check_paper_numbers.py:56>)

5. **SHOULD · `lock detail`** · [Fronteira de confiança e embargo](</C:/Projetos/refute/.cache/fa/codex-fb/docs/plans/v0.5.22-lock-spec.md:173>). O comparador recebe o scratch e o bundle, mas C1 e C2 também precisam da árvore publicada intacta. Códigos de saída públicos podem antecipar falhas sob embargo. **Correção mínima:** montar a referência verificada separadamente, em modo somente leitura, e guardar códigos de saída científicos no pacote selado.

## Cinco bloqueios da FA

| FA | Status |
|---|---|
| 1. Regeneração de C2 | **closed in design, detail open in the lock-spec** |
| 2. Disposição por claim | **open**. Ainda há casos com desfechos concorrentes ou sem desfecho. |
| 3. Fronteira de confiança | **open**. Falta proteger a referência publicada usada na comparação. |
| 4. Embargo e gate | **closed in design, detail open in the lock-spec** |
| 5. Tentativas e CI | **closed**. A quota incide nas tentativas científicas e comporta a bateria de C4. |

## Dois jobs no GitHub Actions

**A premissa sobre o artefato está correta.** Qualquer conta autenticada com acesso de leitura pode baixá-lo. No repositório público, isso inclui leitores externos. Os jobs nos runners Ubuntu hospedados usam VMs novas, então o segundo job precisa de um mecanismo de transferência. [Download de artefatos](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/download-workflow-artifacts), [Runners hospedados](https://docs.github.com/en/actions/concepts/runners/github-hosted-runners)

**Dois jobs são possíveis sem segredo de repositório se o primeiro reduzir os dados.** Um passo confiável e isolado lê o bruto no primeiro job e passa ao segundo apenas evidência derivada permitida, via `needs` e job outputs. O limite é 1 MB por job, e a documentação não estabelece esse canal como armazenamento confidencial. Se o próprio comparador precisa ler o bruto integralmente, o desenho de dois contêineres no mesmo job preserva essa exigência com `permissions: {}`. A divergência de “another job” fica para decisão explícita no lock. [GitHub Actions, job outputs](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#jobsjob_idoutputs)

