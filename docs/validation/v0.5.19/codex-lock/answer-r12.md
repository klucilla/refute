VERDICT: NOT_APPROVABLE

**Q1: NO.** Round-11 findings 1, 2, 3, 5 and 6 are resolved. Finding 4 preserves malformed TAP responses and partial CAOM reads on the tested paths, but two transfer paths still fail. A truncated CAOM response can now count as verified, and a TAP HTTP-error body can still lose bytes. I reproduced both offline.

**Q2: YES.** The package remains blind and complete for review of the two texts. I verified all 17 exported files, including the prompt and manifest, against `9a5979c5`. The old-rule quotation and shared blocks match byte for byte. The charter amendment identifies the exact replacement paragraph, preserves the measurement rules, and leaves adoption to the maintainer after the blind review. Its hash matches the manifest and both references in the draft protocol. [Manifest](/C:/Projetos/refute/docs/plans/v0.5.19-amendment-review/MANIFEST.json:14) · [Charter amendment](/C:/Projetos/refute/docs/plans/v0.5.19-charter-amendment-1.md:11) · [Draft protocol](/C:/Projetos/refute/docs/validation/v0.5.19/lock/protocol-draft.md:79)

**Q3: No separate blocker.** The package and adoption procedure are sound. The two runner findings below determine the combined verdict.

## Blocking findings

1. **Harm: change a recorded outcome. A truncated CAOM response can become a verified count.** `runner19.py` lines 538–562 changed the body read from `HTTPResponse.read()` to repeated `read1()` calls. `read1()` can return EOF before the declared length is satisfied. With a real `HTTPResponse` fed from memory, a valid 44-byte `COMPLETE` zero-count body claiming 54 bytes passed `count_of_query` as `0`. The old read raised `IncompleteRead`. [Runner](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:538)

   **Old:** Return `bytes(buf)` after the read loop reaches EOF.

   **New:** Before the first read, save `expected = getattr(resp, "length", None)`. Replace the final return with:

   ```python
   if expected is not None and len(buf) != expected:
       raise BodyReadError("incomplete response body", bytes(buf))
   return bytes(buf)
   ```

   The existing error path then retains the bytes and digest while leaving the count unset. Add a regression using a real `HTTPResponse` whose declared length exceeds an otherwise valid count body.

2. **Harm: lose a record. The TAP HTTP-error path still uses a single read.** `runner19.py` lines 437–446 call `exc.read(bound + 1)`. If that read consumes a prefix and then times out without an exception `.partial`, the prefix never reaches `buf`. I reproduced the attempt recording an empty body. The new test covers a complete HTTP-error body, while the partial-body tests exercise the ordinary response path. [Runner](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:437) · [Tests](/C:/Projetos/refute/tests/test_v0519_runner.py:548)

   **Old:** `buf += exc.read(bound + 1)`

   **New:** `read_into(exc)`. Extract the existing bounded, deadline-checked loop from the successful response branch into a local `read_into(response)` function that appends each chunk directly to the shared `buf`. Replace that branch’s inline loop with `read_into(resp)`. Keep `keep_partial(exc2)` in the HTTP-error handler. Add a test where the HTTP-error body yields one chunk and then raises `TimeoutError` without `.partial`. Assert that the attempt retains the first chunk and its digest.

## Non-blocking findings

- **Clarify the TAP byte bound.** In the generator at lines 447–449, replace “`tap_get` reads the body to its end within the transfer deadline and at most 100,000 bytes” with “`tap_get` reads within the transfer deadline. It accepts bodies up to 100,000 bytes and retains up to 100,001 bytes per attempt to record overflow.” [Generator](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/build_protocol.py:447)

Review was read-only and offline. I ran the package check and targeted in-memory reproductions. The full 164-test run was reported by the maintainer.

