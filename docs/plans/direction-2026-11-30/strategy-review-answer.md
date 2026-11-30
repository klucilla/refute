## 1. Resumo executivo

- O Refute tem um motor de auditoria que funciona (lock, sorteio drand, dossiê, `verify`) e **um** resultado confirmatório real (v0.5.6, Parte B). Não tem método validado, nem usuário externo.
- A linha da bateria versão 5 gastou 4 fases em 7 dias sem chegar à calibração. O rascunho da v0.5.14 tem, pelos próprios números, chance baixa de passar o #224 (estimo ≤ 10 %) e consome as últimas estrelas novas do DEV-T.
- O projeto derivou de "camada de auditoria para ciência feita por agentes" para "recalibrar sozinho um vetter de TESS", campo em que LEO-Vetter e exoVetter já existem, calibrados por astrônomos.
- **Recomendo:** não abrir a v0.5.14; fechar o #224 como achado publicado (nota + Zenodo); entregar o `refute demo` e empacotar a v0.5.6 como vitrine; adotar as duas trilhas para aliviar o processo.
- Limite desta análise: li os registros, não rodei código nem recalculei resultados; as fases v0.5.7, v0.5.8, v0.5.10 e v0.5.11 eu li só pela tabela do ROADMAP.

## 2. Onde o projeto está

**Entregue e utilizável hoje**

| O quê | Evidência |
|---|---|
| Pacote no PyPI, versão 0.5.12 (única versão publicada lá) | pypi.org/pypi/refute/json, lido em 2026-11-30 |
| 5 releases no GitHub: v0.1.0, v0.2.0, v0.4.0, v0.5.0, v0.5.12 | `gh api repos/klucilla/refute/releases` |
| Zenodo: DOI do software 10.5281/zenodo.23301000; dossiês da v0.4 (23898648); arquivos de reprodução da v0.4 (23874043); dados da v0.5.8 (24485272) | `README.md`, `calibration/v0.4/results/README.md`, `docs/validation/v0.5.8/zenodo/README.md` |
| CLI com 14 comandos, entre eles `lock`, `verify`, `replicate`, `discover`, `calibrate`, `check-dossier` | `src/refute/cli.py` |
| `refute replicate` rodou de ponta a ponta em 5 artigos de ML (v0.3): 1 com todos os claims REPRODUCED, 3 só INCONCLUSIVE por limitação do Refute, 1 com período de resposta | `calibration/v0.3/main/gate/README.md` |
| `refute discover` rodou de ponta a ponta (v0.4): 2 controles e 3 casos com dossiê selado; os 3 casos receberam "SERIOUS OBJECTIONS" da revisão independente | `calibration/v0.4/results/report-4.md` |
| **Um claim confirmatório que sobreviveu** (v0.5.6, Parte B): 300 TOIs sorteados por drand depois do lock; eventos REFUTED no sinal do próprio TOI em 17 de 150 FPs do TFOPWG contra 1 de 150 planetas confirmados, p = 4,7e-05 | `docs/reports/v0.5.6-report.md`, tag `v0.5.6-partb-lock` |

**Ressalvas desse melhor resultado** (mesmo relatório): é concordância com o TFOPWG, não independência; 108 de 150 planetas e 93 de 150 FPs ficaram INCONCLUSIVE; a bateria carrega o rótulo 'WEAKENED; does not meet D1, D2, D4, T2a'. Não achei registro Zenodo próprio da v0.5.6.

**Prometido e não entregue**

- Método validado: tudo é `method_status: not_validated`; os self-claims da v0.1 e da v0.2 falharam (`README.md`).
- Metas D1, D2, D4 e T2a da v0.5: não cumpridas depois de três rodadas de correção (`docs/reports/v0.5.6-report.md`).
- Bateria versão 5 calibrada: não existe. A Parte B está bloqueada (`ROADMAP.md`, "Current phase").
- `refute demo` e `refute check`: só proposta, sem código (`docs/plans/refute-demo-proposal.md`).
- v0.6 (variáveis), v0.7 (matemática), v0.8 (Refute@Home), v1.0: só horizonte (`ROADMAP.md`).
- Comunidade: 0 estrelas, 0 forks, 0 watchers (`gh api repos/klucilla/refute`, 2026-11-30).

**O retrato público hoje** é o aviso do `README.md`: última fase "gate `REFUTED`". O resultado da v0.5.6 não aparece na primeira página.

## 3. Custo do caminho atual

**O que já foi gasto na versão 5**

