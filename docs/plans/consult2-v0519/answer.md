Verdict: CONTINUE_OTHER

**Resumo.** Conselho exploratório, não é veredito. A ideia do catch-all é boa, mas não como foi escrita. Três pontos a derrubam: (1) a busca binária de 4 bytes sobre todo o acervo esvazia o frame (sobram menos de 3 % dos TICs, provavelmente menos de 1 %); (2) rodar "no momento do frame" sobre cerca de 251 mil arquivos vivos faz qualquer arquivo alterado em dois meses tornar o frame inteiro inelegível, e ainda exige mexer no runner já aprovado; (3) o acervo real não tem 8 GB: o rascunho lista mais 27,5 GB não lidos no Drive (24,4 GB são casos `.rpc` em float64) e 3,3 GB em `.cache/`. Recomendo continuar com um catch-all **invertido e feito no lock**: extrair uma vez o conjunto de todos os inteiros presentes nas codificações travadas, congelá-lo com hash e contagem, sem busca crua de 4 bytes. Antes de gastar qualquer rodada do Codex, uma sondagem barata mede o tamanho desse conjunto. Se a sondagem ou até três rodadas do Codex não fecharem, encerrar com `not run`.

## 1. Solidez

**Atende ao §4.1?** Só como limite declarado, não como prova. O §4.1 pede que "every gap can be ruled out for that TIC". O catch-all descarta a lacuna apenas se o TIC, caso esteja no arquivo, estiver em uma das codificações buscadas. Isso é um registro `bounded` com evidência, nunca `superset`. A suficiência continua sendo julgamento do mantenedor na aprovação do lock (rascunho do protocolo, §5). Duas frases da regra pesam contra a versão proposta: o cabeçalho do §4 diz "each list frozen, hashed and counted in the lock", e uma avaliação por TIC no momento do frame não deixa lista contada no lock. Feito no lock, o catch-all é só a regra que o rascunho já usa para JSON que não parseia ("every run of digits"), estendida a todos os arquivos. Não vejo mudança de regra nisso.

**O que ele ainda perde, e o que é plausível neste projeto:**

- **float64 e notação exponencial (plausível, incluir).** `np.loadtxt` devolve float64 por padrão (verifiquei localmente, NumPy 2.5.3) e `np.savetxt` grava `'%.18e'` por padrão: o TIC 123456789 vira `1.234567890000000000e+08`, que a busca por dígitos não acha. O acervo tem `.npy`, `.npz`, `.pkl` e os `.rpc` com arrays `<f8` e `<i8`. Incluir float64 LE e BE (8 bytes, risco de acerto ao acaso desprezível) e uma regra para mantissa com expoente.
- **Preenchimento com zeros em outra largura (plausível).** A proposta só cobre decimal puro e 16 dígitos. Trocar por: sequência maximal de dígitos ASCII, zeros à esquerda removidos, comparação numérica. Cobre qualquer largura.
- **int32 em NumPy, pickle e FITS (plausível).** Pickle grava inteiros abaixo de 2^31 como `BININT`, 4 bytes little-endian (verifiquei localmente). Campo `<i4` de array estruturado e coluna FITS `J` também são 4 bytes. Ver a resposta 2 para o tratamento.
- **Base64 (possível).** Há 2 arquivos `.b64` e o próprio projeto guarda respostas em base64 dentro de JSON. Tratar sequências base64 longas como uma camada de contêiner.
- **Pacotes Git e objetos soltos (certo).** O conteúdo é deflacionado e pode ser delta de outro objeto; busca crua não acha nada. Sim, o histórico deve ser buscado como objetos desempacotados.
- **PDF e imagens.** Escapes octais, texto partido em arrays `TJ`, fontes com codificação própria e pixels de gráficos ficam de fora. Limite declarado, como o `images-and-fonts` atual.
- **Parquet, Feather, ORC, HDF5, `.mat`, SQLite.** Parquet tem dicionário e `DELTA_BINARY_PACKED`; SQLite guarda inteiros em 1, 2, 3, 4, 6 ou 8 bytes big-endian (um TIC abaixo de 2^23 ocupa 3 bytes). O rascunho achou 23 `.parquet` (74 kB), 4 `.feather`, 7 `.hdf5` (14 kB), 16 `.orc` e 777 `.mat`, todos em `.cache/` e minúsculos, com cara de dados de teste de pacotes instalados. Não vi SQLite, zstd, 7z nem rar na lista de sufixos. Limite declarado por formato, com a contagem.
- **Hexadecimal, BCD, números partidos entre linhas ou células, separador de milhar:** improváveis para identificadores aqui. Declarar.
- **Não coberto por nenhuma busca:** os 75 arquivos de segredo nunca abertos e, mais importante, fontes que a lista não enumera (comentários de issues, artefatos de CI, discos das VMs). O catch-all não responde a isso.

