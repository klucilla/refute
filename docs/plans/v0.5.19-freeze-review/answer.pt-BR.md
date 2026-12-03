# Tradução para o português da resposta da revisão de congelamento da v0.5.19

> Tradução de [`answer.md`](answer.md) (24.634 bytes, SHA-256
> `54c0bf9b337a63586a2778d1acac36c060cb51b811e984b20327b2c432694559`), feita pelo agente para o
> mantenedor. **O original em inglês prevalece**; em especial, os textos literais L1 e L2 valem
> como estão no original. Nomes de código, fórmulas e citações de linha ficam como no original.

Veredito sobre o pacote inteiro: `APPROVABLE`

É aprovável como está em `77ab38a78595073297c3cfb8596dda42fa3168c8`, sob o **Caminho 2** e com
**σ_ref = a escala do contraste**. Não peço edição de nenhum arquivo revisado. A aprovação é
condicionada a que o lock traga os itens da seção 9 (L1 a L8), que são texto novo do lock, não
mudanças nos textos congelados. Nenhum número da regra foi considerado inaceitável.

## 1. Escolhas que vinculam o lock

| Escolha | Decisão |
| --- | --- |
| Caminho | **Caminho 2**: só a classe quieta decide (três gates em 100 estrelas quietas); a classe ativa é pontuada uma vez e relatada descritivamente; o F1 se abstém (`not_assessed`) em toda estrela não quieta no uso posterior. |
| Classe intermediária | Sob o Caminho 2, o F1 se abstém. Se o Caminho 1 tivesse sido escolhido, eu teria congelado a **I-a** (abstenção). |
| σ_ref | **A escala do contraste**, sqrt(1/W_odd + 1/W_even + σ_r² (1/N_eff,odd + 1/N_eff,even)), nos dois papéis do símbolo (b = s × σ_ref e o D × σ_ref somado). |
| Números | G, m, N, c_N, D, c_R, c_L inalterados; nenhum inaceitável. |

## 2. σ_ref: a determinação (rastreada antes de abrir o arnês)

**O que a derivação estabelece.**

- A linha é o *contraste ímpar–par assinado e padronizado*. `d2_sim.py`, linhas 18–22: o contraste
  assinado é `q . flux` com `q = +1/n_odd` e `−1/n_even`, e `Z` é esse contraste padronizado pela
  covariância exata (linhas 141–159). O registro D1 da v0.5.16, linhas 18–21, diz o mesmo; o
  registro D1 da v0.5.17, linhas 28–35, herda isso; `sim17.py` importa `d2_sim` (linha 36) e usa o
  mesmo `z` (linhas 424, 454).
- Portanto σ_real é o desvio-padrão verdadeiro do contraste ímpar–par. Charter da v0.5.16, linhas
  35–37: "F1 uses the true contrast variance" (o F1 usa a variância verdadeira do contraste).
- a = σ_real/σ_ref e δ = D/a é o deslocamento *do contraste padronizado*. Charter da v0.5.16, linhas
  48–51: "the signed Gaussian rate is Φ(D/a − 3k), where a = σ_real/σ_ref". Registro D1 da v0.5.16,
  linhas 39–45: "δ = D/a the delivered shift in true sigma (D/1.5 ≤ δ ≤ D)", com os envelopes
  `Zo + D/1.5 > 3` e `Zo + D > 4.5`. O código aplica exatamente isso ao contraste padronizado:
  `d2_sim.py` linhas 230–232 e 249–250; `sim17.py` linhas 459–461.
- Logo, somar D × σ_ref à profundidade de uma paridade move o contraste em D × σ_ref = (D/a) ×
  σ_real. σ_ref é um valor de referência **para o desvio-padrão do contraste ímpar–par**; a = 1
  significa que a referência é igual ao DP verdadeiro do contraste.
