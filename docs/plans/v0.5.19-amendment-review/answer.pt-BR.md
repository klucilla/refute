# Tradução para o português da resposta da revisão cega das emendas da v0.5.19

> Tradução de [`answer.md`](answer.md) (26.094 bytes, SHA-256
> `2e3264607971202834faba0752c78cf54db1e936e79bedaccd6eff53bad054bc`), feita pelo agente para o
> mantenedor. **O original em inglês prevalece**; em especial, os textos "Old" e "New" de cada
> achado valem como estão no original e são reproduzidos aqui sem tradução. Nomes de código,
> números de linha e citações ficam como no original.

APPROVABLE_WITH_CHANGES

Revisão cega da emenda 1 da regra do pool (cópia do revisor) e da emenda 1 da carta da v0.5.19.
É uma revisão por modelo de linguagem, não um veredito; a adoção é decisão do mantenedor.

Nomes curtos usados abaixo:

- **AB** = `docs/plans/v0.5.19-amendment-review/amendment-blind.md`
- **CA** = `docs/plans/v0.5.19-charter-amendment-1.md`
- **PR** = `docs/plans/v0.5.17-pool-rule.md`
- **CH** = `docs/plans/v0.5.19-charter.md`
- **DE** = `docs/plans/v0.5.19-amendment-review/decision-extracts.md`
- **RM** = `docs/plans/v0.5.19-amendment-review/roadmap-how-phases-work.md`
- Os registros são citados pelo nome do arquivo em `docs/validation/v0.5.19/lock/sources/`.

## Resumo

- **Manifesto:** os 16 arquivos listados (15 em `files`, mais o prompt) conferem em tamanho e
  SHA-256. Nenhum falta e nenhum sobra.
- **Um achado bloqueante (B1):** o limite 1 do §4 de AB não declara duas maneiras pelas quais o
  intervalo pode datar como pós-lock um setor que já era público antes do lock. Corrige-se só com
  texto.
- **Nove achados não bloqueantes (N1 a N9):** sete trazem texto exato de substituição; N3 e N6
  ficam à escolha do mantenedor.
- **Nenhum número, corte, setor candidato, classe, gate ou ordem muda,** e não proponho nenhuma
  fonte de evidência nova.
- **Não verificável a partir do pacote:** o arquivo autoritativo da emenda e seu SHA-256
  `d60a4e01…6c93`, sua identidade byte a byte com a cópia do revisor, a literalidade das citações
  das decisões, e qualquer comportamento do MAST além dos dois controles.

| ID | Onde | Bloqueante | Mudança |
|---|---|---|---|
| B1 | AB 138-143 | sim | Declarar no limite 1 uma resposta zero errada e um casamento tardio de filtro |
| N1 | AB 101 | não | Fixar a ordem das consultas dentro de uma rodada |
| N2 | AB 144-149 | não | Declarar no limite 2 outras rotas públicas para os arquivos |
| N3 | AB 128-129 | não | Sem texto; o mantenedor deve saber que declarações externas ficam excluídas nos dois sentidos |
| N4 | AB 28-29 | não | Acrescentar à lista "known" as declarações de FFI do Setor 110 |
| N5 | AB 163 | não | Fazer o lock fixar um rótulo literal de limites |
| N6 | AB 118-127 | não | Sem texto; uma única requisição falha pode gastar a rodada 3 de 3 |
| N7 | CA 14, 20-21, 41; AB 6 | não | "Segundo parágrafo" não é o mesmo que as linhas 33 a 36 |
| N8 | CA 19-20 | não | Nomear as quatro partes idênticas byte a byte |
| N9 | CA 22 | não | Dizer como se leem as outras menções da carta à revisão 3, e que o lock registra os dois hashes |

## 1. Exatidão

**O texto antigo citado é exato.** As linhas 91-94 de AB, sem o prefixo de citação, são iguais
byte a byte às linhas 33-36 de PR (comparação por script no arquivo de SHA-256 `68347cfe…2f39`). A
linha 32 de PR está em branco e a linha 37 começa com "If the evidence cannot place…". As linhas
131-134 de AB descrevem corretamente as linhas não tocadas (26 a 32, 37 a 41).

