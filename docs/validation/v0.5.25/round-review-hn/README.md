# End-of-round review of block HN (2026-12-12)

One pass, read-only, of `38aadf2d1cdbf491253cfaae27d3b03b1aad69ef`, with `record.py` read whole: Codex (`gpt-6.3-astra`, effort high, sandbox
read-only, thread `01a26c46-fd18-7611-9f68-693620dca779`). The [prompt](prompt.md) and the [answer](codex-answer.md) are stored as given, except
for the end of the file.

| # | Finding | Codex | Done |
|---|---|---|---|
| 1 | `record.py`: a failure after the inputs are read and before the first entry (an empty `tmp` left in the clone, for example) leaves no entry | blocking | fixed: everything that may fail and reads no input comes first, opening the log to write included (this part was added on the agent's own re-reading, in the next commit). Only a write to the log that fails after that, or a stop from outside, can leave a reading with no entry |
| 2 | the recorder and the execution read the files apart, and nothing compares what each one read; E2b does not record its pins | blocking | fixed: each execution's record gives the SHA-256 of the bytes it used, and the recorder names any that is not the before-entry's and does not count the execution as completed |
| 3 | `record.py`: a before-entry with no disk part, or a null one, is still `known` | blocking | fixed: the three parts are needed from E1b on; the first attempt's entries did not have them |
| 4 | `record.py`: an output that is missing after exit code 0 leaves no trace; a size and a digest may be of different bytes | blocking | fixed: the files each execution must leave are named, and a missing one is `not_measured`; each output is read once |
| 5 | `inputs.py`: a manifest that cannot be read escapes the error record | non-blocking | fixed |
| 6 | `tools-hn`: "synthetic controls only" leaves out two checks of records; the comparison evidence was not kept | non-blocking | corrected; [comparison.json](../tools-hn/comparison.json) |
| 7 | the audit is in Portuguese, and the repository's rule asks for English | non-blocking | the exception and its reason are in the [audit's README](../../../plans/audit-2026-12-12-external/README.md); the bytes stay |

Controls for 1 to 5, before and after: [tools-hn](../tools-hn/README.md). The corrections were not read by a second review: this block has one
pass. They do not change the audit's rule, the matching, the manifest, the pins or the marked forms.
