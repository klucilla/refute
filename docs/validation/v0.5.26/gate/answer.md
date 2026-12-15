# Gate review independente | v0.5.26

**Commit revisado:** `02d0be52d05078cb0acabb413f5beebea61fa23b`  
**Data:** 15/12/2026  
**Modalidade:** sessão independente, somente leitura.

## 1. Resumo

**Veredito: `REFUTED`.** Os critérios 1 e 2 estão satisfeitos pelas evidências históricas verificadas independentemente. O critério 3 falhou pelos cinco bloqueios conhecidos e pela ausência do lock, deixando os critérios 4 e 5 sem execução, conforme a seção 10 do charter.

A decisão de interromper a fase foi correta. **Não existe resultado científico de C1, favorável ou desfavorável ao artigo.**

> "the author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the author's".

Esta replicação não é uma confirmação cega. A regra de comparação foi fixada em 12/12/2026, depois da exposição inicial aos arquivos. As alterações F10 e F11 em `src/` excederam PACK-V0525 e foram aceitas em CLOSE-V0525, item 6.

**Evidências:** `ROADMAP.md:107-114`, `docs/plans/v0.5.26-charter.md:24-31` e `docs/reports/v0.5.26-report.md:95-104`.

## 2. Critérios de saída

Referências normativas em `ROADMAP.md:124-135` e `docs/plans/v0.5.26-charter.md:108-135`.

| # | Critério | Status | Evidência |
|---|---|---|---|
| 1 | Printed numbers | **MET** | E3b completo, 54 registros, zero `unresolved`. Leitura humana com 54 respostas afirmativas. Transcrição privada e hashes históricos conferidos. `docs/validation/v0.5.25/e3b/summary.json:2-26`, `reads/README.md:3-11`. |
| 2 | The author's checks | **MET** | E1b completo, 54 verificações, 8 equivalentes e 46 traduções justificadas, zero `unresolved`. Leitura humana com 58 respostas afirmativas, incluindo quatro definições. `docs/validation/v0.5.25/e1b/summary.json:49-87`, `reads/README.md:3-11`. |
| 3 | Locked before running | **NOT MET** | D1 e B1 a B4 continuam abertos. Não houve lock. `docs/backlog/v0.5.26-freeze-review-findings.md:12-23`, `docs/validation/v0.5.26/freeze-review/README.md:3-11` e histórico Git. |
| 4 | Run under the lock, with a verdict | **NOT MET** | Não executado. Ausência de K, E4, execução C1, pacote completo, selo e recontagem. `docs/reports/v0.5.26-report.md:56-57,78-82`. Log oficial de zero bytes. |
| 5 | The author first | **NOT MET** | Não executado. Não existe resultado a comunicar nem anexo de resposta. `docs/reports/v0.5.26-report.md:56-57,79-82`, `docs/validation/v0.5.26/open-v0526-body.md:42`. |

A classificação dos critérios 4 e 5 corresponde a **NOT MET, not run**. O protocolo do gate exige uma das três classificações formais, enquanto o charter registra a razão da ausência de cumprimento.

Aplica-se diretamente a linha 120 do charter:

> The freeze review, its CI evidence, or the lock is not made

A consequência registrada é `3 unmet; 4 and 5 not run; no verdict`.

### 2.1. Integridade das evidências reaproveitadas

Reconstruí a verificação da seção 4 diretamente dos objetos Git, dos registros históricos e da transcrição privada, sem executar os verificadores do projeto.

| Verificação | Resultado independente |
|---|---:|
| Arquivos indicados na solicitação | **17/17** |
| Protocolo `gate-review.md` | **1/1** |
| Registros históricos nos commits indicados | **13/13** |
| Registros históricos no checkout | **13/13** |
| Ferramentas históricas nos commits indicados | **12/12** |
| Inventários das ferramentas nas três entradas `before` | **36/36** |
| Arquivos transportados byte a byte | **5/5** |
| Transcrição privada | **1/1** |
| IDs históricos de E1b e E3b | **54/54 em cada tabela** |
| Respostas humanas finais | **112/112** |
| Condições identificadas no documento normativo | **36/36** |

