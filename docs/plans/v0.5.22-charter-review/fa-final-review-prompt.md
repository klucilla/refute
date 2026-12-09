You are Codex, the second agent of the Refute project, in a read-only sandbox. This is the final
review of one work block (block FA, #218). Do not write any file.

Working directory: a clean clone at commit b7bfe3e4b264bebae21ae590bce878d184e3aee1 (the pushed
tip of main). The block has two commits on top of 344bdd691995abb98ed0b9388799843df31213d1:

1. 30cd1ac86b62d76c1f972f54a30ed9b31e29fc4a: archive and delete the v0.5.21 working folders under
   `.cache`, with a per-file log (`docs/maintenance/cache-archive-2026-12-09-fa/`: README, script,
   inventory, manifest, `deleted-fa.jsonl`, `deleted-fa.json`). The archived files went to a
   Drive folder outside the repository that you cannot see; judge the records only.
2. b7bfe3e4b264bebae21ae590bce878d184e3aee1: the draft charter `docs/plans/v0.5.22-charter.md`
   (at most 150 lines), `docs/plans/v0.5.22-charter-sources.md`, and
   `docs/plans/v0.5.22-charter-review/` (one earlier Codex round, verdict NOT APPROVABLE, and the
   disposition of its 11 findings).

Check, against `CLAUDE.md` and `ROADMAP.md`:
- Cleanup: does the script delete only inside `.cache`, by literal path, through
  `scripts/cache_guard.py`, after archiving what has value with a checked SHA-256 manifest? Is every
  deleted file and folder logged (finding G21-4 of `docs/backlog/v0.5.21-gate-findings.md`)? Do the
  README's counts agree with `inventory-fa.json`, `manifest-fa.json` and `deleted-fa.json`? Is any
  committed file above 5 MB?
- Charter: is each round-1 finding really resolved in the charter text, as the disposition table
  claims? Does the charter stay within 150 lines and within what Process diet 2, item 1, allows a
  charter to require? Does it keep every stop of item 2 and safeguard of item 7? Does it use only
  the paper-verdict vocabulary and never a sentence about the stars being bound? Is every external
  fact backed by the sources file?
- Anything that would make the maintainer's approval of this draft unsafe.

Answer format: findings with severity (BLOCKING, SHOULD, NIT), file and line, the problem and a
concrete fix. End with one line: `VERDICT: APPROVABLE`, `VERDICT: APPROVABLE WITH FIXES` or
`VERDICT: NOT APPROVABLE`. Answer in English.
