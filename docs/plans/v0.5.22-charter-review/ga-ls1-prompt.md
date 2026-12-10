# Block GA: lock-spec of v0.5.22, round 1 of at most 5

Read only. Do not edit files. Do not run the author's code, Docker or anything that reaches the
network. You may run the repository's own tests with its virtual environment if you wish.

The working directory is a clean clone at `d3eb875323f418a5a5293c10992efb3479e16654`, main's tip (not yet pushed).

## Context

- v0.5.22 replicates one claim of a preprint (TYC 7188-1606-1, Gaia DR4 search) by running the
  author's public code in a GitHub Actions job of a separate public repository, under a lock.
- The charter is `docs/plans/v0.5.22-charter.md`; its amendment 1 (approved scope: embargo
  metadata, gate evidence, criterion 5, time box) is `docs/plans/v0.5.22-charter-amendment-1.md`.
- The lock-spec is `docs/plans/v0.5.22-lock-spec.md`. The bundle it describes is
  `calibration/v0.5.22/` (comparator `compare/`, host and packager `package/`, the workflow
  `workflow/replicate.yml`, synthetic cases `synthetic/`, `claim.yaml`, `pins.json`, manifests).
  Its tests are `tests/test_v0522_bundle.py`.
- `calibration/v0.5.22/replicate-pack.diff` is a patch to `src/` (a `replicate` domain pack that
  only validates and locks a claim; it runs nothing in process). It is applied, with `uv sync`,
  only after its own approval at the lock stop, then `refute lock` runs. Review it in this round.
- Sources and their dates: `docs/plans/v0.5.22-charter-sources.md`. The author's files read so far
  are byte copies under `docs/validation/v0.5.22/` where the lock-spec says so.

## Set at the lock stop (absent on purpose, not a finding)

- `calibration/v0.5.22/sealing-public.asc` (the maintainer's public key) and
  `pins.json`, `public_key_fingerprint`;
- `calibration/v0.5.22/lock-spec.md`, the byte copy of the lock-spec as frozen;
- `claim.lock.json` (written by `refute lock`).

## Question

Is the lock-spec, with its bundle, ready to be frozen at the lock stop? Check:

1. **Items.** The lock-spec closes items 1 to 11 and 15 of OPEN-V0522
   (`docs/validation/v0.5.22/open-v0522-body.md`, item 3) and does what the charter and amendment 1
   require of it. Each item is either closed or listed as set at the lock stop.
2. **Code matches text.** Where the lock-spec states a mechanism, the bundle implements it
   (comparator languages and tolerances, statuses and precedence, the gate, containment, the
   printer, the scan, the package and its padding, `bundle_check.py`, `b3_check.py`).
3. **Leaks.** Any route by which a verdict, a planted data line, or an ID-free Gaia row reaches
   the job log, the job summary, the step conclusions, the artifact's name or size, or any public
   place before the reply period ends, other than the limits amendment 1 declares.
4. **Fail closed.** A missing or changed lock, bundle file, key or workflow ends the job before the
   author's code runs, and the nine synthetic cases test what section 7 says they test.
5. **Rules.** Nothing breaks `CLAUDE.md` or `ROADMAP.md` (pre-registration order, locks, code hash,
   deterministic verdicts, zero coverage as `INCONCLUSIVE`, paper verdict vocabulary, no new
   dependency, no network in unit tests).
6. **The pack patch.** Is `replicate-pack.diff` minimal and safe (no in-process run, schema
   closed, verdict vocabulary limited to the paper verdicts)?

Do not reopen the maintainer's decisions or the charter's choices.

## Answer format

- **First line:** `VERDICT: APPROVABLE` or `VERDICT: NOT APPROVABLE`.
- **Findings,** numbered. Each gives its severity (BLOCKING, SHOULD or NOTE), the file and line,
  and the smallest fix. BLOCKING only for what would make the lock wrong, unsafe or untestable.

Keep it short.
