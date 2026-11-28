"""Amendment 6, revision 2 (AR3, #218), the blind review's non-blocking item 2: which stars differ
between two committed pool records, and with what pool, status and reasons on each side. A
read-only comparison of two committed files; it changes neither.

    pools_diff.py <pools A> <pools B>

Output: ``pools-diff.json``. Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]


def load(rel: str) -> dict[int, dict]:
    doc = json.loads((ROOT / rel).read_text(encoding="utf-8"))
    return {s["tic"]: s for s in doc["stars"]}


def brief(s: dict | None) -> dict | None:
    if s is None:
        return None
    return {k: s.get(k) for k in ("pool", "status", "reasons", "sources")}


def main() -> int:
    a_rel, b_rel = sys.argv[1], sys.argv[2]
    a, b = load(a_rel), load(b_rel)
    only_b = sorted(set(b) - set(a))
    only_a = sorted(set(a) - set(b))
    pool_t = {
        "A": sum(1 for s in a.values() if s.get("pool") == "DEV-T"),
        "B": sum(1 for s in b.values() if s.get("pool") == "DEV-T"),
    }
    moved = sorted(t for t in set(a) & set(b) if a[t].get("pool") != b[t].get("pool"))
    out = {
        "A": a_rel,
        "B": b_rel,
        "stars": {"A": len(a), "B": len(b)},
        "dev_t_rows": pool_t,
        "only_in_B": [{"tic": t, "B": brief(b[t])} for t in only_b],
        "only_in_A": [{"tic": t, "A": brief(a[t])} for t in only_a],
        "pool_changed": [{"tic": t, "A": brief(a[t]), "B": brief(b[t])} for t in moved],
    }
    (Path(os.environ["REFUTE_RUN_OUT"]) / "pools-diff.json").write_text(
        json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n"
    )
    print(json.dumps({"stars": out["stars"], "dev_t_rows": pool_t, "only_in_B": only_b,
                      "only_in_A": only_a, "pool_changed": moved}))  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
