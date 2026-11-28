# Correction, 2026-11-28: the two CSVs of `vm-archive/` are stored in git with LF line endings

The maintainer's decision AB1 (#218, block AB, recorded at comment 7241202507). Labels:
`exploratory`, `method_status: not_validated`. This is a factual record: it changes no rule and no
verdict. Neither CSV is recommitted, and `.gitattributes` is not changed.

## What happened

The maintainer wrote two CSVs on Windows, with CRLF line endings:
- `vm-admin-copy-source-hashes.csv`, at step A4 of #135;
- `vm-pre-d1-hashes.csv`, at step D0.

Both were copied byte for byte into `docs/validation/v0.5.13/vm-archive/`:
- the first under block X (commit `964e9a28053e8c870bccd270ea384281369348ec`);
- the second under block AA (commit `a96b65d864fcfc9ef7f4cf121d503c7e0f3d28a8`).

When they entered git, the rule `* text=auto eol=lf` of `.gitattributes` normalized them from
CRLF to LF. So the blob of each in git has another SHA-256 than the original bytes. The original
bytes' SHA-256 is the one recorded in the manifests and summaries.

**The content is the same, except the line endings.** For each file, the blob equals the original
bytes with every CRLF replaced by LF. The original bytes have no lone LF and no lone CR.

**The reference is the copies on the Drive,** in the folder `vm-decommission-2026-11-27`. Their
SHA-256 equals the recorded one.

## Each file

All values were read by the meter's unit `csv-eol-check` (run `csv-eol-check__8fe1acca2115`, tool
`tools/csv_eol_check.py`, committed before its run). The tool read:
- the original bytes in the working tree;
- the blob `HEAD:<path>` through `git cat-file blob`, with no filter;
- the Drive copy;
- the SHA-256 recorded in the committed summary.

| File | Original bytes (CRLF): size, SHA-256 | Blob in git (LF): size, SHA-256 | Size difference (CRLF pairs) | Drive copy | Recorded in |
| --- | --- | --- | --- | --- | --- |
| `vm-admin-copy-source-hashes.csv` | 256 bytes, `9b87e51bba480e3ac36656bbf2cb51d22324360697239648237408f377e11680` | 253 bytes, `201fe9841d499c36c221155c66f1f0856f1fb36e446f37509dae90bfa178f371` | 3 (3) | 256 bytes, the original's SHA-256 | `summary-admin-copy.json`, `a4_csv_sha256` (and the column `sha256_source` of `manifest-d0.tsv`) |
| `vm-pre-d1-hashes.csv` | 862 bytes, `3701e22e1e8274cba2bed67c35b9d3c826818f52a72abd44b7b2747e53cb134a` | 854 bytes, `407411c34fe613325a8097036ecfe9b768ba18eb4813ecb78626bb786a0ddc71` | 8 (8) | 862 bytes, the original's SHA-256 | `summary-d0.json`, `d0_csv_sha256`; `manifest-d0.tsv`; `d0-compare.json`, `d0_csv_sha256` |

For both files, the unit found:
- the blob equal to the original with CRLF as LF;
- the Drive copy equal to the original;
- the recorded SHA-256 equal to the original's.

## Impact

- **No data and no result change.** AA2's comparison and AA3's archive (`d0-compare.json`,
  `summary-d0.json`, `manifest-d0.tsv`) hashed the original bytes, as they are on the Drive.
- **To check a recorded SHA-256 against the repository,** hash the blob with LF turned into CRLF,
  or hash the Drive copy.
