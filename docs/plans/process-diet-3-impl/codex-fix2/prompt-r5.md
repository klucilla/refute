# Round 5 (resumed): the scoped review of PD3-FIX-5, with a fail-open / fail-closed classification

You are still read-only: do not write, edit or delete any file, and run nothing that changes
state. Your working folder (the same path) is now a clean checkout of
`ef8b5838c00281630aa77570aac5119d0a6ba979`.

The maintainer's PD3-FIX-5 (#218, comment 7302353362; stored at
`docs/plans/process-diet-3-impl/fix5-comment-7302353362.md`). Its items 2 to 4, as written:

> 2. A final fix round is authorized, on the same files as ADOPT-PD3, item 3, plus limits.md and the fable-audit records, fixing all ten at once, each with the audit's reproduction as a regression test: the phase switch compares the full version string; import_module with package=__package__ or package=__name__ resolves to the module's package; A1 (any line containing "lanes in force from", in any case, must be exactly one line matching the activation format, else an error); A2 (a phase opening is refused if its comment or phase id was already open in an ancestor's ROADMAP.md); A3 (an open-form paragraph that contains the word "closed" is an error); B1 (any string constant naming refute.experimental is reported); B2 (utf-8-sig, and a fallback on the word "experimental"); B3 (a path is also classified in lower case and the strictest class is kept); B4 (every RECORDED_VALUE_TESTS entry must match tests/<name>.py and exist in the commit's tree); B5 (a missing scripts/ci_plan.py is an error after the root commit). N1 (sub-folders of tests/) is a gap of the adopted text: it goes to limits.md for the next blind review of the lists.
> 3. The activation record of commit 3 is exactly one line, with nothing before or after it: Lanes in force from `<40-hex sha>`.  (capital L, backticks, final period). The lower-case wording in PD3-FIX-1 and PD3-FIX-4 is superseded.
> 4. Review and termination: one round of the Codex conversation of PD3-FIX-2 (thread 01a22f2d), asked only whether each of the ten fixes is correct and whether the round's diff introduces a regression, classifying each result as fail-open or fail-closed. Only a fail-open result inside PD3-FIX-2's threat model returns the stop to me; anything else goes to limits.md, marked for the next phase gate. Then scripts/ci_evidence.py <sha> --level full on the final commit and, if it passes, commit 3 without a further stop. No change to pyproject.toml, uv.lock, any dependency, protection or ruleset; no push of a tag or another branch.

The audit is in `docs/plans/process-diet-3-impl/fable-audit/` (`agentA.md`, `agentB.md`). The
round's diff is `003bcfaa..ef8b5838` (`2e70cee6` stores the audit and the comment; `ef8b5838`
holds the ten fixes, their regression tests and `limits.md`'s L7; its message maps each one).

## Questions (only these)

1. Is each of the ten fixes correct, as item 2 states it?
2. Does the round's diff introduce a regression?
3. **Classify every result** (each incorrect fix, each regression, each other new finding) as
   **fail-open** (a guarded or phase change, an open-lock violation or an experimental import
   passes when it should fail) or **fail-closed** (a legitimate change is refused), and say for
   each fail-open result whether it is inside the threat model of PD3-FIX-2, item 1 (a mistake by
   the maintainer's own agent or an accidental bypass, not a deliberately crafted commit or an
   edited workflow).

## Your answer

In English, at most about 700 words. First line: `NO_FAIL_OPEN` (no fail-open result inside the
threat model) or `FAIL_OPEN`. Then each fix with its verdict and evidence (file and line, a
concrete case); then each regression or other finding with its class (fail-open inside the
model, fail-open outside the model, or fail-closed); then what you checked and did not check.
