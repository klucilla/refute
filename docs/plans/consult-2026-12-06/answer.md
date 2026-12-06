VERDICT: A+C — terminar a v0.5.21 como aprovada e, em seguida, abrir uma fase curta de `refute replicate` sobre a alegação publicada do amador (TYC 7188-1606-1); "Gaia DR4 × TESS" só depois de um censo de viabilidade, e D não.

## 1. Por quê (o que conferi)

**A leitura do conselheiro, ponto a ponto**

- **"Dados frescos primeiro": confirmado.** A página da ESA lista o DR4 para 2026-12-02 e o repositório dele tem commits de 4 e 5 de dezembro.
- **"Métodos publicados": confirmado.** O README usa a regra de El-Badry et al. (2021) e o limite de Mardling e Aarseth (2001).
- **"Pouco processo": falso em parte.** O repositório dele tem `selection/PREREG.md` com checksum, `SHA256SUMS`, injeção e recuperação, teste de acaso, lista de limites e um comando `dr4-multiples reproduce` (cerca de 59 minutos, sem rede). O processo existe, mas é proporcional à medida.
- **Diferença principal, que o conselheiro não citou:** a pergunta dele se responde cruzando catálogos, sem validar um detector em ruído real. Foi nisso que o Refute gastou a linha v0.5.
- **"Ele acha coisas": incerto.** Pelo README, a lista de 244 é seleção automática e só os dois sistemas do topo foram conferidos um a um. Ninguém independente verificou nada.
- **"Portões do #224 quase impassáveis": confirmado no registro.** Um F1 perfeito passaria o painel real em cerca de 7 % das vezes (`docs/plans/direction-2026-11-30/gates-review-answer-translation-en.md`).
- **"A regra proíbe chamar de candidato": verdadeiro, mas não impede publicar.** A v0.5.6 parte A e a v0.5.9 saíram em público com o rótulo `exploratory`.

**A oportunidade "Gaia DR4 × TESS" é mais fraca do que parece**

- O número 362 confere (arXiv:2612.03385: 448 fontes novas, 86 excluídas).
- **A vantagem de chegar primeiro já não existe.** Os próprios autores olharam o TESS em 358 dos 362 e viram quedas repetidas em 155, com curvas QLP e TGLC (de imagens de campo inteiro).
- **O pack TESS de hoje não lê esses dados.** `src/refute/packs/tess/adapter.py` só lê curvas e pixels SPOC de 2 minutos. Os candidatos são fontes G<15 sem TOI nem CTOI, que raramente têm alvo de 2 minutos.
- **Quantos teriam cobertura utilizável:** minha estimativa é de unidades a poucas dezenas (não verificado). Não consultei o MAST nem o arquivo Gaia, também para não expor alvos fora de um charter.
- **Ler imagens de campo inteiro** exigiria adaptador novo em `src/` e uma bateria nunca medida nessa cadência.
- **Os períodos são frágeis:** só 52 candidatos têm período adotado que concorda com o Gaia em 0,1 %, e o artigo chama os períodos do Gaia de preliminares.
- **O resultado esperado é pobre.** Com a bateria 'WEAKENED; does not meet D1, D2, D4, T2a', a v0.5.6 parte A deu 82 e 91 INCONCLUSIVE em 120. Sairia uma tabela quase toda INCONCLUSIVE sobre candidatos de uma equipe do Gaia.

**As outras opções**

- **B perde nos dois lados.** A v0.5.21 abriu hoje com teto de 5 blocos, e o diagnóstico de 2026-12-05 continua valendo: 0 estrelas, 0 forks (`gh api`, hoje).
- **C (replicar o amador) é o que o Refute já sabe fazer.** `refute replicate` existe desde a v0.3, com vocabulário próprio (`REPRODUCED`, `FRAGILE`, `NOT_REPRODUCED`), e não depende da bateria TESS nem do #224. O autor convida ao escrutínio, o código é MIT e os resultados CC BY 4.0. O público é a comunidade de onde o Refute nasceu, e isso traz a "pessoa de fora" que a estratégia de 2026-12-05 pediu.
- **D não é necessário para C.** Custaria revisão cega mais aprovação, e enfraquece o que diferencia o projeto: uma bateria não validada publicando "candidatos".
- **Candidatos astrométricos do Gaia e CTOIs:** os astrométricos não são testáveis por trânsito com o que existe, e os CTOIs não são novidade.

## 2. Plano

| Quando | O quê |
|---|---|
| 6 a 13 de dezembro, ou antes | v0.5.21 como no charter. Se o gate sair antes do dia 13, fechar sem esperar o prazo. |
| Mesma semana, sem tokens | O mantenedor escreve ao autor (issue no repositório dele ou no Reddit) dizendo que o Refute pretende tentar quebrar a alegação. |
| Cerca de 13 a 20 de dezembro | Fase "Replicate: TYC 7188-1606-1", com tetos iguais aos da v0.5.21: 5 blocos, 5 rodadas de Codex por lock, três paradas (charter com a primeira execução de código de terceiros na VM; lock; relatório com texto público). |
| Cerca de 20 a 27 de dezembro | Dossiê selado. Aviso ao autor antes de qualquer texto público, com o prazo de réplica se houver algo negativo. Depois o mantenedor publica na thread. |
| Depois | Decisão sobre "Gaia DR4 × TESS" com o censo em mãos. |

