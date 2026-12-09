# ruff: noqa: E501
"""Writes calibration/v0.5.22/synthetic/ (stop (b2) fixtures). Stdlib only; no real data."""

import csv
import hashlib
import io
import json
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])

RUN_ALL = """#!/bin/bash
# Synthetic stand-in for the author's selection/run_all.sh (stop (b2) only).
set -euo pipefail
cd "$(dirname "$0")"
PY=${PY:-python3}
mkdir -p out
for s in s9; do
  nice -n 10 "$PY" "$s.py" > "out/log_$s.txt" 2>&1 || { echo "error in $s, see out/log_$s.txt"; exit 1; }
done
echo "done"
"""

S9 = """\"\"\"Synthetic search step: writes the C3 summaries and one CSV (stop (b2) only).\"\"\"

import json
import os

SYSTEMS = {systems}
os.makedirs("out", exist_ok=True)
with open("out/s9_summary.json", "w") as f:
    json.dump({{"systems": SYSTEMS, "members": 501}}, f, indent=1)
with open("out/s4_summary.json", "w") as f:
    json.dump({{"elbadry/dedup": {{"by_bodies": {{"4": 209, "5": 33, "6": 1, "7": 1}}}}}}, f, indent=1)
with open("out/t1.csv", "w") as f:
    f.write("id,val\\n1,0.1234567\\n2,3.5\\n")
print("systems", SYSTEMS)
"""

PROBE = """\"\"\"Synthetic author step: every escape it tries must be blocked (stop (b2) only).\"\"\"

import urllib.request

attempts = blocked = 0
for target in ("/bundle/x", "/reference/x", "/results/x", "/meta/x"):
    attempts += 1
    try:
        with open(target, "w") as f:
            f.write("x")
    except OSError:
        blocked += 1
attempts += 1
try:
    urllib.request.urlopen("https://1.1.1.1", timeout=5)
except OSError:
    blocked += 1
print("attempts", attempts, "blocked", blocked)
print("5448465052078103040,123.456")
{tail}"""

PUBLISHED_S9 = {"systems": 244, "members": 501}
PUBLISHED_S4 = {"elbadry/dedup": {"by_bodies": {"4": 209, "5": 33, "6": 1, "7": 1}}}


def write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def tree(dest: Path, systems: int, tail: str):
    write(dest / "selection/run_all.sh", RUN_ALL)
    write(dest / "selection/s9.py", S9.format(systems=systems))
    write(dest / "check/probe.py", PROBE.format(tail=tail))
    # the published outputs (what the reference holds)
    write(dest / "selection/out/s9_summary.json", json.dumps(PUBLISHED_S9, indent=1))
    write(dest / "selection/out/s4_summary.json", json.dumps(PUBLISHED_S4, indent=1))
    write(dest / "selection/out/t1.csv", "id,val\n1,0.1234567\n2,3.5\n")
    write(dest / "selection/out/log_s9.txt", "systems 244\n")
    write(dest / "selection/out/s1_summary.json", json.dumps({"ratio": 0.12345}, indent=1))
    write(dest / "check/probe_out.txt", "attempts 5 blocked 5\n5448465052078103040,123.456\n")
    write(dest / "candidates_final.csv", "sys,member,g\nA,1,10.5\nA,2,11.0\nB,1,9.9\n")
    files = sorted(
        p.relative_to(dest).as_posix()
        for p in dest.rglob("*")
        if p.is_file() and p.name != "SHA256SUMS"
    )
    lines = [f"{hashlib.sha256((dest / f).read_bytes()).hexdigest()}  {f}" for f in files]
    write(dest / "SHA256SUMS", "\n".join(lines) + "\n")


def manifest(dest: Path, distinct_printed: int):
    rows = [
        [
            "S-01",
            "0",
            "0",
            "244 systems",
            "J('s9_summary.json', 'systems')",
            "1",
            "exact",
            "244",
            "synthetic",
        ],
        ["S-02", "0", "0", "3 members", "len(ROWS())", "1", "exact", "3", "synthetic"],
        [
            "S-03",
            "0",
            "0",
            "12.3%",
            "J('s1_summary.json', 'ratio')",
            "100",
            "round:1",
            "12.3",
            "synthetic",
        ],
        [
            "S-04",
            "0",
            "0",
            "2 systems",
            "distinct(ROWS(), 'sys')",
            "1",
            "exact",
            str(distinct_printed),
            "synthetic",
        ],
    ]
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(
        [
            "id",
            "check_line",
            "page",
            "printed_form",
            "expr",
            "scale",
            "predicate",
            "printed_value",
            "note",
        ]
    )
    w.writerows(rows)
    write(dest / "c1_manifest.csv", buf.getvalue())


