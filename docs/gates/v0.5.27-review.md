# Gate review independente | v0.5.27

**Commit revisado:** `70c45e902a3804cffd15535502f28ece799a3f5f`  
**Candidato congelado (V):** `6d48396fd5898c5aa0f6ee4aeb39ba52a3b539b1`  
**Data:** 18/12/2026  
**Modalidade:** somente leitura, sessão independente.

## 1. Resumo

**Veredito: REFUTED.** Os critérios 1 e 2 possuem evidência suficiente e íntegra, enquanto os critérios 3, 4 e 5 permanecem não atendidos, conforme a regra de falha previamente aprovada no charter, seção 11. O relatório de limites representa corretamente o desfecho científico da fase, com pequenas correções documentais pendentes, e a pausa de C1 está fundamentada.

> "the author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the author's".

Esta replicação não constitui confirmação cega. A regra de comparação foi fixada em 12/12/2026, após aquela leitura. F10 e F11 alteraram `src/` além de PACK-V0525, com aceitação em CLOSE-V0525, item 6.

Evidência em `docs/plans/v0.5.27-charter.md:24-28` e `docs/validation/v0.5.27/open-v0527-body.md:22-28`.

## 2. Critérios de saída

A avaliação segue `ROADMAP.md:127-138` e `docs/plans/v0.5.27-charter.md:109-131`.

| # | Critério | Status | Evidência independente |
|---|---|---|---|
| 1 | Printed numbers | **MET** | E3b completo, 54/54 correspondências, nenhuma pendência, 54 respostas afirmativas e transcrição privada autenticada. `docs/validation/v0.5.25/e3b/summary.json:2-26`, `reads/answers-final.csv:2-55`, `calibration/v0.5.27/evidence.json:37-39`. |
| 2 | The author's checks | **MET** | E1b completo, 54 IDs únicos, 46 traduções justificadas, 8 equivalências, nenhuma linha não resolvida. Leitura independente com 54 linhas e quatro definições afirmativas. `docs/validation/v0.5.25/e1b/summary.json:54-87`, `e1b/table.csv:2-55`, `reads/answers-final.csv:56-113`. |
| 3 | Locked before running | **NOT MET** | Oito bloqueios abertos, congelamento `NOT APPROVABLE` e ausência de K. `docs/validation/v0.5.27/freeze-review/freeze-answer.md:1,15-218`, `run-log.jsonl:1-2` e histórico Git. |
| 4 | Run under the lock, with a verdict | **NOT MET** | Não executado. Não existem E4, C1, selo, V1, anexo, recontagem ou veredito desta fase. Charter, linhas 112 e 118, e `run-log.jsonl:1-2`. |
| 5 | The author first | **NOT MET** | Não executado. Não existe resultado a comunicar. Charter, linhas 113, 118 e 131, e `docs/reports/v0.5.27-report.md:52-53,121-122`. |

**Resultado agregado: 2 MET, 3 NOT MET, 0 UNVERIFIABLE.**

Os critérios 4 e 5 recebem `NOT MET` no vocabulário do portão e permanecem descritos como `not run` no relatório da fase. Essa distinção respeita a precedência da seção 11.

Não existe fundamento para atribuir `INCONCLUSIVE` a C1. Esse estado exigiria, neste cenário, uma execução iniciada e incompleta, conforme as seções 5.2 e 5.3 do charter.

### Integridade dos critérios 1 e 2

Refiz a conferência dos hashes diretamente sobre os bytes armazenados no Git e sobre a transcrição privada autorizada.

| Verificação | Resultado |
|---|---:|
| Arquivos indicados pelo mantenedor | **15/15** |
| Protocolo `.claude/commands/gate-review.md` | **1/1** |
| Registros históricos referenciados | **13/13** |
| Ferramentas históricas nos commits indicados | **12/12** |
| Arquivos transportados de v0.5.25 e v0.5.26 | **5/5** |
| Transcrição privada de E3b | **Íntegra** |
| Referências de página e linha encontradas na transcrição | **54/54** |
| Respostas finais do mantenedor | **112/112 afirmativas** |
| IDs de E1b e E3b | **54 únicos em cada conjunto** |

O SHA-256 calculado da transcrição privada foi:

```text
d164281ff6f05ca1de898625b52bd30537b2ddabe087605be6478c3bb2ecede5
```

O valor coincide com `calibration/v0.5.27/evidence.json:38`, com o resumo de E3b e com a saída registrada da execução histórica.

Também confirmei que:

- As entradas anteriores de E1b, E2b e E3b identificam as 12 ferramentas e respectivos hashes no commit `96f8ddf4`.
- `expected_inputs.json` corresponde exatamente à saída registrada de E2b.
- Os cinco arquivos transportados são idênticos em `703914d3`, `55caa92e`, `6d48396f` e `HEAD`.
- Os dois comentários de leitura foram editados antes da versão final. A decisão registrada do mantenedor aceita essas versões como as leituras oficiais.

Evidências em `docs/validation/v0.5.25/run-log.jsonl:13-18`, `docs/validation/v0.5.25/reads/README.md:20-32` e `docs/validation/v0.5.27/freeze-review/evidence/evidence-receipt-V.json:1-17`.

**Limite científico:** esses controles estabelecem a integridade e a aplicabilidade da evidência histórica. A concordância dos números impressos com os arquivos de saída do autor permanece sem medição.

## 3. Achados

### 3.1 Bloqueios técnicos e procedimentais existentes

A inspeção independente confirma que os oito achados do congelamento continuam relevantes em `HEAD`. O diff posterior a `V` contém somente documentação e evidências.

A severidade abaixo considera o impacto sobre a admissibilidade da fase. Ela é distinta da coluna de risco numérico do backlog.

| ID | Severidade | Arquivo e linha | Problema e impacto | Correção sugerida |
|---|---|---|---|---|
| F1 | Importante | `calibration/v0.5.27/check_bundle.py:46-52,269-302`, `compare/bundle.py:35-41` | Os imports precedem a validação do diretório examinado. Um redirecionamento pode ser seguido antes da recusa, comprometendo a ordem de verificação. | Validar caminhos e inventário antes dos imports do checkout. Testar em processo novo. |
| F2 | Importante | `compare/package.py:60-85,124-133,168-199` | O verificador aceita algumas combinações impossíveis de observação, erro e proveniência. Um pacote inconsistente pode satisfazer a definição de completo. | Exigir campos, tipos, observações e proveniência compatíveis com a saída efetiva do comparador. |
| F3 | **Crítico para uma futura execução** | `compare/c1.py:339-365`, `compare/run_c1.py:209-220`, `compare/package.py:65-70` | Uma lista numericamente igual contendo um float de valor inteiro pode produzir uma linha de erro que o próprio verificador rejeita. A execução única pode ser perdida. | Tornar mutuamente consistentes a construção da linha de erro e sua validação. Cobrir o caso sintético antes e depois. |
| F4 | Importante | `dossier.py:152-179,281-308` | A recontagem confirma a ordem dos inícios, mas não estabelece integralmente a ordem dos términos, os estados de conclusão e as aprovações. Pode aceitar indevidamente o critério 4. | Validar pares completos e ordenados, campos obrigatórios, aprovações, registros privados e evidência retida de E4. |
| F5 | Importante | `logger.py:170-172,201-235,249-261`, `README.md:88-100` | O orçamento pode se esgotar entre a verificação inicial e o início efetivo. O cálculo de disco omite alocações previstas. | Revalidar o tempo imediatamente antes do início e reconstruir o limite conservador de disco. |
| F6 | Importante | `logger.py:266-318`, `tests/test_v0527_run.py:2270-2275` | A cobertura de V1 não é preservada no registro privado. E4 busca proveniência em uma estrutura que sua saída não fornece. O teste consolida parte da omissão. | Preservar a cobertura de V1 sem criar outro veredito e registrar adequadamente a proveniência de E4. |
| F7 | Importante | `docs/validation/v0.5.27/build-review/README.md:8-33`, `build-review/junit-before.xml:297-313,353-369`, `errata.md:15-23,55-58` | A identidade integral do build anterior não está autenticada. B5 e B9 possuem testes que falharam por nomes inexistentes. B7 e B8 demonstram apenas parcialmente seus defeitos. | Preservar snapshots autenticados e criar testes comportamentais independentes dos nomes introduzidos pela correção. |
| F8 | Importante | Charter, linhas 95-99, `freeze-review/freeze-prompt.md:6-43`, `errata.md:7-13` | O pedido de congelamento omitiu as citações obrigatórias das seções 5.2, 5.3 e 11. A revisão ter consultado essas seções não elimina o desvio. | Preservar o registro original e exigir conferência documental do próximo procedimento autorizado. |

