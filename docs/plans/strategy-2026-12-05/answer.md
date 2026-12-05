Recommendation: lançar a 0.5.20 nesta semana (demo corrigida, PyPI e Zenodo), deixar o #224 pausado, não abrir a v0.6, e gastar as semanas seguintes em: regra de proporcionalidade de uma página, lado visual da demo e um piloto pequeno de matemática por reverificação de certificados.

## Resumo

O Refute tem dois meses de vida pública (repositório criado em 2026-10-07), 20 fases na linha v0.5 e **um** resultado confirmatório que sobreviveu (v0.5.6, Parte B). Desde então, sete fases seguidas (v0.5.13 a v0.5.19) produziram registros, não resultados; a última gastou 27 rodadas de Codex e cerca de 1,16 milhão de tokens de Fable para **não** rodar uma medição de 4 minutos de CPU. O que um visitante encontra hoje é pior do que o projeto merece: o `pip install refute` entrega a 0.5.12 sem o `refute demo` que o README anuncia, e a caixa de status do README ainda diz que a última fase foi a v0.5.12. Nenhum humano de fora leu ou rodou nada (0 estrelas, 0 forks, 0 observadores). A minha opinião franca: o gargalo não é mais ciência nem mais rigor; é que ninguém consegue ver o que já existe, e o processo confirmatório custa cem vezes o que mede. Por isso a ordem é A, depois F (curta), depois B, depois um piloto de E em formato que não permite repetir o padrão da v0.5. C e D ficam fora deste período.

## Comparação

| Opção | Valor para os objetivos | Tempo até algo visível | Custo estimado | Risco | Sucesso seria |
|---|---|---|---|---|---|
| **A.** Release 0.5.20 | Alto e imediato: conserta a promessa quebrada do README | 2 a 3 dias | 1 a 2 sessões, 2 rodadas de Codex, 1 comentário seu, 2 cliques (PyPI, Zenodo), CPU desprezível | Baixo. Único risco: virar "fase" com gate | `pip install refute && refute demo` funciona em máquina limpa; README com status atual |
| **B.** Lado visual | Alto para divulgação e YouTube; é o que diferencia de LEO-Vetter e tess-vetter para leigos | 1 a 2 semanas | 4 a 6 sessões, 3 rodadas de Codex, 2 comentários seus | Médio: parecer marketing se os rótulos sumirem | Relatório HTML único e animação de 6 cenas gerados de uma execução real da demo, em PT e EN |
| **C.** Reabrir #224 com LEO-Vetter | Baixo agora. Não resolve o #224 como escrito | 2 a 4 semanas | Dezenas de rodadas, dependência nova, primeira execução de código de terceiros, muitos stops | Alto: quarta tentativa no mesmo ponto; licença GPLv3+ contra Apache-2.0 | Não vejo sucesso provável neste formato |
| **D.** v0.6 estrelas variáveis | Baixo a médio. Campo ocupado, exige calibração em ruído real, sem astrônomo | 4 a 8 semanas | Parecido com a linha v0.5 | Alto: repetir a v0.5 em outro alvo | Um classificador calibrado, o que a v0.5 não conseguiu |
| **E.** Matemática antes | Médio a alto se for pequeno: prova que o motor é agnóstico, sem ruído e sem inventário de exposição | 1 semana (piloto) | 3 a 5 sessões, 3 rodadas de Codex, 3 comentários seus, minutos de CPU | Médio: novidade modesta; campo com atores fortes | N certificados públicos reverificados por código próprio, com dossiê |
| **F.** Reforma de processo | Alto, mas só se couber em uma página | 2 dias | 1 sessão, 1 revisão cega (cerca de 250 mil tokens), 1 comentário seu | Médio: virar a "dieta 5" com rodadas próprias | Fase confirmatória pequena com 3 stops seus e teto de 5 rodadas de Codex |
| **G.** Um leitor humano da área | O maior valor de credibilidade por custo | 1 e-mail seu | Zero tokens | Baixo: silêncio | Um astrônomo lê a nota F1 (já pronta, DOI 10.5281/zenodo.24697706) e responde |

