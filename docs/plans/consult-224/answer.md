Verdict: RECOMMEND_COMBINED

**Resumo.** Não recomendo gastar a terceira e última rodada numa correção 6 medida contra a regra registrada do Painel R. Essa regra reprova até um teste perfeito na maior parte das vezes (cerca de 7 % de chance de passar, pela conta de 2026-11-30, que refiz em parte), então a rodada falharia quase com certeza, qualquer que fosse o F1. Recomendo combinar: (B) reformular a regra pelos motivos que já estavam escritos antes do NR-R5, usando o texto que a v0.5.17 já deixou pronto e não adotado; (C) parcial, registrar a classe ativa como fora do uso do F1 por enquanto; e rebaixar (A) a exploração barata em dados já expostos, fora da contagem de rodadas. A última rodada vira a medição confirmatória, uma vez, em estrelas novas. Tudo aqui é conselho exploratório, não é veredito do Refute, não é rerun e não conta como rodada.

## 1. O que conferi no repositório

- **A tabela do enunciado está correta.** Somei os 80 registros por estrela em `docs/validation/v0.5.18/nrr5/runs-0005/nrr5-stars/` e obtive os mesmos números de `nrr5-recount.json`: quieta nula 51/2 e 4/4; quieta vermelha 972/2 e 852/4; ativa nula 79/21 e 27/24; ativa vermelha 976/21 e 957/24.
- **A regra registrada** (`s3-result-r.json`, campo `rule`) é a citada: no máximo 3 de 1000, no mínimo 937 de 1000, zero `not_assessed`. `panel_passes: false`.
- **Contagem de rodadas:** 2 de 3 (ROADMAP, CLOSE-V0518 item 4).

Três leituras minhas dos registros já commitados (exploratórias, post hoc, Painel R exposto, sem rodar nada do Refute; eu vi os números antes de fixar as perguntas, então valem só como hipótese):

1. **Classe quieta: a correção 5 parece calibrada.** A mediana de OE5 no braço nulo é 0,635 (o ideal gaussiano é 0,674); 5,5 % ficam acima de 2 (ideal 4,6 %) e 0,40 % acima de 3 (ideal 0,27 %). A queda do vermelho de 972 para 852 acompanha isso: a mediana do vermelho cai de 6,01 (F1 base) para 4,36. É o preço de uma variância honesta, não um defeito a consertar.
2. **Classe ativa: as falhas são de poucos eventos, não de variância média.** 19 das 27 rejeições nulas estão em 4 das 20 estrelas (TIC 400515645: 6; 464646604: 5; 348054109: 4; 230086768: 4). Em 400515645 as falhas têm OE5 entre 10 e 40, enquanto a mediana da mesma estrela é 0,17. Onze estrelas ativas têm zero rejeições.
3. **Dois desenhos diferentes chegam ao mesmo lugar.** O estágio A da correção 4 (espalhamento por época) registrou, em ν₀ = 2, quieta 6 nulas e 848 vermelhas, ativa 9 nulas e 957 vermelhas. A correção 5 (covariância propagada) deu 4 e 852, 27 e 957. Em oito configurações já medidas no Painel R, nenhuma levou a classe ativa abaixo de 9 em 979 (0,9 %).

Das perdas, 21 das 24 ativas e 2 das 4 quietas são do arnês ("a depth outside (0, 0.20]"), numa estrela por classe. O F1 nem chega a ver esses casos.

## 2. Comparação

| | (A) Correção 6 | (B) Reformular a regra | (C) Inviabilidade ou pausa |
| --- | --- | --- | --- |
| Viabilidade | Ideia técnica existe para a classe ativa. Contra a regra registrada, quase nula | Alta: texto pronto na v0.5.17 (§5) e regra de pool rev. 3, ambos não adotados | Imediata |
| CPU | 134 CPU-h (phi = 1) a 199 (phi medido) para a medição sintética do §4, teto 150; mais cerca de 0,54 CPU-h por passada no Painel R | Cerca de 1 a 3 CPU-h na medição real (extrapolação minha do NR-R5: 1.945,5 CPU-s para 4.000 linhas); 1,5 a 3,5 GB | 0 |
| Paradas do mantenedor | 3 a 4, e a confirmação ainda seria outra fase | Cerca de 6 | Pausa: 1. Inviabilidade: 2 a 3 |
| Risco de credibilidade | Alto: sexta correção ajustada nas mesmas 40 estrelas; terceira falha quase certa | Médio: "mudou a trave". Mitigável com declaração, revisão cega e estrelas novas | Baixo |
| Sucesso | Regra registrada, em estrelas novas | Os gates da v0.5.17 §5, uma tentativa, estrelas novas | Registro aprovado |
| Se falhar | 3 de 3; decisão do mantenedor | 3 de 3; vai para (C) | Não se aplica |

