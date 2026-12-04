VERDICT: APPROVABLE
TEXTS: SOUND
RUNNER: READY

**Q1: YES.** All four round-17 fixes and the descriptor cleanup are in place. I verified that a failed constructor and a repeated `close()` leave the next writer’s lock intact, publication refuses a moved `HEAD` or unrelated staged path, and a second step writer leaves the winning bytes untouched. Both amendment checks passed. The three adopted files are unchanged. [Runner](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:1178) · [Publication guard](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:1876) · [Step writer](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:2090)

**Q2.** All four edges are acceptable under the declared single-runner operating conditions.

| Edge | Ruling | Reason |
|---|---|---|
| **E6** | **ACCEPTABLE** | A detected foreign push stops publication. If it lands after final verification, the current request’s reservation has already been pushed. The next publication refuses the stale checkout. |
| **E7** | **ACCEPTABLE** | A stale writer or publication lock stops the run. The runner leaves the lock and records available for inspection. |
| **E8** | **ACCEPTABLE** | Both request-sending steps refresh and check origin before opening an attempt record. Every publication repeats the check under the checkout-wide lock. |
| **E9** | **ACCEPTABLE** | Constructor failure leaves cleanup to the caller that acquired the lock. Successful construction transfers cleanup to the journal, whose `close()` releases once. This relies on the declared rule against removing an active writer’s lock. |

**Q3: No additional runner or text blocker.** The lock still requires the maintainer’s §6.4 approval, full CI evidence for the exact pushed implementation commit, and the inputs listed in draft §10. This offline review did not verify those operational prerequisites. [Charter §6.4](/C:/Projetos/refute/docs/plans/v0.5.19-charter.md:95) · [Draft §10](/C:/Projetos/refute/docs/validation/v0.5.19/lock/protocol-draft.md:301)

## Blocking findings

None.

## Non-blocking findings

1. **Class (d), hardening. Clarify when a foreign push is detected.** The draft says any other push during a step makes “that publication” refuse. A foreign push can land after final verification, when the current reservation is already on origin. The next publication catches the stale checkout. [Draft generator](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/build_protocol.py:455)

   **Old:** “Any other push to `main` during a step (before the fetch, or between the fetch and the push) makes that publication refuse and stops the run for the maintainer.”

   **New:** “No other actor pushes to `main` while the run is active. A foreign push detected during publication stops the run for the maintainer. If it lands after final verification, the verified reservation remains valid and the next publication refuses the stale checkout.”

Verification was read-only and offline. I ran both amendment checks and targeted in-memory tests. I did not rerun the full suite or perform a real push.

