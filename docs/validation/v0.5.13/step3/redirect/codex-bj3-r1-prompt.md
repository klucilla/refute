# Codex, BJ3 round 1 (a new conversation): the screening's new transfer rule and the new measurement

You are a read-only reviewer in the Refute repository (current directory).
- Do not modify any file.
- Do not run any unit, test, pytest, network request or anything that reaches MAST or S3.
- Do not open anything under `K:\Meu Drive\Pessoal\Segurança`.
- You have no network.

## What happened, and the decision (block BJ, #218; translated)

**BI2.** The approved screening (part-1) made every frozen product request
`https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/<file>`. MAST answered each with an HTTP redirect, which the tool refused: it followed only "the very same request".
- 123 products were refused, with 0 bytes read; 5 positions are fully masked.
- The shortfall was 20 quiet and 20 active, and the chain stopped.
- Record: `manifests/s3-screening-log.json`.

**BJ1.** An exploratory diagnostic, logged before it ran (`step3/redirect/bj1-question.md`, `tools/mast_redirect_probe.py`), on two public tutorial products not in the lists.
- MAST answered 302 to `https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/...`, which answered 200.
- Record: `step3/redirect/bj1-redirect-diagnostic.json`.

> BJ2. THE CORRECTION OF THE REDIRECT RULE, by the principle of src/ (refute.core.reproduce
> and refute.packs.ml.fetch): integrity comes from the frozen SHA-256 and the 4,000,000-byte
> bound, not from the address. The new rule: https only; only the exact hosts BJ1 showed
> (a closed list, in the code and in the manifest); at most 5 hops; the byte bound applies to
> the final body; the SHA-256 is checked before any use, and any difference fails closed;
> each read records the hop chain (hosts and status) in the star's record; tests with fake
> servers: a redirect to a host outside the list, to http, beyond 5 hops, a body above the
> bound, a different hash.
>
> BJ3. Up to 3 Codex rounds (plus a 4th, if needed, only to check the 3rd's fixes) on the
> correction and the tests, until SURVIVED, with no unreviewed fix at the end.
>
> BJ4. THE NEW SCREENING MANIFEST: frozen again (the code changed), with the same lists, the
> same order and the same rules; a new measurement (new ID and folder), so that nothing of
> BI2's attempt is reused; the projection by amendment 9; commit and push with the order
> proof.
>
> Rules: a tool or plan-conformance finding is fixed and the work goes on; a finding that
> requires changing a rule, threshold, cell, seed, list or result STOPS the work. No star of
> the DEV-H or DEV-T lists is accessed in this block.

## What to read (all committed at HEAD; `git show HEAD`)

- **The screening tool** `tools/s3_screen.py`:
  - the transfer rule: `ALLOWED_HOSTS`, `MAX_REDIRECTS`, `redirect_problem`, `_ChainRedirects`, `fetch` and its `chain`, and `classify`'s `transfer_chain`;
  - the new measurement: `MEASUREMENT_ID`, `SCREEN_KIND` / `CHAIN_KIND` (`screen2`, `chain2`), `EARLIER_ATTEMPT`, the cache folder, `SCREEN_UNIT` (`s3-screen-r6`), and the manifest's `transfer_rule`, `earlier_attempt` and `approval_kinds`.
- **The units** `units/s3-screen-r6.json` and `units/s3-screen-manifest-r6.json`, and `units/s3-approval.json` with the kinds `screen2` and `chain2`.
- **The other tools:** `tools/s3_approval.py` and `tools/s3_panel.py` (the new paths and kinds).
- **The tests** `tests/test_v0513_s3_screen.py`: `test_redirect_problem_closed_host_list`, the fake-server tests `test_fetch_*`, and the updated tests. The JUnit counts 56 of 56 passed; do not run them.
- **For comparison:** `src/refute/core/reproduce.py` and `src/refute/packs/ml/fetch.py`.

## What to check

1. **The rule against BJ2:**
   - https only;
   - the closed host list, matching BJ1's diagnostic;
   - at most 5 hops;
   - the bound on the final body;
   - the SHA-256 before any use, failing closed;
   - the chain recorded.

   Can a redirect reach another host, scheme or port? Can the bound or the hash check be bypassed? Can a hop be missed in the record?
2. **The tests.** Do the fake servers really exercise urllib's redirect handling and each refusal BJ2 lists?
3. **The new measurement.** Can anything of BI2's attempt be reused: records, cache, approval records, the unit's journal entries or the selection log? Are the lists, order and rules unchanged?
4. **The chain.** Does anything else break the chain the screening manifest binds (the panel, the approval kinds, `CHAIN_CODE`)?
5. **Rerun or not.** Is anything in this block a rerun?

Answer briefly in English: `SURVIVED`, `WEAKENED` or `REFUTED`, then numbered findings. Give each finding:
- blocking or not;
- one of: tool-only, plan-conformance, or a change to a rule, threshold, cell, seed, list or result;
- its file and line.
