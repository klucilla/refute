# Refute v0.5.22: freeze review of the lock bundle

You are reviewing, read only, a bundle that is about to be locked. This is a new conversation: you
have no earlier context, and none is needed. Do not edit files. Do not run the third-party author's
code, Docker, or anything that reaches the network. You may read every file and run the
repository's own offline tests with its virtual environment if you wish.

The working directory is a clean clone of `klucilla/refute` at commit
`580e7ca43971989841fb45510be8aafff38542f8`.

## What to read

- **The charter:** `docs/plans/v0.5.22-charter.md` (its sources: `docs/plans/v0.5.22-charter-sources.md`).
- **Amendment 1 of the charter:** `docs/plans/v0.5.22-charter-amendment-1.md`.
- **The lock-spec:** `docs/plans/v0.5.22-lock-spec.md`. It states what the lock freezes and how
  each part behaves.
- **The bundle:** everything under `calibration/v0.5.22/` (claim, manifests, comparator in
  `compare/`, packager and host runner in `package/`, workflow and rulesets in `workflow/`,
  synthetic cases in `synthetic/`), the patch `calibration/v0.5.22/replicate-pack.diff` (a minimal
  `replicate` pack, applied in its own commit before the lock so that `refute lock` can load the
  claim), and its tests in `tests/test_v0522_bundle.py`.
- Project rules, if needed: `CLAUDE.md` and `ROADMAP.md`.

## Question

Is this bundle ready to be locked as specified? Answer APPROVABLE or NOT APPROVABLE, and list
blocking findings separately from non-blocking ones.

## Answer format

- **First line:** `VERDICT: APPROVABLE` or `VERDICT: NOT APPROVABLE`.
- **Blocking findings,** numbered: file and line, what is wrong, and the concrete scenario that
  shows it. A finding is blocking only if it would make the lock wrong, unsafe or untestable.
- **Non-blocking findings,** numbered, in the same form.

Keep it short.
