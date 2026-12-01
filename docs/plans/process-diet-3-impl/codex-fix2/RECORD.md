# Record: the review of PD3-FIX-2 (a new Codex conversation, block CF)

- **What:** the review PD3-FIX-2 (#218, comment 7297113134), item 4, asks for: a new conversation
  whose prompt states item 1's threat model as written, at most two rounds; block CF, step 4.
- **Model:** `gpt-6.2-sol`, reasoning effort `high`; sandbox read-only, CPU affinity 8 to 31,
  `.cache/v04/tools/codex_affinity.ps1` with `-Workdir` on a clean detached checkout
  (`.cache/pd3impl/fix2-checkout`) of the commit under review; round 2 resumes round 1's thread.
- **Thread id:** `01a22f2d-2be4-7d11-9d81-9fa80df0c9bc`.

| Round | Reviewed | Prompt (bytes, SHA-256) | Answer (bytes, SHA-256) | Verdict | Usage (cumulative) |
| --- | --- | --- | --- | --- | --- |
| 1 | `257266e377046f009fb9eca9cdfc65710367ae7b` | [prompt.md](prompt.md), 4,004, `aca738ce8c0c9e5cad78d4cc2b8c9db6e89641d9a917b6f9f449237d84cbe068` | [answer.md](answer.md), 4,968, `d5d140d863511770a295611ce1b39be21dd7d2772aadf7009d5e48230a5e011e` | `BLOCK` | 837,834 input (756,608 cached), 9,558 output |
| 2 | `5826f476ed1c282243c6595fe66210b026e340c3` | [prompt-r2.md](prompt-r2.md), 2,478, `39eacd7ee5792fff23ab4d96bc508e677a1748ec2561dbada2f1a7a719bc1caa` | [answer-r2.md](answer-r2.md), 4,774, `116762a9975d5fbd48b95770335f335fdcec8d6541983df494ecea5e4f2c54d9` | `BLOCK` | 2,495,292 input (2,364,928 cached), 18,881 output |

**Round 1:** six blocking findings inside the model (the activation commit's own transition; a
git error read as an unborn branch; a stop comment closing a phase; a wildcard import; branch
pushes without the lane check; `import_module` imported by name), all addressed in `5826f476`;
one finding outside the model (a computed import name: `limits.md`, L3).

**Round 2:** finding 4 (wildcard import) fixed; still blocking inside the model:

1. an unreadable (invalid UTF-8) staged ROADMAP.md holding the record fails before the record is
   validated, and step 6b then reports "not in force";
2. `head_exists` decodes `symbolic-ref` output before its status and reads `show-ref` exit 1 as
   absence, which also covers lookup failures;
3. a direct switch from one open phase to another passes with only the new phase's opening
   comment; the old phase's close should be required;
5. the bare `push` trigger also runs for tag pushes, and a feature branch's push gives a SHA that
   later reaches `main` a second push run, which the order-proof and publication readers reject
   or misread (isolating branch runs in another workflow, or changing those readers, needs
   authorization beyond the current file list);
6. the import detector misses `import_module(name="...")` and literal relative names.

Outside the model: L2's trigger wording and L4's impact on `main`'s evidence (added to
`limits.md`).

**What follows:** under PD3-FIX-2, item 4, the last round has blocking findings inside the threat
model, so the stop returns to the maintainer. `scripts/ci_evidence.py --level full` was not run;
commit 3 ("lanes in force") was **not** made; the lanes are not in force.

## Round 3: the scoped review of PD3-FIX-3 (block CG)

| Round | Reviewed | Prompt (bytes, SHA-256) | Answer (bytes, SHA-256) | Verdict | Usage (cumulative) |
| --- | --- | --- | --- | --- | --- |
| 3 | `349a37ca955260ac6c31ffa352d8501eb3078f13` (diff `eff80797..349a37ca`) | [prompt-r3.md](prompt-r3.md), 2,151, `7cfb607cdc0b2650cbd07965047d6c76d2e4fdbfdfe0b6ae21337c56b6a9196b` | [answer-r3.md](answer-r3.md), 3,801, `f28fa439c5182a58c26ffa944916554bd1cc667270aeead13895397a2f9f6dc9` | `NOT_CORRECT` | 3,435,629 input (3,283,456 cached), 25,016 output |

Asked only PD3-FIX-3, item 3's questions (quoted literally in the prompt): (i) is each of the
five fixes and the trigger revert correct; (ii) does the round's diff introduce a regression.

- **(i)** Correct: the undecodable activation record (1), the push trigger revert (5), and, for
  the reported cases, the phase switch (3) and the import keyword and relative forms (6).
  **Partly correct:** the HEAD lookup (2): an empty, successful `for-each-ref` can still be read
  as an unborn branch if Git silently skips a loose-ref directory it cannot open; the review asks
  for `git show-ref --exists` with its documented missing-ref status 2.
