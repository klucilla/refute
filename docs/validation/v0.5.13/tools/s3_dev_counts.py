"""Step 3 (#224), unit ``s3-dev-counts``: the DEV-H and DEV-T counts from the committed
per-product exposure evidence, under the approved plan's rule (AN2, AN3; #218). It reads only
committed files; no light curve, no Drive path and no network.

Inputs:
- ``docs/validation/v0.5.13/step3/drive-evidence.json`` (the AN2 unit's output);
- ``docs/validation/v0.5.6/part-b-records.json`` (each record's ``light_curve_manifest``);
- the committed catalogue snapshots: TOI (``calibration/v0.4/inputs/toi.csv``,
  ``calibration/v0.5/inputs/toi.csv``, ``calibration/pool_snapshot/exofop_toi.csv``), CTOI
  (``calibration/v0.4/inputs/ctoi.csv``) and known planet hosts
  (``calibration/v0.4/inputs/pscomppars.csv``, ``calibration/v0.5/inputs/pscomppars.csv``,
  ``calibration/pool_snapshot/pscomppars_host_tic_ids.csv``).

Per TIC: its evidence (SPOC 2-minute light curves, sector and SHA-256, deduplicated by file; the
same file with two hashes is a conflict and fails closed), and its catalogue matches. A TIC in
any TOI snapshot is a DEV-T candidate; a TIC in none of the TOI, CTOI or host snapshots is a DEV-H
candidate; the v0.4 controls (``controls-s2``) are excluded by their own record. Eligibility stays
fail-closed where a required input is not available here: the full route (d1) census lists (on the
Drive, outside AN1's paths) and, for DEV-H, the EB catalogues (not in git). Output:
``dev-counts.json``. Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import csv
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
EVIDENCE = "docs/validation/v0.5.13/step3/drive-evidence.json"
PART_B = "docs/validation/v0.5.6/part-b-records.json"
TOI = [
    "calibration/v0.4/inputs/toi.csv",
    "calibration/v0.5/inputs/toi.csv",
    "calibration/pool_snapshot/exofop_toi.csv",
]
CTOI = ["calibration/v0.4/inputs/ctoi.csv"]
HOSTS = [
    "calibration/v0.4/inputs/pscomppars.csv",
    "calibration/v0.5/inputs/pscomppars.csv",
    "calibration/pool_snapshot/pscomppars_host_tic_ids.csv",
]
TIC_COLUMNS = ("TIC ID", "tic_id", "TIC")
LC = re.compile(r"^tess(\d{13})-s(\d{4})-(\d{16})-(\d{4})-s_lc\.fits$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
DIGITS = re.compile(r"(\d+)")
CONTROLS = "controls-s2/"
UNRESOLVED_D1 = "route (d1) census lists not readable under AN1 (Drive, outside the five paths)"
UNRESOLVED_EB = "EB catalogues (TESS-EB, Gaia DR3 EB) not in git"


def tic_set(rel: str) -> set[int]:
    with (ROOT / rel).open(encoding="utf-8", newline="") as fh:
        rows = csv.reader(line for line in fh if not line.startswith("#"))
        header = next(rows)
        cols = [i for i, h in enumerate(header) if h.strip() in TIC_COLUMNS]
        if len(cols) != 1:
            raise SystemExit(f"{rel}: no single TIC column")
        out = set()
        for row in rows:
            if len(row) > cols[0]:
                m = DIGITS.search(row[cols[0]])
                if m:
                    out.add(int(m.group(1)))
        return out


def main() -> int:
    toi = set().union(*(tic_set(r) for r in TOI))
    ctoi = set().union(*(tic_set(r) for r in CTOI))
    hosts = set().union(*(tic_set(r) for r in HOSTS))

    stars: dict[int, dict] = {}

    def add(tic, sector, file, sha, source):
        s = stars.setdefault(tic, {"files": {}, "sources": set(), "controls": False})
        s["sources"].add(source)
        s["files"].setdefault(file, {"sector": sector, "sha256": set()})["sha256"].add(sha)

    ev = json.loads((ROOT / EVIDENCE).read_text(encoding="utf-8"))
    per_archive = {}
    for a in ev["archives"]:
        per_archive[a["name"]] = {"verified": a["verified"], "products": 0, "tics": set()}
        if not a["verified"]:
            continue
        for p in a.get("products", []):
            add(p["tic"], p["sector"], p["file"], p["sha256"], a["name"])
            per_archive[a["name"]]["products"] += 1
            per_archive[a["name"]]["tics"].add(p["tic"])
            if p["member"].startswith(CONTROLS):
                stars[p["tic"]]["controls"] = True

    part_b = json.loads((ROOT / PART_B).read_text(encoding="utf-8"))
    pb_files = 0
    for rec in part_b["records"]:
        c = rec["content"]
        tic = int(c["tic_id"])
        for f in c.get("light_curve_manifest") or []:
            base = str(f.get("name") or "").rsplit("/", 1)[-1]
            m = LC.match(base)
            if not m or int(m.group(3)) != tic or f.get("sector") != int(m.group(2)):
                continue
            if not HEX64.match(str(f.get("sha256") or "")):
                continue
            add(tic, int(m.group(2)), base, f["sha256"], "v0.5.6 part B records")
            pb_files += 1

    rows = []
    for tic in sorted(stars):
        s = stars[tic]
        conflicts = sorted(f for f, v in s["files"].items() if len(v["sha256"]) > 1)
        in_toi, in_ctoi, in_host = tic in toi, tic in ctoi, tic in hosts
        if s["controls"]:
            pool, reasons = None, ["v0.4 control (a known planet or false positive)"]
        elif in_toi:
            pool, reasons = "DEV-T", []
        elif in_ctoi or in_host:
            pool, reasons = None, ["CTOI or known planet host, not a TOI"]
        else:
            pool, reasons = "DEV-H", []
        if conflicts:
            reasons.append("the same file with two SHA-256 values")
        blockers = [UNRESOLVED_D1] + ([UNRESOLVED_EB] if pool == "DEV-H" else [])
        rows.append(
            {
                "tic": tic,
                "pool_candidate": pool,
                "sources": sorted(s["sources"]),
                "spoc_2min_files": len(s["files"]),
                "sectors": sorted({v["sector"] for v in s["files"].values()}),
                "toi": in_toi,
                "ctoi": in_ctoi,
                "known_host": in_host,
                "excluded": reasons,
                "unresolved": blockers if pool and not reasons else [],
                "eligible": False,
            }
        )

    def count(pool):
        cand = [r for r in rows if r["pool_candidate"] == pool and not r["excluded"]]
        return {"candidates": len(cand), "eligible_now": 0, "screenable_cap": 40}

    out = {
        "schema": "refute-v0513-s3-dev-counts-1",
        "mode": "exploratory",
        "method_status": "not_validated",
        "decision": "AN2/AN3 (#218)",
        "per_archive": {
            k: {"verified": v["verified"], "products": v["products"], "tics": len(v["tics"])}
            for k, v in per_archive.items()
        },
        "part_b_files": pb_files,
        "pools": {"DEV-H": count("DEV-H"), "DEV-T": count("DEV-T")},
        "dev_h_from_drive": sorted(
            r["tic"]
            for r in rows
            if r["pool_candidate"] == "DEV-H"
            and not r["excluded"]
            and any(x.endswith(".zip") for x in r["sources"])
        ),  # fmt: skip
        "fail_closed": [UNRESOLVED_D1, UNRESOLVED_EB + " (DEV-H only)"],
        "stars": rows,
    }
    text = json.dumps(out, indent=1) + "\n"
    (Path(os.environ["REFUTE_RUN_OUT"]) / "dev-counts.json").write_text(
        text, encoding="utf-8", newline="\n"
    )
    brief = {k: out[k] for k in ("per_archive", "part_b_files", "pools", "dev_h_from_drive")}
    sys.stdout.write(json.dumps(brief, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
