**WEAKENED**

1. **Does not block. Finding 4 is resolved.** The 30-minute worker window caps both freeze and run at 10 workers whenever it intersects business hours. No fix needed. [s3_synth.py](/C:/Projetos/refute/docs/validation/v0.5.13/tools/s3_synth.py:303)

2. **Does not block. Finding 5 is resolved, and the manifest checks out.** The unit fixes `--expect` in `argv`. The journal records exit 0 and the SHA-256 of the working manifest. All ten cells match the pinned first freeze, including depths, seed ranges, and all 36,000 ordered hashes. All nine `code_sha256` entries match `HEAD`. [Freeze unit](/C:/Projetos/refute/docs/validation/v0.5.13/units/s3-synth-freeze-r2.json:5) · [Re-freeze journal](/C:/Projetos/refute/docs/validation/v0.5.13/log.jsonl:3376) · [Manifest S](/C:/Projetos/refute/docs/validation/v0.5.13/manifests/s3-manifest-s.json:9)

3. **Blocks the isolated push on the recorded remote state.** Local `origin/main` and the last journaled push are at `e1c45c99`, three commits behind `HEAD`. If the remote still has that tip, adding the manifest and pushing would send four commits, so CI would reject `record-only` classification. Verify the remote tip, publish the three prerequisite commits separately if needed, then push the single manifest-only commit with `CI: order-proof`. No manifest changes are needed. [Last push journal](/C:/Projetos/refute/docs/validation/v0.5.13/log.jsonl:3326) · [CI classifier](/C:/Projetos/refute/scripts/ci_plan.py:157)

