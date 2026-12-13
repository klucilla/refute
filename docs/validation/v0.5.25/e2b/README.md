# E2b: the input check, second attempt (block HO, 2026-12-13)

Approved by RERUN-V0525, item (a) ([#218, comment 7673938630](https://github.com/klucilla/refute/issues/218#issuecomment-7673938630),
[stored](../rerun-v0525-body.md)). E2b ran once, after E1b passed, from a second clean clone of
`96f8ddf408ccb90b57b8f9db1bf33495ce9baf5a`. Its entries are in [`../run-log.jsonl`](../run-log.jsonl). [E2](../e2/README.md), the first attempt,
stays as it is.

- [`inputs.json`](inputs.json), SHA-256 `89dcd9b9cc63ba63058c84f249931ee54d1c644fa91d2a693cccbbf66c79f5b3`: E2b's own bytes.

## Outcome
**Passed:** exit code 0. 1,014 blobs of the pinned tree verified, and the author's script, `SHA256SUMS`, the preprint and the
manifest are the pinned ones. The 11 recorded files (the ten that the manifest's expressions name, and `SHA256SUMS`) have the SHA-256 of E2 and
of the approval.
Against E2, the record also gives the SHA-256 of the pins, the manifest and the preprint as used.

## Limits carried (charter, section 2)
- v0.5.22: 'closed with declared limits (lock not reached: freeze review NOT APPROVABLE with 5 blocking findings, LOCKPREP-V0522, item 2; gate REFUTED: criteria 1, 2, 3 and 5 not met, criteria 4 and 6 met; no verdict for C1 to C3; census exploratory: 362 of 715 matched Gaia DR4 vari_planetary_transit sources with a SPOC 2-minute light curve; findings tracked in docs/backlog/v0.5.22-freeze-review-findings.md)'
- v0.5.23: 'closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 7/7/6 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (C1-33 exponent sign), criteria 2 to 5 not met; revalidation 54 of 54 unchanged; no verdict for C1; findings tracked in docs/backlog/v0.5.23-lock-spec-findings.md)'
- v0.5.24: 'closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 12/10/8 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (page match across a line break, G-2), criteria 2 to 5 not met (2: lock not reached; 3 to 5: not run); revalidation 54 of 54 unchanged (check-3); no verdict for C1; findings tracked in docs/backlog/v0.5.24-lock-spec-findings.md)'
- "the author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the author's".
  This is not a blind confirmation.