Esses achados estão registrados em `docs/backlog/v0.5.27-freeze-review-findings.md:13-31`.

### 3.2 Demonstração estática do F3

Este é o defeito com maior potencial de consumir uma futura execução científica.

O encadeamento pode ser demonstrado sem acessar dados reais:

1. `_exact()` admite igualdade entre representações numéricas equivalentes, inclusive dentro de listas (`compare/c1.py:339-350`).
2. `_public_value()` aceita listas de inteiros, mas rejeita uma lista que contenha float (`compare/c1.py:356-365`).
3. `rows_of()` atribui `value_type` antes de levantar `not_recordable`. O tratamento da exceção preserva a chave anterior (`compare/run_c1.py:211-220`).
4. `row_problem()` exige que uma linha de erro contenha exclusivamente `error_class` entre os campos adicionais (`compare/package.py:65-70`).

Assim, uma comparação sintética entre `[253.0, 2]` e `[253, 2]` pode gerar uma representação recusada pelo verificador.

**O defeito é demonstrável no código. Sua ocorrência nos arquivos reais permanece desconhecida.** Nenhuma expressão do manifesto real foi avaliada nesta revisão.

### 3.3 Achados adicionais do portão

| ID | Severidade | Arquivo e linha | Problema e impacto | Correção sugerida |
|---|---|---|---|---|
| G-01 | **Importante** | `CLAUDE.md:384-391`, `docs/validation/v0.5.27/errata.md:71-78` | O commit e push de `37338d4f` prosseguiram depois de o controle de memória impedir a execução do teste obrigatório. O teste posterior não restabelece a condição temporal anterior ao commit. | Manter a violação registrada e exigir código de saída e contagens JUnit válidas antes de permitir o commit. |
| G-02 | Menor | `docs/reports/v0.5.27-report.md:52-53`, `docs/validation/v0.5.27/run-log.jsonl:1-2` | O rascunho informa uma nota. O log contém duas, incluindo a correção da estimativa de 60 linhas. | Atualizar a contagem para duas notas e zero execuções. |
| G-03 | Menor | `docs/reports/v0.5.27-report.md:144-151`, `docs/validation/v0.5.27/errata.md:52-78` | A enumeração das correções e desvios não incorpora explicitamente o push sem o teste prévio nem o conjunto posterior de correções documentais. | Completar a enumeração do relatório final, citando ambos os registros. |
| G-04 | Menor | `docs/backlog/v0.5.27-freeze-review-findings.md:22`, `docs/validation/v0.5.27/errata.md:55-58` | A descrição de F7 no backlog ainda não inclui a deficiência documental adicional de B5, já reconhecida na errata e no relatório. | Complementar F7 com a falha por ausência de `ROW_ERRORS`, preservando a distinção dos outros quatro testes de B5. |
| G-05 | Menor | `calibration/v0.5.27/README.md:147-160`, `docs/validation/v0.5.27/freeze-review/README.md:37-43` | A tabela congelada ainda apresenta B1, B3, B5 e B9 como resolvidos. A revisão posterior demonstrou que continuam abertos. | No relatório final, identificar explicitamente a tabela como avaliação anterior ao congelamento e apontar para a disposição posterior. Preservar os bytes de V. |

G-01 é uma violação efetiva do procedimento de commit. Não encontrei evidência de que tenha alterado resultados científicos ou invalidado os registros de E1b e E3b.

Por `ROADMAP.md:20-26`, esses achados adicionais não criam novos critérios científicos nem justificam reclassificar os critérios 1 e 2.

### 3.4 Interpretação de B6

Considero defensável a manutenção da precedência aprovada para B6.

O algoritmo preserva a seguinte ordem:

- Falha de proveniência ou evidência insuficiente resulta em `INCONCLUSIVE`.
- Divergência comprovada de checksum resulta em `NOT_REPRODUCIBLE`.
- Cobertura numérica incompleta, sem aquela divergência comprovada, resulta em `INCONCLUSIVE`.

