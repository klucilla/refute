# Codex review, round 2 (of up to 3): the #227 probe's launch, after your round 1

Same rules as round 1:
- read-only; do not open `src/`, `tests/v0512_oracles.py`, any `cases*.json` or any probe
  result; do not open `K:\Meu Drive\Pessoal\Segurança`;
- judge only in-scope findings under the threat model
  (`docs\validation\v0.5.13\manifests\m227-launch-threat-model.md`, updated). Out-of-scope
  findings are recorded and do not block.

Your round 1 was `REFUTED`, with six in-scope findings; finding 7 (a deliberately forged
receipt) was out of scope. The changes are in commits `3b7cbdf2`, `2728ee56`, `342fe5da` and the
report commit after them. The diff from `1c17bf2d` is in
`docs\validation\v0.5.13\step2\ah3-launch-fixes-r2.diff`. Read the files:

1. **pytest's environment** (`tools\m227_launch_check.py`, `pytest_env`):
   - inherited `PYTHON*` and `PYTEST*` variables are removed;
   - `PYTHONNOUSERSITE=1` and `PYTHONSAFEPATH=1` are set;
   - `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`, with `-p pytest_socket -p pytest_timeout` (the only two
     plugins in `uv.lock`);
   - `-c <root>/pyproject.toml --rootdir=<root>` (forward slashes, since `PYTEST_ADDOPTS` is split
     POSIX-style);
   - `-o xfail_strict=true`;
   - `PYTHONPYCACHEPREFIX` in the run folder.

   `tools\m227_collect.py` now also collects the probe under exactly this environment. In
   `step2\collect.json`, `probe_environment` shows 183 IDs, exit 0, and `refute`,
   `pytest_socket` and `pytest_timeout` located with `find_spec`, without executing them.
2. **The approval at its source:** a new network unit, `units\m227-approval.json` /
   `tools\m227_approval.py`.
   - It makes one `gh api` read of the comment and checks:
     - the exact `html_url`, on #218;
     - the author is `klucilla`;
     - the body holds, alone on a line, `APPROVE-PROBE m227 <binding SHA-256>`;
     - `created_at` is after the receipt's `ci_run_created_at`.
   - It writes `.cache/v0513/approvals/<id>.json`, by exclusive creation.
   - `launch_v6.py` (under the lock) and `m227_probe.py` each read that record once
     (`approval_snapshot`). The consumption records `comment_id` and the record's SHA-256; one
     run per comment id too.
   - Account caveat: the agent posts through the same account. The binding-specific line is the
     discriminator, and the agent never writes it completed.
3. **The receipt:** in `launch_v6.py`, `launch_v2`'s `check_order_proof` is replaced, for the
   probe only, by one that returns the launch check's snapshot. `launch_v2.main` installs the
   function from its module global, `v5.v4.v2`. There is no second read.
4. **The bytes:**
   - `m227_bind.py` takes the manifest's hash and metadata from one read.
   - The wrapper passes `REFUTE_M227_MANIFEST_SHA256`, `REFUTE_M227_RECIPES_SHA256` and
     `REFUTE_M227_BINDING_SHA256` from the validated binding.
   - `probe_m227.py` reads the manifest and the recipes once each, and every test checks their
     SHA-256 against those values.
5. **One run:** `probe_m227.py`'s session fixture (autouse), before any case:
   - requires the credential and the binding SHA-256 in its environment;
   - requires the wrapper's marker, with the same binding and token hash;
   - creates `<marker>.claim` exclusively.

   A direct or repeated pytest call fails. `--collect-only` runs no fixture.
6. **The wrapper's bytecode:** `m227_probe.py` and `m227_approval.py` execute
   `m227_launch_check.py` from its source text. `launch_v6.py` redirects `sys.pycache_prefix`
   before loading anything for the probe.

The manifest must be unchanged: SHA-256 `516dc54daffb01b7c63bc5328c32b80f4469827e07daa95140d5252b13bbdf0f`.

## Questions
1. Are your six in-scope findings resolved?
2. Is there any remaining in-scope finding that blocks?

## Answer
One verdict (`SURVIVED`, `WEAKENED` or `REFUTED`), judged on in-scope findings only. Then
numbered findings, each marked in or out of scope, with file and line, evidence, the exact fix,
and whether it blocks. Short.
