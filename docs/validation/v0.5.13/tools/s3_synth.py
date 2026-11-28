"""Step 3 (#224), Part S: the synthetic families under correlated noise (the approved plan,
sections 2 and 8 item 1; AM, AO7, #218).

    s3_synth.py freeze                      # manifest S's content: cells, seeds, pairing,
                                            # control depths, every case's input SHA-256
    s3_synth.py run <manifest> <part>       # F1 on every case, in resumable batches
    s3_synth.py decide <manifest>           # the frozen rule, from the batch records only

**The geometry and the white recipes** are the frozen v0.5.12 M1 ones
(``docs/validation/v0.5.12/step1/m1_common.py``): two sectors, 37,440 cadences, a 0.002 box at
P = 3.7 d, T0 = 1326.3, T = 2.5 h; flux ``box + sigma_i z_i`` with z from
``default_rng([seed, 222])``; ``flux_err = sigma_i``; families U and B6.

**The ten cells:**
- eight AR(1) cells, {U, B6} x RMS {3e-4, 1e-3} x tau {1 h, 6 h}: stationary Gaussian AR(1)
  added to the flux, ``rho = exp(-dt/tau)`` between successive observed cadences (gaps
  included), its innovations from ``default_rng([seed, 224, 1])``;
- two B6 block cells at RMS 1e-3, one Gaussian offset per block (``default_rng([seed, 224,
  1])``): ``aligned``, the v0.5.12 rule (``docs/validation/v0.5.12/step4/explore_candidate3.py``,
  ``blocks``: each transit epoch's window is one block, every other cadence its width-T bin from
  the first time); ``anchored``, width-T blocks anchored half a duration after the first cadence
  (``floor((t - t_first - T/2)/T)``), with no transit-aligned override.
``flux_err`` is never changed by the red noise.

**The cases per cell:** 3,000 nulls (equal depths), each with its own seed; 300 control pairs,
each with ONE background seed that draws its white and red noise once; on that background, the
white control adds ``5 sqrt(1/W_odd + 1/W_even)`` to the odd depth and the red control adds
``5 sqrt(1/W_odd + 1/W_even + Var_red(odd_mean - even_mean))``, with the fixed inverse-variance
weights W over each parity's in-transit cadences and the generating covariance
(``RMS^2 exp(-|dt|/tau)``, or ``RMS^2`` within a block). Neither depth uses an F1 output.

**The seeds:** null ``224,000,000 + 10,000 c + i`` (i < 3,000), control background
``224,005,000 + 10,000 c + j`` (j < 300), for cell index c = 0..9: disjoint by cell and by role,
and disjoint from every prior range (checked at freeze, from the prior records).

**The input identity:** the SHA-256 of each case's realized (time, flux, flux_err) arrays
(``m1_common.input_sha256``), frozen before any F1 call and compared with every 64-hex value in
the prior case records (M1, M2 and its control, v0.5.11's recount) and with the realized inputs
of the three v0.5.12 explorations, rebuilt from their archived recipes with no score; every seed
range in the prior records (nested keys included) must be disjoint; a collision, a duplicate or
an overlap refuses the freeze, which then writes no manifest. ``freeze --expect <first
manifest>`` also refuses unless every cell's depths and ordered input hashes, by arm, equal the
pinned first freeze's. A control pair's background is drawn once and both arms are built from it.

**The run** starts only if the code files of ``code_sha256`` are unchanged and
``s3_gate.check("synth", <manifest>)`` passes: the committed approval record written by
``s3_approval.py`` from the maintainer's unedited #218 comment holding
``APPROVE-S3-SYNTH <manifest S's SHA-256>`` alone on a line, and manifest S's passed order-proof
receipt. F1 (``refute.packs.tess.screen_d5.f1_box``) at the injected ephemeris (P, T0, T).
Batches of 500 cases (cell, role, chunk); each batch is marked by an exclusive, fsynced
``<batch>.started``, rebuilds all its cases and refuses on any input-hash difference BEFORE its
first F1 call, appends each scored row to ``<batch>.partial.jsonl`` as it goes, and writes
``<batch>.json`` atomically with the SHA-256 of its content and the manifest's SHA-256. Each
worker checks that the manifest's bytes still have the gated SHA-256. The part dispatches no
further wave after a refusal, and takes one snapshot of the worker limit. The decision requires
the ten expected cells and exactly 3,000, 300 and 300 checked rows per cell, from one snapshot of
the manifest's bytes, and cites M2's recorded white-only regression. A resumed run reuses a
batch record only if its hash, the manifest's SHA-256 and its input hashes check, and refuses
if a batch started without its record (a rerun needs its own approval). A part stops starting
batches after 25 minutes. Workers: at most 10 whenever the 30-minute window from the start
touches business hours (Monday to Friday, 08:00 to 18:00 local), at most 20 otherwise, and
never more than the allowed CPUs minus 2.

**The rule** (frozen): z = 1.959963984540054 (reported Wilson intervals); every null cell at most
19 F1 rejections (``fail``) of 3,000 and zero ``not_assessed``; every red-control cell at least 281
rejections of 300 and zero ``not_assessed``. The white control is reported beside the red one.
Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "docs" / "validation" / "v0.5.12" / "step1"))
sys.path.insert(0, str(ROOT / "docs" / "validation" / "v0.5.12" / "step4"))
sys.path.insert(0, str(ROOT / "docs" / "validation" / "v0.5.13" / "tools"))
import explore_candidate3 as ec3  # noqa: E402
import m1_common as mc  # noqa: E402

SCHEMA = "refute-v0513-s3-manifest-s-1"
Z = 1.959963984540054
BASE = 224_000_000
CELL_STRIDE = 10_000
PAIR_OFFSET = 5_000
N_NULL = 3_000
N_PAIRS = 300
RED_STREAM = (224, 1)
BATCH = 500
PART_SECONDS = 25 * 60
NULL_MAX_FAIL = 19
RED_MIN_FAIL = 281
CELLS = [
    *(
        {"id": f"{fam}-ar1-{rms:g}-{tau}h", "family": fam, "kind": "ar1", "rms": rms, "tau_h": tau}
        for fam in ("U", "B6")
        for rms in (3e-4, 1e-3)
        for tau in (1, 6)
    ),
    {"id": "B6-blocks-aligned-0.001", "family": "B6", "kind": "aligned", "rms": 1e-3},
    {"id": "B6-blocks-anchored-0.001", "family": "B6", "kind": "anchored", "rms": 1e-3},
]
PRIOR = [
    "docs/validation/v0.5.12/step1/m1-inputs.json",
    "docs/validation/v0.5.12/step4/m2-inputs.json",
    "docs/validation/v0.5.12/step4/explore-candidate.json",
    "docs/validation/v0.5.12/step4/explore-candidate2.json",
    "docs/validation/v0.5.12/step4/explore-candidate3.json",
    "docs/validation/v0.5.11/recount/recount.json",
    "docs/validation/v0.5.13/manifests/s3-costprobe-manifest.json",
]
CODE = [
    "docs/validation/v0.5.13/tools/s3_synth.py",
    "docs/validation/v0.5.13/tools/s3_gate.py",
    "docs/validation/v0.5.12/step1/m1_common.py",
    "docs/validation/v0.5.12/step4/explore_candidate3.py",
    "docs/validation/v0.5.12/step4/explore_candidate.py",
    "docs/validation/v0.5.12/step4/explore_candidate2.py",
    "src/refute/packs/tess/screen_d5.py",
    "src/refute/packs/tess/synthetic.py",
    "uv.lock",
]
HEX64 = re.compile(r"\b[0-9a-f]{64}\b")
M2_SUMMARY = "docs/validation/v0.5.12/step4/m2-summary.json"
EXPECTED_N = {"null": N_NULL, "white": N_PAIRS, "red": N_PAIRS}


# --- the noise -----------------------------------------------------------------------------------


def ar1(t: np.ndarray, rms: float, tau: float, rng: np.random.Generator) -> np.ndarray:
    """Stationary Gaussian AR(1), rho = exp(-dt/tau) between successive cadences."""
    z = rng.standard_normal(t.size)
    x = np.empty(t.size)
    x[0] = rms * z[0]
    rho = np.exp(-np.diff(t) / tau)
    innov = rms * np.sqrt(1.0 - rho * rho) * z[1:]
    for i in range(1, t.size):
        x[i] = rho[i - 1] * x[i - 1] + innov[i - 1]
    return x


def anchored_blocks(t: np.ndarray) -> np.ndarray:
    key = np.floor((t - (t.min() + mc.T / 2.0)) / mc.T).astype(np.int64)
    return np.unique(key, return_inverse=True)[1].ravel()


def labels_for(g: dict, kind: str) -> np.ndarray | None:
    if kind == "aligned":
        return ec3.blocks(g)
    if kind == "anchored":
        return anchored_blocks(g["t"])
    return None


def red_noise(g: dict, cell: dict, labels, seed: int) -> np.ndarray:
    rng = np.random.default_rng([seed, *RED_STREAM])
    if cell["kind"] == "ar1":
        return ar1(g["t"], cell["rms"], cell["tau_h"] / 24.0, rng)
    return cell["rms"] * rng.standard_normal(int(labels.max()) + 1)[labels]


def ar1_contrast_var(t: np.ndarray, d: np.ndarray, rms: float, tau: float) -> float:
    """sum_ij d_i d_j rms^2 exp(-|t_i - t_j|/tau), by a forward recursion (t sorted)."""
    acc, total, prev = 0.0, 0.0, None
    for ti, di in zip(t, d, strict=True):
        acc = di + (acc * math.exp(-(ti - prev) / tau) if prev is not None else 0.0)
        total += di * acc
        prev = ti
    return rms * rms * (2.0 * total - float(np.sum(d * d)))


def block_contrast_var(labels: np.ndarray, d: np.ndarray, rms: float) -> float:
    sums = np.bincount(labels, weights=d)
    return rms * rms * float(np.sum(sums * sums))


def control_depths(g: dict, cell: dict, labels) -> dict:
    s = mc.sigmas(g, cell["family"])
    w = 1.0 / s**2
    k = np.floor((g["t"] - mc.T0) / mc.P + 0.5)
    odd_in = g["intr"] & (np.mod(k, 2) == 1)
    even_in = g["intr"] & (np.mod(k, 2) == 0)
    w_odd, w_even = float(w[odd_in].sum()), float(w[even_in].sum())
    sel = g["intr"]
    d = np.where(odd_in[sel], w[sel] / w_odd, -w[sel] / w_even)
    if cell["kind"] == "ar1":
        var_red = ar1_contrast_var(g["t"][sel], d, cell["rms"], cell["tau_h"] / 24.0)
    else:
        var_red = block_contrast_var(labels[sel], d, cell["rms"])
    white = 5.0 * math.sqrt(1.0 / w_odd + 1.0 / w_even)
    red = 5.0 * math.sqrt(1.0 / w_odd + 1.0 / w_even + var_red)
    return {"W_odd": w_odd, "W_even": w_even, "var_red": var_red, "white": white, "red": red}


# --- the cases -----------------------------------------------------------------------------------


def null_seed(c: int, i: int) -> int:
    return BASE + CELL_STRIDE * c + i


def pair_seed(c: int, j: int) -> int:
    return BASE + CELL_STRIDE * c + PAIR_OFFSET + j


def roles(c: int) -> list[tuple[str, list[int]]]:
    pairs = [pair_seed(c, j) for j in range(N_PAIRS)]
    return [
        ("null", [null_seed(c, i) for i in range(N_NULL)]),
        ("white", pairs),
        ("red", pairs),
    ]


def background(g, cell, labels, seed):
    """The white (M1 recipe) plus red background of one seed, drawn once."""
    t, f, s = mc.curve(g, cell["family"], seed)
    return t, f + red_noise(g, cell, labels, seed), s


def arm(g, bg, depths, role):
    t, f, s = bg
    if role != "null":
        k = np.floor((t - mc.T0) / mc.P + 0.5)
        f = f - np.where(g["intr"] & (np.mod(k, 2) == 1), depths[role], 0.0)
    return t, f, s


def case(g, cell, labels, depths, role, seed):
    return arm(g, background(g, cell, labels, seed), depths, role)


def freeze_cell(c: int) -> dict:
    g = mc.geometry()
    cell = CELLS[c]
    labels = labels_for(g, cell["kind"])
    depths = control_depths(g, cell, labels)
    out = {"cell": cell, "index": c, "depths": depths, "roles": {}}
    rs = dict(roles(c))
    nulls = [mc.input_sha256(*case(g, cell, labels, depths, "null", s)) for s in rs["null"]]
    white, red = [], []
    for s in rs["white"]:
        bg = background(g, cell, labels, s)
        white.append(mc.input_sha256(*arm(g, bg, depths, "white")))
        red.append(mc.input_sha256(*arm(g, bg, depths, "red")))
    for role, hashes in (("null", nulls), ("white", white), ("red", red)):
        out["roles"][role] = {"seeds": [rs[role][0], rs[role][-1]], "input_sha256": hashes}
    if labels is not None:
        out["blocks"] = int(labels.max()) + 1
    return out


def explore_job(args) -> tuple[str, str, list[str]]:
    """The realized-input SHA-256 of every case of one v0.5.12 exploration and family, rebuilt
    from its archived recipe (no score is computed)."""
    import explore_candidate as ec1  # noqa: PLC0415
    import explore_candidate2 as ec2  # noqa: PLC0415

    which, fam = args
    g = mc.geometry()
    k = np.floor((g["t"] - mc.T0) / mc.P + 0.5)
    odd_in = g["intr"] & (np.mod(k, 2) == 1)
    even_in = g["intr"] & (np.mod(k, 2) == 0)
    hashes = []
    if which in ("explore-candidate", "explore-candidate2"):
        mod = ec1 if which == "explore-candidate" else ec2
        w = 1.0 / mc.sigmas(g, fam) ** 2
        extra = 5.0 * math.sqrt(1.0 / w[odd_in].sum() + 1.0 / w[even_in].sum())
        for seeds, depth in ((mod.NULL_SEEDS, None), (mod.SENS_SEEDS, extra)):
            for s in seeds:
                hashes.append(mc.input_sha256(*mc.curve(g, fam, s, depth_odd_extra=depth)))
    else:
        labels = ec3.blocks(g)
        w = 1.0 / ec3.sigmas(g, fam) ** 2
        extra = 5.0 * math.sqrt(1.0 / w[odd_in].sum() + 1.0 / w[even_in].sum())
        for j, red in enumerate(ec3.RED):
            for seeds, depth in ((ec3.null_seeds(j), None), (ec3.sens_seeds(j), extra)):
                for s in seeds:
                    hashes.append(mc.input_sha256(*ec3.curve(g, labels, fam, s, red, depth)))
    return which, fam, hashes


def explore_jobs() -> list[tuple[str, str]]:
    return [
        *(("explore-candidate", f) for f in mc.FAMILIES),
        *(("explore-candidate2", f) for f in mc.FAMILIES),
        *(("explore-candidate3", f) for f in ec3.FAMILIES),
    ]


def workers() -> int:
    from refute.core.runner import default_workers  # noqa: PLC0415

    def business(t: datetime) -> bool:
        return t.weekday() < 5 and 8 <= t.hour < 18

    # the cap is 10 whenever the metered window (up to 30 minutes from now) touches business
    # hours (Codex's manifest S round 2, finding 4)
    now = datetime.now()
    window = [now + timedelta(minutes=m) for m in range(0, 31)]
    limit = 10 if any(business(t) for t in window) else 20
    return max(1, min(limit, default_workers()))


def prior_values() -> tuple[set[str], list[list[int]]]:
    hexes, ranges = set(), []

    def walk(node, path=()):
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, (*path, str(k)))
        elif isinstance(node, list):
            if (
                any("seed" in p.lower() for p in path)
                and len(node) == 2
                and all(isinstance(x, int) and not isinstance(x, bool) for x in node)
            ):
                ranges.append([node[0], node[1]])
            for v in node:
                walk(v, path)

    for rel in PRIOR:
        text = (ROOT / rel).read_text(encoding="utf-8")
        hexes |= set(HEX64.findall(text))
        walk(json.loads(text))
    return hexes, ranges


def sha_file(rel: str) -> str:
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def freeze(expect_rel: str | None = None) -> int:
    n = workers()
    with ProcessPoolExecutor(max_workers=n) as pool:
        cells = list(pool.map(freeze_cell, range(len(CELLS))))
        explored = list(pool.map(explore_job, explore_jobs()))
    hexes, ranges = prior_values()
    explore = {}
    for which, fam, hs in explored:
        e = explore.setdefault(which, {"cases": 0, "families": [], "hashes": []})
        e["cases"] += len(hs)
        e["families"].append(fam)
        e["hashes"] += hs
    explore_hexes = {h for e in explore.values() for h in e["hashes"]}
    explore_report = {
        k: {
            "cases": v["cases"],
            "families": v["families"],
            "hashes_sha256": hashlib.sha256("\n".join(v["hashes"]).encode()).hexdigest(),
        }
        for k, v in explore.items()
    }
    mine = [h for c in cells for r in c["roles"].values() for h in r["input_sha256"]]
    collisions = sorted(set(mine) & (hexes | explore_hexes))
    mismatch = None
    if expect_rel:
        first = json.loads((ROOT / expect_rel).read_text(encoding="utf-8"))
        for a, b in zip(first["cells"], cells, strict=True):
            for role in ("null", "white", "red"):
                if a["roles"][role] != b["roles"][role] or a["depths"] != b["depths"]:
                    mismatch = f"{a['cell']['id']} {role}"
                    break
            if mismatch:
                break
    dup = len(mine) - len(set(mine))
    lo, hi = BASE, BASE + CELL_STRIDE * len(CELLS) - 1
    overlap = [r for r in ranges if not (r[1] < lo or r[0] > hi)]
    g = mc.geometry()
    doc = {
        "schema": SCHEMA,
        "labels": ["exploratory", "method_status: not_validated"],
        "decision": "the approved step 3 plan (AM, #218), AO7",
        "tool": "docs/validation/v0.5.13/tools/s3_synth.py",
        "code_sha256": {rel: sha_file(rel) for rel in CODE},
        "numpy": np.__version__,
        "geometry": {"cadences": int(g["t"].size), "P": mc.P, "T0": mc.T0, "T": mc.T},
        "rule": {
            "z": Z,
            "null": {"n": N_NULL, "max_fail": NULL_MAX_FAIL, "not_assessed": 0},
            "red_control": {"n": N_PAIRS, "min_fail": RED_MIN_FAIL, "not_assessed": 0},
            "white_control": "reported beside the red control",
            "f1": "refute.packs.tess.screen_d5.f1_box(t, f, s, P, T0, T); 'fail' is a rejection",
        },
        "seeds": {
            "null": "224000000 + 10000 c + i, i < 3000",
            "control_background": "224005000 + 10000 c + j, j < 300 (one per pair)",
            "white_stream": "default_rng([seed, 222])",
            "red_stream": "default_rng([seed, 224, 1])",
        },
        "pairing": "each control pair's white and red arms share one background seed",
        "identity_check": {
            "prior_records": {rel: sha_file(rel) for rel in PRIOR},
            "prior_hex_values": len(hexes),
            "collisions": collisions,
            "duplicates_within": dup,
            "prior_seed_ranges": ranges,
            "overlapping_prior_ranges": overlap,
            "explorations_rebuilt": explore_report,
            "explorations_rule": "the realized inputs of the three v0.5.12 explorations, rebuilt "
            "from their archived recipes (no score), compared with every case of this manifest",
        },
        "same_as_first_freeze": {"pinned": expect_rel, "mismatch": mismatch},
        "white_only_regression": {
            "rule": "M2's recorded U and B6 results are cited, not run again",
            "record": M2_SUMMARY,
            "record_sha256": sha_file(M2_SUMMARY),
        },
        "batch": {"size": BATCH, "part_seconds": PART_SECONDS},
        "cells": cells,
    }
    ok = not collisions and dup == 0 and not overlap and mismatch is None
    ok = ok and all(v["cases"] > 0 for v in explore.values()) and len(explore) == 3
    print(json.dumps({"cases": len(mine), "collisions": len(collisions), "duplicates": dup,
                      "overlapping_prior_ranges": overlap, "explorations":
                      {k: v["cases"] for k, v in explore.items()}, "mismatch": mismatch,
                      "ok": ok}))  # fmt: skip
    if not ok:
        return 3
    out = Path(os.environ["REFUTE_RUN_OUT"])
    (out / "s3-manifest-s.json").write_text(
        json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n"
    )
    return 0


# --- the run and the decision -------------------------------------------------------------------


def batches(man: dict) -> list[tuple[int, str, int]]:
    out = []
    for c in man["cells"]:
        for role, r in c["roles"].items():
            n = len(r["input_sha256"])
            out.extend((c["index"], role, start) for start in range(0, n, BATCH))
    return out


def batch_name(c: int, role: str, start: int) -> str:
    return f"c{c:02d}-{role}-{start:05d}"


def run_batch(args) -> dict:
    from refute.packs.tess.screen_d5 import f1_box  # noqa: PLC0415

    man_path, gated_sha, c, role, start, folder = args
    man_bytes = Path(man_path).read_bytes()
    if hashlib.sha256(man_bytes).hexdigest() != gated_sha:
        return {"batch": batch_name(c, role, start), "refused": "manifest bytes changed"}
    man = json.loads(man_bytes.decode("utf-8"))
    cell_doc = man["cells"][c]
    cell = cell_doc["cell"]
    g = mc.geometry()
    labels = labels_for(g, cell["kind"])
    depths = cell_doc["depths"]
    r = cell_doc["roles"][role]
    first = r["seeds"][0]
    expected = r["input_sha256"][start : start + BATCH]
    name = batch_name(c, role, start)
    try:
        fd = os.open(Path(folder, f"{name}.started"), os.O_WRONLY | os.O_CREAT | os.O_EXCL)
    except FileExistsError:
        return {"batch": name, "refused": "batch already started"}
    os.fsync(fd)
    os.close(fd)
    # every input is rebuilt and checked before the first F1 call of the batch
    cases = []
    for i, want in enumerate(expected):
        seed = first + start + i
        t, f, s = case(g, cell, labels, depths, role, seed)
        if mc.input_sha256(t, f, s) != want:
            return {"batch": name, "refused": f"input hash differs at seed {seed} (no F1 call)"}
        cases.append((seed, want, t, f, s))
    rows = []
    partial = Path(folder, f"{name}.partial.jsonl")
    with partial.open("a", encoding="utf-8", newline="\n") as fh:
        for seed, want, t, f, s in cases:
            res = f1_box(t, f, s, mc.P, mc.T0, mc.T)
            row = {"seed": seed, "input_sha256": want, "state": res["state"],
                   "oe_box": res["metrics"].get("oe_box"), "reason": res["reason"]}  # fmt: skip
            fh.write(json.dumps(row) + "\n")
            fh.flush()
            rows.append(row)
    doc = {"batch": name, "manifest_sha256": gated_sha, "cell": cell["id"],
           "role": role, "rows": rows}  # fmt: skip
    body = json.dumps(doc, sort_keys=True)
    out = {"record": doc, "record_sha256": hashlib.sha256(body.encode("utf-8")).hexdigest()}
    tmp = Path(folder, f"{name}.tmp")
    tmp.write_text(json.dumps(out) + "\n", encoding="utf-8", newline="\n")
    os.replace(tmp, Path(folder, f"{name}.json"))
    return {"batch": name, "n": len(rows)}


def man_sha_of(man_path) -> str:
    return hashlib.sha256(Path(man_path).read_bytes()).hexdigest()


def read_batch(path: Path, man_sha: str, expected: list[str]) -> list[dict] | None:
    """A batch record's rows, only if its hash, manifest and input hashes all check."""
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    rec = doc.get("record") or {}
    body = json.dumps(rec, sort_keys=True)
    if hashlib.sha256(body.encode("utf-8")).hexdigest() != doc.get("record_sha256"):
        return None
    if rec.get("manifest_sha256") != man_sha:
        return None
    rows = rec.get("rows") or []
    return rows if [x["input_sha256"] for x in rows] == expected else None