- O mesmo σ_ref dimensiona b. Registro D1 da v0.5.16, linhas 29–33: "b = s × σ_ref ... the red arm
  adds D σ_ref to one parity", limitado por "the contrast's standard deviation ... 2.33e-3, and
  σ_ref ≤ σ_real (a ≥ 1), so b + D σ_ref ≤ (45 + 4.25) × 2.33e-3". Um símbolo, limitado pelo DP do
  contraste, nos dois papéis.

**Qual quantidade do Manifest R isso sustenta.**

- A escala do contraste é o DP de referência do contraste ímpar–par no Manifest R: linha 102 do
  manifesto (`red_control_approximation`) e linha 115 (`arms.red`); `s3_panel.py` linhas 334–338.
- `se_common` é o erro-padrão da *profundidade comum* (linha 101 do manifesto; `s3_panel.py`
  linhas 305 e 332). Com paridades balanceadas (W_odd = W_even, N_eff,odd = N_eff,even), seu
  quadrado é exatamente um quarto do quadrado da escala do contraste, então `se_common` é metade da
  escala do contraste. Tomá-lo como σ_ref poria a perto de 2 em toda linha cuja referência é exata,
  fora do intervalo [1, 1,5] que a certificação supõe, por construção.
- A evidência, portanto, sustenta a escala do contraste e exclui `se_common`. O mapeamento está
  estabelecido; não falta nenhuma definição.

**Uma consequência a declarar (não um defeito).** A expressão da regra de gates "Manifest R's
sizing reference" poderia ser lida como o campo `sizing` do manifesto, que é `se_common`. O Manifest
R, como rodado, usou duas quantidades: profundidade média = alvo × `se_common`, profundidade somada
= 5 × escala do contraste. A regra de gates e o registro D1 usam um só símbolo, então b = s ×
(escala do contraste): cerca do dobro da profundidade comum do Manifest R como rodado, no mesmo
slot, e s deixa de ser a SNR esperada da profundidade comum. b não entra no modelo certificado a não
ser pela regra de profundidade válida, então a certificação não é afetada; o lock deve dizê-lo (L1).

**O arnês diante dessa conclusão.** `harness19.sigma_ref` (linhas 302–314) calcula exatamente a
escala do contraste a partir de `s3_panel.reference_terms`, devolve NaN quando `reference_problem`
aponta um problema, e `slot_arms` (linhas 317–330) a usa para b e para D.
`test_sigma_ref_is_the_term_of_manifest_rs_red_control` a amarra ao controle vermelho do Manifest R
(vermelho − profundidade média = 5 × σ_ref); `test_size_star_builds_the_null_and_r_a_arms_on_manifest_rs_bands`
confere b e b + 2,00 × σ_ref na paridade certa. O arnês e seus testes concordam com a determinação.
Sua docstring também cita `nrr5.py`, `sim18.py` e o registro D1 da v0.5.18, que estavam fora das
minhas entradas; minha conclusão se apoia só nas fontes acima.

## 3. O Caminho, com as razões

**Caminho 2.**

1. **É um desenho confirmatório legítimo.** A divisão em classes foi escolhida a partir de dados
   expostos (NR-R5; o charter o declara contaminado), mas é confirmada em estrelas prospectivas que
   não a informaram, com todos os números inalterados. Essa é a regra do próprio projeto para
   confirmação. Estreita a alegação e não afrouxa nenhum limite, desde que a abstenção em estrelas
   não quietas seja imposta no uso.
2. **O estimador congelado de σ_ref não carrega o significado certificado na classe ativa.** Esta
   razão vem das definições, não das contagens do NR-R5. σ_ref é calculado na curva bruta, sem
   detrend; seu termo σ_r² é o excesso de variância das médias em bins da largura da caixa, que é o
   que a estatística de atividade A mede (bins de 2 horas, `s3_screen.py` linhas 195 e 784–798). Em
   primeira ordem, σ_ref ≈ A × o DP do contraste só com ruído branco. A correção 5 do F1 pontua a
   curva com detrend AM2, em que a variabilidade lenta é removida. Para A ≥ 3, isso põe a =
   σ_real/σ_ref bem abaixo de 1, fora de [1, 1,5]: o deslocamento entregue excede D em sigma
   verdadeiro, o gate vermelho fica quase vazio, e seu limite contra o defeito R1 não vale. "Todos
   os seis gates" certificaria então menos do que diz para a classe ativa.
