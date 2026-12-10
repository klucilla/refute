## Resumo

**REFUTED.** A parada antes do lock seguiu a decisão registrada do mantenedor. Sem lock ou tentativa, os critérios 1, 2, 3 e 5 ficaram **NOT MET**, e C1 a C3 ficaram sem veredito científico. O censo exploratório cumpriu o critério 6 e registrou **362 de 715** fontes com associação única no TIC e produto SPOC de dois minutos. `lockprep-v0522-body.md:6`, `run-log.jsonl:3–5`, `v0.5.22-report.md:79–110`.

## Critérios de saída

A avaliação segue a [seção 5 da carta aprovada](/C:/Projetos/refute/.cache/fa/gcgate/docs/plans/v0.5.22-charter.md:66). A emenda 1 permaneceu em rascunho. `v0.5.22-charter-amendment-1.md:3–9`, `v0.5.22-report.md:22–23`.

| Critério | Status | Evidência |
|---|---|---|
| 1. Lock antes da primeira tentativa | **NOT MET** | A revisão de congelamento retornou `NOT APPROVABLE` com cinco bloqueios. A decisão aprovada previa encerrar a preparação nessas condições. `gb-freeze-answer.md:1–9`, `lockprep-v0522-body.md:6`, `run-log.jsonl:3`. |
| 2. Tentativa sob o lock, com saída completa e proveniência | **NOT MET** | A parada ocorreu antes de qualquer tentativa. O registro contém `lock_not_reached`. A fase ficou sem saída real, pacote ou registro selado de falha. `run-log.jsonl:1–5`, `v0.5.22-report.md:3–9, 81–83`. |
| 3. Veredito e cobertura para cada um de C1, C2 e C3 | **NOT MET** | Nenhum dos três foi executado. O relatório registra a ausência de vereditos e de cobertura. `v0.5.22-report.md:79–85`. |
| 4. Registro dos diagnósticos exploratórios C4 e C5 | **MET** | C4 ficou registrado como `not run` porque a tentativa do critério 2 não ocorreu. Para C5, prevalece `not assessed: artifact missing`, registrado na especificação pela ausência de `check1/` no commit fixado. O relatório precisa explicitar essa distinção. `v0.5.22-charter.md:79–82`, `v0.5.22-report.md:19–21, 83–86`, `c5_spec.json:2–4`. |
| 5. Entrega do resultado primeiro ao autor | **NOT MET** | A fase ficou sem resultado para entregar. O relatório registra que o aviso e o e-mail ficaram sem envio. `v0.5.22-charter.md:83–85`, `v0.5.22-report.md:87`. |
| 6. Censo registrado, com contagens versionadas | **MET** | O log contém entradas de antes e depois, com horários coerentes e hashes conferidos. O resumo e o log concordam em 1.007 fontes processadas, 715 associações únicas, 292 ambíguas, zero sem associação e 362 das 715 com produto. Os registros entraram juntos em `a7c7dc67`. `run-log.jsonl:4–5`, `census-summary.json:2–25`. |

## Achados

Os cinco bloqueios e o achado não bloqueante do congelamento constam do backlog. Conferi os caminhos no código e confirmei por diff que o bundle permaneceu igual desde `580e7ca4`. A confirmação nesta revisão foi estática. `v0.5.22-freeze-review-findings.md:18–75`.

| Gravidade | Arquivo e linha | Problema | Por que importa | Correção sugerida |
|---|---|---|---|---|
| Crítico | `package/b3_check.py:139–172` | A checagem de (b3) pode aceitar hash de lock divergente, ausência de `containers_stopped` e veredito no resumo público. | Uma aprovação poderia se apoiar em evidência incompleta e permitir divulgação prematura. | Conferir o hash por execução, exigir as chaves de contenção e validar todas as linhas públicas. |
| Crítico | `compare/attribution.py:25–37, 69–77` | `ConnectionAbortedError` pode ser atribuído ao autor. | C2 ou C3 pode passar de `INCONCLUSIVE` para `NOT_REPRODUCIBLE` por uma falha de rede. | Classificar a exceção como falha de infraestrutura e testar a atribuição. |
| Crítico | `compare/c2.py:152–158`, `compare/c3.py:82–89` | Com `oom=true` e saída 0, ausências podem contar como falhas completas. | A cobertura pode subir indevidamente e alterar o veredito. | Aplicar a mesma regra de término usada na atribuição antes de contabilizar ausências. |
| Crítico | `compare/c2.py:152–158` | C2 trata a saída ausente antes de verificar se também falta o arquivo de referência. | Com cobertura completa, um defeito do artefato pode virar `NOT_REPRODUCED` em vez de `NOT_REPRODUCIBLE`. | Verificar a referência primeiro e testar a ausência nas duas árvores. |
| Importante | `compare/c4.py:38–47` | `int()` transforma uma contagem fracionária em inteiro. | O diagnóstico pode aceitar uma observação inválida como dentro da faixa. | Validar o tipo antes de calcular a faixa. |
| Menor | `package/host.py:294–297, 339–369` | Uma falha tardia no Zenodo descarta a proveniência de arquivos já verificados. | O registro do arquivo perde verificações já concluídas. | Preservar os resultados por arquivo à medida que são verificados. |
| Importante | `ROADMAP.md:99–105`, commits `d7a6ebe5` e `15ebbd92` | O link relativo das fontes abre a versão ampliada. O hash exibido corresponde ao blob aprovado em `2081d8fe`. | Quem seguir o link atual obtém bytes diferentes dos referenciados na aprovação. | Fixar o link das fontes no commit aprovado e identificar os complementos posteriores. |
| Importante | `tools/census.py:83–100, 121–137, 258–261`, `v0.5.22-report.md:107–122` | Os contadores registram respostas aceitas para cache. Podem omitir sondagens `EXECUTING`, novas tentativas e bytes descartados. O relatório também afirma margem de CPU e disco sem medições no registro. | As 29 respostas e os bytes contabilizados são verificáveis no resumo. O tráfego total e a margem dos limites ficam sem comprovação. | Descrever os contadores como respostas aceitas e medir tráfego, CPU e pico de disco em uma eventual nova execução autorizada. |
| Importante | `.github/workflows/ci.yml:178–192, 230–247`, `pyproject.toml:111` | A preparação do CI depende de rede. `--disable-socket` é uma configuração do pytest. | O workflow não satisfaz a leitura literal de que nenhuma etapa depende de rede. A configuração do pytest também deixa a execução dos subprocessos sem evidência equivalente de isolamento. | Registrar separadamente a preparação do ambiente e executar os testes e subprocessos com a rede bloqueada. |
| Menor | `v0.5.22-report.md:47–48, 86, 117`, `c5_spec.json:2–4` | O relatório agrupa C5 com C4 como `not run` e diz que nada rodou no GitHub Actions, embora cite um run de CI. | A redação obscurece o motivo específico de C5 e confunde CI com tentativa científica. | Usar o estado específico de C5 e escrever “zero tentativas científicas hospedadas”. |

