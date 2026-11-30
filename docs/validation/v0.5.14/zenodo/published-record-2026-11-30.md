# The published Zenodo record of v0.5.14 (dated record, 2026-11-30)

Labels: `exploratory`, `method_status: not_validated`. A separate dated record, as the close comment
asks: `metadata.json` and the approved report are not edited.

- **The record:** https://zenodo.org/records/24697706 (read through the public API,
  https://zenodo.org/api/records/24697706, on 2026-11-30, with no token).
- **DOI:** `10.5281/zenodo.24697706`.
- **State:** `done`, `submitted: true`; publication date `2026-11-30`; created
  `2026-11-30T21:46:02.961911+00:00` (all read from the API).
- **Created and published by the maintainer** from the approved package (choice Z), as the close
  comment records: [#218, comment 7292872697](https://github.com/klucilla/refute/issues/218#issuecomment-7292872697),
  item 5. The agent handled no Zenodo token.

## The files: published against local

Computed by [`check_published.py`](check_published.py) (the phase's run log, run 88) from the API's
answer and the local files.

| File (as published) | Published md5 | Local md5 | Local SHA-256 | Local file |
| --- | --- | --- | --- | --- |
| `LICENSE` | `24cdfc643588ce69f327946bb86ddeee` | `24cdfc643588ce69f327946bb86ddeee` | `ded5d2dc8cc209e1e6cc03f7c259ceac510a2e20a0f2918f6972798a727c7f87` | `deposit/LICENSE` |
| `MANIFEST-sha256.json` | `a7e0db93f2fb3c7f304c0af5fce7dcb0` | `a7e0db93f2fb3c7f304c0af5fce7dcb0` | `df4b6c95a5904778cb05482886b63fe1b7014fe18d95ccefed0a7f1a185de02f` | `MANIFEST-sha256-r2.json` |
| `README.md` | `44c17f813c54e808671a7413a6ec07c3` | `44c17f813c54e808671a7413a6ec07c3` | `c87ecb5852dc61f3f37f59b37b68842e19e8a027b1a38ec9ed468fb26014036b` | `deposit/README.md` |
| `bm-diagnostic-v2.json` | `a5825be0d4bad908a439043e836488d0` | `a5825be0d4bad908a439043e836488d0` | `4296271f62600a1f452b00cfcf0cd498245f8be1e92e62578761389c6fd06ac6` | `deposit/bm-diagnostic-v2.json` |
| `c4a-stage-a.json` | `6c63a262890ceb11d152018074433091` | `6c63a262890ceb11d152018074433091` | `44005540960c5f3b54c82a9bb98d049cdacff12b4fc7b468a9a296b77f5bdf4b` | `deposit/c4a-stage-a.json` |
| `make_table.py` | `1be37d644d203d9facae361e1b84780d` | `1be37d644d203d9facae361e1b84780d` | `ba3a4d5d662397210587b9b28d96c6f2663f4861088e13e0f3933640970faa1a` | `deposit/make_table.py` |
| `s3-result-r.json` | `d5dc4ea409144480db5beb7373ac425e` | `d5dc4ea409144480db5beb7373ac425e` | `69b98b33875ec88f3c02138a03ac0abb95499ecae7ad5b69e6593259551923da` | `deposit/s3-result-r.json` |
| `table1.csv` | `ddfb2bae7fd32f5518106d488b52668a` | `ddfb2bae7fd32f5518106d488b52668a` | `f262d2dd3deedbfab9538d66f0cc60d8188576938a85837620700b19b356d257` | `deposit/table1.csv` |

Eight files published; each equals its local file in md5 and size.

## The description: published against `metadata.json`

1. **The accepted change** (the close comment, item 5): "Proposed dataset license, pending the
   maintainer's approval:" became "Dataset license:".
2. **A second difference, whitespace only, inserted by Zenodo's description editor:** four newline
   characters, one between each `</p>` and the following `<p>`. The maintainer accepted it in the
   continuation of block CC (recorded in #218).

[`description_hashes.py`](description_hashes.py) (run 93) gives:

| Description | Characters | SHA-256 (UTF-8) |
| --- | --- | --- |
| Published | 3,023 | `35282aca856f0849e5e603d7f31416cc891a36b4b1d8e9e24fd471c11287d6c8` |
| Expected (`metadata.json` with change 1) | 3,019 | `bbc3ab37a667f33ddce350fd2080aec72ba7fbaf49c121a11c4fe229f4238835` |

`equal_after_phrase_change_and_newline_removal: true`: with the four newlines removed, the
published description equals the expected one exactly.

## The stored evidence

| File | Bytes | SHA-256 |
| --- | --- | --- |
| [`published-record-2026-11-30-api.json`](published-record-2026-11-30-api.json), the API's raw answer | 9,076 | `6d0eeacc2a07fd7616e4b2b1ea0ed67aa02369c0aa9ef0abb65f695a4814c730` |
| [`published-record-2026-11-30-check.json`](published-record-2026-11-30-check.json), the comparison report | 9,117 | `9399b2c24ff55c1058e086d3b88865032ce4a573de822a6d5e647e5858d3058f` |

Both were copied byte for byte from `.cache/v0514` (runs 94 and 95), and the `.cache` copies were
then deleted. The report's `description_ok` reads `false`, because the script accepted only change
1; this record and the maintainer's acceptance cover change 2. `check_published.py` was formatted
by ruff after its run (run 91); its logic is unchanged and the run log records the tool's command.

## The close comment, cited

[#218, comment 7292872697](https://github.com/klucilla/refute/issues/218#issuecomment-7292872697)
(by `klucilla`, created and not edited at 2026-11-30T21:46:15Z): v0.5.14 closed under the advance
rule, case (a); the gate `WEAKENED`, its two important findings tracked in #59; label 'closed; gate
WEAKENED (two important findings tracked in #59: the deletion guard of bz2_delete.py; CI's
network-dependent setup)'; the record created and published by the maintainer; nothing submitted to
RNAAS until a reader from the field has read the note.
