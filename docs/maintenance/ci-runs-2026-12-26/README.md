# A copy of the CI runs, saved before GitHub deletes them

**Why.** To show that a lock was at GitHub before its results, Refute uses the time at which GitHub
started the CI run of the push (`created_at`). GitHub sets that time, not the project.
In a public repository, GitHub now keeps workflow runs, checks and statuses for 90 days at most, and does
not restore what it deletes ([GitHub changelog](https://blog.github.com/changelog/2026-07-17-actions-retention-will-cover-checks-workflow-runs-and-statuses/),
read on 2026-12-26; in force since 2026-10-01). The first run of this repository is of 2026-10-07, so
the oldest ones may disappear from 2027-01-05 on.

**What is here,** read from the GitHub API on 2026-12-26, from 14:01 to 14:03 UTC:

| File | Rows | What |
|---|---|---|
| `runs.csv` | 1,570 | every workflow run from 2026-10-07T21:49:38Z to 2026-12-26T13:24:32Z |
| `jobs.csv` | 19,296 | the jobs, of every attempt, of the 1,188 finished runs of `ci.yml` |
| `export_runs.py` | | the program that made the two tables |
| `SHA256SUMS` | | the SHA-256 of the three files above |

Nothing was missing on that day: GitHub numbers the runs of each workflow from 1, and `run_number` has
no gap in any of them. One run of `ci.yml` had not finished, so its jobs are not here.
Two runs were cancelled before any job started, so they have no row in `jobs.csv`. The tables do not say who
started a run or wrote a commit.

**How to use it.** Look up a commit in `head_sha`, with `event` equal to `push` and `path` equal to
`.github/workflows/ci.yml`; `created_at` is the time that counts. `run_started_at` is not: it changes when
a run is started again.

**What it is worth.** This copy was made by the project itself, so it is weaker evidence than GitHub's
own record. While a run is still on GitHub, anyone can compare the two:

```
gh api repos/klucilla/refute/actions/runs/<id> --jq .created_at
```

After that, this folder only shows what the project had copied when the folder was committed. The
programs of Refute that check an order of publication still ask GitHub, and they do not read this copy.
Runs newer than the last one here need a new copy, in a new folder, within 90 days.

GitHub has a second public record of the same pushes, which does not depend on the runs:
[how to check it](../push-record-2026-12-27/README.md).

No verdict, lock or recorded result depends on this folder or changes with it.
