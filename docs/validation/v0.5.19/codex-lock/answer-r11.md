VERDICT: NOT_APPROVABLE

**Q1: YES.** The package is blind to the deliberations on these amendments and contains the inputs needed to review both texts. The evidence JSONs’ `authority` fields identify why the captures were made. They can stay. The frozen charter’s historical #224 results are part of the required known-data disclosure. I verified the actual ZIP export in memory: all 15 input files, the prompt and the manifest were present, with no extra files. The listed hashes, exact old-rule quotation and byte-identical blocks all checked. [Manifest](/C:/Projetos/refute/docs/plans/v0.5.19-amendment-review/MANIFEST.json:7) · [Decision extracts](/C:/Projetos/refute/docs/plans/v0.5.19-amendment-review/decision-extracts.md:20)

**Q2: NO.** The operative changes are coherent with AMENDPREP. The charter amendment limits the supersession to pool rule lines 33–36, raises the Codex budget from 20 to 30, records what was known, and requires approval after the blind review. The pool amendment correctly declares the withdrawal and re-listing limit. Its other limits still overstate what the historical controls show about the timing of public visibility. The exact wording corrections are below. [Charter amendment](/C:/Projetos/refute/docs/plans/v0.5.19-charter-amendment-1.md:11) · [Pool amendment §4](/C:/Projetos/refute/docs/plans/v0.5.19-pool-rule-amendment-1.md:147)

**Q3: NO.** The first individually verified `PUBLIC` positive identifies its round even when the companion fails. `n_dated == n` correctly requires every returned row to have a non-null `t_obs_release`. The runner correctly requires the earliest value to be strictly after the lock push and omits comparisons with the count times. The remaining defects concern which zero qualifies, how contradictory or missing evidence is recorded, and how failed responses are retained. The draft repeats some of those mismatches. [Runner eligibility](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:616) · [Draft eligibility](/C:/Projetos/refute/docs/validation/v0.5.19/lock/protocol-draft.md:160)

**Q4: YES.** The draft protocol identifies the charter amendment by a different hash from the one the adviser would receive. The package itself binds the correct bytes. The lock draft must identify those same bytes before the maintainer can use it at adoption. [Draft protocol](/C:/Projetos/refute/docs/validation/v0.5.19/lock/protocol-draft.md:79) · [Manifest](/C:/Projetos/refute/docs/plans/v0.5.19-amendment-review/MANIFEST.json:28)

## Blocking findings

1. **Harm: change a recorded outcome. A newer zero can displace the last qualifying zero.** `runner19.py` lines 651–694 save the latest zero before checking whether its push sufficiently precedes the first positive request. I reproduced an `unresolved` result with a qualifying zero at 08:00, another zero pushed at 09:59:30 and the first positive requested at 10:00. The second zero fails the 60-second check. The 08:00 zero still qualifies under §3. [Runner](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:651) · [Pool amendment](/C:/Projetos/refute/docs/plans/v0.5.19-pool-rule-amendment-1.md:115)
   
   **Old:** Store `zero = (step, pushed, ob["requested"])`, then reject if `not zero[1] + tol <= ob["requested"]`.
   
   **New:** Initialize `zeros = []` and append `(step, pushed)` at the existing assignment. At the first positive, replace the current zero checks with:
   
   ```python
   zero = next((z for z in reversed(zeros) if z[1] + tol <= ob["requested"]), None)
   if zero is None:
       return unresolved("no qualifying zero count precedes the first public request")
   ```

2. **Harm: admit an ineligible star. A later verified zero is ignored.** `runner19.py` lines 652–691 return `eligible` from the first valid positive even if a later committed round contains a verified zero pair. I reproduced `zero → positive → zero` returning `eligible`. The normal count command stops scheduling a sector after its first positive, but the eligibility reader accepts a committed sequence containing all three. The amendment explicitly makes that contradiction unresolved. [Runner](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:652) · [Pool amendment](/C:/Projetos/refute/docs/plans/v0.5.19-pool-rule-amendment-1.md:124)
   
   **Old:** `for r in rounds:` followed by an immediate eligible return in the positive branch.
   
   **New:** Use `for i, r in enumerate(rounds):` and insert this before that return. The first positive still identifies the round.
   
   ```python
   for later in rounds[i + 1 :]:
       later_ob = observation(later.get("queries") or [], sector)
       if later_ob is not None and later_ob["public"] == later_ob["any"] == 0:
           return unresolved(f"{later['step']}: a zero count after the positive count of {step}")
   ```

3. **Harm: change a recorded outcome. A missing pre-lock zero is recorded as a disqualification.** `runner19.py` lines 645–648 return `not eligible` when the pre-lock evidence is missing or unverifiable. §3 requires `unresolved`, and the synthetic test currently expects the different label. [Runner](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:645) · [Test](/C:/Projetos/refute/tests/test_v0519_runner.py:331)
   
   **Old:** `return out | {"state": "not eligible", "why": f"no pre-lock zero count: {zero_why}"}`
   
   **New:** `return unresolved(f"no checked pre-lock zero count: {zero_why}")`
   
   In `build_protocol.py`, replace “Listed in the locked index, or no checked pre-lock zero: **not eligible**.” with “Listed in the locked index: **not eligible**. No checked pre-lock zero: **unresolved**.” Update the test expectation and regenerate the draft.

