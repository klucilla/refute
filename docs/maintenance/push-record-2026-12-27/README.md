# When each commit reached GitHub, and how to check it

**Why.** Before Refute tests a claim, it writes a *lock*: a file with the SHA-256 of the claim, of the test plan
and of the code that will judge it ([format](../../lock-format.md)). A lock means something only if it left the
author's computer before the results. The dates inside git cannot show that: the author's computer writes them.
The time at which GitHub received the commit can, because the project cannot set it.

Refute's programs take that time from the CI run (the automatic tests that GitHub starts at a push), and GitHub
deletes those runs after 90 days ([the copy of them](../ci-runs-2026-12-26/README.md)). This folder adds a second
record of the same pushes, one that a person can check: the repository's
[activity view](https://docs.github.com/en/repositories/viewing-activity-and-data-for-your-repository/using-the-activity-view-to-see-changes-to-a-repository)
(page read on 2026-12-27). Each entry has the time of a push, of a merge, or
of the creation or deletion of a branch; the branch; and the commit that it pointed to before and
after (only zeros: the branch did not exist).

**See it on GitHub, without an account:** <https://github.com/klucilla/refute/activity>. The list of
[force pushes](https://github.com/klucilla/refute/activity?activity_type=force_push), which replace
published commits, was empty on 2026-12-27, for every branch.

**What is here,** read from the GitHub API on 2026-12-27, up to the push of 2026-12-27T00:46:41Z:

| File | Rows | What |
|---|---|---|
| `pushes.csv` | 1,416 | every entry of the record, without the name of who made the push |
| `locks.csv` | 11 | each commit on `main` that wrote the lock of a claim: when it was pushed, its CI run, the day from which GitHub may delete that run, and the first commit with an output of a run under that lock |
| `push_record.py` | | the program that made both, and the checks below |
| `SHA256SUMS` | | the SHA-256 of the three files above |

**In the ten locks that have an output, the lock was at GitHub first,** by 20 minutes to 9.6 hours. The
eleventh, of v0.5.29, has no output here: its phase was still open. An output is a measurement or a verdict. A
random draw is not counted: those of v0.4 (`a5008cc`) and v0.5.6 (`185fd91`) also came after their lock. The
first output of each lock was picked by hand from the git history, and its commit is in the table, so anyone can
look for an earlier one.

**The checks** need Python 3.12 or later, `git` and a full clone. Use `python3`, or `uv run python`, if
`python` is not found.

```
python docs/maintenance/push-record-2026-12-27/push_record.py compare
python docs/maintenance/push-record-2026-12-27/push_record.py check
```

`compare` reads GitHub's record again, without an account. It stops if one of the 1,416 entries is not the
same there, or if GitHub has one of this period that is not here. **This is the one that counts:** without it,
everything here comes from the project. It makes one request for each 100 entries (15 on 2026-12-27), and GitHub
takes 60 an hour from a reader without an account.

`check` needs no network. It shows that this copy, the git history and the copy of the CI runs agree:

- `main` has 928 entries. Each one starts at the commit where the one before it ended, and only adds
  commits. So no published commit of `main` was removed or replaced. A later commit can still change a
  file, but each of the 11 lock files was written once and never changed.
- Each of the 865 runs of `ci.yml` that a push started has its push here, 1 to 1,108 seconds before it, and
  half of them within 2 seconds. 63 pushes to `main` have no run in that copy: 61 of 2026-11-24 or before, and
  the last 2, which came after it was made. None of the 63 wrote a lock.

To see when a commit reached `main`, here the lock, the random draw of the targets and the verdict of
[the locked claim of v0.5.6](../../showcase/v0.5.6.md):

```
python docs/maintenance/push-record-2026-12-27/push_record.py when fdd87e7 185fd91 57c4160
fdd87e75d94fb7bbc49767764a5f247e09d065ca  2026-11-22T23:56:18Z
185fd9140b8c451e4e6ecfa4d294bcb720be85ff  2026-11-23T01:03:16Z
57c4160fc8dd0e52eb60dbf887c4ddd7ca4b596c  2026-11-23T04:14:16Z
```

That page gives 23:56:20Z for the lock: the time of its CI run, 2 seconds after the push.

**What it does not show.**

- When the project read any data, or first knew a result. That is only in the project's own records.
- That other people could read the lock on that day. The repository was private when v0.1.0 was released, on
  2026-10-07 ([the record](../../../calibration/results/20261007T221214Z-5701c54c/RUNS.md)), after the lock of v0.1
  and its result were pushed.
- A lock that was made and never pushed. There was one, the first lock of v0.4
  ([its review](../../gates/v0.4-review.md) names it).
- Tags: they are not in this record.

**How long GitHub keeps it** is not said in the pages read. On 2026-12-27 the record of four older
public repositories (`cli/cli`, `python/cpython`, `astropy/astropy`, `lightkurve/lightkurve`) went back
to March 2023. That is an observation, not a promise, and it is the reason for this copy.

**What it does not replace.** The programs of Refute that check an order of publication ask GitHub for the
CI run, and do not read this folder. When that run is gone, they stop or report a problem. That does not
mean that the order was wrong. For the draw of v0.5.6, `verify_part_b_draw.py --offline` leaves that question
out, and the time of the lock is in `locks.csv`.

No verdict, lock or recorded result depends on this folder or changes with it.
