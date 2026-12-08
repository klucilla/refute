VEREDITO: o núcleo (lock, hash, veredito, cobertura zero) e o release 0.5.20 estão sólidos; o risco está no volume de código de fase fora do `src/`, numa suíte que não rodei aqui e em promessas de reprodução e instalação mais largas que o que o código entrega.

Não achei P0 no meu escopo.

## Achados

**P1-1. "Um comando" não vale para quem chega de fora.**
- `pyproject.toml` fixa `required-version = "==0.12.24"`. Com uv 0.11.32, `uv sync --frozen` parou com "Required uv version `==0.12.24` does not match" (reproduzido em cópia em `/tmp`).
- O ZIP do `main` que o README manda baixar tem 89,4 MB (`git archive`); o demo precisa de 0,85 MB.
- O wheel do PyPI ainda não tem as quatro páginas (o próprio README diz).
- O CI não tem macOS (allowlist em `ci.yml`: só ubuntu-24.04 e windows-2025), mas o README dá instruções para Mac.
- Importa porque o critério 4 da v0.5.21 depende exatamente desse caminho.

**P1-2. `refute replicate` não é o caminho de replicação de artigos, e a próxima fase é um replicate com código de terceiros.**
- No pack `ml`, todos os papéis levantam `NotImplementedError` (`src/refute/packs/ml/__init__.py:27-76`); o artigo roda por `refute.packs.ml.production` na VM.
- Essa entrada lê `--claim` e executa sem exigir lock verificado (`production.py:1405-1433`). É o item A3 do #59 (comentário 6385382082), ainda aberto.
- Não existe pack para Gaia.

**P1-3. A reprodução entre máquinas não está demonstrada.**
- #212 segue aberto: os picos do BLS trocam de ordem entre máquinas, e `check-dossier --against` exige 1e-6.
- #213: claims antigos são reinterpretados com defaults novos.
- #170: o hash de código só existe num checkout (`core/codehash.py:46-60`), então `pip install refute` não consegue fazer `lock` nem `verify`.
- O README afirma "Reproducible" sem esses limites.

**P1-4. O código de fase é maior que o motor e dita o custo do CI.**
- Python versionado: `src` 47.766 linhas (129 arquivos), `tests` 75.133 (254 arquivos, 3.580 funções de teste), `docs/` 152.946 (611 arquivos, ferramentas de fase), `calibration` 13.609.
- 125 arquivos de teste referenciam `docs/`; 49 não importam `refute` (heurística por regex).
- 36 módulos (12.441 linhas) de `src` não são alcançáveis a partir da CLI nem dos entry points (análise estática de imports); entre eles `calib05/`, `calib051/` e quase todo o pack `ml`.
- Um push "fast" custou 20 jobs, 297 job-minutos e 37 min de relógio (run 47686906196); o nightly, 35 jobs e cerca de 600 job-minutos (run 47904637981).

