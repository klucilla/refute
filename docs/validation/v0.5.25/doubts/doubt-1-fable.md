Model: Claude Fable 5.2 (claude-fable-5-2).

**Answer: C.** Allowed in principle, but only after the maintainer's own approval line in #218; not B, and A is not forced.

**Deciding text**
- CLAUDE.md, Process diet: caps count "scientific executions only: those launched to download or read scientific data or to emit a case value, including failed and abandoned attempts". Opening the pinned preprint with the extractor reads scientific data, even if no row gets a value. It is not pytest on synthetic fixtures.
- Charter 8 and OPEN-V0525 item 10: scientific executions are "E1 to E4 and 1 run". C-25: "Every execution, failed or abandoned included, is counted".
- OPEN-V0525 item 4 and "Named executions": "another command, input or order needs its own approval". A pages-4/5 run is another command on E3's input, before E3.
- Process diet 2, item 4 opens with "Within the charter and all applicable stops", so the diagnostic exception (i) to (iii) cannot widen the charter's count. It does show this is not a rerun: no case gets a new value.
- Item 1: "A cap is raised before the work it covers", by one line.

**Limits I would set**
1. The line names the count (for example at most 2 development executions), the pages (4 and 5 only) and the command.
2. Run only after E2 has passed, so the file is pin-verified and the E1, E2, E3 order holds. Do not re-check the pins inside it (C-39: an input check beyond E2 and E4 is a rerun).
3. Content streams of pages 1, 2, 3, 6, 7 are never decoded. Shared font, width and ToUnicode objects may be read; say so in the before-entry.
4. No manifest, no matcher, no row. Output labelled `exploratory`, kept in `.cache/v0525/`.
5. Before and after entries in the run log, with script and PDF SHA-256; CPU and disk charged to the 0.5 CPU-h and 2 GB caps.
6. Every structural lesson becomes a synthetic C-07 control. The extractor's SHA-256 is fixed and CI passes before E3. E3 still runs once.

**What would make this wrong**
- If the maintainer reads "scientific executions" as case-value executions only, B holds.
- If any of the 54 rows cites pages 4 or 5, or the diagnostic's output touches the transcription or matching, it becomes a hidden first attempt at E3: then A.
- If the parser is adjusted after seeing E3's match outcomes, that is tuning to pass a gate.

One caveat: I read the charter, the conditions and the opening comment, but did not verify the manifest's page citations myself.
