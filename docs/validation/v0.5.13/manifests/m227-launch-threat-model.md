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
| An outdated environment | Before the approval is consumed, and again before pytest, `env_problems`, without importing the project, requires: `refute` resolves to the checkout's `src/refute`; `pytest` and the two plugins resolve inside the project's virtual environment, each to a file of its single distribution at the pinned version; no distribution has two metadata entries; every other installed distribution is pinned in `uv.lock` at its installed version. The editable install's own metadata version (0.5.0 against 0.5.12 in `uv.lock`) is metadata and is reported, since the code is the checkout's. `m227-collect` records this check under the probe's own environment, and the binding requires it. |
| A stale bytecode cache | The launcher reads bytecode from a new, empty folder (`sys.pycache_prefix`); pytest's process from its run's own `PYTHONPYCACHEPREFIX`. |
| A pytest configuration other than the bound one | The same clean-tree rule covers every configuration and collection file. pytest also runs in a clean environment: no inherited `PYTHON*` or `PYTEST*` variable; no user site; a safe path; no plugin autoload, only `pytest_socket` and `pytest_timeout`; `-c` on the bound `pyproject.toml`. The tools load the shared check from its source, never from bytecode. |
| Two runs with one approval | One run per binding, per approval and per comment ID, consumed under the launcher's lock. A single-use credential is given to the run, and a per-binding marker is created exclusively. Before any case, a session fixture in the probe requires the credential and the marker and claims the run exclusively, so a direct or repeated pytest call fails. |
| A manifest other than the bound one | Its SHA-256 is checked by the binding, and by `m227_probe.py` before and after the run. Every test checks the bytes it loaded (the manifest and the recipes) against the bound values. |
| A misread approval | Exact equality with `https://github.com/klucilla/refute/issues/218#issuecomment-<digits>`, nothing before or after; the same value in the launcher's `--approval`, the tool's argument and the recorded consumption. The launcher reads the comment at its source, once, under its lock, just before it writes the consumption. It must be on #218, from the maintainer's account, holding the line `APPROVE-PROBE m227 <the binding's SHA-256>` (so an old approval, or another binding's, fails), created after the order proof's CI run, and never edited. The snapshot (the body's SHA-256, not its text) is recorded in the consumption, and the wrapper checks it, at most 15 minutes old. After the run (AI2), the comment is read again: if it was edited or deleted, the result is marked and the work stops. The unit `m227-approval` is only an optional preview. |
| The session's own error | All the above. The order-proof receipt is read once: its hash and its validation use the same bytes, and the launcher's order proof is built from that snapshot. |

## Declared limit (AI1, the maintainer's decision of 2026-11-28, #218, block AI)

The two last fixes, for the findings of round 3 of the AH3 review (Codex thread `01a22378`), are
recorded as written by the maintainer:

> corrigidas sem nova revisão do Codex (rodadas esgotadas); diff conferido pelo assessor antes
> da aprovação da sonda

In English: fixed without a new Codex review (the rounds were exhausted); the diff is checked
by the adviser before the probe's approval. The two fixes:
1. the environment check refuses duplicate metadata of one distribution, and requires each
   module pytest needs to belong to its single distribution at the pinned version;
2. the final query of the approval on GitHub is made inside the launcher's lock, just before the
   consumption is written.

**The account caveat.** The agent posts on #218 through the maintainer's account. The approval line, which names the binding, is what tells the maintainer's approval apart; the agent never writes that line, completed, in its own comments.