A última contagem confirma a presença das 36 condições. Ela não significa que todas foram satisfeitas.

**SHA-256 da transcrição privada verificado:**

```text
d164281ff6f05ca1de898625b52bd30537b2ddabe087605be6478c3bb2ecede5
```

O digest coincide com o índice histórico, o índice atual, a saída registrada de E3b e seu resumo.

Confirmei também que:

- `expected_inputs.json` corresponde à saída histórica de E2b.
- Os outros quatro arquivos transportados correspondem aos inventários históricos de E1b, E2b e E3b.
- `evidence.json` consta entre os anexos declarados em `claim.yaml:78-79`.
- Os arquivos protegidos e o bundle anterior permanecem inalterados desde `703914d3`.

**Evidências:** `calibration/v0.5.26/evidence.json:2-143`, `docs/validation/v0.5.25/run-log.jsonl:13-18`, `docs/validation/v0.5.26/freeze-review/evidence/evidence-check.json:1-17` e comparações independentes dos blobs.

### 2.2. Limites dos critérios satisfeitos

Os critérios 1 e 2 demonstram que a evidência documental exigida foi preservada e continua aplicável.

Permanecem as qualificações:

- **C1-33:** o tratamento foi definido com o layout conhecido. A leitura humana constitui a verificação independente da página.
- **C1-49:** `0.17` permanece como `"printed, not compared"`.
- **Leituras humanas:** os comentários foram editados antes das versões finais, aceitas pelo mantenedor.
- **SHA256SUMS:** o formato real continua desconhecido nos registros examinados.

**Evidências:** `docs/reports/v0.5.26-report.md:101-104`, `docs/validation/v0.5.25/reads/README.md:15-26`.

Nenhuma expressão do manifesto real foi avaliada nesta revisão.

## 3. Achados

### 3.1. Bloqueios conhecidos confirmados

Os cinco bloqueios permanecem presentes no código de `6160b5c8` e de `HEAD`. A classificação de severidade abaixo é a desta revisão.

Os caminhos de código da tabela são relativos a `calibration/v0.5.26/`, salvo indicação diferente.

| ID | Severidade | Arquivo e linha | Problema e impacto | Correção sugerida |
|---|---|---|---|---|
| D1 | **Crítico** | `check_bundle.py:72-76,205-233,302-309`, `record.py:183-197` | `raw_bundle()` pode ler o destino de um link inesperado antes da rejeição. Isso permitiria acesso proibido aos arquivos do autor antes de E4. | Rejeitar redirecionamentos antes de qualquer leitura. Testar com um destino sintético cuja leitura seja detectada. |
| B1 | **Crítico** | `tests/test_v0526_run.py:989-1004,1016-1026` | A fixture executa `git clean -q -ffdx` e remoções recursivas sem a proteção de localização exigida. A exposição permanece na CI. | Eliminar o comando proibido e exigir diretórios temporários internos ao projeto, com validação do caminho antes de qualquer remoção. |
| B2 | **Importante** | `check_bundle.py:151-181` | E4 pode ser admitido mesmo existindo um registro privado posterior de C1. Há risco de repetição indevida. | Verificar a ausência do registro no caminho comum de admissão de E4 e C1. Incluir o caso de localização ilegível. |
| B3 | **Crítico** | `compare/bundle.py:85-104`, `compare/effective.py:82-90`, `tests/test_v0526_run.py:773-775,835-836` | Uma recusa incompleta pode produzir `not_run`. Isso transforma evidência insuficiente em certeza de que não houve início. | Validar integralmente os campos e tipos da recusa. Evidência incompleta deve produzir `unresolved`. |
| B4 | **Importante** | `execute.py:9-11,231-237` | Uma chamada identificável com argumentos em outra ordem retorna antes do registro. A tentativa desaparece do histórico oficial. | Registrar a recusa sempre que a execução for identificável e o log puder ser escrito com segurança. Testar também a chamada seguinte. |

