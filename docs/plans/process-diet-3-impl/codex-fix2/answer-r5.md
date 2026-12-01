FAIL_OPEN

## The ten fixes

| Fix | Verdict and evidence |
|---|---|
| Full version comparison | **Correct.** `v0.5.14` → `v0.51.4` requires `CLOSE` even though both use `V0514`. `scripts/lane.py:385–395,644–651`. |
| Explicit package anchors | **Correct for the reported cases.** `package=__package__` and `package=__name__` detect `.experimental` when the source package is `refute`. Omitting `package` still produces no report. `tests/test_lane_experimental_imports.py:79–94,253–260`. |
| A1 | **Partial.** Lowercase, bulleted and prose markers now raise. An already-active candidate can still pass with a malformed marker. `scripts/lane.py:809–823,984–996,1070–1092`. |
| A2 | **Partial.** A replay of a modern opening is refused. Older openings that use a different ROADMAP format are skipped. `scripts/lane.py:881–920`. |
| A3 | **Correct.** Appending “Closed on …” to the open paragraph raises. `scripts/lane.py:421–426`, `tests/test_lane.py:292–302`. |
| B1 | **Partial.** Literal `pytest.importorskip` and `mock.patch` targets are detected. The scanner exempts its entire source file. `tests/test_lane_experimental_imports.py:98–109,138–146`. |
| B2 | **Correct.** UTF-8 BOMs are stripped before parsing, and the fallback catches bare `experimental` in an unparsable record. `tests/test_lane_experimental_imports.py:146–163,261–267`. |
| B3 | **Partial.** `tests/Conftest.py` is guarded. Folding can weaken the combined checks on a source change with an open lock. `scripts/lane.py:237–253,617–669`. |
| B4 | **Partial.** Concatenated entries are rejected and missing files in committed trees are reported. The staged lookup can mistake a child for the requested file. `scripts/lane.py:358–367,723–740,771–780`. |
| B5 | **Correct in force.** A missing planner produces a snapshot problem and blocks a later active commit. `scripts/lane.py:574–578,753–770`, `tests/test_lane.py:227–243`. |

## Fail-open results inside the model

- **A1, incomplete fix.** With the lanes active, I simulated an approved ROADMAP edit that accidentally indented and lowercased the marker. The candidate passed, and only a later history check would reject it. Validate the candidate marker even when the parent already activates enforcement.
- **A2, incomplete fix.** The actual `v0.5.13` opening at `61055e1b` is absent from the history index. I confirmed that a new-format `v0.5.13` opening gets no replay error. Index historical versions and opening comments using their recorded formats.
- **B1, regression.** `from refute import experimental` in the scanner’s own test file was reported by the baseline and is now skipped. Exempt the fixture literals while continuing to scan the file’s imports.
- **B3, regression.** During an open phase with `claim-x` listed, a mistaken addition at `Src/refute/core/a.py` passed with neither trailer. The baseline refused it as guarded. Apply case normalization to the open-lock path predicate as well.
- **B4, staged-check gap.** If the planner names `tests/example.py` and the index contains only `tests/example.py/helper.py`, `ls-files` can return the child and the staged check accepts it as the requested file. The committed check rejects the directory. Require an exact index path match.

**Fail-closed, for the next gate.** B1 deliberately flags a harmless string such as `BLOCKED_MODULE = "refute.experimental"` even when it imports nothing. This follows the adopted literal-string rule.

I verified the clean detached checkout at `ef8b5838`, the scoped diff, and both audit hashes. I ran 46 read-only test bodies, 69 parameter cases, and targeted baseline probes. I did not run write-producing fixtures, live Actions, or exact-SHA full CI. The lanes remain inactive.

