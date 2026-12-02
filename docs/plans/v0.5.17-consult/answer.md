# Parecer: "mais estrelas, menos medições por estrela" como próximo passo do #224

Consulta somente leitura sobre o checkout `200940fc` (main), em 2026-12-01. Nada foi alterado no repositório nem publicado no GitHub. Todo número calculado aqui é **exploratório**, aritmética sintética em `/tmp` (modelo beta-binomial por estrela); nenhum caso registrado foi lido de novo ou repontuado.

## Resumo executivo

- **Recomendação: PURSUE_MODIFIED.** Fazer mais uma rodada curta de dimensionamento, mas com o centro trocado: o que resolve é **fixar os limiares no modelo correlacionado, com folga dos dois lados**. "Mais estrelas" vira variável secundária de projeto, não a ideia central.
- **O diagnóstico da proposta está só em parte certo.** A v0.5.16 caiu por três causas somadas: limiares sem nenhuma folga, resolução do Monte Carlo e uma correlação modesta (efeito de desenho 1,11 a 1,29). No meu modelo, **uma unidade a mais em c_N** teria certificado 20 estrelas × 63 a 100 slots.
- **Mais estrelas ajuda pouco no modelo declarado** (10 a 25 % menos linhas) e **não protege** contra o risco real maior: calibração que varia de estrela para estrela.
- **Viabilidade do pool: alta.** Um setor novo do TESS traz 12.000 alvos de 2 minutos; estrelas deixam de ser o recurso escasso. O que falta é uma regra de elegibilidade nova, que exige revisão cega.
- **Rodadas:** 1 rodada formal de correção (v0.5.16), 2 fases fechadas sem sucesso no #224, 4 tentativas falhas na prática. A letra da regra ainda não obriga a decisão de três rodadas, mas recomendo tratá-la como tal.
- **Aviso:** dimensionar os gates não destrava a Parte B. O F1 que está em `main` rejeita 5,1 % e 7,9 % no ruído real; nenhum gate razoável o aprova. Falta uma correção do F1.

## 1. O diagnóstico está certo?

**O que os registros mostram** (`docs/validation/v0.5.16/d2/d2-result.json`, `docs/plans/v0.5.16-gates-spec.md`, `docs/reports/v0.5.16-report-correction-2026-12-01.md`):

| m | Onde falhou | Causa |
| --- | --- | --- |
| 42 e 47 | N1 em todos os cenários, até no branco (0,051 e 0,050) | Resolução: a regra só aceita estimativa ≤ 902/20.000 = 0,0451; o valor exato independente já era 0,0482 e 0,0455 |
| 53 | N1 nas duas células de 6 h (0,055 e 0,054) | Correlação, com folga quase nula (exato 0,037) |
| 63 e 100 | Ideal conjunto nas células de 6 h (0,943 a 0,946) | Correlação: gates nulo e vermelho dimensionados com ε = 0,05/6 exato, sem sobra |

Recalculei o limite 902/20.000 (Clopper–Pearson unilateral, nível 0,05/75): confere. Com 200.000 réplicas ele subiria para 0,0484.

**Leitura.** A correlação existe, mas é pequena (ρ ≈ 0,003 no indicador nulo). O que derrubou a fase foi o desenho **sem margem**: o D1 escolheu o menor m e gastou todo o orçamento de erro; a grade V e os limiares ficaram congelados antes da rodada (limite L1). Qualquer desvio, mesmo de 10 %, quebrava a certificação.

**Verificação quantitativa.** Modelo: contagem por estrela beta-binomial, perdas L da carta, convolução exata entre estrelas.
- Com ρ = 0 ele reproduz o D1: m = 42, c_N = 6, ideal 0,9919, N1 0,0482.
- Com ρ₀ = 0,003 (ideal) e ρ₁ ≈ 0,005 (N1, ajustado às células de 6 h do D2) ele reproduz o D2 dentro do erro de Monte Carlo.

| Desenho (estrelas × slots) | c_N no modelo correlacionado | Ideal passa o nulo | N1 passa |
| --- | --- | --- | --- |
| 20 × 63 | 9 (D1 usou 8) | 0,994 | 0,030 |
| 20 × 80 | 11 | 0,995 | 0,014 |
| 20 × 100 | 13 (D1 usou 12) | 0,995 | 0,005 |
| 40 × 50 | 12 | 0,994 | 0,001 |
| 100 × 20 | 12 | 0,996 | 0,001 |
| 20 × 100, limiar equilibrado | 16 | 0,9995 | 0,024 |
| 40 × 50, limiar equilibrado | 17 | 0,9999 | 0,026 |

