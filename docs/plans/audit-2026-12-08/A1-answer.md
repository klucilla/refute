VEREDITO: o registro fase a fase é íntegro e honesto (vereditos, hashes e números conferem com as fontes; nenhum exagero do tipo "confirmado"), mas README, STATUS e ROADMAP estão defasados entre si, a cadeia de rótulos de limites tem furos e, desde a v0.5.6, nenhuma fase produziu resultado confirmatório.

## Achados

Nenhum P0: não achei veredito, número ou SHA divergente da fonte.

**P1-1. Texto público defasado sobre a fase aberta.**
- `README.md:22-23` e `README-pypi.md:22` dizem "No phase is open"; `ROADMAP.md:91` tem a v0.5.21 aberta desde 2026-12-06. O README foi editado na própria fase (`2c5b0051`) sem corrigir isso.
- `docs/STATUS.md:3` abre com "Status on 2026-11-26 … no phase is open" e a linha 10 promete "v0.5.5 to v0.5.12", mas o texto vai até a v0.5.21, com seis frases "no phase is open" empilhadas (linhas 36-46).
- Importa porque são as duas primeiras páginas que um visitante lê.

**P1-2. O README apresenta como ataque o que hoje é só diagnóstico.**
- `README.md:50-52` lista "centroid shifts" na bateria e descreve o "Blind holdout" como etapa do veredito.
- Em `calibration/v0.5.6/claim.yaml:237-241`, `holdout_by_year` e `centroid_shift` estão em `diagnostic`; `docs/plans/v0.5-plan.md:230` diz "The holdout stays a diagnostic".
- A ressalva só existe em `docs/STATUS.md:602-603`. É exagero por omissão: o holdout não decide veredito desde a v0.4, e seu método falhou na v0.2 e não foi aprovado na v0.2.1.

**P1-3. A cadeia de rótulos de limites tem furos.**
- O rótulo da v0.5.11 ("Every later use of version 5 carries it", `docs/history/roadmap-archive.md:64`) e o da v0.5.12 (linha 33) não aparecem nos relatórios v0.5.13 a v0.5.19, que trabalham o F1 da versão 5. `ROADMAP.md:228` só carrega os de v0.5.13, 16, 17 e 18.
- A nota do F1 (v0.5.14), publicada no Zenodo, traz só os rótulos genéricos, não o da v0.5.13.
- O relatório v0.5.16 carrega o rótulo da v0.5.13 por referência, não literal (linha 6).
- A v0.5.21 estende o `refute demo` sem o rótulo da v0.5.15 (`ROADMAP.md:124`). O defeito foi corrigido na 0.5.20 (`CHANGELOG.md`), mas não há regra para aposentar um rótulo.
- Importa porque a opção (c) da regra de avanço depende exatamente dessa carga.

