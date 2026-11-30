"""The cost basis of the v0.5.14 charter draft (#218, block BW, item 2, "the caps").

    cost_basis.py <output.json>

Read only, offline. It reads v0.5.13's measured records and writes one JSON file (the output
must not exist):
- ``docs/validation/v0.5.13/caps-ledger.json``: every row, grouped by unit name (rows, the sum
  and the largest of the charged CPU-s, the sum of the charged download bytes), and the ledger's
  ``charged`` totals and ``caps``;
- ``docs/validation/v0.5.13/manifests/s3-screening-log-2.json``: the screened entries by pool and
  class, and the positions walked;
- the named scientific units' rows, listed one by one (the panel, stage A, the S2 freeze and run,
  the BM diagnostic, the screening parts and the manifest freezes).

It prints the output's SHA-256. Nothing is estimated here; the charter draft states its own
multipliers on these figures.
"""

from __future__ import annotations

import hashlib
import json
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


def _sha_file(rel: str) -> str:
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def main() -> int:
    if len(sys.argv) != 2:
        print(json.dumps({"ok": False, "error": "usage: cost_basis.py <output.json>"}))
        return 2
    out_path = ROOT / sys.argv[1]
    if out_path.exists():
        print(json.dumps({"ok": False, "error": "the output exists"}))
        return 2
    ledger = json.loads((ROOT / LEDGER).read_text(encoding="utf-8"))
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
            named_rows.append(
                {
                    k: row.get(k)
                    for k in (
                        "unit",
                        "label",
                        "attempt",
                        "start",
                        "status",
                        "cpu_s",
                        "download_bytes",
                        "case_outputs",
                    )
                }
            )
    log = json.loads((ROOT / SCREEN_LOG).read_text(encoding="utf-8"))
    by_pool_class = Counter((e["pool"], e["class"]) for e in log["screened"])
    positions = defaultdict(list)
    for e in log["screened"]:
        positions[e["pool"]].append(e["position"])
    out = {
        "schema": "refute-v0514-charter-cost-basis-1",
        "labels": ["exploratory", "method_status: not_validated"],
        "sources": {LEDGER: _sha_file(LEDGER), SCREEN_LOG: _sha_file(SCREEN_LOG)},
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
    print(json.dumps({"ok": True, "output": sys.argv[1], "sha256": digest}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
