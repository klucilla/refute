# 2026-12-16: two red CI runs on `main`, their causes and fixes

No phase is open. Nothing in `src/`, `calibration/`, `ROADMAP.md`, `tests/conftest.py`, `.github/` or the dependencies changes.

## 1. Run 49933988499 (`8077cf48`), Linux and Windows: a world in pytest's temporary folder

- **Failure:** four cases of `tests/test_v0526_regressions.py` (`test_g2_*[v0.5.26]`, `test_g3_*[v0.5.26-*]`) failed with
  `refused: …/pytest-0/world2 is not a .cache/test-<name>/<uuid> folder`, on `windows-2025` and `ubuntu-24.04`.
- **Cause:** commit `ab6c93c1` made `remove_inside()` of `tests/test_v0526_run.py` refuse any root outside `.cache/test-*`, and moved every `World` of that file there. The
  module fixture `world` of `tests/test_v0526_regressions.py` built its own `World` from `tmp_path_factory.mktemp("world")`, in pytest's default temporary folder, so the
  v0.5.26 world refused to clean itself. That file was not among the tests run locally before the push (only `tests/test_v0526_run.py` was); the refusal did what it was made
  for. A search of `tests/` (`git grep -n "World("`) finds no other world of v0.5.26 built outside `cache_test_dir()`; `tests/test_v0526_freeze_findings.py` takes its worlds
  from the fixtures of `tests/test_v0526_run.py`.
- **Fix:** that fixture now builds the world in `cache_test_dir("v0526-regressions", request)`. The refusal of any other root is kept.
- **Evidence:** the dated addendum of [the B1 correction](../validation/v0.5.26/correction-2026-12-16-b1.md), with the JUnit counts before and after, pytest's temporary folder
  put outside the project (`--basetemp`) as in CI.

## 2. Run 49929965264 (`54dbcbdb`), Windows: the runner image changed

- **Failure:** `tests/test_vm_jea_integration.py::test_the_discovery_set_is_exactly_the_folders_the_session_searches`, job `windows-2025 / Python 3.13.16 / rest`
  (153890793133): the discovery set the registration computes held `c:\windows\system32\windowspowershell\modules`, which the session did not search
  (`not_searched_by_the_session`); `missing_from_computed` was empty.
- **Cause: the runner image, not the code.** No commit from `6160b5c8` to `8077cf48` touches `tests/test_vm_jea_integration.py`, `tests/vm/`, `scripts/vm/` or `.github/`.
  The same test passed on the same code on the earlier image and failed on the new one:

  | Run | Commit | Job | Image (`windows-2025-vs2026`) | Test |
  |---|---|---|---|---|
  | 49422983286 (last full green push run) | `6160b5c8` | 152128103501 | 20261207.335.1 | passed |
  | 49929965264 | `54dbcbdb` | 153890793133 | 20261213.340.1 | failed |
  | 49933988499 | `8077cf48` | 153904726057 | 20261207.335.1 | passed |

  On 20261213.340.1 the virtual account's module path has no relative entry (`relative_entry_control`: "no relative entry"), so the session no longer searches
  `WindowsPowerShell\Modules` resolved against `%SystemRoot%\system32`; `Get-RefuteJeaDiscoveryRoots` (`scripts/vm/RefuteRegistration.Core.ps1`) still adds that folder to the set
  it checks, as written. On 20261207.335.1 the entry is there and the two sets are equal.
- **Source:** the image's release notes, <https://github.com/actions/runner-images/releases/tag/win25-vs2026/20261213.340> (read 2026-12-16), against those of the earlier image,
  <https://github.com/actions/runner-images/releases/tag/win25-vs2026/20261207.335> (read 2026-12-16). Excerpts: "Image Version: 20261213.340.1" and "OS Version: 10.0.26100 Build
  34034", against "OS Version: 10.0.26100 Build 33828". The notes name no change of the module path or of the virtual account's profile; the cause rests on the comparison
  above, the same test code on the two images.
- **Fix (a `free` path, `tests/test_vm_jea_integration.py`; no guarded path is touched):** the test keeps the security invariant, every folder a session searches is in the set
  whose writers the registration checks, and keeps equality when the session has a relative entry. When it has none, the only folder the computed set may hold beyond the
  session's is that fixed one, which stays checked (`discovery_problems`). Six synthetic cases that run everywhere show that both images pass and that each drift still fails
  (a folder searched but not checked, a relative entry resolved elsewhere, an unknown extra folder, the fixed folder left out).