3. **O Caminho 1 arrisca a última rodada numa classe que a regra não consegue medir bem,** e
   precisa de um walk cerca de três vezes mais longo (charter §7), o que aumenta a chance de uma
   cota curta dentro de uma janela de release prospectiva.
4. **Nada fica escondido.** As estrelas ativas admitidas são pontuadas uma vez com o arnês travado
   e relatadas, mesmo com cota parcial.

**Custos do Caminho 2, que aceito como limites declarados:** é um segundo estreitamento pós-resultado;
a alegação cobre menos da metade dos alvos gerais (seção 4.3); o resultado ativo fica exposto e
nunca poderá servir de confirmação posterior.

**Classe intermediária.** Nunca medida, então o F1 se abstém. Sob o Caminho 1, eu teria escolhido a
I-a: a suposição de enquadramento da I-b não foi testada, e "nenhuma checagem pode dar PASS sem
evidência de que examinou dados" não permite cobertura por interpolação entre duas classes.

## 4. Os três pontos do §4, ponderados (nenhum número mudado)

### 4.1 c_N = 17 de 2.000 contra "limite superior de Wilson abaixo de 1 %" (11)

- A aritmética está certa: o limite superior de Wilson de 95 % é 0,98 % em 11 de 2.000 e 1,05 % em
  12. Em 17 é 1,36 %.
- Então passar com 12 a 17 rejeições **não** mostra uma taxa nula abaixo de 1 %. Mostra o que a
  derivação da v0.5.17 certifica: um F1 cuja variância é pequena demais por um fator 1,5 (taxa nula
  de cerca de 1,43 %, cerca de 29 esperadas) passa com probabilidade no máximo 0,05 sob o modelo
  declarado, enquanto o ideal (cerca de 5,4 esperadas) passa.
- 17 também é mais frouxo que os 3 de 1.000 registrados no Painel R. É um relaxamento pós-resultado
  em termos de contagem, declarado como tal.
- A redação de Wilson supunha linhas independentes; linhas dentro de uma estrela são correlacionadas
  (efeito de desenho de 1,05 a 1,40 com G = 100, especificação dos gates linhas 89–92), então um
  limite de Wilson por linha nunca foi exato também.
- A correção 5 usa uma variância estimada (especificação §9, limite 9), então sua taxa nula excede
  a do ideal mesmo sem viés; a margem até 17 é menor que a do ideal.
- **Ponderação: aceitável como gate.** A condição é de redação (L6): uma aprovação é relatada como
  "passa nos gates da v0.5.17", nunca como "taxa nula abaixo de 1 %"; o relatório dá a contagem,
  seu intervalo de Wilson e um intervalo por agrupamento de estrelas, e diz se a contagem é no
  máximo 11.

### 4.2 c_R = 61 como evidência fraca de sensibilidade

- 61 de 2.000 é uma taxa de rejeição de 3 % com profundidade somada de 2 σ_ref. Sob o modelo, o ideal
  rejeita de 4,8 % a 15,9 % das linhas (δ de 1,33 a 2), e o R1 cerca de 0,6 % no máximo.
- O gate, portanto, mostra só que a variância do F1 não está inflada por um fator de cerca de 2,25
  ou mais. Não mostra sensibilidade útil: o Manifest R exigia pelo menos 937 de 1.000 a 5 sigmas de
  referência. O V = max(V_white, V_cov) da correção 5 é enviesado para cima por construção
  (especificação §9, limites 10 e 11), então uma perda real de poder abaixo desse fator passaria.
- O limite do R1 precisa de a ≥ 1, que a medição não confere. Pelo ponto 2 da seção 3, σ_ref tende a
  superestimar o DP do contraste com detrend sempre que σ_r² > 0. Na classe quieta (A < 1,5), a pode
  cair a cerca de 0,67; a contagem esperada do R1 chega a 61 quando a fica abaixo de cerca de 0,76.
  Então, mesmo na classe quieta, o lado de defeito do gate vermelho é frágil no topo da classe.