- 4 fases (v0.5.10 a v0.5.13), todas fechadas "with declared limits (gate `REFUTED`)", de 2026-11-24 a 2026-11-30 (`ROADMAP.md`, "Closed phases"). O rascunho da especificação saiu na v0.5.9.
- Nesses 7 dias: 522 commits (`git log`) e 250 comentários na #218 (`gh api`).
- Só a v0.5.13: 10 emendas ao regimento, com 8 revisões da emenda 2; 102 rodadas do Codex; diário de 6.038 linhas (`docs/reports/v0.5.13-report.md`; `docs/plans/v0.5.14-charter.md`, seção 9; `docs/validation/v0.5.13/log.jsonl`).
- CPU local: 30.091 CPU-s, cerca de 8,4 CPU-h. O custo não é a máquina; é a sua atenção e o uso dos planos de IA.
- Dados reais lidos pela versão 5: um painel de 40 estrelas. Nenhuma calibração.

**A linha v0.5 inteira:** 14 fases em 4 semanas (2026-11-03 a 2026-11-30). Gates: 1 `SURVIVED` (v0.5.6), 3 `WEAKENED`, o resto não aprovado, pausado ou `REFUTED`.

**O repositório:** 5.238 arquivos e 390 MB em `docs/`, contra 126 arquivos em `src/` (`git ls-files`, `du`).

**Por que a v0.5.14 dificilmente passa** (os dois primeiros itens são do próprio rascunho, seção 14)

- A regra D3 (a) reprova a classe com um único slot perdido; a chance de 40 estrelas novas não perderem nenhum é de 13 a 17 %.
- O controle vermelho da classe quieta, com ruído honesto, fica entre 897 e 950 contra o mínimo de 937.
- Cálculo meu: com o limiar 3 sigma, a taxa nominal é 2,7 por 1.000. Um F1 perfeitamente calibrado dá "no máximo 3 de 1.000" em cerca de 71 % das vezes por classe, e 51 % nas duas, supondo casos independentes.
- Juntando: abaixo de 10 % de chance de o #224 passar, mesmo que a correção 5 funcione.
- O ramo A usa as posições 121 a 287 do DEV-T e "there is no third walk" (seção 4). Se falhar, acabaram as estrelas novas desse pool.
- O calendário do ramo A "has no slack" (seção 10).

**Estimativa para o caminho atual** (julgamento meu, pela cadência registrada)

- **Até tentar a Parte B:** 3 a 6 semanas. Depois da v0.5.14 vêm, no ramo B, uma mudança de regra com revisão cega e nova medição; depois o regimento da Parte B, com #230, #225 e #195 pendentes.
- **Até o primeiro uso real** (piloto, aceitação pré-registrada, lock, claim independente): 6 a 10 semanas no ritmo de hoje.
- **Chance de chegar lá com as metas cumpridas até o fim de janeiro:** abaixo de 20 %.

**O ponto de fundo.** O F1 é o OE_box do LEO-Vetter (`docs/plans/v0.5.11-spec.md`, seção 4). O #224 exige que esse teste, sozinho, tenha taxa nominal em curvas reais. O LEO-Vetter não faz isso: ajusta os limiares do conjunto em cerca de 62 mil trânsitos injetados e 16 mil curvas embaralhadas. A decisão de 2026-11-23 já era calibrar o conjunto; o #224 voltou a exigir calibração por teste.

## 4. Opções

| Opção | O que você ganha | Prazo | Custo | Risco principal |
|---|---|---|---|---|
| A. v0.5.14 como está | Na melhor hipótese, um teste (F1) calibrado; mais provável, um registro de inviabilidade | 7 dias, provável extensão | Parecido com a v0.5.13: cerca de 100 rodadas do Codex, 2 a 3 revisões Fable, dezenas de aprovações | Menos de 10 % de sucesso; queima as últimas estrelas novas |
| B. Publicar o achado negativo e reorientar | Um DOI e uma nota curta; o #224 vira resultado, não pendência | 3 a 5 dias | 1 rodada do Codex, 1 leitura sua, nenhuma execução nova | Novidade modesta; autor sem vínculo na área |
| C. Uma demonstração de ponta a ponta | Algo que um visitante roda em 30 s, mais a v0.5.6 como vitrine | 1 a 2 semanas | Código novo em `src/` (parada sua); 2 a 3 rodadas do Codex | Parecer marketing se os rótulos sumirem |
| D. Simplificar o processo | 3 a 4 paradas suas por fase, não dezenas | 2 a 3 dias, com 1 revisão cega | 1 revisão Fable, cerca de 300 mil tokens | Afrouxar o que protege os claims |

**A. Continuar.** O desenho é cuidadoso e o E1 é barato. Mas a pergunta 1 do rascunho ("os limites são atingíveis juntos?") já tem resposta provável nos registros: a etapa A não achou nenhum ν₀, e a revisão cega escreveu que "an honest noise level alone costs the quiet red gate". Continuar é pagar outra v0.5.13 para confirmar isso.