- **Com 20 estrelas já dá**, bastando derivar c_N (e c_R) no modelo correlacionado. O gate vermelho tem folga enorme: R1 passa com probabilidade abaixo de 1e-7 mesmo com c_R reduzido.
- **Quanto "mais estrelas" compra:** o menor desenho com margem cai de 1.220 linhas por classe (20 × 61) para 1.120 (40 × 28) e 1.100 (100 × 11). O efeito de desenho cai de 1,30 (m = 100) para 1,15 (m = 50) e 1,06 (m = 20).
- **Onde mais estrelas importa de verdade:** se a correlação real for 4 vezes a sintética, 20 estrelas não certificam com até 150 slots; 40 × 40 e 60 × 23 certificam. É um seguro contra ρ desconhecido.
- **Onde não ajuda:** heterogeneidade entre estrelas. Com desvio 0,2 em ln k, a taxa nula média sobe de 0,27 % para 0,38 % e o ideal passa só 0,93 a 0,95 com limiares mínimos, com 20 ou com 200 estrelas. Quem protege é o **limiar equilibrado em N ≈ 2.000**: o ideal passa 0,986 (20 × 100) a 0,996 (40 × 50).

**Indício do ruído real** (aritmética minha sobre os intervalos já publicados na nota `f1-real-noise-note.md`, sem ler casos): o intervalo por estrela é 1,17 e 1,29 vezes mais largo que o binomial, o que sugere efeito de desenho 1,4 e 1,7 em m = 50. É medido num F1 descalibrado, a taxas de 5 a 8 %, e não pode fixar limiar; serve só para justificar o cenário de estresse "ρ × 4".

## 2. Viabilidade: quantas estrelas por classe?

- **Pools expostos.** DEV-H esgotado; DEV-T 1 a 120 usado no desenvolvimento; 121 a 287 lidos na Parte B da v0.5.6 (carta v0.5.16, seção 5). Sobra só o pool prospectivo do item 3(c) do OPEN-V0516.
- **Cadência do TESS.** O Setor 107 foi observado de 9 de agosto a 7 de setembro de 2026 e já consta nas notas de liberação do MAST (DRN 145; página alterada em 2026-11-12). O painel do MAST indica a ingestão do Setor 108 por volta de 11 de novembro de 2026. Leitura minha: um setor novo a cada 4 semanas, liberado 1 a 2 meses depois de observado. Após um lock, a espera é de até 4 ou 5 semanas.
- **Alvos por setor.** A página do Setor 107 informa 12.000 estrelas em cadência de 2 minutos, até 3.000 em 20 segundos e imagens completas a cada 200 segundos.
- **Rendimento por classe.** Só há medida em hospedeiras de TOI: 51 quietas, 41 intermediárias e 18 ativas em 110 triadas (`s3-screening-log-2.json`). Se o rendimento for parecido, um setor dá milhares por classe; 40, 100 ou 200 estrelas por classe cabem com folga.
- **Não verificado:** o rendimento em alvos gerais de 2 minutos (a lista vem de propostas de pesquisadores: mais anãs M, variáveis e binárias). Não consegui contar produtos direto no MAST (a API foi bloqueada pelo proxy desta sessão).
- **O que isso exige:** as regras de elegibilidade atuais foram escritas para os pools DEV, com máscara de TOI. Um pool geral precisa de regra nova: excluir TICs já expostos, TOIs e binárias eclipsantes conhecidas, ordem por SHA-256, classe pela regra A existente. É regra usada por um lock, logo pede **revisão cega**.
- **Custo da medição futura:** triar 300 a 700 curvas (cerca de 1,5 a 3,5 GB, pela estimativa da carta de ~0,2 GB para 40 produtos); cerca de 990 CPU-s por passada de 2.000 linhas × 4 braços (rascunho v0.5.14, linha 480).

## 3. Alternativas