**A substituição (AB 98-129) é completa como regra, mas ainda não implementável sem definições do
lock.** Ela enuncia a evidência, suas três partes, as condições sobre (c), o intervalo de datação,
os casos não resolvidos e a condição de apoio. Lida com as linhas 37-41 de PR, não deixa, em
princípio, nenhum desfecho indefinido.

**Termos que um lock ainda teria de definir:**

1. A requisição exata de contagem: serviço, colunas, cada filtro e seu valor, que definem "SPOC
   2-minute light-curve observations" e "the same sector". Os registros usam `Mast.Caom.Filtered`,
   `COUNT_BIG(*)`, `obs_collection` TESS, `dataproduct_type` timeseries, `provenance_name` SPOC,
   `sequence_number` e `t_exptime` 119 a 121 (`caom-zero-count-2026-12-03.json`). O texto da emenda
   não fixa nenhum deles.
2. Contagem "verificada": status HTTP, `status` do corpo "COMPLETE", a forma da linha e da
   paginação, a conversão para inteiro de `Column1` (seu tipo declarado é "string"), e o que
   "raw response" cobre (bytes do corpo; cabeçalhos ou não).
3. "Usable times" e "the lock's registered clock checks": a fonte do relógio, a tolerância, e se a
   comparação em cada borda é estrita ou inclusiva. Os horários das requisições são informados pelo
   próprio runner; um cabeçalho HTTP `Date` guardado seria um segundo relógio.
4. "Rodada": a ordem das duas consultas, a separação máxima entre elas, se uma requisição falha pode
   ser repetida dentro da rodada, como os dois setores compartilham rodadas e commits, e o
   cronograma (início, cadência, fim). A linha 24 de DE diz que a consulta periódica corre "until
   the first non-zero count"; AB não diz quando ela para. Rodadas depois de (c) só poderiam remover
   um setor (AB 114-115), então a parada tem de ser fixada de antemão.
5. "Qualifying" e "last" em (b) (AB 105-106). Há duas leituras: um par zero posterior não empurrado
   faz de um par anterior empurrado o (b), ou deixa o setor não resolvido. As duas são sólidas; o
   lock tem de escolher uma.
