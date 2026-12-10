# v0.5.24 revalidation rerun of the 54 C1 rows (block IE, 2026-12-10)

OPEN-V0524, item 2; charter, section 5; lock-spec, section 3. One execution, `check-2` of
[`docs/validation/v0.5.24/run-log.jsonl`](../../../docs/validation/v0.5.24/run-log.jsonl), through
`launch.py` (job on CPU 8, below-normal priority, 300 s reserved), after the corrected sign test passed
and after the inputs check (`check-1`, passed). No manifest expression was parsed or evaluated.

- **Inputs** (the before-entry names every bundle file, the preprint, `pins.json` and the manifest
  by SHA-256 and the repository by its `HEAD` commit; the script's blob is pinned in `pins.json`, and
  its SHA-256 is in the after-entry and `revalidate.json`):
  - the preprint `.cache/v0522/inputs/pdf/tyc7188.pdf`, 156,395 bytes, SHA-256
    `cd8457178bd7e6fc05220e70a590d826c42a20414163771785a53bab71eef8c5` (the pin);
  - `check_paper_numbers.py` read from the pinned objects of `.cache/v0522/inputs/repo` (commit
    `5c1808b2979a8e8eb5b6e98c7fa8295d675609e2`), SHA-256
    `1abdd7863eb32f7dae124dcfb32e8d32d19f077599020c7b700a9dcda9494139`;
  - the manifest `calibration/v0.5.22/c1_manifest.csv`, SHA-256
    `c3b4a925793d7160de15ce38707ad049acae32c442ba46138633434cf5e7a9be` (the same bytes as
    `../c1_manifest.csv`).
- **Command:** `revalidate.py --pins --repo --pdf --manifest` (the launcher's `revalidation` entry
  point), which ran `pdf_pages.py` as a child process into `pages.txt` (SHA-256
  `4e380a8e6927e3d4907e7c68588b4b67c9013091ffb69ab7af45be94829940a7`, kept in `.cache/v0524/check-2/`,
  never in git), then `check_rows.py`. Exit codes 0, 0 and 0; the job used 0.06 s of user time and
  0.11 s of kernel time, cause `exited`.
- **Result:** [`revalidation.csv`](revalidation.csv) (SHA-256
  `497fca0e2b0d3607ab7c452ba7d74fa521a6f4a1a98df280f1fcb4042d3e6e66`) and
  [`revalidate.json`](revalidate.json) (written with CRLF line ends, SHA-256 `8db799d8…` in the
  after-entry; stored by git with LF, the same text, SHA-256 `1966f328…d8c9e8`): **54 rows, the exact IDs, all `unchanged`, none `unresolved`,
  none changed.** This result stays on record; criterion 1 is assessed on `check-3` (below).
  - The CSV is byte for byte the one of v0.5.23 (`calibration/v0.5.23/revalidation/revalidation.csv`),
    and the page text has the same SHA-256: with the minus signs kept, every row still matches its
    printed text. The five excerpts that now keep a minus or a hyphen (C1-31, C1-33, C1-36, C1-42, C1-49)
    carry it on the page too.
  - The four checks of `check_rows.py` and their exceptions are those of v0.5.23
    (`calibration/v0.5.23/revalidation/README.md`), unchanged except for the sign handling of
    lock-spec, section 3.

## check-3 (block IF, 2026-12-10; DECIDE-V0524-R1, item 2)

One execution, `check-3` of the run log, through `launch.py` as above, after the numeric-boundary fix
of B8 (lock-spec round 1) and its regression test were committed (`d7f37577`) and pushed
(`65716bd5`). The same inputs and command as `check-2`, plus `--pages-sha256
4e380a8e6927e3d4907e7c68588b4b67c9013091ffb69ab7af45be94829940a7`: `revalidate.py` compares nothing
unless `pages.txt` is that pinned page text.

- **Result:** [`revalidation-check3.csv`](revalidation-check3.csv), SHA-256
  `497fca0e2b0d3607ab7c452ba7d74fa521a6f4a1a98df280f1fcb4042d3e6e66`, byte for byte `check-2`'s, and
  [`revalidate-check3.json`](revalidate-check3.json) (SHA-256 `fcee9f4fbacb92496e317504b84fb21ff2a1ff871d339126b0a004d22e759b4e`, the same page text):
  **54 rows, all `unchanged`, none `unresolved`; no row changed from `check-2`.** Exit code 0, cause
  `exited`; 0.16 s of user time, 0.09 s of kernel time. **Criterion 1 is met on `check-3`.**
- The eleven rows whose excerpt starts or ends on a digit (C1-03, C1-10, C1-21, C1-47; C1-11, C1-13,
  C1-31, C1-33, C1-42, C1-50, C1-51) each have a match on their page that no number continues.
