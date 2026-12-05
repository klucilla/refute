You are reviewing, read only, two commits of the Refute repository: `3aa70e69` and `92421fe5` (the working
directory is a clean detached checkout of `92421fe5`; `3aa70e69`'s parent is `3175eb05`, the v0.5.19 dossier
the gate reviewed). This is a single check round (budget round 27 of 30; CLOSE-V0519 items 3 and 5,
on #218): check only, no redesign. Do not write any file. Answer in English, at most about 900 words.

What `3aa70e69` adds (`git diff --stat 3175eb05 3aa70e69`):
1. `docs/gates/v0.5.19-review.md` (the gate's answer, stored byte for byte; it must have SHA-256
   `6a51e511fec3a59d9a4d55033a9fc2229ca91189856153d97cacd620782886c1`, 15,213 bytes),
   `docs/gates/v0.5.19-review-prompt.md` (the protocol `.claude/commands/gate-review.md` at
   `3175eb05` with `$ARGUMENTS` replaced by `v0.5.19 (#224's third and last round: one confirmatory
   measurement of F1 on fresh stars)`; SHA-256
   `e778ee94f0f8f50676cac5f2d2483aff8177ffb10a6b1cf9841e85953b71cdc4`), the record
   `v0.5.19-review-record.md` and the translation `v0.5.19-review-translation-en.md`.
2. `docs/validation/v0.5.19/lock/sources/close-v0519.json` (CLOSE-V0519, stored by
   `lock/tools/approval_record.py`).
3. `docs/reports/v0.5.19-report-correction-2026-12-05.md`, `docs/validation/v0.5.19/errata.md`
   (its placeholder replaced by two entries), `docs/validation/v0.5.19/tools/a2_accounting.py` and
   its output `docs/validation/v0.5.19/a2-accounting.json` (the superset outputs it reads are on a
   Drive you cannot see; the two drafts it reads are committed at `08b356c7` and `9387ab5f`).
4. `docs/plans/consult2-v0519/answer-translation-en.md` (gate A5).
5. `.github/workflows/ci.yml`: both `ruff format --check` steps gain
   `--extend-exclude "**/*codex*/**/*.md"` (gate A6).

What `92421fe5` changes: `ROADMAP.md` (no phase open; the v0.5.19 record; the closed-phases row) and one
line of `docs/STATUS.md`.

Check, citing file and line:
A. The two hashes in item 1 hold on the committed blobs, and the prompt regenerates exactly from
   the template at `3175eb05`. `close-v0519.json`'s body hashes to its `body_sha256`.
B. The correction file's and the accounting's numbers come from what they name: the two drafts'
   `roots.*.totals` and `unread` (run `git show 08b356c7:docs/validation/v0.5.19/lock/draft/scan-draft.json`
   and the same at `9387ab5f`), and their sums (9,529,010,934 bytes; 1,768.4 and 3,878.1 and
   5,646.5 CPU-s). Check that the correction does not overstate what is recorded, that "four
   passes over the Drive" agrees with the deletion log
   `docs/maintenance/cache-archive-2026-12-04/deleted-v0519-blocks.json`, and that `gap_superset.py`'s
   cited lines say what the file says about `.rpc`.
C. The correction file and errata entries match CLOSE-V0519 items 3 and 5 (quoted below), are
   labelled exploratory and post hoc, give no verdict, and edit neither the approved report
   (`docs/reports/v0.5.19-report.md` must be byte-identical to `3175eb05`'s) nor any hashed JSON
   file. The errata change replaces only the placeholder line.
D. The record and both translations are faithful (each to its stored Portuguese answer); the
   record's links and authorizations are right.
E. `ROADMAP.md`: `scripts/lane.py`'s `phase_state` reads "no phase open"; the label is exactly item
   5's; criterion 1 is listed as not met and criterion 2 as met with the gate's evidence; #224 is
   paused as item 4 says (not an infeasibility record); no fact in the v0.5.19 record or the
   STATUS line is wrong against the repository (dates, comment IDs, SHAs, counts).
F. The ci.yml exclusion: it excludes the stored Codex Markdown but no Python file and nothing the
   lint step needs; it changes no other step. Anything in either commit that changes a rule, a
   threshold, a case list, `src/`, a dependency, or a hashed or approved file.

CLOSE-V0519, verbatim:
CLOSE-V0519 3175eb0502ff490ac6ef6a754b445b92a19bc0bd

1. Report approved as committed at this SHA (docs/reports/v0.5.19-report.md, SHA-256 c7a5976757af63273c3670434b17f0ea051ccbe73a4de57266b568d80b3a174d); it is not edited after this. Its corrections go in one separate dated file (item 5).
2. The gate authorized in OPEN-V0519 item 3(b): one fresh read-only Fable session (claude-fable-5-2, about 317,000 tokens) by the adviser on a clean checkout of this SHA; prompt = the gate-review protocol with the phase name "v0.5.19 (#224's third and last round: one confirmatory measurement of F1 on fresh stars)" (SHA-256 e778ee94f0f8f50676cac5f2d2483aff8177ffb10a6b1cf9841e85953b71cdc4, 4,934 bytes); answer SHA-256 6a51e511fec3a59d9a4d55033a9fc2229ca91189856153d97cacd620782886c1, 15,213 bytes: REFUTED. Criterion 1 NOT MET (not run, END-V0519); criterion 2 MET; no critical finding; two important (A1, A2) and five minor (A3 to A7).
3. A2: I take the stricter reading. Reading the Drive archive counts as downloads under charter §7, as END-V0519 treated it. Block DN's content scans read at least 9.53 GB from the Drive against the 6 GB cap with no prior raise: this is recorded as a breach of the cap, not as a slip. No result depends on it.
4. #224, after three correction rounds without success (the advance rule): I decide a pause. F1 stays off real data and Part B stays blocked; no further round runs; reopening #224 needs a new charter with a change of approach, approved by me. This is not an infeasibility record: infeasibility was not shown.
5. v0.5.19 is closed under the advance rule, case (c), with the label: 'closed with declared limits (gate REFUTED: criterion 1 not run, END-V0519, procedural; criterion 2 met; #224 round 3 of 3 spent; #224 paused; charter §7 download cap breached in block DN)'. The v0.5.13, v0.5.16, v0.5.17 and v0.5.18 labels are carried. A dated correction file records A2 (both scans, the supplementary passes, the CPU of both, the breach) and the errata entries A3 asks for. A1 and A2 are tracked in #59. A1 is fixed in the closing commit, with tests/test_lane.py run; A5's translation is added as a new file; A6: the stored Codex answer folders are excluded from ruff format; A7 is noted for any reuse of the amendment. No phase is open after this.

End with one line: `VERDICT: CONFIRMED` (everything checks) or `VERDICT: FIX_REQUIRED` followed by
a numbered list of exact fixes (exact replacement text where it is wording).
