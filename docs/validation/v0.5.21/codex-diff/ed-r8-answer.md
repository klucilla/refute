VERDICT: FIX_REQUIRED

## Blocking findings

1. [Report:80](/C:/Projetos/refute/.cache/v0521ed/codex-ed8/docs/reports/v0.5.21-report.md:80) says no demo ran after run 2, but the cited CI tests invoked the CLI afterward. Say run 2 was the last **logged standalone demo run** and that pytest and CI invocations are exempt from run accounting. **Rule, threshold or case-list change? None.**
2. [Report:236](/C:/Projetos/refute/.cache/v0521ed/codex-ed8/docs/reports/v0.5.21-report.md:236) says `3eb997a3` fixed the round-5 blocker. The coverage-unit issue remained open at that commit. Say the commit partially addressed the finding and STOPPT-V0521 later accepted the remainder, as the Deviations section already records. **Rule, threshold or case-list change? None.**
3. [Report:309](/C:/Projetos/refute/.cache/v0521ed/codex-ed8/docs/reports/v0.5.21-report.md:309) mixes the pending cap raise with the gate and links the omitted final reviews to saving round 8. State that the effective preparation cap is 7 and END-V0521 is pending. The gate and standing final reviews are outside their respective budgets. Record the maintainer’s instructions for EA–EC and retain all seven commits in ED’s final-review scope. **Rule, threshold or case-list change? None.**

## Non-blocking findings

- [Errata:43](/C:/Projetos/refute/.cache/v0521ed/codex-ed8/docs/validation/v0.5.21/errata.md:43) should say the existing run measurements, artifact hashes and criteria 1–3 evidence are unchanged. The block and review counts changed, and EC evidence was added.
- The criterion 4 assessment is supported as **not met for missing evidence**. Describe END-V0521 as the pending definitive record. The local hashes and EC JUnit counts matched. I treated the maintainer’s chat, the latest #218 read and EC CI results as supplied evidence.

