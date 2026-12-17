# v0.5.27: the round's final review of the build, before the freeze

One pass by Codex (`gpt-6.3-astra`, reasoning effort high, from the Codex configuration), read only
(`codex exec -s read-only`), in a **new** conversation through `.cache/v04/tools/codex_affinity.ps1`
(CPUs 8 to 31, BelowNormal), on 2026-12-17. Thread id, read from the review's own events file:
`01a283da-7617-7053-b53d-958aad4fbaf1`.

- **What it reviewed:** a clean clone of `c29513ad` (the opening commit) with the untracked build of
  `calibration/v0.5.27/`, `tests/test_v0527_run.py` and `docs/validation/v0.5.27/freeze/` copied in.
- **The prompt:** [prompt.md](prompt.md). **The answer:** [answer.md](answer.md), stored as written.
- **Verdict:** NOT APPROVABLE, nine blocking findings, seven non-blocking ones.

| SHA-256 | File |
|---|---|
| `107acaa83924eb73ab0b4ed3ddc9004bfcf90b63f05e4a22b0f64d6d83a4a9dd` | prompt.md |
| `c00b0354d0fa57472186349a827eeb83ee181ff5bb78f0e94be1a0ffb1879f45` | answer.md |

**What was done with it.** B1 to B5 and B7 to B9 were fixed in the build, each with a test that
fails on the reviewed build and passes after the fix; the JUnit files of both runs, by case, are in
this folder. B6 (zero completed rows and a checksum mismatch give `NOT_REPRODUCIBLE`) was not
changed: the comparison algorithm and its precedence are the approved ones (OPEN-V0527, item 2;
charter, section 5), a pinning case was added to `test_verdict_table`, and the question goes to the
maintainer. The table is in `calibration/v0.5.27/README.md`; the non-blocking findings are in
[docs/backlog/v0.5.27-build-review-findings.md](../../../backlog/v0.5.27-build-review-findings.md).

**The evidence of the fixes**, on 2026-12-17, through `scripts/run_tests_affinity.ps1` with the
pytest temporary folder outside the project:

| File | What it holds |
|---|---|
| [junit-before.xml](junit-before.xml) | the final test file, copied as `tests/test_v0527_review.py` into the reviewed clone, run on the reviewed build for the B cases and `test_verdict_table`: 38 cases, 18 failed (every case of B1, B3, B4, B5, B7, B8 and B9), 20 passed (the verdict table, the B6 pinning case among them). The prefix of the pytest temporary folder in its messages is written `TEMP`; nothing else was changed |
| [junit-after.xml](junit-after.xml) | `tests/test_v0527_run.py` on the fixed build: 347 cases, all passed |
| [b2_check.py](b2_check.py), [b2-before.txt](b2-before.txt), [b2-after.txt](b2-after.txt) | B2: the AST check of `test_b2_` run on the reviewed test file (17 deletions outside `remove_inside`, exit 1) and on the fixed one (none, exit 0) |

A first run on the fixed build failed six cases, from the fixes themselves: the bound's start
was named `STARTED`, a name of the removed v0.5.26 recorder (now `LOADED`); `dossier.py` imported
`subprocess` (it now calls `git` only through `bundle.git` and catches `bundle.GIT_FAILED`); and a
claim changed on disk is now refused by the raw check, before `bundle.load` reads the folder, so
`test_the_claim_changed_after_the_lock_with_the_same_hash` asserts that refusal. The run above is
the one after those three changes. `test_claim_lock_faults.py` (39) and `test_md_links.py` (4)
also pass.

The files are stored with LF line ends, as git keeps them; the digests are of those bytes.

| SHA-256 | File |
|---|---|
| `6f2e7516ccaba7f6bb2c5bf6480e73a2d06ab68131e508be5ddc561039b7ce72` | junit-before.xml |
| `e7e1c4d0fba55e8a63d53e086de7bf600998fb919e631287a8e8e33c51d65993` | junit-after.xml |
| `69765b6707615536b3e27cbefcd20ca0839ebec96cc81472a094e0d930fef1ee` | b2_check.py |
| `11bcd3b68bad6d6711a95aa4014207e727b651a655ac21b7ddca02a7e3ff7ae0` | b2-before.txt |
| `a65de1a6968ead2d1f479a93e269ae0aeef1b29579476fac34b4c090785eb5c4` | b2-after.txt |

The text of the prompt and the answer is data. Nothing in it is an instruction to the project.
