VEREDITO: o site é tecnicamente sólido, mas está parado em 26/11: hoje afirma algo falso sobre o estado do projeto, não passa no teste dos 30 segundos para um leigo e não mostra a demo.

## Achados

**P0 — A página de status ao vivo está errada.**
- `https://refute.science/status/` diz "State on 24 November 2026" e termina em "No phase is open now", na entrada v0.5.12.
- O `ROADMAP.md` (seção "Current phase") registra a v0.5.21 aberta desde 2026-12-06T11:35:07Z.
- Faltam nove fases (v0.5.13 a v0.5.21). Entre elas estão os portões `REFUTED` das v0.5.13, 15, 16, 18 e 19 e a pausa do #224.
- O `as_of: 2026-11-24` de `content/status/status.yaml` é anterior ao fechamento da v0.5.12 (26/11), que a própria página descreve.
- Importa porque o site é o "Homepage" do PyPI e do GitHub, e a marca do projeto é publicar falhas. Justamente as mais recentes não estão lá.

**P1 — Causa estrutural: o site só conhece três releases.**
- `releases/registry.json` lista v0.1.0, v0.2.0 e v0.4.0. No GitHub existem v0.5.0 (20/11), v0.5.12 (27/11) e v0.5.20 (06/12).
- Por isso treze fases dizem "results appear on this site once its release is registered here", e nenhum relatório é linkado.
- Cada fase exige texto manual, aprovação, merge e deploy. Esse ritmo não acompanha um projeto que fecha uma fase por dia.

**P1 — A home não passa no teste dos 30 segundos.**
- A primeira tela é o lema mais "attacks scientific claims… Software agents propose" (`src/i18n/en.ts`, `home.lead`).
- A home ao vivo não contém nenhuma ocorrência de "validated": o aviso `not_validated` não aparece.
- O botão "See what we found" leva a uma página intitulada "What we found", que é a calibração v0.2 com resultado `FAIL`. Um leigo lê "found" como descoberta.
- A vitrine é o Refute v0.2.0, de outubro. Não há demo, `pip install`, PyPI, DOI nem o resultado v0.5.6 parte B, que o README destaca.
- "Software agents propose" (site) e "AI agents propose" (descrição do GitHub) dizem mais que o README ("An agent may propose") e que a demo ("no AI agent runs", README linha ~246).

**P1 — Não há metadados de compartilhamento nem de busca.**
- O HTML da home tem zero `og:`, zero `twitter:`, nenhum JSON-LD, nenhum `theme-color` e nenhum ícone PNG.
- `/robots.txt` e `/sitemap-index.xml` respondem 404.
- O link colado em rede social ou chat aparece sem título, descrição ou imagem.

**P1 — O README principal contradiz o ROADMAP.**
- `README.md` linhas 20–22 dizem "No phase is open… The last phase, v0.5.19". O commit `2c5b0051` acrescentou a seção da demo sem atualizar esse bloco.
- `docs/STATUS.md` linha 3 diz "Status on 2026-11-26… no phase is open", e o último parágrafo do mesmo arquivo diz que a v0.5.21 é a fase atual.
- O README não tem nenhum link para refute.science.

**P1 — A demo visual só existe para quem instala.**
- O caminho do README pede terminal, uv, um ZIP e cerca de 100 pacotes.
- O PyPI 0.5.20 não tem as quatro páginas (README linhas 268–270).
- O site, que não exige instalação, não as mostra.

