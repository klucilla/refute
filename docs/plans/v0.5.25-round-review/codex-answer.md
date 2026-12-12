# HK end-of-round review

**Recommendation: fix before opening.** I reviewed the single commit `d49aead9` against its parent `4646980a`, covering all seven new files. I used local, read-only inspection. No repository code ran, no files changed, and no network or posting occurred.

References below use **Charter**, **Conditions** and **Check** for the three `v0.5.25-*.md` files, and **R0**, **R1**, **R2** for the consultation answers.

## 1. Errors of fact

**HK-1 | Backlog | Conditions:35**

The rule column attributes “no author code runs” to `CLAUDE.md`. That phrase comes from Charter:13 and the previous charter, not `CLAUDE.md`. The distinction matters when determining which obligations are phase-specific.

**Fix:** cite Charter:13 for the prohibition and `CLAUDE.md:35-41` for the deterministic-verdict principle.

**HK-2 | Backlog | Check:22-30,32-39,48-51**

The claim that 25 conditions are covered by the charter’s text overstates the direct coverage. For example, Charter:140-141 does not state C-10’s malformed-input requirements, and Charter:85 does not specify C-19’s checksum parsing and provenance requirements. These details are incorporated by reference.

**Fix:** distinguish complete textual coverage from partial coverage supplemented by reference, then recount.

The commit range, eight prompt hashes, target pin, preprint size and SHA-256, three close-comment IDs, 54 manifest IDs, five pages and arithmetic yielding 36 conditions all check out.

## 2. Contradictions

**HK-3 | Before opening | Charter:53-65, charter-review/README.md:29-41**

C1-23 has two incompatible deciding rules. `99.6%` is explicitly presented as token-forced, and line 65 says the token-forced predicate decides over a looser author check. Line 63 instead gives the author precedence whenever its comparison differs.

A fraction of `0.9954` would print as `99.5%` but could satisfy a sufficiently loose tolerance around `0.996`. The two instructions would produce opposite outcomes.

**Fix:** remove the C1-23 override, or explicitly designate it an exception and narrow the verdict’s stated meaning accordingly. Update the decision record consistently.

**HK-4 | Before opening | Charter:73, Conditions:53**

C-18 requires every input, including the cached preprint, to be bound by git SHA-1 and SHA-256. The inherited preprint identity is size, MD5 and SHA-256 (`calibration/v0.5.24/pins.json:4-10`, `inputs.py:8-12`). No corresponding pinned git object is specified for it.

**Fix:** distinguish repository objects from the independently pinned PDF and specify their respective checks.

**HK-5 | Before opening | Conditions:43, Charter:140-141**

C-12 requires `pyproject.toml` to equal the approved baseline while requiring a new entry point in it. The inherited `replicate-pack.diff:1-9` demonstrates the necessary change.

**Fix:** require equality except for the separately approved entry-point addition. Preserve dependency and hook equality and include effective GitHub Actions pins.

## 3. Wrong verdict, criterion status or rule breach

**HK-6 | Before opening | Charter:72-79,114-115,135-138, Conditions:32,92**

E4 is counted but lacks its own exact procedure, reason and trigger as an approved rerun. E1-E3 likewise name an interpreter and unspecified “entry point” without fixing the actual invocations.

`CLAUDE.md:122-123` requires “issue approval of its reason and exact procedure before it runs”.

**Fix:** bind all four executions to an exact procedure and trigger in OPEN-V0525, including E4’s comparison against the frozen inventory. Otherwise require separate approval before execution.

**HK-7 | Before opening | Charter:38-46, Conditions:33**

One occurrence per row does not establish multiplicity within a row. R1:353 identifies the existing C1-09/C1-10 defect. The inherited `check_rows.py:37-40,206-213` can satisfy both expected ones using “one with six” twice.

`CLAUDE.md:286` says “No check may PASS without evidence that it examined data.”

**Fix:** require an ordered occurrence mapping for every token within each row, including repeated words. Add a control removing “one with seven” while retaining “one with six”.

**HK-8 | Before opening | Charter:119-131, Conditions:81**

C-33 claims that every failure has a defined status and permitted continuation. Section 9 does not settle criterion 5 after a known non-start, or whether notification may proceed after an incomplete started run. Nor does it explicitly state whether E3 may proceed after a failed E2.

`CLAUDE.md:98-100` requires that “the charter states what is recorded and what may still run when it fails.”

**Fix:** add a compact failure table covering these branches and the corresponding limits-only reporting route.

**HK-9 | Before opening | Charter:128-129,147-149, Conditions:79-80**

Criterion 5 can be marked met from recorded sending alone. `docs/right-of-reply.md:92-94` requires “the send date, the SHA-256 of the sealed core and the reply deadline”. Lines 57-62 additionally require the draft digest and delivery-failure record.

**Fix:** require the complete reply annex and define bounce handling. State explicitly that negative publication requires a **passed** gate, as required at lines 97-98. A completed `REFUTED` gate is insufficient.

## 4. Undeclared weakening of consultation conditions

**HK-10 | Before opening | Conditions:35,61-63**

R0:24,51-53 and R1:565-577 require malformed-observation handling, numerical validity, exact inventory and adversarial coverage tests. The restatement drops explicit checks for duplicate or extra IDs, invalid numeric observations, unlisted versus unchecked inputs, and substituted or additional outputs.

**Consequence:** an internally consistent but incomplete or incorrectly classified package could clear the stated checklist.

**Fix:** restore those acceptance cases and the exact 11-input inventory of R0:44, including `SHA256SUMS`, unless an independently justified manifest correction changes it.

**HK-11 | Before opening | Charter:88-92, Conditions:71**

Final folder size and bytes written do not establish peak disk consumption across temporary files and copies. R2:44-48 explicitly requires a conservative basis covering them and a stop when consumption is materially uncertain.

`CLAUDE.md:182-183` permits external measurement only when “it covers every applicable cap.”

**Fix:** restore the peak-disk accounting scope and uncertainty stop. No hard enforcement machinery is needed.

**HK-12 | Backlog, resolve before freeze | Conditions:78,90**

R0:69 requires retrievability and immutability checks for sealed evidence. R1:315-321 requires a reproducible dossier. C-29 and C-37 retain hashes and dossier verification but omit explicit retrieval evidence and the reproduction command.

`CLAUDE.md:248-249` requires “Reproducible with one command.”

**Fix:** add both checks to the freeze checklist and require actual evidence at close.

The remaining maintainer decisions listed in the request are reflected in the draft. I found no basis to reopen them. The author’s actual comparison semantics remain unverified because the pinned script and PDF are absent from this clone.