A divergência efetivamente verificada de checksum constitui evidência examinada, mesmo quando nenhuma comparação numérica foi completada.

O algoritmo implementado está em `calibration/v0.5.27/compare/verdict.py:81-106`, com teste específico em `tests/test_v0527_run.py:174-183`. A preservação da precedência foi aprovada em `open-v0527-body.md:19`.

A redação genérica sobre cobertura zero no charter, linha 8, continua potencialmente ambígua. Recomendo preservar a interpretação explícita caso uma retomada venha a ser autorizada, como já consta no backlog, linhas 33-37.

## 4. Verificações executadas

### 4.1 Identidade e histórico Git

Foram utilizados `git log`, `git show`, `git diff` e `git --no-optional-locks status`, exclusivamente para leitura.

| Verificação | Resultado |
|---|---|
| Identidade de `HEAD` | Coincide integralmente com o commit solicitado. |
| Estado do clone | Nenhuma alteração listada. Houve avisos de acesso negado ao arquivo global de exclusões do Git. |
| Charter aprovado | Hash do blob em `8077cf48` idêntico ao de `HEAD` e ao de OPEN-V0527. |
| Histórico da fase | Seis commits desde `f0750edf`, em sequência linear. |
| Alterações após V | 14 arquivos de documentação e evidência. Nenhuma alteração de implementação. |
| Caminhos protegidos contra `55caa92e` | Diff vazio em `src/`, `pyproject.toml`, `uv.lock`, `.github/`, `.pre-commit-config.yaml` e `calibration/v0.5.26/`. |
| Lock e histórico de lock | Nenhum arquivo correspondente criado ou modificado pela fase. |
| Aprovação registrada | Os seis commits possuem `Lane-Approval: 7803884543`. |
| Log e errata | Crescimento exclusivamente por acréscimo entre os commits examinados. |

A sequência observada foi:

```text
c29513ad  abertura
e510a70c  implementação, testes e registros
6d48396f  correção dos hashes da evidência, V
ef3b7af0  congelamento recusado e relatório preliminar
37338d4f  revisão documental e correções
70c45e90  errata adicional e fontes do backlog
```

A condição prevista de que K tivesse V como pai único nunca chegou a materializar-se.

### 4.2 Autenticação dos arquivos solicitados

Calculei SHA-256 em memória sobre a saída binária de `git show HEAD:<caminho>`, usando Node.js e `crypto`, sem conversão intermediária de terminadores de linha.

| Arquivo | SHA-256 calculado, prefixo | Comparação integral |
|---|---|---|
| `docs/reports/v0.5.27-report.md` | `6a6967a1f51bf14d` | OK |
| `docs/plans/v0.5.27-charter.md` | `e67bef8efa7d7aa1` | OK |
| `docs/plans/v0.5.25-conditions-r2.md` | `d002f0a2bdca9a16` | OK |
| `open-v0527-body.md` | `08f31e7090682a11` | OK |
| `run-log.jsonl` | `09319cc1daaee685` | OK |
| `errata.md` | `9092698249992217` | OK |
| `freeze/README.md` | `b845f846345a3b4e` | OK |
| `build-review/README.md` | `be7daac6d1772cda` | OK |
| `freeze-review/README.md` | `adadf103190ee811` | OK |
| `freeze-review/freeze-answer.md` | `ccb776421d290a6c` | OK |
| `freeze-review/evidence/evidence-receipt-V.json` | `d0dc3c44f3ec9173` | OK |
| `round-review/README.md` | `4551e0ff33e39183` | OK |
| `round-review/answer.md` | `0bd84d249ebc7738` | OK |
| `docs/backlog/v0.5.27-freeze-review-findings.md` | `335bb5e4b24d7779` | OK |
| `calibration/v0.5.27/evidence.json` | `1b0797d3b78e7cf2` | OK |
| `.claude/commands/gate-review.md` | `6d8f2188216d7c62` | OK |

Os caminhos abreviados pertencem a `docs/validation/v0.5.27/`.

**Nenhuma divergência nos 16 hashes integrais.**

### 4.3 Originais das revisões

Comparei os originais privados autorizados com os registros armazenados.

