# Before and after, from JUnit XML

- **before**: commit `1bec8b497b264e9915a65c5420b7ca86769277cc`, `junit-before2.xml`, SHA-256 `9b2485b41f8e62f270bf0e9a987b3575612142cf565fd56170d3c2b7d1f164c6`: 277 cases, {'passed': 181, 'failure': 96}
- **after**: commit `f47373c06b466c8fe839b2e9f5f25860096da830`, `junit-final1.xml`, SHA-256 `fd148c646f6a9dddc6e411584e71eeede3b7acc28bc74218c1b6daae9ad7f54b`: 731 cases, {'passed': 731}

Before: the fix commit's two changed test files on a clone of the reviewed commit. After: those two and four more files, on the fix commit, clean tree. Windows, Python 3.13.16. No case was skipped in either.

| Finding | Cases | Failed before | Passed after |
|---|---|---|---|
| F1 | 12 | 7 | 12 |
| F2 | 27 | 10 | 27 |
| F3 | 2 | 2 | 2 |
| F4 | 19 | 19 | 19 |
| F5 | 17 | 9 | 17 |
| F6 | 12 | 8 | 12 |
| F7 | 25 | 8 | 25 |
| F8 | 4 | 4 | 4 |
| F9 | 2 | 2 | 2 |
| F10 | 14 | 8 | 14 |
| F11 | 2 | 2 | 2 |
| F12 | 11 | 11 | 11 |
| F13 | 3 | 3 | 3 |

A case that passed before is a control: what had to stay as it was. In F10, five of the six keys that are not strings were refused before too, with another message; the case that shows the change is the binary key, with the two `!!value` cases.

Failed before and not counted as proof of a finding:

- `test_every_entry_point_runs_as_a_program_from_the_clone`: AssertionError: { "e4_checked": false, "files_equal_to_the_lock": 23, "frozen_commit": "b31eebcc36dcebb13d30f155535ef99a9c30639e",
- `test_e4_then_the_run_and_nothing_of_the_result_in_public`: KeyError: 'inputs_expected_sha256'
- `test_the_real_log_is_one_the_verifier_can_read`: AttributeError: module 'bundle' has no attribute 'log_entries'