### (A) Correção 6

**Ideia concreta.** Manter a correção 5 e acrescentar uma guarda por época antes da comparação par-ímpar: calcular a profundidade de cada trânsito; descartar a época que tenha excursão para cima (flare) na janela ou que destoe das outras da mesma paridade por um múltiplo robusto fixo; se sobrarem menos de 2 ou 3 épocas numa paridade, `not_assessed`. A variância final seria o máximo entre a da correção 5 e a variância empírica entre épocas.

**Por que ajudaria na classe ativa.** As falhas são de eventos localizados (leitura 2), e o espalhamento por época foi o que mais as reduziu (9 contra 27). O LEO-Vetter, de onde vem a estatística do F1, não usa o par-ímpar sozinho: sinaliza trânsitos individuais (qui-quadrado reduzido acima de 5, mais de 25 % de cadências faltando, aumento de fluxo), reprova quando um único evento domina (SNR máximo acima de 0,88 do total, até dez trânsitos) e exige ao menos 3 trânsitos depois da limpeza; a remoção de outliers fica a cargo do usuário.

**Por que não recupera o vermelho da classe quieta.** Com variância honesta, uma injeção de 5 σ_ref só dá 93,7 % de rejeição se o ruído real na janela exceder o de referência em até 10 % no desvio padrão (22 % na variância; conta de 2026-11-30, que refiz). Só reduzir o ruído real dentro da janela mascarada ajudaria (interpolação mais robusta, como o biweight de Hippke et al. 2019, ou processo gaussiano, ambos citados no relatório da v0.5.18), e isso é mudar o detrend, não o F1.

**Por que não é a rodada certa.** A guarda cria abstenções, e a regra registrada exige zero. O melhor resultado plausível na classe ativa é perto de 0,5 a 1 %, não 0,3 %. Um limiar tipo Student é mudança de regra. E mesmo um teste perfeito passaria a regra registrada só cerca de 7 % das vezes (0,714² × 0,129).

### (B) Reformulação

**Motivos limpos** (aritmética sem resultado, ou escritos antes do NR-R5):

- "No máximo 3 de 1000" reprova um teste exatamente calibrado em 28,6 % das vezes por classe. Refiz: P = 0,7142. Não depende de resultado algum.
- O próprio corpo da #224 (2026-11-26, antes do Painel R) pede "uma decisão sobre a regra do controle de sensibilidade sob ruído vermelho". O braço vermelho estava em aberto desde a origem.
- 937 veio de 281/300 em proporção; a regra de Wilson usada nos outros limites daria 919. Inconsistência de derivação, sem resultado envolvido.
- O braço vermelho a 5 σ_ref mede a razão entre o ruído do F1 e o de referência, não a sensibilidade: um F1 que subestima o ruído passa, e um honesto reprova. A conta é sem resultado; foi escrita em 2026-11-30, antes do NR-R5, mas depois do Painel R. Parcialmente contaminado pelo Painel R; diga isso.
- "Zero `not_assessed`" mistura perda do arnês com abstenção do teste. O argumento é estrutural, mas só foi notado por causa das 23 perdas do Painel R. Mesma ressalva.

**Motivos contaminados** (não seriam dados antes do NR-R5): qualquer limite escolhido sabendo de 4, 852, 27 e 957; baixar o vermelho para perto de 852; um teto nulo entre 0,4 % e 2,7 %; tirar ou tratar à parte a classe ativa (inclusive na minha recomendação abaixo); mexer agora em c_N, D, c_R ou c_L da v0.5.17; o teto "ligado ao uso" (retenção de 0,80 da Parte B), que é anterior ao NR-R5 mas posterior ao Painel R e convém demais.

