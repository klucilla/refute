# Codex, BJ3 round 2 (the same conversation): the transfer rule after your round 1

The same rules: read only, run nothing, no network, nothing under `K:\Meu Drive\Pessoal\Segurança`.

**The commit:** `git show HEAD` fixes your round-1 findings 1 to 4.
- **1. The cache.** The light-curve cache is the new measurement's own, `LC_DIR_REL`, used by the screening and by the panel. A cached file is trusted only within the bound and with the frozen SHA-256: `obtain_product`, and the panel's `lc_bytes`.
- **2. The chain.** `_ChainRecorder` (handler order 900) records every response's host and status before urllib's error and redirect dispatch.
- **3. Redirect bodies.** `_ChainRedirects.http_error_302` (and 301, 303, 307, 308) closes the intermediate response without reading it. It applies `redirect_problem` with the count of redirects already followed.
- **4. The read.** `obtain_product` holds the bound, the SHA-256 check before any cache write or parse, and the chain.
- **The tests:** `test_fetch_records_terminal_errors_and_never_reads_redirect_bodies` and `test_obtain_product_bound_hash_and_cache`. The JUnit counts 58 of 58 passed; do not run them.

**Check:**
- that each fix is right and complete;
- that the rule still matches BJ2: https, the closed host list, at most 5 hops, the bound on the final body, the SHA-256 before any use and the chain recorded;
- that nothing of BI2's attempt can be reused;
- that nothing else in the chain breaks.

Classify each finding as tool-only, plan-conformance, or a change to a rule, threshold, cell, seed, list or result.

Answer briefly in English: `SURVIVED`, `WEAKENED` or `REFUTED`, then numbered findings. Give each finding: blocking or not, its class, and its file and line.
