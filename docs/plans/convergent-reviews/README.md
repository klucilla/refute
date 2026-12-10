# Convergent reviews: the proposal and its blind review

**Status:** proposal, not adopted. Nothing in `CLAUDE.md` or `ROADMAP.md` changes here. Adoption is the
maintainer's decision, on a final text, through a guarded pull request with `Lane-Approval` citing its
tree SHA (CLAUDE.md, Two lanes, section 2.3). This record decides nothing.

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
