# The threat model of the #227 probe's launch lock (AH1)

The maintainer's decision AH1 (#218, block AH, 2026-11-28), recorded here beside the manifest
(`m227-manifest.json`), which it does not change. Labels: `exploratory`,
`method_status: not_validated`.

The decision, as written (in Portuguese):

> MODELO DE AMEAÇA da trava de lançamento da sonda (decisão do mantenedor; grave-o no README do
> manifesto ou num arquivo ao lado):
> - DENTRO do escopo, erros acidentais: arquivo errado, desatualizado ou modificado localmente;
>   cache de bytecode velho; configuração do pytest diferente da vinculada; duas execuções com
>   uma aprovação; manifesto diferente do vinculado; aprovação mal lida; erro da própria sessão.
> - FORA do escopo: adulteração deliberada por quem opera a máquina (o mantenedor ou um agente
>   agindo de má-fé). As defesas contra isso são o histórico público do git, a prova de ordem
>   pelo CI e a verificação independente do assessor, não a trava local.

## In English

**In scope: accidental errors.** The lock defends against:
- a wrong, outdated or locally modified file;
- a stale bytecode cache;
- a pytest configuration other than the bound one;
- two runs with one approval;
- a manifest other than the bound one;
- a misread approval;
- the session's own error.

**Out of scope: deliberate tampering by whoever operates the machine** (the maintainer, or an
agent acting in bad faith). The defences against it are not the local lock. They are:
- the public git history;
- the order proof through CI;
- the adviser's independent check.

## How the lock meets the in-scope cases

The rule is AH2's, implemented once in `docs/validation/v0.5.13/tools/m227_launch_check.py`. It is
used by `launch_v6.py` before the launcher loads, and by `m227_probe.py` before pytest starts.

| In-scope error | The check |
| --- | --- |
| A wrong, outdated or locally modified file | The whole working tree must be clean, and `HEAD` must be the order-proof receipt's evidence commit (its only parent the bound source commit; its only changes the manifest, its README and the binding). Only the meter's journal and the untracked receipt may differ. No `assume-unchanged` or `skip-worktree` index flag. |
| A stale bytecode cache | The launcher reads bytecode from a new, empty folder (`sys.pycache_prefix`); pytest's process from its run's own `PYTHONPYCACHEPREFIX`. |
| A pytest configuration other than the bound one | The same clean-tree rule covers every configuration and collection file. |
| Two runs with one approval | One run per binding and per approval, consumed under the launcher's lock. A single-use credential is given to the run, and a per-binding marker is created exclusively. |
| A manifest other than the bound one | Its SHA-256 is checked by the binding, by `m227_probe.py` before and after the run, and by every test on the bytes it loaded. |
| A misread approval | Exact equality with `https://github.com/klucilla/refute/issues/218#issuecomment-<digits>`, nothing before or after; the same value in the launcher's `--approval`, the tool's argument and the recorded consumption. |
| The session's own error | All the above, and the order-proof receipt read once (its hash and its validation on the same bytes). |
