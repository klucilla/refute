NOT APPROVABLE

## Blocking findings

1. **Lines 10–17 and 39–42. The verdict overstates what C1 checks.** C1-49 checks whether a value falls within the printed range of 0.04 to 0.39 km/s. A computed 0.30 could pass that row without establishing the printed 0.17. Other rows, such as C1-38, recompute from literals in the author’s script. **Smallest fix:** describe C1 as 54 specified checks using pinned outputs or transcribed script inputs, with exact, rounded or printed-range comparisons as applicable. Limit the consistency verdict to those checks. [C1 manifest](/C:/Projetos/refute/.cache/fa/ha-r1/calibration/v0.5.22/c1_manifest.csv:50)

2. **Lines 43–47 and 117–119. The disclosed exposure still conflicts with the standing verdict rule.** The prior agent saw the outputs and informally knew how most rows would turn out. The same agent could revalidate every row against the PDF without evaluating an expression, and the evidence would still be exposed under Process diet 2, item 4. **Smallest fix:** keep the pin and manifest reuse, and cite the governing authorization that permits a locked artifact-consistency verdict on these already exposed inputs. If none exists, resolve the rule conflict before opening. [CLAUDE.md](/C:/Projetos/refute/.cache/fa/ha-r1/CLAUDE.md:114)

3. **Lines 78–80. Dropping a row can turn reduced coverage into full coverage.** If one row cannot be supported by the printed text, the draft lets the phase drop it, lock 53 rows, and return `REPRODUCED` at 53 of 53 for a question defined around 54 checks. **Smallest fix:** keep all 54 required row IDs in expected coverage. Record any unresolved row and mark revalidation unmet, which already prevents the lock.

4. **Lines 48–50 and 101–111. The cache check does not fully bind the working bytes to the pin.** A cached checkout can have the expected `HEAD` while both an output file and its entry in the working copy of `SHA256SUMS` have changed. The checks as written could accept both and freeze the wrong bytes. **Smallest fix:** require the checksum reference to come from the pinned commit, and make clear that input verification must pass before run approval takes effect. Leave the verification commands to the lock-spec.

5. **Lines 65–72. The caps can miss preparation activity.** A failed pre-lock fetch can consume part of the 0.2 GB budget, while the reused cache and a fresh run copy can coexist outside the measured work folder. The wording also leaves room for an extra agent block after the report. **Smallest fix:** apply CPU, download and peak-disk caps across in-scope scientific activity, including pre-lock fetches, failures and concurrent phase copies. Apply the four-block cap through close, with the independent gate outside it.

6. **Lines 73–75. The e-mail automatically extends the execution deadline.** An e-mail on day six shifts the stated end date by 14 days and could permit execution after day seven. **Smallest fix:** keep the execution deadline at seven calendar days from approval, subject to the ROADMAP’s recorded extension procedure. Let the reply window run independently and record each criterion’s status at expiry. [ROADMAP.md](/C:/Projetos/refute/.cache/fa/ha-r1/ROADMAP.md:51)

7. **Lines 84–92, 106–107 and 137–144. Close needs an explicit path when no result exists or delivery fails.** If the freeze review blocks the lock, criterion 3 can read as assigning `INCONCLUSIVE` to a run that never happened, while close is written to follow a reply period that never starts. If a result exists but the author supplies no address, line 92 leaves room to approve public result text before delivery. **Smallest fix:** record `not run` and no C1 verdict on the no-lock path, then close with limits and a fresh gate without notice or a reply clock. When a result exists, keep the public repository to hashes until the applicable release condition is met.

## Non-blocking findings

- **Line 7. The sources link can drift.** A later edit could change the page a reader opens from the current branch, repeating G1. **Smallest fix:** link to the exact sources revision used for this charter.
- **Lines 52–53 and 148. “No GitHub Actions” can be read as banning required repository CI.** A reader could see the full CI evidence at lines 99 and 103 as a breach, repeating G4. **Smallest fix:** say “no scientific execution on GitHub Actions.”
- **Lines 98–100. Make the separate `src/` approval sequence explicit.** The bullet groups the first commit with CI evidence that can only exist after the commit. **Smallest fix:** say the maintainer approves the reviewed diff before the first `src/` commit, then full CI is checked on that commit.

