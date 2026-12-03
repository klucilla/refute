# v0.5.19 rule freeze review (the charter, sections 6.3 and 8): prompt

You are a fresh, read-only reviewer of the Refute repository (github.com/klucilla/refute). Work on a
clean checkout of the pushed commit that holds this prompt (`docs/plans/v0.5.19-freeze-review/`).
The files under review are as at commit `77ab38a78595073297c3cfb8596dda42fa3168c8`, the commit of
the port; no listed file changes after it. Do not create, edit or delete files in the checkout, run
nothing that writes to it, fetch no light curve, target list, index or other data, and read only the
files listed in `MANIFEST.json` (next to this prompt; it gives each file's SHA-256: check them first
and stop if one differs). Hash all bytes of `docs/validation/v0.5.13/manifests/s3-manifest-r.json`
without displaying them; for inspection, emit only lines 1 to 182 of the verified file. These hold
its top-level rule fields (`geometry`, `sizing`, `bands`, `arms`, `red_control_approximation`,
`seeds`, `rule` and the rest); its last field, `stars`, begins at line 183 and holds an earlier
phase's per-star records, not needed here. You have seen neither the deliberations that produced
these texts nor any reserved data; do not read review rounds, Codex answers, consults or run outputs
beyond the listed files. Inspect the listed tests as source. Keep the review static. Answer in
English. Budget: at most 400,000 tokens.

## Context

Issue #224 asks for real-noise gates of F1, the TESS pack's odd-even check, before F1 may run on
real data. The two earlier rounds left #224 unmet. The v0.5.19 charter (`docs/plans/v0.5.19-charter.md`,
approved as committed) is #224's third and last round: one confirmatory measurement of F1 with
correction 5 on fresh stars, under the gate rule of `docs/plans/v0.5.17-gates-spec.md` §5 and the
pool rule `docs/plans/v0.5.17-pool-rule.md` revision 3. Measuring #224 by these gates is a declared
post-result rule change (the charter, §2); this review is the blind rule freeze review that
`ROADMAP.md`, "How phases work", item 6, requires before the first lock that uses a changed rule. The
maintainer approved the first commit in `src/` (the correction 5 port) in #218 as SRC-V0519; that
commit is the `src/` diff from the commit's parent `6070644d0e0c256555ede641c1d8d70f28213a6c`
(`git diff 6070644d 77ab38a78595073297c3cfb8596dda42fa3168c8 -- src/ tests/test_v0519_f1c5_port.py`). Nothing here has read a real
light curve for v0.5.19; no lock, seed or panel exists yet.

## What you review

1. **The frozen texts of the charter's §3:** the gate rule (`v0.5.17-gates-spec.md` §5, with §§1 to
   4 as its derivation), the pool rule revision 3, correction 5's specification
   (`docs/plans/v0.5.18-f1-correction-5.md`) and oracle (`docs/validation/v0.5.18/tools/f1c5.py`),
   and Manifest R's geometry and sizing (`docs/validation/v0.5.13/manifests/s3-manifest-r.json`,
   `docs/validation/v0.5.13/tools/s3_panel.py`). Are they exact, complete and unambiguous for a lock,
   consistent with each other, and is anything left for the lock to fix stated?
2. **The port:** `f1_c5` and `f1_c5_decide` in `src/refute/packs/tess/screen_d5.py` against the
   oracle, and the equivalence tests `tests/test_v0519_f1c5_port.py`. Is the port the oracle (its
   declared departures change no record value)? Do the tests show it? Three refusal paths have no
   natural synthetic input and are untested: a non-finite `h`, the spectral guard, and a
   non-positive `V`; say whether that matters before a lock.
3. **The harness:** `docs/validation/v0.5.19/tools/harness19.py` and its tests
   `tests/test_v0519_harness.py` (the pool walk, slots 0 to 19, the null and R-a red arms at
   D = 2.00, the σ_ref estimator, the gate count and the check). Is it faithful to the gate rule, the
   pool rule, Manifest R and the charter's §§3 to 5? What must the lock's runner still fix?