**P1-4. O portão deixou de barrar.**
- Dos 10 últimos portões, 8 foram `REFUTED` (v0.5.10, 11, 12, 13, 15, 16, 18, 19) e todas as fases fecharam pela opção (c).
- `ROADMAP.md:66` ainda diz "a `REFUTED` gate closes nothing"; o CLOSE-V0515 (#218, comentário 7322224992) fechou sem novo portão.
- As "três rodadas" do #224 foram: uma derivação que falhou (v0.5.16) e duas medições não executadas (v0.5.18, v0.5.19). `README.md:27` ("three correction rounds without success") sugere três tentativas medidas.

**P1-5. O ROADMAP, "fonte única", tem lacunas.**
- Não cita a release 0.5.20, o STRATEGY-2026-12-05 nem o DIRECTION-2026-12-06; o salto v0.5.19 → v0.5.21 fica sem explicação.
- A seção "Proposals" (linhas 646-657) trata os dois trilhos e o `refute demo` como não adotados, embora o demo tenha sido construído na v0.5.15 e o texto dos trilhos esteja no CLAUDE.md.
- A linha 116 diz "6 Codex rounds"; o teto é 8 (STOPPT-V0521, comentário 7462122416).

**P2.**
- `docs/reports/v0.5.21-report.md:178` diz "errata, no entry", mas `docs/validation/v0.5.21/errata.md` tem uma entrada de 2026-12-06, citada no próprio relatório.
- `CITATION.cff:10` traz `date-released: 2026-12-05`; o PyPI recebeu o pacote em 2026-12-06T00:44Z.
- A tabela do ROADMAP abrevia o rótulo da v0.5.10 (o registro lista os critérios 1-5 e 7-10, `roadmap-archive.md:84-86`).
- Links quebrados: `docs/reports/v0.5.11-report.md:147,234` (arquivo renomeado para `v0.5.13-proposal.md`) e `docs/showcase/readme-section-draft.md:41`. Os portões v0.5.10 e v0.5.14 guardam 77 links para caminhos locais `C:/Projetos/…`.
- `README.md:79` cita 18,2 s; no SHA aprovado foram 18,7 s (já registrado na correção da v0.5.15).
- Os títulos das issues #59 ("v0.3 follow-ups") e #218 ("v0.5 line paused…") não dizem que são o backlog e o diário de decisões.

## Tabela por fase

| Fase | Desfecho | Registro consistente? | Problemas |
|---|---|---|---|
| v0.1 | portão WEAKENED; autoalegação FAIL (0 de 3 FPs) | sim | — |
| v0.2 | WEAKENED; FAIL (4 de 10 planetas refutados) | sim | — |
| v0.3 | WEAKENED; 5 artigos, só 1 com alegações decididas | sim | — |
| v0.2.1 | não aprovada; 11 critérios adiados | sim | — |
| v0.4 | 1º portão REFUTED, 2º SURVIVED | sim | a tabela omite o 1º portão |
| v0.5 | 1º REFUTED, 2º WEAKENED; D1, D2, D4, T2a falham | sim | idem |
| v0.5.1 a v0.5.3 | não aprovadas, sem portão | sim | — |
| v0.5.4, v0.5.5 | pausa; linha fechada com limites | sim | — |
| v0.5.6 | SURVIVED; alegação SURVIVED (17/150 contra 1/150, p = 4,7e-05, recalculado) | sim | P1-2 |
| v0.5.7 | limites (piloto 8 de 10) | sim | — |
| v0.5.8, v0.5.9 | WEAKENED | sim | — |
| v0.5.10 | REFUTED (só 1 de 10 critérios) | sim | rótulo abreviado |
| v0.5.11, v0.5.12 | REFUTED | sim | rótulos não carregados depois; links |
| v0.5.13 | REFUTED (F1: 51 e 79 de 1.000 rejeições) | sim | P1-3 |
| v0.5.14 | WEAKENED; nota e Zenodo | sim | nota sem o rótulo da v0.5.13 |
| v0.5.15 | REFUTED (bytecode) | sim | sem regra para aposentar rótulo |
| v0.5.16 | REFUTED | sim | rótulo por referência |
| v0.5.17 | WEAKENED | sim | — |
| v0.5.18, v0.5.19 | REFUTED; medição não rodou | sim | P1-4 |
| 0.5.20 | release fora de fase | não | ausente do ROADMAP |
| v0.5.21 | aberta; critérios 1-3 cumpridos, 4 pendente | parcial | README, teto de Codex, errata |

## O que o Refute estabeleceu, e o que não

**Estabeleceu:**
- Um mecanismo de registro que funciona: trava por hash, sorteio por drand, `TAMPERED` e falhas publicadas. Os dez hashes de cartas, relatórios e página pública que recalculei batem.
- Um resultado travado: na amostra da v0.5.6, a bateria concorda com o TFOPWG em agregado, e decide pouco (201 de 300 `INCONCLUSIVE`).
- Um achado exploratório: a regra par-ímpar de 3σ rejeita 5,1 % e 7,9 % dos sinais iguais em 40 estrelas reais, contra 0,27 % esperado.
- Uma demonstração sintética que roda offline.

**Não estabeleceu:**
- Nenhum método validado, nem candidato.
- Nenhuma correção do F1 medida em dados reais.
- A bateria v5 não foi calibrada; a Parte B segue bloqueada.
- O holdout cego nunca funcionou como teste decisivo.
- A replicação de artigos só decidiu 1 de 5.
- Ninguém de fora rodou nada ainda (critério 4).

## Melhorias desenhadas

1. **Registro de rótulos** (1 bloco). Criar `docs/labels.json` com fase, texto literal, "usa o trabalho de" e estado (ativo, ou causa corrigida em SHA). Um teste novo, `tests/test_labels_carried.py`, falha se um relatório ou carta não contiver os rótulos ativos das fases de que depende. Decidir de uma vez se a v0.5.13+ deve carregar os rótulos da v0.5.11 e da v0.5.12.
2. **STATUS gerado** (1 bloco). Um `scripts/make_status.py` monta a parte 1 a partir da tabela do ROADMAP, uma linha por fase e uma única frase de fase atual. Um teste compara a frase de fase aberta do README com o ROADMAP.
3. **README, texto público** (2 horas mais aprovação). Uma frase em `README.md:50-52` dizendo que holdout e centroide são diagnósticos e não mudam veredito. Trocar "No phase is open" por um link sem estado. Reescrever a linha 27: "uma tentativa falhou e duas medições não rodaram".
4. **ROADMAP** (1 hora, com `Lane-Approval`). Uma linha "0.5.20: release de engenharia, não houve fase v0.5.20"; uma linha com a próxima fase decidida; atualizar "Proposals" e o teto de 8.
5. **Placar em linguagem simples** no topo do STATUS (1 hora): 25 fases fechadas, 2 SURVIVED, 8 WEAKENED, 8 REFUTED e 7 sem portão; 1 alegação travada sobrevivente.

## Próximos passos

1. Até 2026-12-13 11:35 UTC: registrar o critério 4 no #218; corrigir a linha da errata e gastar a rodada 8 do Codex no relatório; depois o portão.
2. No fechamento da v0.5.21, aplicar os itens 3 e 4 no mesmo commit.
3. Antes da carta da fase `replicate`: o registro de rótulos (item 1), para a carta nascer com os rótulos certos.
4. Em seguida: STATUS gerado e placar (itens 2 e 5), links quebrados e `CITATION.cff`.
5. Decidir por escrito o que "portão REFUTED" significa sob a opção (c), ou retirar a frase de `ROADMAP.md:66`. É mudança de regra e pede revisão cega.

## O que não verifiquei

- Não rodei testes nem `refute demo`: não há `.venv` aqui.
- Não recalculei as fases v0.1 a v0.5.5 nem v0.5.7 a v0.5.19; conferi registros, portões e números de destaque.
- Os registros do Zenodo: a API não devolveu JSON.
- O site ao vivo e o repositório do site (escopo de outro auditor).
- O corpo integral dos comentários do #218 anteriores a 2026-12-05, salvo os citados.
- Os níveis de `ci_evidence.py`; só vi que o CI do `71b0a1a2` está verde.

Fora do escopo, uma linha: a disponibilidade do Gaia DR4, da qual a próxima fase depende, precisa ser confirmada em fonte oficial.

## Fontes

Repositório em `/home/claude/refute` (`71b0a1a2`):
- `ROADMAP.md`, `README.md`, `README-pypi.md`, `CHANGELOG.md`, `CITATION.cff`
- `docs/STATUS.md`, `docs/history/roadmap-archive.md`
- `docs/reports/` e `docs/gates/`
- `docs/plans/v0.5.21-charter.md`, `docs/plans/v0.5-plan.md`
- `docs/validation/v0.5.21/`, `docs/validation/v0.5.14/note/`
- `docs/showcase/v0.5.6.md`, `docs/releases/v0.5.20-publication.md`
- `calibration/v0.5.6/`, `calibration/v0.3/main/gate/README.md`, `calibration/POSTMORTEM.md`

Externas, lidas em 2026-12-08:
- API REST do GitHub, `repos/klucilla/refute`: issue #218 (comentários 7429470983 a 7462633014 e 7322224992, 7362198766), comentários do #59 e do #224, estado das issues, execuções do CI.
- https://pypi.org/pypi/refute/json
