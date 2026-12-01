BLOCK

### Findings 2–7

**2. Approval trailers, blocking.** `scripts/commit_checked.py:183–185` now joins multiple `-m` arguments as Git does. `scripts/lane.py:369–391,420–453` fixes the spacing, Unicode separator, literal first line and issue checks. Regressions cover those cases and reject a different comment posted at the opening instant. Allowing the linked charter comment at that instant preserves the adopted charter exception. A new bypass remains. I confirmed that an approval followed by `---` and another paragraph counts as a trailer. Git treats `---` as a patch divider by default. Parse raw commit messages with `--no-divider` and test that case.

**3. Activation and phase opening, blocking.** `scripts/lane.py:315–349,666–700` rejects prose, impossible dates, foreign links and a marker naming the wrong parent. Tests cover those cases and continued enforcement after deletion. But `git log -S` tracks occurrence counts. Replacing prose containing `Lanes in force from` with a dedicated marker leaves the count unchanged, so the activation commit is missed and subsequent checks stay inactive. Search for changed marker lines and validate the transition, including that the exempt commit only records activation.

`check_opening` (`scripts/lane.py:456–465`) also accepts any matching token and SHA. I confirmed that a mocked `PD3-FIX-1 <sha>` comment can open an unrelated phase. The maintainer needs to define the charter approval marker. The checker must bind it to the declared phase and charter SHA. The existing opening test uses plausible charter text and misses this mismatch.

**4. CI trust and ranges, blocking.** `.github/workflows/ci.yml:104–130,237` moves the copy outside the checkout, adds range refusals and makes both matrix jobs depend on `lane`. The dependency prevents a failed lane job from yielding full matrix evidence in that run. The stale-fork check at `scripts/lane.py:782–789` rejects a branch forked before activation, and its regression would fail on round 2.

The runner-temp move breaks the `82a7759d` bootstrap. That checker derives its Git working directory from its own file location. I ran its CI entry point in memory with a location outside the checkout and a valid forward range. It exited with `not a git repository`. Give the old checker an explicit repository context during bootstrap and test against the actual `82a7759d` blob. The wrapper tests at `tests/test_lane.py:797–835` seed the **new** checker, which can reject the same ranges on its own. To isolate the wrapper’s refusals, test with a trusted checker that always succeeds. Also capture `git rev-list` status before testing its output at `ci.yml:122`, where an error can look like an empty merge list.

**Repository setting required for D2.** The workflow itself remains candidate-editable. Enforce the lane check as a protected required workflow. I did not verify that setting.

**5. Classification, blocking.** `scripts/lane.py:232–241,270–296` fixes `tests/vm/**` precedence and single-quoted recorded-value lists. Both have regressions. The AST parser still accepts `RECORDED_VALUE_TESTS = ()` followed by `RECORDED_VALUE_TESTS += (...)`. I confirmed that it returns an empty set, so a test the planner treats as recorded-value can be classified free. Reject additional writes to the binding and test augmented assignment.

**6. Lock registry, fixed.** `scripts/lane.py:352–365,629–637` preserves mode and requires a regular registry on both sides. The `[]` symlink regression at `tests/test_lane.py:660` exercises the case round 2 accepted.

**7. Experimental imports, fixed.** `tests/test_lane_experimental_imports.py:68–107` now exercises the scanner itself with a docs module containing a forbidden import. Round 2’s directory-limited scan would miss it.

### Scope and verification

I verified the clean checkout at `5245bd03`. The round stays within ADOPT-PD3 and the retroactive run-log authorization. It adds no dependency change or experimental directory. The lanes are still inactive.

I inspected the diffs and regression fixtures, ran 21 offline test bodies and 41 classification cases, and reproduced the failures noted above using read-only commands or in-memory inputs. I did not run write-producing fixtures, live GitHub Actions, the approval API or exact-SHA full CI. Under PD3-FIX-1, activation returns to the maintainer.

