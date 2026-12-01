# Record: the guard in the two tools in use (blocks CK and CL2, #218), stopped

- **How:** `.cache/v04/tools/codex_affinity.ps1` with `-Workdir` on a clean detached checkout of
  `a18cbf802170695c16f3d95a595396a13732614c` with the patch applied, uncommitted; sandbox read-only,
  CPU affinity 8 to 31; thread `01a2322b-b4b8-7101-be99-1abead7bb9fc` (round 2 resumed it).
  Outside the v0.5.15 round budget (OPEN-V0515, item 3; block CL2).
- **Round 1** (block CK): `round-1-prompt.md` (SHA-256
  `3de90c51f19372a6c6947684d5ba85fdc3afbffe885869a09750f8ff0251c571`), `round-1-answer.md`
  (`d39d83c42eef944940b608cebeec344d8fdefb8fe6aeb042ae3f780a3c705ac0`): `FIX_REQUIRED`. Reviewed
  patch: `guard.patch` (`3909223cef67b470f2276585b65b5e061bff26facfdf5b91563a79c5901a3622`).
- **Round 2** (block CL2, D3): `round-2-prompt.md`
  (`bae28db9e43a13a4e5f467faad1578e03222dc1e4a9060c3e9080f610dd4f9dc`), `round-2-answer.md`
  (`90d054b62e90ec948d7dd3f3a54aa01f588f4f7dbf793bf7e1c3aa0723bdbf13`): `FAIL_OPEN`. Reviewed:
  `guard-d1.patch` (the increment,
  `ca5840542304777a7adaf43c1308b7a51a4f5c5fd33759aa0a659c0f9e56c77b`) and `guard-full.patch` (the
  whole change against `main`, `98705f3961157a139243368f190081064231dbe4dbab06387624e1594727d946`).
- The round-2 prompt calls D2 "finding 2"; round 1's finding 2 was the prefix matched ignoring
  case, which round 2 answered under its item 1.
- Prompts and answers are stored unchanged; the answers' file links point to the review's local
  checkout. None of the patches is applied on `main`.
