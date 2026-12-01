"""v0.5.16 D3 (the charter, section 4, step 5; OPEN-V0516, item 3(b)): the exploratory geometry
diagnostic on the exposed panel R.

    d3_geometry.py run <d2-result.json> <out.json>   # the output must not exist

Labels: exploratory, post hoc, method_status: not_validated. It reads manifest R's 40 cached
products (``.cache/v0513/s3-screen/v0513-s3-screen-2/lc/<product sha256>.fits``), each checked by
its SHA-256 against manifest R before it is read. From each curve it uses only the times, the
quality and frozen masks, and the flux errors (the flux is read by the shared reader and enters
only the identity hash ``curve_input_sha256``, compared with manifest R; no flux value enters a
calculation). For each of the star's existing 50 slots (manifest R's frozen geometry; a
non-evaluable slot is skipped) it forms F1's in-box contrast weights (inverse-variance, odd minus
even) and, under independent cadence errors, the signed correlation between the slots' contrasts.
It reports per star and per class: the mean and maximum absolute correlation, the mean signed
correlation, and the mean probability that two slots both exceed |Z| > 3 under that correlation
(the design-effect proxy). It sets them beside D2's synthetic white-noise values. It runs no F1,
injects nothing, reads no recorded F1 outcome and re-scores nothing; it determines no criterion,
threshold or adoption.
"""

from __future__ import annotations

import hashlib
import io
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[4]
MANIFEST = ROOT / "docs/validation/v0.5.13/manifests/s3-manifest-r.json"
LC_DIR = ROOT / ".cache/v0513/s3-screen/v0513-s3-screen-2/lc"
THRESH = 3.0


def apply_masks(t: np.ndarray, masks: list[dict]) -> np.ndarray:
    """manifest R's masks (s3_screen.apply_masks): True where a cadence is kept."""
    keep = np.ones(t.size, dtype=bool)
    for m in masks:
        p, e, hw = m["period_days"], m["epoch_btjd"], m["half_width_days"]
        k = np.floor((t - e) / p + 0.5)
        keep &= np.abs(t - (e + k * p)) > hw
    return keep


def input_sha256(t: np.ndarray, f: np.ndarray, s: np.ndarray) -> str:
    h = hashlib.sha256()
    for a in (t, f, s):
        h.update(np.ascontiguousarray(a, dtype="<f8").tobytes())
    return h.hexdigest()


def pair_exceed(r: float) -> float:
    """P(|X| > 3 and |Y| > 3) for a standard bivariate normal with correlation r."""
    mvn = stats.multivariate_normal(mean=[0.0, 0.0], cov=[[1.0, r], [r, 1.0]])
    inf = np.inf
    same = mvn.cdf([inf, inf], lower_limit=[THRESH, THRESH])
    cross = mvn.cdf([inf, -THRESH], lower_limit=[THRESH, -inf])
    return float(2.0 * (same + cross))


def star_stats(star: dict, read, bitmask: int, box: float) -> dict:
    prod = star["product"]
    path = LC_DIR / f"{prod['sha256']}.fits"
    data = path.read_bytes()
    out = {"tic": star["tic"], "class": star["class"],
           "product_sha256_ok": hashlib.sha256(data).hexdigest() == prod["sha256"]}  # fmt: skip
    if not out["product_sha256_ok"]:
        return out
    lc = read(io.BytesIO(data), int(bitmask))
    t, f, s = lc["time"], lc["flux"], lc["flux_err"]
    good = np.isfinite(t) & np.isfinite(f) & np.isfinite(s) & (s > 0)
    t, f, s = t[good], f[good], s[good]
    keep = apply_masks(t, star["mask"])
    t, f, s = t[keep], f[keep], s[keep]
    out["cadences_ok"] = int(t.size) == int(star["cadences"])
    out["curve_input_sha256_ok"] = input_sha256(t, f, s) == star["curve_input_sha256"]
    del f  # the flux is not used beyond the identity hash
    w = 1.0 / s**2
    rows = []
    for slot in star["slots"]:
        if not slot.get("evaluable"):
            continue
        g = slot["geometry"]
        k = np.floor((t - g["t0_btjd"]) / g["period_days"] + 0.5)
        sel = np.abs(t - (g["t0_btjd"] + k * g["period_days"])) <= box / 2.0
        odd, even = sel & (np.mod(k, 2) == 1), sel & (np.mod(k, 2) == 0)
        q = np.zeros(t.size)
        q[odd] = w[odd] / w[odd].sum()
        q[even] = -w[even] / w[even].sum()
        rows.append(q)
    q = np.array(rows)
    c = (q * s**2) @ q.T
    d = np.sqrt(np.diag(c))
    r = c / np.outer(d, d)
    off = r[np.triu_indices(r.shape[0], 1)]
    exceed = [pair_exceed(float(x)) for x in off]
    out.update({"slots": int(r.shape[0]), "mean_abs_r": float(np.mean(np.abs(off))),
                "max_abs_r": float(np.max(np.abs(off))), "mean_r": float(np.mean(off)),
                "pair_exceed_mean": float(np.mean(exceed))})  # fmt: skip
    return out


