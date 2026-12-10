"""C4 (exploratory diagnostic, no verdict): seed sensitivity (lock-spec, section 9).

For each seed the host ran the patched ``s6_inject.py`` and ``s7_tyc_field.py`` in a copy of
the regenerated ``selection/`` folder, ``c4/<seed>/selection``. The baselines are the frozen
``c4_baselines.json`` of the bundle, read from the pinned published summaries after the C1
manifest was committed; the reference files must still carry the recorded SHA-256. Only
integers and band flags leave this module.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

from common import InputError, read_bytes, read_json, sha256_bytes, under

S6 = "selection/out/s6_summary.json"
S7 = "selection/out/s7_summary.json"


def poisson_quantile(mean: float, q: float = 0.99) -> int:
    k, term = 0, math.exp(-mean)
    cdf = term
    while cdf < q:
        k += 1
        term *= mean / k
        cdf += term
    return k


def prop_inside(found_k: int, n_k: int, found: int, n: int) -> bool:
    p = found / n
    pt = min(max(p, 3 / n), 1 - 3 / n)
    return abs(found_k / n_k - p) <= 3 * math.sqrt(pt * (1 - pt) * (1 / n + 1 / n_k))


def _stats(s6, s7) -> dict:
    return {
        "a": int(s7["shifts"]["ge1_within_tight"]),
        "b": int(s7["shifts"]["ge2_within_tight"]),
        "n7": int(s7["shifts"]["n"]),
        "c_found": int(s6["plan"]["found"]),
        "c_n": int(s6["plan"]["n"]),
        "d_found": int(s6["elbadry"]["found"]),
        "d_n": int(s6["elbadry"]["n"]),
    }


def run(seeds_file: Path, baselines_file: Path, reference: Path, c4_root: Path) -> dict:
    seeds = json.loads(Path(seeds_file).read_text(encoding="utf-8"))["seeds"]
    frozen = json.loads(Path(baselines_file).read_text(encoding="utf-8"))
    base = {k: int(v) for k, v in frozen["baseline"].items()}
    try:
        for rel, digest in frozen["files"].items():
            if sha256_bytes(read_bytes(reference / rel)) != digest:
                return {"diagnostic": "C4", "status": "not_run", "seeds": []}
    except InputError:
        return {"diagnostic": "C4", "status": "not_run", "seeds": []}
    qa, qb = poisson_quantile(max(base["a"], 3)), poisson_quantile(max(base["b"], 3))
    rows, inside = [], {"a": 0, "b": 0, "c": 0, "d": 0}
    for seed in seeds:
        try:
            s = _stats(
                read_json(under(c4_root, f"{seed}/{S6}")), read_json(under(c4_root, f"{seed}/{S7}"))
            )
        except (InputError, KeyError, TypeError, ValueError):
            rows.append({"seed": seed, "status": "missing"})
            continue
        flags = {
            "a": s["a"] <= qa,
            "b": s["b"] <= qb,
            "c": s["c_n"] > 0 and prop_inside(s["c_found"], s["c_n"], base["c_found"], base["c_n"]),
            "d": s["d_n"] > 0 and prop_inside(s["d_found"], s["d_n"], base["d_found"], base["d_n"]),
        }
        for k, v in flags.items():
            inside[k] += int(v)
        rows.append(
            {"seed": seed, "status": "reported", **s, **{f"in_{k}": v for k, v in flags.items()}}
        )
    if not any(r["status"] == "reported" for r in rows):
        # no seed ran (the search failed, the copy was refused, or every run failed)
        return {"diagnostic": "C4", "status": "not_run", "seeds": []}
    return {
        "diagnostic": "C4",
        "status": "reported",
        "baseline": base,
        "band_a": qa,
        "band_b": qb,
        "seeds_inside": inside,
        "seeds": rows,
    }
