# Auditoria técnica completa do Refute

**Data:** 12/12/2026  
**Branch:** `main`  
**Commit auditado:** `ffc9f462ff3172358a1b1074817e76d0c21f1f17`  
**Versão do pacote:** `0.5.20`  
**Fase científica:** `v0.5.25`, Replicate C1

## 1. Resumo executivo

O Refute possui uma engenharia de reprodutibilidade acima da média para um projeto científico independente. Destacam-se o controle de proveniência, a preocupação com determinismo, a resistência a resultados inconclusivos e a quantidade de testes automatizados.

Minha principal preocupação é que **alguns mecanismos responsáveis por garantir a confiabilidade científica ainda aceitam evidências incompletas ou inconsistentes**.

Isso merece prioridade sobre a expansão do produto.

Encontrei também uma diferença relevante entre a configuração versionada e o ambiente Python instalado, além de oportunidades concretas de redução de memória e complexidade.

### Resultado geral

| Severidade | Quantidade | Interpretação |
|---|---:|---|
| 🔴 **[CRÍTICO]** | 0 | Nenhum confirmado |
| 🟠 **[ALTO]** | 6 | Riscos à integridade, reprodutibilidade e confiabilidade |
| 🟡 **[MÉDIO]** | 9 | Resiliência, segurança, desempenho e manutenção |
| 🔵 **[BAIXO]** | 4 | Qualidade, diagnóstico e experiência de desenvolvimento |
| **Total** | **19** | |

### Minha avaliação arquitetural

| Dimensão | Avaliação |
|---|---:|
| Reprodutibilidade | 8,5/10 |
| Testes automatizados | 9/10 |
| Arquitetura | 7,5/10 |
| Segurança | 7,5/10 |
| Confiabilidade dos mecanismos de verificação | 7/10 |
| Performance e escalabilidade | 6,5/10 |
| Manutenibilidade | 6,5/10 |
| Experiência do desenvolvedor | 7/10 |
| **Avaliação geral** | **7,5/10** |

Essas notas representam meu julgamento de engenharia. A validação científica exige critérios próprios e permanece independente desta avaliação.

**Recomendação principal:** estabilizar os mecanismos de verificação e proveniência antes de ampliar a quantidade de investigações simultâneas ou implementar processamento distribuído.

---

# Fase 1. Reconhecimento e contexto

## 2. Estrutura do repositório

O levantamento identificou **7.435 arquivos versionados**.

```text
refute/
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── release.yml
├── .claude/
├── calibration/
│   ├── v0.2/
│   ├── v0.3/
│   ├── v0.4/
│   ├── v0.5/
│   └── v0.5.25/
├── docs/
│   ├── validation/
│   ├── plans/
│   ├── reports/
│   ├── backlog/
│   └── history/
├── scripts/
├── src/refute/
│   ├── core/
│   ├── packs/
│   │   ├── tess/
│   │   └── ml/
│   ├── selection/
│   ├── demo/
│   ├── cli.py
│   └── drand.py
├── tests/
├── pyproject.toml
├── uv.lock
├── CLAUDE.md
└── ROADMAP.md
```

### Dimensão da base Python

| Diretório | Arquivos Python | Linhas físicas |
|---|---:|---:|
| `src/` | 129 | 47.766 |
| `tests/` | 259 | 81.424 |
| `calibration/` | 101 | 27.311 |
| `scripts/` | 24 | 6.197 |
| `docs/` | 616 | 153.873 |
| `.claude/` | 1 | 1.117 |
| **Total** | **1.130** | **317.688** |

A contagem inclui comentários, linhas vazias, registros históricos e código preservado.

Há aproximadamente **1,7 linha de testes para cada linha de código em `src/`**. É um indicador positivo de investimento em qualidade, embora não substitua uma medição de cobertura.

Todos os 1.130 arquivos Python versionados passaram pela análise sintática com AST.

### Uma particularidade importante

O diretório `docs/` contém 6.224 arquivos versionados e mais código Python do que `src/` e `tests/` somados.

Parte significativa é evidência científica preservada. Essa característica precisa ser considerada em qualquer futura reorganização.

**Não recomendo uma limpeza indiscriminada dos arquivos históricos.** Muitos possuem hashes, compromissos de publicação ou vínculos com decisões anteriores.

---

## 3. Stack tecnológica e ambiente

| Componente | Tecnologia ou versão identificada |
|---|---|
| Linguagem | Python ≥ 3.12 |
| Python local | 3.13.16 |
| Gerenciamento de dependências | uv 0.12.24 |
| Empacotamento | Hatchling |
| CLI | Typer 0.27.2 |
| Validação de dados | Pydantic 2.13.5 |
| Configurações | PyYAML 6.0.3 |
| Computação numérica | NumPy 2.5.3 |
| Computação científica | SciPy 1.18.1 |
| Astronomia | Astropy 8.0.1 |
| Curvas de luz | Lightkurve 2.6.0 |
| Consultas astronômicas | Astroquery 0.4.11 |
| Visualização | Matplotlib 3.11.2 |
| Dados colunares | PyArrow 25.0.1 |
| Testes | pytest 9.1.1 |
| Lint e formatação | Ruff 0.16.9 |
| Detecção de segredos | Gitleaks 8.30.1 |
| Automação | GitHub Actions |
| Isolamento experimental | Docker, Hyper-V e JEA |
| Persistência | Arquivos, JSON, JSONL, YAML, CSV e manifests |
| Integridade | SHA-256, Git, locks e registros encadeados |

**Evidências:** [pyproject.toml](./pyproject.toml), [uv.lock](./uv.lock) e [.python-version](./.python-version).

### Pontos positivos

- Versões exatas de Python e uv.
- Lock de dependências versionado.
- Política de espera de sete dias para atualizações.
- Execução científica determinística.
- Controle explícito de afinidade de CPU.
- Separação entre processamento de CPU e operações de I/O.
- Instalação extensível por meio de entry points.
- Testes com acesso à rede desabilitado por padrão.

### Divergência encontrada

| Dependência | `uv.lock` | Ambiente local |
|---|---:|---:|
| `filelock` | 4.3.2 | **4.2.4** |

Essa diferença possui implicações de segurança e está detalhada no achado M01.

---

## 4. Arquitetura e propósito real do produto

O Refute está evoluindo para uma plataforma de investigação científica reproduzível.

Atualmente existem três grandes responsabilidades.

- **Discover:** procurar sinais e submetê-los a tentativas de refutação.
- **Calibrate:** medir o comportamento dos testes contra casos conhecidos e sintéticos.
- **Replicate:** verificar a capacidade de reprodução de resultados publicados.

### Fluxo arquitetural identificado