6. O status de uma rodada que não é nem par zero nem (c): uma resposta falha ou não verificada, ou
   `PUBLIC` zero com a sem filtro acima de zero. AB 113-114 ("missing, ambiguous or
   contradictory") não diz se uma rodada assim entre (b) e (c) deixa o setor não resolvido.
7. "Committed" e "pushed": descendência do commit do lock, e qual execução de push de `ci.yml` conta
   se um commit tiver várias.
8. "Before the lock" em (a): por ancestralidade de commits ou por tempo, e se (a) precisa estar
   empurrado.
9. "By the release cutoff" (AB 108, 109): inclusivo ou não. A linha 24 de DE diz "at or before".
10. Quais registros contam para AB 114-115 ("any verified count above zero … that precedes a zero
    pair"): se os registros exploratórios anteriores ao lock entram.
11. A consulta de apoio: endpoint, tabela, ADQL exato, formato, "whole answer", a conversão de MJD e
    sua precisão, e "at the release cutoff, within the lock's capture window". A consulta de
    controle usou `dbo.obspointing` (`tobs-evidence-2026-12-04.json`, `runner_release_query`).
12. A definição literal de "publicly available" e o rótulo literal dos limites (N5).

**N1 (não bloqueante): a ordem das consultas dentro de uma rodada não está fixada.** AB 107-109
exige que a contagem sem filtro de (c) seja pelo menos a contagem `PUBLIC`. Durante uma ingestão as
contagens crescem: o Setor 109 respondeu `PUBLIC` 6.032 às 18:53:27Z e sem filtro 6.043 três
segundos depois (`caom-zero-count-2026-12-03.json`). Se a consulta sem filtro rodasse primeiro, um
setor em crescimento poderia falhar essa verificação, e AB 112-114 o deixaria então não resolvido
para sempre. Isso pode perder um setor; não pode admitir um.

- Arquivo e linha: AB linha 101 (dentro do bloco "change", portanto no arquivo autoritativo e na
  cópia).
- Old: `API, one query with the `dataRights` filter `PUBLIC` and one without it, for the same sector's`
- New: `API, one query with the `dataRights` filter `PUBLIC` and then one without it, for the same sector's`

## 2. Alcance

**Nada do que a pergunta lista é afrouxado:**

- A ausência no índice continua (AB 98, 128).
- O limite de só metadados antes do lock continua (PR 29-31), e AB 117 acrescenta que nenhum
  produto, lista de alvos ou curva de luz é aberto para montar o intervalo.
- "Unresolved" e a decisão no corte continuam (PR 37-41), e AB acrescenta mais casos não
  resolvidos.
- Setores candidatos e cortes não mudam e conferem com a linha 28 de DE.
- §§3 a 5 e todos os números ficam intocados.
- "Strictly after the lock" vira "after the lock commit's push", que não é anterior ao lock.

**Duas mudanças vão além da fonte da evidência. As duas estão declaradas ou decididas:**

- **O que é datado muda.** PR 35 ("The evidence must date the product release itself") é removida.
  O intervalo data a visibilidade das linhas de metadados para a API. AB 116-117 define isso e o
  limite 2 o declara; segue a linha 24 de DE.
- **N3 (não bloqueante, sem texto proposto): declarações externas ficam excluídas nos dois
  sentidos.** AB 128-129 diz que uma nota de release, a página de holdings e o Last-Modified de um
  script em lote "are not evidence". Na revisão 3, evidência datada do MAST ou do TESS decidia a
  elegibilidade. Na substituição, uma declaração datada do MAST que situasse um release antes do
  lock não tornaria o setor não resolvido. Não proponho texto, porque fazer tal declaração contar
  contra um setor acrescentaria uma fonte de evidência, e esta revisão não pode escolher isso. O
  mantenedor deve adotar sabendo disso.

**Fidelidade aos requisitos citados:**

- Linha 24 de DE (ELIG item 1): atendida, e mais estrita. Exige-se um par zero em vez de uma
  contagem zero; (b) tem de estar empurrado antes de (c) ser requisitado; (c) não pode ser
  substituído.
- Linha 42 de DE (AMENDPREP item 2): atendida. Primeiro `PUBLIC` não zero verificado, qualquer que
  seja o companheiro (AB 106-107, 112-113); retenção das respostas brutas (AB 102-103);
  `t_obs_release` estritamente depois do push do lock como condição de apoio exigida (AB 118-127);
  retirada como limite declarado (AB 138-143).
- Linha 34 de DE (SOURCE item 2): "citing every earlier attempt" é atendido na cópia pelos cinco
  métodos do §2 de AB e pela referência ao §2 de CH. Não posso verificar as citações de revisões e
  decisões anteriores no arquivo autoritativo.
- (a) é generalizado de "the pre-lock zero counts already committed" para qualquer par zero
  commitado antes do lock. O registro commitado se qualifica para os Setores 110 e 111: guarda
  requisições, URL, horários de requisição e conclusão e respostas brutas, e cada `response_text`
  guardado tem o hash do seu `response_sha256` (conferido por script).

## 3. Solidez

**Não público até o corte: nenhum caminho encontrado.** (c) exige uma contagem `PUBLIC` verificada
acima de zero concluída até o corte, e um push testemunhado pelo `created_at` do GitHub até o
corte. A segunda testemunha não depende do relógio do runner. A lacuna que resta é o limite 2:
linhas podem ser listadas antes de os arquivos estarem acessíveis.

**Público antes do lock: existem três caminhos.** Cada um precisa de um par zero depois do push do
lock e de um `t_obs_release` mais antigo depois do push.

1. Retirada e nova listagem. Declarado no limite 1.
2. **B1 (bloqueante): uma resposta zero errada.** A API responde zero em (b) enquanto as linhas
   existem (resposta defasada, em cache ou com falha). Não declarado.
3. **B1 (bloqueante): um casamento tardio de filtro.** Linhas carregadas antes do lock só passam a
   casar com os filtros da requisição depois (por exemplo, um valor de metadado corrigido depois do
   lock). Não declarado.

Os caminhos 2 e 3 têm a mesma estrutura do limite 1 e são barrados pela condição de apoio sob a
mesma ressalva: o MAST manter um `t_obs_release` igual ou anterior ao push. Nos dois controles a
data nominal precede a primeira carga de plano em 19,7 e 43,9 horas
(`tobs-evidence-2026-12-04.json`), então um setor carregado antes do lock normalmente carregaria uma
data anterior. Os registros não mostram que isso sempre vale. B1 é bloqueante porque, deixado como
está, um painel poderia ser admitido por um caminho que os limites carregados não nomeiam.

- Arquivo e linhas: AB 138-143 (dentro do bloco "change", portanto nos dois arquivos).
- Old e New: ver o original (`answer.md`, linhas 99-122); valem literalmente.

**N2 (não bloqueante): o limite 2 não nomeia o sentido que importa.** Os arquivos poderiam estar
acessíveis por outra rota pública antes de a API listar suas linhas. A definição adotada (linha 24
de DE) põe isso fora de "publicly available", então a regra emendada não o exclui, mas os
resultados posteriores devem carregá-lo. Os registros dão uma observação relevante: nos dois
controles o Last-Modified do script em lote segue a última carga de plano registrada por cerca de 8
minutos (Setor 107) e 2 minutos (Setor 108), se `recordcreated` estiver em UTC. Eles não podem
estabelecer quando os próprios arquivos ficaram acessíveis.

- Arquivo e linhas: AB 148-149 (os dois arquivos).
- Old e New: ver o original (`answer.md`, linhas 127-141).

**Exatidão dos outros limites.** Os limites 3 a 6 estão corretos. As "about 20 and 44 hours" do
limite 2 conferem com o registro. O limite 4 está certo em que os controles não limitam a perda. Na
prática, significa que um setor cuja data nominal caia no push do lock ou antes dele se perde mesmo
que suas linhas apareçam até cerca de dois dias depois.

**Fatos que os registros não podem estabelecer:**

- o fuso horário de `recordcreated` e a convenção de `t_obs_release` (AB o lê como UTC; se fosse
  meia-noite do horário do leste dos EUA, a leitura feita é a mais estrita);
- se a API anônima lista linhas não públicas (a diferença de 11 linhas no Setor 109 pode ser
  crescimento da ingestão entre as duas consultas);
- se o MAST alguma vez reescreve `t_obs_release`, retira um setor ou guarda contagens em cache.

**N5 (não bloqueante): os limites não têm rótulo literal.** AB 163 e CA 22 dizem que resultados
posteriores "carry" os limites. A convenção do projeto é um rótulo literal (RM 32-36, CH 7-14).
Seis parágrafos não podem ser carregados literalmente.

- Arquivo e linha: AB 163 (os dois arquivos).
- Old: `Every later result that uses a panel admitted under this amendment carries these limits.`
- New: `Every later result that uses a panel admitted under this amendment carries these limits. The lock fixes one literal label for them.`

**N6 (não bloqueante, sem texto proposto): uma requisição falha pode gastar a rodada 3 de 3.** AB
119 permite "one" consulta de apoio, e AB 126-127 faz uma resposta falha deixar o setor não
resolvido. AB 112-114 faz o mesmo com um companheiro falho de (c). Há registro de timeout de leitura
exatamente nesse tipo de requisição (`tobs-evidence-2026-12-04.json`, Setor 108 `PUBLIC`). Isso é
conservador quanto à solidez e só pode perder um setor, mas, por CH 79-84, a perda é `INCONCLUSIVE`
e encerra a última rodada da #224. Permitir repetir uma requisição que não devolveu resposta
inteira mudaria a regra, então é escolha do mantenedor antes da adoção, não um detalhe do lock.

## 4. Declaração

**A lista "known" está correta frente aos registros.** Conferido por script ou por leitura:

- os horários de captura 15:40:42Z a 15:41:15Z e 18:53:18Z a 18:53:33Z;
- as datas dos Setores 110 e 111;
- 25 scripts em lote com defasagens de 12 a 45 dias (recalculadas), e HTTP 404 para os Setores 109
  a 112;
- contagens 13.000, 10.802 e zero para 109 a 112 às 15:41Z, e 6.032 e 6.043 para o Setor 109 às
  18:53Z;
- MJD 61314 = 2026-10-01 e 61355 = 2026-11-11; os limites de teste 61350 e 61400 = 2026-11-06 e
  2026-12-26;
- as primeiras cargas de plano 2026-10-01 19:39:33 e 2026-11-12 19:51:56;
- nenhum `obs_release_date` ou `data_rights` entre as 31 colunas de `ivoa.obscore`;
- o timeout do `PUBLIC` do Setor 108.

Os oito registros estão listados. Os itens 1 a 5 do §2 de AB conferem com os registros. Nenhum
registro contém um TIC, uma lista de alvos ou uma curva de luz.

**Não declarado, e relevante para os Setores 110 ou 111:**

- **N4 (não bloqueante): os dados FFI do Setor 110 já são públicos.** A página de holdings diz que
  os releases antecipados dos FFIs de "Sector 110 - Orbit 2, Part b" foram "likely" em 01 Dec 2026
  (`cutoff-evidence-2026-12-03.json`). Em 2026-12-04 00:46Z ela os mostra "COMPLETED", o TESSCut
  "through Sector 110 - Orbit 2, Part b", e a ingestão do Setor 109 "IN PROGRESS"
  (`drn-evidence-2026-12-04.json`). Não são curvas de luz SPOC de 2 minutos, então o §2 de PR não é
  tocado, mas o fato diz respeito ao Setor 110 e está nos registros entregues.
  - Arquivo e linhas: AB 28-29 (dentro do bloco "known", portanto nos dois arquivos).
  - Old e New: ver o original (`answer.md`, linhas 178-192).
- **A data que as defasagens implicam não está dita.** Doze a 45 dias depois do fim de cada setor
  dá 2026-12-08 a 2027-01-10 para o Setor 110 e 2027-01-03 a 2027-02-05 para o Setor 111. O próprio
  Setor 109 levou 33 dias. Assim, o Setor 110 pode ficar público dias depois da data da redação, e
  se perde se isso preceder o push do lock (ou se sua data nominal preceder: limite 4). O limite de
  45 dias do Setor 111 cai dois dias antes do corte de release. É uma inferência a partir de números
  declarados, não um dado novo. Nenhuma mudança de texto é pedida.
- **A página de holdings anunciou com antecedência a data de ingestão do Setor 109, e as contagens
  ficaram positivas nessa data.** Uma única ocasião. Não é evidência pela regra.
- **Os Setores 108 e 109 são públicos mas não constam do índice de notas de release** (mesmo hash
  do índice nas duas capturas). Isso confirma que a ausência no índice é fraca, o que AB 128 já
  diz.

**"A rule change made with no #224 data known."** A frase sem qualificação da linha 34 de DE não
seria exata: os resultados anteriores da #224 são conhecidos. Os dois textos a qualificam
corretamente: AB 13 ("of this measurement"), AB 52 e CA 29-34. Com essa qualificação, a afirmação é
coerente com tudo o que foi entregue. Não posso verificar as negativas (nenhuma lista de alvos
aberta, nenhuma contagem pós-lock) além da ausência desse conteúdo nos registros.

**Uma captura perdida.** AB 49-51 declara que uma captura anterior de
`tobs-evidence-2026-12-04.json` foi sobrescrita. Nada material se perdeu: a contagem `PUBLIC` de
10.802 do Setor 108 está em dois outros registros. Se o log append-only ou o log de errata da fase
ainda não o registra, deveria (`CLAUDE.md` linhas 128-130).

## 5. Coerência e a emenda da carta

**Coerente com a carta.**

- §1 e §3 de CH: o arquivo congelado não é editado e seu hash continua válido como base.
- §5 de CH: nada permite uma segunda tentativa. (c) não pode ser substituído, a consulta de apoio é
  única, e nenhum setor elegível até o corte continua `INCONCLUSIVE`.
- §8 de CH: o orçamento do Codex sobe de 20 para 30 com o resto inalterado, como pede a linha 46 de
  DE.

**Coerente com o `CLAUDE.md` e com "How phases work".**

- A ordem da pré-registração é mantida: a regra muda antes de qualquer lock, seed ou dado.
- Consultas só de contagem e agregadas não leem dados ocultos.
- Nenhum limiar, alvo ou veredito muda; nenhum veredito anterior muda.
- O push de cada rodada pode cumprir as condições de prova de ordem (`CI: order-proof`, um único
  commit, nenhum caminho de código).
- A forma da emenda cumpre o item 1 do Process diet 2: datada, diz o que era conhecido, aprovada
  pelo SHA do commit antes do trabalho que cobre.
- RM 64-69: esta revisão é a revisão cega do parágrafo alterado antes do primeiro lock que o usa.
- O "fresh confirmation set" da regra de avanço continua apoiado em o Refute não abrir nenhum
  produto antes do lock, o que a emenda mantém.
- As rodadas repetidas de contagem devem ser registradas no lock como o procedimento, para que
  nenhuma rodada seja lida como reexecução (`CLAUDE.md` linhas 119-124).

**A emenda 1 da carta faz o que a linha 46 de DE pede:** substituição condicional para esta fase,
o orçamento do Codex, a declaração do que era conhecido, e aprovação pelo SHA depois desta revisão.
Restam três pontos de redação.

- **N7 (não bloqueante): "the second paragraph" não são as linhas 33 a 36.** O segundo parágrafo
  do §2 de PR vai da linha 33 à 41 (não há linha em branco depois da 36). "That paragraph only"
  poderia ser lido como substituindo as linhas 37 a 41, que AB 131-132 diz que ficam. Os números de
  linha prevalecem, por isso classifico como não bloqueante. Textos Old e New: ver o original
  (`answer.md`, linhas 224-227).
- **N8 (não bloqueante): a afirmação de identidade é mais estreita que a da própria emenda.** CA
  19-20 nomeia §3 e §4, enquanto CA 32 se apoia na lista "known". Textos: ver o original
  (`answer.md`, linha 229).
- **N9 (não bloqueante): a carta ainda nomeia "revision 3" nos §§1, 3 e 6, e o lock não é
  instruído a vincular os dois arquivos.** Texto: ver o original (`answer.md`, linha 231).

**O que a adoção precisa além dos dois textos:**

1. Aplicar as mudanças aceitas literalmente no arquivo autoritativo e na cópia (B1, N1, N2, N4 e N5
   ficam dentro dos blocos idênticos), e o Codex confirmar que nada mais mudou.
2. Recalcular os dois SHA-256 e atualizar as linhas 17 e 19 de CA. Os valores atuais deixarão de
   conferir, e o próprio hash de CA muda com eles.
3. Reconferir a identidade byte a byte das quatro partes.
4. Registrar a adoção da emenda da regra do pool e a aprovação da emenda da carta como duas
   aprovações explícitas, cada uma citando um SHA de commit (`CLAUDE.md` linhas 106-107). Se o
   texto alterado precisa de nova revisão é decisão do mantenedor; a autorização citada na linha 34
   de DE cobre uma.
5. Ligar a emenda da carta onde a carta é ligada a partir da seção da fase no ROADMAP.
6. No lock: a definição de "publicly available", o rótulo dos limites, os dois hashes e cada termo
   da lista da pergunta 1.

**Não verificável aqui:** se mais de 20 rodadas do Codex já foram usadas antes de a mudança de
orçamento ser aprovada; os fatos de status da fase de DE 13-18; que as cláusulas de decisão citadas
são literais; que o `CLAUDE.md` e o trecho do ROADMAP estão atualizados.

## Arquivos lidos e SHA-256 conferidos

Todos os tamanhos e hashes foram calculados e conferem com o `MANIFEST.json`. A tabela está no
original (`answer.md`, linhas 244-267), sem tradução.

Dois valores citados no pacote não puderam ser conferidos, porque seus arquivos não foram
entregues: o hash do ROADMAP.md `33437482…cc5a` no `roadmap_excerpt` do manifesto, e o hash da
emenda autoritativa `d60a4e01…6c93` na linha 17 de CA.

Nada mais foi lido, não se usou internet, e nenhum arquivo do pacote foi criado ou alterado.
Pequenos scripts de conferência rodaram numa pasta de rascunho fora do pacote.