| Evidência | Resultado |
|---|---|
| Prompt e resposta do congelamento | Idênticos byte a byte. |
| Prompt e resposta da revisão do bloco 2 | Idênticos byte a byte. |
| Identificadores das conversas | Coincidem com os respectivos arquivos de eventos. |
| Recibo privado da seção 4 | Idêntico ao armazenado. |
| JUnit anterior às correções | Idêntico à cópia correspondente disponibilizada ao congelamento. |
| Dois JUnit posteriores | Diferença restrita à substituição do nome da máquina por `masked`. |
| Recibo da CI | Diferença restrita aos terminadores de linha. |
| Sete arquivos autenticados do build review | Todos os hashes declarados conferem. |

Conversas confirmadas:

- Congelamento: `01a28605-362c-7341-aebd-d1eab5b30dde`.
- Revisão do bloco 2: `01a28902-1757-71a3-a9fb-8f8f0c6cf301`.

Evidências em `freeze-review/README.md:8-30`, `round-review/README.md:3-11` e `build-review/README.md:13-16,43-51`.

A identidade ausente do build anterior permanece uma limitação distinta da autenticidade de seus arquivos JUnit.

### 4.4 Testes e CI

As contagens abaixo foram extraídas dos XML JUnit armazenados, conferindo também a quantidade de elementos `testcase`.

| Evidência | Casos | Passaram | Falharam | Erros | Ignorados |
|---|---:|---:|---:|---:|---:|
| `build-review/junit-before.xml` | 38 | 20 | 18 | 0 | 0 |
| `build-review/junit-after.xml` | 347 | 347 | 0 | 0 | 0 |
| `freeze-review/evidence/junit-V-test_v0527_run.xml` | 347 | 347 | 0 | 0 | 0 |
| `freeze-review/evidence/junit-V-claim_lock_faults-md_links.xml` | 43 | 43 | 0 | 0 | 0 |

Os dois registros de 347 casos representam a mesma execução, sob formas de armazenamento distintas. Não foram contabilizados como duas execuções independentes.

Os horários locais confirmam:

- JUnit de 347 casos iniciado às 18:05:22.
- JUnit de 43 casos iniciado às 18:08:32.
- Commit V criado às 18:10:39.