- Para um teste de falseamento, baixa sensibilidade falha de modo seguro numa direção (refuta menos),
  mas enfraquece o ataque; precisa ser rotulada.
- **Ponderação: aceitável só como piso.** Condição (L6, L7): a alegação traz "red gate weak: at
  least 61 of 2,000 at 2 σ_ref; sensitivity to realistic odd–even differences not established"
  (gate vermelho fraco: pelo menos 61 de 2.000 a 2 σ_ref; sensibilidade a diferenças ímpar–par
  realistas não estabelecida), e o relatório dá, descritivamente, a distribuição de σ_ref sobre a
  escala só de ruído branco sqrt(1/W_odd + 1/W_even) (sem saída do F1) e, depois de contados os
  gates, a de sqrt(V)/σ_ref.

### 4.3 O risco de cobertura do Caminho 2 para a Parte B

- Com os rendimentos do DEV-T (51 quietas, 41 intermediárias, 18 ativas de 110), o F1 avaliaria
  cerca de 46 % das estrelas e se absteria em cerca de 54 %. O Caminho 1 com I-a cobriria 63 % só se
  a classe ativa passasse.
- Abstenção é `not_assessed`, nunca um pass, então não produz veredito errado; remove a perna
  ímpar–par da maioria das estrelas. Os alvos da Parte B podem ser mais ativos que os alvos gerais
  de 2 minutos, então a fração pode ser menor.
- **Ponderação: aceitável como limite declarado, não como razão contra o Caminho 2.** A Parte B deve
  planejar para isso: o rótulo de limites da bateria o nomeia, nenhum veredito numa estrela não
  quieta conta o F1, e a classe quieta é calculada no uso exatamente como no walk (L5).

## 5. Os textos congelados

- **Hashes.** As cinco abreviações SHA-256 do §3 do charter batem com os arquivos (regra de gates,
  pool rule, especificação, oráculo, Manifest R).
- **Regra de gates (§5).** Exata e completa para G, m, N, c_N, D, c_R, c_L, linhas perdidas, o caso
  de cobertura zero do gate nulo e o gate de cobertura por braço. Sua única ambiguidade é σ_ref,
  resolvida na seção 2. Os slots 0 a 19 caem nas bandas do Manifest R como 0–16 em 12,5 e 17–19 em
  22,5; a banda 45 não é usada. Dez slots por estrela têm a paridade ímpar mais funda, dez a par.
- **Pool rule, revisão 3.** Consistente com a regra de gates e com o arnês. Seu texto de seed (§5) é
  inequívoco. Deixados para o lock, e assim declarados: prioridade de setor, os dois cortes,
  capturas do índice, janela de aquisição e tentativas, busca do produto e prioridade de versão, as
  três listas de exclusão. A bitmask de qualidade não é nomeada na regra; o Manifest R usou 17087
  (L3).
- **A releitura do Caminho 2.** A frase de todos-os-seis da regra de gates e as duas frases de cota
  do pool rule são relidas pelo §4 do charter; o lock repete a releitura (L2).
- **Especificação e oráculo.** Consistentes entre si nos §§1–8 até onde rastreei (h, S, a amostra, o
  mapa de cadências, K, o estimador, taper, clipping, V, a ordem das razões de `not_assessed`, as
  métricas).
- **Geometria e dimensionamento do Manifest R.** Os campos de topo do manifesto (linhas 1–182)
  concordam com `s3_panel.py` (`draw_geometry`, `reference_terms`, `slot_depths`, `deeper_parity`,
  `BANDS`).

## 6. O porte e seus testes de equivalência