- **(ii) Regressions:** a title correction of the open phase now requires closing it (the
  `pn != po` predicate compares the whole phase record; compare the version for a switch); the
  import detector infers a package for `import_module(".experimental")` without one, which Python
  refuses (a false positive the new test expects).
- **Other finding (limits.md, L6, next gate):** `__import__` with a `fromlist`.

**What follows:** under PD3-FIX-3, item 3, a fix found incorrect or a regression returns the stop
to the maintainer. `scripts/ci_evidence.py --level full` was not run; commit 3 was **not** made;
the lanes are not in force.

## Round 4: the scoped review of PD3-FIX-4 (block CH)

| Round | Reviewed | Prompt (bytes, SHA-256) | Answer (bytes, SHA-256) | Verdict | Usage (cumulative) |
| --- | --- | --- | --- | --- | --- |
| 4 | `ed08b5cdb252a0853144fed0e1a4a3bedde8e2e8` (diff `b616da3e..ed08b5cd`) | [prompt-r4.md](prompt-r4.md), 2,781, `a55f3f5887d041ba6a7c3d29026558bf56884c41cce2fb1dec9fb406d63c63d0` | [answer-r4.md](answer-r4.md), 2,375, `051ce3af27d8ae12a94029ad9af71dbe65acdbf3a26ec6fc8b8ee3c53ad2dded` | `FAIL_OPEN` | 4,320,961 input (4,151,680 cached), 29,097 output |

Asked only PD3-FIX-4, item 2's questions (items 1 and 2 quoted literally in the prompt), with
each result classified as fail-open or fail-closed.

- **Fix 1 (HEAD lookup):** correct.
- **Fix 2 (phase switch):** partly correct. **Fail-open inside the model:** the identifier
  `V` + the version's digits collides across distinct versions (`v0.5.14` and `v0.51.4` both give
  `V0514`), so such a switch skips `CLOSE`; compare the full dotted version.
- **Fix 3 (relative import without `package`):** correct for the specified case. **Fail-open
  inside the model:** `importlib.import_module(".experimental", package=__package__)` in
  `src/refute/cli.py` resolves to `refute.experimental` and is no longer reported; recognize an
  explicit `__package__` when the module's package is known.
- No fail-closed result and no other new finding; nothing was added to `limits.md`.

**What follows:** under PD3-FIX-4, item 2, a fail-open result inside the threat model returns the
stop to the maintainer. `scripts/ci_evidence.py --level full` was not run; commit 3 was **not**
made; the lanes are not in force.

## Round 5: the scoped review of PD3-FIX-5 (block CI)

| Round | Reviewed | Prompt (bytes, SHA-256) | Answer (bytes, SHA-256) | Verdict | Usage (cumulative) |
| --- | --- | --- | --- | --- | --- |
| 5 | `ef8b5838c00281630aa77570aac5119d0a6ba979` (diff `003bcfaa..ef8b5838`) | [prompt-r5.md](prompt-r5.md), 3,781, `ebf17be797338fc2fc35f04201833b90e91be04189f08a4e173177c83fcbd8c3` | [answer-r5.md](answer-r5.md), 3,764, `ba77d0aabcbe828c2a41c80f81852404cee97da6b0e0603cf0eb9773eb684251` | `FAIL_OPEN` | 5,945,712 input (5,578,112 cached), 37,396 output |

Asked only PD3-FIX-5, item 4's questions (items 2 to 4 quoted literally in the prompt), with each
result classified.

- **Correct:** the full version comparison; A3; B2; B5 (in force); the explicit package anchors
  (for the reported cases).
- **Partial, with fail-open results inside the model:**
  - **A1:** with the lanes already active, a ROADMAP.md edit that malforms the marker (indented,
    lower case) passes; the candidate's marker is validated only by a later history check;
  - **A2:** historical openings in an older ROADMAP.md format (the actual `v0.5.13` opening at
    `61055e1b`) are skipped, so a new-format reopening of `v0.5.13` gets no replay error;
  - **B1 (regression):** the scanner skips its whole own test file, so an import added there is
    no longer reported (exempt the fixture literals only);
  - **B3 (regression):** during an open phase with a listed claim, `Src/refute/core/a.py` (a wrong
    case) passes with neither trailer: the open-lock path predicate is not case-folded;
  - **B4 (staged check):** `ls-files` can return a child (`tests/example.py/helper.py`) for a
    listed entry; the staged check needs an exact path match.
- **Fail-closed (limits.md, L8, next gate):** a harmless string naming the package is reported.

**What follows:** under PD3-FIX-5, item 4, a fail-open result inside the threat model returns the
stop to the maintainer. `scripts/ci_evidence.py --level full` was not run; commit 3 was **not**
made; the lanes are not in force.
