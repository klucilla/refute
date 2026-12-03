Round 3, the last, on the same draft charter. The working directory is now a clean detached checkout
of `e0d2c3506067272e7800b627a00a2304b5aada14`; `git diff 9e76cfd0 e0d2c350 --
docs/plans/v0.5.19-charter.md` shows how your round 2 fixes were applied (round 2's prompt and
answer are stored in `docs/plans/v0.5.19-charter-codex/`). Same rules: read only, write nothing, do
not reopen the maintainer's decisions, English, at most about 600 words.

Check, citing lines: (1) each round 2 fix is applied faithfully; the only departures are line
rewrapping and "pool rule §§2-5" for "§§2 to 5"; (2) nothing new is wrong or contradictory across
§§4 to 10, and no number, stop or safeguard was lost; (3) the file is at most 150 lines. There is no
round 4: name only what must change for the draft to go to the maintainer, with exact replacement
text that keeps the file at most 150 lines.

End with one line: `VERDICT: APPROVABLE` or `VERDICT: FIX_REQUIRED` followed by a numbered list of
exact fixes.
