# Codex review, one round: amendment 6 to the v0.5.13 charter (#218, AP4)

This is a fresh conversation. You are a read-only reviewer: do not edit any file, and do not run anything that writes or uses the network. Do not open `K:\Meu Drive\Pessoal\Segurança` or any Drive path.

## Read
- **The draft:** `C:\Projetos\refute\docs\plans\v0.5.13-charter-amendment-6-devt-screening-cap.md`.
- **The charter:** `docs\plans\v0.5.13-charter.md`:
  - step 3, "Injection into real TESS light curves";
  - section 8, reviews;
  - section 9, caps and stops.
- **Amendment 1's status block:** `docs\plans\v0.5.13-charter-amendment-1.md`, lines 1 to 20.
- **The approved step 3 plan:** `docs\validation\v0.5.13\step3\plan-proposed.md`, sections 3 and 8.
- **The records the draft cites:**
  - `docs\validation\v0.5.13\step3\pools-r3.json` (its `counts`, `screened_mask_covers_every_phase`, `order`);
  - `step3\census-rows.json`;
  - `caps-ledger.json`.

## The maintainer's request (AP4), as given
> Redija, sem aplicar, a emenda 6 ao charter da v0.5.13: o limite de triagem do DEV-T passa de 40 para 120 estrelas, percorridas na MESMA ordem congelada (SHA-256 de v0513-f1-real-20261126/<TIC>), parando quando as duas classes tiverem 20 estrelas. Nenhuma outra regra muda: nem os limiares de atividade (A < 1,5 e A >= 3), nem a regra de decisão, nem as contagens alvo. Ela declara os resultados já conhecidos: as contagens do DEV-H e do DEV-T, e que nenhuma curva foi lida nem nenhuma classe de atividade foi medida. Inclua o custo estimado de download e de CPU. Diga se o charter exige revisão cega para esta emenda.

## Questions
1. Does the draft change exactly that, and nothing else?
2. Is its statement of the known results complete and accurate, with no result the choice could depend on left out?
3. Are the cost estimates sound?
4. Does the charter require a blind review for it? Answer from the charter's text.
5. Does anything block proposing it for approval?

## Answer
One verdict (`SURVIVED`, `WEAKENED` or `REFUTED`), then numbered findings with file and line, the evidence, and the exact fix. Say for each whether it blocks. Short.
