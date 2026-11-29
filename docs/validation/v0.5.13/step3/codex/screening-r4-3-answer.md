**WEAKENED**

1. **Contagem de downloads parciais · Bloqueia.** A estrela agora fica `unusable` e a caminhada prossegue. A contagem ainda falha. Reproduzi com `HTTPResponse` em memória: uma resposta em chunks truncada registrou **3 de 7 bytes**, e um timeout no meio do corpo registrou **0 de 4**. O medidor usa esse total. **Correção.** Leia com `read1()` em blocos, preserve o acumulado em qualquer erro e confira o comprimento quando declarado. Validei essa abordagem nos dois casos e no truncamento com `Content-Length`. [s3_screen.py](C:/Projetos/refute/docs/validation/v0.5.13/tools/s3_screen.py:687), [medidor](C:/Projetos/refute/docs/validation/v0.5.13/tools/launch_v1.py:455)

2. **Evidência pré-leitura · Resolvido.** A evidência exige `revealed is True` e o SHA-256 do próprio produto. Confirmei a recusa para hash ausente ou divergente e a correspondência nos 128 produtos escolhidos. Nenhuma correção adicional. [s3_screen.py](C:/Projetos/refute/docs/validation/v0.5.13/tools/s3_screen.py:366)

3. **Censo AO1 · Resolvido.** O executor valida os hashes do manifesto, interpreta os mesmos bytes e recusa a parte antes de `.started` em caso de falha. Confirmei a rejeição de hash divergente com dados sintéticos. Nenhuma correção adicional. [s3_screen.py](C:/Projetos/refute/docs/validation/v0.5.13/tools/s3_screen.py:702), [recusa antes do marcador](C:/Projetos/refute/docs/validation/v0.5.13/tools/s3_screen.py:739)

4. **Máscaras e manifesto · Dados conferem.** `mask_key()` inclui `duration_days`. O SHA-256 informado confere, assim como **8 DEV-H, 120 DEV-T, cinco máscaras integrais, zero pulados**, os nove pares KOI/KIC e as 80 adições nas posições 41 a 120. **O manifesto ainda não está pronto para o mantenedor.** Regenere-o após corrigir o item 1, pois ele fixa o hash do executor. [s3_screen.py](C:/Projetos/refute/docs/validation/v0.5.13/tools/s3_screen.py:309), [manifesto](C:/Projetos/refute/docs/validation/v0.5.13/manifests/s3-screening-manifest.json:10)

Revisão somente leitura, com casos sintéticos em memória, sem rede, Drive, curvas de luz, push ou execução da triagem.