**O que o lock precisa fixar:**

1. Manifesto: caminho canônico, tamanho e SHA-256 de cada arquivo, calculados **na mesma leitura** que extrai (nada de retomada por mtime). Segredos entram só por nome e tamanho. O manifesto passa de 5 MB: fica fora do git, com o SHA-256 no lock.
2. Contêineres por **magic**, não por sufixo: zip (inclui npz, whl, pth), gzip, bz2, xz, tar, zlib de PDF, objetos Git. Tudo da biblioteca padrão.
3. Profundidade máxima (sugiro 8), teto de expansão por membro e total, e a regra de pedaços com sobreposição para arquivos grandes.
4. As codificações e a regra de fronteira (acima).
5. "Não descompacta" = formato reconhecido sem leitor (zstd, 7z, rar, snappy, membro cifrado), erro no meio do fluxo ou teto atingido. Busca-se o que saiu, registra-se `partial`, e o arquivo precisa de um limite declarado com evidência; sem ele, o build do lock para.
6. Git: `git cat-file --batch-all-objects` em cada repositório (commits, árvores, tags e blobs, inclusive inalcançáveis), deduplicado por ID. Packs e bundles avulsos são indexados em um repositório temporário em `.cache/`; se falhar, vale o item 5. Antes de pedir um blob, checar **todos** os nomes dele nas árvores contra a regra de segredos.

## 2. Risco de esvaziar o frame

**N.** A página do Setor 56 diz que 13.000 alvos foram selecionados em 2 minutos; os registros do repositório dão 13.000 (S107) e 10.802 (S108). Estimo 11 a 13 mil por setor, até cerca de 24 mil brutos com dois setores, antes das exclusões.

**4 bytes.** Em bytes de alta entropia, cada janela de 4 bytes bate com um TIC dado com probabilidade 2^-32. Com dois endianness e janelas desalinhadas, os acertos esperados por TIC são λ = 2B/2^32, ou 0,47 por GB.

| Bytes de alta entropia | λ | TICs que sobrevivem |
|---|---|---|
| 8 GB | 3,7 | 2,4 % |
| cerca de 12 GB (só os `.rpc` em float64 dão uns 9 GB efetivos) | 5,6 | 0,4 % |
| 0,5 GB | 0,23 | 79 % |
| 0,2 GB | 0,09 | 91 % |

Com N = 12 mil sobram entre 45 e 290 TICs; com 24 mil, entre 90 e 580. O charter (§7) estima cerca de 220 TICs utilizáveis para 100 estrelas quietas. **Sim, esvazia abaixo do que o Path 2 precisa.** "Só alinhado" corta λ por 4, ainda perde mais da metade e não tem definição dentro de contêineres.

**Recomendação com número.** Nenhuma busca crua de 4 bytes sobre o acervo. Buscar 4 bytes (LE e BE, sem alinhamento) **apenas** dentro de arquivos ou membros cujo magic é NumPy ou pickle, e ler colunas inteiras de tabelas FITS pelo leitor de formato. Fixar no lock o total B4 desses bytes com teto de **0,5 GB** (perda esperada ao acaso de no máximo 21 %). O rascunho sugere uns 0,2 GB (perda perto de 9 %). Inteiros e floats de 8 bytes podem ser buscados em tudo: cerca de 10^-8 acertos ao acaso por TIC em 40 GB.

**Decimal também custa.** Toda sequência de dígitos conta, inclusive pedaços de hashes hexadecimais e de números com ponto. A perda para um TIC de d dígitos é cerca de M_d / (9 x 10^(d-1)), com M_d o número de sequências distintas desse tamanho. Não medi M_d. Só as 657 lacunas de JSON e JSONL já dão 218 mil inteiros. Com 10^7 sequências distintas de 9 dígitos a perda seria perto de 1 %; de 8 dígitos, perto de 10 %; TICs de 7 dígitos ou menos podem sumir quase todos. Isso não esvazia o frame, mas enviesa para TICs altos: limite a declarar.

## 3. Viabilidade e custo

**Desenho.** Não buscar por TIC (N padrões sobre 40 GB não fecha). Inverter: um passe por arquivo, em `ProcessPoolExecutor` com 10 processos nos processadores 8 a 31, prioridade abaixo do normal.