```text
                 CLI / Typer
                      │
              Leitura da Claim
                      │
             Validação do Schema
                      │
               Lock e SHA-256
                      │
             Verificação de dados
                      │
          ┌───────────┴───────────┐
          │                       │
       Pack TESS               Pack ML
          │                       │
      Análise e                Reprodução
      falsificação             experimental
          │                       │
          └───────────┬───────────┘
                      │
             Agregação determinística
                      │
                 Veredicto
                      │
           Dossiê e proveniência
                      │
              Revisão e auditoria
```

### Avaliação das camadas

| Camada | Avaliação |
|---|---|
| `core/` | Boa separação conceitual, com oportunidades de reforçar contratos |
| `packs/tess/` | Sofisticado, porém crescente em complexidade e versões coexistentes |
| `packs/ml/` | Preocupação consistente com isolamento e atribuição de falhas |
| `selection/` | Boa orientação à seleção reproduzível |
| `calibration/` | Forte preservação histórica, com fragmentação operacional |
| `scripts/` | Importante para governança, porém parcialmente dependente do Windows |
| `docs/` | Grande patrimônio de evidências e decisões |

O princípio mais valioso do projeto continua sendo **agentes propõem e código determinístico decide**.

Recomendo preservá-lo em qualquer evolução.

---

## 5. Histórico recente do Git

Executei o comando solicitado.

```bash
git log -n 20 --oneline
```

### Distribuição dos commits

| Data | Commits |
|---|---:|
| 10/12/2026 | 2 |
| 11/12/2026 | 7 |
| 12/12/2026 | 11 |
| **Total** | **20** |

Todos os 20 commits fazem referência à issue `#218`.

### Hotspots recentes

| Arquivo | Alterações nos últimos 20 commits |
|---|---:|
| `docs/validation/v0.5.25/run-log.jsonl` | 7 |
| `calibration/v0.5.25/record.py` | 3 |
| `calibration/v0.5.25/c1_manifest.csv` | 3 |
| `calibration/v0.5.25/pins.json` | 3 |
| `calibration/v0.5.25/README.md` | 3 |
| `tests/test_v0525_c1.py` | 3 |
| `tests/test_v0525_pages.py` | 3 |
| `docs/validation/v0.5.25/errata.md` | 3 |

O intervalo analisado apresentou:

- 98 arquivos alterados.
- 13.025 linhas adicionadas.
- 303 linhas removidas.
- Nenhuma alteração em `src/`.

### Diagnóstico

O desenvolvimento recente está concentrado na infraestrutura de evidências, na interpretação de números publicados e nas regras de execução de C1.

O histórico mostra um projeto com forte preocupação em corrigir e documentar problemas antes da execução.

Também revela um risco operacional. Uma parcela significativa do esforço está sendo consumida pela própria infraestrutura de governança.

### Estado científico atual

