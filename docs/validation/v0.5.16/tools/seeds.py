"""v0.5.16 seeds (the charter, section 4, step 2; OPEN-V0516, item 3(a)) and their collision check.

    seeds.py check <out.json>   # every seed D2 may use, against every prior recorded seed and range

base = SHA-256 of the charter commit's lowercase hex ID (ASCII); a stream's seed is the integer of
the first 16 hex digits of SHA-256('<base>/<measurement ID>/<label>'), with the IDs ``v0516-d2``
and ``v0516-d2f`` and the labels the D2 tool declares (``labels()``). Prior seeds: the ranges and
seeds recorded in manifest S2's identity check (Part S, AU3, AV1, correction 3's test ranges, the
prior ranges it checked), S2's own range, manifest R's slot and stress seeds, and every integer
``seed`` field of v0.5.12's step 4 exploration records.
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
APPROVAL_COMMIT = "c80110d54a1b068676ae2bcfb9de8043a692cc23"
BASE = hashlib.sha256(APPROVAL_COMMIT.encode("ascii")).hexdigest()
IDS = ("v0516-d2", "v0516-d2f")
SCENARIOS = ("white", "ar1-0.0003-1h", "ar1-0.0003-6h", "ar1-0.001-1h", "ar1-0.001-6h")
POOL = 400


def seed(measurement_id: str, label: str) -> int:
    if measurement_id not in IDS:
        raise ValueError(measurement_id)
    h = hashlib.sha256(f"{BASE}/{measurement_id}/{label}".encode("ascii")).hexdigest()
    return int(h[:16], 16)


def labels() -> list[tuple[str, str]]:
    """Every (ID, label) the D2 tool may draw from."""
    out = [("v0516-d2", f"geometry/{s}") for s in range(POOL)]
    out += [("v0516-d2", f"mc/{sc}/{m}") for sc in SCENARIOS for m in range(1, 101)]
    out += [("v0516-d2", f"heterogeneity/{sd}") for sd in ("0.1", "0.2")]
    out += [("v0516-d2", f"selftest/{k}") for k in ("geometry", "mc", "d2f")]
    out += [("v0516-d2f", f"contrast/{sc}") for sc in SCENARIOS]
    out += [("v0516-d2f", f"covariance/{sc}") for sc in SCENARIOS]
    return out


def selftest_offsets() -> dict[str, int]:
    """The self-test's offset seeds (Codex D1 round, non-blocking): its 10 toy stars use the
    ``selftest/geometry`` seed plus 0 to 9, and its covariance check the ``selftest/d2f`` seed
    plus 1; its two scenarios share the ``selftest/mc`` stream on purpose (a toy run)."""
    out = {f"v0516-d2/selftest/geometry+{i}": seed("v0516-d2", "selftest/geometry") + i
           for i in range(1, 10)}  # fmt: skip
    out["v0516-d2/selftest/d2f+1"] = seed("v0516-d2", "selftest/d2f") + 1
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


def prior() -> tuple[list[tuple[int, int]], set[int], dict]:
    s2 = json.loads(
        (ROOT / "docs/validation/v0.5.13/manifests/s3-manifest-s2.json").read_text("utf-8")
    )
    ic = s2["identity_check"]
    ranges = [tuple(r) for r in ic["seed_ranges_checked"]]
    ranges += [tuple(r) for r in ic["declared_prior_ranges"].values()]
    ranges += [tuple(r) for r in ic["correction_3_test_seed_ranges"].values()]
    ranges.append(tuple(s2["seeds"]["range"]))
    singles: set[int] = set()
    sources = {}
    mr = json.loads(
        (ROOT / "docs/validation/v0.5.13/manifests/s3-manifest-r.json").read_text("utf-8")
    )
    r_seeds = _ints(mr["stars"])
    singles.update(r_seeds)
    sources["manifest_r_seeds"] = len(r_seeds)
    for p in sorted((ROOT / "docs/validation/v0.5.12/step4").glob("explore-candidate*.json")):
        found = _ints(json.loads(p.read_text("utf-8")))
        singles.update(found)
        sources[p.relative_to(ROOT).as_posix()] = len(found)
    sources["ranges"] = len(ranges)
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
    ours.update(selftest_offsets())
    values = list(ours.values())
    collisions = [k for k, v in ours.items() if v in singles or any(a <= v <= b for a, b in ranges)]
    result = {
        "schema": "refute-v0516-seed-check-1",
        "base": BASE,
        "approval_commit": APPROVAL_COMMIT,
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
    out.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: result[k] for k in ("derived", "duplicates_within", "prior_singles",
                                             "collisions", "ok", "cpu_seconds")}))  # fmt: skip
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