1. Ler em blocos, atualizar o SHA-256, gerar as camadas (cru e descompactado).
2. Em cada camada, com NumPy: máscara de dígitos, fronteiras por `diff`, conversão vetorizada das sequências com até 10 dígitos significativos; o mesmo nos planos UTF-16; janelas de 8 bytes com os bytes altos zerados (int64) ou com expoente de inteiro (float64).
3. `np.unique` por arquivo, um registro de resultado por SHA-256 (isso é a retomada), fusão final em um arquivo ordenado, com hash e contagem.

**Custo (estimativa, não medida).** Cerca de 39 GB crus mais 5 a 10 GB de camadas e objetos Git. A 20 a 40 MB/s por processo: 1 a 3 CPU-h. Relógio de 1 a 4 horas, dominado pela leitura do Drive (a varredura anterior somou 7.160 s de parede nos shards para 4,8 GB). Cabe no teto de exploração de 5 CPU-h.

**O problema real é o tamanho do conjunto.** Com 10^7 a 10^8 inteiros ele não cabe em registros JSON no git, e o `runner19.exposure_exclusions` lê os TICs do commit do lock. Ou o conjunto cabe (com a exceção E10 ampliada), ou o runner ganha uma leitura de arquivo externo por SHA-256, o que reabre a revisão de um runner que a rodada 18 aprovou. Só a sondagem diz qual dos dois.

## 4. Os oito achados da rodada 20

| # | Com o catch-all | Defeito real? |
|---|---|---|
| 1. Retomada e cobertura velha | **Continua essencial.** O desenho novo o resolve se usar identidade por conteúdo e um único resultado para inventário e disposições. | Sim: pode admitir estrela exposta; a pasta de estado frouxa permite reaproveitar um build antigo. |
| 2. Leitores de formato | **Respondido** para UTF-16, pickle profundo e inteiros longos; NumPy `<i4` só com a regra de 4 bytes da resposta 2. Escape octal de PDF vira limite declarado. | Deixa de ser, com esses dois resíduos. |
| 3. FITS nomeado sem lacuna | **Respondido de fato:** o TIC do cabeçalho é decimal ASCII. Discordo em parte do assessor: só segue real se o código antigo continuar decidindo. Corrigir é uma linha. | Hoje sim; com o catch-all, inofensivo. |
| 4. Git e Zenodo | **Metade.** Git: respondido por objetos desempacotados e busca por conteúdo. A descoberta de IDs do Zenodo só em `HEAD` não é respondida. | A parte do Zenodo sim (fonte omitida). Pequena: extrair `zenodo.<id>` no mesmo passe. |
| 5. Regra de não abrir | **Essencial, e fica mais aguda:** ler todos os bytes exige um único leitor guardado. | Sim, mas de outra natureza: viola a regra do mantenedor, não admite estrela. |
| 6. Origem de pacotes | **Respondido:** arquivos de pacote são buscados como qualquer outro. O resto (fixtures em Parquet, HDF5, ORC) é o limite "só RECORD local" que o próprio Codex oferece. | Vira limite declarado. |
| 7. Aspas no catálogo de EBs | Não tem relação. **Essencial.** `strict=True` e dois testes. | Sim: pode admitir uma binária catalogada. |
| 8. `verify` aceita lock vazio | Não tem relação. **Essencial.** | Sim: entrada trocada ou omitida passa sem checagem; pode admitir estrela e perder registro. |

A alegação do assessor fica: 2 e 6 sim, 4 pela metade, 3 também some, e 1, 5, 7 e 8 permanecem. O catch-all abre superfícies novas (manifesto, descompactação, armazenamento do conjunto) que o Codex vai olhar do zero.

## 5. Continuar ou parar

**Custo até aqui (dos registros).** Desde a revisão de congelamento: 9 blocos (DF a DN) e 20 rodadas do Codex sobre o lock (orçamento 6 a 25), entre 2026-12-03 e 2026-12-04. Restam 5 rodadas.

**Tendência.** Achados bloqueantes por rodada: 7, 6, 8, 7, 7, 4, 2, 4, 4, 3, 6, 2, 4, 4, 3, 2, 4, 0, 7, 8. Cada tema novo recomeça perto de 7. A evidência de elegibilidade não convergiu em 10 rodadas e terminou em emenda de regra. O runner levou 8 rodadas até zero. O tema atual foi de 7 para 8. Pela taxa histórica, três rodadas para um desenho novo é menos provável do que provável. O que joga a favor: o desenho invertido troca cerca de 2.000 linhas de leitores por algumas centenas. É julgamento meu.

**Janela.** O Setor 110 terminou em 2026-11-26. Pelos registros, os scripts em lote saem 12 a 45 dias após o fim: entre 2026-12-08 e 2027-01-10. O lock precisa vir antes. Perdido o S110, resta o S111 (fim em 2026-12-22, liberação estimada entre 2027-01-03 e 2027-02-05, corte em 2027-02-07): um setor só, margem curta.

