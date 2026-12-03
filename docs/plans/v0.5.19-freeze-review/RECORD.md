# Record: the v0.5.19 rule freeze review (2026-12-03)

- **What:** the blind rule freeze review of the charter's §§6.3 and 8 (`docs/plans/v0.5.19-charter.md`)
  on §3's texts, the correction 5 port and its tests, the harness and §4's options, authorized by
  OPEN-V0519 (#218, comment 7379077007), item 3(a), and run by the maintainer's adviser in one
  fresh read-only session.
- **Model:** Fable, `claude-fable-5-2`; about 342,000 tokens (as ADOPT-V0519, #218 comment
  7383217388, item 1, states; cap 400,000). **Thread ID:** unavailable to the agent (the session
  was the adviser's); the maintainer may add it.
- **How it ran:** on a clean checkout of `5a7098afa37b185080531fd5e600ecc5ef800174` (the package
  commit Codex approved, round 2: `docs/validation/v0.5.19/codex-freeze-package/`); the files
  reviewed are as at `77ab38a78595073297c3cfb8596dda42fa3168c8` (the port commit). Static: no test
  run, no import of the repository's modules, no internet; only the 24 files of the manifest, all
  hashed by the adviser before the session and by the reviewer (the answer's section 11).
- **The prompt:** [`prompt.md`](prompt.md), 7,770 bytes, SHA-256
  `3def770e4b9a471633182def9ecf458a2975e78414180c0c9a4c93a5da397cbe`, with
  [`MANIFEST.json`](MANIFEST.json), 3,990 bytes, SHA-256
  `02087033eb83d37cd25c81b249faa8c23fcd9b84974dd132f64e8aa3b526f096`.
- **The answer:** [`answer.md`](answer.md), stored unchanged, 24,634 bytes, SHA-256
  `54c0bf9b337a63586a2778d1acac36c060cb51b811e984b20327b2c432694559`, copied byte for byte from
  `.cache/freeze0519/answer.md` by `docs/validation/v0.5.12/tools/store_file.py` (SHA-256 checked
  against ADOPT-V0519 item 1 before the copy, and on both files after it). A Portuguese translation
  for the maintainer is [`answer.pt-BR.md`](answer.pt-BR.md); the English original prevails.
- **Its verdict:** `APPROVABLE` on the whole package, with no file change requested and no number
  found unacceptable. Binding choices: **Path 2** (only the quiet class decides) and **σ_ref = the
  contrast scale** (for both b = s × σ_ref and the added 2.00 × σ_ref). Conditions L1 to L8 of its
  section 9: L1 to L4 in the lock text (L1 and L2 verbatim), L5 to L8 in the pre-registration text.
- **Adoption:** ADOPT-V0519 (#218, comment 7383217388), item 2, adopts the package as reviewed at
  `77ab38a7` with these choices; item 3 makes L1 to L8 part of the adoption ("I approve no lock
  that lacks L1 to L4"); item 4 authorizes preparing the lock (charter §6.4).
- **What it is:** a language-model review: exploratory, not a verdict of Refute's deterministic
  code. The verdict on #224 comes only from the locked measurement and its deterministic gate count.
- **Noted and left (the answer's section 6):** the comment at `screen_d5.py` lines 399–400 counts the
  self-check prefix among departures that change no record value; it changes the `reason` string on
  three paths. No `src/` edit is made (SRC-V0519 stays as approved); the lock states the prefix (L8).
