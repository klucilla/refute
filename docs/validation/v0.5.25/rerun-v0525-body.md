RERUN-V0525 96f8ddf408ccb90b57b8f9db1bf33495ce9baf5a

The second attempt of E1, E2 and E3 of v0.5.25 (charter `docs/plans/v0.5.25-charter-r2.md`, sections 4.6 and 9; OPEN-V0525, items 4 and 10). Each decision has its own approval. All three run with the tools of one commit: `96f8ddf408ccb90b57b8f9db1bf33495ce9baf5a`, whose full CI passed (`scripts/ci_evidence.py 96f8ddf408ccb90b57b8f9db1bf33495ce9baf5a --level full`: run https://github.com/klucilla/refute/actions/runs/49034196409, 32 jobs, all success).

**What was known when this was written.** The first attempt: E1 resolved 54 of 54 rows, E2 passed, and E3 matched 53 rows and left C1-33 `unresolved` (`docs/validation/v0.5.25/e1/`, `e2/`, `e3/`). The tools were then corrected three times, each correction with a synthetic control that failed before and passes after, and with no named execution in between:
- the six findings HL-1 to HL-6, and the four blocking findings of that block's review (`tools-hm/`, `round-review-hm/`);
- the findings A05 and A04 of the external audit of 2026-12-12 (`docs/plans/audit-2026-12-12-external/`, `tools-hn/`): an unknown use is a stop and never zero, and each input is read once. Its finding M01 was the installed `filelock`, now the version of `uv.lock`;
- the four blocking findings of the last review (`round-review-hn/`), on the recorder, and one more case of the first of them, found by the agent on re-reading: the recorder opens its log to write before it reads any input.

The last review read the recorder whole, with the corrections of the review before it. The corrections of its own findings, and that last case, were not read by any review. They change what the recorder records and when it stops, not the audit's rule, the matching, the manifest, the pins or the marked forms: on synthetic inputs the tools write the same table, rows and transcription as before. The rule that may resolve C1-33 (HL-6) was written after E3 and with the layout around C1-33 known: the second attempt is not an independent test of that rule.

**(a) The second attempt.** Once each, in this order: E1b, E2b, E3b.

Common procedure, for each one, with `<name>` = `e1b`, `e2b` or `e3b`, `<ID>` = `E1b`, `E2b` or `E3b`, and `<comment>` = the number of this comment, from the working checkout:
1. `git clone --no-local --no-checkout . .cache/v0525/<name>`, then `git -C .cache/v0525/<name> checkout --detach 96f8ddf408ccb90b57b8f9db1bf33495ce9baf5a`. The agent checks that `git -C .cache/v0525/<name> rev-parse HEAD` gives exactly that commit.
2. `.venv/Scripts/python.exe -I -B .cache/v0525/<name>/calibration/v0.5.25/record.py <ID> --main . --approval <comment>`. Before the command starts, the recorder itself reads and hashes the author's script and the preprint and, for E2b, `SHA256SUMS` and the files that the manifest names, for the before-entry: these reads are part of the approved execution (C-39). It then starts the command below from the clone (`.venv/Scripts/python.exe -I -B` and the arguments given), on CPUs 8 to 31, at BelowNormal priority, and writes the after-entry.
3. The recorder starts nothing after an execution whose use is unknown or that was interrupted. From E1b on, these count as such: a disk part, an output or the CPU time that cannot be measured; a required output that is missing after exit code 0; an input used whose SHA-256 the execution's own record does not give after exit code 0; and one whose SHA-256 is not that of the before-entry. If the disk cannot be measured before the start, both entries are written, the command does not start, and the attempt is spent.
4. The outputs are copied with their SHA-256 checked; the clone is then deleted through `cache_guard`, so that only one exists at a time. The disk count expected in the before-entry is about 0.86 GB (a clone of 0.56 GB, the inputs, the outputs' allowance), under the bound of 1 GB and the cap of 2 GB; if the entry shows `within_bound` false, the work stops after that execution.

`R` is `.cache/v0522/inputs/repo` and `F` is `.cache/v0522/inputs/pdf/tyc7188.pdf`. Inputs common to the three, by SHA-256:

| Input | SHA-256 |
|---|---|
| `c1_manifest.csv` | `9d7ec59c77eeb3852e3447938ce781e0cd876fb45ff850eb3bc24f963a294225` |
| `pins.json` | `cc2e89d34d7436f89f15d39f59b78cbd17f0bce511c27fb55f1da5e8be9f4d50` |
| `record.py` | `73552427466ad36eda218752ca5aadc82908ee268f593d561cbc657a2b32d450` |

- **E1b, the audit.**
  - **Reason:** HL-1 (the author's zero tolerance is `rel:0.0` in C1-08, C1-22 and C1-29, so the manifest changed), HL-2 (a tuple is not a list; an expression that is not the author's is `unresolved`), and C1-49, whose comparison the table must show as it is.
  - **Command:** `audit_b/audit_checks.py --pins pins.json --repo R --manifest c1_manifest.csv --out e1`. The file is new: `audit/` is the first attempt's record.
  - **Inputs:** `audit_b/audit_checks.py` `94a72c8f62e0756bf53bd01b48e461568dbe303c873cf110ec2093b9c555bc77`; `revalidation/grammar.py` `9023d1b9b7565a3afd3d735fad855b445961dcfb62c353adb18e7e59ca22bcbf`; `revalidation/tokens.csv` `c0a580844560e273c995acc703707a64b9c17935bff38c5719c92e1641c156f8`; `inputs.py` `07c66e7c7f368c686498c4460377b8e71d148459ad0976fc5fc40fb93a74bfc3`; the author's `check_paper_numbers.py` at the pin `5c1808b2979a8e8eb5b6e98c7fa8295d675609e2`: `1abdd7863eb32f7dae124dcfb32e8d32d19f077599020c7b700a9dcda9494139`. It is parsed as text, never run.
  - **Trigger:** this comment, with the full CI of the commit above passed.
  - **Passes** if the exit code is 0: 54 rows, none `unresolved`, and no change asked of the manifest. **Approved.**
- **E2b, the input check.**
  - **Reason:** HL-1 changed the manifest after E2, and HL-5 asks for the SHA-256 of the files read from the repository in the before-entry.
  - **Command:** `inputs.py --pins pins.json --repo R --pdf F --manifest c1_manifest.csv`.
  - **Inputs:** `inputs.py` as above; `compare/c1.py` `d8188ecd0fc5cb47c5180a4a6827fa846fe5fe8c155ca2845d6f6165aeaa3b68`; the preprint `cd8457178bd7e6fc05220e70a590d826c42a20414163771785a53bab71eef8c5` (156,395 bytes); the pinned repository; the 11 files in the table below, with the SHA-256 that E2 recorded in `docs/validation/v0.5.25/e2/inputs.json` (`0f49bb72dcd8a7c74664c7bd4a100f4eebb29f17a54e5f390edfd2b66efdb9c2`).

    | File at the pin | SHA-256 |
    |---|---|
    | `SHA256SUMS` | `88fadc65b6b52c50833df3c1957928c0e1a66b4d2200788504692b06f007d36a` |
    | `candidates_final.csv` | `a8a54b192221a5e2df9c9cdc046839e0da069df2e5ca52284738c10ed9f0f1da` |
    | `selection/out/s1_summary.json` | `27aa8e12486beae3c011e1c6da45a62c5097d56f3787437e6c4ae303a2dd043e` |
    | `selection/out/s2_summary.json` | `02403d657c7ebddddeef03b7ee39e42bb44e99aa91f5d24ff174e18eb31bfb7a` |
    | `selection/out/s3_summary.json` | `f612bc8b066afb9a484e702edfc452c680d01e4210292a1591e646e9de4fe3e0` |
    | `selection/out/s4_summary.json` | `fd4b683ca361b258701454692efeda10af397dd6d20d47b271896a50a1aedaa1` |
    | `selection/out/s5_summary.json` | `e08b15dbef966035962b0a53557a7d73b63428f8998883aafcef114f827d7d39` |
    | `selection/out/s6_summary.json` | `9698fd1b84e11be4fd40821842fad96a597b3a3b40ae431c63d1bd0e67be3467` |
    | `selection/out/s7_summary.json` | `b40b1e7048531286be133bc83d66b675491bdf91bfcf07b3f6ecfe2a1c10f63f` |
    | `selection/out/s8_summary.json` | `a5143655c69c933124912c5809a478c86386b4fc5f1e918ef28d1dfae2be92b8` |
    | `selection/out/s9_summary.json` | `e2afdb5ab8117f675f80e3a4bad16e2fccbc719cc2fcbe8dd1eac639543ff1e7` |
  - **Trigger:** E1b passed, and its use in the log is `known`.
  - **Passes** if the exit code is 0 and the 11 SHA-256 are those of E2. **Approved.**
- **E3b, the page check.**
  - **Reason:** HL-3 (a sign tight before a number and not read as its sign), HL-4 (the last line of a number), HL-6 (a numbered title after a full stop), and C1-33, left `unresolved` by E3.
  - **Command:** `revalidation/page_check.py --pins pins.json --pdf F --manifest c1_manifest.csv --out e3`.
  - **Inputs:** `revalidation/page_check.py` `49ba2aad2d769c797b29662ed344556a44c29c1b584231527a9b2a5e44384a62`; `revalidation/grammar.py` and `revalidation/tokens.csv` as above; `revalidation/pdf_pages.py` `bf00bc8773a3e0a884657d2a28e04f4fcb0ee2f3b169dfb6b2621b05f69021ec`, the file E3 used; the preprint as above.
  - **Trigger:** E2b passed, and its use in the log is `known`.
  - **Passes** if the exit code is 0 (54 rows `matched`) and the transcription has E3's SHA-256, `d164281ff6f05ca1de898625b52bd30537b2ddabe087605be6478c3bb2ecede5`: the PDF and the page reader are the same. **Approved.**

**(b) The names in the run log.** The second attempt is `E1b`, `E2b` and `E3b` in `docs/validation/v0.5.25/run-log.jsonl`, with `"attempt": 2` and the number of this comment, and its outputs go to `docs/validation/v0.5.25/e1b/`, `e2b/` and `e3b/` (E3b's transcription stays private, in `.cache/v0525/e3b-out/`, with its SHA-256 in the log). The entries and records of E1, E2 and E3 stay as they are. The report gives both attempts. **Approved.**

**(c) The caps of OPEN-V0525, item 10** (Process diet 2, item 1: one line of mine, before the work):
- scientific executions, failed and abandoned ones included, go from "E1 to E4 and 1 run" to "E1 to E4, E1b, E2b, E3b and 1 run";
- agent blocks to the close go from 4 to 8 (3 used: HL, HM and HN);
- every other cap stays (5.546 s of the 0.5 CPU-h used so far). **Approved.**

**(d) If it does not pass.** A row that is `unresolved` again, the same or another one, stays `unresolved`: criterion 1 is not met, the lock stays stopped, and the phase goes to the limits report. The same holds if one of the three fails, is interrupted, has an unknown use, asks for a change of the manifest, or does not meet its condition in (a); the ones after it do not run. There is no third attempt, and no correction between the three. A stop of the recorder before its before-entry (the clone at another commit or not clean, or the log not writable) comes back to me; no attempt is restarted without my approval. **Approved.**

**(e) Time box extension** (ROADMAP.md, "How phases work", item 3, recorded before expiry). The time box of v0.5.25 is extended from 2026-12-19T04:59:43Z to **2026-12-26T04:59:43Z**. Reason: the tools were corrected three times after two reviews and an external audit, and the second attempt, my two readings, the `src/` decision, the freeze review, the lock, E4 and the run still lie ahead. It shortens no reply period. **Approved.**

**Not approved by this comment:** E4, the lock, the run, any `src/` commit, any public text. If the three pass, my two readings of OPEN-V0525, item 5, are still needed before the lock, on a new reading sheet: the present one cites the earlier manifest.