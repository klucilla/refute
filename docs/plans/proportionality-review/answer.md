APPROVABLE_WITH_CHANGES

This is a language-model review, not a verdict; the maintainer decides adoption. Eight findings are
blocking (B1 to B8); text changes can resolve all of them, and each has an exact replacement below.
Eleven are non-blocking (N1 to N11). I chose no value for k, M or the round cap.

Conventions. "draft" is `docs/plans/proportionality-rule-draft.md`; "CLAUDE" is `CLAUDE.md`;
"ROADMAP" is `docs/plans/proportionality-review/roadmap-how-phases-work.md` (line numbers of the
excerpt, not of `ROADMAP.md`); "DP" is `docs/data-publication.md`. Line numbers are those of the
files as delivered. In every "old" text the draft's line breaks are replaced by spaces; nothing
else is altered. Where a replacement decides something that is the maintainer's to decide, I say so
and give the reading that keeps the existing rule.

Two limits of this review. (1) I could not read `ROADMAP.md` line 105 ("Process diet 3: the lanes
are on hold and not in force"), `right-of-reply.md`, `two-lanes-proposal.md` or the mandate comment
itself; I rely on the quotations in the prompt and in the draft. (2) The edits that section 7
announces for `CLAUDE.md` and `ROADMAP.md` are not written, so their wording was not reviewed (B8).

---

## 1. Faithfulness

**Point 1 (preparation bounded by a declared multiple of the measurement's own cost): draft
section 1, L11-20. Met in form, narrowed in three ways.**

- The mandate bounds preparation by "the measurement's own cost". The draft bounds it by a
  projection M made at charter time (L13-14) and never compares it with the cost the measurement
  actually has. If the locked measurement is smaller than the charter's scope, the bound is looser
  than the mandate's and nothing records it. Part of **B2**.
- "Cost" is narrowed to CPU-h and GB downloaded of scientific executions (L14, L16). Codex rounds,
  maintainer time, calendar time and disk peak are outside it. This agrees with CLAUDE L64-68
  ("Caps, ledgers and the phase log count scientific executions only ... no charter may require
  it"), so it is a narrowing the standing rules impose; the draft should say so in a few words.
  **N1.**
- "Preparation" is not defined (L15). Only "every pre-lock scientific execution" (L16) is metered,
  and the draft does not say whose: executions in the engineering lane (CLAUDE L186), in an earlier
  exploratory phase, or before the charter are not clearly inside the sum. Part of **B2**.
- Widened: the reservation mechanism of L16-19 (a maximum committed before every execution, actual
  use after) is more than the mandate asks, and it reaches below the 5 CPU-h threshold of the caps
  ledger (CLAUDE L64, L117-119). It is a duty added, not a relaxation; see **B8**.

**Point 2 (exposure declared from committed records as a limit): draft section 2, L22-30. Met,
with one sentence beyond the mandate.**

- The limit sentence (L29-30) and the search (L24-27) do what the point asks, and L27-28 keeps
  Process diet 2, item 4 as the substantive rule. That is the right structure.
- "An identifier mention alone is not exposure" (L27) is not in the mandate. It defines exposure
  downward and leaves the classing of each hit to whoever reads the output. **B3.**

**Point 3 (at most 5 Codex rounds per lock; a missed cap is a stop, never a budget amendment):
draft section 3, L32-40. Met, widened in two ways.**

- The count is strict (from the first request, incomplete rounds and replacement drafts included,
  L34-35) and "no budget amendment resumes that attempt" (L40) is the mandate's clause.
- Widened: L38 ("If either is spent") puts the phase's charter budget of rounds (CLAUDE L58-59)
  under the same no-amendment clause, one sentence after saying that "the phase-budget stop applies
  as it stands" (L38). The mandate speaks of the per-lock cap only. **N5.**
- Widened: section 6(a) (L60-62) gives a route to lock after a missed cap. The mandate says a
  missed cap is a stop; it says nothing of what may follow. A rule must say it, so the addition is
  defensible, but it is the draft's, not the mandate's, and it is the most sensitive sentence of
  the page. **B7.**
- For the maintainer's attention, not a finding against the draft: the mandate's five replaces
  "up to three for a lock" (CLAUDE L53, L57). The counting is stricter than today's, the ceiling is
  higher. Section 7 states the replacement (L69-70); the header should name it as a relaxation
  (**B1**).

**Point 4 (three maintainer stops per phase): draft section 4, L42-47. Narrowed.**

- The draft gives "at most three routine stops" (L44) and keeps "every other mandatory checkpoint,
  approval and triggered stop" (L46-47). A confirmatory phase therefore still has more than three
  maintainer stops: the pre-registration checkpoints "at each step" (CLAUDE L338-339), a drand
  checkpoint, public text, the phase report, a publication, a dependency change (CLAUDE L103-105),
  the ask-first list (CLAUDE L406-418). This narrowing is what keeps Process diet 2, items 2 and 7
  intact, and I do not ask for it to be undone. But "routine" is undefined, so the count of three
  cannot be checked and one reading removes stops. **B5.**

**Point 5 (engineering releases are not phases): draft section 5, L49-56. Met, widened once.**

- "also while the lanes are on hold" (L51) is not in the mandate. Without it the point would have
  no effect today; with it, section 5 puts one piece of engineering-lane work in force while the
  standing record holds the lanes. The maintainer should confirm this explicitly at adoption, and
  section 7 must name the record it qualifies. **N9, B8.**
- The condition of L51-53 is stated in words only; no record or check establishes it. **B6.**

**Beyond the five points.** Section 6 (see above) and the header's applicability clause. The
header applies the rule "to phases opened after" adoption (L7-8), but section 5 is about work that
is not a phase, so the clause does not say when section 5 starts to apply. **N2.**

---

## 2. Safeguards

No sentence of the draft, read with its header ("apart from what it states, it relaxes no rule,
and in doubt the existing rule applies", L8-9), openly removes a safeguard of Process diet 2,
item 7, the pre-registration process, the non-negotiable rules, "results are never tuned to pass a
gate", "no earlier verdict changes" or the advance rule with its amendment. Every stop of sections
1 and 3 falls before a lock, so before any hidden or fresh data is read; no choice at such a stop
is made with results known, and section 6's last sentence (L64) gives the stop no verdict. The
weaknesses are in what the draft leaves to a reader's or the builder's judgment.

**B1 [BLOCKING]. The header does not say which rules the draft relaxes (L7-9).** "Apart from what
it states" lets any sentence be read as a stated relaxation: "an identifier mention alone is not
exposure" (L27), "at most three routine stops" (L44), "the maintainer may lock the existing
candidate" (L60). Process diet 2 names its relaxing items (CLAUDE L79-80); this rule should too.

- File: draft, L7-9.
- Old: `**Applies** to phases opened after the maintainer's adoption in #218 is recorded. No earlier verdict, label or record changes; apart from what it states, it relaxes no rule, and in doubt the existing rule applies.`
- New: `**Applies** to phases opened, and to releases started, after the maintainer's adoption in #218 is recorded. No earlier verdict, label or record changes. It relaxes two rules only: the limit of Codex rounds for a lock (section 3) and where a release may run (section 5). Sections 1, 2, 4 and 6 only add duties; in doubt the existing rule applies.`

**Option (a) of section 6 (L60-62). B7 [BLOCKING].** Three terms carry the whole safeguard and
none is checkable as written.

- "the existing candidate": the candidate Codex last reviewed, or the one fixed afterwards that no
  review has seen? A section 3 stop happens precisely when the cap is spent "without `APPROVABLE`
  on the current candidate" (L38-39). As written, (a) can lock a candidate whose final form no
  round reviewed.
- "no blocking finding remains": by whose account? If the builder fixes a blocking finding after
  the fifth round, only the builder says it is closed. CLAUDE L62-63 sends a fix that touches
  order, hidden-data access, coverage or evidence back to Codex; with the cap spent it cannot go
  back, and (a) must not be the way round that rule.
- "every mandatory prerequisite": not defined. Section 1's stop is triggered by "a next required
  execution that cannot fit" (L19); if a required execution did not run, a reader cannot tell
  whether a mandatory prerequisite is missing. And when the trigger is "a compliance that cannot be
  checked" (L19-20), (a) can lock with the cap's status unknown and unrecorded.

The replacement makes (a) depend on committed records only. It has one consequence the maintainer
should see: (a) then needs at least one counted round whose committed answer covers the exact SHA
to be locked.

- File: draft, L60-62.
- Old: `(a) The maintainer may lock the existing candidate only if committed evidence establishes every mandatory prerequisite and no blocking finding remains; residual limitations go into the pre-registration and the ROADMAP's limits-label rule applies as it stands.`
- New: `(a) The maintainer may approve the lock of a candidate only if the committed answer of a counted round on the exact SHA to be locked lists no blocking finding, and committed evidence establishes everything a standing rule or the charter requires before a lock (order proofs, section 2's search, required reviews, the exact-SHA CI evidence). The stop, its trigger, the settled use, the rounds spent and every preparation step left undone go into the pre-registration; the ROADMAP's limits-label rule applies as it stands.`

**The exposure search of section 2 (L24-30). B3 [BLOCKING].**

- The rules are committed "before selection" (L24) but after exploration, by a builder who knows
  what was explored. The protection is that the search must cover "every documented exposure and
  logged exploratory read" (L26). That coverage is asserted, not checkable: the draft does not
  require the record types left out to be listed, so a reader cannot tell an omission from an
  exclusion. The phase logs (CLAUDE L128-130) and `docs/engineering/log.jsonl` (CLAUDE L186) are the
  records in which exposure is logged today and should be named as never excludable.
- "An identifier mention alone is not exposure" (L27): the selection output and the claim
  themselves mention every selected identifier, so some hits must be classed as mentions. The draft
  does not say that the classing rule is part of what is committed before selection. As written,
  the builder classes each hit after seeing which targets were selected.
- "The search runs against the actual lock parent; its SHA, output ... go into the locked
  pre-registration" (L25-27): the tree of the lock's parent cannot hold the output of a search run
  on that same tree. Two readers will resolve this differently (search an earlier commit; or commit
  the output only in the lock commit). The replacement takes the literal reading and makes it
  reproducible; the maintainer may prefer another form, provided a diff or a rerun can check it.
- L28-29, "If a newly recorded exposure invalidates the selection": "invalidates" is a judgment and
  "newly" has no end date. See **N4**.

- File: draft, L24-28.
- Old: `Before selection, the record types, identifier aliases and deterministic search rules are committed. The search runs against the actual lock parent; its SHA, output and source citations, covering every documented exposure and logged exploratory read, go into the locked pre-registration. An identifier mention alone is not exposure; known exposure or influence still disqualifies under Process diet 2, item 4.`
- New: `Before selection, these are committed: the record types searched and those excluded, each exclusion with its reason (phase logs and the engineering log are never excluded); the identifier aliases; and the deterministic rules that search and that class each hit as exposure or as mention. The search runs on the tree of the lock commit's parent; the lock commit adds its output, which a rerun of the committed rules on that parent reproduces. That SHA and every hit, with its class and source citation, go into the locked pre-registration. Only the committed rules class a hit as a mention; in doubt it is exposure, and known exposure or influence still disqualifies under Process diet 2, item 4.`

**A projection M or a multiple k chosen to suit the work. B2 [BLOCKING].**

- k is the maintainer's, with a reason (L15); "M, k and the caps never rise" (L20) and section 7's
  exclusion from the one-line cap increase (L70-71) close the upward route. Good.
- M is the weak term. "(only the registered measurement, with the evidence for M)" (L14): at
  charter time nothing is registered yet, so the phrase cannot mean what it says; "evidence" is
  undefined; and a wide charter scope gives a large M and a large cap whatever is finally locked.
  Nothing compares preparation with the measurement's recorded cost afterwards.
- The replacement defines preparation, makes M recomputable, and has the report state both
  quantities. It does not decide what a missed ex-post bound means beyond "reported": that, and
  whether a narrowed scope must lower M, are the maintainer's (**N6**).
- M must be derived without reading any holdout or hidden window (CLAUDE L135-136); "from committed
  records" in the replacement keeps that.

- File: draft, L13-15.
- Old: `The approved charter commits, before preparation, the measurement's scope, a projection M of its cost in CPU-h and in GB downloaded (only the registered measurement, with the evidence for M) and a multiple k with the maintainer's reason. Per resource, preparation is capped at k × M;`
- New: `The approved charter commits, before preparation, the measurement's scope, a projection M of its cost in CPU-h and in GB downloaded (only the run the lock will register, computed from committed records by an arithmetic the charter shows) and a multiple k with the maintainer's reason. Preparation is every scientific execution (Process diet's definition) made for that measurement from the charter's approval to the lock commit, in either lane and in any log. Per resource, preparation is capped at k × M;`
- File: draft, L20.
- Old: `M, k and the caps never rise; existing budgets apply.`
- New: `M, k and the caps never rise, by amendment or otherwise; existing budgets apply unchanged, and k × M is not by itself a higher cap under Process diet 2, item 4. The phase report states, per resource, settled preparation use, M and the measurement's recorded cost; preparation above k times the recorded cost is reported as a missed bound and changes no verdict.`

**What counts as a Codex round on a lock. B4 [BLOCKING].**

- "the same intended lock" (L34) has no identity. A renamed or split claim, or a design
  consultation held before the lock is "intended", starts a new count. Tie the count to the
  measurement the charter names.
- A round is recorded "with its ordinal, prompt, reviewed SHA and outcome" (L35-36), but the draft
  does not say when. If everything is committed afterwards, an incomplete or abandoned round that
  was never committed leaves no trace, and the count rests on the builder's account. Committing the
  ordinal, prompt and SHA before the request is sent makes the count checkable to the extent commit
  order is; the thread id (CLAUDE L59-60) ties the record to the conversation. A request that is
  never recorded at all cannot be found from committed records; that residue cannot be removed by
  text and should be accepted knowingly.
- "`APPROVABLE`" (L38) is not a term of CLAUDE or the ROADMAP excerpt for a Codex answer. Say where
  it is read from.
- "A standing review is exempt only if it does no lock-design or lock-readiness work" (L36) is the
  right direction. It means the round's final review (CLAUDE L400-402) or the review of a `src/`
  diff (CLAUDE L105-106) counts when it assesses the lock. Combined with "Required reviews stay
  mandatory" (L40) this is safe: a required review that cannot fit is a stop, not a skipped
  review. Section 7 must name the sentence of CLAUDE L60-62 that this qualifies (**B8**).

- File: draft, L34-36.
- Old: `Every Codex request to design, assess or recheck the same intended lock counts from the first, incomplete rounds and replacement drafts included, each committed with its ordinal, prompt, reviewed SHA and outcome.`
- New: `Every Codex request to design, assess or recheck the lock of a measurement the charter names counts against that measurement's five from the first, in any lane or thread, incomplete rounds, replacement drafts and renamed or split claims included. Its ordinal, prompt and reviewed SHA are committed before it is sent; its thread id and outcome, after.`
- File: draft, L38-40.
- Old: `If either is spent without `APPROVABLE` on the current candidate, or that candidate needs a counted round that cannot fit, it is a stop under section 6; no budget amendment resumes that attempt.`
- New: `If the five are spent without `APPROVABLE` as the outcome line of a committed answer on the SHA to be locked, or that candidate needs a counted round that cannot fit, it is a stop under section 6; no amendment, cap increase or new count resumes that attempt.`

**The stops section 4 plans and keeps. B5 [BLOCKING].**

- "At most three routine stops" (L44): "routine" is defined nowhere. Reading A: the charter may
  plan no stop of its own beyond three, and every stop a standing rule requires stays outside the
  count. Reading B: a phase has three stops, and the pre-registration checkpoints, the approval of
  the phase report (CLAUDE L104) and the charter-called stop before the first commit in `src/`
  (CLAUDE L105-106) are folded into them. Reading B removes stops that Process diet 2, items 2 and 7
  keep. L46-47 points to reading A, but "mandatory checkpoint" does not clearly cover a
  phase-specific stop that a charter adds (CLAUDE L87-88, L102-103).
- The replacement states reading A. Whether a charter may still call the `src/` stop of item 2 is
  the maintainer's choice; the text below keeps it, because it exists today.

- File: draft, L44.
- Old: `At most three routine stops: charter, lock (none without a lock) and closing.`
- New: `A charter plans at most three stops of its own: charter, lock (none without a lock) and closing.`
- File: draft, L46-47.
- Old: `Every other mandatory checkpoint, approval and triggered stop stays; the phase report lists each stop with its trigger, decision and approval.`
- New: `Outside the three, every stop, checkpoint and approval of a standing rule stays (Process diet 2, item 2, its `src/` stop included; each pre-registration checkpoint; Working mode, item 3), and so does every triggered stop; the phase report lists each stop with its trigger, decision and approval comment.`

**What section 5 lets a release do outside a phase. B6 [BLOCKING].**

- What it keeps is well chosen: Working mode (so the ask-first list, CLAUDE L406-418, and with it
  the maintainer's approval of a release and of public text), one Codex round, the dependency
  rules, the exact-SHA full CI evidence (CLAUDE L395-397, L450-451), and DP's checks (DP L103-147:
  the reply-period list, the maintainer's approval of public text, of each tag and of each
  publication).
- What it lacks: the condition "preserves scientific rules, thresholds, locks, calibrations, frozen
  batteries, verdicts, records and scientific behaviour" (L51-53) has no evidence attached. While
  the lanes are on hold, `scripts/lane.py`, the `lane` job and the open-locks check (CLAUDE L184)
  are, by the standing record, not in force, so nothing deterministic says whether a release meets
  the condition; the builder's account decides whether work needs a phase. A release normally
  changes `pyproject.toml` (the version), which is inside the code hash (CLAUDE L259-261): on a
  claim that is locked and has no committed results, that makes the claim TAMPERED. The draft says
  "preserves ... locks" but names no check.
- "A release" is not defined: a tag, the GitHub release, the package uploads and the Zenodo archive
  are separate gated steps in DP (L97-101, L126-131).
- "preserves ... scientific behaviour" does not say relative to what. Under Working mode a phase
  commits directly to `main` (CLAUDE L346-349); a release tagged on `main` during an open phase
  ships that phase's unfinished state. The replacement bounds only the release's own commits;
  whether a release may be cut while a phase is open is the maintainer's (**N10**).
- The path lists of CLAUDE L163-165 are used below as a list, which is possible while the lane
  machinery is on hold.

- File: draft, L51-53.
- Old: `A release is engineering work outside a phase, also while the lanes are on hold, if it preserves scientific rules, thresholds, locks, calibrations, frozen batteries, verdicts, records and scientific behaviour, and leaves future confirmatory scope untouched.`
- New: `A release (a version tag, its GitHub release and its package and archive publications) is engineering work outside a phase, also while the lanes are on hold, if it preserves scientific rules, thresholds, locks, calibrations, frozen batteries, verdicts, records and scientific behaviour, and builds no future confirmatory scope. Its issue records the evidence before the tag: its own commits, from the base the issue names to the tagged commit, change no path that Two lanes, section 2.1, lists as `phase`; they change no file inside the code hash of a claim that is locked and has no committed results; and the recorded-value tests pass in the full run on the tagged commit.`

**The advance rule and its amendment.** Section 6(b) and L64 do not weaken them: 'not run' is
neither a PASS nor an infeasibility record, and the closing decision stays the maintainer's "under
the gate and advance rules" (L63-64). This matches the time box (ROADMAP L49-53). The wording
"no basis for advancing" can be read two ways; see **N7**.

**Not weakened, checked:** rerun approval (a reservation under section 1 is not an approval;
CLAUDE L119-123 stands); hidden data (no sentence permits a read before a lock); deterministic
verdicts and their vocabulary; evidence for every PASS and zero coverage; the non-negotiable rules
(section 5 keeps DP's reply-period checks; CLAUDE L243-244 is untouched); "no earlier verdict
changes" (L8).

---

## 3. Checkability

Checkable as written: k and M as charter values; "never rise"; the three planned stops, once B5 is
applied; the report's list of stops (L47); the limit sentence of L29-30; 'not run' (L63); the
exact-SHA CI evidence (L54-55).

Not checkable as written, with the finding that fixes each: the sum that the cap bounds (B2); M's
evidence (B2); coverage of the exposure search and the class of each hit (B3); the identity of a
lock and the completeness of the round count (B4); the count of three stops (B5); section 5's
condition (B6); "no blocking finding remains" and "every mandatory prerequisite" (B7).

**N3 [NON-BLOCKING]. The reservation mechanism of L16-19 rests on terms the draft does not fix.**
"committed before launch": a commit's date is set by its author; this project proves order by the
push run's `created_at` (CLAUDE L388-390) or by the phase log's machine timestamp (CLAUDE
L128-130). A push per execution would start a CI run each time (CLAUDE L351-352), which works
against the rule's purpose; the append-only phase log already has a "before each run" entry and is
the cheaper carrier. "each reserved maximum is enforced": by what, and what is recorded when an
execution passes it. "settled use": what an execution with no recorded actual use counts as. I
give one sentence that closes the last two without adding a mechanism; where the reservation is
written is for the charter.

- File: draft, L17-18.
- Old: `a maximum for each resource is committed before launch and actual use after it ends; each reserved maximum is enforced.`
- New: `a maximum for each resource is recorded before launch and actual use after it ends, in the committed record the charter names; an execution that passes its maximum is ended and recorded, and one with no recorded use settles at its maximum.`

**Terms a charter or a lock would still have to define, after the changes above:**

1. How CPU-h is measured (process CPU time or wall time times workers) and how GB downloaded is
   counted (cache hits, retries, partial downloads) (L14).
2. The arithmetic and the committed records from which M is computed (L14; B2).
3. Which committed record carries the reservations, and what proves "before launch" (L17; N3).
4. What makes an execution "required" (L19), as distinct from what a standing rule requires before
   a lock (L60-61; B7).
5. "Selection", for a measurement that has no draw, for example a prospective one (L24).
6. The record types, exclusions, aliases and classing rules of the search (L24; B3), and where
   "each result of the lock" carries the limit: dossier, verdict record, public text (L29; N8).
7. The measurement names that give each lock its count (L34; B4).
8. Where the outcome line of a Codex answer is read from, and whether an answer short of
   `APPROVABLE` with no blocking finding exists as an outcome (L38; B4, B7).
9. Which Codex reviews of the phase do "lock-design or lock-readiness work" (L36).
10. The base commit of a release (L51; B6).
11. "Blocking finding": the label must be Codex's in the committed answer, not the builder's (L61;
    B7).

---

## 4. Consistency

The draft is consistent with CLAUDE and the ROADMAP excerpt on the gate (L46; ROADMAP L7-11), on
shared comments and the lock's next step (L44-46; CLAUDE L106-110), on the exposure rule it keeps
(L27-28; CLAUDE L132-136), on the dependency and CI gates of a release (L54-55; CLAUDE L259-270,
L450-451), on DP, and on the closing decision (L63-64; ROADMAP L49-53).

**B8 [BLOCKING]. Section 7 (L68-73) is incomplete and partly imprecise, and the edits it announces
were not reviewed.**

Omitted or unnamed:

1. **ROADMAP L15-21.** "Resource accounting and record-keeping are never an exit criterion: a slip
   is an erratum" stands against L19-20, where "a compliance that cannot be checked is a stop". A
   missing actual-use record is an erratum under the first and a stop under the second; and a
   breach of a stop "is never a slip ... the result it touches is not evidence" (ROADMAP L19-21).
   Two readers will treat the same missing record in opposite ways, and the header's "in doubt the
   existing rule applies" would make the cap's own stop inoperative. Section 7 lists only the
   release exception for `ROADMAP.md`. The replacement below follows the draft as written (it is a
   stop, and never an exit criterion). If the maintainer wants the erratum reading, L19-20 must
   change instead.
2. **ROADMAP L18**, "A limits label names failed scientific targets only", against L29-30, which
   gives every result of the lock a "limit" that is not a failed target. See **N8**.
3. **CLAUDE L64 and L117-119** (a caps ledger only above 5 CPU-h): section 1 records every pre-lock
   scientific execution, whatever its size. Section 7 names item 1 only for section 1.
4. **CLAUDE L88-90** (a charter change is a dated amendment): "never rise" (L20) also bars an
   amendment from raising M, k or the caps; section 7 names only the one-line increase.
5. **CLAUDE L60-62** (the reviews outside the budget, never skipped): qualified by L36; see B4.
6. **CLAUDE L87-88** ("A charter adds stops") and item 1's "reviews and stops" (L85-86): limited by
   section 4. Section 7 gives item 2 only for section 4.
7. **CLAUDE L254-256** ("Pre-registration process"): section 2 adds a commit before selection and a
   search before the lock; the order rule should point to it.
8. **The standing record "Process diet 3: the lanes are on hold and not in force"** (`ROADMAP.md`
   line 105, outside the excerpt) and **CLAUDE L152** (the engineering lane "may be used only from
   the commit that `ROADMAP.md` records as completing the implementation"): section 5 makes a
   release engineering work "also while the lanes are on hold". Section 7 says "Two lanes" is
   "aligned" and does not name the hold.
9. **CLAUDE L53**: "Codex: up to three rounds" there covers confirmatory work as a whole, and L57
   covers "a lock, a verdict or a rule change". Replacing "both lock-round limits" must leave the
   limit for a verdict and for a rule change as it is.

Imprecise: "aligned" and "adopt" (L68, L70) do not say what text changes. ROADMAP L64-67 requires a
fresh blind review before a rule change in either file; this review saw the draft, not the edits.
The simplest sound adoption inserts sections 1 to 6 verbatim and limits every other edit to a
pointer; any other wording would be a rule change that no reviewer has seen.

- File: draft, L68-73.
- Old: `` `CLAUDE.md`: "Phases", item 2 (releases), with "Two lanes" and Working mode aligned with section 5; both lock-round limits ("Exploratory and confirmatory work" and "Process diet") replaced by section 3; Process diet 2, items 1, 2 and 4, adopt sections 1, 4 and 2, and item 1 excludes section 1's caps from its one-line cap increase; section 6 added, bound by item 7. `ROADMAP.md`, "How phases work": the release exception of section 5. Unchanged: the gate, the advance rule and its amendment, the limits-label rule, the non-negotiable rules, Process diet 2, item 7, and every safety, privacy, machine, deletion and dependency rule. ``
- New: `` Adoption inserts sections 1 to 6 verbatim in `CLAUDE.md`; every other edit only points to them, and any other wording is a rule change with its own blind review. Pointers in `CLAUDE.md`: "Phases", item 2, and "Two lanes", opening paragraph (section 5, which holds while the lanes are on hold); the limit of rounds for a lock in "Exploratory and confirmatory work" and in "Process diet" (section 3; the limits for a verdict and a rule change stay), and the reviews outside the budget (a required review that does lock work counts and is never skipped); the caps-ledger line and Process diet 2, items 1 and 4 (section 1: every pre-lock scientific execution is recorded; no amendment or one-line increase raises M, k, their caps or the five); items 1 and 2 (section 4); item 4 and "Pre-registration process" (section 2). Pointers in `ROADMAP.md`: "How phases work", first bullet, and the record of Process diet 3's hold (section 5); "Exit criteria are about the phase's question" (a stop of section 1 or 3 is a stop and never an exit criterion; section 2's limit is not a limits label). Unchanged: the gate, the advance rule and its amendment, the limits-label rule, the non-negotiable rules, Process diet 2, item 7, and every safety, privacy, machine, deletion and dependency rule. ``

One observation about the delivered files, not about the draft: CLAUDE L81 and ROADMAP L45 say
Process diet 2 "is amended by Process diet 3", and CLAUDE L150-188 states "Two lanes" as rule text,
while the prompt quotes a standing record that the lanes are on hold. I could not see how much of
Process diet 3 that hold covers. Section 5 and the pointers above depend on it.

---

## 5. Length and clarity

**Length.** The draft has 73 lines and about 810 words (a read-only line and word count; I rendered
nothing). I rely on the adviser's rendering for "one page". Four lines run past the file's wrap
(L3, L19, L28, L71: 141, 137, 121 and 160 characters); that is cosmetic. **The changes requested
here add roughly 400 words, so the page must be rendered again after them, and it will probably not
fit as it stands.** Section 7 is the natural place to make room: it is an adoption record, not rule
text, and it is spent once the edits are made. Moving it to the adoption comment or to a record
under `docs/plans/` returns more than the changes add. **N11 [NON-BLOCKING].**

**Sentences two readers could apply differently**, beyond those under B1 to B8:

- **N4 [NON-BLOCKING]. L28-29**, "If a newly recorded exposure invalidates the selection, the work
  stops": "invalidates" is a judgment, "newly" has no end, and "stops" could be read as a stop of
  section 6, which would open option (a).
  - Old: `If a newly recorded exposure invalidates the selection, the work stops and the existing order and approval rules apply.`
  - New: `If an exposure recorded or found at any time touches a selected target, the work stops (not a stop of section 6) and the existing order, approval and rerun rules apply.`
- **N5 [NON-BLOCKING]. L37-40**: "the phase-budget stop applies as it stands" against "If either is
  spent ... no budget amendment resumes that attempt". The replacement under B4 limits the
  no-amendment clause to the five; if the maintainer wants it for the phase budget too, the draft
  should say so and section 7 should name CLAUDE L58-59.
- **N6 [NON-BLOCKING]. L13-15, L20**: the draft is silent on a charter scope that narrows before
  the lock while M stays (the cap is then looser than k times the measurement). It is also silent
  on a later phase that takes up the same measurement after a stop: a new charter gives a new M, a
  new k and a new five, which makes "never a budget amendment" a formality. Both are the
  maintainer's to decide. One sentence, modelled on CLAUDE L133-135, would at least make a second
  attempt visible without deciding anything; it could close section 6:
  - Add after L64: `A later charter for the same measurement cites the stop, and the use and the rounds already spent.`
- **N7 [NON-BLOCKING]. L64**, "A stop gives no scientific verdict and no basis for advancing": one
  reader takes it as the time box's "closes nothing and advances nothing" (ROADMAP L50); another as
  a bar on any close under case (c) of the amendment while a measurement is 'not run'.
  - Old: `A stop gives no scientific verdict and no basis for advancing.`
  - New: `A stop gives no scientific verdict; by itself it closes nothing and advances nothing, and 'not run' is neither a PASS nor an infeasibility record.`
- **N8 [NON-BLOCKING]. L29-30**: where the limit is carried, and how it relates to a battery's
  limits label (ROADMAP L18, L32-38).
  - Old: `Each result of the lock carries the limit 'exposure declared from committed records only'.`
  - New: `Each result of the lock carries, in its dossier and in any text that cites it, the limit 'exposure declared from committed records only'; it is not a battery's limits label and changes no verdict.`
- **N1 [NON-BLOCKING]. L14**: say that cost is counted as Process diet counts it. The replacement
  under B2 does it with "(Process diet's definition)".
- **N2 [NON-BLOCKING]. L7-8**: when section 5 starts to apply. The replacement under B1 covers it.
- **N9 [NON-BLOCKING]. L51**, "also while the lanes are on hold": clear, but it is a decision the
  mandate's words do not contain; the adoption comment should confirm it.
- **N10 [NON-BLOCKING]. L51-56**: the draft does not say whether a release may be tagged while a
  phase is open and has uncommitted-to-results work on `main`. The replacement under B6 covers the
  locked-claim case only.
- **L19**, "Reaching a positive cap ... is a stop": it is a stop even when no further execution is
  needed. That is harmless, since option (a) is then available, but one reader may not stop. No
  change requested.
- **L18-19**, "fits both caps": "both" means the CPU-h cap and the GB cap; clear in context.
- **L44**, "(none without a lock)", and **L56**, "Any other release is phase work": clear.

---

## Summary of findings

| Id | Kind | Draft lines | Subject |
|---|---|---|---|
| B1 | blocking | L7-9 | The header does not name the rules relaxed; applicability to releases |
| B2 | blocking | L13-15, L20 | "Preparation" and M's evidence undefined; no check against the measurement's recorded cost |
| B3 | blocking | L24-28 | Search coverage and hit classing not checkable; the "lock parent" circularity |
| B4 | blocking | L34-36, L38-40 | Lock identity, timing of the round record, `APPROVABLE` |
| B5 | blocking | L44, L46-47 | "Routine" undefined; one reading removes standing stops |
| B6 | blocking | L51-53 | The release condition has no evidence; locked claims; "release" undefined |
| B7 | blocking | L60-62 | Option (a): candidate, blocking finding and prerequisite not checkable |
| B8 | blocking | L68-73 | Section 7 omits nine texts; the edits themselves were not reviewed |
| N1 | non-blocking | L14 | Cost is CPU-h and GB only, as Process diet counts |
| N2 | non-blocking | L7-8 | When section 5 applies (covered by B1's text) |
| N3 | non-blocking | L17-18 | Reservation record, enforcement, settlement |
| N4 | non-blocking | L28-29 | "Invalidates", "newly", and which kind of stop |
| N5 | non-blocking | L37-40 | Phase budget: "as it stands" against "no budget amendment" |
| N6 | non-blocking | L13-20, L64 | Narrowed scope; a later phase on the same measurement |
| N7 | non-blocking | L64 | "No basis for advancing" |
| N8 | non-blocking | L29-30 | The limit against the limits label |
| N9 | non-blocking | L51 | The hold on the lanes: confirm at adoption |
| N10 | non-blocking | L51-56 | A release while a phase is open |
| N11 | non-blocking | L66-73 | Length after the changes; section 7 can leave the page |

---

## Files read

All six delivered files, in full, and nothing else. No internet, no data, no file created or
changed in the package. Besides reading, I made a read-only line, word and line-length count of the
draft, and a read-only SHA-256 of each delivered file, which the session's environment rules
allowed; every payload hash equals the one recorded in the manifest.

| File | SHA-256 recorded in `MANIFEST.json` (verified by the adviser) |
|---|---|
| `docs/plans/proportionality-rule-draft.md` | `325e77a35a9e7b349e463b0eba3b4ec9447208c0060bba4c8d424dd55422a778` |
| `CLAUDE.md` | `12e46f913cdc2014f570f2bec00131d01a0973b48e0ad75bc426bba0c9619f5e` |
| `docs/plans/proportionality-review/roadmap-how-phases-work.md` | `8e8d4a7ce6ff9f5ae58ebabe29e5a0d3530fbab278edeed9a3eb7ae2164ea7ee` |
| `docs/data-publication.md` | `c2093080ff19c60a5ccb94086fe8c7f3725a5d26eaf0f0a779b675ec70508b48` |
| `docs/plans/proportionality-review/prompt.md` | `1a4a01465f80b29b23187ba6f684f387ba0e45270c1f91ce70a6ff427e7317ec` |

Also read: `docs/plans/proportionality-review/MANIFEST.json` (it records no hash of itself). Its
`roadmap_excerpt` entry records SHA-256
`6097e18c749007d6494b3267296d058f4b7bb1d5651d33252565c71557e90c6b` for `ROADMAP.md`, a file that
was not delivered and that I did not read.
