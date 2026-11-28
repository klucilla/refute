# D1, D2 and block AA: Codex's review of the launcher version and the four tools

> **Labels:** `exploratory`, `method_status: not_validated`.

Under the maintainer's decisions D1, D2 and block AA (#218, recorded at comment 7240923686), the
agent wrote, before any of them ran:
- `tools/launch_v5.py`: launch_v4.py unchanged, with the 6 GB download ceiling of the approved
  amendment 5b and the network kind `zenodo`;
- `tools/zenodo_record_check.py` (D2), `tools/vm_d0_compare.py` (AA2), `tools/vm_d0_archive.py`
  and `tools/vm_cleanup.py` (AA3), each with its unit in `units/`.

**Two rounds, read-only, in one thread** (`01a222a3-a5d7-76f2-9198-8521ff547c65`):
- **Round 1: `REFUTED`, five findings.** All five were applied:
  - an extra journal field removed from the launcher;
  - the cleanup rewritten: a gate on the D0 archive, `lstat`/`realpath` checks, a walk that
    follows no link, the protected folders never entered, only the checked inventory deleted, and
    the final check always recorded;
  - duplicate manifest rows rejected, with the CSV parsed and hashed from the same bytes;
  - an exclusive-create archive gated on AA2;
  - a stricter Zenodo check.
- **Round 2: `REFUTED`, five findings,** about races and residual cases. They were applied without a
  third round, because the default is one round:
  - each file is validated and hashed again right before its removal;
  - a Drive copy counts only if it is a plain file that resolves inside the Drive folder and is not
    the source itself;
  - the D0 manifest on the Drive is checked by the gate;
  - the ancestors are validated before any listing, and the final verification is protected;
  - the archive is made resumable;
  - the note file's path is fixed, read once, and hidden HTML text is ignored.
- **Not applied, a residual risk stated in the tool:** round 2's finding 1 asks to delete through
  held handles with renames and writes blocked. The tool instead re-checks each path, its
  ancestors and its bytes right before the removal. A race between that check and the removal
  remains possible in principle. The launcher's lock serializes the phase's units on this machine.
- **Not pinned:** the note file's SHA-256 is not written in the code, because no hash may be typed
  (P4). The meter records it in the journal (`extra_files_sha256`) and the tool prints it.
- **Tokens:** round 1, 415,194 input (370,944 cached) and 5,795 output. The round-2 events file
  reports the thread's usage as 681,088 input (620,288 cached) and 8,982 output; a resumed thread
  may report cumulative usage.

## The files

Each file is a byte-for-byte copy made by the meter's unit `store-file`.

| File | Bytes | SHA-256 |
| --- | --- | --- |
| [`r1-prompt.md`](r1-prompt.md) | 2,980 | `c83e45caf5e9c72d8c11822e19e5890f655a7079c33ec6e5154f1d828014ec1e` |
| [`r1-answer.md`](r1-answer.md) | 4,202 | `3f044409adb3fda3f710f9a9737723dc947c068723d5d87a37bdd7bc595a9e16` |
| [`r2-prompt.md`](r2-prompt.md) | 2,276 | `8c976408e3d45429563f345f86ab468555501d2cc2a5cf6630617ab786788978` |
| [`r2-answer.md`](r2-answer.md) | 2,950 | `b9b19342cb7192b482bd50f9a1d6db923451f090ec704a0d41c511e73e416473` |
