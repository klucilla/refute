# v0.5.17 errata log

Append-only (Process diet 2, item 5): each entry is dated and gives the source commit, the
correction and its impact. Working exploratory reports are corrected in place with an entry here;
approved, published, locked or hashed records get a separate dated correction file instead.

## 2026-12-02: the D1 record, revision 2

- **Source commit:** `7a503017083c4a919aab1bdeeae08c27efe5786c` (revision 1, not approved,
  published, locked or hashed; no binding run).
- **Correction:** `docs/validation/v0.5.17/d1/d1-record.md` rewritten in place as revision 2 with
  the tools, applying Codex round 1's seven blocking items ([codex-r1/](d1/codex-r1/README.md)).
  The S1 attainment rule becomes the declared floor reading, chosen with the toy-1 self-test's
  ratios known; it goes to Codex round 2 before any binding run.
- **Impact:** none on any recorded value: only `selftest-toy-1` (self-test streams, no record)
  and `seeds-1` ran. The toy-1 label is retired; its offset seeds are listed as used.
