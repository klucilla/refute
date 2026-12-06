# Codex's answer (block DW, round 1): English translation

The stored [`answer.md`](answer.md) is Codex's answer byte for byte; Codex wrote its prose in
Portuguese, with the replacement texts in English. This is the agent's translation of the prose;
the quoted replacement texts are copied unchanged. Where the two differ, `answer.md` holds.

FIX_REQUIRED

1. **Blocking. Publication evidence.** `docs/releases/v0.5.20-publication.md:113–136`. The script
   reads both APIs and compares the correct excerpt of the notes. I reproduced the hashes of the
   5,659 bytes in LF and of the 5,716 bytes in CRLF. The JSON records the reuse of the ZIP and
   supports the observed values. Replace 120–126 with "The maintainer reports publishing the GitHub
   draft, followed by creation of the Zenodo record by the integration, and publishing a browser
   metadata edit that changed the release-notes link on the same record. The DW check requested
   the public APIs without an authorization header." In the table, remove "(the browser's save)"
   and "(the metadata edit)". Change "downloaded once" to "the check reused a local copy".
2. **Non-blocking. Source, edit and citation.** `docs/sources/zenodo-record-v0520-2026-12-06.md:16`
   and `CITATION.cff:11–21`. For Z4, use the checked URL as the only excerpt and "presence of the
   release URL in the description" as the use. The script stores the presence of the URL, without
   storing the quoted prefix. The recorded approval covers the notes and the tag. The publication
   record appeared after the tag, and the local history supports editing it in place. The CFF
   passes the YAML parse and has the requested order, with the concept DOI in the main field.
   Formal schema validation was left pending.
3. **Blocking. Regenerability of the clone.**
   `docs/maintenance/cache-archive-2026-12-06-dw/archive_and_clean.py:149–159,179–205` and
   `README.md:22–31`. There is a guard on every removal path and a re-hash of every file. I
   reconciled the 7,853 lines, including 7,083 files, 770 folders and 13 archived copies. The test
   of `HEAD` and of the working tree leaves refs, reflogs and exclusive objects unchecked. Keep the
   historical script and add to the README "The clone check covered the Git root, working-tree
   status and HEAD. Before reusing this script, establish that the clone's refs, reflogs and
   objects are recoverable, or archive the clone." Change "written as it happened" to "written to
   a buffered log after each successful removal".
4. **Blocking. Scope and regressions of the demo.** `docs/plans/v0.5.21-charter.md:22–49,80–83`.
   The current result stores an image path, and the search can return without a candidate.
   `tests/test_demo.py:160–174` rejects the two new files. Replace 35–39 with "Capture the data and
   plot inputs from the same analysis in `run.json`, write it once under `--out`, and render both
   pages from it. Show an explicit no-candidate state when applicable. Preserve the science code
   and `expected.json`." In 48–49 and 82, use "Preserve all existing assertions about behavior.
   Extend the output allowlist and apply the existing forbidden-word checks, plus `new planet`, to
   both pages."
5. **Blocking. Evidence and failures per criterion.** `docs/plans/v0.5.21-charter.md:69–90`.
   Counting elements does not demonstrate an animation, and the published installation may open
   the old HTML. Add "For each criterion, record its status, failed or unrun checks and evidence at
   the tested SHA. Assess criteria 1–3 independently. Preserve JUnit, the Ubuntu elapsed time and
   the hashes of `run.json` and both pages. Test the animation's scene transitions and its
   script-free fallback. Obtain issue approval before any rerun covered by item 4." For criterion
   4, use "After criteria 1 and 3 pass and the README is approved, an outsider follows that README
   in an offline provisioned checkout of the tested SHA and successfully opens the HTML generated
   there. Record the command, checkout SHA and output path in #218. If unmet, record the failure or
   missing evidence. Criteria 1–3 may continue."
6. **Blocking. Checkable caps.** `docs/plans/v0.5.21-charter.md:58–67,110–113`. Add "Number
   preparation sessions in the phase report and count each session that advances phase work. Use
   the projected four implementation sessions as the basis for the five-session cap. Zero downloads
   preserve offline reproducibility from bundled synthetic inputs. Record CPU time and peak disk
   for standalone case-emitting runs. Pytest and CI are exempt from phase-run accounting." The caps
   of five rounds per lock and three own stops are present.
7. **Non-blocking. Approvals and gate.** `docs/plans/v0.5.21-charter.md:92–108`. Keep the stops
   and add "Give each ready decision its own explicit approval in the shared comment. Use the item
   6 Codex gate only for solely exploratory work with no lock, scientific verdict or acceptance,
   source rule or threshold change, or separately mandated review. After fixes, use another fresh
   thread and retain every review."
8. **Non-blocking. Scope of the diff.** `ROADMAP.md:89–92` and
   `docs/plans/v0.5.21-charter.md:3–8`. No replacement. The draft has 123 lines, the phase stays
   closed and the block does not touch `src/`. The prose is in English. The Portuguese terms are
   literal components of paths. I found no personal pronoun attribution and no printed credential.
   The review was local, without rerunning the publication, the cleanup or the demo.