Segundo [ROADMAP.md, linhas 92 a 134](./ROADMAP.md#L92), a fase aberta é a v0.5.25.

| Etapa | Estado registrado |
|---|---|
| E1, auditoria das 54 verificações | Concluída na primeira tentativa |
| E2, integridade dos inputs | Passou na primeira tentativa |
| E3, conferência do artigo | 53 correspondências em 54 |
| C1-33 | `unresolved` |
| Correções HL-1 a HL-6 | Implementadas |
| E1b, E2b e E3b | Ainda sem execução registrada |
| Lock científico | **Bloqueado** |
| Veredicto C1 | **Inexistente** |

Fontes: [registro E3](./docs/validation/v0.5.25/e3/README.md), [correções HM](./docs/validation/v0.5.25/tools-hm/README.md) e [erratas](./docs/validation/v0.5.25/errata.md).

Os registros anteriores permanecem válidos como evidência do que foi executado naquela ocasião. As ferramentas corrigidas ainda precisam seguir o processo de autorização definido pelo projeto.

---

## 6. Testes automatizados e linha de base

Executei a suíte completa em uma cópia temporária isolada do commit auditado, distribuída em 12 grupos de execução, respeitando a afinidade de CPU de 8 a 31.

Foram utilizados os 235 arquivos de testes coletáveis.

### Resultado da primeira execução

| Indicador | Resultado |
|---|---:|
| Casos distintos | 6.978 |
| Aprovados | 6.825 |
| Falhas | 11 |
| Erros de preparação | 31 |
| Ignorados | 99 |
| Falhas esperadas (`xfail`) | 12 |

Os números foram extraídos dos arquivos JUnit XML.

### Investigação das 42 ocorrências

| Origem | Casos | Diagnóstico |
|---|---:|---|
| Scripts de VM | 35 | Resolução de módulos do Windows PowerShell |
| Leitores de datasets ML | 4 | Ambiente virtual simplificado da cópia isolada |
| Demonstração pela CLI | 1 | Executável ausente na primeira cópia |
| Lançador de processos | 1 | Resolução do cmdlet `Get-FileHash` |
| Validação de arquivo externo | 1 | Diretório temporário dentro da árvore do projeto |

Reexecutei especificamente os 42 casos com o interpretador original, a resolução adequada dos módulos do PowerShell e diretórios temporários compatíveis.

**Os 42 passaram.**

Comparei os identificadores dos testes nos XMLs para garantir que a repetição cobriu exatamente as ocorrências originais.

### Resultado consolidado

| Indicador | Resultado |
|---|---:|
| ✅ Aprovados entre as duas execuções | **6.867** |
| ❌ Falhas persistentes | **0** |
| ❌ Erros persistentes | **0** |
| Ignorados | 99 |
| Falhas esperadas | 12 |

**Limitação:** esse é um resultado consolidado de duas execuções. Não houve uma segunda execução integral dos 6.978 casos em ambiente uniforme.

Os 322 testes específicos da v0.5.25 passaram na primeira execução.

### Demais verificações

| Verificação | Resultado |
|---|---|
| Ruff lint | ✅ Aprovado |
| Ruff format | ✅ Aprovado |
| Análise sintática AST | ✅ Aprovada |
| `uv pip check` | ✅ Compatibilidade das dependências instaladas |
| Auditoria do lock com OSV, Windows | ✅ Sem vulnerabilidades conhecidas reportadas |
| Auditoria do lock com OSV, Linux | ✅ Sem vulnerabilidades conhecidas reportadas |
| Correspondência da `.venv` com o lock | ⚠️ Divergência em `filelock` |
| Cobertura percentual de código | Não medida |
| Validação científica | Não realizada |

Os relatórios temporários podem ser consultados em [resultados JUnit](./.cache/qa6d0b3a/.cache/results/), incluindo a [repetição dos 42 casos](./.cache/qa6d0b3a/.cache/results/corrected.xml).

---

## 7. CI/CD e qualidade contínua

Arquivos analisados:

- [ci.yml](./.github/workflows/ci.yml)
- [release.yml](./.github/workflows/release.yml)
- [.pre-commit-config.yaml](./.pre-commit-config.yaml)
- [ci_plan.py](./scripts/ci_plan.py)
- [ci_shard.py](./scripts/ci_shard.py)
- [lane.py](./scripts/lane.py)

### Controles existentes

- Matriz Windows e Ubuntu.
- Python 3.12.15 e 3.13.16.
- Oito grupos de testes no CI.
- Estratégias `full`, `fast`, `docs` e `record-only`.
- Verificação de alterações protegidas.
- Actions fixadas por SHA.
- Credenciais de checkout restritas.
- Publicação via Trusted Publishing e OIDC.
- Timeout por teste.
- Registros JUnit.
- Verificação dos identificadores coletados.

### Lacunas identificadas

- Ausência de análise estática de tipos obrigatória.
- Ausência de medição contínua de cobertura.
- Auditoria de vulnerabilidades fora do fluxo principal de CI.
- Dependência de alguns comportamentos específicos do Windows.
- Duração elevada de determinadas fixtures científicas.

O desenho da pipeline é sólido. A execução local também demonstrou que a configuração do ambiente merece o mesmo rigor aplicado ao código.

---

# Fase 2. Diagnóstico e caça aos bugs

## 8. Critérios de classificação

| Severidade | Critério |
|---|---|
| **[CRÍTICO]** | Comprometimento grave ou corrupção comprovada com impacto amplo |
| **[ALTO]** | Possibilidade de aceitar evidência incorreta, produzir conclusão indevida ou perder integridade |
| **[MÉDIO]** | Falhas condicionais, segurança, consumo excessivo ou manutenção relevante |
| **[BAIXO]** | Diagnóstico, robustez complementar e experiência de desenvolvimento |

Para cada achado, diferencio reprodução sintética, inspeção estática e medição.

---

# 9. Achados de severidade alta

## A01. [ALTO] Comparação de dossiês aceita resultados incompletos

**Evidência:** reproduzida sinteticamente.

**Localização:** [dossier.py, linhas 139 a 181](./src/refute/core/dossier.py#L139) e [cli.py, linha 321](./src/refute/cli.py#L321).

### Problema

A função `compare_dossiers()` utiliza valores padrão quando determinados campos estão ausentes.

Dois documentos sem veredicto, sem testes e sem valores relevantes podem ser considerados equivalentes se os demais elementos comparados também coincidirem.

### Reprodução

| Entrada sintética | Resultado observado |
|---|---|
| Dois `verdict.json` vazios e listas de arquivos vazias | Nenhuma diferença |
| `tests: null` | `TypeError` |
| Valor booleano `true` comparado com número `1` | Considerados iguais |

A CLI utiliza o resultado desse comparador para informar que os resultados principais foram reproduzidos.

### Impacto

Possibilidade de uma reprodução aparentemente bem-sucedida sem evidência suficiente.

Não encontrei evidência de que isso tenha alterado um resultado científico publicado.

### Resolução recomendada

- Validar o schema dos dois documentos antes da comparação.
- Exigir os campos obrigatórios conforme a versão do dossiê.
- Rejeitar nomes de testes repetidos.
- Separar ausência, valor nulo, booleano e número.
- Distinguir integridade, completude e equivalência científica.

**Prioridade máxima dentro do núcleo do produto.**

---

## A02. [ALTO] Cobertura inválida pode resultar em `SURVIVED`

**Evidência:** reproduzida sinteticamente.

**Localização:** [verdict.py, linhas 103 a 139](./src/refute/core/verdict.py#L103), [verdict.py, linha 235](./src/refute/core/verdict.py#L235) e [calibration.py, linha 41](./src/refute/packs/tess/calibration.py#L41).

### Problema

`TestResult.from_dict()` recebe a cobertura sem validar seu tipo.

A função `enforce_coverage()` verifica essencialmente se o valor é positivo.

### Resultados observados

| Cobertura recebida | Resultado |
|---|---|
| `0` | `INCONCLUSIVE` |
| `None` | `INCONCLUSIVE` |
| `True` | **`SURVIVED`** |
| `0.5` | **`SURVIVED`** |
| `"1"` | Exceção `TypeError` |

Os testes utilizaram um único resultado de controle com status `PASS`.

### Causa

As anotações de tipo das dataclasses não executam validação automática em tempo de execução. Além disso, Python trata booleanos como uma especialização de inteiros.

### Impacto

Um produtor de resultados defeituoso ou uma desserialização inconsistente pode satisfazer indevidamente o requisito de cobertura.

### Resolução recomendada

Exigir cobertura inteira, explicitamente excluindo booleanos, e validar sua unidade e domínio.

A ausência de cobertura válida deve impedir uma conclusão positiva.

---

## A03. [ALTO] Dossiê TESS pode declarar arquivos que não foram analisados

**Evidência:** reproduzida sinteticamente.

**Localização:** [adapter.py, linhas 774 a 896](./src/refute/packs/tess/adapter.py#L774) e [pipeline.py, linhas 922 a 960](./src/refute/packs/tess/pipeline.py#L922).

### Problema

O carregador filtra os arquivos de pixels conforme o estágio da investigação e o limite de setores.

Entretanto, `data_manifest()` percorre os arquivos de pixels presentes no manifesto original do cache.

### Reprodução

Construí uma entrada sintética contendo uma curva de luz e um arquivo de pixels fora do limite solicitado.

| Elemento | Resultado |
|---|---|
| Leitura de pixels habilitada | Não |
| Arquivos efetivamente verificados | Curva de luz |
| Arquivos declarados no manifesto do dossiê | Curva de luz e pixels |

### Impacto

- Proveniência imprecisa.
- Comparações entre dossiês potencialmente enganosas.
- Dificuldade para demonstrar quais dados participaram da decisão.
- Possibilidade de reprovar uma reprodução por alterações em um arquivo que não influenciou o resultado.

Não observei leitura indevida dos pixels nesse controle. A inconsistência está no registro de proveniência.

### Resolução recomendada

Registrar separadamente:

- Arquivos disponíveis.
- Arquivos selecionados.
- Arquivos efetivamente lidos e verificados.
- Arquivos excluídos, com justificativa.

Essa distinção é especialmente importante no Discover.

---

## A04. [ALTO] Janela de inconsistência entre verificação e execução

**Evidência:** inspeção estática.

**Localização:** [run.py, linhas 286 a 293](./src/refute/core/run.py#L286) e [run.py, linhas 392 a 412](./src/refute/core/run.py#L392).

Também identifiquei o padrão em [audit_checks.py, linhas 763 a 767](./calibration/v0.5.25/audit_b/audit_checks.py#L763) e [page_check.py, linhas 331 a 346](./calibration/v0.5.25/revalidation/page_check.py#L331).

### Problema

Determinados arquivos são verificados e posteriormente lidos novamente.

```text
Verificação do arquivo
         │
         ▼
   Hash aprovado
         │
   Possível mudança
         │
         ▼
    Nova leitura
         │
         ▼
Execução ou documentação
```

Esse padrão é conhecido como TOCTOU, uma condição de corrida entre o momento da verificação e o momento do uso.

### Impacto

O conteúdo analisado ou anexado ao dossiê pode divergir do conteúdo anteriormente verificado.

Na fase atual, a condição C-36 já reconhece a necessidade de utilizar uma configuração congelada durante toda a avaliação.

### Resolução recomendada

- Ler cada configuração uma única vez.
- Calcular o hash dos bytes lidos.
- Interpretar exatamente esses bytes.
- Compartilhar uma representação imutável entre análise e proveniência.

A revisão deve respeitar a compatibilidade dos resultados históricos.

---

## A05. [ALTO] Medição incompleta pode ser interpretada como consumo zero

**Evidência:** reprodução sintética e inspeção estática.

**Localização:** [record.py, linhas 108 a 130](./calibration/v0.5.25/record.py#L108), [record.py, linha 197](./calibration/v0.5.25/record.py#L197) e [record.py, linhas 312 a 352](./calibration/v0.5.25/record.py#L312).

### Problema

A função `cpu_used()` converte consumo ausente ou nulo para zero.

A contabilização de disco percorre a árvore utilizando `Path.rglob()`.

No Python 3.13, erros de leitura durante a enumeração podem ser suprimidos, inclusive erros de permissão. Esse comportamento está documentado no [manual oficial do pathlib](https://docs.python.org/3.13/library/pathlib.html#pathlib.Path.rglob).

### Reprodução

| Cenário sintético | Resultado observado |
|---|---|
| Registro anterior com CPU nula | Consumo de 0 segundos |
| Erro simulado na enumeração de diretório | Inventário vazio |
| Registro anterior com saída zero, CPU ausente e limite excedido | Próxima etapa admitida pela função `refusal()` |

### Ressalva importante

O gravador atual registra explicitamente diversas falhas com `interrupted`, e os testes HM cobrem parte delas.

A reprodução demonstra uma fragilidade diante de registros incompletos e enumerações parcialmente malsucedidas. Os registros reais de E1, E2 e E3 possuem medições de CPU.

### Impacto

A evidência de cumprimento dos limites pode ficar incompleta sem que a automação identifique a incerteza.

A condição [C-26](./docs/plans/v0.5.25-conditions-r2.md#L72) determina que consumo materialmente incerto deve provocar uma parada.

### Resolução recomendada

- Representar explicitamente consumo conhecido, desconhecido e interrompido.
- Validar a estrutura das entradas anteriores.
- Utilizar enumeração que propague erros.
- Separar limite excedido de medição inconclusiva.
- Preservar a distinção entre controle operacional humano e enforcement automatizado.

**Este é o achado mais diretamente relacionado à fase v0.5.25.**

---

## A06. [ALTO] Concorrência nas gravações de registros e locks

**Evidência:** inspeção estática. Não provoquei concorrência real sobre os registros.

**Localização:**

- [ledger.py, linhas 87 a 94](./src/refute/core/ledger.py#L87)
- [lock.py, linhas 360 a 438](./src/refute/core/lock.py#L360)
- [record.py, linhas 208 a 245](./calibration/v0.5.25/record.py#L208)

### Problema

Existem operações de leitura, validação e escrita realizadas separadamente, sem uma exclusão mútua que cubra toda a transação lógica.

Dois processos podem consultar o mesmo estado anterior antes de qualquer um concluir sua gravação.

### Impacto potencial

- Sequências repetidas no ledger.
- Registros incompatíveis com a cadeia anterior.
- História de lock divergente do arquivo efetivo.
- Dupla admissão de uma execução em clones distintos.

A disciplina de execução por um operador reduz o risco atual. A vulnerabilidade operacional cresce conforme aumenta o paralelismo.

### Resolução recomendada

Introduzir exclusão mútua por recurso e validar novamente o estado dentro da seção protegida.

Para gravações com múltiplos arquivos, definir também um mecanismo explícito de recuperação após interrupção.

---

# 10. Achados de severidade média

## M01. [MÉDIO] Ambiente local utiliza dependência com vulnerabilidades conhecidas

**Evidência:** confirmada no ambiente e no banco OSV.

**Localização:** [uv.lock, linhas 859 a 864](./uv.lock#L859).

O commit `950b08ce` atualizou `filelock` de 4.2.4 para 4.3.2.

A `.venv` permanece com 4.2.4.

A consulta ao OSV retornou **30 registros de vulnerabilidade para a versão instalada**.

Um exemplo é o [GHSA-57mc-wxv7-332q](https://github.com/advisories/GHSA-57mc-wxv7-332q), aplicável ao Windows e corrigido na versão 4.3.0.

### Impacto

Exposição no ambiente de desenvolvimento, principalmente pela cadeia de dependências do `pre-commit`.

A auditoria do lock versionado retornou zero vulnerabilidades conhecidas nos dois ambientes consultados.

Não confirmei exploração, comprometimento ou exposição equivalente no pacote distribuído aos usuários.

### Resolução recomendada

Sincronizar futuramente o ambiente com o lock aprovado e adicionar uma verificação automática de divergência.

**Nenhuma dependência foi atualizada nesta auditoria.**

---

## M02. [MÉDIO] YAML aceita chaves duplicadas silenciosamente

**Evidência:** reproduzida.

**Localização:** [claim.py, linhas 148 a 158](./src/refute/core/claim.py#L148) e [schema.py, linha 2214](./src/refute/packs/ml/schema.py#L2214).

O YAML sintético abaixo foi interpretado utilizando apenas a última ocorrência.

```yaml
test_plan:
  threshold: 10
  threshold: 1
```

O valor efetivamente carregado foi `1`.

### Impacto

Uma configuração científica pode conter um erro de autoria que desaparece antes da validação do Pydantic.

### Resolução recomendada

Implementar leitura estrita de YAML, rejeitando duplicidades antes da resolução dos modelos e do cálculo dos hashes.

---

## M03. [MÉDIO] Ledger inexistente pode ser considerado válido

**Evidência:** reproduzida.

**Localização:** [ledger.py, linhas 45 a 56](./src/refute/core/ledger.py#L45) e [ledger.py, linha 134](./src/refute/core/ledger.py#L134).

### Problema

`read_events()` retorna uma lista vazia quando o arquivo não existe.

`verify_file()` pode retornar uma lista vazia de problemas quando nenhum hash de referência é fornecido.

Também confirmei que um campo adicional fora da lista `FIELDS` não altera a verificação do hash do evento.

### Impacto

A chamada de verificação isolada não distingue satisfatoriamente ausência do arquivo, cadeia vazia e cadeia válida.

### Resolução recomendada

Explicitar os estados:

- `MISSING`
- `EMPTY`
- `VALID`
- `INVALID`

Definir ainda uma política explícita para campos adicionais dentro do schema do ledger.

---

## M04. [MÉDIO] Manifestos aceitam caminhos repetidos e conteúdo vazio

**Evidência:** reproduzida.

**Localização:** [dossier.py, linhas 110 a 136](./src/refute/core/dossier.py#L110).

O leitor converte as entradas em um dicionário diretamente.

Quando o mesmo caminho aparece duas vezes, a última entrada substitui a anterior.

Um manifesto vazio associado a uma árvore vazia também pode passar na verificação estrutural atual.

### Impacto

Dificuldade para detectar perda de conteúdo, corrupção semântica ou manifestos ambíguos.

### Resolução recomendada

Validar formato, tamanho do SHA-256, caminhos únicos e inventário mínimo esperado conforme o tipo de dossiê.

---

## M05. [MÉDIO] Repetições automáticas para falhas permanentes

**Evidência:** reproduzida com espera simulada.

**Localização:** [run.py, linhas 182 a 199](./src/refute/core/run.py#L182).

`_fetch_one()` trata qualquer `Exception` como potencialmente transitória.

Um `ValueError` determinístico provocou três tentativas e esperas programadas de 10 e 20 segundos.

| Alvos com erro permanente | Espera acumulada programada |
|---:|---:|
| 1 | 30 segundos |
| 100 | 50 minutos |
| 1.000 | 8h20min |

Os dois últimos valores são projeções aritméticas, considerando processamento sequencial.

### Resolução recomendada

Classificar falhas em transitórias, permanentes, configuração inválida e integridade comprometida.

Aplicar retries apenas quando existir possibilidade concreta de recuperação.

---

## M06. [MÉDIO] Leitores ML consomem memória excessiva

**Evidência:** medida com dados sintéticos.

**Localização:** [readers.py, linhas 45 a 120](./src/refute/packs/ml/readers.py#L45).

O leitor CSV carrega o arquivo, decodifica o conteúdo e materializa todas as linhas na memória para contá-las.

A operação também pode repetir a leitura do mesmo arquivo para diferentes divisões do dataset.

### Medição realizada

| Indicador | Resultado |
|---|---:|
| Linhas sintéticas | 100.000 |
| Tamanho de entrada | 1,50 MB |
| Leituras do arquivo simuladas | 2 |
| Pico de alocações Python | 30,62 MB |
| Tempo observado | 2,04 segundos |

O pico foi aproximadamente 20 vezes o tamanho da entrada, nesse cenário específico.

A medição foi realizada com `tracemalloc` durante outras atividades de teste. Não representa um benchmark isolado de produção.

### Resolução recomendada

- Contagem incremental das linhas.
- Leitura em fluxo de arquivos comprimidos.
- Cache dos resultados por arquivo, formato e seletor.
- Uso de metadados quando o formato permitir.

---

## M07. [MÉDIO] Compactação materializa arquivos completos na memória

**Evidência:** inspeção estática.

**Localização:** [dossier.py, linhas 257 a 296](./src/refute/core/dossier.py#L257).

A função `write_archive()` utiliza `read_bytes()` para os arquivos individuais e novamente para calcular o hash do ZIP completo.

### Impacto

Dossiês grandes podem exigir alocações elevadas de memória durante a exportação.

O próprio projeto já possui uma implementação incremental de SHA-256 em [hashing.py, linha 15](./src/refute/core/hashing.py#L15).

### Resolução recomendada

Utilizar escrita incremental no ZIP e cálculo do hash em blocos, preservando o formato determinístico dos arquivos anteriores.

---

## M08. [MÉDIO] Informações internas podem chegar aos dossiês exportados

**Evidência:** inspeção estática.

**Localização:** [run.py, linhas 150 a 171](./src/refute/core/run.py#L150) e [pipeline.py, linhas 1212 a 1225](./src/refute/packs/tess/pipeline.py#L1212).

Exceções completas e mensagens de bibliotecas externas podem ser incorporadas aos resultados.

### Risco

Dependendo da exceção, o dossiê pode carregar caminhos locais, identificadores do ambiente ou detalhes internos da comunicação com serviços externos.

Não identifiquei uma credencial efetivamente exposta por esse caminho.

### Resolução recomendada

Separar diagnóstico privado de evidência destinada à distribuição.

O dossiê público deve receber códigos de erro, descrição sanitizada e referências verificáveis.

---

## M09. [MÉDIO] Registro de promoção com tipo inesperado quebra a execução

**Evidência:** reproduzida.

**Localização:** [schema.py, linhas 151 a 181](./src/refute/packs/tess/schema.py#L151) e [run.py, linhas 485 a 503](./src/refute/core/run.py#L485).

O campo `n_chosen` é verificado contra uma lista de valores numéricos permitidos.

Um valor como `100.0` pode satisfazer essa comparação e posteriormente falhar quando utilizado para fatiar uma lista.

O resultado observado foi `TypeError`.

### Impacto

Uma entrada externa inesperada encerra a operação sem o diagnóstico controlado esperado.

### Resolução recomendada

Criar um modelo tipado estrito para o registro de promoção antes da validação científica.

---

# 11. Achados de severidade baixa

| ID | Problema e localização | Resolução recomendada |
|---|---|---|
| **B01 [BAIXO]** | [run.py, 392 a 412](./src/refute/core/run.py#L392). Claim e lock são relidos para cada alvo. | Ler os bytes uma vez por execução. |
| **B02 [BAIXO]** | [runner.py, 116 a 150](./src/refute/core/runner.py#L116). A restauração do ambiente global pode interferir em outras threads do mesmo processo. | Restringir a restauração às variáveis efetivamente alteradas. |
| **B03 [BAIXO]** | [discover/steps.py, 484 a 532](./src/refute/packs/tess/discover/steps.py#L484). A documentação da verificação offline do sorteio diverge do comportamento conservador implementado. | Atualizar a descrição para refletir a recusa offline. |
| **B04 [BAIXO]** | [pyproject.toml](./pyproject.toml) e [ci.yml](./.github/workflows/ci.yml). Ausência de análise estática obrigatória de tipos e de medição contínua de cobertura. | Adotar gradualmente verificações de tipo e cobertura de branches. |

---

# 12. Auditoria de segurança e credenciais

## 12.1. Varredura do histórico Git

Executei o Gitleaks 8.30.1 sobre o histórico alcançável pelo `HEAD`.

| Indicador | Resultado |
|---|---:|
| Commits examinados | 1.953 |
| Volume analisado | Aproximadamente 474 MB |
| Alertas brutos | 8.728 |
| Alertas com padrão hexadecimal de 64 caracteres | 7.848 |
| Alertas em `src/` | 0 |
| Alertas em `scripts/` | 0 |
| Alertas nos últimos 20 commits | 3 |

### Interpretação

A maior parte dos alertas corresponde a campos como:

- `logical_key`
- `draw_key`
- `target_key`
- `unit_key`
- Hashes de registros e manifestos.

Os três alertas recentes foram rastreados até hashes SHA-256 associados ao arquivo `tokens.csv`, em [run-log.jsonl](./docs/validation/v0.5.25/run-log.jsonl).

Também identifiquei ocorrências de `TOKEN` utilizadas como identificadores textuais de aprovação, como em [bh0_check.py, linha 27](./docs/validation/v0.5.13/tools/bh0_check.py#L27).

**Conclusão:** nenhuma credencial real foi confirmada na investigação realizada.

Não classifiquei manualmente, individualmente, todos os 8.728 alertas históricos. Portanto, não seria correto garantir ausência absoluta de segredos.

## 12.2. Outros controles de segurança

| Controle | Avaliação |
|---|---|
| Tokens de publicação de longa duração | Boa arquitetura com OIDC |
| Actions fixadas por SHA | Adequado |
| Permissões globais de release | Restritivas |
| Carregamento de dados NumPy no leitor comum | Uso de `allow_pickle=False` |
| Tratamento de arquivos externos | Diversas verificações de hash |
| Arquivos de contato dos autores | Separação em diretório privado |
| Código externo de artigos | Arquitetura específica de isolamento |
| Tratamento de mensagens de erro | Merece sanitização |
| Dependências locais | Divergência confirmada |

A análise de segurança foi defensiva, baseada em configuração, código, histórico e dependências. Não realizei testes ofensivos, nem executei código científico externo.

---

# 13. Performance e escalabilidade

## 13.1. Testes mais demorados

Os tempos abaixo foram extraídos dos arquivos JUnit.

| Teste | Tempo observado |
|---|---:|
| `test_v0511_identity.py` | 1.069,9 s |
| `test_ebcatalog_own_tic_e2e.py` | 685,4 s |
| `test_v051_wp5.py` | 581,8 s |
| `test_holdout_train_validity_e2e.py` | 475,9 s |

Referências:

- [test_v0511_identity.py, linha 51](./tests/test_v0511_identity.py#L51)
- [test_ebcatalog_own_tic_e2e.py, linha 53](./tests/test_ebcatalog_own_tic_e2e.py#L53)
- [test_v051_wp5.py](./tests/test_v051_wp5.py)
- [test_holdout_train_validity_e2e.py, linha 33](./tests/test_holdout_train_validity_e2e.py#L33)

Os tempos incluem preparação de fixtures compartilhadas.

O grupo mais demorado levou aproximadamente **38 minutos e 38 segundos**.

Essa execução utilizou grupos concorrentes e dois workers configurados por grupo. Não constitui uma medição isolada da velocidade dos algoritmos.

## 13.2. Principais oportunidades

| Prioridade | Gargalo | Potencial |
|---|---|---|
| Alta | Leituras repetidas nos datasets ML | Redução de I/O e memória |
| Alta | Retries indiscriminados | Redução de espera desnecessária |
| Alta | Materialização completa de arquivos ZIP | Redução do pico de memória |
| Média | Distribuição desigual dos grupos de testes | Redução do tempo de CI |
| Média | Serialização repetida de tarefas e anexos | Melhor aproveitamento dos processos |
| Média | Recomputação de fixtures determinísticas | Redução de trabalho repetitivo |

Não identifiquei um banco relacional que justifique uma análise tradicional de queries N+1. O equivalente relevante aqui são leituras repetidas de arquivos e reconstruções sucessivas de dados.

Também não confirmei vazamento persistente de memória. O achado M06 demonstra pressão de memória durante uma operação específica.

### Sobre paralelizar os downloads

O processamento sequencial em [run.py, linhas 358 a 363](./src/refute/core/run.py#L358) possui uma justificativa histórica explícita. Downloads concorrentes já produziram arquivos truncados.

Não recomendo simplesmente adicionar `asyncio` ou aumentar o número de threads.

Primeiro seria necessário garantir isolamento de destino, escrita atômica, verificação integral e equivalência das evidências.

---

# 14. Dívida técnica e arquitetura

## 14.1. Módulos de maior complexidade estrutural

| Arquivo | Linhas |
|---|---:|
| [ml/schema.py](./src/refute/packs/ml/schema.py) | 2.357 |
| [tess/holdout.py](./src/refute/packs/tess/holdout.py) | 1.998 |
| [ml/integration.py](./src/refute/packs/ml/integration.py) | 1.843 |
| [ml/production.py](./src/refute/packs/ml/production.py) | 1.554 |
| [tess/screen_d5.py](./src/refute/packs/tess/screen_d5.py) | 1.371 |
| [tess/pipeline.py](./src/refute/packs/tess/pipeline.py) | 1.247 |
| [scripts/lane.py](./scripts/lane.py) | 1.192 |
| [tess/battery.py](./src/refute/packs/tess/battery.py) | 1.059 |

O tamanho isolado não constitui um defeito. O risco aparece quando um módulo concentra diversas responsabilidades e regras científicas que evoluem em ritmos diferentes.

### Exemplo prioritário

[ml/integration.py](./src/refute/packs/ml/integration.py) concentra validações, interpretação de evidências, agregações e integração com o fluxo experimental.

Uma decomposição futura poderia separar:

```text
ml/
├── contracts/
├── evidence/
├── evaluation/
├── orchestration/
├── environment/
└── reporting/
```

A migração precisaria ser incremental, com testes de equivalência científica e compatibilidade histórica.

## 14.2. Coexistência de versões

O TESS mantém diversos caminhos simultâneos.

```text
battery.py
battery_v5.py
battery_v51.py
battery_v51_diff.py
battery_v52.py

pipeline.py
pipeline_v52.py
```

Essa coexistência é parcialmente necessária para preservar resultados reproduzíveis.

Minha recomendação é introduzir futuramente um registro explícito de implementações por versão e uma matriz de compatibilidade.

Isso reduziria a proliferação de condicionais sem apagar comportamentos anteriores.

## 14.3. Tratamento genérico de exceções

A varredura AST encontrou 51 tratamentos amplos de exceções no núcleo, scripts e ferramentas da fase atual.

Doze possuem retorno, continuação ou descarte imediato como primeira operação.

Esses números representam locais que merecem revisão. Não significam 51 bugs.

Existem casos intencionais e adequados, como uma posição astronômica desconhecida quando não é possível interpretar os dados WCS.

O objetivo deve ser evitar que erros distintos produzam evidências indistinguíveis.

---

# Fase 3. Evolução e novas funcionalidades

## 15. Quick Wins

As estimativas representam esforço preliminar de engenharia, sem incluir aprovações científicas ou tempo de revisão independente.

| Melhoria | Impacto | Esforço estimado |
|---|---|---:|
| Verificação de correspondência entre `.venv` e `uv.lock` | Alto | 2 a 4 horas |
| Rejeição de cobertura inválida | Alto | 2 a 4 horas |
| Rejeição de chaves YAML duplicadas | Alto | 3 a 6 horas |
| Validação estrutural de dossiês | Alto | 1 a 2 dias |
| Classificação dos retries | Alto | 4 a 8 horas |
| Sanitização de erros exportáveis | Alto | 1 dia |
| Hash incremental dos ZIPs | Médio | 2 a 4 horas |
| Contagem incremental dos CSVs | Alto | 4 a 8 horas |
| Validação estrita da promoção | Médio | 3 a 6 horas |
| Diagnóstico do ambiente PowerShell | Médio | 2 a 4 horas |

### Quick Win que eu implementaria primeiro

Um comando de diagnóstico local.

```bash
refute doctor
```

Exemplo ilustrativo da saída proposta:

```text
REFUTE ENVIRONMENT CHECK

[PASS] Python 3.13.16
[PASS] uv 0.12.24
[PASS] Repository clean
[FAIL] filelock differs from uv.lock
[WARN] Dependency advisories detected
[PASS] CPU affinity
[PASS] Required Python modules
[PASS] PowerShell command resolution
[PASS] Scientific execution disabled

RESULT: ATTENTION REQUIRED
```

Esse comando seria somente diagnóstico por padrão.

Não instalaria bibliotecas, não alteraria configurações e não executaria investigações científicas.

---

# 16. Cinco funcionalidades estratégicas

As propostas abaixo constituem um backlog de produto. A implementação dependeria do enquadramento na fase científica ou na frente de engenharia apropriada.

## 16.1. Refute Case Registry

**Valor estratégico: muito alto.**

Criar um catálogo local pesquisável das investigações científicas.

Cada caso reuniria:

- Identidade do alvo ou artigo.
- Claim e protocolo utilizados.
- Versão do método.
- Histórico de tentativas.
- Evidências disponíveis.
- Pendências.
- Veredicto.
- Situação de revisão.
- Restrições de divulgação.

### Integração proposta

Um índice local SQLite reconstruível a partir dos registros existentes.

Os arquivos originais, manifests, locks e ledgers continuariam sendo a fonte oficial das evidências.

Exemplo de utilização:

```bash
refute cases list
refute cases show C1
refute cases history C1
refute cases pending
```

### Benefício

Em vez de localizar manualmente informações distribuídas por milhares de arquivos, seria possível consultar o estado de uma investigação diretamente.

---

## 16.2. Validador independente de evidências

**Valor estratégico: máximo.**

Criar uma ferramenta que receba um pacote de evidências e reconstrua sua conclusão sem confiar no veredicto previamente gravado.

```bash
refute audit-dossier dossier/
```

O validador verificaria separadamente:

- Integridade dos arquivos.
- Completude.
- Identidade dos inputs.
- Cobertura.
- Aplicação dos critérios.
- Consistência dos cálculos.
- Veredicto recalculado.

Exemplo ilustrativo:

```text
Integrity                  PASS
Input provenance           PASS
Required evidence          FAIL
Coverage                   INCONCLUSIVE
Recorded verdict           SURVIVED
Recomputed verdict         INCONCLUSIVE

FINAL RESULT               INCONSISTENT
```

### Integração proposta

Aproveitar `core/dossier.py`, `core/seal.py`, `core/verdict.py` e os contratos específicos de cada pack.

A condição C-35 da v0.5.25 já prevê uma necessidade semelhante no contexto de C1. A oportunidade estratégica é generalizar esse princípio para a plataforma inteira.

**Esta é a funcionalidade que mais aumentaria minha confiança no produto.**

---

## 16.3. Mapa de proveniência científica

**Valor estratégico: muito alto.**

Construir uma visualização navegável relacionando inputs, versões, transformações, testes e resultados.

```text
Arquivo original
       │
       ├── SHA-256
       ├── Origem
       └── Data de aquisição
              │
              ▼
       Transformações
              │
        ┌─────┴─────┐
        ▼           ▼
     Teste A     Teste B
        │           │
        └─────┬─────┘
              ▼
          Veredicto
              │
              ▼
           Dossiê
```

O usuário poderia selecionar um resultado e descobrir exatamente quais arquivos, parâmetros e decisões contribuíram para ele.

### Benefícios

- Diagnóstico de inconsistências.
- Revisão humana mais rápida.
- Identificação de resultados afetados por determinada alteração.
- Maior transparência para pesquisadores externos.

A primeira versão poderia funcionar inteiramente offline, gerando HTML local.

---

## 16.4. Comparador científico entre versões

**Valor estratégico: alto.**

O projeto já possui testes e mecanismos específicos de equivalência. Proponho transformá-los em uma funcionalidade unificada.

```bash
refute compare-methods \
  --baseline 0.5.1 \
  --candidate 0.5.2 \
  --evidence synthetic
```

Seria possível identificar:

- Mudanças de veredicto.
- Alterações de cobertura.
- Diferenças numéricas.
- Mudanças de sensibilidade.
- Variação no consumo de CPU.
- Alterações de inputs efetivamente utilizados.

### Benefício

Antes de promover uma versão do método, o mantenedor receberia uma análise objetiva do impacto.

A comparação utilizaria controles sintéticos e evidências autorizadas, preservando as restrições referentes a dados cegos.

---

## 16.5. Planejador de capacidade experimental

**Valor estratégico: alto.**

Aproveitar as medições de execução já existentes para estimar custo antes de autorizar uma investigação.

```bash
refute estimate --claim claim.yaml
```

O planejador poderia apresentar:

- CPU-h estimadas.
- Memória de pico.
- Armazenamento necessário.
- Volume de downloads.
- Quantidade recomendada de workers.
- Intervalo de incerteza da estimativa.
- Compatibilidade com os limites aprovados.

A arquitetura poderia utilizar os registros de `core/budget.py`, as medições dos testes e os históricos de execução.

### Benefício

Permitir decisões de capacidade baseadas em evidências antes de investir em novos equipamentos, GPUs ou infraestrutura distribuída.

---

# 17. Modernização tecnológica

Não identifico necessidade de reescrever o Refute em outra linguagem ou migrá-lo para uma arquitetura de microsserviços.

O Python continua adequado ao estágio e ao domínio científico do projeto.

### Ferramentas recomendadas para avaliação futura

| Tecnologia | Aplicação | Prioridade |
|---|---|---|
| Pyright ou mypy | Verificação estática de tipos | Alta |
| Hypothesis | Testes de propriedades, limites numéricos e entradas inesperadas | Alta |
| pytest-cov | Cobertura de linhas e branches | Alta |
| Pydantic Strict Mode | Contratos rigorosos de entrada | Alta |
| `uv audit` | Auditoria recorrente de dependências | Alta |
| `tracemalloc` | Diagnóstico de alocações | Alta |
| SQLite | Índice local de investigações | Média |
| DuckDB | Consultas analíticas sobre conjuntos de evidências | Média |
| Memray | Investigação especializada de memória | Média |
| OpenTelemetry | Observabilidade de operações maiores | Futura |

A documentação oficial do [uv](https://docs.astral.sh/uv/concepts/projects/sync/) descreve a sincronização exata e as opções de instalação controlada, úteis para eliminar divergências como a encontrada nesta auditoria.

Qualquer nova dependência continuaria sujeita à política de aprovação e ao período de espera já adotado pelo projeto.

### Padrões arquiteturais recomendados

- Configurações imutáveis após verificação.
- Contratos de entrada e saída versionados.
- Escrita atômica de artefatos.
- Validação independente dos veredictos.
- Leitura incremental de arquivos.
- Registro explícito das versões dos métodos.
- Separação entre diagnóstico operacional e evidência científica.

---

# 18. Plano de ação priorizado

## Sprint 0. Estabilização e ambiente

**Estimativa: 1 a 2 dias.**

| Ordem | Atividade | Referência |
|---|---|---|
| 1 | Resolver a divergência de `filelock` conforme o lock aprovado | M01 |
| 2 | Padronizar os requisitos de ambiente local e PowerShell | Testes |
| 3 | Criar diagnóstico de ambiente | Quick Win |
| 4 | Executar uma linha de base integral em ambiente uniforme | Testes |

**Critério de saída:** ambiente reproduzível, dependências correspondentes ao lock e execução integral documentada.

---

## Sprint 1. Integridade das decisões

**Estimativa: 3 a 5 dias.**

| Ordem | Atividade | Referência |
|---|---|---|
| 1 | Validar cobertura estritamente | A02 |
| 2 | Rejeitar configurações YAML ambíguas | M02 |
| 3 | Validar estrutura dos resultados comparados | A01 |
| 4 | Endurecer validação dos manifestos | M04 |
| 5 | Validar contratos de promoção | M09 |

**Critério de saída:** evidência estruturalmente inválida não produz uma conclusão positiva.

---

## Sprint 2. Proveniência e segurança operacional

**Estimativa: 4 a 7 dias.**

| Ordem | Atividade | Referência |
|---|---|---|
| 1 | Revisar contabilização de recursos e estados desconhecidos | A05 |
| 2 | Introduzir snapshots imutáveis dos inputs | A04 |
| 3 | Corrigir inventário dos arquivos efetivamente utilizados | A03 |
| 4 | Tratar gravações concorrentes | A06 |
| 5 | Fortalecer validação do ledger | M03 |
| 6 | Sanitizar diagnósticos públicos | M08 |

**Critério de saída:** demonstrar que cada resultado corresponde aos bytes efetivamente verificados e utilizados.

As atividades relativas ao C1 devem respeitar os pontos de parada da fase atual. Qualquer alteração nas ferramentas já associadas a uma execução exige avaliação do impacto sobre a evidência e aprovação correspondente.

---

## Sprint 3. Performance e eficiência

**Estimativa: 3 a 5 dias.**

| Ordem | Atividade | Referência |
|---|---|---|
| 1 | Classificar erros e retries | M05 |
| 2 | Implementar leitores incrementais | M06 |
| 3 | Reduzir memória da compactação | M07 |
| 4 | Remover leituras repetidas de configurações | B01 |
| 5 | Rebalancear os grupos de CI com dados recentes | Performance |

**Critério de saída:** redução mensurável de memória e tempo, com equivalência dos resultados científicos preservada.

---

## Sprint 4. Manutenibilidade e qualidade contínua

**Estimativa: 5 a 10 dias.**

- Introduzir análise estática gradual.
- Medir cobertura de branches.
- Criar testes de propriedades.
- Definir contratos das versões científicas.
- Reduzir responsabilidades dos módulos mais complexos.
- Documentar a arquitetura e a compatibilidade histórica.

**Critério de saída:** mudanças localizadas, com menor dependência de conhecimento implícito e controles de regressão reproduzíveis.

---

## Sprint 5. Evolução do produto

**Estimativa preliminar: 3 a 6 semanas.**

Minha ordem de prioridade seria:

1. Validador independente de evidências.
2. Catálogo de investigações.
3. Mapa de proveniência.
4. Comparador científico entre versões.
5. Planejador de capacidade experimental.

Essas estimativas devem ser refinadas após as etapas de estabilização e a definição do escopo de cada funcionalidade.

---

# 19. O que eu evitaria neste momento

- Reescrita completa do núcleo.
- Migração prematura para microsserviços.
- Introdução de Kubernetes ou filas distribuídas.
- Implantação de agentes autônomos com poder de concluir investigações.
- Paralelização indiscriminada de downloads.
- Unificação retroativa de implementações científicas históricas.
- Remoção de documentos e scripts preservados.
- Antecipação do Refute@Home.
- Alterações de thresholds para melhorar artificialmente resultados.
- Interpretação da aprovação dos testes de software como validação científica.

O projeto já possui complexidade suficiente para justificar uma etapa de consolidação.

---

# 20. Parecer final de engenharia

**O Refute é tecnicamente promissor e possui uma base suficientemente sólida para continuar evoluindo.**

Seu diferencial competitivo está na capacidade de demonstrar, de forma verificável, por que uma hipótese científica sobreviveu, foi enfraquecida, foi refutada ou permaneceu inconclusiva.

Os achados mais importantes desta auditoria atingem justamente essa promessa.

Se eu assumisse hoje a responsabilidade técnica pelo projeto, estabeleceria três objetivos imediatos:

1. **Nenhuma evidência incompleta pode produzir uma conclusão positiva.**
2. **Todo resultado precisa identificar exatamente os dados que utilizou.**
3. **Qualquer investigação precisa poder ser verificada independentemente.**

Também manteria o lock de C1 bloqueado nas condições atuais. Os testes sintéticos aprovados demonstram comportamento das ferramentas nos cenários testados. A pendência científica de C1-33 continua registrada.

## Integridade desta auditoria

- Nenhum arquivo versionado foi modificado.
- Nenhum commit, push ou merge foi realizado.
- Nenhuma dependência foi instalada ou atualizada no ambiente original.
- Nenhuma execução científica E1b, E2b, E3b, E4 ou C1 foi iniciada.
- Nenhuma VM científica foi iniciada.
- Nenhuma publicação foi realizada.
- O Git permanece limpo no commit `ffc9f462`.

**Ressalva operacional:** para executar a suíte sem alterar os arquivos originais, criei uma cópia isolada e arquivos temporários em [qa6d0b3a](./.cache/qa6d0b3a/) e [qatmp6d0b3a](./.cache/qatmp6d0b3a/). A política automática de execução bloqueou a remoção desses temporários, inclusive a tentativa de remover isoladamente as junctions criadas pelos testes. Eles permanecem dentro de `.cache/`, ignorados pelo Git, ocupando aproximadamente 697 MB.

A auditoria combinou varredura automatizada, inspeção manual dos fluxos relevantes, testes completos e controles sintéticos direcionados. Não constitui revisão manual individual de todas as 317 mil linhas, certificação de segurança ou validação científica.

**Nenhuma correção de código foi aplicada.**
