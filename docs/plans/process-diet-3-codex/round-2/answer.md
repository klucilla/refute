FAITHFUL_WITH_FIXES

The rule wording largely matches the sources. Two literal differences and several placement decisions prevent adoption as a faithful assembly under the whitespace-only standard.

## Adoption blockers

1. **B5 drops the review’s emphasis.** Confirmation review line 81 gives `or **public** targets already exposed`. Final §2.1, line 64, has `or public targets already exposed`. P14 records the change, but the diff already applies it. Restore the source phrase verbatim.

2. **The guarded-change bullet adds punctuation.** Confirmation review line 102 says to add a bullet with the text ``a `guarded` change (Two lanes, section 2.3)``. Final §2.2, line 122, has ``- a `guarded` change (Two lanes, section 2.3);``. The instruction supplies the bullet marker. The trailing semicolon is an addition under the whitespace-only standard.

3. **Some open placements are already fixed in the diff.** Confirmation review lines 19–20 name `## Two lanes` and give the paragraph beginning `**Applies** to phases opened after its adoption is recorded`. Final line 33 places it first, although P11 says its location is unspecified. Review line 86 says to add `The exact-SHA `​`--level full`​` gates for locks, tags, releases, acceptances and dependency changes are unchanged.` Final line 57 places it after the §2.2 bullets, as P9 acknowledges. Review line 19 names `"Open locks" and the run rule of B5`, while final lines 62–64 put both under the `### 2.3 Guarded changes` heading, as P13 describes. The wording is sourced. The unspecified placements and heading scope should remain pending in §7.

4. **P7 leaves out a second S7-a conflict.** Confirmation review line 95 and final line 155 both say ``Section 2.2 and pull requests apply to `guarded` changes only``. Draft line 70 and final line 110 both say ``The agent merges a `free` pull request itself once section 2.2 holds.`` P7 flags proposal row 3 but omits this B7 sentence. Both passages are faithful quotations. The blocker is the missing open point about how B7 reads if S7-a is chosen.

## Accounting and anchors

- **§10 mislocates part of B6.** Draft lines 64–66 say to change row 8 and say ``Change step 4 to "`scripts/lane.py` and its tests are a guarded change; a test compares its lists with the adopted text."`` Final lines 314–316 account for the range as `replaced by the placements of sections 2 and 3 above`. The changelog phrase is in §3, and the step 4 wording is preserved in §6, lines 208–209. Correct the map. **No rule wording is lost here.**
- **The inherited `ROADMAP.md:84–85` citation is historical.** Final §6, line 192, repeats confirmation review line 118’s `"no scientific execution" (`ROADMAP.md:84-85`)`. Those lines contain that wording at the review’s SHA `50049987`, across a line break. At `c0430f23`, line 84 is blank and line 85 starts `**Closed on 2026-11-30:`. P10 flags the drift. **This does not block retaining the historical quote**, but the citation should name the review SHA if the header promises current-commit anchors.

## Supplied checker and scope

The checker’s `all_pass: true` supports a narrower claim than literal fidelity. A–D search the whole document for substrings, so they cannot establish that wording landed at its prescribed destination. B explicitly accepts the B5 transformation. F checks fenced blocks only and accepts punctuation residue, including `- ;` for the guarded bullet. G uses hard-coded ranges and never verifies §10’s stated replacements. H finds each digest anywhere in the final file. The script has no anchor or open-placement check.

I independently compared the fenced blocks and inline insertions against the draft, confirmation review and carried proposal text. I checked §10’s ranges, the named anchors at `c0430f23`, and all three header SHA-256 values. The hashes match, the edit anchors resolve, and I found no other missing replacement wording. I inspected the supplied script and report without executing the script. I did not assess policy merits, implementation, live approvals or the reported counts. No files or repository state changed.