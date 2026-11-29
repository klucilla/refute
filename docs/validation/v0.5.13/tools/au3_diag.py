"""AU3 (#218): the exploratory diagnostic that the blind review of correction 3 proposed (B1, item
d). Labels: exploratory, post hoc, method_status: not_validated. It replaces and reruns no recorded
result.

    au3_diag.py run    # writes au3-diagnostic.json and au3-diagnostic-cases.json

**The question** (logged in the unit before it runs): with the current ``src/`` F1 (no cap
anywhere) and the real M1 geometry, how many of 3,000 null cases does F1 reject under red noise in
duration-width blocks anchored half a duration after the first cadence (RMS 1e-3), for U and for
B6, and what are the median estimated ``sigma_r`` and ``s2``? The reviewer's in-memory check
suggested U itself above 19 of 3,000.

**The cases:** 3,000 nulls per family, U and B6, built exactly as Part S builds a null case of its
anchored cell (``s3_synth.background``: the M1 white recipe from ``default_rng([seed, 222])`` plus
one Gaussian offset per anchored block from ``default_rng([seed, 224, 1])``; ``flux_err``
unchanged; no depth difference). The two families share each seed, so each pair has the same
background and differs only by B6's one heavy baseline cadence.

**The seeds:** ``226,000,000 + i``, i < 3,000. Before any F1 call the run refuses unless this range
is disjoint from every seed range of the prior records ``s3_synth.PRIOR``, from manifest S's
ranges, from Part S's range (224,000,000 to 224,095,299) and from the range reserved to S2
(225,000,000 to 225,095,299); and unless no case's input SHA-256 equals a 64-hex value of those
records or one of manifest S's 36,000 input hashes.

**Per case:** seed, input SHA-256, F1's ``state``, ``reason``, ``oe_box``, ``s2`` and ``sigma_r``.
**Per family:** rejections (``fail``) and ``not_assessed`` of 3,000 with the Wilson interval
(z = 1.959963984540054), and the median, 10th and 90th percentiles of ``sigma_r`` and ``s2``.
Workers: ``s3_synth.workers()`` (10 whenever the 30-minute window touches business hours, else
20, never more than the allowed CPUs minus 2). Offline.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "docs" / "validation" / "v0.5.13" / "tools"))
import s3_synth as s3  # noqa: E402

mc = s3.mc
BASE = 226_000_000
N = 3_000
CHUNK = 250
RMS = 1e-3
FAMILIES = ("U", "B6")
RESERVED = {
    "part_s": [224_000_000, 224_095_299],
    "s2_reserved": [225_000_000, 225_095_299],
}
MANIFEST_S = "docs/validation/v0.5.13/manifests/s3-manifest-s.json"
CODE = [
    "docs/validation/v0.5.13/tools/au3_diag.py",
    *s3.CODE,
]


def cell(family: str) -> dict:
    return {"id": f"{family}-blocks-anchored-0.001", "family": family, "kind": "anchored",
            "rms": RMS}  # fmt: skip


def seeds() -> list[int]:
    return [BASE + i for i in range(N)]


def disjoint(lo: int, hi: int, ranges: list[list[int]]) -> list[list[int]]:
    return [r for r in ranges if not (r[1] < lo or r[0] > hi)]


def build(family: str, seed: int, g=None, labels=None):
    g = g if g is not None else mc.geometry()
    c = cell(family)
    labels = labels if labels is not None else s3.labels_for(g, "anchored")
    return s3.background(g, c, labels, seed)


def chunk_job(args) -> list[dict]:
    from refute.packs.tess.screen_d5 import f1_box  # noqa: PLC0415

    family, start = args
    g = mc.geometry()
    labels = s3.labels_for(g, "anchored")
    rows = []
    for seed in seeds()[start : start + CHUNK]:
        t, f, s = build(family, seed, g, labels)
        res = f1_box(t, f, s, mc.P, mc.T0, mc.T)
        m = res.get("metrics") or {}
        rows.append({"seed": seed, "input_sha256": mc.input_sha256(t, f, s),
                     "state": res["state"], "reason": res["reason"],
                     "oe_box": m.get("oe_box"), "s2": m.get("s2"),
                     "sigma_r": m.get("sigma_r")})  # fmt: skip
    return rows


def quantiles(values: list[float]) -> dict:
    v = np.array([x for x in values if x is not None], dtype=float)
    if v.size == 0:
        return {"n": 0}
    return {"n": int(v.size), "p10": float(np.percentile(v, 10)),
            "median": float(np.median(v)), "p90": float(np.percentile(v, 90))}  # fmt: skip


def summary(rows: list[dict]) -> dict:
    fail = sum(r["state"] == "fail" for r in rows)
    na = sum(r["state"] == "not_assessed" for r in rows)
    return {"n": len(rows), "fail": fail, "not_assessed": na,
            "wilson_95": s3.wilson(fail, len(rows)),
            "null_at_most_19": fail <= s3.NULL_MAX_FAIL and na == 0,
            "sigma_r": quantiles([r["sigma_r"] for r in rows]),
            "s2": quantiles([r["s2"] for r in rows])}  # fmt: skip


def run() -> int:
    lo, hi = BASE, BASE + N - 1
    hexes, ranges = s3.prior_values()
    man_s = json.loads((ROOT / MANIFEST_S).read_text(encoding="utf-8"))
    s_hashes = {h for c in man_s["cells"] for r in c["roles"].values() for h in r["input_sha256"]}
    s_ranges = [r["seeds"] for c in man_s["cells"] for r in c["roles"].values()]
    overlap = disjoint(lo, hi, ranges + s_ranges + list(RESERVED.values()))
    if overlap:
        print(json.dumps({"refused": "the seed range overlaps", "overlap": overlap}))
        return 3
    n = s3.workers()
    jobs = [(fam, start) for fam in FAMILIES for start in range(0, N, CHUNK)]
    with ProcessPoolExecutor(max_workers=n) as pool:
        got = list(pool.map(chunk_job, jobs))
    by_fam: dict[str, list[dict]] = {fam: [] for fam in FAMILIES}
    for (fam, _), rows in zip(jobs, got, strict=True):
        by_fam[fam].extend(rows)
    mine = [r["input_sha256"] for rows in by_fam.values() for r in rows]
    collisions = sorted(set(mine) & (hexes | s_hashes))
    dup = len(mine) - len(set(mine))
    if collisions or dup:
        print(json.dumps({"refused": "input identity", "collisions": len(collisions), "dup": dup}))
        return 3
    g = mc.geometry()
    labels = s3.labels_for(g, "anchored")
    cases_doc = {
        "schema": "refute-v0513-au3-diagnostic-cases-1",
        "labels": ["exploratory", "post hoc", "method_status: not_validated"],
        "rows": by_fam,
    }
    out = Path(os.environ["REFUTE_RUN_OUT"])
    cases_text = json.dumps(cases_doc, indent=0) + "\n"
    (out / "au3-diagnostic-cases.json").write_text(cases_text, encoding="utf-8", newline="\n")
    doc = {
        "schema": "refute-v0513-au3-diagnostic-1",
        "labels": ["exploratory", "post hoc", "method_status: not_validated"],
        "decision": "AU3 (#218): the blind review of correction 3, item B1 (d)",
        "replaces": "nothing: no recorded result is replaced or rerun",
        "question": "U and B6 null rejections of 3,000, and the median sigma_r and s2, under "
        "anchored blocks (RMS 1e-3), with the current src/ F1 (no cap) and the real M1 geometry",
        "code_sha256": {rel: s3.sha_file(rel) for rel in CODE},
        "numpy": np.__version__,
        "geometry": {"cadences": int(g["t"].size), "anchored_blocks": int(labels.max()) + 1},
        "seeds": {
            "null": f"{BASE} + i, i < {N}, shared by U and B6 (paired backgrounds)",
            "white_stream": "default_rng([seed, 222])",
            "red_stream": "default_rng([seed, 224, 1])",
        },  # fmt: skip
        "identity_check": {
            "prior_seed_ranges": len(ranges),
            "manifest_s_ranges": len(s_ranges),
            "reserved": RESERVED,
            "overlapping": overlap,
            "collisions": len(collisions),
            "duplicates_within": dup,
            "manifest_s_hashes": len(s_hashes),
        },  # fmt: skip
        "rule_reference": "Part S's null rule, for reference only: at most 19 of 3,000 and 0 "
        "not_assessed",
        "families": {fam: summary(rows) for fam, rows in by_fam.items()},
        "cases_file_sha256": hashlib.sha256(cases_text.encode("utf-8")).hexdigest(),
        "workers": n,
    }
    (out / "au3-diagnostic.json").write_text(
        json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n"
    )
    print(json.dumps({fam: {k: v for k, v in s.items() if k in ("fail", "not_assessed")}
                      | {"sigma_r_median": s["sigma_r"].get("median")}
                      for fam, s in doc["families"].items()}))  # fmt: skip
    return 0


def main() -> int:
    if len(sys.argv) == 2 and sys.argv[1] == "run":
        return run()
    sys.stderr.write(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
