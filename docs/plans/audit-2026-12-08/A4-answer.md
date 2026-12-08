VEREDITO: a direção escolhida (replicar o TYC 7188-1606-1) está certa e é a melhor chance de ganhar o primeiro leitor externo, mas o plano tem dois furos concretos: o lugar onde o código de terceiros rodaria não existe mais, e a promessa pública sobre "ligação gravitacional" depende de um script ainda não publicado.

## Achados

**P0-1. A VM do plano foi desativada.** A consulta de 06/12 prevê "VM limpa" (`docs/plans/consult-2026-12-06/answer-translation-en.md`, seção 2). A issue #135 ("Decommission the Refute VM") fechou em 2026-11-28. O `src/refute/packs/ml/sandbox.py` (cabeçalho) recusa código de terceiros, e o `docker_backend.py` só roda na VM. Sem decidir isso, a fase para no primeiro stop.

**P0-2. Promessa pública fora do registro e dependente do autor.** Na issue #1 do autor (07/12), o mantenedor prometeu um teste de "se o teste publicado consegue decidir a ligação" e resultado "antes do fim de dezembro". A DIRECTION-2026-12-06 (#218, comentário 7458339152, item 3) diz só "nunca se as estrelas são ligadas". O último comentário do #218 é de 06/12 18:36Z, então a ampliação não está registrada.
- O README do autor lista 0,17 km/s, as massas e os casos 1,3 e 0,6 km/s como vindos de "uma execução cujo script está faltando".
- Em 08/12 não há pasta `check1/` no repositório dele.

