# Codex review, v0.5.21 round 5 of 6: the presentation changes of STOPA-V0521, item 1

Same conversation, a new working directory: a fresh clone of `main` at
`01948a81a4d6eafeac6bf04f6b28bfac5a0e00fb` with the revised patch applied (`git diff`, `git status`;
three new files). The patch is `.cache/v0521/src-diff-b.patch` in the main checkout, SHA-256
`6934312a84a6902ab666e7964d05cdf0a3621df121cdacd23f29434362edc4ae`, 147420 bytes, built the same
way as before. Since the patch you approved (`079e2e29...`, round 4 and the final review of block
DX), the commits on `main` touched only `docs/`; the hunks of `src/refute/demo/__init__.py` and
`tests/test_demo.py` are byte-identical to that patch. Only `src/refute/demo/pages.py`,
`src/refute/demo/text.py` and `tests/test_demo_pages.py` changed. Review only; do not write files.
Answer in English.

## What the maintainer asked (STOPA-V0521, #218 comment 7458443650, item 1; stored at `docs/validation/v0.5.21/stopa-v0521-body.md`)

Presentation only: no test, threshold, class, value or `expected.json` changes. (a) the technical
details in one collapsed "Technical details" / "Detalhes técnicos" section per page; the charter's
section 4 labels as one short line on every scene and section. (b) scene 4: each test first by a
plain-language name and an icon, as shields that light up held or broke; code name, status and
coverage beside it in smaller text; without the script the six states show statically. (c) pt-BR
pages: the seal in Portuguese (SOBREVIVEU, REFUTADO, ENFRAQUECIDO, INCONCLUSIVO) with the
`run.json` code value in smaller text; English pages keep the code value; one translation map,
tested. (d) the robot ("AI proposes" / "IA propõe", here the search code) and the vault of scene 3,
open and empty, "this run locks nothing" / "esta execução não tranca nada". (e) the missing period
in the seal's sentence; keyboard focus kept on a control when "Next scene" becomes disabled.

## What changed

- `text.py`: `labels_short` and `tech_title` (both languages); `vault_label`, `vault_sub`;
  `robot_label` "AI proposes" / "IA propõe" (with `robot_sub` "here: the search code");
  `seal_real` ends "Reason: {reason}." (pt-BR: the parenthesis "as the code writes it, in English"
  moved into the details' `from_run`); `seal_code` (pt-BR only: "valor no run.json: {klass}");
  `light` words per state; `PLAIN_NAMES` (a short form of each `QUESTIONS` entry); `CLASS_WORDS`
  (the only map of the seal's words); pt-BR `seal_expected` now starts with a capital.
- `pages.py`: `labels_line()` (one short line per scene, report section and the event log);
  `tech_details()` (one closed `<details class="tech">` per page: `from_run`, the plan dictionary,
  the seed; on the animation also the event log, which was a separate aside before); the full
  label strip stays once in the header and once at the end (footer / limits section). `shield()`:
  inline SVG badge (`ICONS`, one drawing per test, `currentColor`), plain name, light word, the
  question, then in smaller text code name, shown status and its gloss, coverage, severity; classes
  `st-<code> lit-<held|broke|undecided|not_run>`, where `lit` comes from the shown status
  (`PASS` held, `FAIL` broke, a test that did not run `not_run`, anything else `undecided`, so zero
  and undeclared coverage stay undecided). CSS: shield colours on `.shield.lit-*` (no `.js`
  prefix); the `light` keyframe only under `.js .scene.on`. Scene 3: robot, card, `VAULT` (an open
  door, no padlock, no hash). Seal: the stamp shows `CLASS_WORDS[lang][class]`, its CSS class still
  `c-<code value>`. JS: `var focused=(d.activeElement===nextB); nextB.disabled=(nxt===null);
  if(nextB.disabled&&focused){pause.focus();}`.
- `tests/test_demo_pages.py`: the labels test now requires exactly one short line per scene and
  section, the full strip exactly twice (top and end), and the five labels in the short line; new
  tests: one closed technical-details section holding from_run, plan and seed (nowhere else) and
  the event log; plain names and seal words as single maps (keys equal `QUESTIONS` and `ICONS`;
  the exact pt-BR words); each shield's order (badge, plain name, light word, small text) and its
  light from its shown status, for the real run; a canned run with the six states rendered without
  the script and their CSS rules outside `.js`; robot and vault texts in scene 3 and no hash; the
  stamp word per language and the period; the focus statement order. The canned zero-coverage test
  now expects `st-INCONCLUSIVE lit-undecided`.

## Evidence so far

- ruff (CI's excludes): check 0, format --check 0.
- JUnit (Windows, Python 3.13.16): `tests/test_demo_pages.py` 48/48, `tests/test_demo.py` 20/20.
- Run 2 (`docs/validation/v0.5.21/run-log.jsonl`, seq 2, patch `6934312a...`): exit 0, "DEMO OK: 5
  of 5 classes as expected", outcomes equal to seq 1; `run.json` and `report.md` SHA-256 equal to
  seq 1's (`2adbb5a5...`, `ca0d7a97...`); only the four pages differ. CPU 34.2 s, wall 21.2 s.

## What to check

1. Whether (a) to (e) are met as asked, and nothing else changed in meaning: no scene shows a step
   that did not happen, every value still comes from `run.json`, no page loads anything, no
   forbidden word, determinism kept.
2. Whether each plain name says what its test's code checks (the QUESTIONS were checked in DX; the
   plain names are their short forms), and whether the light mapping can ever show "held" for a
   test whose shown status is INCONCLUSIVE (zero or no coverage), or "broke" for anything but FAIL.
3. Whether moving the event log into the closed details section loses anything the charter
   requires on the animation page.
4. Gaps in what the new tests prove.

## Answer format

First line: `VERDICT: APPROVABLE` or `VERDICT: FIX_REQUIRED`. Then the blocking findings (file,
line, failure, fix), each marked whether its fix would change a rule, a threshold or a case list;
then non-blocking ones. Keep it short.
