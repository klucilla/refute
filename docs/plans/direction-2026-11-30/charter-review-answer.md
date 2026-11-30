# Revisão independente do charter v0.5.14 (rascunho, commit 451e93a9)

Todos os números que calculei abaixo são **exploratory, post hoc, a proxy** (não são E1, não são F1, não são veredito). Trabalhei só em leitura, com `python3 -I` sobre arquivos commitados; nenhuma curva de luz foi aberta, nada foi baixado e não usei a web.

## 1. Veredito

**`APPROVABLE_WITH_CHANGES`**

O texto é coerente com CLAUDE.md e a aritmética da seção 9 fecha. Mas o E1 como escrito gasta um terço da CPU da fase numa parte (S2) cujo resultado é fixo por construção, e o meu proxy indica com folga o ramo B. Recomendo aprovar só com as duas mudanças bloqueantes abaixo e, de preferência, com o escopo reduzido da simplificação S1.

## 2. Previsão do E1 (proxy)

**Resultado esperado: ramo B.** Nenhuma variante que testei cumpre os dois portões da classe quiet, e a classe active falha o portão null em todas.

| Variante do substituto de τ̂² | quiet null (≤ 3) | quiet red (≥ 937) | active null (≤ 3) | active red (≥ 937) |
| --- | --- | --- | --- | --- |
| F1 como registrado (conferência) | 51 | 972 | 79 | 976 |
| **C: 3 outros slots da mesma estrela (melhor proxy; mediana e 5–95 % de 400 sorteios)** | **21 (16–25)** | **780 (763–797)** | **29 (24–35)** | **937 (929–946)** |
| A: a própria janela real (ν = K−2) | 5 | 812 | 21 | 953 |
| B: τ² médio da estrela (todos os slots) | 7 | 676 | 7 | 901 |
| B′: τ² mediano da estrela ("típico") | 22 | 897 | 35 | 976 |
| σ de referência do dimensionamento | 29 | 950 | 15 | 973 |

Denominadores 998 (quiet) e 979 (active). Na variante C, a fração dos 400 sorteios que cumpre os dois portões é 0 nas duas classes; o melhor sorteio quiet deu null 12 e red 812.

**Como foi construído**
- **Fontes:** linhas de `bm-diagnostic-v2.json` (1.977 slots null), linhas de `c4a-stage-a.json` (`oe3`, `nu`, `Q`, `phi` dos braços null e red) e os `reference` do manifesto R.
- **Variância de F1 por slot:** `vF = (delta_det / recorded_oe_box)²`. Parte branca: `a = chi2_point × sigma_white²`. `b = 1/N_eff,odd + 1/N_eff,even`.
- **Excesso por época na janela real:** `τ̂² = (φ·vF − a)/b`, com sinal.
- **Pontuação do E1:** `V_E1 = a + max(0, τ̂²)·b` e `OE_E1 = oe3 × sqrt(vF / V_E1)`, nos braços null e red.
- **Variante C:** como os registros não têm janelas fantasmas, usei as janelas reais de 3 outros slots da mesma estrela (ponderadas por ν) no lugar das 3 fases fantasmas.

**Conferências**
- A junção reproduz exatamente o painel (51/972 e 79/976) e a tabela do estágio A em ν₀ = 2 e 64 (6/848, 24/949, 9/957, 35/973).
- As variantes "mediana" e "referência" reproduzem os dois extremos da revisão cega anterior (897 e 950).

**Por que o red quiet cai tanto**
- O estimador do E1 é uma soma de quadrados, e o AM2 mantém todas as cadências, inclusive flares.
- Em várias estrelas quiet o excesso está concentrado em poucas épocas. TIC 80029842: os 5 maiores slots de 50 carregam 98 % do excesso; TIC 134315574: 95 %.
- Quando uma janela fantasma pega um desses eventos, a variância do slot explode e o controle red deixa de rejeitar. Com o τ² médio da estrela, essas duas estrelas ficam com 3 e 2 rejeições red de 50.
- Mesmo sem eventos (variante mediana), o red fica em 897: a profundidade red é 5σ de referência, e o ruído honesto típico é maior que o de referência.