**P1-5. O verificador de lanes está dormente, mas o `CLAUDE.md` o descreve como regra.**
- `ROADMAP.md:139-142` diz "on hold and not in force", "report only".
- São 1.192 linhas em `scripts/lane.py` e 1.346 em `tests/test_lane.py`, e `src/refute/experimental/` não existe.
- O teste `test_this_repository_roadmap_parses` já deixou o CI vermelho por causa de uma frase no ROADMAP (G19-1, #59 comentário 7429542385).

**P1-6. O #59 deixou de funcionar como backlog.**
- São 82 comentários, com 39 caixas abertas e 5 marcadas.
- Há item já feito no código e ainda aberto lá: a identidade da prova de publicação (`selection/publication.py:68-79`, comentário 6198769718).
- Itens que importam: A3 (acima); `metric_recompute` fora do contêiner verificador (6243560243); A2, CSV/JSONL com nomes repetidos (6385382082); os achados do `runner19` só se aquele caminho voltar; D21-1 e D21-2 (7462183945).

**P2**
- **Dependências:** `pip install refute` instala 85 pacotes; 74 vêm do `lightkurve` (bokeh, scikit-learn, s3fs, aiobotocore), que só é importado para baixar do MAST. O núcleo precisa de 15 (#168).
- **Alertas:** 30 alertas Dependabot abertos, todos em `filelock` 4.2.4 (5 médios, criados em 2026-12-05). Só chega por `pre-commit` → `virtualenv`, não vai para o usuário.
- **Código fora do hash:** `packs/tess/adapter.py:174` carrega `scripts/cache_guard.py` por `parents[4]`, fora do hash de código e fora do wheel. Falha fechada, mas é código executado sem lock.
- **sdist:** inclui `/tests`, mas não `docs/` nem `calibration/`, de que a maior parte dos testes depende.
- **Assinaturas:** tags e commits não são assinados; a âncora do lock é só o histórico do GitHub. Os rulesets ativos bloqueiam force-push e exclusão.
- **CI:** lint e format rodam em cada um dos 16 a 32 jobs, e cerca de 60 linhas de passos estão duplicadas entre `test` e `recorded-values`. Não há medição de cobertura.
- **Script com efeito colateral:** `scripts/make_pypi_readme.py` grava o arquivo com qualquer argumento, inclusive `--help`.

**Bom, verificado**
- O wheel 0.5.20 do PyPI tem 128 arquivos idênticos à tag `v0.5.20` (`5b3eddf4`).
- Publicação por OIDC, sem segredo; actions fixadas por SHA; secret scanning e push protection ligados.
- YAML sempre por `safe_load`, com uma exceção: `yaml.load` com `_DecimalLoader` em `packs/ml/schema.py:2214`, cuja classe base não conferi. `np.load` sempre com `allow_pickle=False`.
- Backend docker com `--network none`, `--cap-drop ALL` e imagem por digest.
- `enforce_coverage` roda dentro de `aggregate`, e todos os chamadores passam `expected`.

## Melhorias desenhadas

1. **Demo em um comando (após fechar a v0.5.21; 1 bloco).** Publicar 0.5.21 no PyPI e pôr no README, como primeiro caminho, `uvx refute demo` (ou `pipx run refute demo`); o caminho por ZIP vira o secundário. Acrescentar a frase: "se `uv` reclamar da versão, rode `uv self update 0.12.24`". Cheque: um job `macos-15` que só faz `uv sync --frozen` e `pytest tests/test_demo.py tests/test_demo_pages.py` (mudança em `.github/` e na allowlist; cerca de 2 h).
2. **Charter do replicate (2 a 3 h, antes do lock).** Decidir por escrito qual entrada roda o script `check1/` do autor. Recomendo o backend docker existente, com commit e digest fixados. Fechar A3: `production.main` recusa quando `verify_claim` não dá `PASS`, com teste novo em `tests/test_ml_production.py`.
3. **Suíte em duas camadas (1 bloco, `scripts/ci_shard.py` e `ci_plan.py`).** Uma camada "engine" (testes que importam só `refute`) roda em todo push. A camada "records" (testes de ferramentas em `docs/validation/**`) roda no nightly, em tag e quando o caminho for tocado. Mover o lint para um job único. Meta: push abaixo de 15 min, sem perder a evidência `--level full`.
4. **Lanes: decidir (30 min do mantenedor, 2 h de agente).** Ou ativar, ou tirar do `CLAUDE.md` para `docs/plans/` com uma linha "não vigente" e remover do caminho crítico o teste que lê a prosa do ROADMAP. Mudança de regra pede a revisão cega prevista.
5. **Backlog (2 h).** Fechar o #59 e abrir de 6 a 8 issues rotuladas (`security`, `repro`, `ml-pack`, `demo`), cada uma com o id do comentário de origem. Marcar o que já está feito.
6. **Extras por pack (#168; 1 bloco numa janela de dependências).** `refute` núcleo mais `refute[tess]`; o demo ficaria com cerca de 25 pacotes. Na mesma janela, `filelock` ≥ 4.3.0.
7. **README, "Reproducible" (30 min, texto público).** Citar #212 e #170 como limites.

## Próximos passos (2 a 4 semanas)

1. Agora, dentro da v0.5.21: a frase do `uv self update` e o teste do critério 4 num Mac ou Windows limpo, anotando a versão do uv da pessoa.
2. No fechamento: release 0.5.21 e `uvx refute demo` no README; job macOS só do demo.
3. No charter do replicate: fechar A3 e escolher a entrada de execução; primeira execução de código de terceiros só na VM.
4. Semana seguinte: suíte em duas camadas e job único de lint.
5. Decisão sobre as lanes e triagem do #59.
6. Janela de dependências: extras e `filelock`.
7. Depois: a rerun proposta no #212 (precisa de aprovação) e assinatura de tags.

## O que não verifiquei

- **Não rodei a suíte de forma válida.** Não há `.venv`; o uv local é 0.11.32; faltam `lightkurve`, `typer` e `pytest-socket`. Uma tentativa parcial em cópia em `/tmp` falhou por causa do ambiente (packs não instalados, sem `calibration/`) e não vale como evidência. O verde do CI eu só li pela API.
- Não executei `refute demo` nem instalei o wheel; só inspecionei o conteúdo.
- Não li a fundo `holdout.py` (1.998 linhas), `pipeline.py` nem os scripts PowerShell da VM.
- Não conferi a versão atual do uv, as attestations do PyPI nem o registro no Zenodo.
- **Deslize meu:** rodei `scripts/make_pypi_readme.py --help` no repositório. Ele regravou `README-pypi.md` com bytes idênticos e criou `scripts/__pycache__/md_links.cpython-313.pyc`. Apaguei só esse arquivo e a pasta vazia; `git status` está limpo e o HEAD segue em `71b0a1a2`.
- Fora do escopo, uma linha: o `README.md` (linhas 22-23) e o `README-pypi.md` dizem "No phase is open", mas a v0.5.21 está aberta (`ROADMAP.md:88`).

## Fontes

Repositório em `71b0a1a2`:
- `pyproject.toml`, `uv.lock`, `README.md`, `README-pypi.md`, `ROADMAP.md`, `CLAUDE.md`
- `.github/workflows/ci.yml`, `.github/workflows/release.yml`
- `scripts/ci_plan.py`, `scripts/ci_shard.py`, `scripts/lane.py`, `scripts/make_pypi_readme.py`
- `src/refute/core/{verdict,lock,codehash,canonical,hashing,claim}.py`, `src/refute/cli.py`, `src/refute/demo/__init__.py`
- `src/refute/packs/ml/{__init__,production,sandbox,docker_backend}.py`, `src/refute/packs/tess/adapter.py`, `src/refute/selection/publication.py`
- `docs/plans/process-diet-3-impl/limits.md`, `docs/plans/consult-2026-12-06/`

Externas, lidas em 2026-12-08:
- https://pypi.org/pypi/refute/json e o wheel 0.5.20 (sha256 `1074208a…fedf`)
- API REST de github.com/klucilla/refute: issues #59 (82 comentários), #212, #213, #170, #168; runs 47686906196 e 47904637981; alertas Dependabot; rulesets; `security_and_analysis`

Nada deste relatório veio da memória do usuário.
