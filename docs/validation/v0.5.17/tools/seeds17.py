"""v0.5.17 seeds (the charter, section 5; OPEN-V0517, item 1) and their collision check.

    seeds17.py check <out.json>   # every seed v0.5.17 may use, against every prior seed and range

base = SHA-256 of the charter commit's lowercase hex ID (ASCII); a stream's seed is the integer of
the first 16 hex digits of SHA-256('<base>/<ID>/<label>'), with the charter's IDs and the labels
``labels()`` enumerates. Prior seeds: manifest S2's identity check and range (Part S, AU3, AV1,
correction 3's test ranges, the v0.5.12 explorations' recipe ranges), manifest R's slot and stress
seeds, every integer ``seed`` field of v0.5.12's step 4 exploration records, and every seed of
v0.5.16's seed check.
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
CHARTER_COMMIT = "f23f1bb71cae2a4d2d72977366825fffe0db4919"
BASE = hashlib.sha256(CHARTER_COMMIT.encode("ascii")).hexdigest()
IDS = ("v0517-derive", "v0517-verify", "v0517-control", "v0517-het", "v0517-selftest")
POOL = 400
GS = (20, 40, 60, 100)
CELLS = ("white", "6h", "6h-S1", "6h-S2")
SCENARIOS = ("white", "6h")
SELFTEST_LABELS = tuple(f"{kind}-{i}" for kind in ("toy", "timing") for i in range(1, 6))


def seed(measurement_id: str, label: str) -> int:
    if measurement_id not in IDS:
        raise ValueError(measurement_id)
    h = hashlib.sha256(f"{BASE}/{measurement_id}/{label}".encode("ascii")).hexdigest()
    return int(h[:16], 16)


def labels() -> list[tuple[str, str]]:
    """Every (ID, label) the v0.5.17 tools may draw from."""
    out = [("v0517-derive", f"pool/{i}") for i in range(POOL)]
    out += [("v0517-derive", f"check/{kind}/{sc}") for kind in ("contrast", "covariance")
            for sc in SCENARIOS]  # fmt: skip
    out += [("v0517-derive", f"derive/{g}") for g in GS]
    out += [("v0517-verify", f"verify/{g}/{c}") for g in GS for c in CELLS]
    out += [("v0517-control", f"control/{g}") for g in GS]
    out += [("v0517-het", f"het/{g}") for g in GS]
    out += [("v0517-selftest", f"selftest/{lab}/{part}") for lab in SELFTEST_LABELS
            for part in ("pool", "mc", "check")]  # fmt: skip
    return out


def _ints(x, key: str = "") -> list[int]:
    found = []
    if isinstance(x, dict):
        for k, v in x.items():
            found += _ints(v, k)
    elif isinstance(x, list):
        for v in x:
            found += _ints(v, key)
    elif isinstance(x, int) and not isinstance(x, bool) and "seed" in key.lower():
        found.append(x)
    return found


def _json(rel: str):
    return json.loads((ROOT / rel).read_text("utf-8"))


def prior() -> tuple[list[tuple[int, int]], set[int], dict]:
    s2 = _json("docs/validation/v0.5.13/manifests/s3-manifest-s2.json")
    ic = s2["identity_check"]
    ranges = [tuple(r) for r in ic["seed_ranges_checked"]]
    ranges += [tuple(r) for r in ic["declared_prior_ranges"].values()]
    ranges += [tuple(r) for r in ic["correction_3_test_seed_ranges"].values()]
    ranges.append(tuple(s2["seeds"]["range"]))
    singles: set[int] = set()
    sources = {"ranges": len(ranges)}
    r_seeds = _ints(_json("docs/validation/v0.5.13/manifests/s3-manifest-r.json")["stars"])
    singles.update(r_seeds)
    sources["manifest_r_seeds"] = len(r_seeds)
    for p in sorted((ROOT / "docs/validation/v0.5.12/step4").glob("explore-candidate*.json")):
        found = _ints(json.loads(p.read_text("utf-8")))
        singles.update(found)
        sources[p.relative_to(ROOT).as_posix()] = len(found)
    v16 = _json("docs/validation/v0.5.16/d2/seed-check-2.json")["seeds"]
    singles.update(int(v) for v in v16.values())
    sources["v0516_seed_check_2"] = len(v16)
    return ranges, singles, sources


def main() -> int:
    t_cpu = time.process_time()
    if len(sys.argv) != 3 or sys.argv[1] != "check":
        print(__doc__)
        return 2
    out = Path(sys.argv[2])
    if out.exists():
        raise SystemExit(f"refused: {out} exists")
    ranges, singles, sources = prior()
    ours = {f"{i}/{lab}": seed(i, lab) for i, lab in labels()}
    values = list(ours.values())
    collisions = [k for k, v in ours.items() if v in singles or any(a <= v <= b for a, b in ranges)]
    result = {
        "schema": "refute-v0517-seed-check-1",
        "labels": ["exploratory", "method_status: not_validated"],
        "base": BASE,
        "charter_commit": CHARTER_COMMIT,
        "rule": "int(first 16 hex of SHA-256('<base>/<ID>/<label>'))",
        "derived": len(values),
        "duplicates_within": len(values) - len(set(values)),
        "prior_sources": sources,
        "prior_singles": len(singles),
        "collisions": collisions,
        "ok": not collisions and len(values) == len(set(values)),
        "seeds": ours,
        "cpu_seconds": time.process_time() - t_cpu,
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("x", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(result, indent=1) + "\n")
    print(json.dumps({k: result[k] for k in ("derived", "duplicates_within", "prior_singles",
                                             "collisions", "ok", "cpu_seconds")}))  # fmt: skip
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
