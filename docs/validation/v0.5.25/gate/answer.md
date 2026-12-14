# Gate review independente | v0.5.25

**Veredito: `REFUTED`**

**Commit auditado:** `012563ac08230a1568a8b547e094e3258306ac7d`  
**Escopo:** Replicate C1, TYC 7188-1606-1, local offline, lock não alcançado.

## 1. Resumo

Os critérios 1 e 2 estão satisfeitos, inclusive após a conferência independente da transcrição privada e das 112 respostas do mantenedor. O critério 3 falhou pelos três bloqueios remanescentes da revisão de congelamento, deixando os critérios 4 e 5 sem execução. **O relatório de limites representa adequadamente essa situação, e C1 permanece sem veredito científico.**

A divulgação obrigatória está presente literalmente no relatório, linhas 7 e 113.

> the author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the author's

A regra de comparação foi estabelecida depois dessa exposição. A fase não constitui confirmação cega.

## 2. Critérios de saída

Referência normativa em `docs/plans/v0.5.25-charter-r2.md:111-131`, conforme `ROADMAP.md:92-110`.

Nas referências abaixo, `V/` representa `docs/validation/v0.5.25/`.

| Critério | Status | Evidência |
|---|---|---|
| 1. Printed numbers | **MET** | `V/e3b/rows.csv:2-55`, `V/e3b/summary.json:2-26`, transcrição privada conferida, `V/reads/answers-final.csv:2-55`. |
| 2. The author's checks | **MET** | `V/e1b/table.csv:2-55`, `V/e1b/summary.json:49-87`, `V/reads/answers-final.csv:56-113`. Correspondência completa e leitura registrada. |
| 3. Locked before running | **NOT MET** | `V/freeze-review/delta-answer.md:1-3,26-102,134`, `V/run-log.jsonl:19`. G1, G2 e G3 permanecem abertos. Não existe lock. |
| 4. Run under the lock, with a verdict | **NOT MET** | Não executado, conforme charter, linha 124, e `V/run-log.jsonl:19`. Ausência de K, E4, outputs científicos e veredito. |
| 5. The author first | **NOT MET** | Não executado, conforme charter, linha 124, e `docs/reports/v0.5.25-report.md:57,78`. Não existe resultado a comunicar. |

**Interpretação dos critérios 4 e 5.** O estado operacional registrado continua sendo `not run`. A classificação `NOT MET` decorre do vocabulário obrigatório deste gate. Não houve execução incompleta que justificasse `INCONCLUSIVE`.

### 2.1. Critério 1 | Conferência independente

Comparei diretamente os registros de E3b com a transcrição privada, usando leitura textual e estrutural independente do matcher do projeto.

| Verificação | Resultado |
|---|---:|
| IDs esperados, distintos e ordenados | 54/54 |
| Correspondência dos trechos de glifos com a transcrição | 54/54 |
| Correspondência de página e linha | 54/54 |
| Ocorrências de tokens conferidas, contando repetições entre linhas | 69 |
| Divergências encontradas | 0 |
| Respostas afirmativas do mantenedor | 54/54 |

Pontos adversariais examinados:

- **C1-09 e C1-10.** As duas ocorrências de `one` são distintas e ordenadas. Não identifiquei reutilização indevida de uma ocorrência dentro da mesma linha.
- **C1-33.** Confirmei `8 × 10⁻⁵`, o sinal negativo sobrescrito, o encerramento da sentença e a separação tipográfica do título seguinte. A evidência sustenta a leitura.
- **C1-43 e C1-49.** Os expoentes e os limites impressos são compatíveis com os registros. Em C1-49, `0.17` permanece exclusivamente impresso, sem comparação.

Evidências em `V/e3b/rows.csv:10-11,34,44,50`, `V/e3b/README.md:22-27` e `V/reads/README.md:15-18`.

A transcrição foi fixada antes do início do matching, conforme `V/e3b/events.jsonl:1-4`.

**Ressalva metodológica.** A regra HL-6 foi desenvolvida após conhecer a disposição gráfica de C1-33. E3b não demonstra generalização independente dessa regra. A leitura humana e a conferência deste gate sustentam a conclusão específica sobre a ocorrência examinada.