**Referências normativas:** `CLAUDE.md:150-179,312-315,530-534` e `docs/plans/v0.5.26-charter.md:31,51-57,94-101`.

Os cinco achados estão corretamente identificados no backlog, linhas 16 a 20.

D1, B2, B3 e B4 são caminhos de falha identificados por inspeção. Não encontrei evidência de que tenham produzido um incidente científico nesta fase.

### 3.2. Achados adicionais desta revisão

| ID | Severidade | Arquivo e linha | Problema e impacto | Correção sugerida |
|---|---|---|---|---|
| G-01 | **Importante** | `compare/effective.py:95-119`, `compare/bundle.py:49,195-198`, `execute.py:193-215` | Outra manifestação de B3. O registro privado pode estabelecer `not_run` mesmo com campos obrigatórios ausentes ou contraditórios. | Ampliar B3 para incluir o registro privado. Validar estrutura, entradas obrigatórias, tipos e coerência antes da classificação. |
| G-02 | **Importante** | `CLAUDE.md:168-179`, `docs/validation/v0.5.26/errata.md:7-15,32-36` | A rodada delta ocorreu em outra conversa, contrariando a regra de convergência. A revisão perdeu o contexto original exigido. | Preservar a ocorrência e sua limitação. Em futuras tentativas, conferir o identificador da conversa diretamente no registro original. |
| G-03 | **Menor** | `docs/reports/v0.5.26-report.md:99`, `docs/validation/v0.5.26/errata.md:37-39` | O relatório ainda afirma que nenhum arquivo do projeto foi afetado, embora a errata reconheça que somente a ausência de perda comprovada pode ser sustentada. | Remover a afirmação categórica e conservar a formulação limitada pela evidência. |
| G-04 | **Menor** | `docs/validation/v0.5.26/freeze/README.md:3-6,19`, `calibration/v0.5.26/README.md:95` | Permanecem declarações históricas de que nenhum bloqueio está aberto e de armazenamento posterior ao lock. Podem induzir uma leitura incorreta fora do contexto de congelamento. | Preservar os arquivos históricos e manter uma referência explícita ao registro posterior que os qualifica. |

#### G-01. Extensão específica de B3

O problema registrado anteriormente em B3 concentra-se nas entradas `refused`.

Encontrei uma segunda passagem para a mesma consequência no tratamento do `after-record`.

Em `compare/effective.py:110-119`, considerando um registro com vínculo de hash válido e os demais requisitos anteriores satisfeitos:

- `started` é `False`.
- O `stdout` é compatível com ausência de início.
- O diretório de saída está ausente.
- `outputs_sha256` é vazio.
- `exit_code` está ausente.

A condição que rejeita código de saída zero utiliza:

```python
record.get("exit_code") == 0
```

A ausência do campo não satisfaz essa condição de rejeição. O fluxo pode alcançar o retorno `not_run`.

O mesmo trecho não exige que o registro privado tenha `kind == "after"` nem reconcilia o inventário de tamanhos com o inventário de hashes antes de aceitar esse estado.

Isso contraria a exigência de registro completo e ausência de contradições do charter, linhas 56 e 57.

**Classificação epistemológica:** achado estático, sem reprodução dinâmica. Recomendo incorporá-lo a B3 como extensão de cobertura. Não o contabilizei como um sexto bloqueio independente.

#### G-02. Rodada delta na conversa incorreta

Confirmei os identificadores diretamente nos arquivos privados de eventos.