**O que um resultado estabelece.** Aprovação: F1 passa os portões da v0.5.17 em 100 estrelas quietas, redigido como L6 manda, com o portão vermelho como piso (L7), F1 avaliando cerca de 46 % das estrelas, com o rótulo de limites. Falha: #224 não atendida, F1 fora de dados reais. `INCONCLUSIVE`: mesmo custo formal, sem informação sobre F1.

**As opções.**

- **(B) Parar agora.** Gasta a rodada 3 de 3 com certeza. Um (A) que falhe gasta a mesma coisa. Parar só poupa esforço. O que já foi gasto não deve entrar na conta.
- **(A) como proposto.** Não recomendo, pelos três defeitos do resumo.
- **(C) Pausar.** Custa pouco, mas o lock tem de preceder a liberação do setor; pausar além de poucos dias troca o S110 pelo S111.
- **(C) Estreitar as fontes.** O §4.1 fala em "permitted ledgers, manifests, run logs and other permitted ID records", não em todo byte do disco. É legítimo declarar, com evidência, que ambientes virtuais e clones de terceiros não são registros de exposição. Mas LOCKPREP item 4 já fixou que lacuna nunca é presumida inofensiva; reabrir isso custa mais do que a sondagem.

**Recomendação única.** Continuar com o catch-all invertido, no lock, sem 4 bytes crus, precedido de uma sondagem com regra de decisão escrita antes. No máximo três rodadas do Codex; sem `APPROVABLE` na terceira, encerrar com `not run`.

**Menor próximo passo.** Um comentário do mantenedor autorizando uma sondagem exploratória (pergunta e escolhas registradas antes, até 3 CPU-h): um script de poucas centenas de linhas, com o leitor guardado, sobre as mesmas raízes. Ele consulta zero TICs e relata apenas: bytes por formato e por contêiner, M_d por número de dígitos, tamanho do conjunto de 8 bytes, B4, arquivos que não descompactam, tempo e CPU. Regra fixada antes: seguir se B4 for de até 0,5 GB, se a perda projetada para TICs de 9 dígitos for de até 20 % e se o conjunto couber sem mudar o runner (ou o mantenedor aceitar essa mudança por escrito). Caso contrário, (B).

## O que não pude verificar

- Nenhum arquivo do Drive ou de `.cache/`: entropia real, M_d, B4 e o tamanho do conjunto são estimativas.
- A sobreposição entre os 875.432 TICs já excluídos e os setores 110 e 111 (não abri lista de alvos).
- Se os TICs passam de 2^31 e o número máximo de dígitos.
- Se `shard_wall_s` é soma ou relógio, portanto a velocidade real do Drive.
- CI do commit `9387ab5f` e o uso atual do teto de exploração.
- Fontes de exposição fora das quatro listadas.
- Não li as respostas das rodadas 1 a 18; usei a tabela do README.
- Não usei literatura sobre custo afundado; o argumento da resposta 5 é só a simetria de custo entre (B) e um (A) que falhe.

## Fontes (lidas em 2026-12-04)

- Setor 56, 13.000 alvos de 2 minutos: https://heasarc.gsfc.nasa.gov/docs/tess/sector56_summary.html
- Missão estendida, "approximately 20,000 targets per sector": https://heasarc.gsfc.nasa.gov/docs/tess/the-tess-extended-mission.html
- Formato de pack do Git (dados deflacionados, deltas sobre objeto base): https://git-scm.com/docs/gitformat-pack
- Codificações do Parquet (PLAIN little-endian, RLE_DICTIONARY, DELTA_BINARY_PACKED): https://parquet.apache.org/docs/file-format/data-pages/encodings/
- Formato do SQLite (inteiros big-endian de 1, 2, 3, 4, 6 e 8 bytes): https://www.sqlite.org/fileformat.html
- `numpy.savetxt`, `fmt='%.18e'`: https://numpy.org/doc/stable/reference/generated/numpy.savetxt.html
- Verificado localmente, sem URL: `pickle.dumps(123456789, protocol=4)` usa `BININT`; `np.loadtxt` devolve float64.
- Do checkout `8e445e2a`: `docs/validation/v0.5.19/lock/draft/scan-draft.json`, `lock/protocol-draft.md` §§4, 5 e 10, `codex-lock/README.md` e `answer-r20.md`, `docs/plans/v0.5.17-pool-rule.md`, `v0.5.19-charter.md`, `v0.5.19-pool-rule-amendment-1.md`, `v0.5.19-freeze-review/answer.md`, `tools/runner19.py` (`exposure_exclusions`), `lock/tools/gap_superset.py` (`rpc_tics`), `ROADMAP.md`.
