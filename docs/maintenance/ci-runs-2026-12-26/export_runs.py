"""Copy what GitHub deletes after 90 days: this repository's workflow runs and the jobs of its CI.

    python export_runs.py <folder> [<raw folder>]

Read only: it sends GET requests through the GitHub command line (``gh``), about 1,300 of them. It
writes ``runs.csv`` (every run) and ``jobs.csv`` (every job, of every attempt, of the finished runs
of ``ci.yml``), without the name or the e-mail address of a person. With a second folder it also
keeps there the whole answers of GitHub. Those do hold user names: never publish that folder.
"""

import csv
import datetime as dt
import gzip
import io
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = "klucilla/refute"
FIRST_DAY = dt.date(2026, 10, 7)  # the day the repository was created
CI = ".github/workflows/ci.yml"
RUN = "id path run_number run_attempt event repository head_repository head_branch head_sha".split()
RUN += "status conclusion created_at run_started_at updated_at".split()
JOB = "run_id run_attempt id name status conclusion started_at completed_at".split()


def get(path: str) -> dict:
    for wait in (0, 5, 20, 60):
        time.sleep(wait)
        out = subprocess.run(["gh", "api", "-X", "GET", path], capture_output=True, check=False)
        if out.returncode == 0:
            return json.loads(out.stdout.decode("utf-8"))
    raise SystemExit(f"{path}: {out.stderr.decode('utf-8', 'replace')[:300]}")


def pages(path: str, key: str) -> list[dict]:
    """Every page of a listing; a listing that does not reach its own total is refused."""
    rows, page = [], 1
    while True:
        data = get(f"{path}&per_page=100&page={page}")
        rows += data[key]
        if len(rows) >= data["total_count"] or not data[key]:
            break
        page += 1
    if len(rows) != data["total_count"]:
        raise SystemExit(f"{path}: read {len(rows)} of {data['total_count']}")
    return rows


def runs_of(day: dt.date) -> list[dict]:
    """One day at a time: a filtered listing stops at 1,000 results."""
    return pages(f"repos/{REPO}/actions/runs?created={day}..{day}", "workflow_runs")


def jobs_of(run_id: int) -> list[dict]:
    return pages(f"repos/{REPO}/actions/runs/{run_id}/jobs?filter=all", "jobs")


def table(rows: list[dict], columns: list[str]) -> str:
    def cell(value):
        return value.get("full_name") if isinstance(value, dict) else value  # a repository

    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(columns)
    writer.writerows([cell(r.get(c)) for c in columns] for r in rows)
    return out.getvalue()


def main() -> None:
    folder = Path(sys.argv[1])
    start = dt.datetime.now(dt.UTC)
    days = [FIRST_DAY + dt.timedelta(n) for n in range((start.date() - FIRST_DAY).days + 1)]
    with ThreadPoolExecutor(10) as pool:
        runs = [r for day in pool.map(runs_of, days) for r in day]
        runs.sort(key=lambda r: (r["created_at"], r["id"]))
        done = [r["id"] for r in runs if r["path"].startswith(CI) and r["status"] == "completed"]
        by_run = pool.map(jobs_of, done)
        jobs = [j for of_run in by_run for j in sorted(of_run, key=lambda j: j["id"])]
    for name, rows, columns in (("runs", runs, RUN), ("jobs", jobs, JOB)):
        (folder / f"{name}.csv").write_text(table(rows, columns), "utf-8", newline="\n")
        if len(sys.argv) > 2:
            with gzip.open(Path(sys.argv[2]) / f"{name}.jsonl.gz", "wt", encoding="utf-8") as raw:
                raw.writelines(json.dumps(r, sort_keys=True) + "\n" for r in rows)
    end = dt.datetime.now(dt.UTC)
    print(f"{len(runs)} runs, {len(jobs)} jobs of {len(done)} finished runs of {CI}")
    print(f"read from {start:%Y-%m-%dT%H:%M:%SZ} to {end:%Y-%m-%dT%H:%M:%SZ}")


if __name__ == "__main__":
    main()
