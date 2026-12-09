VERDICT: APPROVABLE

O charter tem **150 linhas** e resolve o bloqueio do FB. A issue #1 recebe apenas o aviso neutro. O mantenedor envia o resultado por e-mail, e o prazo de resposta começa na data do envio. A execução mantém um job com dois contêineres, em repositório privado durante o embargo.

## Achados

1. **SHOULD · `charter`** · Esclarecer que a entrega exige um endereço e dispensa resposta **ao resultado**. Isso resolve a ambiguidade de “It needs no reply”. [Charter, linhas 92–94](</C:/Projetos/refute/docs/plans/v0.5.22-charter.md:92>)

2. **SHOULD · `lock detail`** · A especificação ainda manda commitar os arquivos do pacote após o embargo. Manter apenas seu SHA-256 no Git e, antes da mudança de visibilidade, verificar as cópias no PC e no Drive, confirmar que o artefato privado saiu do Actions e revisar os logs retidos. O GitHub torna públicos o histórico e os logs do Actions. [Lock-spec, linhas 304–329](</C:/Projetos/refute/docs/plans/v0.5.22-lock-spec.md:304>) · [GitHub Docs](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility#changing-from-private-to-public)

3. **SHOULD · `lock detail`** · A varredura das linhas já emitidas detecta vazamento depois da escrita. Validar as linhas antes de emiti-las e testar a rejeição de uma linha de dados no log real da execução sintética. [Lock-spec, linhas 234–254](</C:/Projetos/refute/docs/plans/v0.5.22-lock-spec.md:234>)

4. **SHOULD · `lock detail`** · O timeout de 330 minutos diverge das 6 horas do gatilho de rerun. Alinhar os dois e tratar os 675 minutos como estimativa para duas tentativas e uma checagem sintética. [Charter, linha 119](</C:/Projetos/refute/docs/plans/v0.5.22-charter.md:119>) · [Lock-spec, linhas 273–276](</C:/Projetos/refute/docs/plans/v0.5.22-lock-spec.md:273>)

5. **NOTE · `records`** · Registrar que o rascunho do FB **previa** entrega pública. O README hoje diz que ela ocorreu. No commit de abertura, alinhar também o `ROADMAP.md` à escolha (vi). [README, linha 76](</C:/Projetos/refute/docs/plans/v0.5.22-charter-review/README.md:76>) · [ROADMAP.md, linha 99](</C:/Projetos/refute/ROADMAP.md:99>)

## Status dos achados finais do FB

1. **Fechado.** Aviso neutro e entrega privada, com início do prazo registrado.
2. **Fechado.** Os critérios 1 e 4 registram a causa e dizem o que pode prosseguir.
3. **Fechado em desenho.** Cobertura de integridade e precedência alinhadas.
4. **Fechado em desenho.** Comparador e empacotador prosseguem após falha de instalação.
5. **Fechado.** As duas correções pedidas constam do README e da errata.