def main() -> int:
    t_cpu = time.process_time()
    if len(sys.argv) != 4 or sys.argv[1] != "run":
        print(__doc__)
        return 2
    d2_path, out = Path(sys.argv[2]), Path(sys.argv[3])
    if out.exists():
        raise SystemExit(f"refused: {out} exists")
    from refute.packs.tess.adapter import read_spoc_lightcurve  # noqa: PLC0415

    manifest_bytes = MANIFEST.read_bytes()
    mr = json.loads(manifest_bytes)
    box = float(mr["geometry"]["box_days"])
    bitmask = mr["read"]["quality_bitmask_value"]
    stars = [star_stats(st, read_spoc_lightcurve, bitmask, box) for st in mr["stars"]]
    d2 = json.loads(d2_path.read_text("utf-8"))
    sel = d2.get("selected") or {}
    d2_white = next((x for x in d2["decisions"] if x.get("scenario") == "white"
                     and x.get("m") == sel.get("m")), {})  # fmt: skip
    p0 = 2.0 * float(stats.norm.sf(THRESH))
    by_class = {}
    for cls in ("quiet", "active"):
        rows = [s for s in stars if s["class"] == cls and "mean_abs_r" in s]
        by_class[cls] = {
            "stars": len(rows),
            "mean_abs_r": float(np.mean([s["mean_abs_r"] for s in rows])),
            "max_abs_r": float(np.max([s["max_abs_r"] for s in rows])),
            "mean_r": float(np.mean([s["mean_r"] for s in rows])),
            "pair_exceed_mean": float(np.mean([s["pair_exceed_mean"] for s in rows])),
        }
        by_class[cls]["indicator_rho"] = (by_class[cls]["pair_exceed_mean"] - p0**2) / (
            p0 * (1 - p0)
        )
    result = {
        "schema": "refute-v0516-d3-1",
        "labels": ["exploratory", "post hoc", "method_status: not_validated"],
        "tool_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "manifest_r_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "d2_result_sha256": hashlib.sha256(d2_path.read_bytes()).hexdigest(),
        "identity": {
            "products_ok": sum(1 for s in stars if s.get("product_sha256_ok")),
            "cadences_ok": sum(1 for s in stars if s.get("cadences_ok")),
            "curve_hash_ok": sum(1 for s in stars if s.get("curve_input_sha256_ok")),
            "stars": len(stars),
        },
        "by_class": by_class,
        "d2_synthetic_white": {
            "correlation_mean_over_pool": d2["correlation_mean_over_pool"]["white"],
            "null_pair_rate_at_selected_m": d2_white.get("null_pair_rate"),
            "selected_m": sel.get("m"),
        },
        "p0": p0,
        "per_star": stars,
        "not_done": "no F1 run, no injection, no recorded F1 outcome read, nothing re-scored",
        "cpu_seconds": time.process_time() - t_cpu,
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"identity": result["identity"], "by_class": by_class,
                      "cpu_seconds": result["cpu_seconds"]}))  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
