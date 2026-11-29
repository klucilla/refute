# Codex, block BO4, round 2 (the last; the same conversation): check of your round 1's fixes (read only)

Please answer in English, read only: do not edit, run, download or write anything. This is the
last round on amendment 10, revision 2.

Your round 1 (`docs/plans/v0.5.13-amendment-10-rev2/codex-bo4-r1-answer.md`) returned WEAKENED.
`docs/plans/v0.5.13-charter-amendment-10-rev2.md` has been revised. Check each item (yes, no or
cannot tell, with the file and line):

1. **The calibration's 6,000 CPU-s.** Is it now stated as a proposed cap, to be declared as the
   calibration unit's reservation and enforced by the meter, with its fit shown in the
   calibration's own plan? Are S3's decision (300 CPU-s) and S3's `ci_evidence` read
   (5,000,000 bytes) now rows of the projection? Is the arithmetic right?
   - CPU: total 23,412.2, giving 63,319.3; 57,600 short by 5,719.3; 64,800 left 1,480.7.
   - Downloads: total 2,264,000,167, giving 10,061,779,880; 10 GB short by 61,779,880; 11 GB left
     938,220,120.
2. **The panel launch's enforcement.** Is it specified as a pre-launch check in the versioned panel
   tool, before any F1 call, reading `caps-ledger.json`'s `charged` value and refusing unless
   `charged + 4,000 + 9,000 ≤` the ceiling in force? Is the panel-launch arithmetic right (about
   47,332 consumed; at most 44,600 or 51,800 at launch)?
3. **Section 3's detrend sentence.** Does it now give both counts? Is 0.954 stated as the
   probability of at least 20 in each class, conditional on the observed rates?
4. **The carry-over.** Is the review of the committed amendment, with the authorization of its
   purpose, number and cost, now explicit? Is the post-adoption handoff of every phase unit,
   including step 4 and the seal, to `launch_v10.py` explicit?
5. **The options.** Is (b) now without the ×1.0 assumption, requiring its own projection under
   the same rule? Does (c) apply correction 4's stop before the path starts? Is the panel's ×3
   described as a conservative allowance for the changed F1?
6. **Anything new.** Did any fix introduce an error, or a change beyond the instruction?

End with one line: `VERDICT: SURVIVED`, `WEAKENED` or `REFUTED`. List any blocking finding first.
