# v0.5.29: the round's final review of the build, before the freeze

- **Reviewed commit:** `216c86cb61e8596a9ae9e0c8e23b174e292e2c44`, in a clean clone. Codex (read-only, CPUs 8 to 31), new conversation, thread
  `01a28f2c-e664-7451-9221-d541114f1e84`; one pass. Prompt: [prompt.md](prompt.md) (17 lines, Amendment 1, item 1 quoted, the checklist of item 7).
- **Verdict:** NOT APPROVABLE, 2 blocking findings ([answer.md](answer.md)). Checklist (i), (iii) to (viii) yes; (ii) not applicable at this step.

| Finding | Class | Disposition |
|---|---|---|
| A1: the declared limit of charter section 3 is not carried literally (`NOT_BLIND` is V's "was itself fixed ... after that reading."; the X1 sentence is a separate `DECLARED` entry) and X-01 is not named | (a) | **Not fixed: stopped for the maintainer.** Charter section 5, item 3, opens only `LIMITS` and `DECLARED` in `verdict.py` ("nothing else in that file"), and the determination makes both an omission of the limit or X-01 and a change beyond section 5 conditions of withdrawal. Doubt 1 ([question](../doubt-1/question.md)): Codex, new conversation `01a28f31-80be-7e70-a57a-a81ea1947d16`, answered (C), stop, the maintainer decides ([answer](../doubt-1/codex-answer.md)); the Fable subagent answered (A), the full limit verbatim as the new `DECLARED` entry and X-01 as charter section 2 words it, a reading to be recorded or confirmed by the maintainer before the freeze ([answer](../doubt-1/fable-answer.md)). |
| A2: the four stored JUnit files are not valid XML (the redaction markers) | (a) | Fixed: valid copies with only the markers escaped, the originals kept, and [the correction record](../build-record/correction-2026-12-19-junit-xml.md); each original fails to parse and each copy parses with the same counts and cases. |
| N1: the A3 test takes only the script path from the printed command | non-blocking | [backlog](../../../backlog/v0.5.29-build-review-findings.md) |
| N2: the byte test of `verdict.py`'s regions uses `read_text` | non-blocking | backlog |
| N3: the build record says 2,364 test-file lines; the file has 2,365 | non-blocking (erratum) | backlog |

No freeze, no V2 and no freeze review until A1 is decided.
