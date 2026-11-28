# Codex review, round 2 (of up to 3): the #227 probe's launch, after your round 1

Same rules as round 1: read-only; do not open `src/`, `tests/v0512_oracles.py`, any `cases*.json`
or any probe result; do not open `K:\Meu Drive\Pessoal\Segurança`. Read only the launcher, the
binding tool, the probe unit, the probe files and the diff.

Your round 1 was `REFUTED`: finding (3) resolved; findings 2 (the freeze) and 3 (the scope of the
consumption) blocking. The changes since then are in commit `21d83d3c`. The diff from `2367b75b`
is in `docs\validation\v0.5.13\step2\ag2-launch-fixes-r2.diff`. Read the files themselves:

- **`docs\validation\v0.5.13\tools\launch_v6.py`** (new): `launch_v5.py` unchanged underneath. For
  a unit with `"consume_approval": true` (only `m227-probe`):
  - **Before anything of the launcher is loaded**, which includes `jobrun.py`:
    - `sys.pycache_prefix` is set to a new empty folder;
    - the binding must be committed at HEAD with the bytes on disk;
    - `frozen_problems` checks the frozen paths: `git status --porcelain --ignored
      --untracked-files=all` must list nothing but `__pycache__` entries, and its exit code must
      be 0; HEAD must descend from the source commit; `git diff --quiet <source> --` must be
      clean (a non-zero exit, difference or failure, refuses).
  - **Under the launcher's lock**, in a wrapped `check_retry`:
    - `--approval` must match the #218 comment URL pattern and be the unit's only argument;
    - the binding must not have changed since the pre-check;
    - no earlier `before` entry may carry a `consumption` with the same binding SHA-256 or the
      same approval.
  - **The `before` entry** records `consumption` (binding, SHA-256, source commit, approval) and
    `launcher: launch_v6.py`.
- **`tools\m227_bind.py`:**
  - the frozen paths add `docs/validation/v0.5.12/tools/jobrun.py`, plus `conftest.py`,
    `pytest.ini`, `.pytest.ini`, `tox.ini` and `setup.cfg` in the root, `docs/`,
    `docs/validation/`, `docs/validation/v0.5.13/` and `step2/` (all absent today);
  - the same `--ignored` rule and exit-code check;
  - `launch_v6.py` is in the identity, and the probe command uses it.
- **`tools\m227_probe.py`:**
  - `this_attempt` requires the exact folder `.cache/v0513/runs/m227-probe__<attempt[:12]>/out`;
  - its `before` entry must be the journal's last entry, with no `after` or `abandoned` entry;
  - it must come from `launch_v6.py`, with the same approval and the same binding SHA-256 in
    its `consumption`;
  - no other entry may consume this binding or this approval;
  - the marker is per binding (`step2/m227-probe-consumed-<sha[:16]>.json`, exclusive creation);
  - `frozen_problems` is repeated here;
  - pytest runs with `PYTHONPYCACHEPREFIX` in the run folder.
- **`units\m227-probe.json`:** `consume_approval: true`, and `launch_v6.py` in the identity.

A failed or abandoned attempt now blocks only its own binding and approval. A re-probe needs a
new binding (with a new order proof) and a new approval, as plan r2, section 4 requires.

`launch_v6.py` ran a plain unit (`git-read`) normally. The manifest is unchanged: confirm its
SHA-256 (`516dc54daffb01b7c63bc5328c32b80f4469827e07daa95140d5252b13bbdf0f`).

## Questions
1. Are findings 2 and 3 resolved?
2. Do the changes break the order proof, the JUnit decision or the binding?
3. Is anything still blocking?

## Answer
One verdict (`SURVIVED`, `WEAKENED` or `REFUTED`), then numbered findings with file and line,
evidence, the exact fix, and whether each blocks. Short.