## Verificações executadas

- **Checkout e integridade.** `git status`, `git rev-parse`, `git log`, `git merge-base` e `git diff` confirmaram a árvore limpa em `a7c7dc679cfd4d05f4f7b644dee2d86c9dd805c3`, `580e7ca4` como ancestral e o bundle, os testes da fase e o lock-spec intactos desde esse commit. `Get-FileHash` e SHA-256 sobre os bytes da linha 3, sem a quebra final, confirmaram os **seis hashes fornecidos**. `git cat-file` confirmou os hashes históricos da carta e das fontes. O hash das fontes no HEAD é `77bca8c58b33f7fb8aeb48958a930728d231ca0258d20205d91a2fec8856811f`.
- **Lock, tuning e holdout.** `git ls-tree`, `git for-each-ref` e a leitura do log confirmaram que o checkout não contém lock, histórico de lock ou dossiê da fase. As verificações de integridade de lock, tuning posterior, rerun e reprodução de dossiê ficaram sem objeto. A carta usa dados publicados e exclui holdout de C1 a C5. Os testes de isolamento do TESS existem no repositório e ficaram sem execução nesta revisão. `v0.5.22-charter.md:44–45, 67–75`, `tests/test_holdout_isolation.py:41–104`.
- **Censo e reprodutibilidade.** A comparação em PowerShell conferiu as contagens, os hashes do script e do resumo e a ordem dos horários registrados. Os dois manifestos sintéticos `SHA256SUMS` conferiram, com 10 entradas cada. As 29 respostas brutas do censo ficaram indisponíveis no clone, portanto o total foi conferido entre registros, sem recontagem por fonte. O status do método permanece `not_validated`. `run-log.jsonl:4–5`, `census-summary.json:9–19`.
- **Testes e CI.** `git grep` localizou a opção de bloqueio de sockets, as fixtures sintéticas e casos favoráveis e adversos do gauntlet. A execução integral da suíte ficou sem verificação independente. O clone não tem `.venv`, e lint, formatação e pytest ficaram sem execução para respeitar a proibição de criar arquivos. `gh run list/view` e `gh issue view/list` falharam com `Access is denied` na leitura de `GitHub CLI/config.yml`. O registro local atribui 32 jobs bem-sucedidos ao SHA `580e7ca4`. Usei esse dado como registro do relatório, sem confirmação direta do run ou do CI do HEAD. `pyproject.toml:111`, `tests/conftest.py:169–181`, `tests/test_battery.py:50–223`, `v0.5.22-report.md:42–48`.
- **Conformidade e texto.** O diff da fase preserva `src/`, dependências, workflows, READMEs, changelog e notas de release. Os registros da fase estão em inglês, citam fontes com datas e declaram a parada e o caráter exploratório do censo. O histórico local não mostrou deleções versionadas nem evidência de submissão automática ou de alegação de descoberta confirmada. As aprovações de abertura e preparação têm cópias locais. A aprovação do relatório, o estado da issue e a publicação efetiva no GitHub ficaram sem confirmação independente. `CLAUDE.md:241–246, 274–277, 323–327`, `v0.5.22-charter-sources.md:1–24`, `open-v0522-body.md:5–25`, `v0.5.22-report.md:3–9, 124–134`.

## Veredito do portão

`REFUTED`

Com a aprovação do mantenedor, uma sessão com acesso de escrita deve salvar este relatório em `docs/gates/v0.5.22-review.md` para que `/next-phase` o encontre.

