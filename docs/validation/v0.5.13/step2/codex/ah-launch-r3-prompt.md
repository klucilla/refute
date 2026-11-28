# Codex review, round 3 of 3 (the last): the #227 probe's launch, after your round 2

Same rules:
- read-only; do not open `src/`, `tests/v0512_oracles.py`, any `cases*.json` or any probe
  result; do not open `K:\Meu Drive\Pessoal\Segurança`;
- judge only in-scope findings under the threat model
  (`docs\validation\v0.5.13\manifests\m227-launch-threat-model.md`, updated). Out-of-scope
  findings are recorded and do not block.

This is the last round of the last launch review. If an in-scope finding still blocks, the work
stops.

In your round 2, findings 3 to 6 were resolved, and findings 1 (the environment) and 2 (the
cached approval) blocked. The changes are in commits `0d33e735` and `2002bd61`. The diff from
`336fb48e` is in `docs\validation\v0.5.13\step2\ah3-launch-fixes-r3.diff`. Read the files:

1. **The environment** (`tools\m227_launch_check.py`, `env_problems`):
   - it imports nothing of the project;
   - `refute` must resolve (`find_spec`) to the checkout's `src/refute/__init__.py`;
   - `pytest`, `pytest_socket` and `pytest_timeout` must resolve inside `.venv`;
   - every installed distribution other than `refute` must be pinned in `uv.lock` at its
     installed version.

   The editable install's own metadata (0.5.0 against 0.5.12) is reported as metadata. The code
   is the checkout's, by the origin check.

   Where it runs:
   - `launch_v6.py` runs it in the pre-check, before the approval is consumed;
   - `m227_probe.py` runs it before pytest;
   - `m227_collect.py` runs it in pytest's own interpreter and environment. In
     `step2\collect.json`, `probe_environment` shows 102 distributions and no problem.

   `m227_bind.py` refuses unless the bound `collect.json` has that passing check. pytest also
   gets `--noconftest`.
2. **The approval**
   - `tools\m227_approval.py`:
     - each run REPLACES the record (atomic replace);
     - a failed check, an API failure included, writes `passed: false`;
     - the record carries `checked_at` and its run folder;
     - a re-check of the same URL takes `check-<digits>`.
   - `approval_snapshot(..., entries)`, under the launcher's lock and again in the wrapper,
     accepts the record only if:
     - it comes from the journal's LAST `m227-approval` run;
     - that run's argv holds this URL and its `after` entry is `ok`;
     - the record's run folder matches that attempt;
     - it is at most 15 minutes old.

The manifest must be unchanged: SHA-256 `516dc54daffb01b7c63bc5328c32b80f4469827e07daa95140d5252b13bbdf0f`.

## Questions
1. Are findings 1 and 2 of your round 2 resolved?
2. Is there any remaining in-scope finding that blocks?

## Answer
One verdict (`SURVIVED`, `WEAKENED` or `REFUTED`), judged on in-scope findings only. Then
numbered findings, each marked in or out of scope, with file and line, evidence, the exact fix,
and whether it blocks. Short.