### 2.2. Critério 2 | Correspondência estática

A conferência documental e estrutural de E1b produziu os seguintes resultados.

| Verificação | Resultado |
|---|---:|
| Linhas distintas do script registradas | 54 |
| IDs correspondentes ao manifesto | 54 |
| Classes `equivalent` | 8 |
| Classes `justified translation` | 46 |
| `unresolved` registrados | 0 |
| Respostas sobre definições e transformações | 58/58 |

Conferi a correspondência textual das expressões, predicados, escalas, fontes, transformações e formas normalizadas registradas, sem avaliar nenhuma expressão científica.

As decisões especiais de C1-08, C1-23 e C1-49 estão documentadas em `V/e1b/table.csv:9,24,50` e seguem a precedência do charter, linhas 53 a 64.

As duas leituras foram inicialmente publicadas em branco e posteriormente editadas. O mantenedor reconheceu expressamente as versões finais e seus hashes em `V/pack-v0525-body.md:3,37-39`. Aceito essas versões como evidência válida.

**Limite da verificação:** não reabri o script original do autor. A conclusão utiliza a auditoria estática armazenada, sua vinculação ao pin, o código de auditoria e a certificação humana, conforme o escopo autorizado.

## 3. Achados

Nas referências de código, `B/` representa `calibration/v0.5.25/`.

| ID | Severidade | Arquivo e linhas | Problema e impacto | Correção sugerida |
|---|---|---|---|---|
| G1 | **Crítico** | `B/compare/run_c1.py:94-129,219-229` | Caminhos equivalentes em `SHA256SUMS` podem ocultar divergências ou atribuir falsamente um defeito ao autor. | Normalizar caminhos antes da identificação de duplicatas ou recusar representações não canônicas. |
| G2 | **Crítico** | `B/compare/effective.py:62-89,222-242` | Um log antigo pode classificar uma execução concluída como `not_run`, sem parada, mesmo existindo evidência posterior. | Tratar evidências conflitantes como `unresolved`, com parada obrigatória. |
| G3 | **Crítico** | `B/dossier.py:103-149,162-176`, `B/compare/effective.py:159-173` | Arquivos parciais perdidos ou substituídos podem integrar um dossiê certificado. A proveniência pode incluir entradas sem autenticação. | Conferir todo o inventário final e parcial contra os hashes registrados antes de certificar o dossiê. |
| G4 | **Importante** | `V/pack-v0525-body.md:35-41`, `V/errata.md:103-109`, `V/freeze-review/README.md:79-86` | F10 e F11 alteraram o núcleo além do diff especificamente aprovado. A autorização dessas alterações permanece pendente. | Obter decisão explícita do mantenedor sobre a permanência das duas mudanças. |
| G5 | **Importante** | `src/refute/core/claim.py:162-185`, `src/refute/core/canonical.py:37-43` | R11 permite que chaves equivalentes após normalização NFC, introduzidas por merge YAML, ocultem uma alteração do hash da claim. | Recusar colisões após normalização e expansão das chaves. |
| G6 | **Importante** | `src/refute/core/codehash.py:76-84,121-131` | R12 pode ocultar alterações independentes em arquivos da raiz quando `src/` está ausente ou não é diretório. | Preservar a comparação dos arquivos da raiz nesses cenários. |
| G7 | Menor | `B/compare/bundle.py:76-80` | Um `kind` JSON composto pode provocar `TypeError` em vez de recusa controlada. | Validar o tipo antes da consulta ao conjunto. |
| G8 | Menor | `V/errata.md:117-123` | A tabela congelada de disposições omite B1 e B2 da segunda revisão HP e mantém referências a um lock inexistente. | Incorporar as disposições corretas no próximo artefato autorizado, preservando o histórico congelado. |

### Alcance dos achados

**G1 a G3 impedem o lock.** Confirmei os respectivos mecanismos no código e a existência das sete reproduções sintéticas armazenadas.

