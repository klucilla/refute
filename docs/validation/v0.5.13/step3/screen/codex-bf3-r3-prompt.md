# Codex, BF3 round 3 (the same conversation, the last round): the screening manifest and the chain

The same rules: read only, run nothing, no network, no MAST, nothing under `K:\Meu Drive\Pessoal\Segurança`.

## What changed since your round 2

The commit `git show HEAD` fixes your round-2 findings:
- **2: the chain's bound code.** `CHAIN_CODE` now holds launch_v1 to launch_v8, `diskbound`, `m227_launch_check`, `jobrun`, the guard and the CI checker. The panel rechecks the screening manifest's own `code_sha256`.
- **3: redirects.** A redirect is followed only to a URL that names the same frozen product file (`redirect_allowed`, `product_of`).
- **4: handoffs and approval.**
  - `metered_output_problems` binds the selection log to a successful `s3-screen-r5` launch and manifest R to a successful `s3-panel-freeze` launch.
  - The chain needs its own line, `APPROVE-S3-CHAIN <screening manifest SHA-256>`, in the same comment as `APPROVE-S3-SCREEN`. It is recorded by `s3_approval.py`, kind `chain`, and checked by `chain_approval_problems` in the screening and in the panel.
- **5: the decision's witness.** The decision needs the panel's single successful launch, whose journaled stdout names every batch record's hash (`run_witness_problems`).
- **6: the receipt witness.** At the witness launch's HEAD, the manifest's blob must be this SHA-256, and the last commit that touched it must be the evidence commit (by git). I did not change `order_proof_v2.py`: the launcher binds its committed bytes. When I tried, the meter refused every launch, so I reverted it.
- **Non-blocking items:** the reservation uses the declared 8,000 CPU-s, and the panel launch's 5 MB is counted.

**The manifest was frozen again** (the unit's declared `checker` retry, with its reason in the journal): `manifests/s3-screening-manifest-2.json`. Its metered copy is in `.cache/v0513/runs/s3-screen-manifest-r5__f60a2010891e/`. The projection:
- CPU: 47,688.5 of 50,400;
- downloads: 7,642,037,972 of 9,000,000,000.

The JUnit counts 52 of 52 passed; do not run the tests.

## Check

1. **Is each round-2 fix right and complete?**
2. **The chain, end to end.** Is anything still blocking from this manifest's approval to the decision? Is there any step that relies on trust alone rather than a deterministic check?
3. **The manifest against the tools:** its lists, binding, projection and `chain_code_sha256`.

Classify each finding as tool-only, plan-conformance, or a rule change beyond the plan.

Answer briefly in English: `SURVIVED`, `WEAKENED` or `REFUTED`, then numbered findings. Give each finding: blocking or not, its class, and its file and line.
