**DECIDE-V0524-R1: v0.5.24, decisions after lock-spec round 1 (#218)**

Codex's lock-spec round 1 (thread `01a2621c-db16-75d0-a96b-de4e7968cf65`, on `72e6b547`) returned `NOT APPROVABLE` with twelve blocking findings, recorded at `0e6d6411` (`docs/plans/v0.5.24-lock-spec-review/r1-answer.md`). Two rounds remain. B1, most of B2, and B3 to B12 (except the rerun of B8) are handled by the agent in round 2 without a decision. Two points are decided here.

**What Windows offers without elevation** (Microsoft Learn, read 2026-12-10):
- the job time limit counts user-mode time only, and the system checks it periodically (https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_basic_limit_information);
- a job's write-bytes limit is a notification only: "Processes in the job continue to run" (https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_notification_limit_information);
- the job I/O rate control is "not supported" from Windows 10, version 1607 (https://learn.microsoft.com/en-us/windows/win32/api/jobapi2/nf-jobapi2-setioratecontrolinformationjobobject).

**Handled by the agent in round 2 (no decision needed).**
- **B1, CPU:** a second, independent wall-clock cutoff. A guard process, started before the job and holding its own handle to it, ends the job at the deadline whatever the launcher does. On one CPU, the job's user plus kernel time is at most its wall time, so the bound is the deadline plus a measured termination time, reserved before the start. The test disables the launcher's own kill and uses a child that spends kernel time.
- **B2, the launcher's own writes:** the reservation is held through `effective.json` and the Drive copy with its manifest; the record allowance is checked against the written sizes; a copy is refused by its size before it is written; free space is checked on every destination drive.

**1. A transient write by the job (B2's open point).** No mechanism available without elevation stops a job's writes at a byte limit. I decide option **(a), detection with a bound by construction**:
- the frozen entry points write only named files of bounded size, which a static test checks;
- the operating system's count of bytes the job wrote, temporary files included, is recorded in the after-entry and counted against the cap: the larger of the reservation, the folder's bytes and the bytes written;
- any excess is a stop.

Options (b) a fixed-size volume, (c) a charter amendment and (d) path 8b now are not chosen. Round 2 may cite this decision as taken. **Approved.**

**2. The named rerun of the page check (B8).** The page test matches the excerpt as a substring, so a printed number may continue past the excerpt's end. From the manifest alone, 11 of 54 excerpts begin or end on a digit (C1-03, C1-10, C1-11, C1-13, C1-21, C1-31, C1-33, C1-42, C1-47, C1-50, C1-51); only those depend on the page for this point.
- **Reason:** B8; check-2 marked all 54 `unchanged` under the substring test.
- **Procedure:**
  - after the fix (a digit may neither precede nor follow the matched excerpt on the page) and its regression test are committed, the revalidation step runs **once** through the launcher as `check-3`, with the same inputs and the same pinned page text;
  - its CSV is written as a new file (`revalidation/revalidation-check3.csv`), and check-2's records stay as they are;
  - criterion 1 is assessed on check-3;
  - a row that changes from `unchanged` is a result reported as it is: no new excerpt, and no further run without a new approval.
- **Cap:** one check (3 of 6 used after it), within the CPU and disk caps.

I approve this rerun, once, under this procedure. **Approved.**