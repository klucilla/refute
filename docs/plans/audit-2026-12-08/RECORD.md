# General audit of 2026-12-08 (adviser's record)

- Asked by the maintainer on 2026-12-08 00:48 BRT: "lance agora até 5 agentes do Fable 5.2 para uma auditoria geral, próximos passos, validar fase a fase, desenhar e informar melhorias. Inclusive no site."
- Five fresh read-only Fable sessions (the adviser's Agent tool), launched in parallel, each with COMMON.md plus its own prompt (A1 phases, A2 engineering, A3 process, A4 strategy, A5 site).
- Repository states read: klucilla/refute main at 71b0a1a2; klucilla/refute-site shallow clone at 446e965 (added to the adviser's session read-only); live site https://refute.science.
- Answers transcribed from each hand-back without the harness indentation (A1..A5-answer.md, Brazilian Portuguese).
- Token use reported by the harness: A1 309,148; A2 276,048; A3 234,113; A4 219,324; A5 272,544 (total 1,311,177).
- Adviser's spot checks on 2026-12-08: README lines 21-23 and docs/STATUS.md line 3 say no phase is open while ROADMAP has v0.5.21 open; refute.science/status says "State on 24 November 2026" and "No phase is open now"; CLAUDE.md 498 lines (270 at the last commit before 2026-11-20); #218 has 415 comments; issue #135 (VM decommission) closed 2026-11-28; src/refute/packs/ml/sandbox.py states it never runs third-party code; README lines 49-53 describe centroid shifts and the blind holdout as steps of the attack; pyproject.toml pins uv ==0.12.24; site releases/registry.json lists only v0.1.0, v0.2.0, v0.4.0.
- A2 reports that it ran scripts/make_pypi_readme.py --help in the adviser's container clone (identical bytes rewritten, a .pyc created and removed); git status of that clone is clean. Nothing was written to the maintainer's PC or to GitHub by any auditor.
