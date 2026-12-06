# The blind review of the proportionality rule draft: record and decision

Labels: `exploratory`, `method_status: not_validated`. A language-model review is not a verdict.

## The review

| Item | Value |
| --- | --- |
| Authorized by | STRATEGY-2026-12-05, item 4 ([#218, comment 7442130282](https://github.com/klucilla/refute/issues/218#issuecomment-7442130282)) |
| Run by | the maintainer's adviser, not the agent |
| Reviewer | one fresh read-only Fable session, `claude-fable-5-2`, about 205,000 tokens (cap 400,000) |
| Package | exported from commit `5b3eddf43aae78345060688aa13cc56973c106ce` into an empty directory; static, no internet; every payload checked by the adviser against [`MANIFEST.json`](MANIFEST.json) |
| Prompt | [`prompt.md`](prompt.md), SHA-256 `1a4a01465f80b29b23187ba6f684f387ba0e45270c1f91ce70a6ff427e7317ec` |
| Manifest | SHA-256 `5f3aee590db89623a1401914923e054d3a21cf4b498f380769a82e44eeebaa83` |
| Page check | by the adviser: the draft renders on one A4 page at 10.5 pt with 2 cm margins |
| Answer | [`answer.md`](answer.md), stored byte for byte: 38,842 bytes, SHA-256 `a8fc14402ebf581da318573346991dde9ebf605179c5b2cf5d21d4174a502184` |
| Verdict | `APPROVABLE_WITH_CHANGES`: eight blocking findings (B1 to B8), eleven non-blocking (N1 to N11) |

These facts are as the maintainer gave them in RELEASE-0520-GO, item 1
([#218, comment 7448410810](https://github.com/klucilla/refute/issues/218#issuecomment-7448410810));
the agent checked the answer's size and SHA-256 before storing it.

## The decision (RELEASE-0520-GO, item 2)

The proportionality rule is **not adopted**. The draft
([`../proportionality-rule-draft.md`](../proportionality-rule-draft.md)) and this review stay as
records. The maintainer's reason: with its fixes the rule outgrows one page, and B8 shows that
adoption would need further edits to `CLAUDE.md` and `ROADMAP.md` that would need their own blind
review.

Instead, each new charter sets, under Process diet 2, item 1 (a charter adds caps and stops):
- a preparation cap tied to the measurement's projected cost;
- at most five Codex rounds per lock, a missed cap being a stop and never a budget amendment;
- at most three stops of its own.

No standing rule changes. `CLAUDE.md` and `ROADMAP.md` are not edited.