- **O porte é o oráculo.** Comparei `screen_d5.py` linhas 418–864 com `f1c5.py` linhas 47–500 depois
  de normalizar nomes. As únicas diferenças são as declaradas: sem `parts`, sem `trend_at` nem
  `contrast_fixed_fit`, nomes `_c5_*`, imports dentro dos auxiliares, `F1_THRESHOLD` e `F1_UNIT` vivos,
  o intervalo de segmento lido na chamada, uma cópia nova de `LABELS`, `length > size` por
  `length + 0 > size`, e o prefixo da autochecagem.
- **`f1_box` está intocado.** `git diff 6070644d 77ab38a7 -- src/` é um arquivo, 481 linhas
  inseridas e nenhuma removida; nada listado mudou entre `77ab38a7` e o checkout revisado.
- **Uma frase inexata (não bloqueante).** O comentário em `screen_d5.py` linhas 399–400 lista o
  prefixo da autochecagem entre as "departures that change no record value"; ele muda a string
  `reason` nesses três caminhos. A docstring do arquivo de teste o diz corretamente ("one mapped
  difference"). Nenhum veredito ou contagem depende disso. Não peço edição em `src/`; o lock deve
  declarar o prefixo (L8).
- **Os testes mostram isso.** Os registros são comparados exatamente, float a float, em 11 casos × 2
  modos que alcançam pass, fail e os dois ramos do máximo; mais o repasse de setor e de caixa mais
  larga, chamada por palavra-chave, cadências NaN, entradas ruins, modo ruim, e estes caminhos
  `not_assessed`: o do próprio F1, cadência fora da grade, segmento curto, passo não positivo, menos
  de 100 pares (incluindo a fronteira real 99/100), γ̂(0) não positivo, falha numérica, um fallback
  numa cadência em trânsito, as duas checagens de posto, uma cadência de influência fora do mapa, e
  as três autochecagens. Os auxiliares são comparados um a um. Li os testes como código; não os
  rodei.

**Os três caminhos de recusa não testados (h não finito, a guarda espectral, V não positivo): não
bloqueantes.**

- O texto deles é idêntico no oráculo e no porte, então a equivalência vale por inspeção.
- Cada um falha fechado: a linha vira `not_assessed`, uma linha perdida que nunca rejeita e conta
  contra a cobertura, limitada por c_L.
- Cada um tem uma segunda guarda atrás. Um h não finito dá um V_cov não finito, pego pela guarda
  espectral. Um V não finito ou não positivo não chega à comparação: o contraste é conferido como
  finito contra o do F1, e um V zero levantaria um erro de divisão que é pego como falha numérica.
- O único risco de falhar aberto seria um OE5 NaN lido como `pass`; as guardas acima o excluem.
- Opcional: três testes de injeção de falha no estilo das duas autochecagens de estado do ajuste. Os
  testes ficam fora do hash do código.

## 7. O arnês e seus testes

**Fiel às regras em todo ponto que conferi:**

- Casamento de TIC, frame (setor elegível mais antigo, exclusões), seed, chave de ordem e desempate:
  pool rule §§3 e 5.
- Classificação: a estatística A da v0.5.13 via `s3_screen.activity`, limiares 1,5 e 3, uma curva
  inutilizável ou A não finito consumindo sua posição.
- O walk: os primeiros G por classe, classes cheias e intermediárias consumindo posições, as três
  paradas; o Caminho 2 para na cota quieta e ainda admite estrelas ativas até G.
- O painel: geometria, bandas, paridade mais funda, injeção multiplicativa e hashes de entrada do
  Manifest R, reaproveitados do `s3_panel.py` fixado; a seed do slot é a regra do Manifest R com a
  seed e o ID desta fase.
- Os braços: nulo em b nas duas paridades, vermelho em b + 2,00 × σ_ref na paridade mais funda; a
  regra de profundidade válida (0, 0,20] inclusiva em 0,20; perdas do arnês nos dois braços.
- Pontuação: fluxo injetado sem detrend, `mode="am2"`, o setor, a caixa de 2,5 horas; a assinatura do
  pontuador é a de `f1_c5`.
- A contagem: rejeições entre linhas avaliadas contra 17 com pelo menos uma avaliada; rejeições entre
  N contra 61, com linhas perdidas não contribuindo; linhas perdidas por braço contra 199; perdas do
  arnês, do F1 e faltantes separadas.
- A checagem: a ordem do §5 do charter (causa a montante, cota decisória curta, zero linhas avaliadas
  num braço decisório, interrupção; senão uma falha de gate reprova), com o status da medição
  mantido à parte.

**Observações (nenhuma bloqueante para o pacote):**

- `walk` registra *qualquer* exceção de `read_class` como posição consumida (linhas 260–265). Um
  defeito sistemático do runner ou uma queda consumiria e exporia então o frame inteiro. O runner
  precisa impedir isso (L4).
- O arnês recebe a bitmask de qualidade, o corte e o leitor como argumentos; não fixa nenhum deles
  (L3).
- `PINNED` cobre os três arquivos que `s3_panel` carrega na importação. `star_curve` também chama
  `refute.packs.tess.adapter.read_spoc_lightcurve`, coberto pelo hash de código do lock mas fora das
  minhas entradas.
- Os testes são em dados sintéticos e stubs, mais o oráculo congelado em dois slots. Cobrem toda
  fronteira de gate (17/18, 60/61, 199/200 por braço), os dois Caminhos, e os ramos `not run` e
  `INCONCLUSIVE`. Não os rodei.

## 8. Os desfechos terminais do §5 do charter e os limites do §11

**§5.** Completo e consistente com o arnês para: sucesso, `not run`, as cinco causas de
`INCONCLUSIVE`, e uma falha de gate decisório. Todo desfecho terminal sem sucesso gasta a rodada 3,
então a precedência de `INCONCLUSIVE` sobre `fail` não muda nenhuma consequência. Dois pontos ficam
abertos e devem ser fixados antes dos dados (L4): o que conta como "medição interrompida" (em
particular uma pausa numa parada de teto que retoma só linhas não pontuadas), e como uma recusa do
arnês no meio da execução é registrada. Um risco a ver com clareza: "nenhum setor elegível até o
corte" é `INCONCLUSIVE` e ainda gasta a última rodada, então o corte de release é o parâmetro de lock
de maior consequência.

**§11.** O que declara é exato. Eu acrescentaria, na pré-registração (L7):

- a leitura de σ_ref, e b em cerca do dobro da profundidade comum do Manifest R como rodado;
- a < 1 é a direção esperada sempre que σ_r² > 0 (referência na curva bruta, pontuação com detrend),
  e então o limite do gate vermelho contra o R1 não vale;
- o ideal dos gates usa a variância verdadeira, a correção 5 uma estimativa;
- o escopo medido: produtos SPOC de 2 minutos de um só setor, caixa de 2,5 horas, períodos de 1 a 6
  dias, AM2, bandas 12,5 e 22,5 apenas, estrelas sem TOI e fora do TESS-EBs v1.0.

## 9. O que o lock ainda precisa fixar (condições desta aprovação; texto novo, nenhum arquivo editado)

- **L1, σ_ref (vinculante).** Literal (o texto em inglês do original vale): "σ_ref is sqrt(1/W_odd +
  1/W_even + σ_r² (1/N_eff,odd + 1/N_eff,even)), computed by `harness19.sigma_ref` from
  `s3_panel.reference_terms` on the uninjected, un-detrended curve, with no F1 output; the same
  σ_ref gives the common depth b = s × σ_ref and the added depth 2.00 × σ_ref. It is the term
  Manifest R's red control multiplied by 5; it is not Manifest R's `se_common`, so b is about twice
  Manifest R's as-run common depth." Tradução: σ_ref é sqrt(...), calculado por
  `harness19.sigma_ref` a partir de `s3_panel.reference_terms` na curva sem injeção e sem detrend,
  sem saída do F1; o mesmo σ_ref dá a profundidade comum b = s × σ_ref e a profundidade somada 2,00
  × σ_ref. É o termo que o controle vermelho do Manifest R multiplicou por 5; não é o `se_common` do
  Manifest R, então b é cerca do dobro da profundidade comum do Manifest R como rodado. Com o SHA-256
  de `harness19.py` e dos três arquivos fixados.
