Read-only advice, one answer, English. Repository: this clean clone of klucilla/refute at 70c45e90.

Context. The maintainer wants an exploratory-only phase (v0.5.28): ONE execution of the C1 comparison of `calibration/v0.5.27/` at commit 6d48396fd5898c5aa0f6ee4aeb39ba52a3b539b1 ("V"), unchanged ("without changing a byte"), from a clean clone, offline, on the cached author repository R and preprint F, "through the package's comparison entry point", after the input hash check (`inputs.py`, which needs no lock). The output is exploratory, never a verdict. There is no lock, and none may be made.

Problem. Both entry points require a lock: `logger.py` needs `--commit K --lock-sha256 D`; `compare/run_c1.py main` calls `bundle.load`, which refuses without `claim.lock.json` (`lock_absent`).

Options I see:
A. A small driver outside the bundle (committed with the phase's records) that builds a `bundle.Snapshot` from V's git objects for `calibration/v0.5.27/` (commit=V, parent=V's parent, lock_sha256=None, lock={}), checks the folder on disk equals V's blobs by SHA-256, then calls `run_c1.compare(snapshot, R, partial, top)` and renames `results.partial` to `results`, as `main` does. Everything else (Source, rows_of, author_sums, integrity_of, verdict.c1_verdict, write) is the package's, unchanged.
B. A local, never-pushed `refute lock` in the clone, so `run_c1.py main` runs unchanged. It adds two files to the folder and makes something called a lock.
C. Something else.

Questions: (1) Which option best honours "unchanged, through the package's comparison entry point" and the project's rules (CLAUDE.md: locks are pre-registration; exploration never makes verdicts)? (2) For A: anything in `run_c1.compare` or `bundle` that depends on the lock and would make the output misleading (e.g. `provenance.lock_sha256`, `bundle.changed_since`, `snapshot.digests()`)? (3) What must the charter say so this one execution is clearly exploratory and not a rerun? Keep the answer under 400 words. Do not run anything; do not open the author's files.
