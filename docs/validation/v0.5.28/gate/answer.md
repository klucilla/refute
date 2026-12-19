# Gate review independente, v0.5.28

**Commit auditado:** `6c9335b2db6f3b0313f4a5a5f26dc5637e50878a`

## 1. Resumo

**Veredito do portão: SURVIVED.** Os dois critérios de saída foram atendidos, e a evidência privada confere integralmente com os registros versionados. Identifiquei dois achados documentais menores, sem comprometimento dos resultados exploratórios.

O `gh` não conseguiu executar por acesso negado à configuração local. Conforme autorizado, a avaliação foi realizada com o repositório, o histórico Git e as evidências privadas indicadas.

## 2. Critérios de saída

Referências normativas: `ROADMAP.md:94-127` e `docs/plans/v0.5.28-charter.md:29-31`.

| Critério | Status | Evidência |
|---|---|---|
| 1. RR1 executado uma vez, com ambos os registros. X1 executado uma vez, com ambos os registros, ou dispensado se RR1 falhasse. | **MET** | `docs/validation/v0.5.28/run-log.jsonl:1-4`. Quatro registros na sequência correta, ambos os códigos de saída iguais a zero. Os cinco arquivos privados conferem com os hashes registrados. RR1 produz exatamente os bytes esperados. |
| 2. Resumo exploratório versionado, conforme a seção 3 da carta, independentemente do resultado. | **MET** | Commit `6c9335b2`. `docs/reports/v0.5.28-exploratory-summary.md:3-42,64-70,77-79`. Cobertura, classificações, IDs, erros, limitações anteriores, divulgação da exposição prévia e referências aos registros anteriores conferidos. |

### Recontagem independente

A leitura dos artefatos privados vinculados pelo registro confirmou os seguintes resultados agregados.

| Verificação | Resultado |
|---|---:|
| Arquivos privados com SHA-256 correspondente | 5/5 |
| Arquivos do pacote correspondentes aos blobs de `V` | 16/16 |
| Entradas de proveniência correspondentes a RR1 | 11/11 |
| IDs únicos e correspondentes ao manifesto | 54/54 |
| Linhas avaliadas | 54/54 |
| Concordâncias | 53 |
| Divergências | 1 |
| Indeterminadas | 0 |
| Arquivos comparados na integridade | 10/10 |
| Erros do comparador | 0 |

A única divergência registrada é **C1-45**. A distribuição dos IDs pelas três classificações coincide integralmente com `docs/reports/v0.5.28-exploratory-summary.md:27-37` e `run-log.jsonl:4`.

A hipótese registrada em `docs/backlog/v0.5.28-exploratory-findings.md:8-19` permanece **aberta e sem diagnóstico estabelecido**.

Nenhuma expressão do manifesto foi reavaliada.

## 3. Achados

| ID | Severidade | Arquivo e linha | Problema e impacto | Correção sugerida |
|---|---|---|---|---|
| G-01 | **menor** | `docs/validation/v0.5.28/errata.md:21-33`, resumo `:49,58-60,75`, `CLAUDE.md:64-68` | O resumo trata o espaço ocupado pelo clone da revisão Codex como possível extrapolação do limite científico de disco. A regra vigente exclui expressamente revisões e Codex da contabilização. O texto pode induzir uma interpretação incorreta sobre violação de parada. | Preservar o pico físico observado e distinguir o espaço contabilizável da execução científica. Ajustar o rótulo proposto antes da aprovação. |
| G-02 | **menor** | Carta `:7,22-24`, `run-log.jsonl:1-4`, backlog `:3-6,18-19`, resumo `:64-70` | Os seis rótulos históricos aparecem literalmente no resumo. O registro utiliza referência aos rótulos, e o backlog remete ao resumo. A leitura isolada desses artefatos perde parte do contexto histórico exigido pela redação literal da carta. | Acrescentar um registro complementar com os seis rótulos e a associação inequívoca aos artefatos, preservando os registros originais e seus hashes. |

**Nenhum achado crítico ou importante.**

### Fundamentação sobre o limite de disco

Este foi o principal ponto examinado como possível motivo de refutação.

