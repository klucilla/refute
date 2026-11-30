# Parecer estatístico: os portões de #224 (F1, painel de curvas reais)

Trabalho só de leitura no checkout `451e93a9`. Nada foi escrito no repositório nem no GitHub; os scripts ficaram em `/tmp/oc/`. **Todo número calculado abaixo é `exploratory`**, sob as hipóteses declaradas em cada tabela.

## 1. Resumo

- O portão nulo "≤ 3 de 1.000" reprova um teste perfeitamente calibrado em 28,6 % das vezes por classe; com D3 (a), um F1 perfeito passa o painel inteiro em cerca de 7 % das vezes.
- O controle vermelho dimensionado em sigma de referência só é atingível por um teste honesto se a variância real na janela exceder a de referência em no máximo 22 %. Entre 1,22 e 1,71 ele reprova o teste honesto e aprova o que subestima o ruído.
- Os portões sintéticos (≤ 19 de 3.000; ≥ 281 de 300) estão bem desenhados e podem ficar.
- Recomendo manter a mesma regra de Wilson ("limite superior < 1 %") com n = 2.000 por classe (≤ 11), controle vermelho em 7,5 sigma de referência e orçamento de 5 % para `not_assessed`.
- A mudança é pós-resultado: precisa de novo charter, revisão cega e medição só em estrelas novas (posições 121 em diante do DEV-T).

## 2. Diagnóstico dos portões

**Fórmulas do código** (`src/refute/packs/tess/screen_d5.py`, `_f1_box`):

- `var_par = s2 / W_par + sigma_r² / N_eff,par`
- `OE = |m_odd − m_even| / sqrt(V_odd + V_even)`; falha se `OE > 3`.
- `sigma_r² = max(0, max(R_0, mean_j R_j))`, estimado só nos bins da linha de base, que entram no ajuste da tendência. As janelas, mascaradas do ajuste, não entram.

**Modelo usado nas tabelas:** contraste gaussiano; k = variância real / variância que o F1 usa; linhas independentes. Taxa nula: `p(k) = 2Φ(−3/√k)`, ou seja, 0,27 %, 0,62 %, 1,43 %, 3,39 % e 8,33 % para k = 1, 1,2, 1,5, 2 e 3.

**Origem das constantes (conferida por cálculo):**

| Constante | Regra que a reproduz | Observação |
| --- | --- | --- |
| 3 de 1.000 | maior contagem com Wilson bilateral 95 % superior < 1 % | regra reaplicada em n menor |
| 19 de 3.000 | a mesma regra | n adequado |
| 281 de 300 | menor contagem com Wilson inferior ≥ 0,90 | n adequado |
| 937 de 1.000 | 281/300 em proporção | a regra de Wilson em n = 1.000 daria 919 |

Os dois portões reais foram derivados de modos diferentes, e ambos ficaram mais apertados que os sintéticos.

**Portão nulo: probabilidade de passar**

| k | Real, ≤ 3 de 1.000 | Sintético, ≤ 19 de 3.000 (uma célula) | Sintético, dez células |
| --- | --- | --- | --- |
| 1 (calibrado) | 0,714 | 0,9997 | 0,997 |
| 1,2 | 0,136 | 0,605 | 0,007 |
| 1,5 | 0,0003 | 0,00003 | ~0 |
| 2 e 3 | ~0 | ~0 | ~0 |

- O portão real tem poder de sobra, mas rejeita o teste bom em 28,6 % das vezes por classe (49 % nas duas).
- O painel reprovou com 51 e 79, muito além de qualquer tolerância razoável; a falha não é artefato do "3".
- Se a calibração variar de estrela para estrela (fator log-normal, mediana 1, desvio 0,2 em ln k), a chance do teste "calibrado na mediana" cai de 0,71 para 0,49; com 0,4, para 0,15 (simulação, 6.000 repetições). Perto de 3 sigma, 20 % de erro na variância multiplica a taxa por 2,3.

**Controle vermelho.** Com a = σ_real/σ_ref e b = σ_F1/σ_ref, a taxa de rejeição é `Φ((5 − 3b)/a)`.

