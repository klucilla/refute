Line cites are from the checkout at 70c45e90; I ran no git, so confirm `calibration/v0.5.27/` is byte-identical at V before quoting them.

**(1) Option A.** B makes a lock commit K and two new files, so it is neither "without changing a byte" nor compatible with "no lock may be made" / the stop before a lock; it would also put a real-looking digest in `provenance.lock_sha256`. Keep A thin:
- Reuse `bundle.committed(top, V)` (bundle.py 181-210) and `bundle.difference` / `on_disk` (235-250), as `load` does at 285-287, rather than new git code.
- `import run_c1`, so its `c1.FUNCS` Boolean guards (run_c1.py 87-95) apply.
- Repeat `main`'s refusals: output folder exists (294), `bundle.local_repository` (303).
- Charter names `run_c1.compare` (225) as the entry point and lists the skipped `load` checks (bundle.py 268-284).

**(2) Nothing in `compare` reads the lock.** It uses only `snapshot.files` (226-227, 238), `.commit` (265), `.lock_sha256` (266) and `.digests()` (267); never `.lock`, `.parent` or `.environment`. `changed_since` (bundle.py 295-300) and `digests()` (176-178) are lock-free; with no lock files, digests cover the whole folder. `lock_sha256: null` is honest.

What would mislead:
- **Verdict token.** `verdicts.json` (run_c1.py 261) carries a paper verdict (verdict.py 89-98) with no `exploratory` label.
- **Limits.** `LIMITS` (verdict.py 33-60) stops at v0.5.26; v0.5.27's own are absent.
- **Stray files.** Anything extra under `calibration/v0.5.27/` (`__pycache__`, the driver) trips line 255, giving `changed_during_the_run` and INCONCLUSIVE (verdict.py 88-90). Run `python -I -B`, driver outside the folder.
- **`commit` = V**, not a lock commit K (265).
- **No logger**, so no before/after entries unless the driver or charter supplies them; `package.py` (178) and `dossier.py` (415) cannot be used.

**(3) Charter text.**
- One execution: exact command, V, the clean clone, offline, R and F as already-exposed data (verdict.py 24-30). A refused or failed attempt is the one execution.
- The driver writes a sibling record: `exploratory`, `method_status: not_validated`, limits v0.5.22 to v0.5.27, `lock_sha256` null by design. The `verdict` field is the unchanged code's token, not a Refute verdict; never cited, published or used for acceptance.
- No lock, package or dossier. Before/after entries in the phase's append-only log.
- **Rerun status.** I found no record giving these 54 rows an evaluated value or pass/fail: E1b says "no manifest expression was evaluated" (docs/validation/v0.5.25/e1b/README.md 6); E2b is input hashes; E3b and the v0.5.23/24 revalidations are page matching. If that holds, the charter can use the new-diagnostic exception (i)-(iii) of item 4, logging question, quantity and the 54 cases before the run.
- **Not checked:** v0.5.22 block GA (where the author's files were read, possibly the author's script run) and v0.5.26. If any per-row result exists there, "in doubt, it is a rerun" applies: approve it in the charter as a named rerun, with reason and exact procedure.