- A carta, seção 4, estabelece o limite de **1 GB**.
- A errata registra aproximadamente **1,08 GB** de ocupação física durante RR1, incluindo dois clones de aproximadamente 540 MB cada.
- `CLAUDE.md:64-68` determina que os limites contabilizam exclusivamente execuções científicas e exclui expressamente Git, Codex e revisões.
- `docs/plans/process-diet-3-final.md:94` confirma essa regra.
- `ROADMAP.md:20-26` distingue erros de contabilização de violações efetivas de parada.

O clone adicional existia exclusivamente para a revisão do driver. Sua finalidade está documentada em `docs/validation/v0.5.28/driver-review/README.md:3-7` e `errata.md:24-28`.

**Conclusão:** a evidência disponível não demonstra extrapolação do limite aplicável à execução científica. O pico físico merece continuar documentado. Não encontrei fundamento para invalidar RR1 ou X1 por esse motivo.

Também não transformei a ausência de uma medição independente e contínua do disco em critério adicional de saída.

### Fundamentação sobre os rótulos

A verificação textual confirmou que os seis rótulos do resumo correspondem literalmente aos de `ROADMAP.md`.

A solução aprovada para identificar os arquivos privados por meio de registros rotulados e vinculados por SHA-256 consta em `docs/plans/v0.5.28-charter-review/README.md:17`. Essa vinculação foi implementada.

G-02 permanece documental porque a identificação exploratória, a indicação `method_status: not_validated`, a proveniência e as limitações são recuperáveis pelo conjunto de registros. A correção não exige nova execução nem alteração dos arquivos privados.

## 4. Demais verificações do protocolo

| Verificação | Avaliação | Evidência |
|---|---|---|
| Integridade do lock | **Não aplicável** | A ausência de lock foi expressamente aprovada. `open-v0528-body.md:9-16`, carta `:3,13-18`. A proveniência privada confirma `lock_sha256` nulo. |
| Alterações posteriores e ajustes de resultados | **Conforme** | `git diff` e histórico entre `6d48396f` e `HEAD` sem alterações em `src/`, `calibration/`, `pyproject.toml` e `uv.lock`. Driver idêntico ao commit anterior à execução, `55e83084`. |
| Aprovação de RR1 | **Conforme na evidência local** | `open-v0528-body.md:15-16`, carta `:12`, `run-log.jsonl:1-2`. Motivo, procedimento, condição e execução individual registrados. |
| Classificação de X1 como quantidade nova | **Conforme** | Carta `:19`. Relatórios v0.5.22 `:6-7`, v0.5.23 `:30-32`, v0.5.25 `:80`, v0.5.26 `:84`, v0.5.27 `:98`. Registro v0.5.24 `:1-7`. Não encontrei comparação anterior registrada para essa quantidade. |
| Holdout cego | **Não aplicável à fase** | Dados previamente expostos e declarados. Carta `:7-8`, resumo `:7`. C1 permanece suspenso para confirmação. |
| Testes sem rede | **Verificação estática parcial** | `pyproject.toml:110-112`, `.github/workflows/ci.yml:230-247,330-338`, `tests/test_v0527_run.py:1-8`. A configuração desabilita sockets nos testes. Não confirmei a execução da suíte neste SHA. |
| Reprodutibilidade | **Conforme ao escopo exploratório** | Os hashes, os artefatos privados, a proveniência e as classificações foram conferidos. A carta `:18` exclui expressamente selo e dossiê. Reprodução computacional independente não realizada. |
| Conformidade operacional | **Sem violação relevante identificada na fase** | Aprovação arquivada, sequência Git, `CLAUDE.md:64-68,114-142`, `errata.md:7-19,21-33`. A ocorrência de memória pertence ao fechamento da fase anterior. |
| Honestidade do texto | **Conforme, ressalvados G-01 e G-02** | Resumo `:3-7,20-42,58-75`, backlog `:8-19`, `docs/STATUS.md:53`. A divergência está exposta, a causalidade permanece aberta e nenhuma confirmação científica é reivindicada. |

### Driver e sequência de execução

O driver possui 59 linhas, dentro do limite aprovado de 60.

A inspeção estática confirmou:

- Verificação da correspondência do pacote com os blobs de `V`, em `drive_c1.py:35-43`.
- Preservação das recusas de diretório preexistente e repositório inadequado, em `:32-34,44-48`.
- Construção do snapshot e chamada da função original, em `:49-53`.
- Correspondência com a implementação original em `calibration/v0.5.27/compare/run_c1.py:225-273,287-313`.

| Evento | Evidência temporal |
|---|---|
| Aprovação da abertura | 18/12/2026, 13:06:21 UTC, `ROADMAP.md:95-99` |
| Commit do driver | 21:02:22 UTC, `55e83084` |
| RR1, antes e depois | 21:04:43 e 21:04:57 UTC |
| X1, antes e depois | 21:06:53 e 21:07:27 UTC |
| Commit dos quatro registros | 21:09:08 UTC, `1141aa7e` |

Os horários dos registros são coerentes. A carta exploratória não exige prova externa de anterioridade, conforme `CLAUDE.md:91-94`.

### Limitações da verificação

- **GitHub:** `gh --version` falhou por acesso negado à configuração. Não confirmei remotamente o comentário de aprovação, as execuções da CI, issues ou releases.
- **CI:** a configuração dos testes desabilita sockets. O job administrativo `lane` consulta a API do GitHub, conforme `.github/workflows/ci.yml:78-100,146` e `scripts/lane.py:607-615,1095-1108`. Não certifico a CI inteira como independente de rede.
- **Execução única:** a conclusão se apoia nos registros, no histórico e nos artefatos disponíveis. O executor externo mencionado em `run-log.jsonl:2,4` não está versionado. Não há prova independente da inexistência de execuções omitidas.
- **Validade científica:** a recontagem verifica a representação dos resultados armazenados. Não estabelece a correção científica das expressões, dos predicados ou da metodologia.

Essas limitações não tornam os dois critérios de saída inverificáveis segundo a carta aprovada.

## 5. Verificações executadas

| Comando ou operação de leitura | Resultado |
|---|---|
| `git --no-optional-locks status --short --branch` | HEAD destacado, sem mudanças listadas. Avisos de acesso ao arquivo global de exclusões do Git. |
| `git log -1 --format="%H %cI %s"` | SHA auditado confirmado. |
| `git log` e `git log --ancestry-path 6d48396f..HEAD` | Ancestralidade e sequência dos commits confirmadas. |
| `git diff --name-status c9e04898 HEAD` | Alterações documentais, registros de manutenção e driver identificados. |
| `git diff --name-status 6d48396f HEAD -- src calibration pyproject.toml uv.lock .github tests CLAUDE.md` | Nenhuma diferença. |
| `git diff --check c9e04898 HEAD` | Sem problemas reportados. |
| `git show` com SHA-256 dos blobs Git, calculado em memória | Os oito hashes fornecidos e o hash do protocolo coincidem. |
| `Get-FileHash -Algorithm SHA256` | Cinco arquivos privados correspondentes ao registro. |
| Leitura JSON, comparação binária e recontagem em memória | RR1 idêntico ao esperado, 54 IDs conferidos, resultados agregados e proveniência consistentes. |
| Comparação textual dos rótulos e verificação dos links relativos | Seis rótulos literais no resumo. Dezesseis links relativos válidos. |
| `gh --version` | Indisponível por permissão local. |

Nenhum comando de calibração, comparação, reprodução, instalação ou download foi executado. Nenhum arquivo do autor foi aberto. Nenhum arquivo foi alterado.

## 6. Veredito do portão

# SURVIVED

**Dois critérios MET, zero achados críticos, zero importantes e dois menores.**

A conclusão vale exclusivamente para a conclusão da fase exploratória v0.5.28. Permanece vigente a suspensão de C1 para trabalho confirmatório, conforme `open-v0528-body.md:9-13`.

O relatório não foi salvo. Uma sessão com permissão de escrita, mediante aprovação do mantenedor, deverá armazená-lo integralmente em `docs/gates/v0.5.28-review.md`, juntamente com os metadados exigidos por `ROADMAP.md:59-67`, para que `/next-phase` possa encontrá-lo.