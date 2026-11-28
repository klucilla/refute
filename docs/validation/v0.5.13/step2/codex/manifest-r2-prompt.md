# Codex review, round 2 of up to 3: the #227 manifest, after the fixes of round 1

Same rules as round 1: read-only; do not open `src/`, `tests/v0512_oracles.py`, any `cases*.json`
or probe result; do not open `K:\Meu Drive\Pessoal\Segurança`.

Your round 1 was `REFUTED`, with 7 findings. What changed (commits `msg` on main since round 1;
read the files, not my summary):

1. **The map** (`tools/m227_expect.py`, `FIXED`, `LEGACY_EXPECT`): F2 and U1 of C05, C06 and C07
   are now asserted (coverage, FA1/FA2, primary phase, δ_pri, MES_pri). Each record's `state` and
   `reason` cite `tests/test_v0512_223_cases.py::test_case[<case>]` where `cases_build.py`'s
   `fill()` sets that check, or a specific exclusion.
2. **Mixed bin-edge roundings** (`bin_extremes`, `chain_extremes`): every cadence within 1e-9 d of
   a bin edge (multiples of T from the first valid time) is assigned either way independently.
   Edges next to a bin of uncertain retention (n ≥ 2) change N, ΣS and M, so they are enumerated
   as variants (at most 12). Over the other edges, λ_b (max), mean(1/n_k) (min) and Σn_k² (max)
   take exact extremes by dynamic programming along the chain of bins. Every bound is the
   envelope over the variants (see `noise_laws` in each case of the manifest).
   - δ alone takes the whole per-cell tail; MES a third to each of δ, σ_w² and the bin variance.
   - Each assertion carries `tail`. The manifest carries `family_error_bound` (177 α ≈ 1.01e-4).
3. **The comparators** (`make_s_tr`): fewest events and epochs for a lower bound, most for an
   upper bound, in both `wins` and `accepted_set`. The AF1 table is now in the manifest
   (`af1_computations`). C04 still gives 70, 71, 72; no other field needed AF1.
4. **The probe** (`step2/probe_m227.py`): real numbers only (no text or bool coercion); phase in
   [0, 1); cell index in [0, n_cells), no wraparound. C06's `R_star_rsun` is the sixth legacy value
   (atol = rtol = 0).
5. **Completeness** (`tools/m227_complete.py`, `tools/m227_guard.py`): each assertion's case,
   record, key and parameters equal the map's field. The generator runs in a clean `-I -B`
   process with the audit hook, a refusing meta-path finder and the fixture wrapper installed
   before it loads. Every opened file is classed; only the four inputs (and their two bytecode
   caches) are allowed in the project, plus the scratch folder, the Python installation and the
   venv. Output: `step2/complete.json`.
6. **The probe unit** (`units/m227-probe.json`, `tools/m227_probe.py`): `order_proof` names the
   manifest, so the launcher refuses without a passing `order_proof_v2.py` receipt. The decision
   comes from the JUnit XML: each frozen ID exactly once, no other, all passed, zero failures,
   errors, skips or xfails.
7. **AF2.** The schema unit ran once, as AE1 allowed, so I did **not** edit or rerun it: its
   bytes are cited by its run, and a rerun would need the maintainer's approval. Instead,
   `tools/m227_schema_audit.py` (output `step2/schema-audit.json`) is a read-only recount:
   - each published path segment is written in the spec, or is structural, or listed as
     unexplained (17 are; they are field names such as `phase_pri` or `Rp_earth`);
   - the run's stdout is exactly the fixed status and its stderr is empty;
   - the journal entries carry no schema segment.
   The unmet aims of S1, S3 and S4 were reported to the maintainer at block AE's stop. Your
   remaining points on the unit's code (sentinels at import, exclusive publication) are
   recorded for the maintainer, not fixed in a unit that will not run again.

Outputs to check: `step2/manifest.json`, `manifest-README.md`, `complete.json`, `collect.json`
(177 IDs, 0 in the default collection of 5,368), `schema-audit.json`.

## Questions
1. Do the fixes resolve each of your 7 findings? For each: resolved, or what is still wrong.
2. Is the mixed-edge envelope correct and complete (the free-edge enumeration and the chain DP),
   and are C03's and C04's secondary bounds and the C05–C07 primary assertions right?
3. Is AF2's handling acceptable for a closed unit: the published output verified read-only, the
   code findings recorded? If not, what exactly is needed without a rerun?
4. Anything new that blocks the pre-registration.

## Answer
One verdict (`SURVIVED`, `WEAKENED` or `REFUTED`), then numbered findings with file and line,
evidence, the exact fix, and whether each blocks. Short.
