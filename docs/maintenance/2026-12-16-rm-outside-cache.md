# 2026-12-16: a deletion outside `.cache` without `scripts/cache_guard.py`

- **What happened:** in the block of the v0.5.27 charter draft (no phase open), one shell command copied the untracked draft of OPEN-V0527 from `.cache/v0527r/open-v0527-draft.md`
  into `docs/plans/`, and the same command then deleted that copy, `docs/plans/open-v0527-draft.md`, with a direct `rm -f`.
- **The rule broken:** deletion only inside `.cache`, by literal path, through `scripts/cache_guard.py`; a deletion outside `.cache` needs the maintainer's approval first
  (CLAUDE.md, "Project folder hygiene" and Working mode (v0.3), item 3), even of a file the agent itself made.
- **Impact:** nothing was lost. The deleted file was a copy made by the same command and never tracked by git (`git status` after it showed no change in `docs/plans/`); its
  source, `.cache/v0527r/open-v0527-draft.md` (7,609 bytes), is still in place. No tracked file, record, criterion or verdict is affected.
- **From now on:** no direct `rm`, of any file, anywhere: a deletion inside `.cache` goes through `scripts/cache_guard.py` by literal path, and a deletion outside `.cache` is
  first asked of the maintainer.
