# Codex check of block DV's records (draft GitHub release; .zenodo.json; cache cleanup), one round

You are a read-only reviewer (sandbox read-only). The working folder is a clean clone of the Refute
repository at `accaf236` (detached; read it through Git objects, `git show accaf236:<path>`, if your
folder is elsewhere). Do not write, use no network, run no Python that writes files.

## The mandate (the maintainer's block DV)

1. Create through the API the DRAFT release (draft=true) of the existing tag `v0.5.20`: title and
   body in the form of the release v0.5.12 ("Refute 0.5.12", no assets), the body from
   `docs/releases/v0.5.20.md` at `3a09ae7b`; check it is a draft, on the tag (object `c8f2d8d5`,
   commit `5b3eddf4`), and that the body equals the file (SHA-256). Do not publish; no Zenodo.
2. Check `.zenodo.json` in the tag's tree (version 0.5.20, license, creators, links).
3. Clean `.cache/v0520dt` and `.cache/v0520du`, archiving first what has value (Drive, checked
   manifest), deletion only inside `.cache` by literal path with a prefix guard, every path listed.
4. Commit and push only if there is a new record.

## What to check (commit `accaf236` against its parent `3a09ae7b`)

1. `docs/releases/v0.5.20-checks/draft_release.py.txt` and `release-draft.json`: does the script
   take the body as the publication record says (the text below the line `---`), and do the
   stored outputs support every statement of the new section "The draft GitHub release (block DV)"
   of `docs/releases/v0.5.20-publication.md`? Is "the body equals the file" a fair reading of the
   mandate, given that the file has a preface above the line?
2. `zenodo_check.py.txt` and `zenodo-check.json`: is the check sound (JSON, version, license,
   creators, links resolving in their refs), and is the point about the braced fields at the tag
   stated correctly?
3. `docs/maintenance/cache-archive-2026-12-06-dv/`: is `archive_and_clean.py` safe (prefix guard,
   no link or junction, archived bytes re-hashed before deletion, the regenerable clone and PyPI
   files each checked before deletion), and do `README.md`, `manifest-dv.json` and
   `deleted-dv.json` agree (counts, bytes, folders removed)?
4. Anything that is not in English, names a person's pronoun, or prints a secret.

Begin with one verdict line, `APPROVABLE` or `FIX_REQUIRED`; then numbered findings with file and
line and the exact replacement text, each marked blocking or non-blocking. Under 600 words.