Os sete testes passam quando os defeitos estão presentes. Portanto, o resultado verde dessas reproduções confirma a existência dos problemas.

Evidências em `V/freeze-review/README.md:57-77` e `V/freeze-review/reproduce_g1_g2_g3.py:24-106`.

G4 exige decisão administrativa. O primeiro commit do pack foi autorizado e coincide integralmente com o diff aprovado. A regra de `CLAUDE.md:102-110` exige a parada antes do primeiro commit em `src/`. Não encontrei fundamento para invalidar retroativamente E1b, E2b ou E3b pelas correções posteriores.

G5 e G6 são riscos reais do núcleo já registrados no backlog. Não encontrei evidência de que tenham afetado os critérios 1 e 2 desta fase.

Referência em `docs/backlog/v0.5.25-freeze-review-findings.md:30-37`.

## 4. Verificações executadas

### 4.1. Integridade criptográfica

Calculei SHA-256 diretamente sobre os bytes dos objetos Git, evitando conversões de finais de linha do Windows.

| Evidência | Resultado |
|---|---|
| 23 arquivos da fase indicados na solicitação | **23/23 conferem** |
| `.claude/commands/gate-review.md` | **Confere** |
| Linha 19 do run log, sem newline | **Confere** |
| Transcrição privada de E3b | **Confere** |
| Arquivos registrados nos before-entries, por commit e caminho distintos | **34/34 conferem** |
| Hashes das saídas das seis execuções | **14/14 conferem** |
| Inventário de E2 e E2b | **11/11 coincidem** |
| Arquivos indexados na revisão de congelamento, linhas 13 a 23 | **11/11 conferem** |

O hash da linha 19 é:

```text
6b606add769b6def23f1f2cd18f9a80547f90ff6ed490966a20e532dfe2447a9
```

O registro identifica corretamente `f47373c0`, os dois pareceres `NOT APPROVABLE` e a ausência de execução científica.

### 4.2. Histórico, aprovações e alterações

Confirmei a seguinte sequência no histórico Git.

| Commit | Evidência |
|---|---|
| `3c5cc1c7` | Charter e condições com os hashes aprovados. |
| `94e130f7` | Abertura e atualização do roadmap. |
| `3de83af3` | Quatro linhas do manifesto corrigidas após E1. |
| `b9881e5d` | Correções dos predicados de C1-08, C1-22 e C1-29. |
| `96f8ddf4` | Versão autorizada para a segunda tentativa. |
| `43896f19` | Registro de RERUN-V0525 anterior aos registros das execuções seguintes. |
| `7a154ff3` | Leituras finais do mantenedor. |
| `0f8a3c4a` | Aplicação exata do pack aprovado. |
| `1bec8b49` | Commit da revisão de congelamento. |
| `f47373c0` | Correções F1 a F14 e único delta. |
| `ff9be9e5` | Registro do lock não alcançado. |
| `012563ac` | Relatório corrigido submetido a este gate. |

Constatações adicionais:

- O manifesto permanece inalterado entre `96f8ddf4` e `HEAD`.
- O run log preserva integralmente o conteúdo anterior em todas as revisões examinadas.
- As seis execuções possuem os respectivos pares antes/depois.
- E3 registrou corretamente a falha de C1-33. A segunda tentativa possui aprovação própria.
- O total registrado de CPU confere com os **15,061 segundos** declarados.
- Não houve alteração das dependências, de `uv.lock` ou dos workflows nessa sequência.

Evidências adicionais em `V/run-log.jsonl:3-19`, `V/rerun-v0525-body.md:1-72` e `V/errata.md:19-24`.

### 4.3. Testes e revisão de congelamento

Recontei os resultados diretamente nos XMLs JUnit armazenados e cruzei os casos com `V/freeze-review/evidence/cases.csv`.

| Evidência | Casos | Passaram | Falharam | Ignorados |
|---|---:|---:|---:|---:|
| Antes das correções | 277 | 181 | 96 | 0 |
| Após as correções | 731 | 731 | 0 | 0 |
| Reprodução de G1 a G3 | 7 | 7 | 0 | 0 |

