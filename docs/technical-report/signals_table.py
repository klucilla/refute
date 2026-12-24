"""Writes ``signals.csv``: one line for each synthetic star of the comparison in section 4.

    python docs/technical-report/signals_table.py <records.jsonl>

The input is the full record of the locked synthetic run (7.4 MB, archived). Its SHA-256 is in
``calibration/v0.5/runs/c1-confirmation/files.json``, and this program refuses any other file.
Nothing is computed here: the columns are copied from the record.
"""

from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUN = "calibration/v0.5/runs/c1-confirmation/files.json"
COLUMNS = (
    "family,index,attacked,injected_snr,injected_period_days,secondary_ratio,correlated,found_snr,found_period_days,"
    "verdict_v04,failed_v04,verdict_v05,failed_v05,undecided_v05"
).split(",")


def names(tests: dict, status: str) -> str:
    return "+".join(sorted(n for n, t in tests.items() if t["status"] == status))


def line(row: dict) -> dict:
    out = dict.fromkeys(COLUMNS, "")
    out |= {"family": row["family"], "index": row["index"]}
    if row["status"] != "OK":
        return out | {"attacked": "no: the star could not be generated"}
    truth, old, new = row["truth"], row["chain"]["v04"], row["chain"]["v05"]
    for column, key in (
        ("injected_snr", "target_snr"),
        ("injected_period_days", "period_days"),
        ("secondary_ratio", "secondary_ratio"),
    ):
        if key in truth:
            out[column] = f"{truth[key]:.4f}"
    if "correlated" in truth:
        out["correlated"] = "yes" if truth["correlated"] else "no"
    found = old["candidate"] or row["chain"]["search_candidate"]
    if found:
        out["found_snr"] = f"{found['snr']:.3f}"
        out["found_period_days"] = f"{found['period_days']:.5f}"
    if not new["gate_passed"]:
        return out | {"attacked": "no: below the detection threshold"}
    if row.get("identity", True) is False:
        out["attacked"] = "no: not the injected signal"
    else:
        out["attacked"] = "yes"
    return out | {
        "verdict_v04": old["verdict"],
        "failed_v04": names(old["tests"], "FAIL"),
        "verdict_v05": new["verdict"],
        "failed_v05": names(new["tests"], "FAIL"),
        "undecided_v05": names(new["tests"], "INCONCLUSIVE"),
    }


def main() -> None:
    raw = Path(sys.argv[1]).read_bytes()
    listed = json.loads((HERE.parents[1] / RUN).read_text("utf-8")) if len(sys.argv) < 3 else None
    listed = listed or json.loads((Path(sys.argv[2]) / RUN).read_text("utf-8"))
    wanted = next(f["sha256"] for f in listed["files"] if f["path"] == "records.jsonl")
    if hashlib.sha256(raw).hexdigest() != wanted:
        raise SystemExit("this is not the record of the locked run")
    rows = [line(json.loads(text)) for text in raw.decode("utf-8").splitlines()]
    with (HERE / "signals.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} lines written")


if __name__ == "__main__":
    main()