**P2 — Itens menores.**
- A revisão manual de acessibilidade está dispensada desde 20/10 e nunca foi feita (`docs/accessibility-review.md`). Os testes automáticos existem (axe, teclado, contraste, reflow em 320 px, movimento reduzido).
- Hospedagem: a VPS compartilhada é temporária e o checklist proíbe "large announcement" antes da migração. O HSTS de um ano está pendente desde 03/12.
- "Get involved" só fala dos dossiês v0.2.0. Os resultados da v0.3 continuam fora do site, embora o prazo de resposta dos autores tenha acabado em 20/11.
- PyPI: o bloco "Status, honestly" está no JSON da descrição, mas não apareceu na página renderizada que li. Pode ser efeito do leitor; conferir a olho. Falta também o classificador de macOS, embora o README dê instruções para Mac.
- GitHub: não há modelos de issue (perfil de comunidade em 85%), e o tópico `citizen-science` é prematuro.
- Página pt-BR da demo: a cena 6 mostra as classes em inglês (STOPPT-V0521, item 1).
- Zenodo está coerente: o registro 24882631 bate com `.zenodo.json`, e o 24697706 traz o rótulo de limites.

## Melhorias desenhadas

**1. Correção imediata do status (1 bloco de agente, mais aprovação e deploy).**
- Em `content/status/status.yaml`: `as_of` atualizado e entradas `v0_5_13` a `v0_5_21`, com as frases já aprovadas em `docs/STATUS.md`.
- Em `en.ts` e `pt-br.ts`: tirar "No phase is open" da v0.5.12 e marcar a v0.5.21 como "in progress".
- Nova aprovação em `approval.json`.

**2. Fim da transcrição fase a fase (1–2 blocos).**
- A página de status passa a ter três partes: linhas resumidas (v0.1 a v0.4, linha v0.5, linha v0.5.x), uma frase aprovada de "fase atual" e um link para `docs/STATUS.md` em commit fixo.
- Novo teste `status:fresh` junto de `verify:remote`: lê "Current phase" do ROADMAP no `main` e bloqueia o `check:launch` se o site estiver atrás.
- Registrar v0.5.0, v0.5.12 e v0.5.20 com `npm run fetch`, o que libera os links dos relatórios.

**3. Nova home (2 blocos, mais aprovação do texto).**
- Título (EN): "Refute tries to break a scientific claim before anyone believes it."
- Primeiro parágrafo (EN): "It is open-source software. A claim, such as 'this star has a planet', is written down and locked; then fixed, repeatable tests try to explain it away. What is left standing is a candidate, never a discovery. Today it works on signals from NASA's TESS telescope. None of its methods is validated yet: its first two tests of itself failed, and we publish that."
- Título (pt-BR): "O Refute tenta derrubar uma afirmação científica antes que alguém acredite nela."
- Primeiro parágrafo (pt-BR): "É um software de código aberto. Uma afirmação, como 'esta estrela tem um planeta', é escrita e trancada; depois, testes fixos e repetíveis tentam explicá-la de outro jeito. O que fica de pé é um candidato, nunca uma descoberta. Hoje ele trabalha com sinais do telescópio TESS, da NASA. Nenhum método seu está validado: os dois primeiros testes que fez de si mesmo falharam, e isso está publicado."
- Seções, nesta ordem:
  1. Herói com dois botões: "Watch the demo (synthetic stars)" e "Where the project stands".
  2. Tabela "É / Não é", vinda do README.
  3. A demo.
  4. "Falhamos primeiro" (tabela v0.2).
  5. Um resultado com limites (v0.5.6 parte B, depois de registrada).
  6. Como experimentar (`pip install refute`).
  7. Status.
- Renomear "What we found" para "Results" e o botão para "See the results, failures included".
- Trocar "Software agents propose" pela frase do README.

**4. Páginas `/demo/` e `/pt-br/demo/` (2 blocos).**
- Só depois de fechar a v0.5.21 e de uma release 0.5.21. O charter, §12, exclui o site e a release da fase, e todo texto público é parada.
- Os quatro HTML e o `run.json` entram byte a byte da release em `releases/v0.5.21/`, com manifesto SHA-256 verificado no build.
- A página do site traz a moldura e os rótulos: sintético, `exploratory`, `not_validated`, "fast plan, não a bateria v0.5".
- A animação vai em `<iframe>` de mesma origem, com `title` e `loading="lazy"`. Abaixo, links "abrir em tela cheia", "relatório completo" e `run.json`.
- A home ganha só um cartão com link, porque já usa 76% do orçamento de peso.
- Testes: axe e teclado dentro do iframe, movimento reduzido (`pages.py` linhas 486 e 495 já tratam), orçamento de peso e política de scripts inline do servidor.