## Por que essa ordem

**A primeiro.** Bangerth e Heister, no estudo clássico sobre bibliotecas científicas abertas, dizem que a instalação é o primeiro contato e que pacotes difíceis de instalar perdem boa parte dos usuários ali; e que o software precisa ao menos "funcionar", ou seja, fazer o que anuncia. Hoje o Refute falha nesse teste básico por um detalhe de empacotamento. Isso também respeita a sua preferência de corrigir antes de avançar: a falha a corrigir é a demo, não o #224.

**O #224 fica pausado, e C não o destrava.** O LEO-Vetter existe no PyPI (1.2.0, de 2026-07-29), mas é GPLv3+ e o Refute é Apache-2.0. Mais importante: o #224 exige que o teste par-ímpar, sozinho, tenha taxa nominal de falsos alarmes em curvas reais. O LEO-Vetter não promete isso; ele ajusta os limiares do conjunto em trânsitos injetados e curvas embaralhadas, como o Robovetter do Kepler fez (completude acima de 85 % e confiabilidade acima de 98 % medidas em dados simulados). Trocar o motor exigiria trocar a regra depois dos resultados conhecidos. É uma decisão legítima, mas é outra pergunta, e não cabe em quatro semanas. A conclusão desconfortável: três rodadas falharam e a Parte B da v0.5.13 provavelmente nunca rodará como foi registrada. Um registro curto de "mudança de pergunta" no futuro é mais honesto do que uma quarta rodada.

**D repete a v0.5.** Estrelas variáveis significam classificar sinais em ruído real, com catálogos de licença restrita (TESS-EB, Gaia) e sem ninguém da área no projeto. É a mesma estrutura que consumiu um mês.

**E, mas em versão pequena e diferente da do ROADMAP.** A matemática tem o que a v0.5 não tinha: veredito exato, sem ruído, sem calibração, sem estrela "exposta". Só que o campo mudou em 2026. Um modelo da OpenAI refutou em maio uma conjectura de Erdős de 1946; a Declaração de Leiden pede salvaguardas; e Thomas Bloom resumiu o problema: soluções geradas por IA que ninguém consegue conferir. Já existe uma biblioteca aberta de contraexemplos com certificados (count-ex-machina, de Suvrit Sra, 19 casos, Apache-2.0, 8 estrelas na cópia que li) que convida terceiros a reexecutar a verificação. Um maintainer solo não vai competir em **achar** contraexemplos. Mas **reverificar de forma independente** certificados públicos, com verificador escrito do zero, lock, dossiê e veredito determinístico, é exatamente "agentes propõem, testes determinísticos decidem", e é barato. É o `refute replicate` da matemática. Limite honesto: a novidade é modesta, e eu não verifiquei se alguém já faz isso de forma sistemática.

**F curta, antes de qualquer fase confirmatória nova.** A lição da v0.5.19 está no próprio relatório: 92 achados bloqueantes em 20 rodadas de lock para uma medição de minutos. Proposta de uma página, com uma única revisão cega:
- O custo da preparação não pode passar de um múltiplo declarado do custo da medição. Se passar, a fase para e você decide.
- Exposição: declarada a partir dos registros commitados, como limite. Sem varredura de Drive, `.cache` ou Zenodo.
- Teto de 5 rodadas de Codex por lock. Sem convergência, não há emenda de orçamento: a medição roda com o limite declarado ou não roda.
- Três stops seus por fase: charter, lock, fechamento. Tudo que estiver pronto junto vai em um comentário.
- Release de engenharia não é fase: sem charter, sem gate, sem rótulo de veredito.

Se essa página não for aprovável em uma rodada, abandone-a. A sequência abaixo não precisa de nenhuma fase confirmatória.

**B depois de A, antes do YouTube.** Um canal grande é um tiro só. Quem chegar precisa instalar em um comando, ver algo bonito em um minuto e encontrar os limites escritos. A animação precisa nascer de uma execução real da demo sintética, com "demonstração sintética, método não validado" na tela. Mostrar o uso de IA abertamente é um ponto forte aqui: a seção "How AI is used here" já existe, e as regras de divulgação de IA do JOSS e do pyOpenSci vão exigir isso de qualquer forma.