| Revisão | Identificador |
|---|---|
| Freeze | `01a276d2-aa50-77a1-b173-8b7cd585089c` |
| Delta | `01a27452-c5b6-7cb0-bcb5-ef34465f9fb8` |
| Final do bloco 1 | `01a2772e-3fbc-7133-8342-9907518bd05a` |
| Final do bloco 2 | `01a27881-c20f-7310-96d0-08dad6b13132` |

A divergência é real e está documentada corretamente após a retificação da errata.

A decisão de não repetir a rodada preservou o limite de uma única verificação delta. A devolução negativa continua suficiente para impedir o lock.

#### G-03. Correção documental recomendada

Na linha 99 do relatório, sugiro conservar somente a afirmação sustentada:

> No loss of a project file was established.

Essa redação é consistente com a errata corrigida e com `round-review-2/answer.md:38-42`.

## 4. Verificações executadas

### 4.1. Integridade Git e escopo

| Comando ou método | Resultado |
|---|---|
| `git --no-optional-locks status --short --branch` | HEAD destacado, sem alterações reportadas. Houve aviso de acesso negado ao arquivo global de exclusões do Git. |
| `git log -1 --format="%H %s"` | Commit solicitado confirmado. |
| `git log --format="%h %p" 5ce75b8b..HEAD` | Cadeia linear dos sete commits da fase confirmada. |
| `git diff --name-status ad90a45e^ ad90a45e` | Exatamente os cinco arquivos previstos para a abertura. |
| `git diff --check 85fc99cb 6160b5c8` | Sem problemas reportados. |
| `git diff --name-status 703914d3 HEAD` com os caminhos protegidos | Nenhuma alteração em `src/`, dependências, CI, bundle anterior ou registros históricos examinados. |
| `git diff --stat 6160b5c8 HEAD -- calibration tests src .github pyproject.toml uv.lock` | Nenhuma alteração posterior nesses caminhos. |
| `git show <commit>:<path>` com SHA-256 em memória | Todos os digests fornecidos conferem. |
| `git --no-optional-locks status --porcelain` ao final | Sem alterações reportadas. |

A sequência observada foi:

```text
5ce75b8b  charter
ad90a45e  abertura
7c94e87c  bundle e testes
85fc99cb  correção da corrida nos testes
6160b5c8  correção única de F1 a F8
4940a98f  registros e relatório preliminar
bb0f80a3  correção do recibo de CI
02d0be52  registros da revisão final do bloco 2
```

Confirmei a redução documental e de código informada no relatório.

| Bundle | Arquivos | Linhas | Bytes |
|---|---:|---:|---:|
| v0.5.25, `703914d3` | 23 | 6.599 | 298.897 |
| v0.5.26, `6160b5c8` | 17 | 3.570 | 168.478 |

Evidência obtida diretamente dos blobs Git. Os números coincidem com `docs/reports/v0.5.26-report.md:28-29`.

### 4.2. Revisões e originais privados

Comparei os registros armazenados com os originais autorizados em `.cache/hp/` e `.cache/v0526/delta-evidence/`.

| Material | Resultado |
|---|---|
| Quatro prompts e quatro respostas | **8/8 idênticos byte a byte** |
| Dois arquivos CSV | **2/2 idênticos** |
| Recibo da seção 4 | **Idêntico** |
| Três arquivos JUnit publicados | **3/3 transformações conferidas** |
| Recibo de CI | **Conferido após normalização para LF** |
| Diff privado entre `85fc99cb` e `6160b5c8` | **Idêntico ao `git diff`** |
| Índices de evidências das três revisões | **15/15 tamanhos e digests conferidos** |

Os XMLs armazenados apresentam as transformações declaradas de identificação da máquina e terminações de linha.

O SHA-256 do diff privado conferido foi:

```text
12c847b73708e8e452dc4073afd0064c524904d6ac694697db8638a98c5ae591
```

**Evidências:** `docs/validation/v0.5.26/freeze-review/README.md:13-41`, `freeze-review/delta-answer.md:111-141`, `round-review-1/README.md:3-12` e `round-review-2/README.md:3-20`.