Portanto, os JUnit locais demonstram o estado do build anterior à criação do commit. A evidência vinculada expressamente ao SHA de V é o recibo da [CI 50158536073](https://github.com/klucilla/refute/actions/runs/50158536073), que registra **32 jobs bem-sucedidos**, `evidence holds` e saída zero.

Fonte em `docs/validation/v0.5.27/freeze-review/evidence/ci-evidence-full-V.txt:1-4`.

**Limites da verificação independente:**

- `gh --version` falhou ao carregar a configuração local por acesso negado. Não foi possível consultar diretamente o GitHub.
- O clone não contém `.venv`. Não executei `uv run`, Ruff ou pytest, preservando o isolamento de leitura e evitando instalação, sincronização e escrita de caches.
- Não validei diretamente a matriz completa de jobs no GitHub, nem os comentários, issues e publicações remotas.
- A repetição posterior dos quatro testes de links de `37338d4f` está declarada na errata. Seu JUnit original encontra-se fora do conjunto privado autorizado para esta revisão.

### 4.5 Testes sem rede e isolamento

| Controle | Avaliação | Evidência |
|---|---|---|
| Sockets desabilitados no pytest | Confirmado na configuração | `pyproject.toml:59,112` |
| CI executando pytest com configuração offline | Confirmado estaticamente | `.github/workflows/ci.yml:230-247,330-338` |
| Dependência de rede na preparação da CI | Existente e expressamente tratada pela decisão C-13 | Charter, linha 82, `open-v0527-body.md:20`, `docs/validation/v0.5.25/open-v0525-body.md:27` |
| Entradas sintéticas da fase | Confirmadas no código dos testes | `tests/test_v0527_run.py:783-814` |
| Casos positivos, negativos e mistos | Presentes | `tests/test_v0527_run.py:161-201,257-294` |
| Proteção das exclusões | Presente no código examinado | `tests/test_v0527_run.py:732-758,916-962,2095-2099` |
| Execução independente da suíte completa | Não verificada nesta sessão | Ausência de `.venv` e sandbox somente leitura |

A CI do projeto não é integralmente independente de rede. Além da preparação, existe validação administrativa de comentários por meio da API do GitHub em `scripts/lane.py:560-570,607-615,1095-1107`.

O uso de rede na infraestrutura permanece uma questão de engenharia previamente tratada em C-13. Não identifiquei evidência de dependência científica de rede introduzida por esta fase.

### 4.6 Lock, ajustes posteriores, holdout e reprodutibilidade

| Controle do protocolo | Avaliação |
|---|---|
| `refute verify` | Inaplicável, pois não existe claim bloqueada desta fase. |
| `LOCK_HISTORY.md`, K e D | Inexistentes para v0.5.27. |
| Alteração de parâmetros após o lock | Inaplicável. O diff entre V e HEAD também confirma ausência de mudanças na implementação. |
| Reruns científicos | Nenhum registrado. As duas entradas do log possuem `scientific_execution: false`. |
| Holdout cego | Inaplicável por desenho explícito, conforme charter, linha 28. |
| Dossiê e manifesto | Inexistentes para esta fase. |
| Reprodução por comandos próprios | Não demonstrada em dados reais. Existe ensaio sintético documentado em `freeze/README.md:48-53`. |
| Igualdade C1/V1 | Não medida. |
| Comunicação ao autor | Não acionada, conforme o relatório, linhas 52-53 e 121-122. |
| Submissão ou descoberta científica | Nenhuma alegada no relatório examinado. |

A presença de testes sintéticos de reprodução não satisfaz o critério 4.

### 4.7 Reconciliação das 36 condições

Recontando diretamente as linhas da avaliação armazenada em `freeze-review/freeze-answer.md:314-355`:

| Classificação | Resumo original | Recontagem independente |
|---|---:|---:|
| Met | 16 | **17** |
| Not met | 5 | **5** |
| Due later | 15 | **14** |
| Total | 36 | **36** |

As cinco condições classificadas como não atendidas são:

| Condição | Motivo |
|---|---|
| C-04 | Disposição histórica incorreta sobre D1, relacionada a F1. |
| C-05 | Evidência insuficiente das correções, relacionada a F7. |
| C-22 | Completude e proveniência insuficientemente verificadas, relacionada a F2. |
| C-26 | Limite prévio de recursos incompleto, relacionado a F5. |
| C-35 | A reconstrução admite registros contraditórios, relacionada a F2. |

A divergência aritmética foi corretamente reconhecida em `freeze-review/README.md:42-43` e `errata.md:59`.

Ela não altera a avaliação dos cinco critérios de saída.

### 4.8 Dimensão da implementação

Recalculei os tamanhos dos três bundles mais recentes pelos bytes Git, contando os caracteres de quebra de linha.

| Fase | Arquivos | Linhas | Bytes | Linhas Python | Linhas de testes |
|---|---:|---:|---:|---:|---:|
| v0.5.25 | 23 | 6.599 | 298.897 | 6.062 | 4.066 |
| v0.5.26 | 17 | 3.570 | 168.478 | 3.023 | 3.046 |
| v0.5.27 | 16 | 3.482 | 170.499 | 2.901 | 2.291 |

Os valores conferem com `docs/reports/v0.5.27-report.md:72-84`.

O charter estimava entre 2.200 e 2.450 linhas Python e entre 1.200 e 1.700 linhas de testes (`docs/plans/v0.5.27-charter.md:41`). Ambas as estimativas foram superadas.

O próprio charter classifica esses números como estimativas. O excesso não constitui violação de critério de saída.

Também não encontrei demonstração quantitativa independente de que F1 a F6 exigiriam necessariamente mais de 60 linhas novas. A segunda nota do log e a errata corrigem adequadamente a natureza dessa afirmação.

### 4.9 Honestidade do relatório de limites

O rascunho preserva os elementos essenciais exigidos:

- Ausência de lock, execução e veredito.
- Quatro pontos do build ainda abertos no congelamento.
- Oito bloqueios posteriores.
- Estimativa de 60 linhas identificada como estimativa do agente.
- Limitações de C1-33 e C1-49.
- Desconhecimento da forma real de `SHA256SUMS`.
- Edição anterior dos comentários de leitura.
- Autoridade restrita a esta fase.
- Ausência de autorização automática para fechamento ou retomada.

Evidência em `docs/reports/v0.5.27-report.md:3-10,36-53,86-98,109-142`.

A redação proposta para o fechamento, na linha 137, é compatível com a avaliação deste portão mediante substituição de `<GATE>` por `REFUTED`, respeitada a aprovação separada do mantenedor.

### 4.10 Limites históricos obrigatórios

Conferi os cinco rótulos do relatório contra o charter, `ROADMAP.md` e a claim, considerando a representação de strings do YAML. Os cinco coincidem.

Reproduzo os rótulos exigidos por `docs/plans/v0.5.27-charter.md:12-22` e `OPEN-V0527`, item 4.

**v0.5.22**

> 'closed with declared limits (lock not reached: freeze review NOT APPROVABLE with 5 blocking findings, LOCKPREP-V0522, item 2; gate REFUTED: criteria 1, 2, 3 and 5 not met, criteria 4 and 6 met; no verdict for C1 to C3; census exploratory: 362 of 715 matched Gaia DR4 vari_planetary_transit sources with a SPOC 2-minute light curve; findings tracked in docs/backlog/v0.5.22-freeze-review-findings.md)'

**v0.5.23**

> 'closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 7/7/6 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (C1-33 exponent sign), criteria 2 to 5 not met; revalidation 54 of 54 unchanged; no verdict for C1; findings tracked in docs/backlog/v0.5.23-lock-spec-findings.md)'

**v0.5.24**

> 'closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 12/10/8 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (page match across a line break, G-2), criteria 2 to 5 not met (2: lock not reached; 3 to 5: not run); revalidation 54 of 54 unchanged (check-3); no verdict for C1; findings tracked in docs/backlog/v0.5.24-lock-spec-findings.md)'

**v0.5.25**

> 'closed with declared limits (lock not reached: freeze review NOT APPROVABLE, 14 blocking findings fixed, 3 new ones open after the one delta round, G1 to G3; gate REFUTED: criteria 1 and 2 met, criteria 3 to 5 not met (3: lock not reached; 4 and 5: not run); E1b and E3b 54 of 54 rows, none unresolved; no verdict for C1; findings tracked in docs/backlog/v0.5.25-freeze-review-findings.md)'

**v0.5.26**

> 'closed with declared limits (lock not reached: freeze review NOT APPROVABLE, 8 blocking findings fixed once, 1 new one open after the one delta round (D1) and 4 more found by the round's final review (B1 to B4); gate REFUTED: criteria 1 and 2 met, criteria 3 to 5 not met (3: lock not reached; 4 and 5: not run); no scientific execution; no verdict for C1; findings tracked in docs/backlog/v0.5.26-freeze-review-findings.md)'

