# Codex review, round 3 of 3 (the last): the #227 probe's launch, after your round 2

Same rules as before:
- read-only;
- do not open `src/`, `tests/v0512_oracles.py`, any `cases*.json` or any probe result;
- do not open `K:\Meu Drive\Pessoal\Segurança`;
- read only the launcher, the binding tool, the probe unit, the probe files and the diffs.

This is the last round. By the maintainer's rule, if it is not `SURVIVED`, the work stops.

Your round 2 was `REFUTED`. Findings 1 (the freeze) and 2 (the consumption) were blocking, and
finding 3 (the CLI) was not. The changes are in commit `b43cb886`; the diff from `21d83d3c` is in
`docs\validation\v0.5.13\step2\ag2-launch-fixes-r3.diff`. Read the files themselves.

1. **The freeze.**
   - `m227_bind.py` freezes `pyproject.toml` in every listed ancestor (the root, `docs/`,
     `docs/validation/`, `docs/validation/v0.5.13/`, `step2/`), beside `conftest.py`,
     `pytest.ini`, `.pytest.ini`, `tox.ini` and `setup.cfg`.
   - The freeze check (`frozen_problems` in `launch_v6.py` and `m227_probe.py`, and the same
     check in `m227_bind.py`) refuses an `assume-unchanged` (lowercase tag) or `skip-worktree`
     (`S`/`s`) flag from `git ls-files -v` on the frozen paths, and a git failure.
2. **The consumption.**
   - `m227_probe.py` matches the run folder's tag exactly (12 characters, equal to
     `attempt_id[:12]`).
   - Under the lock, `launch_v6.py` creates a single-use credential (`secrets.token_hex(32)`). It
     passes the credential to the child only through the environment (`REFUTE_M227_TOKEN`; v1
     copies `os.environ` after `check_retry`).
   - The launcher records in the `before` entry's `consumption`:
     - the credential's SHA-256;
     - `attempt_id`;
     - the approval;
     - the binding and its SHA-256;
     - the order-proof receipt and its SHA-256.

     It refuses if the entry has no receipt.
   - `m227_probe.py` reads the binding **once** (`bdata`) and uses that snapshot for:
     - every check, including "committed at HEAD with these bytes";
     - the marker (now also holding the credential's SHA-256);
     - the decision.
   - It requires the credential, the same attempt id, and a receipt with the recorded SHA-256
     that passes for this binding.
   - After the run, the binding and the manifest must still have the checked bytes, or the
     decision is `fail`.
   - If the launcher dies before the marker exists, a later direct call has no credential and is
     refused.
3. **The CLI.** `launch_v6.py` locates the spec with `launch_v1.py`'s own argparse grammar.
   `launch_v6.py --label smoke <unit> -- ...` ran a plain unit normally.

Confirm once more that the manifest's SHA-256 is
`516dc54daffb01b7c63bc5328c32b80f4469827e07daa95140d5252b13bbdf0f`.

## Questions
1. Are round 2's findings 1, 2 and 3 resolved?
2. Is anything still blocking the pre-registration push?

## Answer
One verdict (`SURVIVED`, `WEAKENED` or `REFUTED`), then numbered findings with file and line,
evidence, the exact fix, and whether each blocks. Short.