### 4.3. Evidência de testes

Examinei os XMLs diretamente e reconciliei os casos com os CSVs armazenados.

| Conjunto | Total | Passaram | Falharam | Ignorados |
|---|---:|---:|---:|---:|
| F1 a F8 antes da correção | 66 | 0 | 66 | 0 |
| F1 a F8 depois da correção | 66 | 66 | 0 | 0 |
| G1 a G3 no código anterior | 7 | 0 | 7 | 0 |
| G1 a G3 no código corrigido | 7 | 7 | 0 | 0 |
| `test_v0526_run`, parte 1 | 181 | 181 | 0 | 0 |
| `test_v0526_run`, parte 2 | 272 | 272 | 0 | 0 |

Resultados adicionais:

- **453 casos distintos** nas duas partes de `test_v0526_run`.
- **Zero divergências** entre os 146 registros de casos CSV e os resultados JUnit correspondentes.
- **Zero divergências** entre as primeiras linhas das 66 mensagens de falha e o CSV de F1 a F8.
- O XML combinado posterior contém 84 casos, dos quais 77 passaram e sete constituem falhas esperadas do código histórico, registradas como `xfail`.

A evidência sustenta o fechamento das oito reproduções originais e dos sete casos históricos específicos. B3 demonstra que ainda existe uma lacuna na classificação de não início.

### 4.4. CI e testes sem rede

O comando executado foi:

```powershell
gh run list -R klucilla/refute --commit 02d0be52d05078cb0acabb413f5beebea61fa23b --limit 5
```

**Resultado:** falha de acesso à configuração do GitHub CLI, `Access is denied`.

A avaliação remota ficou limitada aos registros disponíveis no repositório.

