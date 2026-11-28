# Codex review, round 3 (same thread, the last allowed for this plan): the fixes of round 2

Same rules: read-only, no network, no writes. Do not open `K:\Meu Drive\Pessoal\Segurança`,
`src/`, `tests/v0512_oracles.py` or `docs/validation/v0.5.12/step2/cases.json`.

Your round 2 gave `WEAKENED`, with four findings. Revision 2 at
`C:\Projetos\refute\.cache\v0513\ac\plan-r2.md` now applies them:
1. **Section 2, item 3:**
   - the valid-point filter (spec lines 165 to 168);
   - your text for readings A and B, quoted;
   - the plan still does not choose.
2. **Your diagnostic text, quoted,** including your MES values with the spec's estimators. They are
   marked as your computation, not the meter's. The manifest's MES expectations follow item 4's
   joint bounds.
3. **The paragraph that allowed a change of reading after the probe is replaced.** The reading is
   frozen before the manifest and never changed after the probe. Section 4 adds your whole rule as
   item 5, and item 3 now says the reading stays.
4. **The calendar row of 29 to 30 November** quotes your text on authorizing the fresh blind review,
   and states what is asked: one fresh Codex conversation, up to 3 rounds, about 50 MB estimated
   per round.

**Check only these fixes, and anything they broke.** Answer with one verdict (`SURVIVED`,
`WEAKENED` or `REFUTED`) and only the remaining findings, each with the section and the exact
replacement text. Short.
