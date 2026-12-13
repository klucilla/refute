# The maintainer's two reads (2026-12-13, block HP)

OPEN-V0525, item 5; charter, section 4.4. **112 items, 112 "yes", no "no"**: the 54 rows on the printed page, and 58 items of the author's script
(the four definitions and the 54 rows). Both were read against [the second reading sheet](../reading-sheet-b.md) (SHA-256
`17624c1511e2488bb5371f9e7394bea2f436661fe72014552febfa537d4a0af5`) and are dated 2026-12-13. The answers are in
[`answers-final.csv`](answers-final.csv).

| Comment ([#218](https://github.com/klucilla/refute/issues/218)) | `created_at` | `updated_at` | Final body, byte for byte | SHA-256 | yes | no |
|---|---|---|---|---|---|---|
| [7674444411](https://github.com/klucilla/refute/issues/218#issuecomment-7674444411), READ-V0525-PDF | 2026-12-13T14:51:45Z | 2026-12-13T15:08:02Z | [`read-v0525-pdf-final-body.md`](../read-v0525-pdf-final-body.md), 2,837 bytes | `eadd97ef184bdb42b5aa4d1bcd4d1e9a88e35b6b96c628dcab9c658479aa8369` | 54 | 0 |
| [7674450880](https://github.com/klucilla/refute/issues/218#issuecomment-7674450880), READ-V0525-SCRIPT | 2026-12-13T14:52:10Z | 2026-12-13T15:00:31Z | [`read-v0525-script-final-body.md`](../read-v0525-script-final-body.md), 9,910 bytes | `9269049c43c7a40e090279402f6ec6fb78e70bf038c1a7cffd0157565ff3e77b` | 58 | 0 |

Both comments are by `klucilla` (owner) and are the only ones with their titles, as `gh` showed at 2026-12-13T15:08:27Z.

## C1-33, in the maintainer's words
What stands right after the exponent, and on the line below it: "a full stop ends the sentence right after the exponent; below it, after a
blank gap, the next line is the centred section title "3.3. Is the arrangement stable?", which is not part of the number". This agrees with
[E3b](../e3b/README.md), whose rule for this row was written after E3 with the layout known. This read does not rest on that rule.

## The comments were edited
**Both were edited after they were posted.** They were posted as blank forms, and the maintainer then filled them in by editing: the first one
at 14:58:10Z, 15:00:04Z and 15:08:02Z, the second at 15:00:31Z. GitHub keeps the history of the edits. These times are those that the agent
read from GitHub's API. The version of 15:00:04Z, with the 54 answers and the date, is not stored, but it can be rebuilt: the final body with the line on C1-33
put back to `<WRITE WHAT YOU SAW>` has 2,663 bytes and the SHA-256 recorded then (`2b67c4ef93c6063a68dbdfd6ec24c3a63c66e93858c939f44f1ef7f6ee56acf2`). The block's instructions had asked for
unedited comments. The maintainer decided in the session, in writing: the edits only filled in the date and the answers, and **the final version
of each comment is the read**.

The agent had stored the first, blank version and recorded criteria 1 and 2 as not met on it. That record is superseded, and its files stay as they
were: [`read-v0525-pdf-body.md`](../read-v0525-pdf-body.md) (2,463 bytes, SHA-256 `75337512fd01f0096214382b62246a9a5789ff4d0a10af79614033105b3ec331`),
[`read-v0525-script-body.md`](../read-v0525-script-body.md) (9,694 bytes, SHA-256
`0625d484cadd2f731795d3690cd2cc63614bd0e90b7a286f422f6c3ef4827eb8`) and [`answers.csv`](answers.csv). Outside the answers, the items of
the final versions are those of the forms.

## Criteria 1 and 2 (charter, section 9)
The agent's assessment; the gate decides.

| # | Criterion | Evidence | State |
|---|---|---|---|
| 1 | Printed numbers: the 54 IDs matched under 4.1 with evidence, the maintainer's read agreeing, none `unresolved` | [E3b](../e3b/README.md): 54 of 54 matched, 0 `unresolved`, on the inputs that [E2b](../e2b/README.md) verified; the read of the page: 54 "yes" | **met** |
| 2 | The author's checks: the correspondence of 4.2 complete, the maintainer's read recorded, none `unresolved` | [E1b](../e1b/README.md): 54 rows, 0 `unresolved`, no change asked of the manifest; the read of the script: 58 "yes" | **met** |

They say that the printed numbers and the author's checks were read right. **They do not say whether any row holds:** no expression has been evaluated,
and C1 has no verdict. The lock needs the rest of charter section 10, (b).

## Limits carried (charter, section 2)
- v0.5.22: 'closed with declared limits (lock not reached: freeze review NOT APPROVABLE with 5 blocking findings, LOCKPREP-V0522, item 2; gate REFUTED: criteria 1, 2, 3 and 5 not met, criteria 4 and 6 met; no verdict for C1 to C3; census exploratory: 362 of 715 matched Gaia DR4 vari_planetary_transit sources with a SPOC 2-minute light curve; findings tracked in docs/backlog/v0.5.22-freeze-review-findings.md)'
- v0.5.23: 'closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 7/7/6 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (C1-33 exponent sign), criteria 2 to 5 not met; revalidation 54 of 54 unchanged; no verdict for C1; findings tracked in docs/backlog/v0.5.23-lock-spec-findings.md)'
- v0.5.24: 'closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 12/10/8 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (page match across a line break, G-2), criteria 2 to 5 not met (2: lock not reached; 3 to 5: not run); revalidation 54 of 54 unchanged (check-3); no verdict for C1; findings tracked in docs/backlog/v0.5.24-lock-spec-findings.md)'
- "the author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the author's".
  This is not a blind confirmation.
