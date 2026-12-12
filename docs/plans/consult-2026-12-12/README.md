# Consultation of 2026-12-12: where the C1 attempts got stuck, and what to do next

A consultation asked by the maintainer (#218): one new read-only Codex conversation on a clean clone of
`klucilla/refute` at `966d03d3a7233a5fce2096c0806bad2ad18e6bbd`, with one clarification round in the
same thread. Codex modified no file, ran no repository code and used no network. The answers are
exploratory advice; neither is a verdict, a charter or an approval. They are stored here byte for byte
as delivered (`codex exec -o`).

## Conversation

- **Thread:** `01a2685f-5fbd-7a91-a8d2-43498aa5bfec` (two turns).
- **Effective model and effort**, read from the conversation's own session record (the `turn_context`
  events of its rollout file), for both turns: model `gpt-6.3-astra`, effort `high`; sandbox
  `read-only`, approval policy `never`; Codex CLI `0.177.1` (from the `session_meta` event).
- **How it ran:** `.cache/v04/tools/codex_affinity.ps1` with `-Workdir` on the clean clone, processors
  8 to 31, BelowNormal priority.
- **Tokens** reported by each turn's `turn.completed` event:
  - round 1: 3,080,582 input (2,900,608 cached), 14,336 output (725 reasoning);
  - round 2: 3,284,738 input (3,104,128 cached), 15,446 output (926 reasoning). These exceed round 1's
    by 204,156 input and 1,110 output, so they appear to be totals for the thread, round 1 included.
- **A failed earlier attempt.** A first conversation (thread `01a26857-86d5-70e0-8464-5d2fdc18e5c7`),
  with the same prompt as round 1, failed at once with Codex CLI `0.167.0-alpha.3.2`: "The
  'gpt-6.3-astra' model is not supported when using Codex with a ChatGPT account." It produced no
  answer and is not counted as a round. OpenAI's help page says GPT-6.3 Astra needs Codex CLI 0.177.1
  or later when signed in with ChatGPT
  (https://help.openai.com/en/articles/20001354-choosing-a-model-in-chatgpt, read 2026-12-12). The
  maintainer updated the CLI to 0.177.1; the conversation above is new.

## Files

| File | What | SHA-256 | Bytes |
|---|---|---|---|
| [r1-prompt.md](r1-prompt.md) | Round 1: the files delivered, with their SHA-256, and the maintainer's question verbatim | `42e190f7a7b60a2f61d22934ed67a50909b53d81b56523b8f4d1630ed873e0b7` | 3,606 |
| [r1-answer.md](r1-answer.md) | Round 1 answer | `b65d6b760300a5947e004b0e3d7e00e37fb65f8086c2c59750746fde87cde7cf` | 49,039 |
| [r2-prompt.md](r2-prompt.md) | Round 2: five clarification questions on the round-1 answer | `aa20d21e1bcc80434e0a4867ef579dd3adfe3b3d608e6d2a24d2ce4cd2c3ad1b` | 2,069 |
| [r2-answer.md](r2-answer.md) | Round 2 answer | `be775f13d0a66e3aea7ffd0feccce78a296622d616ce7470d081b34378cdf54f` | 3,876 |

## One line per part

1. **Diagnosis:** Codex agrees with A1's recount (101 findings; half machinery; 70% of later findings
   introduced by fixes) and that a fourth launcher attempt would not converge. It disagrees on the
   reading of the rules (only a concrete, plausible scenario blocks; external measurement does not
   defeat proportionality) and on the open verdict risks: more than two (G-3 provenance and the
   expression audit). It names a second root cause besides the launcher: piecemeal substring-matching
   fixes.
2. **Adjudication:** all nine (R3-B1 to R3-B8, G-2) were genuine blockers of the approved v0.5.24
   design. For a future design only three remain blockers under a standing rule: R3-B3 (sealed core
   finality), R3-B8 (TAMPERED after lock), G-2 (no PASS without evidence). The other six were promise-only.
   Option B removes R3-B2, R3-B5, R3-B6, removes R3-B1, R3-B3, R3-B4, R3-B7 in part (round 2 gives the
   residue, the same under a local design), and does not remove R3-B8 or G-2.
3. **R0 list:** 31 necessary, 1 excessive (C-30, a second byte-identical cross-platform execution), 1
   unclear (C-13, network in CI). Six are missing: C-34 to C-39 (author's check vs Refute policy, row and
   aggregate verdict semantics, configuration identity through evaluation, a usable dossier, annex
   completeness against the public record, the scientific execution boundary). C-16 and C-27 apply only to option B.
4. **C-07 and C-09:** for C-07, a fixed page-specific transcription with layout (glyphs, baselines,
   superscripts, line breaks), a structured numeric-token grammar, one unambiguous occurrence per row,
   `unresolved` on any ambiguity, and paired synthetic controls (C1-33's exponent cases among them). A
   human visually checks all 54 rows on the five pages. For C-09, a static AST parse of the author's script (never
   executed), a 54-row bijection of author check to manifest row, a restricted semantic comparison, and
   synthetic tests of the evaluator, with C1-08, C1-23 and C1-49 to adjudicate. A human reads the
   script, the passages and every non-literal transformation.
5. **Recommendation:** change the approach. Codex prefers a simplified local, offline execution (A2's
   option A without the hard-enforcement promises; no binding rule requires a hard bound, per round 2),
   with option B as the alternative if its platform guarantees are established. It makes C-07 and
   C-09 prerequisites before any execution machinery. The largest risk is recreating the launcher in
   another form; the next is another incremental page-matching fix. A fourth attempt needs no rule
   change: it needs a recorded change-of-approach decision and a new charter.

No phase is open and no charter exists; nothing here starts work.