4. **Harm: lose a record. Failed responses can lose bytes that were received.** `tap_get` and `capture` discard the bytes and hash of a complete malformed TAP answer. I reproduced a 25-byte HTTP 200 reply recorded only as a byte count and failure reason. The CAOM path also loses earlier bytes if `resp.read()` consumes part of the response and then raises a timeout without `.partial`. Both paths conflict with the raw-response retention in §3. [TAP transfer](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:418) · [Capture](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:301) · [CAOM transfer](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:508)
   
   **TAP old:** Hash `data` only, with response bytes returned only for a successful parse.
   
   **TAP new:** In `tap_get`, replace `out["inbound"] = len(buf)` with `out.update(inbound=len(buf), response_bytes=bytes(buf))`. Read the HTTP-error body into `buf` and append any byte-valued `.partial` on a failed read. In `capture`, use `raw = r.get("response_bytes", data)` for the attempt hash. When `response_bytes` is present, add `att["response_base64"] = base64.b64encode(raw).decode("ascii")`. Keep `data` as the acceptance gate.
   
   **CAOM old:** Use `resp.read()` and `exc.read()` for the whole body, then rely on `.partial` from the exception.
   
   **CAOM new:** Read both bodies in `CHUNK`-sized `read1` calls into a `bytearray`. On a read failure, retain the accumulated bytes plus any byte-valued `.partial`, and record the failure in `why`. Pass those bytes through the existing text/base64 and SHA-256 code. Parse a count only when `why is None`.

5. **Harm: change a recorded outcome. TAP validation can abort on a malformed count and reject a valid length.** At `runner19.py` lines 368–383, a 5,000-digit ASCII count passes the regex and raises `ValueError` before the protected conversion. At lines 432–433, a declared length with a leading zero fails even when it equals the length received. Both paths reproduced offline. [Parser](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:366) · [Length check](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:429)
   
   **Old:** `n, nd = int(cells[0]), int(cells[1])`
   
   **New:**
   
   ```python
   try:
       n, nd = int(cells[0]), int(cells[1])
   except ValueError:
       return None
   ```
   
   **Old:** `out["declared"] != str(len(buf))`
   
   **New:** `not ASCII_DIGITS.fullmatch(out["declared"]) or (out["declared"].lstrip("0") or "0") != str(len(buf))`
   
   Keep the existing `is not None` condition. Change the padded-length test to expect success.

6. **Harm: change a recorded outcome. The draft can bind different charter bytes from the review.** Replace `d4e60f497fb38e61e30bb86d79b587f36d639985bab6be93c2cd9aa0c0570fe9` at draft lines 79 and 108 with `0c22841689689241d5a77ff3f5e879d70df48ced8caa43c134321e984b4a5ee4`, the hash at this checkout. Regenerate from the final charter amendment after the other edits and check both draft references against the manifest. [Draft §1e](/C:/Projetos/refute/docs/validation/v0.5.19/lock/protocol-draft.md:79) · [Draft hash table](/C:/Projetos/refute/docs/validation/v0.5.19/lock/protocol-draft.md:108)

## Non-blocking findings

- **Pool amendment §4.3–4.4.** Replace “is expected and is no contradiction” with “can occur and does not by itself contradict the bracket.” Replace the sentence beginning “A sector released within about two days” with “A sector first visible after the lock can carry an earliest `t_obs_release` at or before the push and is then unresolved. The historical controls do not bound how long after the push this can happen.” Sync the same text into the reviewer copy. [Pool amendment §4](/C:/Projetos/refute/docs/plans/v0.5.19-pool-rule-amendment-1.md:161)
- **Draft §10.** Replace “The interval between the pre-lock zero count and the lock is bounded by a qualifying post-lock zero count” with “A qualifying post-lock zero supplies the bracket’s lower boundary. Using it to rule out earlier visibility assumes monotonic visibility, as declared in pool rule amendment 1 §4.1.” [Draft §10](/C:/Projetos/refute/docs/validation/v0.5.19/lock/protocol-draft.md:269)
- **Charter amendment.** Replace “its §3 replaces lines 33 to 36” with “the replacement block quoted in its §3 replaces lines 33 to 36”. Replace “every number” with “every measurement number” so the budget change is explicit. [Charter amendment](/C:/Projetos/refute/docs/plans/v0.5.19-charter-amendment-1.md:13)
- **Blind copy §2.** Replace “and no stated release date of the light curves” with “and the recorded parser did not extract a public release date.” This distinguishes the parser result from an independent reading of the PDF. The evidence record can stay. [Reviewer copy](/C:/Projetos/refute/docs/plans/v0.5.19-amendment-review/amendment-blind.md:73)

Verification was read-only and offline. I checked the package and exercised the reported edge cases with in-memory inputs. I did not rerun the full suite.

