"""AY2 (#218): the evidence of CI's full matrix on the src/ commit of correction 3, revision 4,
read from GitHub (GET only). It writes ``ay2-ci-evidence.json`` and never changes anything on
GitHub.

    ay2_ci_evidence.py <after sha> <before sha> <frozen IDs JSON>

``<after sha>`` is the src/ commit (AY1); ``<before sha>`` the last pushed commit before it whose
CI run tested the frozen tests without the code (its failing IDs must be the frozen ones). Both
are 40-hex values read by the caller from git, never typed.

1. **The gate:** ``scripts/ci_evidence.py <after sha> --level full``, its output and exit code.
2. **The jobs:** for the completed ``ci.yml`` run of each SHA, every job and its conclusion; for
   every test job (``<os> / Python <version> / <shard>`` or ``... / recorded-values``), its log
   (``gh api repos/<repo>/actions/jobs/<id>/logs``), saved under ``.cache/v0513/ay2/logs/``.
3. **From each log** (the lines written by ``scripts/junit_counts.py`` after the tests, and
   pytest's short summary): the JUnit counts (``tests= failures= errors= skipped=``), the listed
   test IDs (``id <classname>::<name>``, converted to ``<file>::<name>`` as pytest prints it) and
   every ``FAILED`` or ``ERROR`` node ID.
4. **The checks:**
   - after: every test job of the full matrix (``ci_evidence.expected_jobs('full')``) is present,
     concluded ``success``, has a counts line, and failures + errors = 0;
   - after: each frozen ID is listed, for each of the four pairs (two systems), in a job with
     failures + errors = 0. The four F1 test files hold no skip or xfail marker (checked here
     from the files), so a listed ID in such a job passed;
   - before: for each pair the before run tested, the union of its jobs' failing IDs equals the
     frozen set;
   - before and after: for each pair in both runs, the union of the listed IDs is the same set
     (no test excluded or added; revision 4, section 8, test 9: "Only the listed IDs differ from
     before, each replaced, and none is excluded").
Prints a one-line summary; exit 0 even when a check fails (the JSON says which).
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
REPO = "klucilla/refute"
WORKFLOW = ".github/workflows/ci.yml"
LOGS = ROOT / ".cache" / "v0513" / "ay2" / "logs"
F1_FILES = [
    "tests/test_v0513_sc3.py",
    "tests/test_v0511_screen.py",
    "tests/test_v0512_correction2.py",
    "tests/test_v0513_av1_check.py",
]
STAMP = re.compile(r"^\d{4}-\d\d-\d\dT[\d:.]+Z ?")
COUNTS = re.compile(r"\btests=(\d+) failures=(\d+) errors=(\d+) skipped=(\d+)\b")
TEST_JOB = re.compile(r"^(?P<os>\S+) / Python (?P<py>\S+) / (?P<shard>\S+)$")
FAILED = re.compile(r"^(?:FAILED|ERROR) (\S+?::\S+?)(?: - .*)?$")
SKIP_MARK = re.compile(r"\b(?:skip|skipif|xfail|importorskip)\b")
# a job log holds terminal colour codes; gh refuses to print them without
# --allow-escape-sequences, and they are removed before parsing (first run of this unit)
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")


def _gh(path: str, *flags: str) -> bytes:
    return subprocess.run(  # noqa: S603
        ["gh", "api", *flags, path],  # noqa: S607
        capture_output=True,
        check=True,
    ).stdout


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def to_node(junit_id: str) -> str:
    """``tests.test_x.Class::name`` to ``tests/test_x.py::Class::name`` (the file found on disk)."""
    cls, _, name = junit_id.partition("::")
    parts = cls.split(".")
    for i in range(len(parts), 0, -1):
        if (ROOT / ("/".join(parts[:i]) + ".py")).is_file():
            return "::".join(["/".join(parts[:i]) + ".py", *parts[i:], name])
    return junit_id


def the_run(sha: str) -> dict | None:
    data = json.loads(
        _gh(f"repos/{REPO}/actions/workflows/ci.yml/runs?head_sha={sha}&per_page=100")
    )
    runs = [r for r in data.get("workflow_runs", []) if r.get("head_sha") == sha
            and r.get("path") == WORKFLOW and r.get("status") == "completed"]  # fmt: skip
    return sorted(runs, key=lambda r: r["created_at"])[-1] if runs else None


def jobs_of(run_id: int) -> list[dict]:
    out, page = [], 1
    while True:
        batch = json.loads(_gh(f"repos/{REPO}/actions/runs/{run_id}/jobs?per_page=100&page={page}"))
        out += batch.get("jobs", [])
        if len(out) >= batch.get("total_count", 0) or not batch.get("jobs"):
            return out
        page += 1


def parse_log(text: str) -> dict:
    counts, ids, failing = None, [], set()
    for raw in text.splitlines():
        line = STAMP.sub("", ANSI.sub("", raw).lstrip("﻿")).rstrip()
        m = COUNTS.search(line)
        if m and counts is None:
            counts = dict(zip(("tests", "failures", "errors", "skipped"), map(int, m.groups()),
                              strict=True))  # fmt: skip
        if line.startswith("id ") and "::" in line:
            ids.append(to_node(line[3:].strip()))
        f = FAILED.match(line)
        if f:
            failing.add(f.group(1))
    return {"counts": counts, "ids": ids, "failing": sorted(failing)}


def read_run(label: str, sha: str, downloaded: list[int]) -> dict:
    run = the_run(sha)
    if run is None:
        return {"sha": sha, "run": None}
    doc = {"sha": sha, "run": {k: run.get(k) for k in ("id", "html_url", "event", "conclusion",
                                                     "created_at", "updated_at")},
           "jobs": {}}  # fmt: skip
    folder = LOGS / label
    folder.mkdir(parents=True, exist_ok=True)
    for job in jobs_of(int(run["id"])):
        name = job.get("name", "")
        m = TEST_JOB.match(name)
        row = {"id": job.get("id"), "conclusion": job.get("conclusion")}
        if m:
            raw = _gh(f"repos/{REPO}/actions/jobs/{job['id']}/logs", "--allow-escape-sequences")
            downloaded[0] += len(raw)
            (folder / f"{job['id']}.log").write_bytes(raw)
            parsed = parse_log(raw.decode("utf-8", errors="replace"))
            row |= {"pair": f"{m['os']} / Python {m['py']}", "shard": m["shard"],
                    "log_sha256": hashlib.sha256(raw).hexdigest(), "counts": parsed["counts"],
                    "n_ids": len(parsed["ids"]), "failing": parsed["failing"],
                    "_ids": parsed["ids"]}  # fmt: skip
        doc["jobs"][name] = row
    return doc


def pairs_of(doc: dict) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for row in doc.get("jobs", {}).values():
        if "pair" not in row:
            continue
        p = out.setdefault(row["pair"], {"ids": set(), "failing": set(), "clean_ids": set(),
                                         "shards": set()})  # fmt: skip
        p["shards"].add(row["shard"])
        p["ids"] |= set(row["_ids"])
        p["failing"] |= set(row["failing"])
        c = row["counts"] or {}
        if c and c["failures"] + c["errors"] == 0:
            p["clean_ids"] |= set(row["_ids"])
    return out


def main() -> int:
    after_sha, before_sha, frozen_rel = sys.argv[1:4]
    frozen = set(json.loads((ROOT / frozen_rel).read_text(encoding="utf-8"))["expected_failing"])
    gate = subprocess.run(  # noqa: S603
        [sys.executable, "-I", "-B", str(ROOT / "scripts" / "ci_evidence.py"), after_sha,
         "--level", "full"],
        capture_output=True, text=True, check=False, cwd=ROOT,
    )  # fmt: skip
    want = _load("ci_evidence").expected_jobs("full")
    downloaded = [0]
    after = read_run("after", after_sha, downloaded)
    before = read_run("before", before_sha, downloaded)
    pa, pb_all = pairs_of(after), pairs_of(before)
    # a fast run tests two pairs fully and the two others with the recorded-value tests only;
    # only the pairs the before run tested fully are compared (second run of this unit)
    pb = {k: v for k, v in pb_all.items() if v["shards"] - {"recorded-values"}}
    recorded_only = sorted(set(pb_all) - set(pb))
    jobs_a = after.get("jobs", {})
    missing = sorted(want - set(jobs_a))
    not_success = sorted(n for n in want & set(jobs_a) if jobs_a[n]["conclusion"] != "success")
    no_counts = sorted(n for n in want & set(jobs_a) if not jobs_a[n].get("counts"))
    bad = sum((jobs_a[n]["counts"] or {}).get("failures", 0)
              + (jobs_a[n]["counts"] or {}).get("errors", 0)
              for n in want & set(jobs_a) if jobs_a[n].get("counts"))  # fmt: skip
    totals = {k: sum((jobs_a[n].get("counts") or {}).get(k, 0) for n in want & set(jobs_a))
              for k in ("tests", "failures", "errors", "skipped")}  # fmt: skip
    marks = {f: bool(SKIP_MARK.search(re.sub(r"#.*", "", (ROOT / f).read_text(encoding="utf-8"))))
             for f in F1_FILES}  # fmt: skip
    frozen_after = {pair: {"listed": len(frozen & p["ids"]),
                           "listed_in_clean_jobs": len(frozen & p["clean_ids"]),
                           "missing": sorted(frozen - p["ids"])}
                    for pair, p in sorted(pa.items())}  # fmt: skip
    before_check = {pair: {"failing": len(p["failing"]),
                           "equal_to_frozen": p["failing"] == frozen,
                           "unexpected": sorted(p["failing"] - frozen),
                           "frozen_not_failing": sorted(frozen - p["failing"])}
                    for pair, p in sorted(pb.items())}  # fmt: skip
    same_ids = {pair: {"before": len(pb[pair]["ids"]), "after": len(pa[pair]["ids"]),
                       "equal": pb[pair]["ids"] == pa[pair]["ids"],
                       "only_before": sorted(pb[pair]["ids"] - pa[pair]["ids"])[:20],
                       "only_after": sorted(pa[pair]["ids"] - pb[pair]["ids"])[:20]}
                for pair in sorted(set(pa) & set(pb))}  # fmt: skip
    checks = {
        "ci_evidence_exit_0": gate.returncode == 0,
        "after_all_full_jobs_present_and_success": not missing and not not_success,
        "after_counts_in_every_job": not no_counts,
        "after_failures_plus_errors": bad,
        "after_four_pairs": len(pa) == 4,
        "frozen_listed_in_clean_jobs_every_pair": len(pa) == 4 and all(
            v["listed_in_clean_jobs"] == len(frozen) for v in frozen_after.values()),
        "no_skip_or_xfail_marker_in_f1_files": not any(marks.values()),
        "before_failing_equals_frozen_every_pair": bool(before_check) and all(
            v["equal_to_frozen"] for v in before_check.values()),
        "same_ids_before_and_after": bool(same_ids) and all(v["equal"] for v in same_ids.values()),
        "pairs_compared_before_and_after": sorted(pb),
        "pairs_before_with_recorded_values_only": recorded_only,
    }  # fmt: skip
    ok = (checks["ci_evidence_exit_0"] and checks["after_all_full_jobs_present_and_success"]
          and checks["after_counts_in_every_job"] and bad == 0 and checks["after_four_pairs"]
          and checks["frozen_listed_in_clean_jobs_every_pair"]
          and checks["no_skip_or_xfail_marker_in_f1_files"]
          and checks["before_failing_equals_frozen_every_pair"]
          and checks["same_ids_before_and_after"])  # fmt: skip
    for d in (after, before):
        for row in d.get("jobs", {}).values():
            row.pop("_ids", None)
    doc = {
        "schema": "refute-v0513-ay2-ci-evidence-1",
        "decision": "AY2 (#218): the full CI evidence on the src/ commit, before any step of S2",
        "after_sha": after_sha,
        "before_sha": before_sha,
        "frozen": {
            "file": frozen_rel,
            "n": len(frozen),
            "sha256": hashlib.sha256((ROOT / frozen_rel).read_bytes()).hexdigest(),
        },
        "ci_evidence": {
            "argv": ["scripts/ci_evidence.py", after_sha, "--level", "full"],
            "exit_code": gate.returncode,
            "stdout": gate.stdout.strip().splitlines(),
            "stderr_tail": gate.stderr.strip().splitlines()[-5:],
        },
        "expected_full_jobs": len(want),
        "after_totals": totals,
        "missing_jobs": missing,
        "not_success_jobs": not_success,
        "jobs_without_counts": no_counts,
        "f1_files_skip_or_xfail_marker": marks,
        "frozen_after_by_pair": frozen_after,
        "before_failing_by_pair": before_check,
        "ids_before_and_after_by_pair": same_ids,
        "after": after,
        "before": before,
        "log_bytes_downloaded": downloaded[0],
        "checks": checks,
        "ok": ok,
    }
    out = Path(os.environ["REFUTE_RUN_OUT"]) / "ay2-ci-evidence.json"
    out.write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"ok": ok, "checks": checks, "after_totals": totals,
                      "log_bytes_downloaded": downloaded[0]}))  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
