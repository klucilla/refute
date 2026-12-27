"""GitHub's own record of the pushes of this repository: a copy, and checks of it.

    python push_record.py check           compares the copy with git and the copy of the CI runs
    python push_record.py when COMMIT...  says when each commit first reached GitHub's `main`
    python push_record.py compare         reads GitHub's record again and compares the copy with it
    python push_record.py export          reads GitHub's record and writes the files of this folder

Run it inside a full clone. `check` and `when` need no network. `compare` and `export` read a public
address, without an account. Only `export` writes."""

import csv
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
RUNS = HERE.parent / "ci-runs-2026-12-26" / "runs.csv"
ADDRESS = "https://api.github.com/repos/klucilla/refute/activity?per_page=100&direction=asc"
MAIN, CI = "refs/heads/main", ".github/workflows/ci.yml"
FIELDS = ["id", "timestamp", "type", "ref", "before", "after"]
LATEST_RUN = 3600  # seconds from a push to its CI run; more than that is not believed

# The first commit with an output of a run under each lock, picked by hand from the git history.
# v0.5.29 has none: its phase was still open on the day of the copy.
V03 = "calibration/v0.3/main/claims/{}/claim/claim.lock.json"
FIRST_OUTPUT = {
    "calibration/self_claim.lock.json": "c41139baeef9d9951be9d238294517da5c39be21",
    "calibration/v0.2/self_claim.lock.json": "fe2718c17cae9e1e5eecaabf09d5b8c2b27c0890",
    V03.format("2302.12465"): "ca2b7f1aae647c51866a79c6b94cdada544b3aff",
    V03.format("2305.19518"): "48682b784e120a221aebfd949abafe7e796d233b",
    V03.format("2309.15704"): "4d0e9c20c7058a5c1662824302f4184b6279f9c6",
    V03.format("2407.11735"): "ec293098ccc2170e98ac94e4a7df1ff75abe37fc",
    V03.format("2502.16782"): "33122ef5df83ed29fd95ec503d4c71e923fa94e1",
    "calibration/v0.4/claim.lock.json": "35889a96227af07af8075f45b0906b866167dba1",
    "calibration/v0.5/claim.lock.json": "8a26cbaba1303753b114f158125bfb0ccdeb5ed5",
    "calibration/v0.5.6/claim.lock.json": "57c4160fc8dd0e52eb60dbf887c4ddd7ca4b596c",
}


def stop(why: str) -> None:
    raise SystemExit(f"STOP: {why}")


def out(*command: str) -> str:
    done = subprocess.run(command, cwd=HERE, capture_output=True, text=True, encoding="utf-8")
    if done.returncode:
        stop(f"{' '.join(command[:4])}: {done.stderr.strip() or 'no'}")
    return done.stdout


def write(name: str, rows: list[dict]) -> None:
    with (HERE / name).open("w", encoding="utf-8", newline="") as file:
        table = csv.DictWriter(file, list(rows[0]), lineterminator="\n")
        table.writeheader()
        table.writerows(rows)


