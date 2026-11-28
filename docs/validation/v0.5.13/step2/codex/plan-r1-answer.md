**WEAKENED**

1. **§§1, 3 e 4 · Ordem e decisão.** O CI coleta `tests/` no push de código. A sequência proposta também permite rodar os testes afetados antes da aprovação. O charter §8 exige o SHA exato, o ID do run, `event=push`, `record-only` e horário anterior à abertura do journal da sonda. A regra de aprovação pelo JUnit está correta. **Substituir por:**

   > Keep the #227 probe outside automatic test discovery. Before approval, run only static checks and collection that executes no case. Push code and tests separately. Push the manifest in one non-merge fast-forward `CI: order-proof` commit binding the source SHA, commands, input and configuration hashes, case IDs, test IDs, strict xfails and approval trigger. After explicit #218 approval, verify the exact push SHA, CI run ID, `event=push`, `record-only` and `created_at` earlier than the probe journal start. Block on any mismatch. Pass only if all frozen IDs occur exactly once and pass in final JUnit, with zero errors, skips or xfails. Preserve failed attempts and original manifests. Require the exact-diff stop before a `src/` correction and separate approval of any rerun’s reason and procedure.

2. **§2.1–3 e §2.5 · Cobertura.** O construtor separa `recipe` de `branches`, `entry` e `patches`. Só `id` e `recipe` não reconstituem os ramos. C08 ainda tem FA1/FA2 e cobertura geométrica. Profundidades injetadas iguais não garantem médias iguais por paridade num trapézio amostrado. A janela de C01 para o ajuste está correta. **Substituir por:**

   > For each #223 case, map branch, entry point, fault injection and asserted field to its test ID or explicit exclusion reason. Preserve legacy state and reason checks. Distinguish exact geometry, model intervals and realization-dependent outputs. Include FA1/FA2 and computable coverage even for C08. Count valid C01 fit cadences by candidate-epoch parity in the inclusive ±2T window. Classify C01’s selected secondary and C08’s selected extrema as realization-dependent. Check sampled parity means before classifying equal-depth statistics.

3. **§2.2 · Fase, profundidade e seleção.** A tolerância circular de um passo está correta. Pela regra específica de MES da spec §5, a referência muda com a fase. No secundário, ela inclui a primária. Em C04, o perfil sem ruído dá cerca de `0.000205` na melhor célula secundária, ante `0.0005` injetado. Uma faixa marginal de profundidades pode aceitar o valor de outra célula. **Substituir por:**

   > Enumerate the specified grid, including wraparound, cell eligibility, 2T/3T exclusions and the smallest-index tie rule. At each cell, compute δ from the complete sampled profile using `d(t,φ)>T` for the reference and `d(t,φ)≤T/2` for the event. Allow one circular grid step from the injected phase and bind δ and MES to the returned cell. Verify the phase allowance against competing cells under the frozen noise bounds.

4. **§2.2 e §2.4 · Ruído e tolerâncias.** O SE de δ está correto **para uma célula fixa** com ruído branco e pesos iguais. Já em C03 a secundária eleva a variância esperada da baseline de `10⁻⁸` para cerca de `4,5×10⁻⁷`, antes do termo vermelho. A razão de valores médios não é `E[MES]`. C02 também precisa do estimador F1 corrigido, com baseline comum cancelada no numerador. **Substituir por:**

   > Before generating expectations, freeze five-Gaussian-SE tail coverage for fixed-cell depth contrasts, exact counts, and simultaneous bounds over the eligible cells. For MES, derive joint bounds from the cadence Gaussian model for δ, the primary-baseline variance and the clipped bin-variance excess, including injected signal, actual bin occupancies and shared samples. Propagate through the ratio and report the family error bound. For C02 use correction 2’s parity contrast and effective epoch counts. Preserve the six legacy model checks and identify their inherited tolerances explicitly. Stop if the new bounds cannot support the fixed acceptance criteria.

5. **§5 · Independência.** A exposição declarada é honesta, mas filtrar o JSON depois de carregá-lo não isola o processo gerador. A própria linha 4 da revisão histórica revela um valor de C03. **Substituir por:**

   > The author saw the listed legacy oracle values, and gate row 4 also discloses a C03 value. Derive the manifest from a hashed recipe-only input prepared separately from the oracle data. Have a fresh reviewer check the field map and tolerance derivation using only the recipes, fixtures and specification. Record the exposure and carry forward the existing targets and exit criterion.

6. **§7 · Calendário.** O registro local confirma #226 e o checkpoint de **5 de dezembro às 23:59:59 UTC**. A primeira passagem é plausível. A correção depende dos stops e do saldo medido. **Substituir por:**

   > Target 1 December for the reviewed evidence push and 2 December for the first probe, conditional on approval and receipt verification. Reserve 3–5 December for a possible correction, subject to the applicable reviews, approvals and measured headroom. Report a missed checkpoint in #218 the same day and leave #227 unmet until it passes.