def run(man_rel: str, part: str) -> int:
    import s3_gate  # noqa: PLC0415

    man_path = ROOT / man_rel
    man_bytes = man_path.read_bytes()
    man_sha = hashlib.sha256(man_bytes).hexdigest()
    man = json.loads(man_bytes.decode("utf-8"))
    if man.get("schema") != SCHEMA:
        print(json.dumps({"refused": "not a manifest S of this schema"}))
        return 2
    for rel in CODE:
        if man.get("code_sha256", {}).get(rel) != sha_file(rel):
            print(json.dumps({"refused": f"{rel} differs from the manifest"}))
            return 2
    why = s3_gate.check("synth", man_rel, man_sha)
    if why:
        print(json.dumps({"refused": why}))
        return 2
    folder = ROOT / ".cache" / "v0513" / "s3-synth" / man_sha[:16]
    folder.mkdir(parents=True, exist_ok=True)
    todo = []
    for c, role, start in batches(man):
        name = batch_name(c, role, start)
        expected = man["cells"][c]["roles"][role]["input_sha256"][start : start + BATCH]
        if (folder / f"{name}.json").is_file():
            if read_batch(folder / f"{name}.json", man_sha, expected) is None:
                print(json.dumps({"refused": f"batch {name}: a record that does not check"}))
                return 4
            continue
        if (folder / f"{name}.started").exists():
            print(json.dumps({"refused": f"batch {name} started without finishing"}))
            return 4
        todo.append((str(man_path), man_sha, c, role, start, str(folder)))
    t0 = time.monotonic()
    results = []
    n = workers()  # one snapshot of the worker limit for the whole part
    with ProcessPoolExecutor(max_workers=n) as pool:
        pending = list(todo)
        while pending and time.monotonic() - t0 < PART_SECONDS:
            wave, pending = pending[:n], pending[n:]
            got = list(pool.map(run_batch, wave))
            results.extend(got)
            if any("refused" in r for r in got):
                break  # no further wave after a refusal
    refused = [r for r in results if "refused" in r]
    print(json.dumps({"part": part, "batches_run": len(results), "left": len(pending),
                      "refused": refused}))  # fmt: skip
    return 5 if refused else 0


