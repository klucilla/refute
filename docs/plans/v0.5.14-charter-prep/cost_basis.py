"""The cost basis of the v0.5.14 charter draft (#218, block BW, item 2, "the caps").

    cost_basis.py <commit> <output.json>

Read only, offline. It reads v0.5.13's measured records from their committed blobs at
``<commit>`` (``git show``), never from the working tree, and writes one JSON file (the output
must not exist):
- ``docs/validation/v0.5.13/caps-ledger.json``: every row, grouped by unit name (rows, the sum
  and the largest of the charged CPU-s, the sum of the charged download bytes), and the ledger's
  ``charged`` totals and ``caps``;
- ``docs/validation/v0.5.13/manifests/s3-screening-log-2.json``: the screened entries by pool and
  class, and the positions walked;
- the named scientific units' rows, listed one by one (the panel, stage A, the S2 freeze and run,
  the BM diagnostic, the screening parts and the manifest freezes).

It records the commit and each source's blob SHA-256, and prints the output's SHA-256. Nothing is
estimated here; the projection states its own multipliers on these figures. (Codex BW3 round 1,
item 6: the basis is pinned to a commit. The first version read the working tree.)
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LEDGER = "docs/validation/v0.5.13/caps-ledger.json"
SCREEN_LOG = "docs/validation/v0.5.13/manifests/s3-screening-log-2.json"
NAMED = (
    "s3-panel-run",
    "c4a-stage-a",
    "s3-synth2-run",
    "s3-synth2-freeze",
    "bm-diag-v2",
    "s3-screen-r6",
    "s3-screen-manifest-r6",
    "s3-panel-freeze",
    "s3-synth-run",
)


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=False)  # noqa: S603,S607


def _blob(commit: str, rel: str) -> bytes:
    got = _git("show", f"{commit}:{rel}")
    if got.returncode != 0:
        raise SystemExit(json.dumps({"ok": False, "error": f"{rel} not at {commit}"}))
    return got.stdout


def main() -> int:
    if len(sys.argv) != 3:
        print(json.dumps({"ok": False, "error": "usage: cost_basis.py <commit> <output.json>"}))
        return 2
    commit = _git("rev-parse", "--verify", sys.argv[1] + "^{commit}").stdout.decode().strip()
    if not commit:
        print(json.dumps({"ok": False, "error": "not a commit"}))
        return 2
    out_path = ROOT / sys.argv[2]
    if out_path.exists():
        print(json.dumps({"ok": False, "error": "the output exists"}))
        return 2
    ledger_raw, log_raw = _blob(commit, LEDGER), _blob(commit, SCREEN_LOG)
    ledger = json.loads(ledger_raw)
    groups: dict[str, dict] = defaultdict(
        lambda: {"rows": 0, "cpu_s_sum": 0.0, "cpu_s_max": 0.0, "download_bytes_sum": 0}
    )
    named_rows = []
    for row in ledger["rows"]:
        name = str(row.get("unit") or "(no unit)")
        g = groups[name]
        cpu = float(row.get("cpu_s") or 0.0)
        g["rows"] += 1
        g["cpu_s_sum"] = round(g["cpu_s_sum"] + cpu, 3)
        g["cpu_s_max"] = max(g["cpu_s_max"], cpu)
        g["download_bytes_sum"] += int(row.get("download_bytes") or 0)
        if name in NAMED:
            keys = ("unit", "label", "attempt", "start", "status", "cpu_s", "download_bytes",
                    "case_outputs", "disk_bound_bytes")  # fmt: skip
            named_rows.append({k: row.get(k) for k in keys})
    log = json.loads(log_raw)
    by_pool_class = Counter((e["pool"], e["class"]) for e in log["screened"])
    positions = defaultdict(list)
    for e in log["screened"]:
        positions[e["pool"]].append(e["position"])
    out = {
        "schema": "refute-v0514-charter-cost-basis-2",
        "labels": ["exploratory", "method_status: not_validated"],
        "commit": commit,
        "sources": {
            LEDGER: hashlib.sha256(ledger_raw).hexdigest(),
            SCREEN_LOG: hashlib.sha256(log_raw).hexdigest(),
        },
        "ledger_caps": ledger["caps"],
        "ledger_charged": ledger["charged"],
        "ledger_rows": len(ledger["rows"]),
        "by_unit": {k: groups[k] for k in sorted(groups)},
        "named_rows": named_rows,
        "screening_log_2": {
            "entries": len(log["screened"]),
            "by_pool_class": {f"{p}/{c}": n for (p, c), n in sorted(by_pool_class.items())},
            "positions": {p: [min(v), max(v), len(v)] for p, v in sorted(positions.items())},
        },
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(out, indent=1, sort_keys=True) + "\n").encode("utf-8")
    out_path.write_bytes(data)
    digest = hashlib.sha256(data).hexdigest()
    print(json.dumps({"ok": True, "commit": commit, "output": sys.argv[2], "sha256": digest}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
