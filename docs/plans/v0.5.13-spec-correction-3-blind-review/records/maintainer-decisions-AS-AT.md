# The maintainer's decisions on the Part S failure, blocks AS and AT (#218), decision items only

Transcribed by the adviser from the blocks the maintainer posted, each registered verbatim in #218
before any action. Working-rule preambles and stop lists are omitted. Original language
(Brazilian Portuguese), unchanged.

AS1. O resultado da parte S fica como está: part_s_passes false (as 4 células U passam; as 6 células B6 falham, com 0 not_assessed). Nada se ajusta, nada roda de novo. O #224 fica NÃO cumprido nesta medição, qualquer que seja o painel real.

AS4. Diagnóstico da falha da parte S, só leitura e sem rodar nada novo, rotulado como "exploratory, post hoc". É só hipótese para a correção futura.

AS5. DECISÃO DO MANTENEDOR: corrigir primeiro, depois seguir. O painel real NÃO roda com o F1 atual. O próximo passo é o caminho de correção do charter (especificação corrigida com os resultados conhecidos, revisão cega autorizada antes da adoção, testes antes do código, diff exato revisado pelo Codex para minha aprovação, e nova medição em sementes e injeções novas).

AT1. ADOTO a revisão 3 da emenda 6 (SHA-256 b4d9ddc65e804d38d8d5b00d92438c5cc3043191c04337ad8dc00c91fcaa577e). A triagem só lê curvas depois que a correção do F1 for adotada.

AT2. A CORREÇÃO DO F1 (caminho do charter). Redija a correção datada da especificação, sem aplicar:
   - a causa provável, do diagnóstico do AS4 (o peso de uma cadência da base domina s2 e o termo vermelho), rotulada como hipótese;
   - a mudança proposta no estimador de ruído, com a justificativa e as fontes (por exemplo, um piso de erro ou um teto de peso relativo); escolha a forma mais simples que se apoie na literatura, e diga as alternativas que descartou e por quê;
   - TODOS os resultados conhecidos: a parte S por célula, o diagnóstico, o registro exploratório da v0.5.12, e a emenda 6 rev3;
   - a nova medição: as MESMAS 10 células, os MESMOS limites (19 de 3.000 e 281 de 300) e a mesma regra de decisão, em sementes novas e disjuntas das já usadas; nenhum limiar muda;
   - os testes que virão antes do código, descritos (sem escrevê-los ainda).

AT3. Emenda 7, proposta: o teto de CPU da fase passa de 8 para 12 CPU-h (decisão pendente).
