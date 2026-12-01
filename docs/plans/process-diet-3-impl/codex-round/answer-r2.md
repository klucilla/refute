BLOCK

Finding 1 is resolved by PD3-FIX-1 item 1. The follow-up changes only authorized implementation files and records. No dependency changed, `src/refute/experimental/` was not created, and the lanes remain inactive.

### Findings 2–7

**2. Approval (D1), blocking.** `scripts/lane.py:315–327,356–382` fixes the original prose and rejection cases, with regressions for both, plus duplicates, issue, author, edits and API errors. The parser still differs from Git. I confirmed that it rejects `Lane-Approval:42`, which Git recognizes, and accepts an approval after a Unicode line separator that Git treats as part of another trailer’s value. `scripts/commit_checked.py:183` also joins multiple message arguments with one newline, so it can check a different final paragraph from Git. Use Git’s trailer parser on the same message Git will commit. The comment check strips padding from the supposedly exact first line and accepts a comment timestamp equal to the opening. Compare the literal first line and parsed timestamps. Resolve the equality case explicitly for the linked charter comment, since the v0.5.14 record uses that comment’s timestamp as the opening time.

**3. Activation and phase state, blocking.** `scripts/lane.py:273–299,563–587` keeps enforcement after marker removal and rejects the original incomplete header and malformed counterpart. Those cases and Git lookup errors have regressions. The original “Example only: lanes in force from …” case still activates if the SHA names an ancestor. `git log -S` finds candidates, but substring matching accepts prose as authority. The phase parser also accepts February 31 and a comment link to another repository. Require a dedicated activation record tied to the approved implementation SHA. Validate calendar dates and canonical repository links, and bind a new or changed phase identity to verified opening approval.

**4. CI trust and ranges (D2), blocking.** `.github/workflows/ci.yml:80–112` isolates `issues: read`, disables credential persistence and uses `-I`. The new Python checker rejects absent bases, resets and merges, and the detached-head test covers a fork based on the active branch. Three gaps remain.

- The workflow itself is candidate-editable, and the trusted copy is written inside the candidate checkout. A PR can change the step or supply a symlink at the copy destination. Use a protected required workflow and runner-owned temporary directory, with candidate Git objects read as data.
- The bootstrap selects the **old** checker at `82a7759d`. I confirmed that a reset yields an empty range under that checker and is rejected only by the new one. Also, `scripts/lane.py:594–609,671–683` allows a linear PR forked before activation to reach an active base with its commits marked inactive. Enforce D2 range checks in the trusted wrapper, including bootstrap, and require active PRs to descend from the activation record. Test the actual wrapper and a stale fork.
- Both test jobs depend only on `plan` (`ci.yml:114,221`). I confirmed that `scripts/ci_evidence.py:63–75` accepts full evidence with `lane` failed if the matrix passes. Make the matrix depend on `lane` so the existing full-evidence gate detects that failure.

**5. Classification, blocking.** `scripts/lane.py:197–263` fixes segment matching, ordinary test renames, literal backslashes, strictest-class reporting and snapshot selection. Regressions cover those cases, classifier errors and the symlinked engineering log. Two cases remain. `tests/vm/JeaProbe.psm1` is classified phase, so an open phase can modify it without the approval required by the explicit `tests/vm/**` rule. Apply that rule before the generic non-Python test rule. A valid single-quoted `RECORDED_VALUE_TESTS` tuple silently becomes empty. Parse the literal assignment and reject unsupported definitions.

**6. Registry (D3), blocking.** `scripts/lane.py:444–462,506–537` enforces missing and malformed registry failures and requires each removed claim’s trailer. Tests cover deletion, removal and the frozen empty adoption snapshot. The registry reader still discards file mode. A symlink with target text `[]` is accepted as an empty registry even though readers of the checked-out file follow the link. Require a regular file on both sides and add a type-change regression.

**7. Experimental imports, fixed for the reported cases.** `tests/test_lane_experimental_imports.py:17–84` resolves the relative imports and scans tracked Python under `docs/`. The relative-import regressions catch the old behavior. **Nonblocking test gap:** the dedicated docs case at line 115 calls the AST helper directly, so it does not prove the scanner would report a forbidden import in a docs file. Exercise the scanner with a tracked docs fixture.

### Verification

I verified the clean checkout at `b66f9aff`, inspected the fix and authorization records, ran 18 offline test bodies without write-producing fixtures, and checked the parser, reset and full-evidence cases in memory. I did not run the full suite, execute GitHub Actions, query the live approval API, or verify exact-SHA full CI evidence.

