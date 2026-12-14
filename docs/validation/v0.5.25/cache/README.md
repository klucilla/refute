# The private outputs of v0.5.25: what is kept, what was archived (2026-12-14, block HR)

**Nothing was deleted.** `.cache/v0525/` holds 62 files, 5,012,761 bytes. The transcription could only be made again by a new approved execution, a rerun; the audit's outputs are the auditor's record:

| Folder | Files | What it is | Still in use |
|---|---|---|---|
| `e3b-out/` | 1 | E3b's transcription of the preprint's five pages, SHA-256 `d164281ff6f05ca1de898625b52bd30537b2ddabe087605be6478c3bb2ecede5` | yes: evidence of criterion 1, named in `evidence.json` |
| `e3-out/` | 4 | E3's outputs. Three are in git, byte for byte ([`e3/`](../e3/README.md)); the transcription is the same file as E3b's | no: repeated copies, kept because the record of E3 names the place |
| `kept-audit/` | 57 | the test outputs that the [external audit](../../../plans/audit-2026-12-12-external/README.md) of 2026-12-12 made and cites, and their list; kept in block HO, when the audit's work folder was deleted | no |

**Archived:** all 62, to the project's folder in the Drive, subfolder `v0525-cache-2026-12-14`, by [`archive.py`](archive.py) (its layout was tidied for the linter after it ran). Each copy was read back and its SHA-256 is that of the source
([`manifest.json`](manifest.json), SHA-256 `b96ec0270e729164164c14a18dac81f481c832544f336ebb0486f2d7bd7e7950`). The transcription is private: it holds the text of the preprint's pages.

The clones and work folders of the phase's executions were deleted in earlier blocks. Those of the tests of blocks HP and HQ are in other folders of `.cache/` and were not touched here.