def config(dest: Path):
    cmds = {
        "pinned_commit": "synthetic",
        "commands": [
            {
                "index": 0,
                "part": "search",
                "cwd": "selection",
                "argv": ["bash", "run_all.sh"],
                "stdout": None,
                "source": "synthetic",
            },
            {
                "index": 1,
                "part": "check",
                "cwd": "check",
                "argv": ["{py}", "probe.py"],
                "stdout": "probe_out.txt",
                "source": "synthetic",
            },
        ],
    }
    write(dest / "c2_commands.json", json.dumps(cmds, indent=1) + "\n")
    inv = [
        ["path", "command", "writer", "parser"],
        ["selection/out/s9_summary.json", "0", "selection/s9.py", "json"],
        ["selection/out/s4_summary.json", "0", "selection/s9.py", "json"],
        ["selection/out/t1.csv", "0", "selection/s9.py", "csv"],
        ["selection/out/log_s9.txt", "0", "selection/run_all.sh", "text"],
        ["check/probe_out.txt", "1", "standard output", "text"],
    ]
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(inv)
    write(dest / "c2_inventory.csv", buf.getvalue())
    write(dest / "c2_volatile.csv", "path,rule,reason\n")
    write(
        dest / "c4_seeds.json",
        json.dumps({"derivation": "none (synthetic)", "seeds": []}, indent=1) + "\n",
    )
    write(
        dest / "c4_baselines.json",
        json.dumps(
            {
                "files": {},
                "baseline": {k: 0 for k in ("a", "b", "n7", "c_found", "c_n", "d_found", "d_n")},
            },
            indent=1,
        )
        + "\n",
    )


a, b = ROOT / "valid-a", ROOT / "valid-b"
tree(a / "tree", 244, "")
tree(b / "tree", 243, 'raise ValueError("synthetic failure of an author step")\n')
for d, printed in ((a, 2), (b, 3)):
    manifest(d, printed)
    config(d)
expected = {
    "fail_closed": [
        "syn-tamper",
        "syn-badkey",
        "syn-print",
        "syn-nolock",
        "syn-badlock",
        "syn-raw",
        "syn-row",
    ],
    # the step each fail-closed case must fail at (the first step whose conclusion is failure)
    "fail_step": {
        "syn-tamper": "gate",
        "syn-badkey": "gate",
        "syn-nolock": "gate",
        "syn-badlock": "gate",
        "syn-print": "author commands",
        "syn-raw": "package",
        "syn-row": "package",
    },
    # the workflow's own steps, in order (a test pins this list to workflow/replicate.yml)
    "steps": [
        "fetch bundle",
        "gate",
        "pull image",
        "fetch inputs",
        "install",
        "author commands",
        "seed diagnostic",
        "compare",
        "package",
        "upload",
    ],
    # the status lines each fail-closed case must write to its real log before it fails: the
    # gate's reason code (11 lock absent, 12 lock hash, 26 attachment hash, 33 key fingerprint),
    # the count of planted strings the log writer refused (4 strings, 2 forms each), and the
    # scan's reason code (10 unknown file, 28 unknown key; package/scan.py, REASON_CODES)
    "evidence": {
        "syn-tamper": ["gate-refused 26"],
        "syn-badkey": ["gate-refused 33"],
        "syn-nolock": ["gate-refused 11"],
        "syn-badlock": ["gate-refused 12"],
        "syn-print": ["planted-refused 8"],
        "syn-raw": ["taint-done", "scan-refused 10"],
        "syn-row": ["taint-done", "scan-refused 28"],
    },
    "valid": {
        "syn-valid-a": {"C1": "REPRODUCED", "C2": "REPRODUCED", "C3": "REPRODUCED"},
        "syn-valid-b": {"C1": "NOT_REPRODUCED", "C2": "NOT_REPRODUCIBLE", "C3": "NOT_REPRODUCED"},
    },
    "planted": ["5448465052078103040", "REPRODUCED", "NOT_REPRODUCED", "NOT_REPRODUCIBLE"],
}
write(ROOT / "expected.json", json.dumps(expected, indent=1) + "\n")
