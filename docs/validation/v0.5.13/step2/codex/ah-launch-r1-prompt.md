# Codex review, round 1 (of up to 3): the #227 probe's launch under the maintainer's threat model (block AH)

This is a fresh conversation, and the last review of the launch. You are a read-only reviewer:
- do not edit any file;
- do not run anything that writes or uses the network;
- do not open `K:\Meu Drive\Pessoal\Segurança`;
- **do not open `src/`, `tests/v0512_oracles.py`, any `cases*.json` or any probe result.**

## The threat model (the maintainer's decision AH1; read it first)
`C:\Projetos\refute\docs\validation\v0.5.13\manifests\m227-launch-threat-model.md`:
- **In scope (accidental errors):**
  - a wrong, outdated or locally modified file;
  - a stale bytecode cache;
  - a pytest configuration other than the bound one;
  - two runs with one approval;
  - a manifest other than the bound one;
  - a misread approval;
  - the session's own error.
- **Out of scope:** deliberate tampering by whoever operates the machine (the maintainer or an
  agent in bad faith). Its defences are the public git history, the order proof through CI and
  the adviser's independent check.

**By the maintainer's rule, a finding outside that scope is recorded and does not block.** Mark
each finding "in scope" or "out of scope".

## The rule the maintainer chose (AH2, the simplest form)
1. At launch, the WHOLE working tree is clean and equal to the bound commit: `git status` shows no
   change outside ignored paths, and HEAD equals the bound SHA. The `assume-unchanged` and
   `skip-worktree` flags stay refused.
2. The approval URL is compared by exact equality, with no line break or space.
3. The order-proof receipt is read once; the validation and the hash use the same bytes.
4. The probe computes the SHA-256 of the manifest bytes it loads and fails unless it is the bound
   one.

## How it is implemented (read the code)
- `docs\validation\v0.5.13\tools\m227_launch_check.py` (new; the rule, once). The bound commit is
  the order-proof receipt's evidence commit:
  - HEAD must equal it;
  - its only parent must be the binding's source commit;
  - its only changes must be the manifest, its README and the binding.
  The binding cannot name its own commit, so the receipt names it. `git status` may show only
  the meter's own journal (`log.jsonl`, `caps-ledger.json`, written by every launch) and the
  untracked receipt.
- `docs\validation\v0.5.13\tools\launch_v6.py`: uses it before the launcher loads (with the
  bytecode cache redirected), and under the lock for the consumption.
- `docs\validation\v0.5.13\tools\m227_probe.py`: uses it before pytest. It keeps:
  - the live-attempt check;
  - the single-use credential;
  - the per-binding marker;
  - `PYTHONPYCACHEPREFIX`.
- `docs\validation\v0.5.13\step2\probe_m227.py`: the manifest read once; every test checks its
  SHA-256 against the binding.
- `docs\validation\v0.5.13\tools\m227_bind.py`: binds the threat model and the rule, and checks
  the whole tree at bind time.
- `docs\validation\v0.5.13\units\m227-probe.json`.
- The diff since round 3 of the previous launch conversation (`01a2235f`, at `b43cb886`):
  `docs\validation\v0.5.13\step2\ah2-launch-fixes.diff`. That round's findings are in
  `docs\validation\v0.5.13\step2\codex\launch-r3-answer.md`.
- The launcher chain underneath, as needed: `launch_v5.py` down to `launch_v1.py` (`check_retry`,
  the `before` entry, the run folder), and `launch_v2.py`'s order-proof check.

The manifest must be unchanged: its SHA-256 is
`516dc54daffb01b7c63bc5328c32b80f4469827e07daa95140d5252b13bbdf0f` (read by the meter in
`docs\validation\v0.5.13\step2\collect.json`).

## Questions
1. Does each of the four AH2 items resolve its round-3 finding, as the maintainer wrote it?
2. Within the threat model's scope, can any in-scope accidental error still make the probe run on
   other inputs, run twice for one approval, or misread its approval or manifest?
3. Does anything break the order proof, the JUnit decision or the binding? Is the manifest
   unchanged?

## Answer
One verdict (`SURVIVED`, `WEAKENED` or `REFUTED`), judged on in-scope findings only. Then
numbered findings, each marked in or out of scope, with file and line, evidence, the exact fix,
and whether it blocks. Short.
