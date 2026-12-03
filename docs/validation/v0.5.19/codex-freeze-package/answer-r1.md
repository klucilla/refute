FIX_REQUIRED

1. **Blocking | Blindness and σ_ref** ([prompt.md:58](C:/Projetos/refute/.cache/v0519dd/codex-co/docs/plans/v0.5.19-freeze-review/prompt.md:58), [MANIFEST.json:19](C:/Projetos/refute/.cache/v0519dd/codex-co/docs/plans/v0.5.19-freeze-review/MANIFEST.json:19)). Both formulas match `s3_panel.py:273–345`, and the harness implements the contrast formula at `harness19.py:302–314`. Neither candidate is linked to a predicted gate outcome. Naming the harness’s choice before the derivation anchors the reviewer, and `DECIDE-224.md:3` exposes the earlier adviser’s `RECOMMEND_COMBINED` verdict. The charter supplies the decision and the required Path context. Keep both D1 records, the v0.5.16 charter and both simulators. Keep the previous freeze `RECORD.md` and `answer.md`, and the later v0.5.18 D1 and `sim18.py`, outside the package. The `sim17.py` diff at `5bcbe1f0` changes only comments and docstrings.

   Delete `DECIDE-224.md` from the manifest and the prompt’s input list. At lines 63–64, replace the text after the formula with `the scale multiplied by 5 in Manifest R's red control;`. Replace lines 68–76 with:

   > Before opening the harness or its tests, trace the definition through the v0.5.17 D1 record §1, the v0.5.16 D1 record §§1–2 and charter §3, and the listed `sim17.py` and `d2_sim.py`. Explain what the derivation establishes about σ_ref, a = σ_real/σ_ref and D/a, and which Manifest R quantity that evidence supports. Base the choice solely on those sources and the Manifest R definitions. Leave predicted gate outcomes out of the choice. Your supported choice binds the lock. If the evidence cannot establish either mapping, return `NOT_APPROVABLE` and identify the missing definition. Then assess the harness and its tests against that finding.

2. **Blocking | Decision scope and answer** ([prompt.md:38](C:/Projetos/refute/.cache/v0519dd/codex-co/docs/plans/v0.5.19-freeze-review/prompt.md:38), [prompt.md:88](C:/Projetos/refute/.cache/v0519dd/codex-co/docs/plans/v0.5.19-freeze-review/prompt.md:88)). The Path and intermediate-class options match §4, and all three points and defensive branches are present. The numeric restriction applies explicitly only to question 5, and the answer format can omit the findings on questions 1–3. Replace the answer paragraph with:

   > Begin with one verdict on the whole package: `APPROVABLE`, `APPROVABLE_WITH_CHANGES` or `NOT_APPROVABLE`. Then give the Path and, for Path 1, the intermediate-class option, with reasons; the σ_ref determination or unresolved definition, with source lines; and your weighing of each of §4's three points. Report your conclusions on the frozen texts, the port and its equivalence tests, and the harness, including the three untested refusal paths, §5's terminal outcomes and §11's limits. Keep the rule's numbers fixed and limit rule choices to the Path, the applicable option and σ_ref. If a number is unacceptable, return `NOT_APPROVABLE`. For each requested change, give the file and lines and the exact old and replacement text. Mark blocking findings, then list the files read and the SHA-256 values checked.

3. **Blocking | Allowlist and execution** ([prompt.md:14](C:/Projetos/refute/.cache/v0519dd/codex-co/docs/plans/v0.5.19-freeze-review/prompt.md:14), [MANIFEST.json:63](C:/Projetos/refute/.cache/v0519dd/codex-co/docs/plans/v0.5.19-freeze-review/MANIFEST.json:63)). All 21 listed files match both commits by byte count and SHA-256. The 7,407-byte prompt matches `9d9cb448`. The AM2 review needs the shared detrend implementation, defaults and input type. The geometry coverage in both test files depends on `sector_times`. Pytest also loads unlisted `tests/conftest.py` and imported modules. Replace the test-execution sentence with `Inspect the listed tests as source. Keep the review static.` Add these entries, verified against both commits:

   ```json
   "src/refute/packs/tess/detrend.py": {"bytes": 5940, "sha256": "5dc4cf517534f25a1f9bf582f2b4800c793f9039bb097758110f52eeff710d07"},
   "src/refute/packs/tess/params.py": {"bytes": 30843, "sha256": "939df1b99d06b604817a2c52bec7ccb445ff93ceeec975ca7baf96af7b702264"},
   "src/refute/packs/tess/types.py": {"bytes": 7751, "sha256": "13a658fca1f87129061ecaf2bd873bc5b15d47d6cc7f0ae6cb7ede8f412adbde"},
   "src/refute/packs/tess/synthetic.py": {"bytes": 37585, "sha256": "c1650238af82c395caba57d0c61c26c018da60c0accdb7e3e2143c57bc1f725f"},
   ```

   Keep `m227_sc3_probe_v2.py` for the harness’s import and hash checks. The simulator seed and logging modules are unnecessary for tracing the definition.

4. **Non-blocking | Manifest R and budget** ([prompt.md:9](C:/Projetos/refute/.cache/v0519dd/codex-co/docs/plans/v0.5.19-freeze-review/prompt.md:9), [Manifest R:183](C:/Projetos/refute/.cache/v0519dd/codex-co/docs/validation/v0.5.13/manifests/s3-manifest-r.json:183)). The metadata and code suffice for geometry and sizing. The current 3,691,886 bytes of listed inputs fall to 592,634 bytes when only the 9,046-byte metadata prefix is shown. That makes the cap plausible. Actual Fable token use remains unmeasured. Replace lines 9–12 through `is not needed.` with:

   > Hash all bytes of Manifest R without displaying them. For inspection, emit only lines 1–182 of the verified blob. These contain the top-level rule metadata. The `stars` field begins at line 183.

5. **Non-blocking | Context and adviser handoff** ([prompt.md:19](C:/Projetos/refute/.cache/v0519dd/codex-co/docs/plans/v0.5.19-freeze-review/prompt.md:19), [charter:93](C:/Projetos/refute/.cache/v0519dd/codex-co/docs/plans/v0.5.19-charter.md:93), [charter:120](C:/Projetos/refute/.cache/v0519dd/codex-co/docs/plans/v0.5.19-charter.md:120)). The recorded approval, port parent and diff are accurate. Local `origin/main` matches the clean detached checkout at `9d9cb448`. Replace `Two earlier correction rounds failed.` with `The two earlier rounds left #224 unmet.` The v0.5.18 confirmatory measurement was never run.

   **Adviser-only handoff text:**

   > After corrections, regenerate the prompt's byte count and SHA-256 in `MANIFEST.json`. Before opening the session, verify the exact pushed package SHA, a clean checkout, the prompt entry, and each listed file's byte count and SHA-256. Stop on any mismatch. Run one fresh read-only `claude-fable-5-2` session with a 400,000-token cap. Supply the verified prompt and allowlisted evidence only. After the session, store the answer byte for byte at `docs/plans/v0.5.19-freeze-review/answer.md` and record the model, thread ID, reviewed SHA and artifact hashes. Have Codex verify any verbatim changes. Adoption remains a maintainer stop under §6.3. A second Fable session requires new authorization.

No files were modified and no tests were run.

