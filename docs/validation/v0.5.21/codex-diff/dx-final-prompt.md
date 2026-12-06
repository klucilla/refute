# Codex: the final review of block DX (v0.5.21, stop (a)); outside the round budget

Same conversation. Working directory: a fresh clone of `main` at the pushed tip
`e0dded34b7d6ecac982aae6b6adcc789cd6b1f62` with the final src/tests patch applied (`git status`:
the same five paths). Review only; do not write files. Answer in English.

## What to review

1. **The block's three commits** (`git log 47fed663..e0dded34`):
   - `2c837a01` opens v0.5.21: ROADMAP's current phase and the phase section (the charter's link,
     the OPEN-V0521 decision with its changes: six scenes, pt-BR pages), STATUS, the empty
     `run-log.jsonl`, `errata.md`, and `open-v0521-body.md` (the decision's body, byte for byte).
   - `0584970b` adds `docs/validation/v0.5.21/tools/run.py` (the run log tool) and Codex round 1.
   - `e0dded34` stores Codex rounds 2-4 and appends the one logged run (seq 1, before/after) to
     `run-log.jsonl`.
2. **The final patch** `.cache/v0521/src-diff.patch` in the main checkout, SHA-256
   `079e2e29f77e6c5ceaa274f92bef79ce709edbb07799b2d017ed1a625434c79c`, 127346 bytes; it is the
   working tree you see. It differs from round 4's patch (`d22b046e...`) only by your round-4
   finding: `tests/test_demo.py` is back to the v0.5.15 body apart from the allowlist line, and
   the `None` case moved to `tests/test_demo_pages.py::test_no_declared_coverage_is_not_called_zero_coverage`.
   Rebuilt on the new tip it gives the same SHA-256, and `git apply --check` passes on a clean
   clone of `e0dded34`. JUnit (Windows, Python 3.13.16): `test_demo_pages.py` 33/33,
   `test_demo.py` 20/20.
3. **The logged run** (run-log seq 1): its `before` line's `patch_sha256` equals the final patch;
   exit 0, wall 21.54 s, CPU 34.53 s, DEMO OK 5 of 5; the four pages and run.json were copied to
   `.cache/v0521/prototype-a/` (their SHA-256 match the `after` line).
4. **Browser checks on the real pages** (the in-app Chromium pane, `animation.pt-BR.html` of that
   run): no resource loaded; the script initialised (`js` class, controls shown); Pause by Enter
   (class `still`, button "Continuar"); Next by Space four times to scene 6 (Next disabled, button
   still "Continuar"); Restart by Enter (scene 1, playing); the scenario radios by arrow keys (one
   scenario shown); with the scripts removed (same HTML in an iframe): the six scenes stacked
   (`display:block`), controls hidden, no running animation, read curtains open (opacity 0) and the
   two unread ones closed with a dashed edge (0.55). Not checked in a browser: reduced motion.
   Two observations: when Next becomes disabled on scene 6 the keyboard focus falls back to the
   page body; and the seal's line in both languages runs the reason into the next sentence
   ("Reason: every test passed expected.json says SURVIVED"), missing a period. Both are left as
   they are in this prototype (changing a page now would need a new logged run) and will be
   reported to the maintainer as proposed changes.

## Answer format

First line: `VERDICT: APPROVABLE` or `VERDICT: FIX_REQUIRED`. Then blocking findings (file, line,
failure, fix) and non-blocking ones. Say whether the two observations should block the
prototype's approval. Keep it short.
