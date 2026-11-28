# v0.5.13 charter: amendment 5 (proposed, 2026-11-27): gh calls charged by measured bytes

> **PROPOSED, not approved.** Written under the maintainer's decision Y3 (#218, block Y, comment
> 7230860569), and revised once after Codex's round (verdict REFUTED; its five findings are applied
> below).
> - **How it is approved:** the maintainer approves the exact text by its SHA-256 in #218, and
>   authorizes the calibration of section 3 explicitly. Until then, the current rule and the 3 GB
>   ceiling stay in force.
> - **Proposed place:** `docs/plans/v0.5.13-charter-amendment-5-gh-bytes.md`.
> - **What it amends:** the charter approved at `04402e7a4cae71fd7bab8a7157dd38a36a4d2e60`, with
>   amendments 1 to 4. None of them is edited.
>
> **Labels:** `exploratory`, `method_status: not_validated`.

## 1. The change

**What the charter says now.** Its section 9 sets **3 GB** for "all phase-local inbound bytes from
authorized network units", and section 8 charges "a conservative upper estimate when exact cost is
unavailable". The meter (`tools/launch_v1.py`, lines 455 to 462, used by `launch_v4.py`) charges a
network unit:
- the bytes written to `out/transfer.json` (`inbound_bytes`, `basis`);
- otherwise, its unit file's `inbound_estimate_bytes`.

Every `gh` unit declares 5,000,000 bytes, so each call is charged 5 MB, whatever it received.

**This amendment** charges each `gh` call by the inbound bytes that an independent ingress meter
measures, once that meter has passed the calibration of section 3. Until then, and whenever the
measurement fails, the declared estimate applies.

**Nothing else changes:**
- the 3 GB ceiling, the targets and the stops;
- the units `push` and `codex`, which keep their declared estimates. Phase-local reviewer traffic
  stays charged to the ceiling, and remote reviewer costs are reported separately in their
  recorded units (charter, section 9).

## 2. The measurement

**What is charged.** All inbound IP bytes attributable to the unit, measured at an independently
metered ingress, including:
- protocol overhead;
- redirects, retries and partial transfers.

**Coverage.** The measurement covers every process or service that can receive on the unit's
behalf, not only the unit's job object.

**When it is written.** The launcher writes `out/transfer.json` only after the metered scope closes.
It holds only byte counts and their basis.

**What is diagnostic only:** the job object's I/O counters (`read_bytes`, recorded by
`docs/validation/v0.5.12/tools/jobrun.py`) and the size of gh's output.
- Microsoft documents `GetProcessIoCounters` as "accounting information for all I/O operations
  performed by the specified process"
  (https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-getprocessiocounters, read
  2026-11-27).
- It documents `ReadTransferCount` as "The number of bytes read"
  (https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-io_counters, read
  2026-11-27).
- Neither page states that socket I/O is included.

**Reservation and fallback:**
- **Before each launch,** the unit reserves a conservative upper bound for the full attempt,
  including partial transfers and retries. The declared estimate serves until the calibration
  supports another.
- **If the telemetry is missing, invalid or incomplete,** including an interruption after the
  start, the unit is charged the greater of that bound and the observed bytes.
- **If no defensible bound exists,** the launch is withheld, or the reconciliation stops, as
  applicable.

**Secrets:**
- `GH_DEBUG` and `DEBUG` are removed from the child's environment. Their "api" mode logs HTTP
  traffic (https://cli.github.com/manual/gh_help_environment, read 2026-11-27).
- Credentials stay out of arguments, URLs and the journal's environment fields.
- Authorization headers, HTTP traces and calibration bodies are never kept in a retained artifact.

**The meter that is needed does not exist yet.** The project has no independent ingress meter
today. Building one, for example an attributable per-process network trace, is part of this
amendment's work, with its own unit and tests, and is subject to the dependency rules if it needs
a new tool.

## 3. The calibration, before any charge by this method

**One named unit,** committed before its run, executed once after the maintainer's explicit
authorization:
- **The fixture:** the same `gh` build, run against an approved, controlled HTTPS fixture with two
  known nonzero body sizes, identity encoding, and its output discarded.
- **The criterion for each size:**
  - the ingress meter's count in each receive window equals the independently traced
    socket-receive bytes;
  - in that window, no other chargeable I/O is verified.
- **A control:** a matched memory-only run must show zero socket bytes and zero counter change
  while the body is handled.
- **Any ambiguous window** makes the calibration INCONCLUSIVE.

**What a pass allows:**
- **The scope:** it applies only to the receive path tested.
- **If the calibration fails or is inconclusive,** `gh` units keep their declared estimate.

## 4. The results known when this was written

Codex's recount in its read-only round, through journal line 2233; it was not recomputed by the
agent:
- **The total charged:** 1,988,099,374 bytes.
- **The declared estimates:**
  - 228 `gh` rows at 5 MB;
  - 14 `codex` rows at 50 MB;
  - 67 rows at 2 MB: 57 `push`, nine `gh` and one `make-tag`;
  - three `ci-evidence` rows at 3 MB.
- **Recorded response bodies:** 4,022,730 bytes in all.
- **The rest:** order-proof estimates added 676,644 bytes, and outside-meter charges added 400,000
  bytes.
- **The journal:** it records `read_bytes` for the `gh` rows and does not record `other_bytes`.

**What this amendment does not do:**
- **No recharge of the past:** past calls stay charged at their declared estimate. A recount, after
  a passing calibration, would be a separate decision of the maintainer.
- **No change** to a verdict, a target or a stop.

## 5. Its cost

- **An ingress meter:** to build and test (offline unit tests).
- **The calibration:** a controlled fixture and two runs, plus a control.
- **Review:** one Codex round on the result, if the maintainer asks for it.
- **The alternative,** if this cost is not worth it: keep the declared estimates and watch the
  ceiling.