**Hipóteses e o que os registros não permitem**
- Pesos iguais entre épocas (aproximação).
- Janelas reais de outros períodos fazem o papel das fantasmas. As fantasmas de verdade aceitam épocas com ≥ 3 pontos (mais perto de lacunas), o que tende a piorar o red.
- Não dá para prever a contagem de `not_assessed` do E1, nem o τ̂² real slot a slot.
- A incerteza do proxy é da ordem de dezenas de casos; a distância ao portão é de cerca de 125 a 260 no red quiet e de 2 a 22 no null quiet.

**Parte S2 do E1: previsível sem rodar.** O placar usa a variância geradora, que é a mesma que dimensionou o controle red do S2 (`s3_synth2.py`, linhas 346–361: `red = 5·sqrt(1/W_odd + 1/W_even + var_red)`). Com gerador gaussiano:
- null ~ Binomial(3.000; 0,0027), média 8,1, P(≤ 19) = 0,9997 por célula;
- red ~ Binomial(300; 0,97725), média 293,2, P(≥ 281) = 0,99998 por célula;
- as dez células passam com probabilidade de cerca de 0,997.

## 3. Itens bloqueantes

**B1. `docs/plans/v0.5.14-charter.md`, linhas 252–273 (§5.2.2) e linha 481 (§9): a parte S2 do E1 não informa a decisão e é o maior custo.**
- **Problema:** 22.830,1 CPU-s (33 % dos 68.306,4) para um placar fixo por construção. Uma falha de ferramenta ali vira `INCONCLUSIVE` e mais uma parada.
- **Texto a inserir depois da linha 273:**

> **E1 runs in two stages, in this order.** Stage 1 is the panel part; its table is committed first. Stage 2, the S2 part, runs only if stage 1 meets the exposed-panel counts on the fixed subset with zero additional `not_assessed`; otherwise it is recorded as `not run: stage 1 missed its counts`, and the valid stage 1 table goes to Branch B. Stage 2's tally uses S2's generating variance, the variance that sized S2's red control (`s3_synth2.control_depths`). Under S2's Gaussian generator its expected counts are therefore fixed in advance: about 8.1 null fails of 3,000 and 293.2 red fails of 300 per cell. Stage 2 checks the rebuild and the oracle; it is never evidence for or against the phantom estimator.

- **Em §7 (b), depois de "E1 may launch only after Step 0 and verification of the pushed E1 protocol.", inserir:** "E1's stage 2 may launch only after a committed stage 1 table that meets its counts."
- **Linha 525, substituir o item "Branch B" por:**

> - **Branch B** uses step 0, E1's stage 1, the evidence record and its reviews, the seal, the gate and the report: about 15,400 CPU-s at the high end (600 + 3,954.9 + 20 + 5,400 + 1,200 + 3,428.7 + 4 × 210.422).

**B2. Linhas 57–124 (§3): os resultados conhecidos estão incompletos a partir desta revisão.**
- **Problema:** o Process diet 2, item 1, exige declarar o que era conhecido. A previsão acima passa a ser conhecida antes da aprovação.
- **Texto a inserir como item 8:**

> 8. **The independent review of this charter** (2026-11-30; a language-model review, exploratory, post hoc, a proxy, not E1). From `bm-diagnostic-v2.json`, `c4a-stage-a.json` and manifest R, with the real windows of three other slots of the same star standing in for a slot's phantom windows (equal epoch weights assumed, 400 draws): quiet null about 21 (16 to 25) and red about 780 (763 to 797); active null about 29 (24 to 35) and red about 937 (929 to 946), on 998 and 979 rows. No variant met both quiet gates (own window: 5 and 812; the star's pooled value: 7 and 676; the star's median: 22 and 897). It expects Branch B. It also notes that an exactly calibrated test misses the null gate by chance: P(at most 3 of 1,000 at 2Φ(−3)) = 0.714 per class.

A revisão precisa ser guardada sem edição em `v0.5.14-charter-prep/`, como as rodadas do Codex.

## 4. Simplificações

Nenhuma remove ordem de pré-registro, lock, dado oculto, aprovação de rerun, veredito determinístico ou evidência de PASS.

**S1. Aprovar hoje só o passo 0, o E1 e o ramo B (a de maior efeito).**
- **Onde:** no próprio comentário de aprovação, sem reescrever o charter.
- **Linha a acrescentar:** "Approved for step 0, E1 and Branch B only. Branch A (section 5.3) needs my new approval in #218 after E1's committed table."
- **Efeito:** acrescenta uma parada só no ramo improvável e tira do caminho provável o modelo de covariância, a correção 5, o E2, a revisão cega e a cadeia de checkpoints. O ramo B pode fechar no dia 3.
- **Complemento para o dia 1 (linhas 326–328), substituir o item por:**

