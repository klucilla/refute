FAIL_OPEN

## The three fixes

1. **HEAD lookup (correct).** `git show-ref --exists` runs after the symbolic HEAD check succeeds. Only status `2` means the ref is absent. Status `0` with an unresolved HEAD, and errors `1` and `128`, all refuse. The four mocked cases passed. I also verified that the installed Git returns `2` for a missing ref and `0` for an existing one. `scripts/lane.py:898–929`, `tests/test_lane.py:793–815`.

2. **Phase switch (partly correct).** A title correction within `v0.5.14` now passes without a `CLOSE` comment. An ordinary switch to `v0.5.15` still requires one. The comparison uses an identifier that can collide across distinct versions. `scripts/lane.py:359–363,599–612`, `tests/test_lane.py:468–486`.

3. **Relative import without `package` (correct for the specified case).** The scanner now ignores `import_module(".experimental")`, which raises `TypeError` at runtime. It still detects `package="refute"`. The same change also drops a valid call with an explicit package argument. `tests/test_lane_experimental_imports.py:64–86,204–212`.

## Regressions

- **Fail-open inside the model | Distinct versions can skip `CLOSE`.** `v0.5.14` and `v0.51.4` both become `V0514`. With the applicable opening comment and an ordinary phase approval, the switch passed on `ed08b5cd`. The baseline required a `CLOSE` comment. An agent can move a dot while editing the version and bypass the close requirement. Compare the full dotted version and use `V0514` for approval tokens. `scripts/lane.py:359–363,599–612`.
- **Fail-open inside the model | An explicit `__package__` import now passes.** In `src/refute/cli.py`, `importlib.import_module(".experimental", package=__package__)` resolves to `refute.experimental`. I verified the runtime behavior with in-memory modules. The baseline reports the import and the new scanner misses it. Recognize an explicit `__package__` when the source module’s package is known, while continuing to ignore calls that omit the argument. `tests/test_lane_experimental_imports.py:79–86`.

I verified the clean detached checkout at `ed08b5cd`, reviewed `b616da3e..ed08b5cd`, and ran 43 read-only test bodies plus four mocked HEAD cases and the baseline comparisons. The lanes remain inactive. I made no file changes and did not run write-producing fixtures, live Actions, or exact-SHA full CI.

