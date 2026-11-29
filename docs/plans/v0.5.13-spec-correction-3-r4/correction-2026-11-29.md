# Correction of 2026-11-29 to specification correction 3, revision 4

Written under the maintainer's decision AX3 (#218, block AX, recorded in comment 7250216935).
- It applies the 3 non-blocking items of the blind review's round 2 on revision 4
  ([stored](../v0.5.13-spec-correction-3-r4-blind-review/README.md), `result/answer.md`).
- **It does not edit revision 4** (`docs/plans/v0.5.13-spec-correction-3-r4.md`, commit
  `990de9cd4b84a19f7c6ba38249dd22ebb94b036c`, SHA-256
  `72fa6ab6baafd2f87f82cab0e4ef9751b0ec82184a963324a0d5350259129481`), which is adopted as it
  stands ([adoption](adoption.md)). Revision 4 is read together with this file.
- **It changes no rule,** no threshold, no test, no measurement and no decision. Line numbers are
  revision 4's.

Labels: `exploratory`, `method_status: not_validated`.

## 1. Line 295: "fails the same way"

In the alternative "a mean over all offsets" (section 4, the floor decision), the words "so the
aligned cell fails the same way" read "so the aligned cell is expected to fail the same way". The
failure is an expectation of section 5's model, as line 294 already says of the plain K = 4 mean.

## 2. Line 232: Skowron et al. (2016), the journal

Checked at the source on 2026-11-29. The clause stays, and its source is now cited.
- **The arXiv record** (https://arxiv.org/abs/1604.01966, read 2026-11-29). Its "Comments" field reads: "14 pages, 4 figures, 2 tables. Accepted to Acta Astronomica. On-line data this http URL". The record shows no "Journal reference" field.
- **The journal reference,** from NASA ADS (https://ui.adsabs.harvard.edu/abs/2016AcA....66....1S/abstract,
  read 2026-11-29): "Acta Astronomica, vol 66, no 1, p. 1-14", January 2016, bibcode
  `2016AcA....66....1S`.

The citation at line 232 reads, with the journal reference added: J. Skowron et al. (2016),
"Analysis of photometric uncertainties in the OGLE-IV Galactic Bulge microlensing survey data",
*Acta Astronomica* 66(1), 1–14 (accepted to *Acta Astronomica*, as arXiv records it). The
equation, the quotation and the URLs are unchanged.

## 3. Line 33: revision 4's own Codex rounds

Line 33 lists revision 2's Codex rounds. Revision 4's header records none of its own. They are in
`docs/plans/v0.5.13-spec-correction-3-r4/`, in one conversation, read only, on CPUs 8 to 31:

| Round | Prompt | Answer | The diff it saw | Verdict |
| --- | --- | --- | --- | --- |
| 1 | `codex-r1-prompt.md` | `codex-r1-answer.md` | `codex-r1-diff.patch` | `WEAKENED`, 1 blocking |
| 2 | `codex-r2-prompt.md` | `codex-r2-answer.md` | `codex-r2-diff.patch` | `WEAKENED`, 1 blocking |
| 3 | `codex-r3-prompt.md` | `codex-r3-answer.md` | `diff-from-r3.patch` (the final diff) | `SURVIVED` |

The blocking items and their fixes:
- **Round 1's blocking item:** "for certain" for the plain mean, and the 0.69 factor without its
  phase. It was fixed at lines 294 and 297.
- **Round 2's blocking item:** the phase factors 0.6875 and 0.65625. It was fixed at line 297.
- **The mechanical check:** `brtexts-check.json` found B1 to B4 of the blind review of revision 3
  word for word.
