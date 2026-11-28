# The maintainer's decisions on step 3, blocks AM to AQ (#218), decision items only

Transcribed from the blocks the maintainer posted to the session, each registered verbatim in #218
before any action. Working-rule preambles and stop lists are omitted. Original language
(Brazilian Portuguese), unchanged.

AM1. APROVO o plano do passo 3: docs/validation/v0.5.13/step3/plan-proposed.md, commit 7c1877f9, SHA-256 8e11e884dd17f091c214251a77b7ea6ea3b43d76bf3e3e4f3110d8de2be2da07.

AM2. DETRENDING: detrend_parts com os DetrendParams padrão. O fluxo é dividido pela tendência em TODAS as cadências, e nenhuma é removida. Registre, por estrela e por classe (calma e ativa), quantos pontos o recorte superior do detrend padrão teria removido.

AN1/AN2. Ler, só por SHA-256 igual ao registrado no repositório, os zips do depósito P7 da v0.4 e dois arquivos da v0.5 no Drive, e extrair só a prova por produto (TIC, setor, curva SPOC de 2 minutos e o hash dela). Um arquivo sem registro para comparar, ou com hash diferente, não autoriza nenhum produto.

AN3. Se não houver 20 estrelas calmas e 20 ativas elegíveis entre DEV-H e DEV-T, PARE e me mostre as contagens por classe e as opções, sem mudar o plano.

AO1. Ler os dois arquivos do censo (d1), cada um só se o SHA-256 calculado for igual ao registrado em docs/validation/v0.5.10/cleanup/manifest.json.

AO2. Ler as pastas locais do estágio 1 da v0.4; uma pasta só vale se o seu verdict.json tiver o SHA-256 registrado em stage1.members. Limite declarado: os data manifests do estágio 1 não têm hash próprio registrado.

AO3. A checagem de binárias eclipsantes no DEV-H é o registro de seleção da v0.4 de cada estrela; uma estrela sem esse registro fica fora.

AO4. "Identificadores protegidos": o TIC em qualquer das duas listas do (d1), em todas as linhas; o (TIC, setor) numa janela oculta ou holdout ainda não revelado; o setor acima do último registrado como disponível (107). Falha fechado.

AO5. As estrelas do DEV-H vindas do funil da v0.4 têm o sinal registrado no verdict.json mascarado como no DEV-T (uma duração registrada para cada lado do centro); efeméride incompleta, a estrela é pulada.

AO6. As alternativas que mudam o plano ou o charter ficam fechadas por enquanto.

AO7. As ferramentas e o manifesto S seguem em paralelo, com conversa própria do Codex.

AP1. Envio isolado da prova de ordem do manifesto S autorizado; a execução sintética só roda com aprovação própria.

AP2. DEV-H: opção (c). Fica a regra da terceira derivação (prova de liberação por TIC e setor). Não autorizo um inventário das janelas ocultas nem ler holdouts da v0.4; nenhum dado de ano oculto ou holdout é lido.

AP3. Ler as quatro tabelas-fonte do censo no Drive, cada uma só com SHA-256 igual ao registrado, só para resolver as linhas do censo sem TIC.

AP4. Redija, sem aplicar, a emenda 6: o limite de triagem do DEV-T passa de 40 para 120 estrelas, na mesma ordem congelada, parando quando as duas classes tiverem 20 estrelas. Nenhuma outra regra muda. Ela declara os resultados já conhecidos.

AP5. Os achados do manifesto de triagem ficam para depois da decisão sobre a emenda 6.

AQ2. As 9 linhas do Kepler sem TIC: autorizada uma leitura medida, na MAST, só das 9 posições do catálogo KIC.

AQ3. A revisão cega da emenda 6 é feita pelo assessor externo, com autorização em separado. A emenda 6 não é aplicada antes da decisão sobre ela.
