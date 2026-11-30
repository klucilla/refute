# The direction decision of 2026-11-30: the three adviser reviews

Labels: `exploratory`, `method_status: not_validated`. Stored under the maintainer's block BY
(#218, block recorded in
[comment 7291116017](https://github.com/klucilla/refute/issues/218#issuecomment-7291116017)), as
the decision
[DIRECTION-2026-11-30](https://github.com/klucilla/refute/issues/218#issuecomment-7291090958),
item 5, requires: the three reviews stored unchanged with their record and English translations,
as known results for any later charter on #224.

These are language-model reviews, run by the maintainer's adviser in fresh read-only sessions on a
clean checkout of `451e93a92416f56eff4cd39d2e40923b7c89062c` (see `RECORD.md`). Their numbers are
exploratory, post hoc and proxies; they are not verdicts of Refute's deterministic code, and nothing
here changes a verdict, a limit or a record.

| File | What it is | Bytes | SHA-256 |
| --- | --- | --- | --- |
| `RECORD.md` | the adviser's record of the three reviews (English) | 1,757 | `66d2fa2763ad5947e8e75b986f8c2404028b3e4b0247948e21aca68feae5fe5b` |
| `charter-review-answer.md` | the review of the v0.5.14 charter draft (Portuguese, the record) | 15,297 | `4163577f802b84d17f1dbc128bb734fb2c81700073952008b2efdaa14d102844` |
| `strategy-review-answer.md` | the strategic review (Portuguese, the record) | 15,703 | `cf5d159cc3d7f8bce12e94ce64bdbd600e3e5d84b4bb9b87b8d0c8655f23b2f1` |
| `gates-review-answer.md` | the statistical review of #224's gates (Portuguese, the record) | 18,153 | `cc4d941e0ce9ad6f4d6f60a412cf2686247b8c542ac025ed984f2bd1827b64f8` |

The four files were copied byte for byte from the adviser's folder by the unit `store-file`, which
checked each SHA-256 before and after the copy; each equals the value the block named. The bytes
and SHA-256 above are copied from those runs' output.

**Translations** (by the agent, labelled as such; the originals prevail):
`charter-review-answer-translation-en.md`, `strategy-review-answer-translation-en.md`,
`gates-review-answer-translation-en.md`.

**What the decision took from them:** the v0.5.14 draft is not approved
([its status](../v0.5.14-charter-status-2026-11-30.md)); #224 stays open and unmet, and the gates
review's redesign (its set 1) is recorded as a proposal only; the next phase is a one-page charter
for the F1 real-noise finding (a research note and a Zenodo draft).
