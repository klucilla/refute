# Correction of 2026-12-19: the stored JUnit files were not valid XML (finding A2 of the build review)

**Source.** The round's final review of the build at `216c86cb61e8596a9ae9e0c8e23b174e292e2c44` (finding A2, an (a)): the four stored JUnit files do not parse as XML. The redaction
wrote `<host>` (and, in the build records, `<temp>`) into attributes and text, where an unescaped `<` is not allowed. The originals are kept unchanged; this file and the
four copies below are the correction.

**The copies.** Each copy is the stored file with only the redaction markers escaped (`<host>` becomes `&lt;host&gt;`, likewise `<temp>`, `<home>` and `<user>`), so the
parsed text is the same as the marker; nothing else changes. Made by a script that also parses the copy and lists its cases, without running any test again.

| Original (kept) | SHA-256 | Parses | Copy | SHA-256 | Parses | Tests, failures, errors, skipped (from the copy) |
|---|---|---|---|---|---|---|
| [junit-f1-on-v.xml](../../../plans/v0.5.29-findings-under-amendment-1/junit-f1-on-v.xml) | `ef8b994c0daa7ae4d3995e39ab4602f82f4620341a26b2edd3e06683248d0a47` | no (line 1, column 209) | [junit-f1-on-v.escaped.xml](../../../plans/v0.5.29-findings-under-amendment-1/junit-f1-on-v.escaped.xml) | `042e85a97e208477a1f5ef984dd61947bf8b9e6f562bd17b7b9c4d8ec4a8c798` | yes | 2, 2, 0, 0 |
| [junit-f3-on-v.xml](../../../plans/v0.5.29-findings-under-amendment-1/junit-f3-on-v.xml) | `f10f46ca7350b6e617cc97d29b21346596a42187faa5b5c0d17d2663a8422d10` | no (line 1, column 209) | [junit-f3-on-v.escaped.xml](../../../plans/v0.5.29-findings-under-amendment-1/junit-f3-on-v.escaped.xml) | `6a49ec206a9bf5716d4b6d194d6f6ced0b35d103a0718ab586422ccd2899a6f3` | yes | 1, 1, 0, 0 |
| [junit-b-tests-at-V.xml](junit-b-tests-at-V.xml) | `da8f1e706d3a0a6ffbac836856feee47c4111fc06aa80c46abc7ecfe0243808d` | no (line 1, column 209) | [junit-b-tests-at-V.escaped.xml](junit-b-tests-at-V.escaped.xml) | `a766fc5058c69cc2865015ae236ab4cec4da8d3d9bdae768e497d82dfbb76d52` | yes | 3, 3, 0, 0 |
| [junit-test_v0529_run-build.xml](junit-test_v0529_run-build.xml) | `92e642c89630397418e718c27d69abe7d2342e52b12d98734933c40a34e44462` | no (line 1, column 213) | [junit-test_v0529_run-build.escaped.xml](junit-test_v0529_run-build.escaped.xml) | `081c29a92fa8e14d57af1df9734647d1c361dc77fe2d7d4fc002bd2a88931505` | yes | 356, 0, 0, 0 |

**Cases, as the copies give them.** At V: F1 `[compare]` and `[.]` fail with "the lock check passed a clone whose compare (`.`) is a junction to another clone"; F3 fails
with "the comparator's own package is refused: ['row R5: its error does not agree']". At the build: those three cases, the five cases of
`test_f3_an_error_row_names_no_other_type_and_no_other_token` and `test_a3_the_dossiers_reproduction_command_names_this_bundle` pass.

**Impact.** None on any count, case or failure reason: they are those recorded in the [step 2 record](../../../plans/v0.5.29-findings-under-amendment-1.md) and the
[build record](README.md). From this correction on, a stored JUnit file is written with the escaped markers and is parsed before it is stored.