- **L2, Caminho 2 (vinculante).** Literal (o texto em inglês do original vale): "Path 2. The check
  passes only if the quiet class's three gates pass on 100 quiet stars. The walk stops when the
  quiet quota is full, the frame is exhausted or the walk-completion cutoff is reached, whichever
  comes first; a quiet quota still short leaves the check `INCONCLUSIVE`. Admitted active stars are
  scored once and reported descriptively. F1 abstains (`not_assessed`) on every star that is not
  quiet." Tradução: Caminho 2. A checagem passa só se os três gates da classe quieta passarem em 100
  estrelas quietas. O walk para quando a cota quieta enche, o frame se esgota ou o corte de conclusão
  do walk é atingido, o que vier primeiro; uma cota quieta ainda curta deixa a checagem
  `INCONCLUSIVE`. Estrelas ativas admitidas são pontuadas uma vez e relatadas descritivamente. O F1
  se abstém (`not_assessed`) em toda estrela que não é quieta.
- **L3, a leitura.** O valor da bitmask de qualidade (o 17087 do Manifest R, ou sua derivação), a
  busca do produto e a prioridade de versão, limites de tentativa, prioridade de setor, os dois
  cortes, capturas do índice e as três listas de exclusão (pool rule §§2–5).
- **L4, o runner.** `read_class` devolve classe `None` só para as falhas que o pool rule nomeia,
  depois das tentativas travadas; qualquer outra exceção é levantada como `WalkStop`. Uma definição
  determinística de "interrompido", incluindo paradas de teto e recusas do arnês; nenhuma linha é
  pontuada duas vezes. Todo TIC admitido é passado a `decide`, com linhas vazias onde não tiver
  nenhuma.