**B. Publicar o negativo.** O achado: o OE_box lido como regra de 3 sigma reprova 51 e 79 de 1.000 casos nulos em 40 estrelas reais, contra cerca de 3 esperados; em 50 das 51 falhas quietas o excesso aparece na curva com detrend e em só 5 na crua (`docs/reports/v0.5.13-report.md`; `docs/validation/v0.5.13/step3/bm/bo2-report.md`).
- É o detrender e a implementação do Refute. O código do LEO-Vetter nunca foi rodado, então a nota não pode afirmar nada sobre ele.
- O efeito é conhecido em qualidade (Pont 2006; Hippke 2019, citados no rascunho). A contribuição é a medida, com registro auditável.
- **RNAAS:** aceita resultado nulo; até 1.500 palavras e uma figura ou tabela; sem revisão por pares; sem taxa. A AAS exige declarar o uso de LLM, e IA não pode ser autora.
- Antes da RNAAS, peça a leitura de alguém da área. A nota é um bom motivo para escrever a uma autora do LEO-Vetter; quem envia é você.

**C. Demonstração.** Duas peças que já existem pela metade:
- `refute demo`: proposta pronta, dados sintéticos, offline, 30 s, sem ciência nova.
- A v0.5.6, Parte B, como "o que o Refute faz": uma página, um comando de reprodução e um registro Zenodo próprio.
- Não recomendo criar agora um modo novo, como replicar parâmetros de planeta publicado: é outra frente de 2 semanas ou mais.

**D. Processo.** O que emperra não é o rigor dos claims, é aplicá-lo a tudo.
- **Manter:** veredito determinístico; lock antes de revelar; ordem provada por push; dado escondido intocado; nada ajustado para passar; fato científico com fonte e data; humano publica e submete; nunca "descoberta confirmada"; testes sem rede; cobertura zero é INCONCLUSIVE; regras de exclusão, privacidade e máquina; direito de resposta.
- **Tirar ou aliviar:**
  - o medidor de CPU e bytes por chamada de `gh` e do Codex. O critério de contabilidade reprovou a v0.5.13 por registro atrasado, numa fase que gastou 8 CPU-h;
  - o vocabulário de veredito em fase de engenharia: "feito" ou "não feito", e `REFUTED` só para claims;
  - revisão cega de emenda de teto;
  - rótulos de limites repetidos por extenso em cada documento;
  - critérios de saída em conjunção com tolerância zero.
- O texto já existe: `docs/plans/two-lanes-proposal.md`. Pelas regras atuais, mudança de regra pede uma revisão cega antes de valer.

**Posicionamento.** O espaço "verificar o que agentes produzem" está aquecido:
- o POPPER (Stanford, 2025) põe agentes para desenhar experimentos de falsificação com controle de erro tipo I;
- o ReplicationBench mediu agentes replicando artigos de astrofísica, com cerca de 22 % de acerto no melhor modelo;
- um artigo de posição de 2026 defende julgar claims de agentes por sobreviverem a tentativas de refutação;
- o NeurIPS 2026 tem um workshop sobre verificação na era dos cientistas de IA, em 12 de dezembro.

Do lado dos vetters: LEO-Vetter (91 % de completude e 97 % de confiabilidade em dados simulados), exoVetter (PASP 2026, testado em 324 mil curvas com Kepler como verdade), TRICERATOPS (probabilidade de falso positivo) e o tess-vetter (21 checagens, licença BSD, com fluxo para agentes).

O diferencial do Refute não é um teste melhor. É o pré-registro com hash, o sorteio cego, o dossiê e o histórico público de falhas.

**Onde um resultado pode aparecer**
- Zenodo: sem barreira; você publica.
- RNAAS: a nota do F1.
- Workshops de agentes e verificação, no ciclo de 2027: um relato de método. Não confirmei prazos.
- JOSS: só com pelo menos 6 meses de histórico público, ou seja, a partir de abril de 2027, e pede evidência de uso.

## 5. Recomendação (2 a 4 semanas)

**Caminho: B, depois D e C. Não a A.**

- **Semana 1.** Fechar o #224 como achado: nota de até 1.500 palavras e um rascunho Zenodo com os registros do painel, só com o que já está commitado. Nenhuma execução nova. Em paralelo, uma revisão cega do texto das duas trilhas.
- **Semana 2.** `refute demo` pela trilha de engenharia. A animação de 6 cenas entra depois.
- **Semanas 3 e 4.** Página e registro Zenodo da v0.5.6, Parte B, como vitrine, com os rótulos visíveis. README com o que funciona no topo. Só então decidir se vale usar exoVetter ou LEO-Vetter como comparadores externos (parada sua, com licença registrada).

