# Codex review, one round: v0.5.13 charter amendment 7, the CPU ceiling 8 to 12 CPU-h (#218, AT3)

This is a fresh conversation. You are a read-only reviewer:
- do not edit any file;
- do not run anything that writes or uses the network;
- do not open `K:\Meu Drive\Pessoal\Segurança` or any Drive path.

## Read
- **The amendment:** `docs\plans\v0.5.13-charter-amendment-7-cpu-cap.md`.
- **The charter:** `docs\plans\v0.5.13-charter.md`, section 9 (lines 511 to 535).
- **The precedent:** `docs\plans\v0.5.13-charter-amendment-5b-download-ceiling.md`, and `docs\validation\v0.5.13\tools\launch_v5.py`.
- **The ledger:** `docs\validation\v0.5.13\caps-ledger.json`, field `charged`.
- **The rule it cites:** CLAUDE.md, "Process diet 2", item 4.

## The maintainer's decision AT3, as given (Portuguese)
> AT3. Redija a emenda 7, curta, sem aplicar: o teto de CPU da fase passa de 8 para 12 CPU-h, sem mudar nenhuma outra regra, teto, parada ou reserva; motivo: a estimativa do caminho de correção (4.800 a 5.800 CPU-s contra cerca de 5.950 livres) não deixa margem para uma segunda falha; declare os resultados conhecidos, inclusive a parte S. 1 rodada de Codex. Commite sozinha e PARE com o SHA-256.

## Questions
1. Does it change ONLY the CPU ceiling? Does it leave every other rule, cap, stop and reserve as it is?
2. Are the reason and the known results complete and correct (consumption, Part S, amendment 6 rev3, specification correction 3's state)?
3. Is the note on the meter (a new launcher version at adoption) right, and is anything missing for adoption?

## Answer
- One verdict: `SURVIVED`, `WEAKENED` or `REFUTED`.
- Then numbered findings, each with file and line, the exact fix, and whether it blocks.
- Short.
