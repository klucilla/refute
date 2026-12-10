# Convergent reviews: the proposal and its blind review

**Status:** adopted on 2026-12-10 by ADOPT-CR (#218, comment 7598037749), for phases opened after
that adoption; see "Adoption" at the end. The sections before it were written while the text was a
proposal. This record decides nothing.

## What it is

A rule change the maintainer proposed on 2026-12-10 (#218): how a Codex review that can stop a
charter, a lock-spec or a freeze classifies a finding as blocking, how a fix is shown, and how later
rounds are scoped.

- **The proposed text:** [`proposal.md`](proposal.md), stored as given, 2,194 bytes, SHA-256
  `a3ddd2f8f517213f6a1d7ba395855d57b310095254fe84863ec8c43c7545a0b5`, committed at
  `334b6dc5729db52d4adba09c744dde4c41032c44`.

## The blind review

A rule change needs a blind review before adoption (ROADMAP.md, "How phases work", Process diet 2,
item 6).

- **How it ran:** one new, read-only Codex conversation through `codex_affinity.ps1` (sandbox
  read-only, CPU affinity 8 to 31), thread `01a26104-b7f3-79c1-adbb-fa7496904209`, never resumed.
  Tokens: 262,782 input (216,576 cached) and 4,787 output. Its working directory was a clean, shallow,
  sparse clone of `334b6dc5` holding three files only: `proposal.md`, `CLAUDE.md` and `ROADMAP.md`.
  It received no conversation and no reasoning behind the proposal.
- **The question** (the maintainer's, verbatim in the prompt): (1) does it relax, remove or contradict
  any safeguard, non-negotiable rule or standing rule, quoting each; (2) is any wording ambiguous
  enough to be read in a way that weakens a safeguard; (3) where in `CLAUDE.md` and `ROADMAP.md` it
  should go and what text it would amend; (4) the final text the reviewer would adopt.
- **The prompt:** [`blind-review-prompt.md`](blind-review-prompt.md), 1,001 bytes, SHA-256
  `e0bf21c1026d3281c6ffbc53abc2fbcd58460d9ec86a207577fcd825f8da0151`.
- **The answer, unchanged:** [`blind-review-answer.md`](blind-review-answer.md), 10,255 bytes,
  SHA-256 `a5a8e2755163d505a46870c34d0a46c7497c35278cbe55c2f357867538e6f2ad`. Its own verdict line:
  "revise before adoption".

## The findings, one line each

1. **Stops:** items 1 and 5 make a concrete wrong-outcome scenario the only route to a block, so a
   missing approval, order proof or other mandatory stop could be ruled non-blocking and "never stop a
   lock".
2. **Evidence and coverage:** item 1 can be read to need a demonstrated wrong answer even where the
   defect is missing evidence; item 3's "parts the diff does not touch are not reopened" can bar
   review of unchanged text a fix interacts with, against "a fix that touches ... evidence also goes
   back".
3. **Reruns and third-party code:** item 2's fail-before, pass-after test is unclear where
   reproducing the scenario would need a rerun, protected data or a first run of third-party code,
   each of which needs its own approval; tests stay offline and synthetic.
4. **Sandbox, data and caps:** item 4's "no sandbox, no encryption and no resource metering" is too
   broad: Codex stays sandboxed, the machine rules bind every process, wall time and bytes cannot show
   CPU-h or peak-disk compliance, and "public" grants no access to a reserved or hidden target.
5. **Gate and tracking:** "every review prompt" can be read to reach the gate, whose prompt is fixed;
   a `WEAKENED` gate's issues must be GitHub issues, not only a backlog file.

The answer also says where the text would go (`CLAUDE.md`, after Process diet 2, item 7, with a
cross-reference in the Process diet's Codex bullet; `ROADMAP.md`, Process diet 2, item 6) and gives
the final text it would adopt, under its own heading.

## Proposal v2

The maintainer's second text (2026-12-10, #218), written after the first blind review. It names that
review's answer `answer.md`; in this folder the file is
[`blind-review-answer.md`](blind-review-answer.md).

- **The proposed text:** [`proposal-v2.md`](proposal-v2.md), stored as given, 3,973 bytes, SHA-256
  `b18cd32b5232f3d510587a2bd3cb091c7964d26f54d78b5b25a1357676a3c9a7`, committed at
  `27969de56530bce8b794c1bb3b6004484a9d68c0`.

## The second blind review

- **How it ran:** one new, read-only Codex conversation through `codex_affinity.ps1` (sandbox
  read-only, CPU affinity 8 to 31), thread `01a26156-e919-7603-9d32-0dd0d14a20cc`, never resumed.
  Tokens: 257,797 input (203,520 cached) and 4,140 output. Its working directory was a clean,
  shallow, sparse clone of `27969de5` holding four files only: `proposal-v2.md`,
  `blind-review-answer.md`, `CLAUDE.md` and `ROADMAP.md`. It received no conversation and no
  reasoning behind either proposal.
- **The question** (the maintainer's, verbatim in the prompt): (1) for each of the first review's
  five findings, is it addressed, quoting the v2 text; (2) does v2 relax, remove or contradict any
  safeguard, non-negotiable rule or standing rule, quoting each; (3) is any wording ambiguous enough
  to weaken a safeguard; (4) ADOPT AS IS, ADOPT WITH THESE EDITS (minimal edits, each with its
  reason) or DO NOT ADOPT.
- **The prompt:** [`blind-review-2-prompt.md`](blind-review-2-prompt.md), 1,266 bytes, SHA-256
  `1f8419df1a163ec22dd4a95b84a5a30a54f637ec10223f687ac2ac1a7c62ab3c`.
- **The answer, unchanged:** [`blind-review-2-answer.md`](blind-review-2-answer.md), 7,458 bytes,
  SHA-256 `391332aa14633fe330729755a1fd1e48f93051a4069732255efb195c1b3b8a06`. Its verdict:
  "ADOPT WITH THESE EDITS". Its links point to paths in the review clone, which no longer exists.

### The first review's findings, as the second review rates them

1. **Stops:** partly addressed.
2. **Evidence and coverage:** partly addressed.
3. **Reruns and third-party code:** partly addressed.
4. **Sandbox, data and caps:** partly addressed.
5. **Gate and tracking:** addressed.

### The edits it asks for, one line each

The answer lists them under "Safeguards affected and minimal edits"; each one's reason is that the
v2 wording could weaken a safeguard.

1. **Item 1:** replace the exclusive test ("blocks only if", "any other finding is non-blocking") so
   that an established breach, a missing prerequisite or missing, invalid or unverifiable evidence
   blocks without a pinned-input scenario.
2. **Item 2:** add "where authorized and feasible" to the fail-before, pass-after check, and keep the
   step stopped until every applicable approval, prerequisite and evidence requirement is met.
3. **Item 3:** a newly found blocker is resolved before any approval or step it affects, even outside
   the diff; only blockers that affect a later step are carried to that step's review.
4. **Item 4:** the one freeze verification round is bound by the review limits and stops, records the
   exact verified commit, and the first lock uses only that commit, with every known blocker resolved.
5. **Item 5:** delete the sentence that exempts some checks from a container and encryption, and
   allow external measurement only where the applicable rules permit it and it covers every cap.

### What follows

Because the edits concern safeguards, no pull request is opened and `CLAUDE.md` and `ROADMAP.md` are
unchanged (the maintainer's block of 2026-12-10, step 3b). This record decides nothing.

## The final text

The maintainer then decided (2026-12-10, #218) that the condition of step 3b was ambiguous and the
five edits strengthen safeguards. The decision: adopt proposal v2 with the five edits applied exactly
as written, and nothing more, with no third blind review.

- **The final text:** [`final-text.md`](final-text.md). It holds the text for `CLAUDE.md` and
  `ROADMAP.md`, each edit with the v2 text it replaces or completes, and the two pieces of wording
  that come from neither proposal v2 nor the second blind review: the bold label and a pointer-only
  cross-reference.
- **Fidelity check:** a deterministic local script rebuilt the final `CLAUDE.md` block from v2. It
  applied the five edits as literal replacements and got the same text (whitespace normalised). The
  `ROADMAP.md` sentence is v2's, unchanged.
- **Adoption:** only through the guarded pull request, after the maintainer's approval citing its
  tree SHA. Until then `CLAUDE.md` and `ROADMAP.md` on `main` are unchanged.

## The Codex review of the pull request's diff

One Codex round on the diff (CLAUDE.md, Two lanes, section 2.2). It also checked that the five edits
are applied as written and that nothing else changed relative to proposal v2.

- **How it ran:** one new, read-only Codex conversation through `codex_affinity.ps1` (sandbox
  read-only, CPU affinity 8 to 31), thread `01a26169-7eff-7bf1-aae9-08d3c38df420`. Tokens: 386,744
  input (346,752 cached) and 5,709 output. Its working directory was a clean clone of the branch
  `convergent-reviews` at `6022923641171220f2a6040c1f59a265de7dc9cc`, on base `main` at
  `783d4802cde32470db0776fb74f2f6a59cdff260`.
- **Timing:** it ran before the branch was pushed. The branch was then rebased on the `main` commit
  that stores this review, so the pull request's head is a fast-forward of `main` without a force
  push. The rebase changes no line of the diff; `git patch-id` is the same before and after.
- **The prompt:** [`pr-diff-review-prompt.md`](pr-diff-review-prompt.md), 2,537 bytes, SHA-256
  `500ec88a1c679fcd45a5ecae0fa027d832277d68dfc63da79945407a92262f73`.
- **The answer, unchanged:** [`pr-diff-review-answer.md`](pr-diff-review-answer.md), 3,724 bytes,
  SHA-256 `782b6acc44920d5a2006eb41ce9705525b81a3ed02e2c38bdc30d4c295bcc7ec`. Its verdict:
  `FAITHFUL`. It found the five edits applied as written, judged both placement readings (edit 1's
  span, edit 2's position) faithful, and found that the label and the cross-reference add no rule.
  It found no other problem. It noted that `ROADMAP.md` says the lanes are on hold and not in force;
  that concerns the pull-request procedure, not the text. Recorded here, nothing applied.

## Adoption

- **ADOPT-CR:** the maintainer's comment in #218,
  https://github.com/klucilla/refute/issues/218#issuecomment-7598037749. The author is klucilla and
  the comment is unedited (created and updated 2026-12-10T19:35:28Z). Its body is stored byte for
  byte as [`adopt-cr-body.md`](adopt-cr-body.md), 2,474 bytes, SHA-256
  `6c49c559253f6399c44deac31498f14758a628b3b57998806738ee129edb9d13`. It adopts `final-text.md`
  (SHA-256 `c9cc4c34d228b9e2ff6fcbe41f11279eea62b67e9d5016a6096bc830daa543c5`) for phases opened
  after the adoption.
- **Landed:** commit `4c0c2570a533a07516d7165c7455e2ee357d95f4` on `main`, with the approved tree
  `f0f61548d347d04c0f506e7efc88f0c24436b4e5`, parent `f8f8b5c6884b99964db7fd23c139262120697907`
  and the trailer `Lane-Approval: 7598037749`. It reached `main` by a fast-forward push, with no
  force push. Its content is the pull request's head `dcfcb403` with only the message changed. It
  was recommitted through `scripts/commit_checked.py`, which takes no `--amend`, on the same parent
  and the same staged tree, which was checked before and after.
- **CI evidence:** for this commit `scripts/ci_plan.py` gives `level=docs` ("every touched path is
  documentation that no test reads"), with no test job. `scripts/ci_evidence.py` accepts only
  `full` or `fast`; at `docs` it stops with `ValueError: unknown level 'docs'`, so there was no
  test evidence to take.
- **Pull request:** https://github.com/klucilla/refute/pull/232, closed with a comment that names
  the commit. The branch `convergent-reviews` is deleted, locally and on GitHub.
