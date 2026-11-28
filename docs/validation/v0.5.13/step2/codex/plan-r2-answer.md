**WEAKENED**

1. **§2.3 · Referência de MES.** As duas citações reproduzem exatamente as definições das linhas 182–183 e 203–204. As linhas 165–168 também se aplicam, pois filtram primeiro as cadências inválidas. A tem apoio textual mais forte. B é plausível se “baseline points” for lido como uma descrição local. O primeiro parágrafo ainda deixa implícito qual máscara usar. **Substituir por:**

   > Apply the valid-point filter first. The event uses all valid points with `d(t,φ) ≤ T/2`. For the reference, A applies both `d(t,0) > T` and `d(t,φ) > T`, excluding the primary window. B applies only `d(t,φ) > T`, allowing the primary window into the secondary reference. The defined baseline and “Every box depth” favor A. The maintainer chooses and records the reading before the manifest.

2. **§2.3 e `c04_readings.py` · Valores.** O recálculo confirma as 143 células, os mínimos de elegibilidade, a seleção circular de `pri` e `sec` e o desempate por menor índice. O limite de alocação da grade passa para ambos os casos. Os números de stdout estão corretos **com σ fixo**. O estimador da spec, aplicado ao perfil sem ruído, ainda mede a secundária na baseline. **Substituir a descrição do cálculo por:**

   > The diagnostic uses noise-free flux and the generating white-noise scale `σ = 10⁻⁴`, with `σ_r = 0`. Under A/B, C04 selects cell 71 with δ = `0.00049048`/`0.00020499` and fixed-scale MES = `50.26`/`21.01`. C03 selects cell 61 with δ = `0.00358095`/`0.00329547` and fixed-scale MES = `366.94`/`337.69`. Applying the spec’s baseline and bin estimators to the noise-free flux yields MES ≈ `19.49`/`8.15` for C04 and `17.57`/`16.17` for C03, at the same cells. These are diagnostic values.

3. **§2.3, linhas 134–137, e §4 · Classificação.** As linhas 134–137 permitem trocar A/B depois da sonda como correção de valor. Isso contradiz AC2 e a regra de §4. A classificação também precisa prever falhas cuja causa permaneça indeterminada. **Substituir essas linhas e integrar a regra em §4:**

   > Freeze the approved reading before the manifest. After a failure, preserve the attempt and original manifest. Obtain one Codex round and #218 approval for each classification before corrective work. Correct an expected value only when the cited recipe or specification demonstrates the derivation error without the probe result. Preserve the reading, tolerances, fields and classes, and count each correction in the report. If the cause remains unresolved, keep #227 stopped. Require exact-diff review and approval before a source correction, stop 4 for any specification correction, and a new order proof plus separate approval of the exact procedure before any re-probe.

4. **§§6–7 · Calendário e stops.** Fora de AC1 e AC2, o diff atualiza o histórico, as rodadas e as condições do calendário. As datas continuam plausíveis como metas condicionais. A linha de 29–30/11 omite a autorização prévia da revisão cega exigida pelo charter §8. **Substituir a coluna `Stop` dessa linha por:**

   > Before the fresh blind review, record authorization of its purpose, round count and cost. Stop if a bound cannot support the criterion. Keep the evidence-push checkpoint and probe approval separate, and report any missed checkpoint in #218 that day.

