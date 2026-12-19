# v0.5.29 build: records (block 1)

The bundle is [`calibration/v0.5.29/`](../../../../calibration/v0.5.29/README.md), copied from `calibration/v0.5.27/` at V = `6d48396fd5898c5aa0f6ee4aeb39ba52a3b539b1` with only
the changes of the charter's section 5. Tests run through `scripts/run_tests_affinity.ps1` (CPUs 16 to 31) under the memory guard (floor 20 GB), pytest's temporary folder
outside the project, as in CI. Counts are from JUnit; in the stored copies the hostname, the system temporary folder, the home folder and the user name are replaced by `<host>`, `<temp>`, `<home>` and `<user>`,
and the line ends are LF; nothing else changes.

## The comparison path, byte for byte V's (SHA-256 of the file here and of the blob at V, equal)

| File | SHA-256 |
|---|---|
| `c1_manifest.csv` | `9d7ec59c77eeb3852e3447938ce781e0cd876fb45ff850eb3bc24f963a294225` |
| `pins.json` | `cc2e89d34d7436f89f15d39f59b78cbd17f0bce511c27fb55f1da5e8be9f4d50` |
| `expected_inputs.json` | `89dcd9b9cc63ba63058c84f249931ee54d1c644fa91d2a693cccbbf66c79f5b3` |
| `inputs.py` | `07c66e7c7f368c686498c4460377b8e71d148459ad0976fc5fc40fb93a74bfc3` |
| `compare/c1.py` | `d8188ecd0fc5cb47c5180a4a6827fa846fe5fe8c155ca2845d6f6165aeaa3b68` |
| `compare/run_c1.py` | `562ccea285f1e5977338e915c277a85518d02da5f858ebd71c13bec506c070ab` |
| `evidence.json` | `1b0797d3b78e7cf254ddd81d290921384f50df8911265dbe42306ac6828ccee2` |

`compare/verdict.py`: the docstring and everything from `COUNTERS =` to the end are V's (`test_what_is_carried_is_byte_for_byte_that_of_v0527`).

## The fixes of F1 and F3: fail at V, pass here

| Run | Commit | JUnit (tests, failures, errors, skipped) | File, SHA-256 as stored |
|---|---|---|---|
| step 2's tests `test_v0529_f1_reproduced.py` and `test_v0529_f3_reproduced.py`, unchanged, in a clean clone of V | V | 3, 3, 0, 0: F1 `[compare]` and `[.]` "the lock check passed a clone whose ... is a junction to another clone"; F3 "the comparator's own package is refused: ['row R5: its error does not agree']" | [junit-b-tests-at-V.xml](junit-b-tests-at-V.xml), `da8f1e706d3a0a6ffbac836856feee47c4111fc06aa80c46abc7ecfe0243808d` |
| `tests/test_v0529_run.py`, with the ported `test_f1_*` (2 cases), `test_f3_*` (6 cases) and `test_a3_*` | the build commit | 356, 0, 0, 0 | [junit-test_v0529_run-build.xml](junit-test_v0529_run-build.xml), `92e642c89630397418e718c27d69abe7d2342e52b12d98734933c40a34e44462` |

## The hash check of the reused records (charter, section 5)

`check_bundle.py evidence` in the working checkout: `pass: true`, no problem; 13 records, 12 tools and the private transcription checked; `evidence.json`
`1b0797d3…`; its anchor `calibration/v0.5.25/evidence.json` at `703914d340c690ba66461c66833ae37c1828f36b` has SHA-256
`2baa3dbf5437ea8c2632ad873a2c79407d99f07f7f046145259f7fc252acfa4c`, at that commit and in the checkout. Receipt: [evidence-receipt.json](evidence-receipt.json),
`d0dc3c44f3ec9173ff4d5e6f9a89445f03b3ebaa36fa35c8ecd873cf2f59b068`. It opened no file of the author's.

## Size

Python of the bundle against V: +49 and −21 lines over seven files (`check_bundle.py` 1, `compare/bundle.py` 3, `compare/package.py` 7 and 3, `compare/verdict.py` 21,
`dossier.py` 2, `gen_claim.py` 9 and 6, `logger.py` 6); `claim.yaml` regenerated; `README.md` rewritten. `tests/test_v0529_run.py`: 2,364 lines, +100 and −26
against `tests/test_v0527_run.py` at V.
