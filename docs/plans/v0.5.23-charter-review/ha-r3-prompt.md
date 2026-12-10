# Codex review, round 3 of 3 (the last): the v0.5.23 charter draft (block HA, #218)

Same thread and same clone as rounds 1 and 2. The revised draft `docs/plans/v0.5.23-charter.md` (149
lines) replaces the one you reviewed; read it again in full. This is the last round: no fix will be
reviewed after it.

**Question (answer exactly this):** Is this approvable AS A CHARTER? Answer APPROVABLE or NOT
APPROVABLE; list blocking findings separately from non-blocking ones; lock-level detail belongs in the
lock-spec, not here.

Also say, in one line each: (1) whether the exposure and authority item (section 3, choice (0)) is the
only blocking finding left, if any remain; and (2) whether, as now written, it is a defect of the
charter's text or a precondition that the maintainer must satisfy before opening.

**How each round-2 finding was applied:**
1. Authority: section 3 no longer asserts any authority. It states facts (OPEN-V0522, item 1, approved
   a charter whose C1 is a paper verdict from the published files; the GA reading is disclosed in
   v0.5.22's lock-spec, section 1) and makes opening conditional on a #218 record of either (a) an
   authorization the maintainer cites, or (b) a narrow exception to Process diet 2, item 4, adopted
   after the blind review of ROADMAP.md item 6. Choice (0) has both branches.
2. Lock without a run: criterion 3 now gives `INCONCLUSIVE` only after a run started under (b2); if no
   run started, C1 is "not run" with no verdict.
3. Release without delivery: both release conditions now require a recorded delivery (sent, not
   bounced); the 14 days count from it. During the embargo the public repository holds the
   before-entries and only SHA-256 values for every later record; times and statuses stay sealed.
4. Gate while sealed: criterion 5, section 10 and stop (c) now allow a limits report and gate record
   that cite sealed records by SHA-256 only.

Non-blocking ones applied: a recorded translation of a check stands (C1-08); no new execution after
expiry, a started locked run finishes; criterion 4 records the reason and available coverage.

The maintainer's decisions listed in round 1 still hold and are not reopened. Do not create, edit or
delete files; no tests, no network. For each finding give the line, the problem, a scenario and the
smallest fix.