Permanece ainda a ressalva de que a rodada delta de v0.5.26 ocorreu na conversa incorreta, conforme `docs/reports/v0.5.27-report.md:84`.

## 5. Veredito do portão

# REFUTED

A decisão decorre diretamente dos três critérios de saída não atendidos. A integridade dos critérios 1 e 2 foi demonstrada independentemente.

| Decisão | Estado |
|---|---|
| Critérios 1 e 2 | Atendidos |
| Critério 3 | Lock não alcançado |
| Critérios 4 e 5 | Não executados |
| Veredito científico de C1 | Inexistente |
| C1 | **Pausado** |
| Relatório de limites | Compatível com o desfecho, sujeito às correções documentais indicadas |
| Fechamento sob a regra de avanço, caso (c) | Depende da aprovação do mantenedor |
| Retomada de C1 | Exige decisão registrada em #218 |

O portão não autoriza correção adicional do bundle, rodada delta, lock, execução, publicação, comunicação ao autor ou encerramento da fase.

As perguntas sobre proporcionalidade dos bloqueios e eventual exigência de reprodução executável permanecem abertas, conforme `docs/backlog/v0.5.27-freeze-review-findings.md:51-71`. Nenhuma alteração retroativa das regras foi aplicada nesta avaliação.

**Nenhum arquivo foi criado ou alterado. Nenhum arquivo do autor foi aberto. Nenhuma expressão real do manifesto foi avaliada.**

Uma sessão com acesso de escrita deverá, mediante aprovação do mantenedor, salvar este relatório em `docs/gates/v0.5.27-review.md`, para que `/next-phase` possa encontrá-lo.