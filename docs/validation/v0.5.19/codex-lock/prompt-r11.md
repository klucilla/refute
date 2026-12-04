# Codex review, v0.5.19 corrected blind package, pool rule amendment 1 (revision 2), charter amendment 1 and runner revision 10, lock round 11 (budget round 16 of 20) (#218, #224)

Same rules as rounds 1 to 10: read only, sandbox read-only, no network, no file changes, no Python
that fetches data. The working folder is a clean checkout at commit
`0a7eae50f37e05ad19b21e7aa46fa09a1036f08b`. Review `git diff 9f20bd3b 0a7eae50` (your round 10 was
on `b0eef6cd`; `9f20bd3b` only stores your round-10 prompt and answer). The frozen harness, its
pinned files, `src/` and the dependencies are unchanged. No lock, seed or ordering is created.

**What the maintainer decided after your round 10** (AMENDPREP-V0519, #218 comment 7409573501,
stored by `docs/validation/v0.5.19/lock/tools/approval_record.py` in
`docs/validation/v0.5.19/lock/sources/amendprep-v0519.json`; binding, check its implementation, do
not reopen it):

1. Continue toward the lock through amendment 1.
2. Fix the package per your round 10: a reviewer copy with no earlier verdicts or decisions; only the
   decision extracts the reviewer needs; the first-positive rule as the first verified PUBLIC
   non-zero count, whatever its companion; raw-response retention written out; the evidence is the
   witnessed bracket, with `t_obs_release` strictly after the lock push as a required supporting
   condition (the S107 and S108 controls show `t_obs_release` before the first plane load); a
   release before the lock withdrawn before the post-lock zero count is a declared limit.
3. Charter amendment 1: if amendment 1 is adopted it replaces revision 3's §2 for this phase; the
   Codex budget of §8 rises from 20 to 30; it states that no #224 data for v0.5.19 are known; the
   maintainer approves it, citing its SHA, after the blind review.
4. Codex: at most two rounds (budget rounds 16 and 17). Then the adviser runs the blind review
   covering both texts.
5. If the blind review returns NOT_APPROVABLE, the maintainer decides whether to end the phase with
   the measurement 'not run'.

**What changed.**
- `docs/plans/v0.5.19-pool-rule-amendment-1.md`, revision 2 (authoritative; carries the history of
  your rounds and the decisions). §3 is your round-10 replacement text plus the supporting condition.
- `docs/plans/v0.5.19-amendment-review/amendment-blind.md`: the reviewer copy. Its blocks between
  `<!-- identical:begin NAME -->` and `<!-- identical:end NAME -->` are byte-identical to the
  authoritative amendment's (checked by `lock/tools/amendment_package.py`); the rest is neutral.
- `docs/plans/v0.5.19-amendment-review/decision-extracts.md`: literal quotes of the decisions the
  reviewer needs, each checked as a substring of its stored record.
- `docs/plans/v0.5.19-amendment-review/roadmap-how-phases-work.md`: the ROADMAP section only.
- `docs/plans/v0.5.19-charter-amendment-1.md`: binds the amendment and the reviewer copy by SHA-256.
- `docs/plans/v0.5.19-amendment-review/prompt.md` and `MANIFEST.json`: 15 files; the prompt carries
  a `git archive` command that exports exactly the manifest's files. `amendment_package.py check
  --head` passes on `0a7eae50`.
- `docs/validation/v0.5.19/tools/runner19.py` revision 10 (schema `refute-v0519-runner-8`):
  `sector_eligibility` applies the supporting condition only (no comparison of the counts' times
  with `t_obs_release`); `tap_get` refuses a declared Content-Length that differs from the bytes
  received (your round-9 finding 2); `tap_release_of` accepts ASCII digits only and treats a value
  that does not convert as no parse (round-9 finding 3); round-9 finding 1 is retired.
  `tests/test_v0519_runner.py`: 158 passed (JUnit).
- `docs/validation/v0.5.19/lock/protocol-draft.md` revision 10 (`lock/tools/build_protocol.py`):
  section 1e, section 4's eligibility under amendment 1, section 10 item 1.

## Questions

- **Q1 (blindness).** Is the package blind and complete: does any file in the manifest (the prompt,
  the reviewer copy, the extracts, the charter amendment, the ROADMAP excerpt, the eight evidence
  JSONs) reveal one of your verdicts, a decision's deliberation or a conclusion that would anchor
  the reviewer? In particular, the evidence JSONs keep `authority` fields that name decisions
  (for example `SOURCE-V0519 item 1`) but carry no verdict text; is that acceptable, or must they
  leave the package? Does the manifest list every file the reviewer needs to judge both texts?
  `Q1: YES` or `Q1: NO`.
- **Q2 (coherence).** Are pool rule amendment 1 (revision 2) and charter amendment 1 coherent with
  each other, with charter revision 3 and with pool rule revision 3 (the §3 pin superseded for
  lines 33 to 36 only), and faithful to AMENDPREP-V0519 items 2 and 3? Are the limits of §4
  accurate and complete? `Q2: YES` or `Q2: NO`.
- **Q3 (the code).** Does `runner19.py` revision 10 implement amendment 1's §3 exactly: the first
  verified PUBLIC count above zero decides whatever its companion and no later round replaces it;
  any verified count above zero before a zero pair leaves the sector unresolved; every count query
  keeps request, URL, raw response, UTC times and SHA-256; the supporting condition (whole answer,
  rows not fewer than the first PUBLIC count, every row dated, i.e. `n_dated == n`, earliest
  `t_obs_release` strictly after the lock push, no comparison with the counts' times)? Is
  `n_dated == n` the right reading of "every row dated"? Does the lock draft describe the code
  faithfully? `Q3: YES` or `Q3: NO`.
- **Q4.** Anything else that could make the blind review or a later adoption unsound.

**Blocking criterion** (as in round 10): a finding is blocking only if it could change a recorded
outcome, admit an exposed or ineligible star, allow a second attempt, or lose a record; for the
package, also a defect that would make the blind review not blind, not reproducible from the
manifest, or answer a different question from the one AMENDPREP-V0519 sets. If you find blocking
items, one more round (budget round 17) is allowed after they are applied; give the exact text.

## Answer format

Start with one line `VERDICT: APPROVABLE` or `VERDICT: NOT_APPROVABLE` (both texts, the package and
the code as ready to hand to the adviser for the blind review). Then `Q1:` to `Q4:` with reasons;
an exhaustive list of numbered blocking findings, each with its harm, file and lines, and the exact
old and new text of the fix; then non-blocking findings, also with exact text.
