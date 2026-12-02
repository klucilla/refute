# v0.5.17 errata log

Append-only (Process diet 2, item 5): each entry is dated and gives the source commit, the
correction and its impact. Working exploratory reports are corrected in place with an entry here;
approved, published, locked or hashed records get a separate dated correction file instead.

## 2026-12-02: the D1 record, revision 2

- **Source commit:** `7a503017083c4a919aab1bdeeae08c27efe5786c` (revision 1, not approved,
  published, locked or hashed; no binding run).
- **Correction:** `docs/validation/v0.5.17/d1/d1-record.md` rewritten in place as revision 2 with
  the tools, applying Codex round 1's seven blocking items ([codex-r1/](d1/codex-r1/README.md)).
  The S1 attainment rule becomes the declared floor reading, chosen with the toy-1 self-test's
  ratios known; it goes to Codex round 2 before any binding run.
- **Impact:** none on any recorded value: only `selftest-toy-1` (self-test streams, no record)
  and `seeds-1` ran. The toy-1 label is retired; its offset seeds are listed as used.

## 2026-12-02: the D1 record, revision 3

- **Source commit:** `9a59af30ea29cea20468c48c631cff8b551942ae` (revision 2, not approved,
  published, locked or hashed; no binding run).
- **Correction:** the record rewritten in place as revision 3 with the tools, after Codex round 2
  (`FIX_REQUIRED`, `TARGET_CHANGE` on the floor reading; [codex-r2/](d1/codex-r2/README.md)). The
  floor reading is withdrawn; S1 becomes a two-point mixture of the common factor with the
  per-state target, chosen with toy-1's ratios known; validated enclosures, a gating toy-2 and a
  bound launcher.
- **Impact:** none on any recorded value; no run since `seeds-1`. `seeds-2` and `selftest-toy-2`
  are still unused.

## 2026-12-02: the D1 record, revision 4

- **Source commit:** `d409a230713402409a22fe35c72490aaafc677d1` (revision 3, not approved,
  published, locked or hashed; no binding run).
- **Correction:** after Codex round 3 (`FIX_REQUIRED`, `READING` on the S1 law;
  [codex-r3/](d1/codex-r3/README.md)), the enclosures' floating-point error budget is made explicit
  in the record (§2) and in `sim17.py` (widenings of h, the sums, the lookup, the means and the
  ratios); two wording points.
- **Impact:** none on any recorded value; no run since `seeds-1`.

## 2026-12-02: the D1 record, revision 5

- **Source commit:** `a0f9996e7e2b1a66a82e1d7e73fc0d06eb33f7ae` (revision 4, not approved,
  published, locked or hashed; no binding run).
- **Correction:** after Codex round 4 (`FIX_REQUIRED`, two items; [codex-r4/](d1/codex-r4/README.md)),
  the integrand's error budget is split at 1 − sin u = 1/128 with subnormal values bounded, the
  last knot covers fl(π/2) to π/2, ρ is normalized by the enclosure of q(1), and stored
  correlations are enclosed before the transform.
- **Impact:** none on any recorded value; no run since `seeds-1`.

## 2026-12-02: the D1 record, revision 6

- **Source commit:** `3e9717d32ab89bd38d911b22104588bfa513aaab` (revision 5, not approved,
  published, locked or hashed; no binding run).
- **Correction:** after Codex round 5 (`FIX_REQUIRED`, one item; [codex-r5/](d1/codex-r5/README.md)),
  sin and exp in S1's enclosures are bracketed by alternating Taylor sums in IEEE arithmetic
  instead of relying on the platform's accuracy.
- **Impact:** none on any recorded value; no run since `seeds-1`.

## 2026-12-02: the gate specification, after the round's final Codex review

- **Source commit:** `224bce9d1dfa8456f2ea8178827b3a8173227360` (`docs/plans/v0.5.17-gates-spec.md`,
  a working record, not approved, published, locked or hashed).
- **Correction:** after the final Codex review ([codex-final/](codex-final/README.md)), the
  verification table is regenerated from `verify.json` at four decimals (several hand-rounded
  entries were off by one in the last digit, among them the three Codex named); the d2f sentence,
  the proposed correction's precision (slot IDs, R-a's injection, lost rows, zero coverage,
  coverage per gated arm) and the full adoption conditions are restated.
- **Impact:** no result, threshold, decision, disposition or selection changes; the freeze-review
  package is rebuilt on the corrected commit.

## 2026-12-02: the two rules after the rule freeze review; `sim17.py`'s docstring

- **Source commit:** `fd470affae7af429d30afbcaa186e191df3f93a3` (the reviewed texts; working
  records, not adopted, published, locked or hashed).
- **Correction:** the freeze review's four blocking items, its seed sentence and its limits
  additions applied literally to `docs/plans/v0.5.17-gates-spec.md` (§5 and the limits paragraph)
  and `docs/plans/v0.5.17-pool-rule.md` (§§2 and 5); proved by
  `docs/plans/v0.5.17-freeze-review/apply-check.json`. `sim17.py`'s docstring and two comments now
  cite the D1 record's revision 6 (they cited revision 3).
- **Impact:** no result, threshold or decision changes. The runs executed `sim17.py` as it was at
  `cf5b578f`; each `before` line of the run log and each result's `provenance` record that file's
  SHA-256, which the comment-only fix no longer matches. No run follows.

## 2026-12-02: the entry above, made exact; the report after the round's Codex review

- **Source commit:** `633c8295c9edf9189ba62aec4ee63614d5894764`.
- **Correction:** the entry above is made exact (this log is append-only, so it is corrected
  here): in `sim17.py`, two docstrings and one comment updated their D1 revision references. Seqs
  1 and 2 record the `sim17.py` hash at `7a503017`; seqs 3 to 8 and the three result files record
  it at `cf5b578f`. The report draft and the freeze-review record are corrected in place after the
  round's Codex review ([codex-cu/](codex-cu/README.md)): limits, adoption, the next phase, the
  proof's scope, a note on the review's S1 interval.
- **Impact:** no result, threshold, decision or rule text changes.

## 2026-12-02: the pool rule's revision 3 and the specification's robustness sentence (CLOSE-V0517)

- **Source commit:** `ba524b60dd1ac86b6ce1c993b48dd255a5bd40ea` (the dossier the gate reviewed; both
  rules are working texts, not adopted, published or locked; the freeze review's manifest and
  `apply-check.json` hash their `fd470aff` and `5bcbe1f0` blobs, which git keeps and which are not
  edited).
- **Correction:** under CLOSE-V0517 item 4 (#218, comment 7345770289),
  `docs/plans/v0.5.17-pool-rule.md` becomes revision 3: §5's "Fix the literal seed" becomes "Fix the
  seed derivation", and its seed sentence becomes the text of the round's Codex review (the
  lowercase SHA-256 hex digest of the UTF-8 lowercase lock commit ID, recorded after the lock commit
  is fixed and before any TIC is ranked), fixing the gate's finding A1 (tracked in #59, comment
  7345845413); the header states revisions 2 and 3 (finding B1). In
  `docs/plans/v0.5.17-gates-spec.md`, the limits sentence "is not robust to a redraw of the
  derivation" becomes "is potentially sensitive to a redraw of the derivation; not measured", as in
  the report (finding B3); its header names the correction. Both changes alter text the rule freeze
  review wrote or reviewed; no review has approved them; both texts go, as they then stand, to the
  confirmatory phase's rule freeze review before its lock. Neither rule is adopted.
- **Impact:** no result, threshold, decision or selection changes. The literal application proved by
  `apply-check.json` holds for `5bcbe1f0` and `ba524b60`, not for revision 3.