**P1-3. Armadilha da identidade de bytes.** O autor relata 55 arquivos idênticos no laptop dele. Em outra CPU, numpy e scipy podem diferir nos últimos dígitos. O próprio Refute já viu isso (achado F-1 da v0.5.11, #218, comentário 7149778857, item 3). Travar "bytes iguais" pode gerar um `NOT_REPRODUCED` falso contra um amador.

**P1-4. Circularidade.** `dr4-multiples check` e `reproduce` são autoverificações do autor. Se o Refute só rodar esses comandos, `REPRODUCED` significará apenas "o script dele diz OK".

**P1-5. Estatística do teste de acaso ambígua.** O post diz "nenhum sistema similar em 16 repetições" (`reddit-post-pt.txt`). O README diz "5 estranhos passaram em 16 execuções, cerca de 0,3 por busca". Podem ser grandezas diferentes; não verifiquei. O `selection/PREREG.md` está em russo, com resumo em inglês. Não dá para fixar tolerância de sementes sem fixar qual estatística.

**P1-6. O motor de artigos não serve como está.** `packs/ml` foi feito para artigos de ML. As issues #159, #160 e #161 seguem abertas, e 4 de 5 artigos da v0.3 deram `INCONCLUSIVE` por limites do próprio Refute.

**P1-7. Ainda zero leitores externos.** 0 estrelas, 0 forks, 0 watchers (API, 08/12). O critério 4 da v0.5.21 está pendente. A nota F1 espera "um leitor da área" (`ROADMAP.md:426`). O Pavel é hoje a única pessoa de fora engajada.

**P2-8. Gaia DR4 × TESS segue fraco.** Os autores do arXiv:2612.03385 já usaram TESS e viram quedas repetidas em 155 dos 362 candidatos. O censo de metadados é barato e deve decidir.

**P2-9. #224 "pausado" sem data.** A estratégia de 05/12 já sugeria um registro curto de "mudança de pergunta".

## Melhorias desenhadas

**(a) Fase "Replicate: TYC 7188-1606-1"** — carta de até 150 linhas, 5 blocos, 5 rodadas Codex, 3 stops.

Alegações a travar, sobre o commit do autor fixado por SHA e o DOI do Zenodo:

1. **C1, números.** Um comparador do Refute, escrito do zero, relê os 54 números a partir dos arquivos publicados. Tolerância: a precisão impressa no preprint.
2. **C2, reexecução.** `reproduce` em ambiente limpo. Arquivos não-figura comparados numericamente (inteiros, textos e contagens exatos; floats com tolerância relativa fixada antes, por exemplo 1e-9). Identidade de bytes só como informação. Figuras ficam fora.
3. **C3, seleção.** 244 sistemas e 501 membros a partir do cache offline. `--fresh` fica fora (consulta o arquivo vivo do Gaia).
4. **C4, robustez.** K sementes novas, lista commitada antes, estatística copiada do PREREG dele, tolerância fixada antes.
5. **C5, decidibilidade** — só se `check1/` existir na data do lock. Se não existir, registra-se "não avaliado: artefato ausente", sem veredito.

Como tratar a ligação sem decidir (C5):
- **Grade determinística, sem probabilidade.** A fração de luz de D nunca foi medida, então qualquer "com que frequência inverte" depende de um prior inventado.
- **Saídas:** os casos 0,6 e 1,3 km/s reproduzidos; o valor crítico da fração de luz de D em que a diferença de velocidade iguala a de escape; o ranking dos insumos por diferença finita.
- **Frase permitida:** "a comparação publicada muda ou não de sinal dentro das faixas publicadas". **Proibido:** "ligado", "não ligado", probabilidade de ligação.
- **Limite estrutural a declarar:** a velocidade de escape com separação projetada é limite superior, e a velocidade no plano do céu é limite inferior. O teste pode no máximo excluir, nunca demonstrar. O erro de distância (0,33 pc) é cerca de dez vezes a separação (0,03 pc), pelo README dele.
- **Pré-registro honesto:** o autor já diz que 0,89 fica entre 0,6 e 1,3. O resultado esperado é conhecido e deve constar no lock.
- Conferi à mão: √(2·GM☉·2,9/6450 ua) dá 0,89 km/s, e GM₁M₂/s dá cerca de 4,6e35 J (ele publica 5e35).

Onde rodar o código de terceiros — recomendo um runner hospedado do GitHub:
- Repositório público separado e descartável, `workflow_dispatch`, `permissions: {}`, nenhum segredo.
- Instalação com rede; execução em `docker run --network none`.
- Artefatos: só hashes, o JSON de comparação e logs. Nenhuma linha do Gaia (CC BY-NC 3.0 IGO).
- É VM efêmera, gratuita, fora do PC do mantenedor e fora do CI do Refute.
- Alternativa: reconstruir a VM Hyper-V. Exige passos de Administrador do mantenedor; pelo histórico do WP6, dias.
- Nos dois casos vale o stop de "primeira execução de código de terceiros".

Riscos:
- Autor mudar o repositório (fixar SHA e DOI).
- Feriados.
- Parecer ataque a um amador (resultado vai a ele primeiro; direito de resposta).
- Imagem do runner não fixada (registrar a versão; a tolerância numérica cobre).

**Tamanho:** carta 1 bloco; ensaio com fixture sintética e comparador 1; execução 1; relatório e dossiê 1; folga 1.

**(b) Depois.**
1. Segunda replicação por convite: um modelo de issue "replique minha alegação", para trabalhos amadores assistidos por IA com comando `reproduce`. É o nicho em que o Refute tem público e motor.
2. Decisão Gaia × TESS pelo censo (limiar da consulta: cerca de 30 com SPOC 2 min).
3. Reserva: o piloto de matemática de 05/12.

Não reabrir #224 nem abrir v0.6.

**(c) Publicação e comunidade.**
- **Fim de dezembro:** dossiê selado e rascunho no Zenodo (sem dados Gaia). Resposta na issue #1 e no tópico do Reddit, depois de o autor ver.
- **Janeiro:** post na categoria "Showcase" do fórum OpenAstronomy (existe, 9 tópicos; atividade não verificada).
- **RNAAS:** só como nota conjunta com o autor, e depois de um leitor da área. Até 1.500 palavras, uma figura ou tabela, sem revisão por pares, sem taxa, com declaração de uso de IA.
- **JOSS:** não antes de 2027-04-07 (seis meses públicos) e exige evidência de uso em pesquisa. Esta replicação, citada pelo autor, seria a primeira.
- **ReScience C:** gratuito e do tipo certo ("reproduction"), mas não diz se aceita original não revisado.

**(d) Parar de fazer.**
- Rodadas no #224.
- Forçar o `packs/ml` nesta fase.
- Prometer datas em público antes da carta.
- Qualquer frase sobre ligação.
- `--fresh` no arquivo do Gaia.
- Emendas de orçamento.
- Medir sucesso por estrelas.
- Submeter a periódico em dezembro.

## Próximos passos

1. **Hoje:** uma linha no #218 registrando a ampliação combinada na issue #1 (C5 condicional ao `check1/`) e a escolha do local de execução.
2. **Até 13/12:** fechar a v0.5.21. Convidar o Pavel ou um leitor do tópico para o critério 4.
3. **13 a 15/12:** carta, registro de licenças em `sources/`, leitura do PREREG (qual estatística) e ensaio do comparador.
4. **15 a 20/12:** lock (C1 a C4; C5 se o script existir), stop de primeira execução, execução única.
5. **20 a 27/12:** relatório. Resultado ao autor antes de qualquer texto público. Censo de metadados como item exploratório.
6. **Início de janeiro:** dossiê no Zenodo (o mantenedor publica), resposta pública, post no OpenAstronomy, decisão do passo (b) e registro curto encerrando o #224 como "mudança de pergunta".

## O que não verifiquei

- Não rodei código nenhum; o `.venv` não existe aqui.
- A issue #1 foi lida por resumo da ferramenta, não literalmente. Não li o preprint do Zenodo, o `PREREG.md` nem o `docs/USAGE.md` do autor.
- A página principal do repositório dele (estrelas, commits) ficou bloqueada por limite da ferramenta de leitura. Usei o README bruto e a listagem da API.
- Tamanho do cache bruto e se cabe num runner hospedado.
- Termos do GitHub Actions para esse uso.
- Se o RNAAS aceita autor sem afiliação e replicação de preprint.
- Atividade recente do fórum OpenAstronomy.
- Lançamento do DR4: as páginas da ESA vieram em cópia antiga ou com texto no futuro. Confirmei 02/12 só por títulos de notícias (CNES, Observatoire de Paris) e pelo arXiv:2612.03385.

## Fontes

**Repositório `71b0a1a2` (lido em 2026-12-08):**
- `docs/plans/strategy-2026-12-05/`
- `docs/plans/consult-2026-12-06/` (resposta, registro, `reddit-post-pt.txt`, `sources/licenses.md`)
- `docs/plans/v0.5.21-charter.md`
- `docs/reports/v0.5.6-report.md` (Parte B: `SURVIVED`, p = 4,7e-05, sob o rótulo de limites)
- `src/refute/packs/ml/sandbox.py` e `docker_backend.py`
- `docs/validation/v0.5.13/triage-2026-11-27/README.md`
- `ROADMAP.md:426`
- `docs/cli.md`

**GitHub API (2026-12-08):**
- #218, 415 comentários: 7458339152, 7442130282, 7448410810, 7456706960, 7462633014, 7149778857
- Issues #135, #159, #160, #161, #224
- `repos/klucilla/refute`

**Web (lido em 2026-12-08, salvo indicação):**
- https://github.com/ipaulsmith/tyc7188-gaia-dr4-search/issues/1
- https://raw.githubusercontent.com/ipaulsmith/tyc7188-gaia-dr4-search/main/README.md
- https://api.github.com/repos/ipaulsmith/tyc7188-gaia-dr4-search/contents/
- https://arxiv.org/abs/2612.03385 (cópia de 2026-12-04)
- https://www.cosmos.esa.int/web/gaia/release (cópia de 2026-10-26)
- https://www.cosmos.esa.int/web/gaia/data-release-4
- https://cnes.fr/en/node/2995 e https://observatoiredeparis.psl.eu/gaia-dr4-66-months-of.html (só títulos de busca)
- https://journals.aas.org/research-notes/
- https://journals.aas.org/article-charges-and-copyright
- https://journals.aas.org/author-llm-guidelines (cópia de 2026-12-07)
- https://joss.readthedocs.io/en/latest/submitting.html (cópia de 2026-12-07)
- https://rescience.github.io/faq/ (cópia de 2026-12-07)
- https://community.openastronomy.org/

Nada foi escrito nos repositórios nem no GitHub.
