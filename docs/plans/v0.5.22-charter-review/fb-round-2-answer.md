VERDICT: APPROVABLE

O charter tem **150 linhas**. Os dois bloqueios da rodada 1 foram resolvidos. Os critérios agora registram os desfechos de falha e delimitam o que pode prosseguir. A regra de aumento de recursos preserva os tetos de Codex e de blocos, e o prazo segue o `ROADMAP.md`.

## Achados

1. **SHOULD · `charter`** · [Critérios 2 e 4](</C:/Projetos/refute/docs/plans/v0.5.22-charter.md:85>). Se faltar a saída do comparador e `check1/` já estiver ausente no lock, C5 pode receber dois registros. **Ajuste mínimo:** explicitar que `not assessed: artifact missing` prevalece nesse caso.

2. **SHOULD · `lock detail`** · [Tabela de disposição](</C:/Projetos/refute/docs/plans/v0.5.22-lock-spec.md:115>). Um defeito demonstrado pode gerar `NOT_REPRODUCIBLE` com zero comparações, mas a cobertura hoje só conta comparações e saídas esperadas ausentes. **Ajuste mínimo:** registrar a verificação de integridade que demonstrou o defeito como evidência de cobertura e manter `INCONCLUSIVE` quando nenhuma unidade tiver sido avaliada. [Regra de cobertura](</C:/Projetos/refute/CLAUDE.md:248>)

3. **SHOULD · `lock detail`** · [Em­bargo no workflow](</C:/Projetos/refute/docs/plans/v0.5.22-lock-spec.md:200>). A instalação pode falhar publicamente, embora a tabela também admita falha de instalação atribuível ao artefato. **Ajuste mínimo:** manter neutro o status público dessas falhas e registrar a atribuição no pacote selado.

## Cinco bloqueios da FA

| FA | Status |
|---|---|
| 1. Regeneração de C2 | closed in design, detail open in the lock-spec |
| 2. Disposição por claim | closed in design, detail open in the lock-spec |
| 3. Fronteira de confiança | closed in design, detail open in the lock-spec |
| 4. Embargo e gate | closed in design, detail open in the lock-spec |
| 5. Limites de execução e CI | closed |

