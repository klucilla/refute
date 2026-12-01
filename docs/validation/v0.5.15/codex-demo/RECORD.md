# Record: Codex's review of the `refute demo` diff (v0.5.15)

- **How:** `.cache/v04/tools/codex_affinity.ps1` with `-Workdir` on a clean detached checkout of
  `873c76edc6d849f2bddfd0ba805c64961e351a95` with the patch applied, uncommitted; sandbox
  read-only, CPU affinity 8 to 31; thread `01a23247-0264-7353-95ab-42762caa84f4` (round 2 resumed
  it). Two of the phase's 20 rounds. Before the first commit in `src/`, as amendment 1 keeps.
- **Round 1:** `round-1-prompt.md` (SHA-256
  `284b0a9aac4f2b74004fc264a22103995e8b2e33afab6df2f809e8ace42975ff`), `round-1-answer.md`
  (`b1b30bb39f004908b5b19c50cc095774a156faf259cf97a4c981dab53694d671`), on `round-1.patch`
  (`afede49aed29bf2051bbb42c4bbe7b7b0d83a8a9d74547fb8c3eb078b55ef4ab`): `FIX_REQUIRED`, five
  blocking items: the search and refitted candidates; zero coverage shown `INCONCLUSIVE` whatever
  was recorded, with independent checks; the noise control's label and the plan on stdout; writes
  outside `--out` and the run log's evidence; seed and expectation metadata.
- **Round 2** (the one fix round of amendment 1): `round-2-prompt.md`
  (`694190e482fd4068b527b135f751b3e05a0d31f0c800fdc875982782e20d30ef`), `round-2-answer.md`
  (`f6a375e1c5e521c214de29c1c7d59daeacb41c731aefa7c86896cc4510c200c8`), on
  `round-2-increment.patch` (`b0d90359e4c56bcadf24c37b163fba982894f8eebfc6c2e4c3c553a771e419bc`):
  `FIX_REQUIRED`; items 1 to 3 fixed, 4 and 5 partly.
- **Amendment 2** ([AMEND-V0515-2](https://github.com/klucilla/refute/issues/218#issuecomment-7317080184),
  item 2) decided them:
  - **Item 4, fixed** (block CM, step 3): in this process too, matplotlib's folder functions point
    to `<out>/.matplotlib` for the run (they are memoized, so the variable alone is not enough
    there), and restored; `run.py` records the outputs a run had already written when it fails or
    is interrupted. Not reviewed by Codex again before the commit; the round's review covers it.
  - **Item 5, a limit:** a forbidden word inside a `--out` path the user chooses is printed back as
    given (the report path line). The demo's own text never contains one; the word test checks
    the demo's outputs at the default folder.
- Prompts and answers are stored unchanged; the answers' file links point to the review's local
  checkout.