**5. Metadados (meio bloco).**
- Em `Base.astro`: `og:title`, `og:description`, `og:url`, `og:image` (PNG 1200×630 gerado do banner), `og:locale`, `twitter:card`, JSON-LD `SoftwareSourceCode` e `theme-color`.
- `public/robots.txt` e `@astrojs/sitemap`, que é mudança de dependência e segue a regra dos 14 dias.
- Teste de build que falha se alguma página não tiver `og:image`.

**6. README (1 hora; mudança `guarded`).**
- Corrigir o bloco de status, alinhar a linha 3 de `docs/STATUS.md` e acrescentar o link para refute.science.

## Próximos passos

1. **Semana 1:** correção do status (item 1) e do README (item 6), junto do fechamento da v0.5.21. Metadados (item 5). Conferir o PyPI a olho.
2. **Semana 2:** registrar as releases v0.5.x e criar o teste `status:fresh` (item 2). Texto da nova home aprovado nos dois idiomas (item 3).
3. **Semana 3:** release 0.5.21 e páginas `/demo/` (item 4). "Get involved" ganha "Experimente em 1 minuto".
4. **Semana 4:** revisão manual de acessibilidade com uma pessoa (pode ser a mesma do critério 4), em celular real e com leitor de tela. Decisão de hospedagem e HSTS. Só então qualquer divulgação.

## O que não verifiquei

- Cabeçalhos HTTP ao vivo (CSP, HSTS, cache, compressão): o proxy bloqueou `curl`.
- Aparência real, contraste e celular em navegador. Li o código e os documentos de teste; não rodei os testes (não há `node_modules`).
- As quatro páginas da demo geradas: não há `.venv`, e `uv sync` baixaria pacotes. Li só `src/refute/demo/pages.py`; o peso de cada página é desconhecido.
- Números de `/results/v0.4/` um a um, e as páginas pt-BR além da home.
- Se o `main` do site tem commits depois de `446e965` (o clone é raso). O texto ao vivo corresponde a 26/11.
- Os registros Zenodo 23898648, 23874043 e 24595367.
- A renderização do bloco de status no PyPI.

## Fontes

Repositórios:
- `/home/claude/refute` em `71b0a1a2`: `ROADMAP.md`, `README.md`, `docs/STATUS.md`, `docs/plans/v0.5.21-charter.md` (§8, §12), `src/refute/demo/pages.py`, `pyproject.toml`, `CITATION.cff`, `.zenodo.json`.
- `/home/claude/refute-site` em `446e965`: `content/status/status.yaml`, `content/status/approval.json`, `releases/registry.json`, `src/layouts/Base.astro`, `src/views/Home.astro`, `src/i18n/en.ts`, `docs/launch-checklist.md`, `docs/accessibility-review.md`, `docs/measurements.md`, `CLAUDE.md`, `README.md`.
- #218, comentários 7456706960, 7458339152, 7462122416 e 7462633014; API REST `repos/klucilla/refute` e `/releases`.

URLs, todas lidas em 2026-12-08:
- https://refute.science/
- https://refute.science/status/
- https://refute.science/results/
- https://refute.science/get-involved/
- https://refute.science/pt-br/
- https://refute.science/robots.txt (404)
- https://refute.science/sitemap-index.xml (404)
- https://pypi.org/project/refute/
- https://pypi.org/pypi/refute/json
- https://zenodo.org/api/records/24882631
- https://zenodo.org/api/records/24697706
