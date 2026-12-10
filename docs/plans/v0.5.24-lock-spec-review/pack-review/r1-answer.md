NOT APPROVABLE

## Blocking findings

**B1. A comparator-only plan can be locked.** `src/refute/packs/replicate/__init__.py:51–67` accepts a plan that omits the launcher, inputs check, pins, lock spec, and author commit. It also accepts an omitted `runner` and leaves it out of the resolved claim. I confirmed both cases in memory. Require all seven fields named in lock-spec §10 before validating their values, and use a complete plan in the synthetic lock test. [Proposed schema](calibration/v0.5.24/replicate-pack.diff#L69)

**B2. Two validators accept a trailing newline.** `src/refute/packs/replicate/__init__.py:65,80` uses `match()` with `$`, which can match immediately before a final newline. A YAML string containing a 40-digit commit plus `\n` passes and is hashed with the newline. The same applies to a target key such as `C1\n`. Use `fullmatch()` for both and add one rejection case for each. [Proposed validators](calibration/v0.5.24/replicate-pack.diff#L83)

**B3. An attachment permission error escapes `refute verify`.** At `src/refute/packs/replicate/__init__.py:118`, a denied `stat` on an attachment raises during claim loading, before the core can report `FAIL` and name the file. I reproduced the exception with an in-memory permission fault. Keep attachment declaration checks in the schema and leave filesystem checks to the lock and verify scans, which can preserve `TAMPERED` precedence. Add a replicate case to the existing permission-error tests. [Proposed check](calibration/v0.5.24/replicate-pack.diff#L136) · [Core regression tests](tests/test_verify_exception_paths.py#L194)

## Non-blocking findings

**N1. The legacy-field tests can pass for the wrong reason.** `tests/test_replicate_pack.py:74,89` uses an unattached `fetch` path and a `workflow` plan missing its comparator. Start each case from a valid plan, point the legacy field at an existing attachment, and assert the unknown-field error. I confirmed both fields are rejected in those conditions. [Proposed tests](calibration/v0.5.24/replicate-pack.diff#L254)

**N2. The runtime test exercises only the shared `run()` alias.** `tests/test_replicate_pack.py:137–140` could miss a regression in `fetch`, `load`, `export`, `analyze`, or `evaluate`. Direct checks of the seven components’ protocol methods confirmed they refuse execution. [Proposed test](calibration/v0.5.24/replicate-pack.diff#L318)

The SHA-256 matched and `git apply --check --whitespace=error` passed at `72e6b547`. The patch adds one entry point, changes no dependency declarations, and leaves `uv.lock` untouched. The bundle loaded and all 20 attachments hashed in memory. The lock/verify round trip and offline dependency check are supported by the supplied Block IE evidence. [Block IE record](docs/plans/v0.5.24-lock-spec.md#L233)