| k | F1 honesto (b = a = √k): taxa; P(≥ 937) | F1 que subestima (b = 1, a = √k): taxa; P(≥ 937) |
| --- | --- | --- |
| 1 | 0,977; 1,000 | 0,977; 1,000 |
| 1,2 | 0,941; 0,737 | 0,966; 1,000 |
| 1,5 | 0,860; 0,000 | 0,949; 0,957 |
| 2 | 0,704; 0,000 | 0,921; 0,034 |
| 3 | 0,455; 0,000 | 0,876; 0,000 |

- **O que ele mede.** No sintético, a profundidade usa a covariância geradora (5 sigma verdadeiros). Lá ele mede perda de sensibilidade: variância superestimada em 1,5 vezes passa só 4,5 % das vezes, em 2 vezes nunca. Contra subestimação não tem poder, o que é correto, pois isso é papel do nulo.
- **O acoplamento no painel real.** A profundidade é 5 σ_ref, e σ_ref não contém o erro de interpolação do detrend. O portão passa a medir a razão σ_F1/σ_ref misturada com o ruído real. Ele está no joelho da curva de potência: 977 esperados contra 937 exigidos deixam só 22 % de folga em variância.
- **Limites exatos:** o teste honesto atinge 0,937 até k = 1,218; o que subestima, até k = 1,709.
- **Coerência com o que se conhece:** a etapa A com ν₀ = 2 deu vermelho quieto 848 de 998, o que equivale a k ≈ 1,5. O BM mediu chi-quadrado reduzido de 1,65 nas janelas quietas. Com k ≈ 1,5 os dois portões são incompatíveis por construção.

**D3 (a), zero `not_assessed`.**

- Com 5 % de estrelas afetadas (2 de 40 no painel): 0,358 por classe e 0,129 nas duas.
- As 23 perdas foram todas "non-evaluable at sizing", isto é, falhas do arnês de injeção, antes de o F1 ver qualquer dado. O portão pune o F1 por algo que não é dele.
- **Conjunto:** um F1 perfeito passa o painel real com probabilidade ≈ 0,714² × 0,129 ≈ 0,066 (0,087 com os 17 % da revisão cega).

## 3. Propostas de portões

**Comuns aos três conjuntos:**

- Portões por classe, não agrupados: as classes diferem (5,1 % contra 7,9 %) e o agrupamento esconderia a ativa atrás da quieta.
- Portões sintéticos inalterados.
- `not_assessed` nunca conta como aprovação. No braço de sensibilidade conta como "não rejeitado". No nulo sai do denominador, mas consome o orçamento.
- **Orçamento:** no máximo 5 % das linhas planejadas por classe e por braço. As perdas do arnês e as do F1 são relatadas separadamente, com motivo.
- **Estrelas são o recurso escasso.** O DEV-T tem 167 posições livres (121 a 287). Pelo rendimento do v0.5.13 (18 ativas em 110), a chance de achar 20 ativas é 0,95; 25, 0,72; 30, 0,32. Aumenta-se o número de slots por estrela, não o de estrelas.

| | **Conjunto 1: mesma regra de Wilson, n maior** | **Conjunto 2: tolerância binomial, n atual** | **Conjunto 3: duas caudas e curva de potência** |
| --- | --- | --- | --- |
| Linhas nulas por classe | 2.000 (20 × 100) | 1.000 (20 × 50) | 2.000 (20 × 100) |
| Portão nulo | ≤ 11 falhas | ≤ 6 falhas | ≤ 11 falhas e escala do núcleo `median|z|/0,6745` em [0,85; 1,10] |
| Sensibilidade | vermelho a 7,5 σ_ref, ≥ 937 de 1.000 | o mesmo | braço alternado, banda SNR ≥ 30: ≥ 304 de 320; curva em 4, 5, 6, 7,5 e 10 σ_ref só relatada |
| P(passar o nulo), k = 1 | 0,990 | 0,980 | 0,990 |
| k = 1,2 | 0,423 | 0,579 | ≈ 0,3 (duas condições; núcleo sozinho 0,55, não simulado em conjunto) |
| k = 1,5 | 0,0001 | 0,011 | ~0 |
| Taxa verdadeira de 1 % | 0,021 | 0,129 | 0,021 |
| k = 1, estrelas heterogêneas (desvio 0,2) | 0,886 | 0,890 | não simulado |
| Superestimação da variância | pega acima de ~4 vezes | o mesmo | pega em 1,5 vezes (núcleo: 0,07 de passar em k = 0,67) |
| Teste honesto, sensibilidade, k = 1,5; 2; 3 | 1,00; 1,00; 0,001 | o mesmo | passa até k ≈ 5 |
| Orçamento de perdas, cenário do painel | 0,987 por classe | 0,987 | 0,987 |
| F1 perfeito passa tudo (duas classes) | ≈ 0,96 (0,77 com heterogeneidade 0,2) | ≈ 0,94 (0,77) | ≈ 0,96 |