> - **The raw covariance model.** If it is not frozen and pushed before E1, Branch A is closed in this phase: a valid E1 table that meets its counts returns to the maintainer, and correction 5 needs a later charter.

- **Ressalva:** isso troca trabalho do dia 1 por um novo charter no caso improvável. A proteção "o E1 não escolhe o modelo" fica intacta.

**S2. E1 em dois estágios (o B1).** Economiza até 22.830 CPU-s no ramo B.

**S3. E2, estágio B′: conferência de identidade por amostra.**
- **Onde:** linhas 319–321.
- **Problema:** o caminho sem detrend é "correction 3 bit for bit"; pontuar de novo os 33.000 casos só reproduz o resultado gravado do S2.
- **Substituir "Stage B′ applies the frozen S2 counts using correction 5's unchanged no-detrend path." por:**

> Stage B′ checks that correction 5's no-detrend path is correction 3 bit for bit: it re-scores the first 30 null and the first 30 red-control seeds of each of S2's ten cells (600 cases) and requires every state and `oe_box` to equal S2's archived score records exactly. Any difference stops Branch A. S2's counts are not tallied again; S3 measures them on new seeds.

- **Economia:** cerca de 7.000 dos 7.134,4 CPU-s (linha 483).

**S4. Ramo B com uma única parada final.**
- **Onde:** depois da linha 385 (§5.4).
- **Texto a inserir:**

> In Branch B no `src/` file changes, so the seal runs right after E1's record. The evidence record, the seal, the gate review and the report are presented in **one** #218 comment, each with its own explicit approval (the disposition, the report, the close). The independent review (a2) runs only if the evidence record proposes an infeasibility record under option (b).

- **Efeito:** de duas paradas (disposição, depois relatório) para uma; a revisão (a2), de cerca de 300.000 tokens, só roda se a opção (b) for proposta.

**S5. Portão do ramo B: uma sessão Codex nova.**
- **Onde:** linhas 603–604 (§13).
- **Substituir "this phase may change a rule in `src/`, so the single-Codex gate of Process diet 2, item 6 does not apply." por:**

> in Branch A the phase changes a rule in `src/`, so the single-Codex gate of Process diet 2, item 6 does not apply. In Branch B with no infeasibility record (no `src/` change, lock, verdict or acceptance), one fresh read-only Codex session is the gate, as item 6 allows; an infeasibility record keeps both reviews.

- **Efeito:** uma revisão Fable a menos no caminho provável.

**S6. Escolhas abertas resolvidas no mesmo comentário de aprovação (§17).**
- **Nome:** o que você escolher.
- **M:** adotar (≤ 1 e ≥ 950). Um ramo A no limite quase certamente falha depois, e custa cinco dias.
- **(e):** adotar; remove a parada 4.
- **(a2):** adotar, condicionada como em S4.

## 5. Itens menores

1. **§14, tabela de riscos: falta o risco do portão null por acaso.** Um teste exatamente calibrado tem média de 2,7 falhas em 1.000 e passa "≤ 3" com probabilidade 0,714 por classe (0,51 nas duas). "Nível honesto" não basta; é preciso margem conservadora, que o red quiet não tem. Linha sugerida: "| 8 | An exactly calibrated F1 misses the null gate by chance: P(≤ 3 of 1,000) = 0.714 per class, 0.51 for both. | Declared now; no limit changes. |"
2. **§14: falta o risco de não achar 20 estrelas active em 167 posições** (0,87 a 0,95 na revisão cega anterior).
3. **§5.2.2, linha 279: gravar também, por slot e fase, a maior parcela de uma única época em `Q_Δ`.** Sem isso o ramo B não separa "erro de interpolação típico" de "eventos" (flares), que é o que o proxy aponta. Texto: "and, per slot and phase, the largest single-epoch share of `Q_Δ`".
4. **§6, linha 391: a semente do S3 fica conhecida na aprovação, antes de a correção 5 existir.** Mais limpo: "the base seed is the SHA-256 of the ID of the commit that freezes correction 5 and its tests".
5. **§2: não cita a cláusula "after three correction rounds without success" da regra de avanço** (ROADMAP.md, linhas 25–27). Dizer onde esta fase fica nessa contagem.
6. **§5.2.2, linha 269: deixar explícito** que um `not_assessed` criado pelo próprio E1 (fase fantasma sem `_noise_f1`, ν < 4) manda a tabela para o ramo B.
7. **Aritmética da seção 9: sem erro.** Recalculei de `projection-r3.json`: CPU 68.306,4 e × 1,1 = 75.137,0 (folga 7.663,0); rotina 3.428,7; downloads 3.538.065.006 e × 1,1 = 3.891.871.507; disco 2.938.405.119 e × 1,1 = 3.232.245.631. As bases 988,719, 6.226,391, 526,547 e 210,422 estão em `cost-basis-r2.json`. 36.000 = 10 × 3.600 e 33.000 = 30.000 + 3.000 conferem.
8. **Nome:** o ROADMAP.md (linhas 76–79) ainda chama a Parte B de v0.5.14; a aprovação precisa resolver isso no mesmo commit que liga o charter.