def wilson(k: int, n: int) -> list[float]:
    p = k / n
    den = 1 + Z * Z / n
    centre = p + Z * Z / (2 * n)
    half = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n))
    return [(centre - half) / den, (centre + half) / den]


def decide(man_rel: str) -> int:
    man_path = ROOT / man_rel
    man_bytes = man_path.read_bytes()  # one snapshot of the manifest
    man_sha = hashlib.sha256(man_bytes).hexdigest()
    man = json.loads(man_bytes.decode("utf-8"))
    folder = ROOT / ".cache" / "v0513" / "s3-synth" / man_sha[:16]
    ids = [c["cell"]["id"] for c in man.get("cells", [])]
    if ids != [c["id"] for c in CELLS]:
        print(json.dumps({"refused": "the manifest does not hold the ten expected cells"}))
        return 4
    cells, ok_all = [], True
    for c in man["cells"]:
        row = {"cell": c["cell"]["id"]}
        if sorted(c["roles"]) != sorted(EXPECTED_N):
            print(json.dumps({"refused": f"{row['cell']}: roles differ"}))
            return 4
        for role, r in c["roles"].items():
            if len(r["input_sha256"]) != EXPECTED_N[role]:
                print(json.dumps({"refused": f"{row['cell']} {role}: not {EXPECTED_N[role]}"}))
                return 4
            rows = []
            for start in range(0, len(r["input_sha256"]), BATCH):
                p = folder / f"{batch_name(c['index'], role, start)}.json"
                got = read_batch(p, man_sha, r["input_sha256"][start : start + BATCH])
                if got is None:
                    print(json.dumps({"refused": f"missing or unchecked batch {p.name}"}))
                    return 4
                rows.extend(got)
            if [x["input_sha256"] for x in rows] != r["input_sha256"]:
                print(json.dumps({"refused": f"{c['cell']['id']} {role}: hashes differ"}))
                return 4
            n = len(rows)
            fail = sum(x["state"] == "fail" for x in rows)
            na = sum(x["state"] == "not_assessed" for x in rows)
            row[role] = {"n": n, "fail": fail, "not_assessed": na, "wilson_95": wilson(fail, n)}
        row["null_ok"] = row["null"]["fail"] <= NULL_MAX_FAIL and row["null"]["not_assessed"] == 0
        row["red_ok"] = row["red"]["fail"] >= RED_MIN_FAIL and row["red"]["not_assessed"] == 0
        ok_all = ok_all and row["null_ok"] and row["red_ok"]
        cells.append(row)
    doc = {
        "schema": "refute-v0513-s3-result-s-1",
        "labels": ["exploratory", "method_status: not_validated"],
        "manifest": man_rel,
        "manifest_sha256": man_sha,
        "cells": cells,
        "part_s_passes": ok_all,
        "white_only_regression": man.get("white_only_regression"),
    }
    out = Path(os.environ["REFUTE_RUN_OUT"])
    (out / "s3-result-s.json").write_text(
        json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n"
    )
    print(json.dumps({"part_s_passes": ok_all}))
    return 0


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "freeze" and len(sys.argv) == 2:
        return freeze()
    if mode == "freeze" and len(sys.argv) == 4 and sys.argv[2] == "--expect":
        return freeze(sys.argv[3])
    if mode == "run" and len(sys.argv) == 4:
        return run(sys.argv[2], sys.argv[3])
    if mode == "decide" and len(sys.argv) == 3:
        return decide(sys.argv[2])
    sys.stderr.write(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
