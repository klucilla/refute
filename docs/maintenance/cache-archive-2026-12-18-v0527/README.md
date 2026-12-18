# Cleanup of the v0.5.27 working folders under `.cache` (2026-12-18)

Step 5 of the maintainer's block message of 2026-12-18 (block 2 of v0.5.27, resumed). Folders: `.cache/v0527r`, `.cache/v0527b`, `.cache/v0527f` and `.cache/v0527g`,
with seven clean clones (of `54dbcbdb`, `c29513ad`, `6d48396f`, `ef3b7af0`, `70c45e90` twice, and `601072b6`). The script is [`archive_and_clean.py`](archive_and_clean.py),
adapted from block FA's; it deletes each file by literal path through `scripts/cache_guard.py`, after checking it against the inventory and, for an archived file, against its Drive copy.
Each step ran as one Python process from the project's interpreter, at BelowNormal priority, with free virtual memory above 10 GB (19.3 to 19.7 GB).

| Step | Result |
|---|---|
| `inventory` (head `cdd9d74d`) | 54,570 files, 6,517 folders, 3,966,040,433 bytes: 121 archived, 18 in the repository, 54,431 regenerable. All clone objects are in this repository. |
| `archive` | 121 files, 11,236,256 bytes, to `K:/Meu Drive/Pessoal/Projetos/refute/cache-archive-2026-12-18-v0527/`; every source and destination SHA-256 equal (`all_match: true`) |
| `clean` (2026-12-18T12:53:23Z) | 54,570 files deleted (3,966,040,433 bytes) and 6,521 folders removed, the four bases included |

The archived files are what the clones held beyond their commits (the v0.5.27 build before its commit, a charter draft) and the working records: prompts, answers, events,
logs and JUnit files of the reviews, the gate and the consultation. No file has a name of keys or credentials.

| File | Bytes | SHA-256 | Where |
|---|---|---|---|
| `archive_and_clean.py` | 13,290 | `cbea7ad760fa36d93bdeb6ecb28d411eff89e33305a3ca84c6150d7f50ec549a` | here and on the Drive |
| `inventory-v0527.json` | 455,788 | `6ca600be86909785f4c7f7967309a22a73e3f428ac8575002430b689b3798347` | here |
| `manifest-v0527.json` | 58,109 | `6d777050752f5a01d560ee58eebc8ae534ca10f3bdf3149d92adaafb8cfd59f1` | here and on the Drive |
| `deleted-v0527.json` | 289 | `4bf6892c04a2e846dab48c8c7bd42ef9514038a82a3972b4f0779e80ef4f4d0a` | here |
| `inventory-v0527.jsonl` | 11,727,072 | `2c4e2b1b916a6dc61bf6f082a48e04b459e3e934e0e630e376ccc8a8f15ba132` | the Drive only (over 5 MB), copy checked |
| `deleted-v0527.jsonl` | 8,921,900 | `a07dbb11ccf093ad421716b85a64abe1417795ddeb232382c495ca8a1e96f11f` | the Drive only (over 5 MB), copy checked; one line per deleted path |

**Kept:** `.cache/v0527c/` (the commit and test helpers and the draft of the closing comment, in use). `.cache/v0525/`, `.cache/vm`, `.cache/frozen/` and `.cache/hq/` were not touched.

**A deviation:** the `inventory` step was meant to run on CPUs 8 to 31, but setting the mask failed (a signed 32-bit value), so that read-only step of a few seconds ran
without the mask. `archive` and `clean` ran with the mask `0xFFFFFF00` (CPUs 8 to 31), checked before each waited.
