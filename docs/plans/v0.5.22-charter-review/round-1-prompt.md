You are Codex, the second agent of the Refute project, in a read-only sandbox. Review one draft.

Working directory: a clean clone of the repository at commit 30cd1ac86b62d76c1f972f54a30ed9b31e29fc4a,
plus three uncommitted items:
- `docs/plans/v0.5.22-charter.md` (the draft charter under review, at most 150 lines);
- `docs/plans/v0.5.22-charter-sources.md` (its external sources and license excerpts);
- `author/` (text copies of the third-party author's files at their commit
  5c1808b2979a8e8eb5b6e98c7fa8295d675609e2: README.md, pyproject.toml, requirements.txt,
  CITATION.cff, USAGE.md, paper_numbers.md, PREREG.md, PREREG.sha256.txt, PREREG_EN_SUMMARY.md,
  run_all.sh, s5_fields.py, s5_shift.py, s6_inject.py, s7_tyc_field.py, check_paper_numbers.py).
  Do not run any of them.

Rules to check the draft against: `CLAUDE.md` (Process diet 2, items 1, 2, 4, 5 and 7; the
non-negotiable rules; the paper-verdict vocabulary) and `ROADMAP.md` ("How phases work", items 3
and 6). The maintainer's direction for this charter is in #218: DIRECTION-2026-12-06 item 3 and
DECISIONS-2026-12-08 items 2 and 6 (summaries: the run happens in GitHub Actions in a separate
public repository with no secrets and `permissions: {}`, network only to install, never to run;
artifacts limited to hashes, the comparison JSON and logs, no Gaia rows; three own stops: opening,
lock with run-repository creation and first third-party run as separate approvals with a named
deterministic check between them, and closing). The design source is
`docs/plans/audit-2026-12-08/A4-answer-translation-en.md`, "Improvements designed (a)", and
`docs/plans/audit-2026-12-08/A2-answer.md` (P1-2, item A3 of #59).

Questions (one round; answer each, then list findings):
1. Does any claim C1 to C5 leave a degree of freedom open after the lock (tolerance, statistic,
   seed list, volatile-field list, which files are compared, which artifact each claim reads)?
2. Is C4 a faithful use of the PREREG's own statistics (compare with `author/PREREG.md`,
   `s6_inject.py`, `s7_tyc_field.py`)? Is the tolerance formula sound for proportions, including a
   published 0? Is leaving s5 out correct?
3. Is C5 written so that it can only exclude, never demonstrate, and so that no sentence about
   binding can follow from it?
4. Do the verdict rules use only REPRODUCED, FRAGILE, NOT_REPRODUCED, NOT_REPRODUCIBLE,
   INCONCLUSIVE, and do they separate the artifact's failures from Refute's?
5. Is the execution design safe: no network while the author's code runs, no secret, no Gaia row
   in an artifact, the author's output never in a public log, the entry point refusing without
   `refute verify` PASS? Is anything missing in the checks between (b1), (b2) and (b3)?
6. Is each exit criterion assessable on its own, with what is recorded and what may still run when
   it fails, and does none depend on the author replying within the time box?
7. Does the charter remove any stop of item 2 or any safeguard of item 7, or require something a
   charter may not require (item 1)?
8. Are the caps, the named rerun and the time box consistent and checkable?
9. Is every external fact in the charter backed by `v0.5.22-charter-sources.md`?

Answer format: for each finding, a severity (BLOCKING, SHOULD, NIT), the charter line or section,
the problem and a concrete fix that keeps the charter within 150 lines. End with one verdict line:
`VERDICT: APPROVABLE`, `VERDICT: APPROVABLE WITH FIXES` or `VERDICT: NOT APPROVABLE`.
Answer in English. Do not write any file.
