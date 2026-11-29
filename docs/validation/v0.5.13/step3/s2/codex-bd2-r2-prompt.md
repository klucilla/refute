# Codex, BD2 round 2: the corrections of round 1

Same rules as before: read only, do not run the probe, the wrapper, any test or pytest; do not
open anything under `K:\Meu Drive\Pessoal\Segurança`; no network.

Your round 1 (`step3/s2/codex-bd2-r1-answer.md`) was REFUTED with two blocking findings. The same
four files were corrected (still uncommitted):

1. **Finding 1** (`tools/m227_sc3_probe_v2.py`, `step3/s2/probe_m227_sc3_v2.py`):
   - every bound file and `src/` are now checked in the index too (`_differs`: `git diff --quiet
     HEAD` and `git diff --cached --quiet HEAD`);
   - untracked and ignored files under `src/` are refused except bytecode inside a `__pycache__`
     folder (`stray_src_files`; the probe applies the same filter). The reason: pytest's
     environment sets `PYTHONPYCACHEPREFIX` to this run's own folder, so imports read and write
     bytecode only there and never read `src/**/__pycache__/*.pyc`. Please check that claim.
2. **Finding 2** (the wrapper's authentication):
   - `launcher_problems`: the wrapper refuses unless the launcher's lock
     (`.cache/v0513/launcher.lock`, first byte, as `launch_v1.py` takes it) is held by another
     handle, the process is in a job object (`IsProcessInJob`; `jobrun.run` assigns its child to
     one), and its standard output handle is the launch's own `stdout.txt` (the file the meter
     opened, `GetFinalPathNameByHandleW`);
   - the probe's `_claim` also requires the marker's `attempt_id` to be the unit's only `before`
     entry in the journal, with no `after` or `abandoned` entry.

   The meter itself issues no credential to this unit, and BD's scope is the three new files
   and their tests (no new launcher). Under #227's threat model
   (`manifests/m227-launch-threat-model.md`: the checks defend against accidental errors, not
   deliberate tampering by the machine's operator), does this close the finding? If you judge
   that only a launcher-issued credential closes it, say so plainly as blocking.
3. The guard tests add the lock, the meter-child check and the `src/` filter (21 of 21 passed
   through the meter; do not run them).

Check the corrections, and anything they broke. Answer briefly in English: `SURVIVED`,
`WEAKENED` or `REFUTED`, then numbered findings, each blocking or not, with file and line.
