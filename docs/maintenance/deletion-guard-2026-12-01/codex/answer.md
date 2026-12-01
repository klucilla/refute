FIX_REQUIRED

## 1. Helper

- **Fail-open, dentro do modelo.** Em NTFS com sensibilidade a maiúsculas, `.cache/v1` e `.cache/V1` podem ser diretórios distintos. Com `inside=".cache/v1"`, o helper aceita um arquivo do segundo. A comparação ignora caixa e a resolução final compara o alvo com o próprio caminho reconstruído, sem verificar a identidade da base autorizada. `scripts/cache_guard.py:56–57,117–120,131–159`. [Microsoft Learn](https://learn.microsoft.com/en-us/windows/wsl/case-sensitivity)
- **Fail-open, dentro do modelo.** A caminhada pula o próprio `root`. Um `root=` que seja uma junction passa se `.cache` for normal no destino. Junctions e symlinks de `.cache` para baixo são detectados, mas `lstat` pode seguir outros tipos de reparse point e ocultar o atributo original. `scripts/cache_guard.py:60–73,137–159`. [CPython 3.13](https://github.com/python/cpython/blob/3.13/Modules/posixmodule.c#L1974-L2005)
- **Fail-closed, dentro do modelo.** Nomes curtos e aliases com ponto ou espaço final podem ser recusados quando a resolução muda a grafia. Confirmei a recusa dos dois sufixos no Windows. `..`, caminhos relativos a um drive, streams e absolutos fora do prefixo são recusados. Um componente ausente encerra a caminhada, outros `OSError` de `lstat` viram recusa e um NUL gera `ValueError` sem permitir exclusão. `scripts/cache_guard.py:63–68,76–98,137–159`.

## 2. Os 15 tools

- Os 15 carregam e delegam ao helper. Conferi os alvos diretos, incluindo arquivos, diretórios vazios e as bases cuja remoção já era autorizada. Exemplos em `docs/validation/v0.5.14/tools/bz2_delete.py:63–74` e `docs/validation/v0.5.2/stage2/dispose_t10k.py:77–81`.
- **Fail-open, dentro do modelo.** Os dois `worktree remove --force` verificam apenas o checkout. O Git for Windows pode remover um symlink descendente sem passar pelo helper. Os `rmtree` de v0.5.1 e v0.5.2 também verificam descendentes apenas como symlink ou junction, deixando outros reparse points fora da inspeção. `docs/validation/v0.5.14/tools/ca_gate.py:73–80`, `cc_codex.py:69–77`, `docs/validation/v0.5.1/archive/archive_v051_cache.py:120–125`, `docs/validation/v0.5.2/archive/archive_v04_cache.py:80–89,185–191`. [Git for Windows](https://github.com/git-for-windows/git/blob/main/dir.c#L3263-L3303)
- **Fail-closed, dentro do modelo.** Confirmei no checkout sem `.cache` que `remove` de `ca_gate.py` e `cc_codex.py` passou de sucesso sem exclusões para erro. `scripts/cache_guard.py:147–151`, `ca_gate.py:71–83`, `cc_codex.py:69–92`.

## 3. Testes

Cobrem os quatro casos pedidos. Os testes com `.cache` redirecionada falhariam com o padrão antigo. As 15 verificações de delegação passaram no Windows com `-I -B`. Os fixtures e sentinelas ficam em `tmp_path`, mas os imports podem criar `__pycache__` no checkout sem `-B`, efeito fora do modelo. A integração não exercita as exclusões recursivas nem detecta o fail-closed de `remove` sem `.cache`. Não executei os fixtures que criam arquivos. `tests/test_cache_guard.py:21–42,99–100,122–167,195–222`.

## 4. Divisão e inventário

Conferi os hashes dos 38 itens listados, as citações dos 23 preservados e as 15 edições. A preservação segue `CLAUDE.md:141–142`. O inventário está incompleto.

- **Fail-open na cobertura, dentro do modelo.** `scripts/verify_locked_tags.py:236–237,524–528` aceita `.cache` redirecionada e pode remover um worktree registrado fora do projeto. Seu hash consta em `docs/validation/v0.5.13/log.jsonl:58`. `src/refute/packs/tess/adapter.py:170–178` também resolve antes de verificar e já excluiu FITS em `.cache` (`docs/validation/v0.5.6/part-a-pilot.json:70`).
- **Erro de classificação.** `inventory.json:335–339` lista apenas temporários e marcadores, mas `part_a_run.py:417–433`, `part_b_run.py:419–435` e `seeded_run.py:786–802` excluem dados científicos sob guarda. `prototype_run.py:2116–2122` delega essas exclusões, assim como `pilot_run.py:73` pelo fluxo do protótipo. `docs/validation/v0.5.8/stability_run.py:276–286` também delega e ficou ausente. A classificação incorreta, por si só, não demonstra exclusão indevida.

