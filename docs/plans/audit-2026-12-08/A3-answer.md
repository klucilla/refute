VEREDITO: as salvaguardas científicas estão íntegras, mas o processo custa muito mais do que protege: em 16 dias produziu 415 comentários de decisão e 15 fases fechadas, com 1 gate SURVIVED e nenhuma medição confirmatória do #224.

## Achados

**P0. O padrão atual de paradas inviabiliza a próxima fase confirmatória (`replicate`); não abrir sem mudar o molde do charter.**
- Evidência: a v0.5.19 gastou 27 rodadas de Codex (20 só no lock), cerca de 1.156.000 tokens de Fable e cerca de 15 comentários de aprovação em 37 h, e terminou com "a frozen package and no measurement" (`ROADMAP.md` 185-213; `docs/reports/v0.5.19-report.md` 69).
- O orçamento de Codex foi emendado de 20 para 30 e o prazo de 7 dias estendido para 2027-02-21 (#218, comentário 7388615839, item 6).
- A v0.5.13 teve 163 comentários, cerca de 819 mil caracteres, 357 commits (2 em `src/`), 10 emendas ao charter, e fechou com gate REFUTED.
- Por que importa: três rodadas do #224 sem medir nada. O mesmo molde aplicado à claim de um terceiro (TYC 7188-1606-1), com direito de resposta, repete o resultado.

**P1. As aprovações não distinguem o mantenedor do agente.**
- Evidência: os 415 comentários do #218 e os 2.009 commits têm o mesmo autor, `klucilla`. A issue #228, item 3, já diz que o gate "cannot tell... the maintainer's decision from the agent's text"; está aberta desde 2026-11-26, com 0 comentários.
- A verificação de aprovação usa "author klucilla, unedited, exact first line" (comentário 7388615839, item 4), que não discrimina os dois.
- Por que importa: toda parada obrigatória repousa em um registro que o próprio agente pode escrever. Falta essa proteção.

**P1. As paradas funcionam como retransmissão, não como revisão humana.**
- Evidência: em 2026-11-27, decisões de cerca de 5.500 caracteres chegaram 4 a 7 minutos depois de relatórios de parada de 5.000 a 7.000 caracteres (por exemplo 7219034361 às 13:04 e 7219180143 às 13:11; 7223561536 às 16:41 e 7223634913 às 16:45).
- Os blocos vão de A a DY, cerca de 125 em 10 dias, redigidos pelo "adviser" e colados pelo mantenedor.
- O "adviser" roda gates, revisões cegas e consultas, mas não aparece em `CLAUDE.md` (0 menções); o Working mode, item 5, diz que o "segundo agente" é o Codex.
- Por que importa: o custo é a latência do mantenedor ("não quero ficar aprovando", `docs/plans/process-diet-4-draft/`). O controle real é de outro modelo, cujo papel não está escrito.

**P1. O gate perdeu consequência.**
- Evidência: das 14 fases fechadas depois da emenda de 2026-11-21 (v0.5.6 a v0.5.19), 9 fecharam "with declared limits", 8 delas com gate REFUTED; 4 WEAKENED; 1 SURVIVED (`ROADMAP.md` 665-691).
- O item 6 diz "a REFUTED gate closes nothing" (`ROADMAP.md` 66), mas o caso (c) fecha em seguida.
- Os rótulos de limites acumulam: a v0.5.19 carrega quatro, literais (`ROADMAP.md` 229-236).

**P1. Regras contraditórias ou não seguidas.**
- Codex "up to three for a lock" e orçamento "default 20" estão no mesmo parágrafo de `CLAUDE.md` (Process diet); a prática foi 20 rodadas de lock.
- "WEAKENED with every issue tracked as a GitHub issue" (`ROADMAP.md` 16) virou comentários no #59 ("v0.3 follow-ups", 82 comentários, 118 mil caracteres), que não são rastreáveis um a um.
- "The phase issue" é o #218, cujo título é a pausa da linha v0.5, usado por 16 fases.
- O time box de 7 dias não limita nada: a mediana de duração das fases é cerca de 12 h.
- A release 0.5.20 foi feita "engineering, outside a phase", com commits em `src/` (`0d54657c`, `d1336595`) e as raias em espera; o texto só permite isso depois da ativação.
- Na v0.5.21, fase de apresentação, já houve 4 comentários do mantenedor no primeiro dia (OPEN, STOPA, STOPPT, PUBTEXT), incluindo uma aprovação pela regra de rerun para renderizar de novo páginas HTML de dados sintéticos (7458443650, item 2). A consulta de 12-05 previa cerca de 8 em seis semanas.

**P1. As "dietas" engordaram o texto, e a terceira deixou peso morto.**
- `CLAUDE.md` tinha 270 linhas em 2026-11-20 e tem 498 hoje (5.793 palavras).
- A seção "Two lanes" tem 40 linhas e 1.177 palavras, e não está em vigor (PD3-HOLD, 7311276904).
- `scripts/lane.py` (1.192 linhas) e `tests/test_lane.py` (1.346 linhas) apenas reportam, depois de 5 rodadas de correção e 13 limites registrados (`docs/plans/process-diet-3-impl/limits.md`).
- Duas reformas foram rejeitadas depois de revisão cega (diet 4 e proporcionalidade), e a reorganização do `CLAUDE.md` recebeu `CHANGE_OF_MEANING`.

**P2. Custo de registro.**
- De 830 commits desde 2026-11-20, 12 tocam `src/`.
- `docs/validation` tem 4.766 arquivos (376 MB) e `docs/plans` 977; `src/` tem 130.
- Cada gate gera 4 arquivos (prompt, registro, revisão em português, tradução).
- Charters de 147 a 150 linhas encostam no teto de 150.

**O que o trabalho produziu no período:** bateria v5 em software (não calibrada), a nota do F1 com registro no Zenodo, `refute demo`, a release 0.5.20 e o showcase da v0.5.6.

## Melhorias desenhadas

1. **Molde de charter "3 paradas"** (sem mudança de regra; 1 bloco de agente). Arquivo novo: `docs/plans/charter-template.md`.
   - Paradas: abertura; lock (se houver); fechamento, junto com o texto público e o relatório.
   - Reruns nomeados já no charter, como o item 1 da dieta 2 permite (re-renderização, reexecução após correção que não muda regra).
   - Sem parada de `src/` em fase sem lock.
   - 5 rodadas de Codex por lock, sem emenda de orçamento. Critério de morte: sem `APPROVABLE` na 5ª rodada, registrar "not run" e fechar.
   - Prazo em dias reais (2 a 3), sem extensão para esperas longas.
   - Checagem: um teste que conta as paradas e os tetos declarados no charter.

2. **Separar as identidades** (2 h do mantenedor, 1 bloco do agente).
   - O agente passa a comentar por um GitHub App ou conta de serviço; as aprovações ficam só com `klucilla`, pelo navegador.
   - `verify_comment.py` rejeita autor diferente e comentário editado.
   - Fecha a #228, item 3.
   - Como ferramenta e cláusula de charter, não muda regra; escrito em `CLAUDE.md`, exige revisão cega.

3. **Backlog rastreável** (1 bloco). Um issue por achado "important" de gate, com rótulo `gate-finding`; o #59 vira índice. Um issue por fase, e o #218 é encerrado como registro. Isso é cumprir a regra existente.

4. **Consolidação única das regras** (exige revisão cega; 2 blocos, 1 revisão, 1 rodada de correção; se não for aprovável, abandonar).
   - Manter intactos: pré-registro e ordem por push, locks e hash, veredictos determinísticos e seu vocabulário, cobertura zero = `INCONCLUSIVE`, nunca submeter automaticamente, direito de resposta, privacidade, máquina, exclusão, dependências com cooldown, aprovação de rerun em trabalho confirmatório, dados ocultos.
   - Fundir: dietas 1, 2 e 3 em uma seção só, com uma única regra de rodadas de Codex.
   - Remover do `CLAUDE.md`: "Two lanes", que vai para `docs/plans` como registro; `lane.py` fica só como relatório.
   - Escrever: o papel do adviser; release de engenharia fora de fase; rerun não se aplica a dados sintéticos de demonstração.
   - Método: tabela frase a frase (mantém, funde, remove), para evitar outro `CHANGE_OF_MEANING`.

5. **Gate com consequência** (exige revisão cega; pode entrar no item 4). Um gate REFUTED em fase sem lock bloqueia a release ou o texto público até a correção. O rótulo de limites passa a ser um identificador em `docs/LIMITS.md`, em vez de cadeias literais.

6. **Gates em inglês direto** (P2; mexe no protocolo de gate, então exige revisão cega). Elimina os arquivos de tradução.

## Próximos passos (2 a 4 semanas)

1. Fechar a v0.5.21 com uma única parada final (critério 4 e relatório juntos).
2. Antes do `replicate`: itens 1 e 2 acima (molde de charter e identidades separadas).
3. Abrir o `replicate` com esse molde e medir: número de comentários do mantenedor (meta de 3 ou menos) e rodadas de Codex (meta de 5 ou menos por lock).
4. Item 3 (backlog) em paralelo, como manutenção.
5. Só depois de uma fase rodar no molde: a consolidação (item 4), com uma revisão cega e orçamento fechado.
6. Não reabrir as raias nem criar uma "dieta 5" antes disso.

## O que não verifiquei

- Quem digitou fisicamente cada comentário (a API não mostra). A separação por tokens curtos desde 11-28 é inferência minha.
- As contagens por fase vêm de um classificador por regex e de janelas entre comentários; são aproximadas, cerca de ±10%.
- Rodadas de Codex das fases anteriores à v0.5.15 e os custos em tokens: usei o que os relatórios declaram, sem recontar.
- Não rodei testes nem `refute demo`; não existe `.venv` neste clone.
- Não li por inteiro as 21 pastas de revisão cega nem o `docs/STATUS.md`.
- Não usei fatos externos da web.
- Fora do escopo, em uma linha: a numeração 0.5.20 é uma release sem fase no ROADMAP, o que confunde o leitor.

## Fontes (lidas em 2026-12-08)

- `/home/claude/refute` em `71b0a1a2`:
  - `CLAUDE.md`
  - `ROADMAP.md` (linhas 6-142, 144-236, 646-691)
  - `docs/reports/v0.5.15-report.md` a `v0.5.19-report.md`
  - `docs/plans/proportionality-rule-draft.md`, `proportionality-review/RECORD.md`, `proportionality-codex/README.md`
  - `docs/plans/process-diet-4-draft/`
  - `docs/plans/process-diet-3-impl/limits.md` e `hold-comment-7311276904.md`
  - `docs/plans/claude-md-reorg/decision-2026-11-26.md`
  - `docs/plans/strategy-2026-12-05/` e `consult-2026-12-06/`
  - charters v0.5.10 a v0.5.21
  - `scripts/lane.py`, `scripts/commit_checked.py`, `.github/workflows/ci.yml`
  - `git log`
- GitHub, API REST, somente leitura:
  - https://github.com/klucilla/refute/issues/218 (415 comentários; ids citados acima)
  - https://github.com/klucilla/refute/issues/59
  - https://github.com/klucilla/refute/issues/228
  - lista de issues abertas e execuções de CI do `main` (última: `71b0a1a2`, sucesso, 2026-12-07)
- Memória do usuário: nenhuma informação da memória foi usada como fato neste relatório.
