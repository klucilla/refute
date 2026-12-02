# v0.5.17 block CV: Codex's check of the pool rule's revision 3 (one round)

Labels: `exploratory`, `method_status: not_validated`. Block CV, step 4 (#218, comment 7345799685),
under CLOSE-V0517 item 4 (#218, comment 7345770289): one round, only to check that revision 3
applies item 4 and nothing else.

| | |
| --- | --- |
| Reviewed | `cab9402da567a07c784919ea0e4002b1be34f172` (the pool rule's revision 3, the specification's B3 alignment and their errata entry, against `ba524b60`), in a clean detached checkout under `.cache/v0517cv/` |
| Prompt | [`prompt.md`](prompt.md), 2,522 bytes, SHA-256 `aaec8c37b034e032744365248f49557fe116d2e0da23240720c0dcfdb6cd40eb` |
| Answer, unchanged | [`answer.md`](answer.md), 766 bytes, SHA-256 `5817da9fefda98403da8b8529bb2b4167e1f6167541bef4768e15410a470ce6f` |
| Model | read-only sandbox, CPUs 8 to 31 (`codex_affinity.ps1 -Workdir`) |
| Thread | `01a236cd-0e84-7741-895d-ac5d7ee67715` (new) |
| Usage | 269,290 input tokens (235,392 cached), 1,939 output tokens (438 reasoning) |
| Verdict | `CHECKED`: revision 3 applies A1 and B1 only; §5 fixes the derivation in the lock and records the seed afterwards, before any TIC is ranked; the specification uses the maintainer's B3 wording plus a header note; neither text claims adoption or a review of revision 3; the errata entry is accurate |

Nothing to apply. This check is not the rule freeze review: neither rule is adopted, and both texts
go, as they stand, to the confirmatory phase's rule freeze review before its lock.