def read(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    return rows or stop(f"{path.name} is empty")


def sums() -> str:
    names = ["locks.csv", "push_record.py", "pushes.csv"]
    digests = [hashlib.sha256((HERE / n).read_bytes()).hexdigest() for n in names]
    return "".join(f"{d}  {n}\n" for d, n in zip(digests, names, strict=True))


def instant(text: str) -> datetime:
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def ask() -> list[dict]:
    """GitHub's record, page after page, without the names of the people."""
    rows, address = [], ADDRESS
    while address:
        try:
            with urlopen(address, timeout=60) as page:
                entries, link = json.load(page), page.headers.get("Link", "")
        except URLError as error:
            stop(
                f"GitHub did not answer ({error}). Without an account it takes 60 requests an hour"
            )
        for entry in entries:
            entry["type"] = entry["activity_type"]
            rows.append({field: str(entry[field]) for field in FIELDS})
        following = re.search(r'<([^>]+)>; rel="next"', link)
        address = following and following[1]
    return rows


def first_pushes(entries: list[dict]) -> dict[str, dict]:
    """The entry that first brought each commit to `main`. It stops if an entry does not start where
    the one before it ended, or did not only add commits on top of that."""
    parents = {}
    for line in out("git", "log", "--all", "--format=%H %P").splitlines():
        commit, *above = line.split()
        parents[commit] = above
    first: dict[str, dict] = {}
    end = None
    for entry in (e for e in entries if e["ref"] == MAIN):
        if entry["after"] not in parents:
            stop(f"commit {entry['after']} is not here: is this a full clone?")
        added, stack = set(), [entry["after"]]
        while stack:
            commit = stack.pop()
            if commit not in first and commit not in added:
                added.add(commit)
                stack += parents[commit]
        if end and (entry["before"] != end or not any(end in parents[c] for c in added)):
            stop(f"the entry of {entry['timestamp']} does not only add commits to {end}")
        first |= dict.fromkeys(added, entry)
        end = entry["after"]
    return first


def lock_table(first: dict[str, dict], runs: list[dict]) -> tuple[list[dict], int]:
    """One row for each commit on `main` that wrote a lock, and how many are newer than the copy."""
    by_commit = {r["head_sha"]: r for r in runs if r["head_branch"] == "main"}
    rows, newer = [], 0
    for path in out("git", "ls-files", "--full-name", ":/calibration").splitlines():
        if not path.endswith(".lock.json"):
            continue
        for commit in out("git", "log", "--format=%H", "main", "--", f":/{path}").split():
            if commit not in first:
                newer += 1
                continue
            row = {"lock": path, "commit": commit, "pushed_at": first[commit]["timestamp"]}
            run = by_commit.get(first[commit]["after"]) or stop(f"no CI run for {commit}")
            ends = instant(run["created_at"]) + timedelta(days=90)
            row |= {"ci_run": run["id"], "ci_run_created_at": run["created_at"]}
            row |= {"ci_run_may_be_deleted_from": f"{ends:%Y-%m-%d}"}
            output = FIRST_OUTPUT.get(path, "")
            pushed = first[output]["timestamp"] if output else ""
            if output and pushed <= row["pushed_at"]:
                stop(f"the first output of {path} was not pushed after its lock")
            rows.append(row | {"first_output_commit": output, "first_output_pushed_at": pushed})
    return sorted(rows, key=lambda r: r["pushed_at"]), newer


def ci_runs() -> list[dict]:
    return [r for r in read(RUNS) if r["event"] == "push" and r["path"] == CI]


def check() -> None:
    if (HERE / "SHA256SUMS").read_text(encoding="utf-8") != sums():
        stop("a file of this folder is not the one that was published")
    entries, runs = read(HERE / "pushes.csv"), ci_runs()
    if any(e["type"] == "force_push" for e in entries):
        stop("there is a force push in the record")
    first = first_pushes(entries)
    main = [e for e in entries if e["ref"] == MAIN]
    out("git", "merge-base", "--is-ancestor", main[-1]["after"], "main")
    print(f"{len(entries)} entries, no force push")
    print(f"main: {len(main)} entries, each one starts where the last ended and only adds commits")

    pushed: dict[tuple, list[datetime]] = {}
    for entry in entries:
        key = (entry["ref"], entry["after"])
        pushed.setdefault(key, []).append(instant(entry["timestamp"]))
    delays = []
    for run in runs:
        made = instant(run["created_at"])
        times = pushed.get((f"refs/heads/{run['head_branch']}", run["head_sha"]), [])
        since = [(made - t).total_seconds() for t in times if t <= made]
        if not since or min(since) > LATEST_RUN:
            stop(f"CI run {run['id']} has no push in the hour before it")
        delays.append(min(since))
    delays.sort()
    low, middle, high = delays[0], delays[len(delays) // 2], delays[-1]
    print(
        f"{len(runs)} CI runs of a push, {low:.0f} to {high:.0f} s after it, median {middle:.0f} s"
    )

    rows, newer = lock_table(first, runs)
    if rows != read(HERE / "locks.csv"):
        stop("locks.csv is not what the copy and the git history give")
    print(f"{len(rows)} commits that wrote a lock, as in locks.csv; {newer} newer than this copy")


def when(commits: list[str]) -> None:
    first = first_pushes(read(HERE / "pushes.csv"))
    for name in commits:
        commit = out("git", "rev-parse", "--verify", f"{name}^{{commit}}").strip()
        entry = first.get(commit)
        print(commit, entry["timestamp"] if entry else "not in this copy", sep="  ")


def compare() -> None:
    here, there = read(HERE / "pushes.csv"), {r["id"]: r for r in ask()}
    other = [r["id"] for r in here if there.get(r["id"]) != r]
    if other:
        stop(f"{len(other)} of {len(here)} entries are not the same on GitHub: {other[:5]}")
    last, known = max(r["timestamp"] for r in here), {r["id"] for r in here}
    newer = [r for r in there.values() if r["id"] not in known]
    if any(r["timestamp"] <= last for r in newer):
        stop("GitHub has an entry of this period that the copy does not have")
    print(f"{len(here)} entries, all the same on GitHub, which has {len(newer)} newer")


def export() -> None:
    entries = ask()
    write("pushes.csv", entries)
    write("locks.csv", lock_table(first_pushes(entries), ci_runs())[0])
    (HERE / "SHA256SUMS").write_text(sums(), encoding="utf-8", newline="\n")
    print(len(entries), "entries")


if __name__ == "__main__":
    order, *names = sys.argv[1:] or [""]
    if order == "when" and names:
        when(names)
    elif order in ("check", "compare", "export") and not names:
        {"check": check, "compare": compare, "export": export}[order]()
    else:
        raise SystemExit(__doc__)
