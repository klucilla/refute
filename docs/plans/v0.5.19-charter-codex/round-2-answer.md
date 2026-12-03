## Round 2 review

`wc -l` returned **150**. The working tree was clean at `9e76cfd03d9f9cd52e107533d69df546c9072d4a`, with `HEAD` attached to `main`. I reviewed that commit without changing the checkout.

- **Fix 1, history.** The section reference, missing records and chronology were added. Line 42 preserves the outcome of D2 but drops the decision’s name. Lines 29–44, 145–148.
- **Fix 2, class scope.** The shortened Path 2 wording is acceptable. It specifies the quiet-only decision, descriptive reporting for partial active coverage and intermediate abstention. Name the source sections explicitly. Line 115 separately reintroduces ambiguity by saying *any* short quota is inconclusive. Lines 60–74, 114–115.
- **Fix 3, outcomes.** The wording follows round 1, but my proposed text left an overlap. No eligible sector means the measurement never starts and the check is inconclusive. Those are two different fields. §10 also needs to cover terminal `not run` outcomes explicitly. Lines 79–85, 139–142.
- **Fix 4, order.** SHA adoption, full CI before lock, post-lock seed and the first `src/` stop are present. Step 5 still conflates the release and walk cutoffs and permits the panel and claim in one commit. `CLAUDE.md:254–256` requires committing the selection before writing the claim. Lines 88–105.
- **Fix 5, stops.** The standing stops and hard caps are present, but the revision removes the **80% CPU stop**, the only numerical rule removed. The opening comment also presupposes an extension that §9 makes conditional. The SHA approval barrier remains explicit. Lines 3–7, 88–90, 108–115, 129–142.

VERDICT: FIX_REQUIRED

1. **Line 42.** Replace with “24; the D1 artifact recount; D2 (§4 not run); the `REFUTED` gate; report correction; round 2 of”.

2. **Line 66.** Replace with “limit. It rereads only the gates spec §5 all-six sentence and the pool rule §5 two quota sentences.” In line 115, change “A quota short” to “A deciding quota short”.

3. **Lines 79–85.** Replace with these six lines.

   ```markdown
   - **Terminal non-success after charter approval** spends round 3 of 3. Pending stops await the
     maintainer. Record measurement as `not run` if it never starts. Record the check as
     `INCONCLUSIVE` for no eligible sector, an unresolved frame, a short deciding quota, zero
     coverage in a deciding arm or an interrupted measurement. Otherwise a deciding gate miss
     fails the check. Record available gate results. #224 stays unmet and F1 stays off real data.
     No fourth round or second attempt runs. The maintainer decides under the amended advance rule.
   ```

4. **Lines 97 and 102–103.** In line 97, replace “claim” with “question”. Replace lines 102–103 with these three lines. The line saved in fix 3 offsets this addition.

   ```markdown
   5. **Registered wait and walk:** at the release cutoff, commit eligibility and capture the index.
      Then commit the frame, order and walk separately under the locked cutoffs. Commit the frozen
      panel before writing and separately committing its claim. Stop before measurement.
   ```

5. **Lines 89, 110 and 139–140.** In line 89, replace “record §9’s extension” with “record any extension under §9”. Append “Above 80 %, stop for a one-line raise.” to line 110. Replace lines 139–140 with these two lines.

   ```markdown
   1. **Confirmatory measurement:** §5's success under the adopted Path. If either criterion fails
      or is `not run`, only the report, gate and final comment may follow, subject to §9.
   ```

