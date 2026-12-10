VERDICT: NOT APPROVABLE

### Blocking findings

1. [package/b3_check.py:146](C:/Projetos/refute/.cache/fa/gbfreeze/calibration/v0.5.22/package/b3_check.py:146) **The b3 gate accepts incomplete or mismatched evidence.** The synthetic gate still passes when a valid case supplies a different lock hash, omits `containers_stopped`, and exposes `INCONCLUSIVE` in its public summary.
2. [compare/attribution.py:25](C:/Projetos/refute/.cache/fa/gbfreeze/calibration/v0.5.22/compare/attribution.py:25) **A network failure can become an author defect.** A traceback ending in a pinned script with `ConnectionAbortedError` is attributed to the author. That can turn C2 or C3 from `INCONCLUSIVE` into `NOT_REPRODUCIBLE`.
3. [compare/c2.py:152](C:/Projetos/refute/.cache/fa/gbfreeze/calibration/v0.5.22/compare/c2.py:152) and [compare/c3.py:85](C:/Projetos/refute/.cache/fa/gbfreeze/calibration/v0.5.22/compare/c3.py:85) **An OOM kill can inflate completed coverage.** With `oom=true` and exit code `0`, missing outputs count as completed failures in both claims, even though attribution correctly marks the command `unknown`.
4. [compare/c2.py:152](C:/Projetos/refute/.cache/fa/gbfreeze/calibration/v0.5.22/compare/c2.py:152) **A missing published file can produce the wrong verdict.** If an inventory path is absent from both trees after exit `0`, C2 records `absent` before checking the reference. With full coverage, that yields `NOT_REPRODUCED` where the spec requires `NOT_REPRODUCIBLE`.
5. [compare/c4.py:38](C:/Projetos/refute/.cache/fa/gbfreeze/calibration/v0.5.22/compare/c4.py:38) **C4 silently turns invalid observations into valid-looking counts.** A summary count of `8.9` becomes `8` and is reported inside the band. The package scan accepts the resulting integer.

### Non-blocking findings

1. [package/host.py:294](C:/Projetos/refute/.cache/fa/gbfreeze/calibration/v0.5.22/package/host.py:294) **A later Zenodo failure erases earlier provenance.** If the PDF verifies and the next download fails, the sealed record loses the PDF’s SHA-256 and verification count. This affects the separate archive report.

Selected offline tests passed. The review used read-only checks, without Docker, network access, or execution of the author’s code.