# Cache cleanup of 2026-12-09: block FA

Labels: `exploratory`, `method_status: not_validated`.

Block FA, step 1 (the maintainer's block message of 2026-12-09): the working folders of v0.5.21
(`.cache/v0521`, `.cache/v0521dz`, `.cache/v0521ea`, `.cache/v0521eb`, `.cache/v0521ec`,
`.cache/v0521ed`, `.cache/v0521ee`), whose results are stored in the repository since the closing
commit `344bdd691995abb98ed0b9388799843df31213d1`, were inventoried file by file, archived and
deleted. Every deletion is logged per file, as gate finding G21-4
([`docs/backlog/v0.5.21-gate-findings.md`](../../backlog/v0.5.21-gate-findings.md)) asks.

- **Script:** [`archive_and_clean.py`](archive_and_clean.py) (`inventory`, `archive`, `clean`),
  adapted from block DZ's. No scientific data was read; files were copied and hashed as bytes.
- **Inventory:** [`inventory-fa.jsonl`](inventory-fa.jsonl) (one line per file: path, bytes,
  SHA-256, kind) and its summary [`inventory-fa.json`](inventory-fa.json): 22,603 files in 2,836
  folders, 1,673,424,983 bytes; 112 to archive, 13 equal to a tracked file (`in_repo`), 22,478
  regenerable.
  - **Archived:** all of `.cache/v0521` (the demo runs, prototypes, run logs, `src` patches, drafts),
    the scripts, commit messages, Codex event logs, drafts and the CI job log of the other folders.
  - **In the repository:** the Codex prompts and answers of rounds DZ-7, DZ-final, ED-8 and
    ED-final, the gate's prompt and answer, and the gate copies that equal tracked files.
  - **Regenerable:** the three review clones, the JUnit files, the PID files and the superseded copy
    `.cache/v0521ee/gates/v0.5.21-review-record.md`. An empty file is never counted as `in_repo`.
- **Clone check** (Codex's review of block DW, round 1, finding 3), recorded in `inventory-fa.json`:
  `.cache/v0521ed/codex-ed8` (HEAD `33058389…`), `.cache/v0521ed/codex-ed-final` (HEAD `d60705be…`)
  and `.cache/v0521ee/gate-clone` (HEAD `92a64987…`).
  - Each was the top level of its own Git repository, had no stash, and every ref and reflog entry
    named an object this repository holds.
  - The two files Git reported as changed in `codex-ed8` were archived: the report draft and errata
    that Codex round ED-8 read.
- **Archive:** 112 files, 18,561,548 bytes, copied to
  `K:/Meu Drive/Pessoal/Projetos/refute/cache-archive-2026-12-09-fa/`. Every source, inventory and
  destination SHA-256 is equal ([`manifest-fa.json`](manifest-fa.json)); the same manifest and the
  script are on the Drive. After the runs, one line of the script was split for ruff (no change of
  behaviour), and the Drive copy was replaced with it. Its SHA-256 is
  `e6d7c2f2862dc2d2141c54c42dd9c90447b0819bc62782be67139f06d8ca6d8c` in both places.
- **Deletion** (2026-12-09T14:18:30Z):
  - Every file was deleted on its own, with `cache_guard.check(path, inside=<its folder>)` called
    right before each `unlink`. Each file was hashed again first: against the manifest and its Drive
    copy if archived, against the tracked file if `in_repo`, against the inventory if regenerable.
  - Then 2,843 folders were removed bottom-up, the guard called right before each `rmdir`: the 2,836
    folders inside and the seven folders themselves.
  - 22,603 files and 1,673,424,983 bytes were deleted.
  - [`deleted-fa.jsonl`](deleted-fa.jsonl) has one line per deleted file and per removed folder,
    written as each deletion happened. [`deleted-fa.json`](deleted-fa.json) is the summary.
- **Runs:**
  - The first `inventory` run was not pinned to CPUs 8 to 31, because of an error in the launcher's
    affinity mask. It was a hashing run of about a minute. Its output was overwritten after the
    classification was corrected so that an empty file is never counted as `in_repo`.
  - The second `inventory` run, `archive` and `clean` ran BelowNormal and pinned to CPUs 8 to 31.
  - The launcher did not capture exit codes. Success is read from each run's JSON output line, an
    empty error stream, and the files and logs it wrote.
- **Kept:** `.cache/fa` (this block's working folder), `.cache/vm` (never opened), and the folders
  the earlier cleanups kept.