**Primeiro passo, amanhã.** Um comentário seu na #218 (https://github.com/klucilla/refute/issues/218) com quatro itens:
1. O rascunho `docs/plans/v0.5.14-charter.md` não é aprovado e fica como registro.
2. O #224 continua aberto e não cumprido. Nenhum limite muda e nenhum rerun é autorizado.
3. Fica autorizado um regimento de uma página para o pacote "nota do F1 + rascunho Zenodo": sem execução científica, 1 rodada do Codex, 1 parada (a sua leitura antes de publicar).
4. Fica autorizada 1 revisão cega (1 agente Fable) da proposta das duas trilhas.

**Sobre "corrigir primeiro, depois seguir".** Essa preferência foi atendida quatro vezes seguidas e cada correção abriu outra. Corrigir, aqui, é declarar o que foi medido e tirar o F1 do caminho crítico.

**O que NÃO fazer**
- Não abrir a v0.5.14 como está, nem gastar as posições 121 a 287 do DEV-T.
- Não relaxar os limites do #224 em silêncio. Qualquer mudança é regra nova, declarada como posterior aos resultados.
- Não submeter à RNAAS antes de uma leitura de alguém da área. Nenhum envio automático.
- Não afirmar nada sobre o código do LEO-Vetter, nem chamar a v0.5.6 de validação.
- Não abrir v0.6, v0.7 ou Refute@Home agora.
- Não criar medidor, ledger ou rótulo novo.

## 6. Fontes

**Web (todas lidas em 2026-11-30)**
- LEO-Vetter, Kunimoto et al.: https://arxiv.org/abs/2509.10619 e https://arxiv.org/html/2509.10619v1 (OE_box > 3; limiares ajustados em TCEs injetados e embaralhados). Li cerca de 200 mil dos 334 mil caracteres da página.
- RNAAS, guia de preparação: https://journals.aas.org/research-note-preparation-guidelines
- RNAAS, escopo: https://journals.aas.org/?p=321
- AAS, uso de IA por autores: https://journals.aas.org/author-llm-guidelines
- JOSS e IA generativa: https://blog.joss.theoj.org/2026/01/preparing-joss-for-a-generative-ai-future
- POPPER: https://arxiv.org/abs/2502.09858
- "Sound Agentic Science Requires Adversarial Experiments": https://arxiv.org/abs/2604.22080
- ReplicationBench: https://arxiv.org/html/2510.24591v2
- Workshop do NeurIPS 2026: https://neurips.cc/virtual/2026/workshop/137492
- TRICERATOPS: https://arxiv.org/abs/2002.00691
- exoVetter (arXiv 2610.32949): https://astrobiology.com/2026/11/01/exovetter-and-a-tess-exoplanet-transit-search-of-kepler-stars-as-ground-truth/
- tess-vetter: https://pypi.org/project/tess-vetter/
- PyPI do Refute: https://pypi.org/pypi/refute/json

**Repositório (commit 451e93a9)**
- `README.md`, `CLAUDE.md`, `ROADMAP.md`, `docs/STATUS.md`
- `docs/reports/v0.5.6-report.md`, `v0.5.9-report.md`, `v0.5.12-report.md`, `v0.5.13-report.md`
- `docs/plans/v0.5.14-charter.md`, `v0.5.13-charter.md`, `v0.5.11-spec.md`, `refute-demo-proposal.md`, `two-lanes-proposal.md`, `next-phases-2026-11-24.md`, `research-2026-11-23/`
- `docs/validation/v0.5.13/step3/bm/bo2-report.md`, `docs/validation/v0.5.8/zenodo/README.md`, `docs/data-publication.md`
- `calibration/v0.3/main/gate/README.md`, `calibration/v0.4/results/README.md` e `report-4.md`
- `src/refute/cli.py`
- Issues #218 (comentários 7281328672 e 7283752079) e #224; lista de issues abertas e de releases pelo `gh api`.

**Da memória do usuário (não do repositório)**
- O objetivo de entrar na área científica e ser referência em open source.
- A decisão de 2026-11-23 de calibrar o conjunto, como o Robovetter e o LEO-Vetter.
- A preferência "corrigir primeiro".
- O plano de demo com animação e a nota RNAAS depois da v0.6.
- O fato de ele seguir solo, sem astrônomo.
- Não encontrei na memória nenhuma instrução dirigida a agentes.

Nenhum arquivo foi criado ou alterado, e nada foi mudado no GitHub.
