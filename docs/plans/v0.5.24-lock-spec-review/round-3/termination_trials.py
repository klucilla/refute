"""R2-B1: repeated synthetic trials of the guard ending a job (block IF, round 3). Synthetic only:
no data is read. Each trial: a job of 4 processes (a parent and 3 children), each in a kernel-heavy
loop; the launcher's own kill is disabled, so the guard ends the job at its deadline. Prints one
JSON line with every trial's termination time and cause."""

import json
import shutil
import sys
from pathlib import Path

BUNDLE = Path(sys.argv[1])
OUT = Path(sys.argv[2])
N = int(sys.argv[3])
sys.path.insert(0, str(BUNDLE))
import launch  # noqa: E402

LOOP = "import os\nwhile True:\n    os.stat('.')\n"
CODE = (
    "import subprocess, sys, os\n"
    f"for _ in range(3): subprocess.Popen([sys.executable, '-I', '-B', '-c', {LOOP!r}])\n" + LOOP
)
rows = []
for i in range(N):
    base = OUT / f"t{i:02d}"
    if base.exists():
        shutil.rmtree(base)
    base.mkdir(parents=True)
    log = base / "run-log.jsonl"
    code = launch.launch(
        "inputs-check", "check-1", "termination trial", [], [], log=log, phase=base / "phase",
        cmd=[sys.executable, "-I", "-B", "-c", CODE], limit_s=4, kill_s=60, kill=False, cpu=8,
    )  # fmt: skip
    after = json.loads(log.read_text(encoding="utf-8").splitlines()[-1])
    rows.append({"trial": i, "code": code, "cause": after["cause"], "stop": after["stop"],
                 "processes": after["job_processes"],
                 "guard_termination_s": after["guard_termination_s"],
                 "counted_wall_s": after["counted_wall_s"]})  # fmt: skip
times = [r["guard_termination_s"] for r in rows if r["guard_termination_s"] is not None]
print(json.dumps({"trials": N, "max_s": max(times), "min_s": min(times),
                  "all_guard_limit": all(r["cause"] == "guard_limit" for r in rows),
                  "rows": rows}, sort_keys=True))  # fmt: skip