| Verificação | Resultado |
|---|---|
| Recibo da CI em `6160b5c8` | Exit code 0, 32 jobs bem-sucedidos, conforme recibo conferido. |
| [Run 49422983286](https://github.com/klucilla/refute/actions/runs/49422983286) | Sem confirmação independente diretamente no GitHub. |
| CI de `02d0be52` | **UNVERIFIABLE** neste ambiente. |
| Sockets desabilitados | Confirmado em `pyproject.toml:110-112`. |
| Dependência de rede na preparação da CI | Existe e está contemplada pela decisão C-13, `open-v0526-body.md:16` e `v0.5.25-conditions-r2.md:45`. |
| Fixtures da fase | Sintéticas por inspeção, com as ressalvas de B1 e B3. |
| Exposição de B1 na CI | Confirmada estaticamente em `.github/workflows/ci.yml:153-167,230-247`, `scripts/ci_shard.py:118-123`. |
| Cobertura integral de todos os testes gauntlet | Não verificada independentemente nesta sessão. |

Não executei `pytest`, Ruff ou comandos `uv run`. O clone não possui `.venv`, o sandbox é somente leitura e a suíte contém a operação proibida identificada em B1.

O recibo local da CI está em `docs/validation/v0.5.26/freeze-review/evidence/ci-evidence-full.txt:1-5`.

### 4.5. Demais verificações obrigatórias do protocolo

| Verificação | Conclusão |
|---|---|
| Integridade do lock | Inaplicável como verificação de artefato. A ausência do lock determina a falha do critério 3. |
| Ajustes posteriores ao lock | Não existe intervalo pós-lock. Os cinco arquivos reaproveitados mantêm os mesmos bytes. |
| Holdout cego | Não há holdout nesta replicação direta. A exposição anterior foi declarada e autorizada especificamente para esta fase. |
| Reprodutibilidade do dossiê | Nenhum dossiê científico foi produzido. Não há evidência de reprodução de uma execução real. |
| Log oficial | Zero bytes, SHA-256 correspondente ao arquivo vazio. O histórico mostra sua criação em `ad90a45e` sem alteração posterior. |
| Aprovação da abertura | Registro local íntegro, comentário `7698385166`, charter aprovado em `5ce75b8b`. |
| Operações Git | Os sete commits examinados possuem `Lane-Approval: 7698385166`. Publicação e aprovações remotas individuais não puderam ser reconfirmadas. |
| Honestidade científica | O relatório não declara descoberta, validação astronômica ou veredito de C1. Ressalva documental G-03. |
| Submissão e comunicação externa | Não encontrei evidência de submissão automática ou comunicação de resultado nos registros da fase. |

O log vazio, isoladamente, não provaria a inexistência de uma execução não registrada. A conclusão sobre a fase decorre do conjunto formado pela ausência de lock, histórico Git, decisões de interrupção e registros das revisões.

### 4.6. Divulgação e limites históricos obrigatórios

Confirmei a correspondência literal dos quatro rótulos históricos entre o relatório e `ROADMAP.md:161,240,317,388`.

Conforme exigido pelo charter, linhas 15 a 22, ficam reproduzidos:

**v0.5.22**

> 'closed with declared limits (lock not reached: freeze review NOT APPROVABLE with 5 blocking findings, LOCKPREP-V0522, item 2; gate REFUTED: criteria 1, 2, 3 and 5 not met, criteria 4 and 6 met; no verdict for C1 to C3; census exploratory: 362 of 715 matched Gaia DR4 vari_planetary_transit sources with a SPOC 2-minute light curve; findings tracked in docs/backlog/v0.5.22-freeze-review-findings.md)'

**v0.5.23**

> 'closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 7/7/6 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (C1-33 exponent sign), criteria 2 to 5 not met; revalidation 54 of 54 unchanged; no verdict for C1; findings tracked in docs/backlog/v0.5.23-lock-spec-findings.md)'

**v0.5.24**

> 'closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 12/10/8 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (page match across a line break, G-2), criteria 2 to 5 not met (2: lock not reached; 3 to 5: not run); revalidation 54 of 54 unchanged (check-3); no verdict for C1; findings tracked in docs/backlog/v0.5.24-lock-spec-findings.md)'

**v0.5.25**

> 'closed with declared limits (lock not reached: freeze review NOT APPROVABLE, 14 blocking findings fixed, 3 new ones open after the one delta round, G1 to G3; gate REFUTED: criteria 1 and 2 met, criteria 3 to 5 not met (3: lock not reached; 4 and 5: not run); E1b and E3b 54 of 54 rows, none unresolved; no verdict for C1; findings tracked in docs/backlog/v0.5.25-freeze-review-findings.md)'

## 5. Veredito do portão

# REFUTED

| Resultado | Quantidade |
|---|---:|
| Critérios MET | 2 |
| Critérios NOT MET | 3 |
| Critérios UNVERIFIABLE | 0 |
| Bloqueios conhecidos ainda abertos | 5 |
| Execuções científicas registradas | 0 |
| Vereditos científicos de C1 | 0 |

O resultado decorre diretamente de `.claude/commands/gate-review.md:75-80` e `docs/plans/v0.5.26-charter.md:118-120`.

**Recomendação ao mantenedor:** o fechamento com limites declarados, pelo caso (c) da regra de avanço, é compatível com as evidências examinadas. Antes da aprovação do relatório definitivo, recomendo registrar G-01 como extensão de B3 e corrigir a redação apontada em G-03.

Este gate não autoriza fechamento, lock, execução, comunicação ao autor, publicação ou abertura de outra fase. A decisão permanece com o mantenedor, conforme `ROADMAP.md:37-43` e o charter, linhas 134-140.

Nenhum arquivo foi alterado ou salvo nesta revisão.

**Uma sessão com acesso de escrita deverá, mediante aprovação do mantenedor, salvar esta revisão em `docs/gates/v0.5.26-review.md`, para que `/next-phase` possa encontrá-la.**