Das 96 falhas anteriores, 93 estão atribuídas a F1 a F13. As outras três foram excluídas explicitamente da demonstração das correções.

O cruzamento dos resultados armazenados não apresentou divergências.

A configuração de desativação de sockets está em `pyproject.toml:110-112`. Os controles positivos e negativos relevantes existem em `tests/test_v0525_pages.py:190-626` e `tests/test_v0525_c1.py:71-585`.

A preparação da CI utiliza rede, ressalva expressamente tratada em `V/open-v0525-body.md:27`.

**Limitação:** não executei uma nova suíte. O clone não possui `.venv`, e `py -0p` informou ausência de interpretadores instalados. A confirmação dos testes está restrita aos artefatos armazenados e à inspeção estática.

### 4.4. Demais verificações do protocolo

| Verificação | Conclusão |
|---|---|
| Integridade do lock | Inaplicável. Nenhum lock desta fase foi produzido. |
| Ajustes posteriores ao lock | Inaplicável. As alterações anteriores estão documentadas. |
| Holdout cego | Inaplicável ao desenho aprovado. Exposição prévia declarada. |
| Reprodutibilidade científica | Não demonstrada. Não existe execução nem dossiê real. |
| Proveniência e fontes | Registradas em `docs/plans/v0.5.22-charter-sources.md:1-22` e nos registros E1b/E2b/E3b. |
| Exclusões | Desvio HN declarado em `V/errata.md:26-32`, restrito aos dois diretórios sintéticos indicados. |
| Honestidade documental | O relatório distingue leituras, testes sintéticos, falhas e ausência de veredito. |
| Limites anteriores | Os três textos de `docs/reports/v0.5.25-report.md:110-112` coincidem literalmente com `ROADMAP.md:1057-1059`. |

### 4.5. Comandos e limites da sessão

Principais comandos utilizados:

```powershell
git --no-optional-locks status --short --branch
git log -1 --format="%H %s"
git log --oneline 3c5cc1c7..HEAD
git show HEAD:<arquivo>
git ls-tree -r --name-only HEAD calibration/v0.5.25
git diff --stat 3c5cc1c7 HEAD -- src pyproject.toml uv.lock .github
git diff --full-index 0f8a3c4a HEAD -- src
git diff --check 3c5cc1c7 HEAD -- src calibration/v0.5.25 tests
Get-FileHash -Algorithm SHA256 -LiteralPath <transcrição autorizada>
py -0p
```

Também utilizei Node.js em memória para calcular hashes, comparar registros CSV e JSONL, conferir glifos e contar casos JUnit.

O checkout permaneceu sem alterações reportadas. O Git emitiu aviso de acesso negado ao arquivo global de exclusões.

**GitHub:** `gh` está instalado, mas não consultei a rede nem credenciais, respeitando a restrição offline desta revisão. Os comentários e as execuções hospedadas de CI foram avaliados pelos registros versionados. Não confirmei independentemente a situação remota.

Não executei o script do autor, nenhuma expressão do manifesto real, E4, `refute lock`, `refute replicate`, `refute verify` ou qualquer operação de escrita.

## 5. Veredito do portão

# `REFUTED`

O critério 3 está inequivocamente insatisfeito. A única rodada de verificação permitida foi consumida e deixou três bloqueios abertos, conforme `CLAUDE.md:174-179` e `V/freeze-review/delta-answer.md:134`.

**A fase pode ser submetida ao mantenedor para encerramento com limites declarados**, nos termos de `ROADMAP.md:37-43`. Essa decisão permanece exclusivamente com o mantenedor.

O relatório de limites é compatível com as evidências examinadas. Os critérios 1 e 2 permanecem válidos dentro do seu escopo documental. Não existe veredito sobre C1, nem conclusão científica adversa ou favorável ao trabalho do autor.

Nenhum lock, nova tentativa, publicação ou avanço de fase está autorizado por este parecer.

**Registro obrigatório:** uma sessão com acesso de escrita deverá salvar este parecer, mediante aprovação do mantenedor, em `docs/gates/v0.5.25-review.md`, para que `/next-phase` possa encontrá-lo.

