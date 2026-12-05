FIX_REQUIRED

### Rascunho

Referências ao [proportionality-rule-draft.md](/C:/Projetos/refute/.cache/v0520dt/codex-co2/docs/plans/proportionality-rule-draft.md).

1. **Bloqueante | §1, linhas 15–25.** Os pisos podem ultrapassar `k × M`. A faixa de `k` não impede inflar `M`, e a regra só manda parar depois de atingir o teto. **Substituir por:**

   > Before confirmatory preparation, the approved charter commits the measurement scope, an evidence-based projection M in CPU-h and downloaded GB, and the maintainer’s justification for k. Estimate only the registered measurement. For each resource, the preparation cap is k × M. Zero permits no use of that resource. Log every preparatory scientific execution, including failures and abandoned attempts, with its reserved maximum and actual usage. Start only work that can be kept within both remaining caps. Reaching either positive cap or losing the ability to verify it triggers §6. M, k and these caps cannot increase for the phase. Existing resource and review budgets still apply.

2. **Bloqueante | §2, linhas 29–36.** O commit pai já pode conter o resultado do sorteio. Tratar toda menção como exposição invalida alvos só por terem sido selecionados. Padrões definidos depois do sorteio também podem omitir exposições. **Substituir por:**

   > Before selection, commit the eligible record types, identifier aliases and deterministic search rules. The pre-registration records the lock-parent SHA, search output and source citations for documented exposures, including every logged exploratory read. A mere mention does not establish exposure. Known exposure or influence still disqualifies under item 4. If a newly recorded exposure invalidates selection, stop and apply the existing order and approval rules. Each result states “exposure declared from committed records only” as a provenance limitation.

3. **Bloqueante | §3, linhas 40–44.** Um pedido pode revisar o lock sob outro nome, e a exceção da revisão final pode virar uma sexta rodada. Falta registro verificável. **Substituir por:**

   > Count every Codex request to design, assess or recheck the same intended lock from the first request, including incomplete rounds and replacement drafts. Commit each ordinal, prompt, reviewed SHA and outcome. Exempt standing reviews only when they perform no lock-design or lock-readiness work. The earlier binding cap applies. Without APPROVABLE when that cap is exhausted, stop under §6. No further lock round or budget amendment can resume that attempt. Required reviews still apply.

4. **Bloqueante | §4, linhas 48–54.** A lista deixa de fora aprovações obrigatórias. A redação também permite ler o fechamento conjunto como autorização antes do gate. **Substituir por:**

   > Plan up to three routine stops: charter, lock and closure. Omit the lock stop for a phase without a lock. Combine only decisions ready together, with separate explicit approvals. A lock and its next step may share a comment only under Process diet 2, item 2. Close only after the required gate. Keep all additional mandatory checkpoints, approvals and triggered stops. The committed report lists each actual stop, its trigger, the decision and its approval reference.

5. **Bloqueante | §6, linhas 67–72.** A ausência de um achado sobre salvaguardas não comprova conformidade. O ROADMAP reserva o rótulo de limites a metas científicas que falharam. **Substituir por:**

   > (a) The maintainer may authorize the existing lock candidate only if committed evidence establishes every mandatory prerequisite and no blocking finding remains. Record residual limitations in the pre-registration. Apply the ROADMAP’s limits-label rule.
   >
   > (b) Otherwise record the measurement as “not run.” The maintainer records the closure decision under the existing gate and advance rules. A stop supplies no scientific verdict or basis for advancement.

6. **Bloqueante | §5, linhas 58–63, e §7, linhas 76–90.** A exceção precisa constar também em `CLAUDE.md`, “Phases”, item 2. O limite antigo aparece em dois lugares. Para releases, o controle vale também para publicação, cujo SHA pode diferir do da tag. **Substituir §5 por:**

   > A release that leaves rules, thresholds, locks, calibrations, frozen batteries, verdicts and scientific records intact is engineering work outside a phase, including while Two lanes is on hold. Apply Working mode, one Codex round, exact-SHA full CI, and the public-text, tag and publication approvals and checks in `docs/data-publication.md`.

   **Substituir §7 por:**

   > In CLAUDE.md, update Phases item 2 and align Two lanes and Working mode with §5. Update both lock-round limits in Exploratory and confirmatory work and Process diet. Amend Process diet 2 items 1, 2 and 4 for §§1, 4 and 2, and add §6 subject to item 7. In ROADMAP.md, add the engineering-release exception under How phases work. Retain the gate, advance and failed-target limits-label rules.

### Pacote cego

7. **Bloqueante | `prompt.md`, linhas 5–24 e 35, e `build_manifest.py`, linha 21.** Os arquivos exportados não contêm as regras de publicação nem o registro de suspensão das lanes. O prompt também pede verificação de hashes sem definir como fazê-la sob a proibição de executar código. **Substituir `prompt.md`, linhas 5–24, por:**

   > The adviser pins the reviewed commit SHA, runs `build_manifest.py check --ref <sha>` and verifies every exported payload against that commit’s manifest. Confirm the draft fits on one printed page. Deliver only the verified payloads and manifest to one fresh read-only `claude-fable-5-2` session, with network and write access disabled, no repository history or prior review context, and a total cap of 400,000 tokens.
   >
   > Review only the supplied files. The adviser has verified the manifest. Read no external material, run no code and fetch no data. Answer in English. The maintainer decides adoption.

   **Acrescentar ao fim da linha 35:**

   > Standing rule, `ROADMAP.md:105`: “the lanes are on hold and not in force”.

   **Substituir `build_manifest.py`, linha 21, e regenerar o manifesto:**

   ```python
   FILES = ("docs/plans/proportionality-rule-draft.md", "CLAUDE.md", EXCERPT, "docs/data-publication.md")
   ```

`check` passou no checkout e no SHA solicitado. O recorte corresponde a `ROADMAP.md:6–75`. O ZIP conferido em memória continha os cinco arquivos previstos, sem consulta estratégica, parecer Codex, raciocínio do autor ou indicação de veredito. O prompt já exige os três vereditos e o texto exato das mudanças. O rascunho atual tem 944 palavras em 90 linhas, sem paginação verificável. Nenhum arquivo foi alterado.