**O texto da v0.5.17 §5** (100 estrelas por classe, 20 slots, N = 2.000; c_N = 17; D = 2,00 com c_R = 61; c_L = 199) foi fixado antes do NR-R5 e antes de a correção 5 existir. Hoje se sabe que, pelas taxas do NR-R5, a quieta passaria (0,4 % contra teto de 0,85 %) e a ativa não (2,7 %). Isso tem de constar. Dois pontos para a revisão cega pesar, sem mudar nada agora: 17 de 2.000 é mais frouxo que o enunciado original "limite superior de Wilson abaixo de 1 %" (que daria 11); e c_R = 61 é fraco como prova de sensibilidade, como a própria especificação admite. Pela binomial simples, uma taxa real de 0,85 % passa 56 % das vezes e 1,43 % passa 1,3 %.

**O que exige.** Charter novo que declare a mudança como posterior aos resultados; citação de todas as tentativas (correções 1 a 4, Parte S, S2, Painel R, BM, estágio A, rascunho da v0.5.14, pareceres de 2026-11-30, v0.5.16, v0.5.17 com sua consulta, v0.5.18 com a previsão da revisão cega, o NR-R5, D2 e o gate REFUTED, e esta consulta); revisão cega de congelamento dos textos exatos (gates, pool, versão do F1) com `APPROVABLE`; adoção pelo mantenedor citando o SHA; lock; uma única medição no pool prospectivo (setor liberado depois do lock, espera de até umas 5 semanas); o Painel R nunca é repontuado e `panel_passes: false` permanece.

### (C) Inviabilidade ou pausa

A pausa custa uma decisão. O registro de inviabilidade pede evidência, Codex, revisão independente e aprovação. Há evidência para a classe ativa (oito configurações, nenhuma abaixo de 0,9 %). Mas inviabilidade geral do F1 seria afirmar demais: na classe quieta a correção 5 parece alcançável sob uma regra resolúvel, e a guarda por época nunca foi testada. Consequência: o F1 segue sem uso em dados reais e a Parte B segue bloqueada; outras linhas andam pelo caso (c).

## 3. Recomendação

1. **Não abrir a correção 6 como terceira rodada** contra a regra registrada.
2. **Reformular a regra (B)** usando a v0.5.17 §5 e a regra de pool como estão, levadas à revisão de congelamento. Nenhum número novo.
3. **Decidir o escopo de classe antes de qualquer dado novo**, e mandar a escolha à revisão cega como mudança motivada pelo NR-R5:
   - **Caminho 2 (recomendo):** a rodada confirmatória decide só a classe quieta, com a correção 5 congelada. A classe ativa é medida e apenas relatada, se o pool render. Para a ativa, registra-se pausa: o F1 se abstém (`not_assessed`) em estrelas não quietas até haver método e medição próprios. Isso estreita a alegação, não afrouxa limite. A classe intermediária nunca foi medida; o charter precisa dizer o que o F1 faz nela.
   - **Caminho 1 (mais conservador, se a revisão recusar a divisão):** os seis gates como estão, com a leitura por classe fixada antes do lock. O desfecho provável é quieta passa, ativa falha, #224 não atendida e 3 de 3.
4. **Rebaixar (A) a exploração:** a guarda por época pode ser estudada no Painel R exposto (cerca de 0,54 CPU-h por passada, cada uma com aprovação de rerun), sem contar rodada e sem entrar na confirmação agora.
5. **Não rodar o §4 sintético como está** (134 a 199 CPU-h): a revisão cega previu que ele diria pouco sobre o problema real, porque as células não têm detrend. Se a revisão de congelamento pedir evidência sintética, uma versão reduzida com detrend custa cerca de 0,23 a 0,34 CPU-h por réplica e célula.

**Sucesso, fixado antes:** os três gates da classe quieta (nulo, vermelho, cobertura) da v0.5.17 §5 passam, numa tentativa, em 100 estrelas novas. **Se falhar:** 3 de 3, sem quarta rodada; pausa ou registro de inviabilidade, e o F1 fica fora de dados reais.

**Risco que fica.** A abstenção em estrelas não quietas pode ferir a meta de cobertura proposta para a Parte B: na triagem da v0.5.13 só 51 de 110 estrelas eram quietas. Isso precisa ser pesado antes de adotar o Caminho 2.

## 4. Menor próximo passo