| Alternativa | Avaliação | Regras |
| --- | --- | --- |
| **Limiares no modelo correlacionado, com folga** (beta-binomial analítico conferido por simulação) | **É o núcleo que funciona.** Reproduz D1 e D2; barato. Com poucas estrelas, ρ não pode ser estimado no próprio painel (a literatura de inferência por cluster trata "poucos clusters" como complicação à parte); tem de vir do modelo, com cenário de estresse | Derivação nova, pós-resultado, declarada; limiares fixos antes da verificação |
| **Uma estatística por estrela** (escala robusta de z por estrela, teste entre estrelas) | Remove a correlação por construção e é muito mais potente contra N1 como definido (cerca de 5 sigmas com 20 × 50, estimativa minha). Mas mede o núcleo, e a falha real está nas caudas: sozinha, aprovaria um F1 de cauda pesada | Só como segunda condição, relatada ou somada à contagem (o "conjunto 3" do parecer de 2026-11-30); mudança de regra, revisão cega |
| **Permutação dentro da estrela** | Não se aplica: não há rótulo permutável quando o alvo é uma taxa absoluta de cauda | Descartar |
| **F1 ciente de ruído vermelho** (termo de Pont et al.; fator F_red do DAVE) | É o trabalho que de fato falta: o F1 atual erra 19 a 30 vezes. Não é dimensionamento de gate | Correção 5 da especificação: resultados conhecidos listados, revisão cega, testes antes do código, aprovação do diff. As correções 3 (duas vezes) e 4 já voltaram `NOT_APPROVABLE` |
| **Trocar 0,95 / 0,05** | Desnecessário: com N ≈ 2.000 e limiar equilibrado há folga dos dois lados. Não existe razão independente dos resultados | Não fazer; seria afrouxar alvo depois do resultado |
| **Reformular os gates do #224** (teto de taxa ligado ao uso: a Parte B pede retenção ≥ 0,80; o LEO-Vetter aceita 1,65 % de falhas ímpar-par em injeções, segundo o parecer de 2026-11-30) | Legítimo como mudança de abordagem, com razões que não dependem dos resultados. É o caminho se a rodada abaixo falhar | Mudança de regra datada, revisão cega, decisão do mantenedor; `panel_passes: false` permanece |

## 4. A regra de avanço: quantas rodadas?

O ROADMAP não numera rodadas para o #224. Contei assim:

| Tentativa | Fase | Resultado |
| --- | --- | --- |
| Parte S | v0.5.13 | `part_s_passes: false` |
| Correção 3 (rev. 4) → S2 → painel R | v0.5.13 | S2 passou no sintético; `panel_passes: false` (51 e 79) |
| Correção 4 e emenda 10 → estágio A | v0.5.13 | `NOT_APPROVABLE`; nenhum ν₀ atende |
| Rascunho de carta v0.5.14 (correção 5) | não aberta | não aprovado; não conta |
| Dimensionamento dos gates | v0.5.16 | critério 1 não atendido |

- **Contagem formal:** a v0.5.13 é a fase de origem; a v0.5.16 é a **1ª rodada de correção** (a carta a chama "Correction on #224"). A proposta seria a 2ª. O limite de três **não foi atingido pela letra**.
- **Contagem prática:** 2 fases fechadas com gate `REFUTED` nessa linha e 4 tentativas falhas. A linha da bateria versão 5 tem 5 fases fechadas com limites (v0.5.10 a v0.5.13 e v0.5.16), e a linha v0.5 já gastou suas três rodadas e duas mudanças de abordagem.
- **Ressalva:** a v0.5.16 foi exploratória, sem pré-registro nem conjunto de confirmação, e a regra descreve rodadas com ambos. A contagem é, portanto, ambígua, e cabe ao mantenedor fixá-la.
- **Conclusão:** o próximo passo **pode** ser mais uma rodada, mas só abre por decisão do mantenedor (carta aprovada no issue, Process diet 2, item 1). Recomendo que essa decisão registre a contagem ("2ª de 3 no #224") e o que acontece se falhar.

## 5. Recomendação

**PURSUE_MODIFIED**, em uma rodada única e curta, com estas mudanças:

1. **Centro:** limiares derivados no modelo correlacionado, **equilibrados** (folga para o ideal e para N1), em N ≈ 2.000 linhas por classe. Não buscar o menor m.
2. **Estrelas como variável:** grade de 20, 40, 60 e 100 estrelas por classe; escolher o menor número que certifica também no estresse (ρ × 4; heterogeneidade 0,2 em ln k). Pelo meu cálculo, 40 × 50 é o candidato natural.
3. **Corrigir a régua:** rodada de controle com linhas independentes; relatório de heterogeneidade sem condição; menos decisões simultâneas. Com limiar equilibrado, 20.000 réplicas bastam (N1 perto de 0,025, longe de 0,0451).
4. **Pool na mesma carta:** regra de elegibilidade do pool prospectivo, com contagem de alvos feita só na lista pública do setor, sem ler curvas.
5. **Declarar tudo como pós-resultado**, citar a v0.5.16 e os registros anteriores; os alvos 0,95 / 0,05 e os defeitos N1, R1 e A1 ficam como estão.
6. **Parada:** tentativa única. Se falhar, não há nova rodada de dimensionamento: o mantenedor decide entre reformular o #224 (seção 3) ou pausar a linha.

**Próximo passo único:** um comentário de decisão do mantenedor no #218 que (a) fixe a contagem de rodadas, (b) autorize a carta dessa rodada e (c) diga se, depois dela, o projeto financia uma correção 5 do F1 ou reformula o #224. Sem (c), a especificação de gates fica sem uso.

**Custo aproximado da rodada:** 1 a 2 dias; até 3 CPU-h; 0 GB; 1 a 3 rodadas do Codex; duas sessões Fable (revisão da regra e gate, cerca de 300.000 tokens cada, como na v0.5.16). A medição confirmatória é outra fase: espera de até 5 semanas pelo setor, 1,5 a 3,5 GB, menos de 1 CPU-h por passada.

**Limites deste parecer.** O modelo beta-binomial é uma aproximação: ρ₁ foi ajustado a olho às células de 6 h do D2, e a correlação real entre slots não é permutável. Os números servem para decidir a direção, não para fixar limiares; quem fixa é a derivação pré-registrada. Não rodei código do repositório.

## Fontes

Repositório (checkout `200940fc`): `ROADMAP.md`; `docs/plans/v0.5.16-charter.md`; `docs/plans/v0.5.16-gates-spec.md`; `docs/reports/v0.5.16-report.md` e sua correção de 2026-12-01; `docs/gates/v0.5.16-review-translation-en.md`; `docs/validation/v0.5.16/` (`d1/d1-record.md`, `d1/d1-oc.json`, `d2/d2-result.json`, `approvals/`); `docs/reports/v0.5.13-report.md`; `docs/validation/v0.5.13/manifests/s3-screening-log-2.json`; `docs/validation/v0.5.14/note/f1-real-noise-note.md`; `docs/plans/direction-2026-11-30/`; `docs/plans/v0.5.14-charter.md`; issue #224 e seus 4 comentários (`gh api`, lidos em 2026-12-01).

Externas, todas lidas em 2026-12-01 por extração automática, não conferidas linha a linha:

- TESS, Setor 107 (datas, 12.000 alvos de 2 min, até 3.000 de 20 s): https://tess.mit.edu/observations/sector-107/
- HEASARC, resumo do Setor 107 (9 de agosto a 7 de setembro de 2026): https://heasarc.gsfc.nasa.gov/docs/tess/sector107_summary.html
- HEASARC, resumo do Setor 101 (1 a 27 de março de 2026, ciclo 8): https://heasarc.gsfc.nasa.gov/docs/tess/sector101_summary.html
- MAST, notas de liberação do TESS (Setor 107 = DRN 145; página alterada em 2026-11-12): https://archive.stsci.edu/tess/tess_drn.html
- MAST, acervo por serviço e aviso de ingestão do Setor 108 (11 de novembro de 2026; a página se declara em construção): https://outerspace.stsci.edu/display/TESS/TESS+Holdings+Available+by+MAST+Service
- TESS, listas de alvos (listas completas até o Setor 112): https://tess.mit.edu/observations/target-lists
- Cameron e Miller (2015), "A Practitioner's Guide to Cluster-Robust Inference", J. Human Resources 50(2), 317 (só o resumo): https://jhr.uwpress.org/content/50/2/317
- Efeito de desenho 1 + (m − 1)ρ, Kish (1965), já citado na carta v0.5.16, seção 11: https://en.wikipedia.org/wiki/Design_effect (não relido hoje; uso a citação da carta)
- Pont et al. (2006), DAVE (Kostov et al. 2019) e LEO-Vetter (Kunimoto et al. 2025): não relidos hoje; uso o que o parecer `gates-review-answer-translation-en.md` registrou em 2026-11-30.

Scripts da verificação: `/tmp/q0517/` (`oc.py`, `run2.py`, `run3.py`, `run4.py`), fora do repositório.
