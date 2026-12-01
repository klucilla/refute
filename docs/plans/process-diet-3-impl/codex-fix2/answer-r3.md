NOT_CORRECT

## (i) The five fixes

1. **Undecodable activation record (correct).** A staged `ROADMAP.md` containing the marker and a `0xff` byte now produces a snapshot error and makes step 6b refuse, even before activation. I reproduced the prior pass and the new refusal. The lane job also rejects the commit, and the history scan rejects undecodable ROADMAP blobs. `scripts/lane.py:696–724,803–807,869–875,946–963`.

2. **HEAD lookup (partly correct).** Exit status is checked before decoding, and an explicit failure or warning from the final probe refuses. I confirmed those cases with mocked subprocess results. The remaining ambiguity is an empty, successful `for-each-ref`: Git’s loose-ref enumeration can silently skip a directory it cannot open. If that happens at the final probe, the code treats the branch as unborn. Use an exact `git show-ref --exists` lookup and accept only its documented missing-ref status, 2. `scripts/lane.py:891–924`. [Git’s directory enumeration](https://raw.githubusercontent.com/git/git/v2.55.0/refs/files-backend.c#L290-L306), [exact-ref status handling](https://raw.githubusercontent.com/git/git/v2.55.0/builtin/show-ref.c#L225-L257).

3. **Phase switch (correct for the reported case).** Switching from open `v0.5.14` to `v0.5.15` now requires `CLOSE-V0514` and the new `OPEN-V0515` comment. The test passes on the fix and fails against `eff80797`. The predicate also catches same-phase edits, as described below. `scripts/lane.py:566–574,597–604`, `tests/test_lane.py:449–465`.

4. **Push trigger (correct).** The first commit in the round restored `branches: [main]`. A feature or tag push no longer creates the extra push run. PRs retain the lane job and tag creation retains its `create` path. L4 is closed and L5 records the feature-branch limit. `.github/workflows/ci.yml:26–36,126–130`, `limits.md:84–112`.

5. **Import detection (correct for the reported cases).** Both `import_module(name="refute.experimental.probe")` and `import_module(".experimental", package="refute")` now report violations. I confirmed both were missed on `eff80797`. The new relative-resolution fallback also introduces a false positive. `tests/test_lane_experimental_imports.py:60–81,183–202`.

## (ii) Regressions introduced by the diff

- **A title correction now requires closing the phase.** The new `pn != po` predicate compares the entire phase record. Changing “data record” to “data records” in the open `v0.5.14` heading passed on `eff80797` with the same valid opening comment and a normal phase approval. The final code demanded `CLOSE-V0514`. Compare the parsed phase version for a switch and retain the explicit open-to-closed case. `scripts/lane.py:597–604`.
- **The import test infers a package Python would require the caller to supply.** In a module under `refute`, `importlib.import_module(".experimental")` now reports a violation, although Python raises `TypeError` before importing anything. The new test expects that false positive. Resolve relative calls only when the package is supplied and statically known, including an explicit `__package__` where its value is known. `tests/test_lane_experimental_imports.py:78–82,195`.

## Other findings (for limits.md, next gate)

Both versions miss `__import__("", globals(), fromlist=["experimental"], level=1)` from package `refute`. The detector resolves the base package but never inspects `fromlist`. `tests/test_lane_experimental_imports.py:70–77`.

I verified the clean detached checkout at `349a37ca` and the specified diff. I ran 41 read-only test bodies and compared the relevant paths with `eff80797` using in-memory probes. I did not run write-producing fixtures, reproduce a live ref-permission race, query GitHub Actions, or run exact-SHA full CI.