Hipóteses adicionais: o cenário de perdas supõe 2,5 % de estrelas com perda pequena (2 slots) e 2,5 % com perda grande (21 slots); o braço alternado usa a aproximação `OE ≈ SNR/(4a)`, que não conferi contra o código de dimensionamento.

**Tamanhos de amostra (independência):**

- Falsa rejeição ≤ 5 % e poder ≥ 90 % contra k = 1,5: bastam 500 linhas (≤ 3).
- Contra k = 1,2: 3.100 linhas (≤ 13).
- Demonstrar taxa < 1 % com 5 % de erro de cada lado: 1.200 linhas (≤ 6).
- Nenhum tamanho viável separa k = 1 de k = 1,2. A tolerância honesta é "taxa abaixo de 1 %", equivalente a k ≤ 1,36.

**Recomendação: Conjunto 1 como portão, com a escala do núcleo e a curva de potência do Conjunto 3 relatadas.**

- Ele não cria regra nova para o nulo: mantém a afirmação original e corrige só o tamanho da amostra.
- O único parâmetro novo é o 7,5. Ele se declara como "o F1 pode custar no máximo 1,5 vez em sigma sobre a referência" (5 × 1,5), e a decisão é do mantenedor.
- **Não recomendo dimensionar o vermelho no ruído do próprio F1.** A taxa viraria `Φ(2b/a)`: um F1 que inflasse a variância 100 vezes passaria sempre. A regra "neither depth uses an F1 output" deve ficar.

**Avisos de honestidade:**

- O "≤ 6" do Conjunto 2 coincide com a contagem quieta da etapa A (6 de 998, ν₀ = 2). É mais um motivo para não escolhê-lo.
- Os resultados conhecidos sugerem que o 7,5 passaria (a ≈ 1,24 na classe quieta). Isso tem de constar no charter.
- 100 slots por estrela numa curva de 27 dias se sobrepõem. O n efetivo é menor que 2.000, e o intervalo por reamostragem de estrelas deve continuar no relatório.

## 4. Prática publicada

Todas as páginas foram lidas em 2026-11-30 por extração automática, não conferidas linha a linha.