## O que tornou projetos parecidos críveis

- **Vetters (Robovetter, LEO-Vetter):** um artigo em revista com completude e confiabilidade medidas em injeções, e autores da área. O Refute não tem isso e não terá em seis semanas.
- **Planet Hunters TESS:** mais de 22 mil voluntários, mas a credibilidade veio da equipe científica que vetou os 500 melhores eventos por setor e publicou 90 candidatos com acompanhamento. Voluntários mais cientistas, nunca voluntários sozinhos.
- **Software científico pequeno:** utilidade, documentação escrita junto com o código, instalação fácil e comunidade cultivada; e um nicho ainda não atendido.
- **JOSS:** exige mais de seis meses de repositório público (para o Refute, depois de 2027-04-07), evidência de uso em pesquisa ("declarações aspiracionais não bastam"), e declaração de uso de IA com confirmação de revisão humana. **pyOpenSci** (rascunho de política de 2025-11-18) pede código "revisado por humanos, que você entende, testou e consegue manter". Ponto desconfortável: um código escrito quase todo por agentes vai ter de responder a isso. Comece já a registrar o que você mesmo revisou.

Em resumo: o que falta ao Refute não é outra fase, é **uma pessoa de fora**. Um astrônomo lendo a nota F1 vale mais do que qualquer gate interno.

## Sequência para quatro a seis semanas

| Semana | O quê | Tamanho | Seus stops |
|---|---|---|---|
| 1 | **0.5.20** (engenharia, não fase): correção do bytecode como o gate da v0.5.15 sugeriu, versão, caixa de status do README atualizada, tag, PyPI, rascunho Zenodo. Em paralelo, você envia a nota F1 a um leitor da área | 1 a 2 sessões | 1 comentário (texto público mais release); você publica |
| 1 a 2 | **Proporcionalidade** em uma página, uma revisão cega | 1 sessão, prazo de 2 dias | 1 comentário |
| 2 a 3 | **Visual**: `report.html` autocontido e animação de 6 cenas a partir da demo; versão em português; release 0.5.21 | 4 a 6 sessões | 2 comentários (primeiro protótipo; texto público mais release) |
| 4 a 5 | **Piloto de matemática**, exploratório, prazo de 7 dias: 3 a 5 certificados públicos reverificados por verificador próprio, lidos como dados, sem executar código de terceiros | 3 a 5 sessões | 3 comentários (charter, relatório, texto público) |
| 6 | **Decisão**: apresentar ao canal; escolher entre v0.7 completa, `refute check` exploratório ou pausa de ciência | 1 conversa | 1 decisão |

Total: cerca de 8 comentários de aprovação em seis semanas, contra mais de 400 comentários no #218 até hoje.

Se o piloto achar divergência em um certificado, vale a regra de direito de resposta: o autor é avisado em privado antes de qualquer texto público.

## O que parar de fazer

- Rodadas no #224 e qualquer inventário de exposição em Drive ou `.cache`.
- Numerar tudo como v0.5.x com gate e rótulo. Engenharia sai como release simples.
- Emendas que aumentam orçamento de Codex no meio da fase. Teto estourado é parada.
- Gates de Fable para trabalho sem veredito científico.
- Novos documentos de processo além da página única.
- Abrir v0.6 ou Refute@Home.
- Medir sucesso por estrelas. A meta de seis semanas é: uma pessoa de fora rodou a demo e uma pessoa da área leu a nota.
- Submeter ao JOSS, pyOpenSci ou RNAAS neste período.

## O menor próximo passo

Um comentário seu em https://github.com/klucilla/refute/issues/218 com três itens:

1. `RELEASE-0520`: authorized as engineering work outside a phase: the bytecode fix tracked in #59, version 0.5.20, the README status box updated, one stop for the public text and the release.
2. #224 stays paused; v0.6 is not opened; no confirmatory phase opens before item 3 is decided.
3. A one-page proportionality draft is authorized, with one blind review (purpose, 1 session, about 250,000 tokens).