Um comentário de decisão do mantenedor na #218 que: (a) registre que a terceira rodada não será uma correção 6 contra a regra registrada; (b) autorize uma recontagem diagnóstica de CPU zero, com pergunta registrada antes, dos 80 registros por estrela já commitados, para verificar as três leituras da seção 1 (exploratória, post hoc, sem rerun); (c) peça o rascunho do charter confirmatório com os Caminhos 1 e 2 descritos, para a revisão de congelamento escolher. Nenhum dado é baixado e nenhuma rodada é gasta.

## 5. O que não pude conferir

- Os comentários da #218, inclusive a autorização CONSULT-224: li só as cópias no repositório e a #224.
- Não rodei código, testes nem medições do Refute. Não li curvas de luz; a causa física dos eventos nas quatro estrelas ativas é hipótese.
- Minhas leituras por estrela são post hoc e foram vistas antes de eu fixar as perguntas.
- As probabilidades binomiais supõem linhas independentes; com correlação dentro da estrela, as margens são menores.
- O rendimento do pool prospectivo, o calendário dos setores e o custo da medição real: usei a consulta da v0.5.17 e uma extrapolação do NR-R5.
- 0,129 (chance de zero perdas), o 919 de Wilson e os limites 1,218 e 1,709 são do parecer de 2026-11-30; refiz só 0,714 e a taxa por razão de ruído.
- As metas da Parte B (retenção 0,80, cobertura 0,70): citadas do mesmo parecer.
- LEO-Vetter: li só os primeiros 100.000 caracteres (seção III); a seção do par-ímpar e a Tabela 1 (1,65 %) vêm do parecer de 2026-11-30. Carter e Winn 2009, Hippke et al. 2019, Foreman-Mackey et al. 2017: não relidos, cito pelo repositório.
- Se o detrend de produção corta flares de modo diferente do AM2 do Painel R.

## 6. Fontes

Repositório, checkout `341eec55`: `ROADMAP.md`; `CLAUDE.md`; `docs/reports/v0.5.18-report.md` e sua correção de 2026-12-02; `docs/plans/v0.5.18-charter.md`; `docs/plans/v0.5.18-f1-correction-5.md`; `docs/plans/v0.5.18-blind-review/answer.md`; `docs/gates/v0.5.18-review-translation-en.md`; `docs/validation/v0.5.18/nrr5/` (recontagem e 80 registros); `docs/plans/v0.5.17-gates-spec.md`; `docs/plans/v0.5.17-pool-rule.md`; `docs/plans/v0.5.17-consult/answer-translation-en.md`; `docs/plans/direction-2026-11-30/gates-review-answer-translation-en.md`; `docs/validation/v0.5.13/step3/s3-result-r.json` e `c4a/note-2026-11-30-stage-a-exit-1.md`; `docs/validation/v0.5.14/note/f1-real-noise-note.md`; `src/refute/packs/tess/screen_d5.py`; issue #224 (cópia de hoje).

Externas, todas lidas em 2026-12-02 por extração automática, não conferidas linha a linha:

- Kunimoto et al. 2025, LEO-Vetter (testes por trânsito, dominação por evento único, mínimo de 3 trânsitos, outliers a cargo do usuário): https://arxiv.org/html/2509.10619v1
- Pont, Zucker e Queloz 2006 (resumo: o limiar com ruído vermelho pode ser bem maior que com ruído branco): https://arxiv.org/abs/astro-ph/0608597
- Thompson et al. 2018, Robovetter DR25 (resumo: completude acima de 85 % e confiabilidade acima de 98 % para períodos abaixo de 100 dias, medidas em dados simulados): https://arxiv.org/abs/1710.06758
- Lakens 2024, "When and How to Deviate From a Preregistration", Collabra: Psychology 10(1) (um desvio pode reduzir ou aumentar a severidade do teste; nem todo desvio é problema): https://research.tue.nl/en/publications/when-and-how-to-deviate-from-a-preregistration/
- Rubin, arXiv 2408.12347 (resumo: desvios baseados na amostra inflacionam o erro tipo I em quantidade desconhecida): https://arxiv.org/abs/2408.12347

Rascunhos e contas: `/home/claude/consult224/scratch/` (`tally.py`, `tails.py`, `arith.py`, `notes.md`).
