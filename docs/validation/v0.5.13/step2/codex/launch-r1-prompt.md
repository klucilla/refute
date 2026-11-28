# Codex review, round 1 (of up to 3): the #227 probe's launch, after three fixes (block AG)

This is a fresh conversation. You are a read-only reviewer: do not edit any file, and do not run
anything that writes or uses the network. Do not open `K:\Meu Drive\Pessoal\Segurança`.
**Do not open `src/`, `tests/v0512_oracles.py`, any `cases*.json` or any probe result.**

## Context
- Step 2 of v0.5.13 (#227) pre-registers a branch-to-assertion manifest:
  `C:\Projetos\refute\docs\validation\v0.5.13\manifests\m227-manifest.json`, 183 assertions.
- A previous Codex conversation reviewed it in three rounds. Its third round confirmed the map
  and the bounds, and left three blocking findings, all on the probe's **launch**:
  - **(3)** The launcher's env allow-list refuses the unit's `PYTEST_ADDOPTS`; pass
    `-o xfail_strict=true` through the versioned wrapper instead.
  - **(4)** The binding checks hashes and ancestry, so a descendant commit or a local change in
    `src/` (outside the checked hashes) passes, and the README hash is not checked before the
    run. Fix: check the README, and require a clean working tree, identical to the bound commit,
    for `src/` and the other executable inputs.
  - **(5)** One approval could launch a second run. Fix: check the same approval reference in
    the launcher and the tool, record the first run by the binding's identity, and refuse a
    repeat without a distinct approval.
- The maintainer (block AG) approved exactly these three fixes. Nothing else may change: not the
  manifest, the map, the tolerances or the AF1 rule.

## Read only these
- The launcher:
  - `docs\validation\v0.5.13\tools\launch_v5.py`, which wraps `launch_v4.py`, `launch_v3.py`,
    `launch_v2.py` and `launch_v1.py` (read the chain as needed);
  - in `launch_v1.py`, `check_retry`, `check_order_proof`, `ENV_ALLOWED`, and the `before` entry
    and run folder in `main`.
- The binding tool: `docs\validation\v0.5.13\tools\m227_bind.py`, and its unit
  `docs\validation\v0.5.13\units\m227-bind.json`.
- The probe unit: `docs\validation\v0.5.13\units\m227-probe.json`.
- The probe files:
  - `docs\validation\v0.5.13\tools\m227_probe.py` (the wrapper that decides);
  - `docs\validation\v0.5.13\step2\probe_m227.py` (the tests).
- The diff since that round 3: `docs\validation\v0.5.13\step2\ag2-launch-fixes.diff`. It covers
  commit `ca43322f` to the fixes' commit, for those three files.
- To confirm that the manifest did not change: its SHA-256 must be
  `516dc54daffb01b7c63bc5328c32b80f4469827e07daa95140d5252b13bbdf0f`. That value was read by
  the meter in `docs\validation\v0.5.13\step2\collect.json` and `complete.json`. Compute the
  file's SHA-256 if your sandbox allows a read-only hash; otherwise say so.

## Questions
1. Does each of the three fixes resolve its finding as written?
   - (3) Is `PYTEST_ADDOPTS` gone from the unit and set only for pytest's process?
   - (4) Are the frozen paths enough, and correctly checked: clean, untracked files refused,
     identical to the source commit; the README checked?
   - (5) Can a second launch pass, with the same or another approval, or after a failed or
     abandoned first attempt? Is the attempt identified correctly from the run folder? Is the
     approval compared with the launcher's journal entry?
2. Do the fixes break anything the plan requires? In particular:
   - the order proof (`order_proof` on `manifests/m227-binding.json`; the evidence commit touches
     only `manifests/`);
   - the JUnit decision;
   - the binding's checks.
3. Is the manifest unchanged?

## Answer
One verdict (`SURVIVED`, `WEAKENED` or `REFUTED`), then numbered findings with file and line,
evidence, the exact fix, and whether each blocks. Short.
