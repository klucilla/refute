# Codex, block BN2, round 1 (a new conversation): amendment 10, proposed (read only)

Please answer in English. You are a read-only reviewer: do not edit, run, download or write
anything.

The file is `docs/plans/v0.5.13-charter-amendment-10-fresh-stars.md`, not yet committed. It
follows the format of amendments 7 to 9: `docs/plans/v0.5.13-charter-amendment-9-cpu-download.md`
and its adoption record `docs/plans/v0.5.13-amendment-9/adoption.md`, and
`docs/plans/v0.5.13-charter-amendment-6-rev3.md`.

## The maintainer's instruction (block BN, item BN2, #218 comment 7263790474, translated)

- The DEV-T screening cap rises from 120 to all the eligible positions of pools-r3 (287). The new
  walk starts at position 121, in the same frozen order. Positions 1 to 120 are excluded from
  confirmation (exposed).
- The panel's 40 stars are for exploration only (to calibrate correction 4), never for
  confirmation.
- The download ceiling rises from 9 to 10 GB, if the projection of the correction 4 path asks for
  it. The projection is made by amendment 9's reading.
- The known results: the panel (69b98b33…, `panel_passes` false, 51 and 79 of 1,000), and the
  viability (10 within the cap, 167 beyond).
- Nothing else changes: rules, thresholds, cells, stops and deadlines.

## The records to check against

- `docs/validation/v0.5.13/step3/s3-result-r.json`;
- `docs/validation/v0.5.13/manifests/s3-screening-log-2.json`;
- `docs/validation/v0.5.13/manifests/s3-screening-manifest-3.json`;
- `docs/validation/v0.5.13/step3/pools-r3.json`;
- `docs/validation/v0.5.13/caps-ledger.json`;
- `docs/validation/v0.5.13/log.jsonl`;
- `ROADMAP.md` (v0.5.13's section, the adopted amendments);
- the charter `docs/plans/v0.5.13-charter.md`;
- the approved step 3 plan `docs/validation/v0.5.13/step3/plan-proposed.md`.

## Questions (yes, no or cannot tell, with the file and line)

1. **The instruction.** Does the amendment do exactly what the instruction says, and nothing more?
   In particular, does any other rule, threshold, cell, seed, stop, reserve or deadline change, or
   does any wording add an exemption?
2. **The walk.** Is the walk rule from position 121 well defined and consistent with amendment 6
   revision 3? That covers the frozen order, the position rule, DEV-H walked first (none free),
   "DEV-T only for a class shortfall", and the exclusion of positions 1 to 120, including the 10
   listed but not screened.
3. **The panel's 40 stars.** Is the exploration-only rule clear and checkable? Does it conflict
   with Process diet 2, item 4?
4. **The download projection.** Is it made by amendment 9's reading,
   `consumed + 1.1 × (remaining projection + reserves) ≤ ceiling`? Is the arithmetic right? Are
   its items and bounds defensible, and does it show that 9 GB does not fit and 10 GB does? Is the
   CPU projection's arithmetic right, and is its caveat (one synthetic run would not fit) stated
   honestly?
5. **The known results.** Are the numbers in section 3 right against the records? That covers the
   panel's counts and SHA-256, the screening's counts, the DEV-T class counts (51, 18, 41 of 110),
   the 10 and the 167, and the consumption values cited.
6. **The meter.** Is the plan for `launch_v10.py` (written at adoption, used only after it) the
   same pattern as amendment 9's `launch_v9.py`?
7. **The format and the vocabulary.** Does it follow amendments 7 to 9? Does it avoid
   "validated", "confirmed" and "discovery" as claims?

End with one line: `VERDICT: SURVIVED`, `WEAKENED` or `REFUTED`. List any blocking finding first.