- **Kepler DR25 Robovetter** (Thompson et al. 2018, https://arxiv.org/pdf/1710.06758):
  - Estatística ímpar-par `σ_OE = |d_odd − d_even| / sqrt(σ_odd² + σ_even²)` (Eq. A16), com limiares 1,1 (método por medianas) e 11,2 / 19,8 (model-shift).
  - Os limiares foram "empirically derived using manual checks and transit injection"; não estão entre as métricas otimizadas.
  - Confiabilidade medida com 14.953 TCEs invertidos e 13.782 embaralhados; completude com injeções em 146.294 alvos.
  - Otimização com completude-alvo C₀ = 0,8; eficácia 0,9956; 85,2 % dos injetados aprovados.
  - Na caixa difícil (200 a 500 d): 76,7 % de completude e 50,5 % de confiabilidade.
- **LEO-Vetter** (Kunimoto et al. 2025, https://arxiv.org/html/2509.10619v1), a fonte da Eq. 11 do F1:
  - Reprova com `OE_box > 3`, combinado a versões trapézio e modelo, com ruído rosa de Pont et al.
  - Limiares otimizados minimizando `sqrt((1−C)² + (1−R_FA)²)` sobre 62.410 injeções e 15.655 TCEs embaralhados.
  - Completude 91,00 %, eficácia 99,91 %, confiabilidade 96,97 %.
  - **A Tabela 1 dá 1,65 % dos planetas injetados reprovados nos testes ímpar-par**, cerca de 6 vezes os 0,27 % gaussianos, aceitos dentro de uma perda total de 9 %. É o conjunto de testes ímpar-par e outra população (anãs M), mas mostra que 0,3 % em curvas reais é mais estrito que a prática da própria fonte.
- **Kepler DV** (Twicken et al. 2018, https://ar5iv.arxiv.org/html/1803.04526): qui-quadrado com 1 grau de liberdade; relata significância e não aplica limiar. O texto diz que o DV "was specifically not tasked with rating, ranking or otherwise classifying". A validação sistemática não aparece no trecho lido.
- **DAVE** (Kostov et al. 2019, https://ar5iv.arxiv.org/html/1901.07459):
  - Começou com `σ_odd-even > 4` e passou a `(σ_odd-even / F_red) > 4` para descontar ruído vermelho.
  - Sem injeção-recuperação nem alarmes simulados.
  - Validação por concordância: 2.609 de 2.886 disposições (cerca de 90 %) e 276 planetas confirmados aprovados.
- **TRICERATOPS** (Giacalone et al. 2021, https://arxiv.org/abs/2002.00691v2): não tem portão ímpar-par; valida com FPP < 0,015 e NFPP < 10⁻³, testado em 68 TOIs.

**Leitura.** Nenhum desses pipelines exige taxa nominal gaussiana de um teste isolado em dados reais, nem zero casos não computáveis. Eles orçam a completude total (80 a 91 %) contra a rejeição de alarmes falsos (97 a 99,9 %) e medem as duas em milhares de injeções e alarmes simulados. Testes não aplicáveis são tratados por regras de aplicabilidade.

## 5. Procedimento honesto para a mudança

1. **Novo charter** (ou emenda datada antes do trabalho) que declara a mudança como pós-resultado e cita a tabela `known-results-r2.md` com todas as tentativas.
2. **Cada parâmetro com sua derivação escrita:** n, 11, 7,5, 5 %. Nenhum derivado de contagens do painel; as coincidências conhecidas são declaradas.
3. **Revisão cega nova** da regra, antes da adoção (mudança de regra, até três rodadas do Codex).
4. **Pré-registro com prova de ordem**, e medição única só em estrelas novas (DEV-T 121 em diante), sementes novas e checagem de colisão.
5. **O painel R, S2 e a etapa A não são repontuados** sob a regra nova, nem como "ilustração".
6. **O resultado antigo permanece:** `panel_passes: false`, #224 não atendido no v0.5.13.
7. **Uma só tentativa.** Falha vira registro, não nova calibração do portão.

**Parágrafo para o charter (em inglês):**

> **Gate redesign for #224's real-curve panel, adopted after results were known.** This charter replaces the real-curve limits of #224 (the v0.5.13 charter, step 3: per activity class, at most 3 null rejections of 1,000, at least 937 red-control rejections of 1,000 at five reference sigma, zero `not_assessed`). The change is made with every result of section 3 known, in particular: the panel R failed (null 51 and 79; red 972 and 976; 2 and 21 planned slots lost); stage A found no ν₀ meeting every limit (quiet null 6 to 24 of 998, quiet red 848 to 949); correction 4 was not adopted. No earlier verdict, record or label changes: `panel_passes: false` stands and #224 remains unmet for v0.5.13. The reasons for the change are properties of the old limits that do not depend on those results: under an exactly calibrated test, "at most 3 of 1,000" passes with probability 0.714 per class; the zero-`not_assessed` rule makes any harness loss fatal; and the five-reference-sigma control can be met by an honest test only if the true contrast variance exceeds the reference variance by at most 22 %. The new limits, per activity class, are: (1) null: 2,000 planned rows (20 stars, 100 slots each); at most 11 rejections among assessed rows, the largest count whose two-sided 95 % Wilson upper endpoint is below 1 %, the same rule that gave 3 of 1,000 and 19 of 3,000; (2) sensitivity: 1,000 planned red-control rows at 7.5 reference sigma, sized as before with no F1 output; at least 937 rejections, a lost row counted as not rejected; the five-reference-sigma arm is reported, not gated; (3) coverage: at most 5 % of the planned rows of each gated arm lost or `not_assessed`, harness losses and F1's own `not_assessed` reported separately with reasons; `not_assessed` is never a pass. Declared: the value 7.5 allows F1's effective noise to exceed the reference by a factor 1.5 and was chosen knowing that stage A implies a factor of about 1.24 for the quiet class; the count 11 was fixed by the stated rule and sample size, not by any recorded count; rows on one star are not independent, and the star-cluster interval is reported beside each gate. The synthetic limits do not change. These limits take effect only after a fresh blind review returns `APPROVABLE` and the maintainer adopts them in #218 citing this commit. They are measured once, on DEV-T positions 121 onward and fresh seeds, under a pushed manifest with its order proof. No exposed case is re-scored under them. A failure is recorded as a failure and does not reopen the limits.

## 6. F1 é necessário?

**O que o F1 é:** o único teste "core" da versão 5. `compute_screen` rejeita se o F1 falha; logo, retenção de planetas ≈ 1 − taxa nula do F1.

**O que a Parte B exige a jusante** (alvos propostos para o v0.6): retenção com Wilson inferior ≥ 0,80 e cobertura ≥ 0,70.

- Com 137 planetas avaliados bastam 118 retidos (86 %).
- Com os 5 a 8 % medidos, a retenção seria 92 a 95 %, com Wilson inferior entre 0,87 e 0,91: passa.
- O portão de 0,3 % e zero perdas é cerca de 50 vezes mais estrito que o uso a jusante.

**Riscos de levar o F1 com limite declarado:**

- Rejeição falsa de planeta real 20 a 30 vezes acima do nominal, pior perto de flares (12 % na classe ativa).
- No modo `replicate`, isso empurra para `NOT_REPRODUCED` ou `FRAGILE` um artigo correto: dano a terceiros e à reputação do projeto.
- As taxas vêm de 40 estrelas já expostas, com caudas pesadas.
- O detrend de produção difere do AM2 (limite já declarado).
- A calibração da Parte B absorveria um viés que depois teria de ser desfeito.

**Minha avaliação.** O portão em curvas reais é necessário antes de qualquer uso confirmatório (v0.6): ele foi o único que achou o erro de interpolação, e o sintético passou. Para a Parte B, que é exploratória e em dados de desenvolvimento, o F1 poderia seguir com limite declarado e característica operacional relatada (taxa nula por classe com intervalo por estrela, curva de potência, taxa de `not_assessed`). Isso contraria a frase vigente "A close with declared limits does not satisfy a failed precondition". É mudança de regra, decisão do mantenedor, com emenda datada e resultados declarados; não pode ser feita por interpretação.

## 7. O que conferi e o que não conferi

**Conferi:**

- Li o charter v0.5.13 (passo 3 e seções 1, 2, 4, 5), `plan-proposed.md`, o charter v0.5.14 (seções 1 a 4, 5.2, 5.4, 11 a 16), `s3-result-r.json` (contagens por estrela), `bo2-report.md`, a seção 9 da correção 4, `_noise_f1`, `_f1_box` e `compute_screen`, e `s3-screening-log-2.json` (rendimento 51 quietas, 41 intermediárias, 18 ativas em 110).
- Recalculei 0,714; 0,358 e 0,129; os limites 1,218 e 1,709; e a origem das constantes 3, 19, 281 e 937.

**Não conferi:**

- A etapa A e o resultado da revisão cega: usei os números como o charter v0.5.14 os copia; não abri os JSON de `c4a/` nem as respostas do Codex.
- A faixa "780 a 897" do enunciado: o charter traz "897 a 950"; não achei a origem de 780.
- O código de dimensionamento do painel: a aproximação `OE ≈ SNR/4` do braço alternado é minha.
- Não rodei código do repositório nem usei `gh`.
- A validade do modelo gaussiano: o BM mostra núcleo 1,30 vez mais largo e caudas 350 a 600 vezes acima do esperado além de 4 sigma. As tabelas em k são tradução, e o que vale é a taxa.
- A independência entre slots da mesma estrela e os valores 0,2 e 0,4 de heterogeneidade: são cenários, não medidas.
- As fontes externas além dos trechos extraídos. Em particular, a seção IV.4 do LEO-Vetter veio resumida, e a fração de injeções reprovadas pelos testes ímpar-par no DR25 não apareceu.
