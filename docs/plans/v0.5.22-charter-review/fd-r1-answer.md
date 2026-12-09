VERDICT: NOT APPROVABLE

O charter tem **150 linhas**. O embargo de 14 dias e a execução em repositório público com runner padrão estão definidos. O GitHub confirma que o runner padrão é gratuito em repositórios públicos. [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)

## Achados

1. **BLOCKING · `charter`** · O stop (b2) pede que **uma execução sintética** rejeite uma linha proibida, termine com sucesso e produza um pacote para decriptação. A escolha (vii) exige que a linha proibida faça o job falhar. **Ajuste mínimo:** prever casos negativos separados e um caso válido que termine com sucesso e cujo pacote o mantenedor decripte. [Charter, stop (b2)](</C:/Projetos/refute/docs/plans/v0.5.22-charter.md:99>) · [Escolha (vii)](</C:/Projetos/refute/docs/plans/v0.5.22-charter.md:134>)

2. **BLOCKING · `charter`** · O critério 2 agora cobre saída parcial ou sem proveniência, mas o gate ainda exige um pacote. Se uma tentativa terminar sem pacote e o rerun falhar ou for inelegível, falta um caminho para revisar os `INCONCLUSIVE`. **Ajuste mínimo:** permitir que o gate use o registro selado da falha, verificado pelo hash, quando não houver pacote. [Charter, critério 2](</C:/Projetos/refute/docs/plans/v0.5.22-charter.md:69>) · [Gate](</C:/Projetos/refute/docs/plans/v0.5.22-charter.md:116>)

3. **SHOULD · `charter`** · A frase “Only the install step has network” ainda conflita com o upload pelo host. **Ajuste mínimo:** autorizar expressamente os downloads verificados e o upload cifrado pelo host, mantendo os dois contêineres offline. [Charter, execução](</C:/Projetos/refute/docs/plans/v0.5.22-charter.md:46>)

4. **SHOULD · `lock detail`** · O log público do lock-spec inclui número da tentativa e ID da execução, além dos campos permitidos pelo embargo. **Ajuste mínimo:** guardar esses dois campos apenas no log selado. [Lock-spec, log público](</C:/Projetos/refute/docs/plans/v0.5.22-lock-spec.md:318>)

5. **SHOULD · `lock detail`** · Os comandos GnuPG usam o diretório padrão, cuja exclusão do arquivamento automático não está demonstrada. **Ajuste mínimo:** usar `--homedir` em um diretório local com exclusão verificada. [Lock-spec, chave](</C:/Projetos/refute/docs/plans/v0.5.22-lock-spec.md:336>) · [Manual do GnuPG](https://www.gnupg.org/documentation/manuals/gnupg/GPG-Configuration-Options.html)

## Status dos achados finais do FC

1. **Fechado no charter.** Falta alinhar os campos do log público no lock-spec.
2. **Parcial.** A saída parcial ou sem proveniência está coberta. Falta o caminho do gate sem pacote.
3. **Parcial.** A criação pelo agente e as aprovações separadas estão explícitas. Resta a redação sobre rede.
4. **Aberto no lock-spec.** Esquema de campos derivados e teste da linha Gaia sem ID.
5. **Aberto no lock-spec.** Cobertura de C3 quando falta arquivo após `exit 0`.
6. **Para a abertura.** O roadmap já diz que o repositório será público. Falta registrar o pacote cifrado.

