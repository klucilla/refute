# Codex, BK1 (round 5 of this conversation): the unit estimate that closes your round-4 finding

The same rules: read only, run nothing, no network, nothing under `K:\Meu Drive\Pessoal\Segurança`.

**The maintainer's decision BK1** (#218, translated): "the download estimate of unit s3-screen-r6 rises to 520,000,000 bytes; only the unit changes, the tool does not. One Codex round checks that this closes the finding (the worst case of a part killed in the middle of a write is covered) and that nothing else changed."

**The commit:** `git show HEAD` holds `units/s3-screen-r6.json`, `inbound_estimate_bytes` 300,000,000 → 520,000,000, and the stored diff `step3/redirect/bk1-s3-screen-r6.diff`.

**Check:**
1. **Does the change close your round-4 finding?** The question is whether the meter's fallback to the declared estimate can still undercharge a part, given the frozen lists. A part reads at most 128 products, each at most 4,000,001 bytes. Check also the meter's reservation and ceiling check of `launch_v9` and below, and the screening projection's `largest_download_reserve` / `download_reservation_fits`.
2. **Did nothing else change?** Check that no other file than the unit and the stored diff changed in that commit, and that the tool is unchanged.

Answer briefly in English: `SURVIVED`, `WEAKENED` or `REFUTED`, then numbered findings. Give each finding:
- blocking or not;
- one of: tool-only, plan-conformance, or a change to a rule, threshold, cell, seed, list or result;
- its file and line.
