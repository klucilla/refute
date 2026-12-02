Round 2, a check only (same read-only rules). The checkout under review now sits at commit `7ff98e0d6e2de416cfa98a00f4852effe02570ce` (detached; check with `git rev-parse HEAD` and stop if it differs). Your round 1 answer was `FIX_REQUIRED` on `46d564e8`. Read `git diff 46d564e8 7ff98e0d -- docs/plans/v0.5.18-f1-correction-5.md docs/validation/v0.5.18/tools/f1c5.py tests/test_v0518_f1c5.py` and the record `docs/validation/v0.5.18/codex-spec/README.md`.

Check, by number:

1. Were your nine answers applied as you wrote them, and nothing else beyond what the README lists, the added tests, and §10's list of tested and untested `not_assessed` paths?
2. The guards I wrote from your item 6 (an influence cadence outside the cadence map, checked on h's support and on every epoch's influence set before K; under AM2, a rank-deficient knot used by a covariance sample cadence; finite V_white, V_cov, banded variance and spectral sums with a positive spectral sum before the floor) and from your item 8 (conversion and shape checks inside the handler): are they correct and placed where §7 says, and does §7's order now match the oracle exactly?
3. Does any change alter which cases are assessed beyond what these guards intend, or alter a coverage count?
4. Is §10's list of tested and untested paths accurate against `tests/test_v0518_f1c5.py`?

Answer in English, short. First line exactly one of `CHECKED` or `FIX_REQUIRED`. Then the four numbered answers, each at most three lines, with file and line, and for each needed fix the exact replacement text. Do not reopen the design.
