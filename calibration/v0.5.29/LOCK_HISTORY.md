# Lock history

Append-only record of every `refute lock` performed on the claims in this
directory, including forced re-locks. Entries are written by `refute lock`.
Never edit or delete an entry: `refute verify` checks that a claim's lock is the
latest entry recorded here, and the git history of this file is the evidence of
when each lock happened.

## 2026-12-19T23:24:38Z | claim.yaml

- action: lock
- claim_id: v0.5.29-tyc7188-c1
- claim_sha256: ed11b5cec0403c89f6a0d708507bb43bf82a95ce719efad2c56c3cc77655416c
- previous_claim_sha256: none
- attachments: README.md=506f9c62cc87f461d8b7a91e6dd038509314c9d3d5f4b365a526b9a2853b24b7, c1_manifest.csv=9d7ec59c77eeb3852e3447938ce781e0cd876fb45ff850eb3bc24f963a294225, check_bundle.py=6effc282dc4d2bca0fe8496579a9022b017354c8ea9b8c260f24210405a81e2f, claim.yaml=90053885af6e3a4c2584b447554b4bf14632161533906a1440d0310da3b4170b, compare/bundle.py=dc56fa55ccebb748a1ca7da93c1a19c7737c7ecf017e0ad274dd26c5f6ab5d56, compare/c1.py=d8188ecd0fc5cb47c5180a4a6827fa846fe5fe8c155ca2845d6f6165aeaa3b68, compare/package.py=f94a177b91e78a6892e52463b066ab823934a2943a2007eac22831a29d2137bb, compare/run_c1.py=562ccea285f1e5977338e915c277a85518d02da5f858ebd71c13bec506c070ab, compare/verdict.py=f065e9eec9cb1329ad0d576ac106401079dc3112d3118c95ec72eaafd45075cc, dossier.py=6d6a6ad8aa0903607d278a8a711a4b62eddadf26d3b750c3a3e5179b1ffb4a6a, evidence.json=1b0797d3b78e7cf254ddd81d290921384f50df8911265dbe42306ac6828ccee2, expected_inputs.json=89dcd9b9cc63ba63058c84f249931ee54d1c644fa91d2a693cccbbf66c79f5b3, gen_claim.py=bab6d5997c6081263b6ae0d64954b012a11751c2fb01a5850e93741d6857464d, inputs.py=07c66e7c7f368c686498c4460377b8e71d148459ad0976fc5fc40fb93a74bfc3, logger.py=19a2cbd1265f93c2f92c8d7f1e3e7da475724dadeab2f33fc129fbbc78d205f2, pins.json=cc2e89d34d7436f89f15d39f59b78cbd17f0bce511c27fb55f1da5e8be9f4d50
- code_sha256: b6ecfb35ff3cc147e2aad39cdc6582028a66e96c7c6dd084b4c58595e0c06438
- git_commit: ad9e3e7fd5f84c9215f81b457a437f6c11df6de4
- git_dirty: false
- refute_version: 0.5.20
- reason: initial lock
