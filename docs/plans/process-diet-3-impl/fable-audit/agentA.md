# Lane checker audit, scope A (fail-open only)

Commit audited: 003bcfaa, `scripts/lane.py`, `scripts/commit_checked.py`, the `lane` job of
`.github/workflows/ci.yml`. Reproductions ran in `/tmp/auditA` (`t.py`, `t2.py`) with
`python3 -I` against a copy of `scripts/lane.py`; comments were mocked. Nothing in the checkout
was changed. The two known fail-opens (phase-id collision; relative `import_module`) and
everything in `limits.md` are left out.

**Result: 3 findings.** A1 is likely and total; A2 and A3 are low likelihood.

## A1. An activation record in any other spelling silently leaves the lanes off (VERIFIED)

- **Where:** `scripts/lane.py:762` (`activation_record`: `x.startswith("Lanes in force from")`),
  with `scripts/lane.py:1080` (`failed = [r ... if r["in_force"] and r["problems"]]`) and
  `scripts/commit_checked.py:197` ("the lanes are not in force" is a pass).
- **State of the repository:** ROADMAP.md at 003bcfaa has no record line yet, so the activation
  commit ("commit 3") is still to be written.
- **The mistake:** the record is written as the maintainer's own decisions and the tool's own
  docstring spell it: `lanes in force from <sha>` in lower case
  (`fix1-comment-7296319123.md` item 3, `fix4-comment-7299563358.md` item 3,
  `commit_checked.py` step 6b). Or as a bullet (`- Lanes in force from ...`), bold, indented, in
  a block quote, or inside a sentence. Only a line that *begins* with the exact capitalised
  words is seen; every other spelling gives `None`, not an error.
- **Effect:** no activation is ever found. Commit time prints "the lanes are not in force" and
  commits; the `lane` job prints `ok: true` with `in_force: false`. Every later guarded change,
  phase change outside a phase, open-lock violation and log rewrite passes, for good.
- **Reproduction** (`/tmp/auditA/t2.py`): a repository with `OPEN-LOCKS.json = ["claim-x"]`;
  commit 2 adds the line ``lanes in force from `<HEAD sha>`.`` to ROADMAP.md; commit 3 edits
  `CLAUDE.md`, adds `src/refute/core/a.py`, rewrites `docs/engineering/log.jsonl`, no trailer.
  Output:
  ```
  commit-time, activation commit itself: None
  staged: in force = False | problems hidden: 4
  lane job: in_force = False | ok = True | problems: 4
  ```
  And `lane.activation_record(v)` is `None` for each of: ``- Lanes in force from `<sha>`.``,
  ``lanes in force from `<sha>`.``, ``**Lanes in force from `<sha>`.**``, two leading spaces,
  ``> Lanes in force from ...``, ``The lanes apply: Lanes in force from ...`` (`t.py`).
- **Why fail-open:** "The engineering lane and guarded changes may be used only from the commit
  that `ROADMAP.md` records as completing the implementation"; lane.py's own text: "any other
  line that begins `Lanes in force from` is an error". A near-miss spelling is the same mistake
  and gets no error.
- **Fix (1 to 3 lines):** in `activation_record`, select candidate lines with
  `re.search(r"lanes in force from", x, re.IGNORECASE)` instead of `startswith`, and keep the
  rule that exactly one candidate must match `ACTIVATION_LINE`, else `LaneError`. (ROADMAP.md
  prose must then avoid the phrase; today it does not contain it.) Optional: at commit time,
  refuse a ROADMAP.md change while not in force if the commit message contains
  "lanes in force".

## A2. A closed phase reopens with its old OPEN comment (replay) (VERIFIED)

- **Where:** `scripts/lane.py:568` (`if remote and pn is not None and pn.open and pn != po`),
  `check_opening` (521 to 532), `check_approval` (493 to 518).
- **The mistake:** after the closing commit, the agent reverts it (`git revert`, or restores an
  older ROADMAP.md while fixing a record), adding a `Lane-Approval` trailer that cites the
  phase's opening comment, as the opening commit did. ROADMAP.md again has the open form.