4. **The Path and the option (choose).** The charter's §4: Path 1 (both classes decide; all six
   gates) or Path 2 (only the quiet class decides; the active class reported descriptively; F1
   abstains on non-quiet stars in later use). For Path 1, choose the intermediate-class option, I-a
   (abstention) or I-b (use under an explicit untested bracketing assumption); under Path 2 F1
   abstains on intermediate stars. Give the reasons.
5. **The three points of §4, weighed without changing any number:** c_N = 17 of 2,000 against the
   original wording "Wilson upper bound below 1 %" (which would give 11); c_R = 61 as weak evidence
   of sensitivity; Path 2's coverage risk for Part B (the v0.5.13 DEV-T screening: 51 quiet, 41
   intermediate and 18 active stars of 110). If a number is unacceptable, say `NOT_APPROVABLE`; the
   charter adopts no replacement number.
6. **σ_ref (decide).** The gate rule says: "R-a injection adding 2.00 × σ_ref (D = 2.00) to the
   designated deeper parity, on top of the slot's common depth b = s × σ_ref in Manifest R's bands;
   σ_ref is Manifest R's sizing reference, computed with no F1 output". Manifest R's code
   (`s3_panel.reference_terms`, `slot_depths`) has two candidate quantities:
   - **the contrast scale:** sqrt(1/W_odd + 1/W_even + σ_r² (1/N_eff,odd + 1/N_eff,even)), the
     reference standard deviation of the odd-even contrast, the scale multiplied by 5 in Manifest
     R's red control;
   - **`se_common`:** sqrt(1/(W_odd + W_even) + σ_r²/N_eff), the standard error of the common depth,
     by which Manifest R sized its common depth (mean depth = target × SE).

   Before opening the harness or its tests, trace the definition through the v0.5.17 D1 record §1
   (`docs/validation/v0.5.17/d1/d1-record.md`), the v0.5.16 D1 record §§1–2
   (`docs/validation/v0.5.16/d1/d1-record.md`) and charter §3 (`docs/plans/v0.5.16-charter.md`), and
   the listed `docs/validation/v0.5.17/tools/sim17.py` and `docs/validation/v0.5.16/tools/d2_sim.py`.
   Explain what the derivation establishes about σ_ref, a = σ_real/σ_ref and D/a, and which
   Manifest R quantity that evidence supports. Base the choice solely on those sources and the
   Manifest R definitions. Leave predicted gate outcomes out of the choice. Your supported choice
   binds the lock. If the evidence cannot establish either mapping, return `NOT_APPROVABLE` and
   identify the missing definition. Then assess the harness and its tests against that finding.

## The inputs (all in MANIFEST.json)

The charter and the project rules (`CLAUDE.md`, `ROADMAP.md` "Current phase" and "How phases
work"); the §3 texts; correction 5's specification and oracle; Manifest R's manifest and code, with
`s3_screen.py` (the activity statistic A and its classes) and `m227_sc3_probe_v2.py` (imported by
`s3_panel.py`); the port and its tests, with the modules they depend on (`detrend.py`, `params.py`,
`types.py`, `synthetic.py` in `src/refute/packs/tess/`); the harness and its tests; the σ_ref
sources named in question 6.

## Your answer

Begin with one verdict on the whole package: `APPROVABLE`, `APPROVABLE_WITH_CHANGES` or
`NOT_APPROVABLE`. Then give the Path and, for Path 1, the intermediate-class option, with reasons;
the σ_ref determination or unresolved definition, with source lines; and your weighing of each of
§4's three points. Report your conclusions on the frozen texts, the port and its equivalence tests,
and the harness, including the three untested refusal paths, §5's terminal outcomes and §11's
limits. Keep the rule's numbers fixed and limit rule choices to the Path, the applicable option and
σ_ref. If a number is unacceptable, return `NOT_APPROVABLE`. For each requested change, give the
file and lines and the exact old and replacement text. Mark blocking findings, then list the files
read and the SHA-256 values checked.
