# Record: three adviser reviews of 2026-11-30 (before the v0.5.14 charter decision)

- Requested by the maintainer in chat on 2026-11-30 (up to 3 Fable agents, at most 90 % of the weekly plan); run by the maintainer's adviser, each in a fresh read-only session on a clean checkout of `451e93a92416f56eff4cd39d2e40923b7c89062c`.
- Model: Fable (`claude-fable-5-1`). Language: Brazilian Portuguese (the maintainer's language); file names, code and quotes in the original.
- `charter-review-answer.md`: independent review of the v0.5.14 charter draft (SHA-256 49af23ceeead21bf52beb5641e135c0c66b288351e19ac7cb4e2303207fc3755), with an E1 proxy. Verdict APPROVABLE_WITH_CHANGES; expects Branch B. 266,819 tokens.
- `strategy-review-answer.md`: strategic review of the project's path. Recommends not opening v0.5.14; publishing the F1 finding as a note and a Zenodo draft; then the two-lanes process proposal and a demo. 261,422 tokens.
- `gates-review-answer.md`: statistical review of #224's real-curve gates (operating characteristics, published practice, a redesign proposal and the honest procedure for a post-result change). 223,104 tokens.
- Each answer is the reviewer's final report verbatim; only the harness's line indentation was removed.
- Adviser's spot checks: P(at most 3 of 1,000 at 2Φ(−3)) = 0.714; the Wilson rule gives 3, 11 and 19 for n = 1,000, 2,000 and 3,000; the honest-test red limit k = 1.218 gives 0.937; P(at most 11 of 2,000) = 0.990; repository facts (0 stars, the five releases, v0.5.6 p = 4.7e-05, the two proposal files) confirmed by `gh api` and the files.
- These are language-model reviews: exploratory, post hoc, proxies; not verdicts of Refute's deterministic code. They are known results for any later charter on #224.
