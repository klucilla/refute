# Codex, block BU, one round (read only): the draft report's corrections after the gate

You are reviewing, read-only, the repository at commit
`dd9fdb3164da936d399e5f772feb7fe436fabab0` (branch `main`). Run git and read files as you need.
Do not write anything. Answer in English.

## Context

The draft phase report of v0.5.13, Part A (`docs/reports/v0.5.13-report.md`) was reviewed at
`76ac68c89a90f23e30bb1f0a27ca7f4f8c3ccb14` by two gate reviews, both `REFUTED` (criteria 1 and 2
MET, 3 to 6 NOT MET):
- the binding Fable gate: `docs/gates/v0.5.13-review.md` (Portuguese; English translation in
  `docs/gates/v0.5.13-review-translation-en.md`);
- Codex's second opinion: `docs/gates/v0.5.13-review-codex.md` (English translation in
  `docs/gates/v0.5.13-review-codex-translation-en.md`).

The maintainer's block BU, item 2, decided which findings are applied to the report now, and how.
Its text (in Portuguese) is quoted in full in `.cache/v0513/block-bu.md`, which is not tracked; its
item 2 says, in substance:
- (a) #224's history adds the `src/` change (`774ce6e8`, approval 7254908070, full CI
  46256318246) and the #227 rerun (BC voided, BE v2 run, the 16 expected values derived again,
  JUnit 183/0/0/0), and a sentence that the F1 of correction 3 revision 4 is still on `main` and
  failed the real panel; "No pin and no src/ change" and "every attempt, in order" are corrected;
- (b) the paragraph that amendment 6 revision 3, line 81 requires (the charter's cap of 40, the
  raise to 120, the date, and the panel stars per pool: 3 DEV-H and 37 DEV-T, checked in
  `manifests/s3-screening-log-2.json`);
- (c) in "Slips and deviations": the v0.5.12 work done while the phase was open (`124bdd92`,
  `3dbb713c`, `dbf960a6`, the tag and release v0.5.12, PyPI, the README PR), approved item by
  item (D4, F2, J5, with links) without a charter amendment: work outside the charter (stop 9);
  its consumption separated from Part A's as far as the journal allows, and what cannot be
  separated stated;
- (d) the amendments listed in the report itself; ROADMAP.md and `docs/STATUS.md` stay for the
  closing commit;
- minor: delete the stale sentence on the label and criterion 6; correct the errata count (four
  entries before today's); criteria 4 and 5 read "NOT MET (not run)"; criterion 6 also names X11
  (no detection time) and the seal's reconciliation that did not run; declare as limits
  `approval_or_trigger` null and `case_outputs` 0 in the journal (a meter limit) and the
  approvals and the agent's records coming from the same GitHub account;
- the proposed label becomes exactly: "closed with declared limits (gate REFUTED: criteria 3 to 6
  not met; #224 not met: F1 fails the real-curve null gate and the zero not_assessed requirement;
  criterion 6: X8 and X2-r21 recorded late; steps 4 and 5 not run)";
- a short section "Gate" with both verdicts, the links of the records in `docs/gates/`, and a
  sentence that neither changes with the close.

Each correction has an entry in `docs/validation/v0.5.13/errata.md` (BU2a to BU2k). The consumption
split is `docs/validation/v0.5.13/report/bu2-maint-split.json`, from
`docs/validation/v0.5.13/tools/bu2_maint_split.py` (unit `units/bu2-maint-split.json`).

The diff to review: `git diff 76ac68c89a90f23e30bb1f0a27ca7f4f8c3ccb14 dd9fdb3164da936d399e5f772feb7fe436fabab0 -- docs/reports/v0.5.13-report.md docs/validation/v0.5.13/errata.md`.

## The one question

Do the corrections apply the findings of the two reviews faithfully, as block BU item 2 states
them, and do they change no criterion's marking and not the label beyond what is stated above?

Check in particular, against the records in git:
- every new commit, comment ID, run ID, time, count and SHA-256 the diff adds (for a SHA-256:
  `git show <commit>:<path> | sha256sum`);
- the count of 3 DEV-H and 37 DEV-T panel stars;
- the split's grouping rules and arithmetic, and whether the report's statement of what cannot be
  separated is honest;
- that nothing added is a claim without evidence, a new target or number, or verdict language
  beyond the records.

For each finding, give the file and line, and say whether it is **text** (wording, a link, a
missing or wrong fact) or whether it **changes a criterion's marking or the label**; propose the
exact fix. End with one verdict: `SURVIVED`, `WEAKENED` or `REFUTED`.
