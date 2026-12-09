VERDICT: APPROVABLE

1. **NOTE · `charter`** · O charter tem **150 linhas**. A entrega exige um endereço fornecido pelo autor e dispensa resposta ao resultado. O único rerun previsto usa o timeout de **330 minutos** do lock-spec. Os **675 minutos** são uma estimativa para duas tentativas e a checagem sintética. [Charter, critério 5](</C:/Projetos/refute/docs/plans/v0.5.22-charter.md:92>) · [Charter, rerun](</C:/Projetos/refute/docs/plans/v0.5.22-charter.md:119>) · [Lock-spec, timeout](</C:/Projetos/refute/docs/plans/v0.5.22-lock-spec.md:277>)

2. **NOTE · `lock detail`** · A validação agora ocorre antes de escrever a linha. O teste sintético exige que o job falhe e que a linha plantada esteja ausente do log real. A verificação posterior bloqueia a mudança de visibilidade se encontrar uma violação. [Lock-spec, checagem de logs](</C:/Projetos/refute/docs/plans/v0.5.22-lock-spec.md:234>)

3. **SHOULD · `lock detail`** · Na checagem de visibilidade, explicitar que **todos** os artefatos com resultados, inclusive os de tentativas anteriores, devem ter expirado ou sido removidos. Na publicação, limitar o commit aos arquivos de evidência aprovados para o relatório, mantendo o pacote selado no PC e no Drive. [Lock-spec, publicação](</C:/Projetos/refute/docs/plans/v0.5.22-lock-spec.md:330>)

4. **NOTE · `records`** · O README agora registra que a entrega pública era prevista no rascunho do FB e que nada foi enviado. O alinhamento do roadmap à escolha (vi) fica para o commit de abertura. [README da revisão](</C:/Projetos/refute/docs/plans/v0.5.22-charter-review/README.md:76>)

