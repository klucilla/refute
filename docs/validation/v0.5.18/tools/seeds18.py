"""v0.5.18 seeds (the charter, section 4; OPEN-V0518, item 1) and their collision check.

    seeds18.py check <out.json>   # every seed v0.5.18 may draw, against every prior seed and range

Labels: exploratory, method_status: not_validated.

base = SHA-256 of the approved charter commit's lowercase hex ID (ASCII); a stream's seed is the
integer of the first 16 hex digits of SHA-256('<base>/<ID>/<label>'), with the IDs and labels that
``labels()`` enumerates (the D1 record, section 6). Prior seeds: v0.5.17's own (its seed check 2)
and every prior source v0.5.17 checked (``seeds17.prior``: manifest S2's ranges, manifest R's slot
and stress seeds, v0.5.12's explorations, v0.5.16's seeds). The geometry pool's seeds
(``v0517-derive/pool/<i>``) are reused on purpose (the charter, section 4: "its fixed synthetic
geometry pool"): they are listed as reused, never as new streams. Panel R's own seeds (NR-R5
rebuilds its recorded inputs) are prior seeds, never drawn anew.
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "docs/validation/v0.5.17/tools"))
import seeds17  # noqa: E402

CHARTER_COMMIT = "2cb2b8999e03549a933309a2fb6875c0305b0f66"  # OPEN-V0518, item 1
BASE = hashlib.sha256(CHARTER_COMMIT.encode("ascii")).hexdigest()
IDS = ("v0518-measure", "v0518-dt", "v0518-nrr5", "v0518-selftest")
CELLS = ("W", "R6", "R6-S1", "R6-S2")
MAX_REPLICATES = 2000  # an upper bound of any replicate count D1 may fix (enumerated for the check)
DT_REFERENCE_STARS = 20  # R6-dt's reference simulations: pool stars 0..19 (D1, section 4)
NRR5_CLASSES = ("quiet", "active")
NRR5_ARMS = ("null", "red")
SELFTEST_LABELS = tuple(f"timing-{i}" for i in range(1, 6))
TIMING_OCCURRENCES = 40  # per cell, at most (D1, section 7)
TIMING_DT = 20  # AM2 star occurrences, at most
V0517_SEED_CHECK = "docs/validation/v0.5.17/seed-check-2.json"
POOL_STARS = 400


def seed(measurement_id: str, label: str) -> int:
    if measurement_id not in IDS:
        raise ValueError(measurement_id)
    h = hashlib.sha256(f"{BASE}/{measurement_id}/{label}".encode("ascii")).hexdigest()
    return int(h[:16], 16)


def pool_seed(i: int) -> int:
    """The v0.5.17 geometry pool's seed of star i (reused on purpose, never a new stream)."""
    if not 0 <= i < POOL_STARS:
        raise ValueError(i)
    return seeds17.seed("v0517-derive", f"pool/{i}")


def replicate_seed(cell: str, r: int) -> int:
    """One stream per (cell, replicate): its panel draw, losses, stresses and noise, in order."""
    if cell not in CELLS or not 0 <= r < MAX_REPLICATES:
        raise ValueError(f"{cell}/{r}")
    return seed("v0518-measure", f"rep/{cell}/{r}")


def dt_reference_seed(i: int) -> int:
    if not 0 <= i < DT_REFERENCE_STARS:
        raise ValueError(i)
    return seed("v0518-dt", f"reference/{i}")


def nrr5_seed(cls: str, arm: str) -> int:
    """NR-R5's star-bootstrap stream; the same resamples serve both versions (D1, section 5)."""
    if cls not in NRR5_CLASSES or arm not in NRR5_ARMS:
        raise ValueError(f"{cls}/{arm}")
    return seed("v0518-nrr5", f"bootstrap/{cls}/{arm}")


def selftest_parts(label: str) -> list[str]:
    if label not in SELFTEST_LABELS:
        raise ValueError(f"undeclared self-test label: {label}")
    parts = [f"{cell}/{j}" for cell in CELLS for j in range(TIMING_OCCURRENCES)]
    return parts + [f"dt/{j}" for j in range(TIMING_DT)] + ["pick"]


def selftest_seed(label: str, part: str) -> int:
    if part not in selftest_parts(label):
        raise ValueError(f"undeclared self-test part: {label}/{part}")
    return seed("v0518-selftest", f"selftest/{label}/{part}")


def labels() -> list[tuple[str, str]]:
    """Every (ID, label) the v0.5.18 tools may draw from."""
    out = [("v0518-measure", f"rep/{c}/{r}") for c in CELLS for r in range(MAX_REPLICATES)]
    out += [("v0518-dt", f"reference/{i}") for i in range(DT_REFERENCE_STARS)]
    out += [("v0518-nrr5", f"bootstrap/{c}/{a}") for c in NRR5_CLASSES for a in NRR5_ARMS]
    out += [
        ("v0518-selftest", f"selftest/{lab}/{p}")
        for lab in SELFTEST_LABELS
        for p in selftest_parts(lab)
    ]
    return out


def prior() -> tuple[list[tuple[int, int]], set[int], dict]:
    ranges, singles, sources = seeds17.prior()
    v17 = json.loads((ROOT / V0517_SEED_CHECK).read_text("utf-8"))["seeds"]
    singles = set(singles) | {int(v) for v in v17.values()}
    sources = {**sources, "v0517_seed_check_2": len(v17)}
    return ranges, singles, sources


def check() -> dict:
    t_cpu = time.process_time()
    ranges, singles, sources = prior()
    reused = {f"v0517-derive/pool/{i}": pool_seed(i) for i in range(POOL_STARS)}
    # the reused pool seeds must be among v0.5.17's recorded seeds (the same streams, on purpose)
    reused_recorded = all(v in singles for v in reused.values())
    ours = {f"{i}/{lab}": seed(i, lab) for i, lab in labels()}
    values = list(ours.values())
    collisions = [k for k, v in ours.items() if v in singles or any(a <= v <= b for a, b in ranges)]
    return {
        "schema": "refute-v0518-seed-check-1",
        "labels": ["exploratory", "method_status: not_validated"],
        "base": BASE,
        "charter_commit": CHARTER_COMMIT,
        "rule": "int(first 16 hex of SHA-256('<base>/<ID>/<label>'))",
        "derived": len(values),
        "duplicates_within": len(values) - len(set(values)),
        "prior_sources": sources,
        "prior_singles": len(singles),
        "prior_ranges": len(ranges),
        "collisions": collisions,
        "reused_pool_seeds": len(reused),
        "reused_pool_seeds_recorded_in_v0517": reused_recorded,
        "ok": not collisions and len(values) == len(set(values)) and reused_recorded,
        "seeds_sha256": hashlib.sha256(
            json.dumps(ours, sort_keys=True).encode("ascii")
        ).hexdigest(),
        "cpu_seconds": time.process_time() - t_cpu,
    }


def main() -> int:
    if len(sys.argv) != 3 or sys.argv[1] != "check":
        print(__doc__)
        return 2
    out = Path(sys.argv[2])
    if out.exists():
        raise SystemExit(f"refused: {out} exists")
    result = check()
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("x", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(result, indent=1) + "\n")
    keys = ("derived", "duplicates_within", "prior_singles", "collisions", "ok", "cpu_seconds")
    print(json.dumps({k: result[k] for k in keys}))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
