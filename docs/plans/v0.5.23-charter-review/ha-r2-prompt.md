# Codex review, round 2 of at most 3: the v0.5.23 charter draft (block HA, #218)

Same thread and same clone as round 1. The revised draft `docs/plans/v0.5.23-charter.md` (149 lines)
replaces the one you reviewed; read it again in full.

**Question (answer exactly this):** Is this approvable AS A CHARTER? Answer APPROVABLE or NOT
APPROVABLE; list blocking findings separately from non-blocking ones; lock-level detail belongs in the
lock-spec, not here.

**How each round-1 finding was applied:**
1. Overstated verdict: section 1 now defines C1 as the 54 specified checks, says how each value is
   obtained (pinned outputs or the script's literals) and how it is compared (exact, rounded, or inside
   a printed range), and limits the meaning to those checks, with the range case stated.
2. Exposure and item 4: section 3 states the exposure, why no choice of Refute rests on it (author's
   checks, printed values, expressions mirroring the cited script lines, now also checked in the
   revalidation), and makes it an explicit decision of the maintainer at opening, choice (0); without
   it the phase does not open.
3. Dropping rows: removed. All 54 row IDs stay in expected coverage; an unresolved row leaves
   criterion 1 unmet (no lock).
4. Cache binding: section 3 binds the tree's bytes to the pinned commit's objects and the
   `SHA256SUMS` blob of that commit, never a working copy; section 6 makes input verification a check
   that must pass before (b2) takes effect.
5. Caps: they now cover all scientific executions of the phase, pre-lock fetches, failures and all
   phase copies under `.cache/`; the 4-block cap runs to the close, the gate outside.
6. Time box: execution stops 7 days after approval unless extended under ROADMAP.md item 3; the reply
   period runs on its own and does not move the time box.
7. No-lock path and delivery failure: criterion 2 now records "not run" and no verdict, with no notice
   and no reply period, and a gate on either path; criterion 5 keeps the result sealed until a
   delivery that reaches the author first; section 10 states the release conditions.

Non-blocking ones applied too: the sources link is pinned to `2081d8fe`; "no scientific execution on
GitHub Actions"; the `src/` sequence is explicit (approval of the diff before the first commit, then
full CI on it).

The maintainer's decisions listed in round 1 still hold and are not reopened. Do not create, edit or
delete files; no tests, no network. For each finding give the line, the problem, a scenario and the
smallest fix.
