Read-only review of one diff: `git show 55e83084 -- docs/validation/v0.5.28/drive_c1.py` (a new 59-line driver).

Context: `docs/plans/v0.5.28-charter.md`, section 2, item X1. The driver must call `compare()` of `calibration/v0.5.27/compare/run_c1.py` (identical to commit 6d48396f) unchanged, replacing only `main()`'s lock check (`bundle.load`): the bundle on disk must equal V's blobs, the snapshot has commit = V and lock_sha256 = None, and `main()`'s other refusals stay.

It will run once, offline, never again: `python -I -B docs/validation/v0.5.28/drive_c1.py --clone <fresh clean clone of V> --repo <author's local repo> --out <new folder>`.

Question: is there a blocking defect, meaning a concrete way it would crash, refuse wrongly, evaluate code or bytes other than V's, or write outside `--out`? Say BLOCKING or NONE first, then each finding with line, scenario and the smallest fix. Be brief.