**Alegações a travar antes de rodar** (sugestão):
1. Os 54 números do artigo saem dos arquivos publicados numa VM limpa.
2. A seleção refeita dá 244 sistemas e 501 membros.
3. Robustez pré-registrada: outras sementes no teste de acaso, com tolerância fixada antes.

O Refute não decide se as sete estrelas estão ligadas.

**Dentro da mesma fase, como item exploratório:** um censo só de metadados, que conta quantas fontes de `gaiadr4.vari_planetary_transit` têm SPOC de 2 minutos, sem ler curva. O precedente é a v0.5.10.

**Os três primeiros passos**
1. Uma linha do mantenedor no #218: próxima fase é a replicação, Gaia × TESS só após o censo, D não abre.
2. O contato do mantenedor com o autor.
3. No fechamento da v0.5.21: rascunho do charter (até 150 linhas, uma rodada de Codex) e o registro `sources/` da licença.

## 3. Riscos e contenção

- **Científico.** Não há astrometria no projeto. As alegações ficam em reprodução numérica e robustez de escolhas declaradas, e `REPRODUCED` nunca é escrito como "confirmado".
- **Motor da v0.3.** Quatro dos cinco artigos ficaram INCONCLUSIVE por limites do próprio Refute, e #159 a #161 seguem abertos. Contenção: ensaio de um dia. O pacote dele é simples (venv, três pinos, offline, numpy abaixo de 2).
- **Licença.** O repositório dele traz respostas do arquivo Gaia em cache. A página de licença do Gaia diz CC BY-NC 3.0 IGO e não cita o DR4, então a aplicação ao DR4 fica como não confirmada. O dossiê guarda hashes, e nenhuma linha do Gaia vai ao Zenodo.
- **Reputação.** O risco é parecer ataque a um amador. Contenção: contato antes, veredito sobre a alegação e não sobre o autor, direito de resposta.
- **Processo.** O risco é repetir a v0.5.19. Tetos atingidos são parada, sem emenda de orçamento.

## 4. O que mudaria o veredito

- O censo mostrar cerca de 30 ou mais candidatos com SPOC de 2 minutos: Gaia × TESS vira a fase seguinte.
- O autor recusar ou retirar a alegação, ou uma replicação profissional sair antes: troco C pelo piloto de matemática da estratégia de 2026-12-05.
- O protótipo da v0.5.21 (parada do dia 2) mostrar que ela não cabe nos tetos: fechar com limites, sem estender.
- O ensaio mostrar que o `replicate` não constrói o ambiente dele: a fase vira primeiro conserto de engenharia.

## 5. O que não verifiquei

- Não rodei código, nem o dele nem o do Refute.
- Li o post do Reddit só pela tradução fornecida.
- Não li o preprint no Zenodo.
- Não confirmei se o `--live` dele refaz a seleção inteira.

## 6. Fontes

**Repositório `47fed663`, lido em 2026-12-06:** `ROADMAP.md`, `CLAUDE.md`, `docs/STATUS.md`, `docs/plans/v0.5.21-charter.md`, `docs/plans/strategy-2026-12-05/`, `docs/plans/direction-2026-11-30/`, `docs/reports/v0.5.6-report.md`, `docs/reports/v0.5.9-report.md`, `calibration/v0.3/main/gate/README.md`, `src/refute/packs/tess/adapter.py`, e o comentário 7456706960 do #218.

**Web, lida em 2026-12-06:**
- https://arxiv.org/abs/2612.03385 e https://arxiv.org/html/2612.03385v1 (cópia de 2026-12-04; página truncada): submissão em 2026-12-02; 448, 86 e 362; 358 inspecionados no TESS; 155 com quedas; QLP e TGLC; G<15; 52 períodos; tabela `gaiadr4.vari_planetary_transit`.
- https://www.cosmos.esa.int/web/gaia/dr4-exoplanets (leitura ao vivo): cerca de 9.600 candidatos, 1.007 em trânsito.
- https://www.cosmos.esa.int/web/gaia/release (cópia sem data): DR4 em 2026-12-02.
- https://www.cosmos.esa.int/web/gaia-users/license: CC BY-NC 3.0 IGO.
- https://github.com/ipaulsmith/tyc7188-gaia-dr4-search (leitura ao vivo): MIT e CC BY 4.0; 244 sistemas e 501 membros; `PREREG.md`; `reproduce` em cerca de 59 minutos; DOIs 10.5281/zenodo.24843857 e 10.5281/zenodo.24843286.

Nada foi escrito no repositório nem no GitHub.
