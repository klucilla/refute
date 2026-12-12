# E2: the input check (block HL, 2026-12-12)

E2 ran once, from a clean clone of `3de83af36d68490354c66434a368d905ce00fbf8` (the corrected manifest), after that commit's full
CI passed ([run 48942796580](https://github.com/klucilla/refute/actions/runs/48942796580)). **It passed:** the pinned commit, its
1,034 tree entries and 1,014 blobs by their recomputed git SHA-1, the author's script, the preprint by size, MD5 and SHA-256, and
the manifest. The 11 input files are those of `calibration/v0.5.24/inputs.json`. Entries: [`../run-log.jsonl`](../run-log.jsonl).

[`inputs.json`](inputs.json) is its output, SHA-256 `0f49bb72dcd8a7c74664c7bd4a100f4eebb29f17a54e5f390edfd2b66efdb9c2`.

## Limits carried (charter, section 2)
- v0.5.22: 'closed with declared limits (lock not reached: freeze review NOT APPROVABLE with 5 blocking findings, LOCKPREP-V0522, item 2; gate REFUTED: criteria 1, 2, 3 and 5 not met, criteria 4 and 6 met; no verdict for C1 to C3; census exploratory: 362 of 715 matched Gaia DR4 vari_planetary_transit sources with a SPOC 2-minute light curve; findings tracked in docs/backlog/v0.5.22-freeze-review-findings.md)'
- v0.5.23: 'closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 7/7/6 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (C1-33 exponent sign), criteria 2 to 5 not met; revalidation 54 of 54 unchanged; no verdict for C1; findings tracked in docs/backlog/v0.5.23-lock-spec-findings.md)'
- v0.5.24: 'closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 12/10/8 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (page match across a line break, G-2), criteria 2 to 5 not met (2: lock not reached; 3 to 5: not run); revalidation 54 of 54 unchanged (check-3); no verdict for C1; findings tracked in docs/backlog/v0.5.24-lock-spec-findings.md)'
- "the author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the author's".
  This is not a blind confirmation.