- **L5, o escopo no uso.** "Quieta" é um A finito < 1,5 de `s3_screen.activity` na mesma leitura do
  mesmo produto de setor que o F1 pontua, com máscara de trânsito vazia.
- **L6, a redação de um pass** (seções 4.1 e 4.2).
- **L7, os limites e os relatórios descritivos** (seções 4.2 e 8).
- **L8, o pontuador.** `refute.packs.tess.screen_d5.f1_c5` no hash de código travado; linhas cuja
  razão começa com "self-check:" são relatadas à parte (especificação §7; o prefixo do porte).

## 10. Achados bloqueantes

- **No pacote: nenhum.**
- **Para o lock:** L1, L2, L3 e L4 devem estar no lock antes de ele ser aprovado. L5 a L8 devem estar
  no texto de pré-registração.
- **Mudanças pedidas em arquivos: nenhuma.** O comentário de `screen_d5.py` (seção 6) foi anotado e
  deixado de propósito, para que o commit de `src/` aprovado como SRC-V0519 fique como está.

## 11. Arquivos lidos e SHA-256 conferidos

Os 24 arquivos do `MANIFEST.json` e o prompt foram hasheados por inteiro (bytes e SHA-256) e bateram;
nenhum divergiu. O SHA-256 do próprio manifesto não é dado nele e não foi conferido contra nada.

A tabela de arquivos, hashes e trechos lidos está no original ([`answer.md`](answer.md), seção 11),
sem tradução: são caminhos e valores.

**Como a revisão foi feita.** Só estática: nenhum teste rodado, nenhuma importação dos módulos do
repositório, nada baixado, nada escrito no checkout. Duas chamadas `git diff` só de leitura (a que o
prompt nomeia, e `77ab38a7` contra o checkout) confirmaram o escopo do porte. Aritmética pequena
(limites de Wilson, contagens de cauda gaussiana, um diff de texto normalizado entre oráculo e porte)
rodou fora do checkout. As partes dos arquivos marcadas como "not read" ou "outline" acima não foram
revisadas; minhas conclusões sobre `detrend.py`, `params.py`, `types.py`, `synthetic.py`,
`s3_screen.py` e o módulo de sonda se apoiam nos hashes deles e nas linhas listadas.
