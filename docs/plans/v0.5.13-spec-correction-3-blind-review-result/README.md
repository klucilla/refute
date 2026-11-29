# Specification correction 3: the result of its blind review

The maintainer's decisions AU1 and AU2 (#218). Labels: `exploratory`, `method_status: not_validated`.

| Item | Value |
| --- | --- |
| Reviewer | 1 Fable agent, read only, run by the maintainer's adviser |
| Date | 2026-11-28 |
| Package | [`../v0.5.13-spec-correction-3-blind-review/`](../v0.5.13-spec-correction-3-blind-review/MANIFEST.md), stored at commit `72b4e4a2da20050803239fa2e4e192bfeba0ca2a`; `MANIFEST.md` SHA-256 `8ca43ed64654d1d0b31eda22264cf8a3791daaa7ad378a0007c54f5043211f1e` |
| Cost (as the maintainer reports it) | about 261 thousand tokens and 9 minutes |
| Verdict | **`NOT_APPROVABLE`**: 3 blocking items, 11 non-blocking items |
| [answer.md](answer.md) | 13,570 bytes, SHA-256 `49e35e45ab0817cc230d331c4c598045130d20bd11c1da881a81a4a74c9dc361` |

**How the files got here.** The adviser left them in `.cache/v0513/blind-review-sc3/`. The unit `store-file` copied four of them here and checked each SHA-256 against the maintainer's value (AU1); each equals it. No byte changed. The four files:
- `package/MANIFEST.md`;
- `package/PROMPT.md`;
- `package/records/maintainer-decisions-AS-AT.md`;
- `result/answer.md`.

**The other package files** are byte-for-byte copies of commit `6d2f3b4035b594da295985cc415037295a8fafaa`, by the manifest, and they are not copied.
- The unit `brsc3-check` (the tool `br6_check.py`, unchanged) checked them against git and found **31 of 31 equal**, CLAUDE.md excerpts included ([package-check.json](package-check.json)).
- The manifest lists 33 files. Two of them, `PROMPT.md` and the decisions record, were written for the package, which leaves 31 copies; AU1 speaks of 30.

**What follows from it** (AU2):
- Correction 3 is not adopted.
- Under choice (ii) of item B1, it returns for a revision 2 before any S2 manifest exists.
- The exploratory diagnostic of B1 (d) is authorized first (AU3).
- Correction 3 stays unchanged as the record.
