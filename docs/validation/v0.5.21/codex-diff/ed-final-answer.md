VERDICT: FIX_REQUIRED

## Blocking finding

- [ROADMAP.md:115](/C:/Projetos/refute/.cache/v0521ed/codex-ed-final/ROADMAP.md:115) still lists five preparation blocks as the current cap. CAP-V0521 raised it to seven, and the final report records seven used. Update the current-phase entry to show seven and cite CAP-V0521. This records the approved cap. END-V0521 remains pending.

## Non-blocking findings

- The three round-8 fixes and both follow-ups are reflected in the report and errata. [Report:315](/C:/Projetos/refute/.cache/v0521ed/codex-ed-final/docs/reports/v0.5.21-report.md:315) still says the round-5 finding “was fixed.” Use “was partly addressed” to match the sequence documented in the following lines.
- The report blob matches the stated size and SHA-256. Both READMEs match the approved demo section byte for byte. The public corrections match the stored decision, and all 12 audit originals match the source copies.
- EC changed only tests. The monkeypatch covers the expiry regression without altering the runner. The new test still reads the wall clock, so its docstring overstates the isolation. The stored JUnit counts matched.