- **Effect:** the old opening comment still satisfies every test (maintainer, unedited, the
  stated instant, `OPEN-<ID> <charter>`), and it is also accepted as the approval ("at the
  opening instant only the opening comment itself"). The phase is open again with no new
  comment from the maintainer; the same commit and all later ones may touch `phase` paths, and
  guarded paths need only a token line, not a tree approval. The `CLOSE-<ID>` comment
  invalidates nothing.
- **Reproduction** (`t.py`): parent ROADMAP.md closed, own ROADMAP.md the earlier open
  paragraph of v0.5.15, paths `ROADMAP.md` (M) and `src/refute/core/x.py` (M), message
  `Lane-Approval: 111`, reader returning the old `OPEN-V0515 <charter>` comment 111:
  `lane.check(ch, read)["problems"] == []`.
- **Why fail-open:** "every `phase` path needs an open phase"; closing is by
  `CLOSE-<PHASE-ID> <sha>` (PD3-FIX-2, item 2). A phase the maintainer closed is not open
  again without a new opening.
- **Fix:** when `po` is closed and `pn` opens, refuse if `pn.comment` (or `pn.phase_id`)
  already appears as an open state in an ancestor's ROADMAP.md (the per-commit ROADMAP.md read
  of `_roadmap_records` already exists); or require `created_at` of the opening comment to be
  later than the parent commit's committer date.

## A3. An open-form paragraph that says "closed" in prose is still open (VERIFIED, parse only)

- **Where:** `scripts/lane.py:385` to `400` (`phase_state`: the open form is decided by the
  first bold span and "Open since"; the rest of the paragraph is not read).
- **The mistake:** at closing, the agent appends "Closed on <date> (gate ...)" to the paragraph
  under `## Current phase` and leaves its beginning, instead of replacing it with
  `**No phase is open.**`.
- **Effect:** `po` and `pn` are both open with the same id, so the commit is not a closing one:
  no `CLOSE-<ID>` comment is asked for (any token line in the phase's issue passes), and the
  phase stays open for every later commit: `phase` paths pass with no phase.
- **Reproduction** (`t2.py`): `lane.phase_state("## Current phase\n\n**v0.5.15 Name.** Open
  since 2026-12-01T10:00:00Z ([opening](https://github.com/klucilla/refute/issues/230#issuecomment-111)),
  the charter's commit `<sha>`. Closed on 2026-12-09 (gate SURVIVED).\n").open` is `True`.
- **Why fail-open:** "every `phase` path needs an open phase". Close to L2's "well formed but
  false in substance", but here it is an honest slip, not crafting; the maintainer may prefer
  to file it under L2.
- **Fix:** in `phase_state`, raise `LaneError` when an open-form paragraph contains
  `re.search(r"\bclosed\b", text, re.IGNORECASE)` ("neither form").

## Checked and found closed (not findings)

- A shallow clone: the boundary commit holds the record and has no parent, so
  `_check_transition` raises and the check fails closed (ran it, `t.py`).
- `commit_checked.py` accepts no `--amend`, `-a` or path arguments, so the staged diff against
  `HEAD` is the whole commit.
- Push ranges: missing or zero `before`, forced, not a fast-forward, empty range, merge commit
  are all refused, in the wrapper and in `ci_range`. A branch forked before activation is refused.
- Renaming or deleting `docs/engineering/log.jsonl` or `calibration/OPEN-LOCKS.json`, a
  symlink or a directory in their place: refused. Open-lock listing is the union of parent and
  commit; removal needs the trailer.
- A wrong SHA in a correctly spelled record, a record with trailing text, a second record:
  refused at commit time and for every descendant.
- Trailers outside the final paragraph (for example above a `Co-Authored-By` block) are not
  read: fail-closed.
- Git exit statuses: every call I traced raises on a non-zero status before its output is used.

Not examined for lack of time: path classification and rename pairing (scope B), the
`RECORDED_VALUE_TESTS` reader, the real GitHub API reader (only mocked).
