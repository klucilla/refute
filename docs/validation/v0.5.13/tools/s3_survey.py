"""Step 3 (#224), unit ``s3-survey``: a read-only survey of the record files that may hold the
exposure evidence for the DEV-H and DEV-T pools (the approved plan, section 8, item 3). It prints
each file's structure only: its type, its keys, the union of the keys of its records, the record
count, and the count of distinct TIC IDs it names. No light curve is read; nothing is written but
the survey.

    s3_survey.py <file> [<file> ...]

JSON and JSON-lines files are supported. Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
TIC = re.compile(r'"tic(?:_id)?"\s*:\s*"?(\d{4,10})')


def shape(obj, depth=0):
    if depth > 3:
        return type(obj).__name__
    if isinstance(obj, dict):
        return {k: shape(v, depth + 1) for k, v in list(obj.items())[:40]}
    if isinstance(obj, list):
        if not obj:
            return "list[empty]"
        if all(isinstance(x, dict) for x in obj[:200]):
            keys = sorted({k for x in obj[:2000] for k in x})
            return {"list_of_dicts": len(obj), "keys": keys,
                    "first": shape(obj[0], depth + 1)}  # fmt: skip
        return f"list[{type(obj[0]).__name__}] x {len(obj)}"
    return type(obj).__name__


def main() -> int:
    out = {}
    for rel in sys.argv[1:]:
        p = ROOT / rel
        text = p.read_text(encoding="utf-8")
        tics = sorted(set(TIC.findall(text)))
        try:
            doc = json.loads(text)
            kind = "json"
        except ValueError:
            doc = [json.loads(x) for x in text.splitlines() if x.strip()]
            kind = "jsonl"
        out[rel] = {"kind": kind, "bytes": len(text.encode()), "distinct_tics": len(tics),
                    "shape": shape(doc)}  # fmt: skip
    text = json.dumps(out, indent=1) + "\n"
    (Path(os.environ["REFUTE_RUN_OUT"]) / "survey.json").write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
