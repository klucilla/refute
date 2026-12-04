# Codex review, v0.5.19 pool rule amendment 1 and its blind-review package, lock round 10 (budget round 15 of 20) (#218, #224)

Same rules as rounds 1 to 9: read only, sandbox read-only, no network, no file changes, no Python
that fetches data. The working folder is a clean checkout at commit
`b0eef6cd92aac5b21e154dce2930b0a4b72345ee`. Review `git diff 429fb696 b0eef6cd` (your round 9 was
on `429fb696`): `4859ca75` stores your round-9 prompt and answer and adds
`docs/plans/v0.5.19-pool-rule-amendment-1.md`; `b0eef6cd` adds
`docs/plans/v0.5.19-amendment-review/prompt.md` and `MANIFEST.json`. The runner, the lock draft,
the frozen harness, its pinned files and `src/` are unchanged. This is the last round SOURCE-V0519
item 3 allows in this block: a finding you report is not fixed and re-checked here; it goes to the
maintainer at the stop.

**What SOURCE-V0519 item 2 asks** (#218, comment 7398690642, stored in
`docs/validation/v0.5.19/lock/sources/source-v0519.json`): after your round-9 `Q1: NO`, "the agent
drafts a dated amendment to pool rule §2 that accepts Refute's own witnessed bracket (ELIG-V0519)
as the dated evidence, declared as a rule change made with no #224 data known and citing every
earlier attempt", and the maintainer authorizes one fresh read-only Fable blind review of it by the
adviser (at most 400,000 tokens). The block asks you to check the package. The decisions
(LOCKPREP-V0519, ELIG-V0519, EVID-V0519, SOURCE-V0519) are binding: check their implementation; do
not reopen them. The amendment is text only; its adoption is the maintainer's stop.

**The package** follows the model of the v0.5.19 rule freeze review
(`docs/plans/v0.5.19-freeze-review/prompt.md` and `MANIFEST.json`): blind to the deliberations,
only the listed files, static, no internet, English, the three verdicts with the exact text of each
change, a cap of 400,000 tokens. The manifest was written by a script from the committed blobs of
`4859ca75` (checked equal to the working tree); it leaves out your rounds and every other
deliberation record, and lists the decisions and every evidence record in `lock/sources/`.

## Questions

- **Q1 (the amendment).** Does `docs/plans/v0.5.19-pool-rule-amendment-1.md` do what SOURCE-V0519
  item 2 asks: (a) is its old text exactly lines 33 to 36 of pool rule revision 3, and is the
  replacement faithful to ELIG-V0519 item 1 (the bracket's three parts, the push witnesses, "publicly
  available" as visibility to the anonymous API, missing or ambiguous evidence unresolved) without
  loosening anything else; (b) is it declared as a rule change with no data of this measurement
  known, accurately against the records; (c) does it cite every earlier attempt, accurately
  against your rounds 1 to 9; (d) are its limits (§4) accurate and complete? `Q1: YES` or `Q1: NO`.
- **Q2 (the package).** Is the package blind and complete: does the prompt leak a deliberation or a
  conclusion that would anchor the reviewer; does the manifest list every file the reviewer needs
  and none that is a deliberation record; do its bytes and SHA-256 match the commit named; are the
  questions the right ones for a rule change under `ROADMAP.md`, "How phases work", item 6?
  `Q2: YES` or `Q2: NO`.
- **Q3.** Anything else that could make the blind review or a later adoption unsound (for example
  the charter pinning revision 3 by SHA-256)?

**Blocking criterion** (LOCKPREP item 5, kept by SOURCE item 3): a finding is blocking only if it
could change a recorded outcome, admit an exposed or ineligible star, allow a second attempt, or
lose a record. For this text-only package, also mark as blocking a defect that would make the blind
review not blind, not reproducible from the manifest, or answer a different question from the one
SOURCE-V0519 item 2 sets.

## Answer format

Start with one line `VERDICT: APPROVABLE` or `VERDICT: NOT_APPROVABLE` (the amendment and the
package as ready to hand to the adviser for the blind review). Then `Q1:` (with (a) to (d)), `Q2:`
and `Q3:` with reasons; numbered blocking findings, each with its harm, file and lines, and the exact
old and new text of the fix; non-blocking findings.