## 6. Probabilidade e estado final mais provável

- **#224 passar nesta fase: bem abaixo de 1 %** (minha estimativa: da ordem de 0,01 % a 0,1 %). Fatores, cada um um julgamento: o E1 abrir o ramo A, 1 a 2 %; E2 e revisão cega, cerca de 0,3; S3, cerca de 0,8; 20 estrelas active, cerca de 0,9; nenhum slot não avaliável em 40 estrelas (D3), 0,13 a 0,17; null e red em estrelas novas, no máximo 0,3 a 0,5.
- **Teto independente do F1:** mesmo um teste perfeito passaria a parte do painel com no máximo cerca de 7 a 9 % (0,13 a 0,17 × 0,714²).
- **Estado final mais provável:** ramo B no dia 2, com E1 perto de quiet 21/780 e active 29/937. O E1 sozinho não estabelece inviabilidade (o limite do oráculo, 969/974, mostra que os portões não são impossíveis em princípio). Então: #224 registrado como não cumprido, novo fechamento com limites declarados (opção (c)), critério 1 não cumprido e Parte B ainda bloqueada.
- **A decisão que realmente destrava** fica fora desta fase: um novo charter que reveja o dimensionamento do controle red, o D3 e o portão null, com revisão cega e dados novos; ou um registro de inviabilidade. O E1 é um bom primeiro passo só como conversão barata do proxy em registro (cerca de 1.000 a 4.000 CPU-s, um dia), como foi o estágio A.

## 7. O que conferi e o que não conferi

**Conferi**
- O SHA-256 do charter (49af23ce…) e o charter inteiro.
- CLAUDE.md e ROADMAP.md ("How phases work", "Current phase").
- `screen_d5.py` (F1 e `_noise_f1`), `detrend.py`, `params.py` (DetrendParams) e o dimensionamento e `run_case` de `s3_panel.py`.
- `s3_synth2.py` (`control_depths`, variâncias geradoras) e `part-s-diagnosis.md`.
- `bm-diagnostic-v2.json`, `plan-v2.md`, `c4a-stage-a.json`, seu plano e sua nota, `s3-result-r.json`, `s3-manifest-r.json`, `s3-result-s2.json` e `s3-manifest-s2.json`.
- A resposta da revisão cega da correção 4.
- `projection-r3.json`, `cost-basis-r2.json` e a rodada 3 do Codex.

**Não conferi**
- Janelas fantasmas reais (exigem as curvas de luz).
- Os comentários do GitHub e as aprovações citadas.
- As rodadas 1 e 2 do Codex por inteiro.
- O relatório e os dois portões do v0.5.13, o charter do v0.5.13, a correção 4 em si e `bo2-report.md`: usei só o que o charter v0.5.14 cita deles.
- As fontes externas da seção 16.
- `known-results-r2.md` e seus hashes.
- O lançador `launch_v9.py`.

**Arquivos**
- Nenhum arquivo foi criado no repositório.
- Os scripts do proxy ficaram só em `/tmp/px/` no ambiente de revisão (`load.py`, `p1.py`, `p2.py`, `p3.py`), fora do checkout.
- Nada foi copiado para o computador do usuário.

**Memória:** usei apenas a preferência de idioma (português do Brasil). Não há nada novo que valha guardar.
