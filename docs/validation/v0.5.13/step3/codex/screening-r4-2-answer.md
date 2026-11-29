**WEAKENED**

1. **Download truncado · Bloqueia.** HTTPError e timeout foram tratados, mas reproduzi `http.client.IncompleteRead` escapando de `fetch()`. A parte aborta e a posição fica sem classificação. **Correção:** trate `http.client.HTTPException`, registre `unusable` com o produto e prossiga. Contabilize os bytes parciais em `transfer.json` e teste a continuação da caminhada. [s3_screen.py](C:/Projetos/refute/docs/validation/v0.5.13/tools/s3_screen.py:671)

2. **Evidência pré-leitura · Bloqueia.** Reproduzi a aprovação de um produto com evidência `revealed: true` cujo SHA-256 era ausente ou divergente. **Correção:** exija ao menos uma evidência com `revealed is True` e `e["sha256"] == prod["sha256"]`. Os **128 produtos escolhidos** já satisfazem essa condição. [s3_screen.py](C:/Projetos/refute/docs/validation/v0.5.13/tools/s3_screen.py:343)

3. **Censo AO1 · Bloqueia.** A checagem valida os arquivos contra o registro de limpeza lido em runtime, sem conferir os hashes fixados no manifesto. Uma falha ao carregar esse registro também pode abortar depois de gravar `.started`. **Correção:** vincule os dois catálogos aos hashes de `man["census"]`, valide e interprete os mesmos bytes e trate erros de carga antes do marcador da parte. [s3_screen.py](C:/Projetos/refute/docs/validation/v0.5.13/tools/s3_screen.py:693), [s3_pools.py](C:/Projetos/refute/docs/validation/v0.5.13/tools/s3_pools.py:208)

4. **KOI/KIC e máscaras · Resolvidos para este manifesto.** Os nove pares e as conversões conferem. A chave de máscara agora distingue TOIs e compara a geometria sem arredondamento. **Ajuste não bloqueante:** inclua `duration_days` na chave para comparar também esse campo emitido. [s3_screen.py](C:/Projetos/refute/docs/validation/v0.5.13/tools/s3_screen.py:308)

5. **Manifesto regenerado · Sem divergência nos dados.** O SHA-256 informado confere. São **8 DEV-H e 120 DEV-T**, zero pulados, cinco máscaras integrais e exatamente 80 adições, nas posições DEV-T 41 a 120. **Correção:** regenere o manifesto após corrigir o executor, pois ele fixa o hash do código. Os itens 1 a 3 bloqueiam a versão pronta para o mantenedor. [manifesto](C:/Projetos/refute/docs/validation/v0.5.13/manifests/s3-screening-manifest.json:10)

Revisão local com casos sintéticos em memória, sem rede, Drive ou curvas de luz. O JUnit informado não foi reexecutado.

