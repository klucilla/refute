## Block AV, the maintainer's decisions, recorded before any action

Quoted in full, as received:

> BLOCO AV. Decisões do mantenedor sobre a revisão 2 da correção 3 (#218, comentário 7248726329).
>
> REGRAS DE TRABALHO (valem para todo o bloco):
> - Codex só por .cache/v04/tools/codex_affinity.ps1 (processadores 8 a 31, sandbox read-only): 1 rodada sobre o diff da revisão 3 da correção (AV3); cada rodada seguinte retoma a mesma conversa (-Thread <id>).
> - Pesquisa livre na internet, para artigos e soluções; todo fato externo leva URL e data de leitura.
> - Nenhuma rerun, nenhum lock, nenhuma mudança de veredito, de registro aprovado ou de bytes ancorados. Nenhum hash digitado de memória (P4).
> - Toda execução passa pelo medidor, pelo launch_v7. Commits direto no main, um push por lote, linhas novas em LF.
> - Nenhuma mudança em src/. Nenhuma curva real é lida.
> - Uso da máquina: em horário comercial, no máximo 10 workers e 2 downloads; fora dele, 20 e 6; prioridade BelowNormal; lotes de até 30 minutos, retomáveis; processadores 0 a 7 livres.
> - Primeiro registre este bloco na #218, citado na íntegra, antes de qualquer ação.
>
> AV1. AUTORIZO a checagem exploratória da regra 2, antes da revisão cega:
>    - os 13.200 casos sintéticos nos quatro tipos de célula propostos, com sementes a partir de 227.000.000, disjuntas de todas as faixas registradas e da reservada ao S2;
>    - a regra 1 e a regra 2 implementadas FORA do src/, num módulo da própria unidade, a partir do texto da revisão 2; o src/ não muda;
>    - registre no journal, antes de rodar, a pergunta, as células, as sementes e a quantidade; commite a unidade e os testes dela antes;
>    - grave por caso sigma_r (atual e da regra 2), s2 e baseline_points_capped;
>    - rotule como "exploratory, post hoc"; ela não substitui nem refaz nenhum resultado, e não decide nada;
>    - nenhum parâmetro (K, o teto ou qualquer limiar) muda por causa do resultado. Se a regra 2 não trouxer alguma célula para dentro dos limites, PARE e me mostre, sem propor ajuste.
>
> AV2. DECISÕES PARA A ADOÇÃO, já tomadas:
>    - A′: a escolha A1 (declarar como limite) vale também para as outras seis famílias.
>    - B: o registro do #227 não se edita, porque vale para o código da v0.5.12. Toda asserção do F1 do manifesto do #227 cujo valor a correção mude é derivada de novo, pela especificação corrigida, com o mesmo gerador independente (sem ler src/ nem o oráculo), como parte dos testes que vêm antes do código; o código corrigido precisa passar nelas. As que a correção não muda continuam como estão e precisam passar também. Uma falha nelas PARA o trabalho antes da nova medição.
>
> AV3. Escreva a revisão 3 da correção 3 (a revisão 2 não se edita) que muda SÓ isto:
>    - acrescenta à lista de resultados conhecidos o resultado da checagem do AV1, por célula;
>    - registra as decisões A′ e B do AV2.
>    Uma rodada de Codex que confere que o diff entre a revisão 2 e a revisão 3 contém só isso. Commite a revisão 3 sozinha e PARE com o SHA-256: a revisão cega será feita pelo assessor sobre ela.
>
> PARE e me mostre:
> - o resultado da checagem do AV1, por célula (rejeições nulas, controles vermelhos, not_assessed e a mediana de sigma_r atual e da regra 2), e o CPU gasto;
> - a revisão 3, o SHA-256, o diff e o resultado do Codex (ou a parada do AV1);
> - o consumo atual e o link do último run de CI, com o estado dele naquele momento.

