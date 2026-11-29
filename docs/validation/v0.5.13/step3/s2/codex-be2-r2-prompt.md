# Codex, BE2 round 2: the corrections of round 1, still before the freeze

Same rules: read only; do not run the freeze, the run, the decision, any test or pytest, or
anything that builds or scores an S2 case; do not open anything under
`K:\Meu Drive\Pessoal\Segurança`; no network.

Your round 1 (`step3/s2/codex-be2-r1-answer.md`) was REFUTED with four blocking findings. The
corrections are in `tools/s3_synth2.py`, `units/s3-synth2-run.json`,
`units/s3-synth2-freeze.json` and `tests/test_v0513_s3_synth2.py` (uncommitted; 18 of 18 passed
through the meter, the ancestor test included; do not run them):

1. **Finding 2 (the freeze procedure):**
   - the tools will be committed before the metered freeze (a tools-only commit);
   - the CLI no longer offers `freeze --expect`;
   - `freeze` refuses, and publishes nothing, if `manifests/s3-manifest-s2.json` already
     exists, so a repeated freeze (another key, a retry) cannot replace it.
2. **Finding 3 (the evidence binding):**
   - `committed_problems` no longer compares raw bytes with the blob; it requires the file
     tracked and `git diff --quiet HEAD` and `git diff --cached --quiet HEAD` clean (git's
     comparison applies the checkout's line-ending conversion, so AY0's CRLF checkout of an LF
     blob is unchanged);
   - `exception_problems`: AZ1's file must name the src/ commit (in full, and `commit
     <first 8>` in its title), AY2's after run (the run id from `ay2-ci-evidence.json`,
     `after.run.html_url`, as `run <id>` in its title), and state exactly one JUnit SHA-256
     equal to `ay2-exception-junit.xml`'s bytes.
3. **Finding 5 (single use):**
   - `run_batch` now checks `batch_authorization_problems` before importing or calling F1:
     the worker was initialized by `_worker_init`, the batch folder is the manifest's, and the
     run's marker exists for this manifest with the SHA-256 of the run's single-use credential
     (drawn by `run`, kept in memory, passed to the workers with each batch);
   - `launcher_cmdline` reads, through CIM, the nearest ancestor process whose command line
     runs `launch_v8.py` (the venv's `python.exe` can be a redirector), and
     `launcher_cmdline_problems` requires the unit's spec as its last token, no other token
     after it, and none of `--approval`, `--retry-of`, `--retry-reason`, `--bootstrap`,
     `--label`, even empty.
4. **Finding 6 (executed code):** at the top of the module, before numpy and every bound import,
   `sys.pycache_prefix` is set to the run's own folder when `REFUTE_RUN_OUT` is set (the meter
   sets it; a spawned worker imports the module again with the same environment).
5. The manifest records a `single_use` section.

Check these corrections and anything they broke (in particular the CIM ancestor walk, the
worker's global flag under `spawn`, and that the freeze still calls no F1). Answer briefly in
English: `SURVIVED`, `WEAKENED` or `REFUTED`, then numbered findings, each blocking or not, with
file and line.