E, fora do GitHub, escolher um nome da área para receber a nota F1.

## O que não pude verificar

- Não executei código, testes nem a demo; li registros.
- Li por inteiro os relatórios v0.5.15 e v0.5.19; dos v0.5.6, v0.5.13, v0.5.14, v0.5.16, v0.5.17 e v0.5.18 li os registros do ROADMAP e trechos. Do `two-lanes-proposal.md` li só o estado (lanes em espera, PD3-HOLD).
- Não achei no repositório o protótipo da animação de 2026-11-28.
- As 34 visualizações em 14 dias e o canal de YouTube vieram do enunciado.
- Se as regras atuais permitem um release fora de fase com as lanes em espera: entendo que sim pelo modo de trabalho v0.3, mas a decisão é sua.
- A compatibilidade GPLv3+ com Apache-2.0 no caso de dependência opcional não foi analisada juridicamente.
- Várias páginas web vieram como cópias armazenadas pela ferramenta, com data anterior a hoje; indico cada uma abaixo. O estado atual pode ter mudado.
- Não confirmei se já existe um serviço sistemático de reverificação independente de contraexemplos.
- Custos em sessões e tokens são estimativas minhas, a partir da cadência registrada.

## Fontes

**Repositório** (`2ca997d3`, lido em 2026-12-05): `ROADMAP.md`, `CLAUDE.md`, `README.md`, `docs/STATUS.md` (parte 1), `docs/reports/v0.5.15-report.md`, `docs/reports/v0.5.19-report.md`, trechos dos demais relatórios, `docs/gates/v0.5.15-review.md`, `docs/plans/direction-2026-11-30/` (revisão estratégica e registro), `docs/plans/refute-demo-proposal.md`, `docs/plans/process-diet-3-impl/` (limits e hold), `pyproject.toml`.

**GitHub e PyPI** (2026-12-05): `gh api repos/klucilla/refute` (0 estrelas, 0 forks, 0 observadores, criado em 2026-10-07, 40 issues abertas, #218 com 406 comentários; 5 releases); https://pypi.org/pypi/refute/json (só a 0.5.12, de 2026-11-27).

**Web** (consultadas em 2026-12-05; entre parênteses, a data da cópia quando a ferramenta informou):
- JOSS, submissão: https://joss.readthedocs.io/en/latest/submitting.html (cópia de 2026-12-04)
- pyOpenSci, política de IA (rascunho de 2025-11-18): https://deploy-preview-893--pyos-website.netlify.app/blog/generative-ai-peer-review-policy (data da cópia não informada)
- LEO-Vetter no PyPI: https://pypi.org/project/leo-vetter/ (cópia de 2026-11-26)
- tess-vetter no PyPI: https://pypi.org/project/tess-vetter/ (cópia de 2026-11-10)
- Robovetter do Kepler, Thompson et al.: https://arxiv.org/abs/1710.06758 (cópia de 2026-10-07)
- Planet Hunters TESS II, Eisner et al.: https://arxiv.org/abs/2011.13944 (cópia de 2026-10-07)
- Bangerth e Heister, "What makes computational open source software libraries successful?": https://www.math.colostate.edu/~bangerth/publications/2013-software.pdf (cópia de 2026-09-24)
- "GPT, the Counterexample Machine", S. Sra: https://arxiv.org/abs/2608.29595 (cópia de 2026-10-25)
- count-ex-machina: https://github.com/suvrit/count-ex-machina (cópia de 2026-10-15)
- Science News, conjectura de Erdős e Declaração de Leiden (2026-06-08): https://www.sciencenews.org/article/ai-guardrails-erdos-math-problem
- Sobre o LEO-Vetter ajustar limiares em injeções e curvas embaralhadas, usei a revisão de 2026-11-30 guardada no repositório, que cita https://arxiv.org/abs/2509.10619; não reli o artigo hoje.

Nada foi escrito no repositório nem no GitHub.
