**WEAKENED**

O rascunho propõe mudar um único valor, de 3 GB para 6 GB. Com vigência após aprovação, a mudança preserva as salvaguardas do item 7. Reconstituí o ledger até a tentativa indicada, incluindo as 29 exceções daquele corte. As três cifras conferem: 2.120.099.374 bytes, 7.539,769 s de CPU e 1.199.241.106 bytes de pico em disco.

1. **Linhas 5–6. Aprovação.** A data consta no título. O item 1 exige aprovação do texto commitado antes do trabalho que ele cobre.  
   **Substituição:** “Before any work relies on the higher ceiling, the maintainer approves the committed amendment in #218, citing its commit SHA and the file’s SHA-256. The 3 GB ceiling applies until approval.”

2. **Linhas 17–20. Alteração exata.** A linha `Downloads` contém `3 GB` duas vezes, na coluna do teto e na descrição. [Carta, §9](/C:/Projetos/refute/docs/plans/v0.5.13-charter.md:518)  
   **Substituição:** “In section 9, replace both occurrences of `3 GB` in the `Downloads` row with `6 GB`. All other wording in the row remains in force.”

3. **Linhas 23–25. Estimativas.** As unidades `gh2` a `gh5` declaram 5 MB. O ledger registra nove cobranças históricas de 2 MB da unidade `gh`.  
   **Substituição:** “Under section 8, all committed `inbound_estimate_bytes` values remain in force, including the fixed 5,000,000-byte estimate for the current `gh` units. Historical charges remain as recorded.”

4. **Linhas 33–38 e 42–43. Justificativa.** O relato de Y e o registro rejeitado sustentam os números. Os corpos registrados representam apenas parte do tráfego, e a avaliação de que a estimativa é conservadora vem de Z1. O padrão de 20 GB confere com o item 4.  
   **Substituição:** “Through journal line 2233, 228 fixed `gh` charges accounted for 1,140,000,000 of the 1,988,099,374 bytes charged (57.3%). Block Y reported 4,022,730 bytes of recorded response bodies. Z1 kept the fixed estimate as a conservative allowance and rejected the ingress meter because its process cost was disproportionate.”

5. **Após a linha 51 e nas linhas 54–56. Resultados conhecidos.** O bloco V registra que X8 deixou o critério contábil não atendido e que os valores do oráculo de #227 já haviam sido vistos. A emenda 2, revisão 8, exige o rótulo completo de #226.  
   **Inserir após 51:** “Telemetry was incomplete, and the accounting criterion was unmet because exception X8 was recorded late (block V).”  
   **Substituir 54–56:** “Step 1 (V1): #226 met under amendment 2 (decision identity, post hoc, on exposed records); the charter's byte-identity rule was not met at 1 and 4 threads (NR-A1: STOP); margin from decision thresholds not assessed for versions 1 to 4. Step 2 (#227): the v0.5.12 oracle values were seen during reading (V5). The manifest was unwritten, no probe had run, and the checkpoint was 2026-12-05.”