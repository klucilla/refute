"""Block BM (#218): the exploratory, post hoc diagnostic of Part R's failed panel (#224).

    bm_diag.py run       # through launch_v9.py, unit bm-diag; writes bm-diagnostic.json

Labels: exploratory, post hoc, method_status: not_validated. The plan is
``docs/validation/v0.5.13/step3/bm/plan.md``, committed before the run (Process diet 2, item 4).
Every quantity here is NEW: no output already on record (a test status, a class, a score, a
count or a decision) is given a value again. In particular F1 (``screen_d5.f1_box``) is never
called, no OE_box and no pass or fail is computed, no activity class is recomputed, and no
evaluability is decided again. The recorded states and OE_box values of the panel's null rows are
READ from the batch records (bound to the run's stdout, whose SHA-256 is in the journal) and used
only as grouping labels and as a recorded distribution.

Only exposed data: the 40 panel stars' cached screened curves (the measurement
``v0513-s3-screen-2``'s cache, checked by SHA-256; a missing file fails closed, no download),
manifest R, the batch records, the screening log, the screening manifest -3 and
``pools-r3.json``.

The quantities, per evaluable null slot (1,977 of manifest R's 2,000 planned):
- the null case's input is rebuilt with s3_panel's own functions and checked against manifest R's
  frozen input SHA-256 (any difference fails closed);
- ``delta_raw``: the weighted in-box mean of the odd epochs minus that of the even epochs, on the
  injected flux before any detrend (the sector's median normalization only);
- ``delta_det``: the same after AM2's detrend (s3_panel.detrend_every_cadence);
- ``sigma_white``: sqrt(1/W_odd + 1/W_even) from the pipeline errors (manifest R's reference);
- ``sigma_ref``: sqrt(1/W_odd + 1/W_even + sigma_r^2 (1/N_eff,odd + 1/N_eff,even)), manifest R's
  reference terms on the uninjected, undetrended curve;
- ``z_white_raw``, ``z_white_det`` = delta / sigma_white, and ``z_ref_det`` = delta_det / sigma_ref
  (signed; not F1's denominator, which uses the detrended baseline's s2 and F1's own red term);
- ``chi2_point``: the reduced chi-square of the detrended baseline cadences (phase distance above
  one duration) about their weighted mean, with the pipeline errors (the white term's excess);
- ``chi2_window``: the reduced chi-square of the detrended in-box epoch means (one per epoch with
  at least one in-box cadence) about their weighted mean, with their white variances 1/W_k;
- ``chi2_bins``: the same for the detrended baseline's duration-width bins (anchored at the first
  cadence, at least 2 cadences each); chi2_window above chi2_bins means the masked windows carry
  noise the baseline does not;
- distances in days from the in-box epoch centres to: the nearest edge of a data gap longer than
  20 minutes (``d_gap``), of a gap longer than 0.5 day (``d_orbit``), a momentum dump (quality bit
  32, read from the product's raw QUALITY column, ``d_dump``) and a DEV-T mask window's edge
  (``d_mask``); the minimum over the epochs;
- ``n_flare_near``: detrended cadences above +4 robust sigma (1.4826 MAD of the detrended flux
  outside the boxes) within one box width of any in-box window.
Groupings, frozen here: "near" is a distance of at most 0.5 day (half the detrend window).

Per star and class: the null rows' recorded fails (concentration); the recorded OE_box
distribution against |N(0, 1)|; the robust spread (1.4826 MAD) of each z; the medians of the
chi-squares; the fail rate within and outside each "near" group.

The 23 non-evaluable slots: each arm's depth computed from manifest R's reference terms and the
slot's target (values the manifest does not hold), and which exceed 0.20.

The viability: from pools-r3.json's frozen DEV-T order (287 eligible), the screening manifest -3's
list and the screening log: the positions screened, listed but not screened, and beyond the
list; the class fractions among the stars read, with Wilson 95 % intervals; the binomial
probability that the unscreened DEV-T positions hold at least 20 active and 20 quiet stars.
"""

from __future__ import annotations

import hashlib
import io
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
if os.environ.get("REFUTE_RUN_OUT"):
    sys.pycache_prefix = str(Path(os.environ["REFUTE_RUN_OUT"]) / "pycache")
sys.path.insert(0, str(TOOLS))

import numpy as np  # noqa: E402
import s3_panel as sp  # noqa: E402
import s3_screen as sc  # noqa: E402

ROOT = TOOLS.parents[3]
SCHEMA = "refute-v0513-bm-diagnostic-1"
LABELS = ["exploratory", "post hoc", "method_status: not_validated"]
PLAN = "docs/validation/v0.5.13/step3/bm/plan.md"
MANIFEST_R = sp.MANIFEST_R
PANEL_RUN = ".cache/v0513/runs/s3-panel-run__86132ae97728"
POOLS = "docs/validation/v0.5.13/step3/pools-r3.json"
SCREEN_MANIFEST = sp.SCREEN_MANIFEST
SELECTION_LOG = sp.SELECTION_LOG
GAP_DAYS = 20.0 / 1440.0
ORBIT_GAP_DAYS = 0.5
NEAR_DAYS = 0.5
FLARE_SIGMA = 4.0
GOAL = 20
SUMMARY_KEYS = (
    "z_white_raw",
    "z_white_det",
    "z_ref_det",
    "chi2_point",
    "chi2_window",
    "chi2_bins",
    "d_gap",
    "d_orbit",
    "d_dump",
    "d_mask",
)
DISTANCE_KEYS = ("d_gap", "d_orbit", "d_dump", "d_mask")


# --- pure helpers (tested on synthetic data) ----------------------------------------------------


def wmean(f: np.ndarray, w: np.ndarray) -> float:
    sw = float(np.sum(w))
    return float(np.sum(w * f) / sw) if sw > 0 else float("nan")


def parity_delta(t, f, w, period, t0, width) -> float:
    """Weighted in-box mean of the odd epochs minus that of the even epochs."""
    k = sp.epochs(t, period, t0)
    box = np.abs(t - (t0 + k * period)) <= width / 2.0
    odd = box & (np.mod(k, 2) == 1)
    even = box & (np.mod(k, 2) == 0)
    if not np.any(odd) or not np.any(even):
        return float("nan")
    return wmean(f[odd], w[odd]) - wmean(f[even], w[even])


def reduced_chi2(means: np.ndarray, weights: np.ndarray) -> float:
    """Reduced chi-square of weighted means about their weighted mean (weights = 1/variance)."""
    if means.size < 2:
        return float("nan")
    m = wmean(means, weights)
    return float(np.sum(weights * (means - m) ** 2) / (means.size - 1))


def window_chi2(t, f, w, period, t0, width) -> float:
    k = sp.epochs(t, period, t0)
    box = np.abs(t - (t0 + k * period)) <= width / 2.0
    if not np.any(box):
        return float("nan")
    _, inv = np.unique(k[box], return_inverse=True)
    wk = np.bincount(inv.ravel(), weights=w[box])
    fk = np.bincount(inv.ravel(), weights=w[box] * f[box])
    ok = wk > 0
    return reduced_chi2(fk[ok] / wk[ok], wk[ok])


def baseline_mask(t, period, t0, width) -> np.ndarray:
    k = sp.epochs(t, period, t0)
    return np.abs(t - (t0 + k * period)) > width


def point_chi2(f, w) -> float:
    if f.size < 2:
        return float("nan")
    m = wmean(f, w)
    return float(np.sum(w * (f - m) ** 2) / (f.size - 1))


def bins_chi2(t, f, w, width) -> float:
    if t.size == 0:
        return float("nan")
    idx = np.floor((t - t[0]) / width).astype(np.int64)
    n = np.bincount(idx)
    wb = np.bincount(idx, weights=w)
    fb = np.bincount(idx, weights=w * f)
    ok = (n >= 2) & (wb > 0)
    return reduced_chi2(fb[ok] / wb[ok], wb[ok])


def epoch_centres(t, period, t0, width) -> np.ndarray:
    k = sp.epochs(t, period, t0)
    box = np.abs(t - (t0 + k * period)) <= width / 2.0
    return t0 + np.unique(k[box]) * period


def gap_edges(t: np.ndarray, longer_than: float) -> np.ndarray:
    d = np.diff(t)
    i = np.nonzero(d > longer_than)[0]
    return np.sort(np.concatenate([t[i], t[i + 1]])) if i.size else np.zeros(0)


def min_distance(centres: np.ndarray, points: np.ndarray) -> float | None:
    if centres.size == 0 or points.size == 0:
        return None
    return float(np.min(np.abs(centres[:, None] - points[None, :])))


def mask_edges(t: np.ndarray, masks: list[dict]) -> np.ndarray:
    """The edges of every DEV-T mask window that falls within the curve's time span."""
    if not masks or t.size == 0:
        return np.zeros(0)
    lo, hi = float(t.min()), float(t.max())
    out = []
    for m in masks:
        p, e, hw = m["period_days"], m["epoch_btjd"], m["half_width_days"]
        k = np.arange(math.floor((lo - e) / p) - 1, math.ceil((hi - e) / p) + 2)
        c = e + k * p
        out.extend((c - hw).tolist())
        out.extend((c + hw).tolist())
    a = np.array(out)
    return a[(a >= lo - 1.0) & (a <= hi + 1.0)]


def flares_near(t, f, period, t0, width, n_sigma=FLARE_SIGMA) -> int:
    base = baseline_mask(t, period, t0, width / 2.0)
    r = f[base] - np.median(f[base]) if np.any(base) else np.zeros(0)
    if r.size < 10:
        return 0
    sig = 1.4826 * float(np.median(np.abs(r - np.median(r))))
    if not sig > 0:
        return 0
    high = (f - np.median(f[base])) > n_sigma * sig
    k = sp.epochs(t, period, t0)
    near = np.abs(t - (t0 + k * period)) <= width / 2.0 + width
    return int(np.sum(high & near))


def robust_sd(x: np.ndarray) -> float | None:
    x = x[np.isfinite(x)]
    if x.size < 3:
        return None
    return float(1.4826 * np.median(np.abs(x - np.median(x))))


def wilson(k: int, n: int) -> list[float] | None:
    if n <= 0:
        return None
    z = sp.Z
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [max(0.0, c - h), min(1.0, c + h)]


def binom_tail_at_least(n: int, p: float, k: int) -> float:
    """P(X >= k) for X ~ Binomial(n, p), exactly."""
    if k <= 0:
        return 1.0
    return float(sum(math.comb(n, j) * p**j * (1 - p) ** (n - j) for j in range(k, n + 1)))


def half_normal_tail(x: float) -> float:
    return math.erfc(x / math.sqrt(2.0))


def clean(x):
    """JSON with no NaN or Infinity: a non-finite number becomes null."""
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    if isinstance(x, (float, np.floating)):
        return float(x) if math.isfinite(float(x)) else None
    if isinstance(x, np.integer):
        return int(x)
    return x


def depth_values(ref: dict, target: float, deeper: str) -> dict:
    """Each arm's depth from a slot's reference terms and target (the deeper parity's value)."""
    d = target * ref["se_common"]
    white = sp.CONTROL_SIGMA * math.sqrt(1.0 / ref["w_odd"] + 1.0 / ref["w_even"])
    red = sp.CONTROL_SIGMA * math.sqrt(
        1.0 / ref["w_odd"]
        + 1.0 / ref["w_even"]
        + ref["sigma_r2"] * (1.0 / ref["n_eff_odd"] + 1.0 / ref["n_eff_even"])
    )
    deep = 2.0 * d / (1.0 + sp.SHALLOW_TO_DEEP)
    vals = {"null": d, "alternating_deep": deep, "white_deep": d + white, "red_deep": d + red}
    red_share = (ref["sigma_r2"] / ref["n_eff"]) / (ref["se_common"] ** 2)
    return {
        "deeper": deeper,
        "depths": vals,
        "over_0_20": [k for k, v in vals.items() if v > sp.DEPTH_MAX],
        "se_common": ref["se_common"],
        "sigma_r2": ref["sigma_r2"],
        "red_share_of_se2": red_share,
        "n_eff_odd": ref["n_eff_odd"],
        "n_eff_even": ref["n_eff_even"],
    }


def summarize(rows: list[dict], key: str) -> dict:
    x = np.array([r[key] for r in rows if r.get(key) is not None], dtype=float)
    x = x[np.isfinite(x)]
    if x.size == 0:
        return {"n": 0}
    return {
        "n": int(x.size),
        "median": float(np.median(x)),
        "q10": float(np.quantile(x, 0.1)),
        "q90": float(np.quantile(x, 0.9)),
        "robust_sd": robust_sd(x),
        "sd": float(np.std(x, ddof=1)) if x.size > 1 else None,
    }


def group_rate(rows: list[dict], key: str, near: float = NEAR_DAYS) -> dict:
    """The recorded null fail rate among the slots near (at most ``near`` days) and far."""
    out = {}
    for name in ("near", "far"):
        sel = []
        for r in rows:
            v = r.get(key)
            is_near = v is not None and v <= near
            if is_near == (name == "near"):
                sel.append(r)
        k = sum(r["recorded_state"] == "fail" for r in sel)
        out[name] = {
            "n": len(sel),
            "fail": k,
            "rate": k / len(sel) if sel else None,
            "wilson_95": wilson(k, len(sel)),
        }
    return out


def half_count(fails: list[int]) -> int:
    """The fewest stars (most fails first) that hold at least half of all the fails."""
    total = sum(fails)
    acc, need = 0, 0
    for v in sorted(fails, reverse=True):
        if 2 * acc >= total:
            break
        acc += v
        need += 1
    return need


# --- the per-star work ----------------------------------------------------------------------------


def star_work(args) -> dict:
    index, man_sha = args
    man_bytes = (ROOT / MANIFEST_R).read_bytes()
    if hashlib.sha256(man_bytes).hexdigest() != man_sha:
        return {"star": index, "refused": "manifest R's bytes changed"}
    man = json.loads(man_bytes.decode("utf-8"))
    star = man["stars"][index]
    bitmask = int(man["read"]["quality_bitmask_value"])
    data = sp.lc_bytes(star["product"]["sha256"])  # fails closed if missing or different
    t, f, s = sp.star_curve(data, bitmask, star["mask"])
    if sp.input_sha256(t, f, s) != star["curve_input_sha256"]:
        return {"star": index, "refused": "the uninjected curve differs from manifest R"}
    from refute.packs.tess.adapter import read_spoc_lightcurve  # noqa: PLC0415

    read = read_spoc_lightcurve(io.BytesIO(data), bitmask)
    dumps = np.asarray(read["dump_times"], dtype=float)
    sector = int(star["product"]["sector"])
    width = sp.BOX_DAYS
    edges_gap = gap_edges(t, GAP_DAYS)
    edges_orbit = gap_edges(t, ORBIT_GAP_DAYS)
    edges_mask = mask_edges(t, star["mask"])
    rows = []
    for slot in star["slots"]:
        if not slot.get("evaluable"):
            continue
        g = slot["geometry"]
        period, t0 = g["period_days"], g["t0_btjd"]
        f_in = sp.inject(t, f, period, t0, slot["arms"]["null"])
        if sp.input_sha256(t, f_in, s) != slot["input_sha256"]["null"]:
            return {"star": index, "refused": f"slot {slot['slot']}: the null input differs"}
        w = 1.0 / s**2
        d_raw = parity_delta(t, f_in, w, period, t0, width)
        ff, ss, _ = sp.detrend_every_cadence(t, f_in, s, sector, period, t0)
        wd = 1.0 / ss**2
        d_det = parity_delta(t, ff, wd, period, t0, width)
        ref = slot["reference"]
        sw = math.sqrt(1.0 / ref["w_odd"] + 1.0 / ref["w_even"])
        sr = math.sqrt(
            1.0 / ref["w_odd"]
            + 1.0 / ref["w_even"]
            + ref["sigma_r2"] * (1.0 / ref["n_eff_odd"] + 1.0 / ref["n_eff_even"])
        )
        base = baseline_mask(t, period, t0, width)
        centres = epoch_centres(t, period, t0, width)
        rows.append(
            {
                "slot": slot["slot"],
                "band": slot["band"],
                "delta_raw": d_raw,
                "delta_det": d_det,
                "sigma_white": sw,
                "sigma_ref": sr,
                "z_white_raw": d_raw / sw,
                "z_white_det": d_det / sw,
                "z_ref_det": d_det / sr,
                "chi2_point": point_chi2(ff[base], wd[base]),
                "chi2_window": window_chi2(t, ff, wd, period, t0, width),
                "chi2_bins": bins_chi2(t[base], ff[base], wd[base], width),
                "d_gap": min_distance(centres, edges_gap),
                "d_orbit": min_distance(centres, edges_orbit),
                "d_dump": min_distance(centres, dumps),
                "d_mask": min_distance(centres, edges_mask),
                "n_flare_near": flares_near(t, ff, period, t0, width),
            }
        )
    return {
        "star": index,
        "tic": star["tic"],
        "class": star["class"],
        "rows": rows,
        "dumps": int(dumps.size),
    }


# --- the records ---------------------------------------------------------------------------------


def panel_records(man_sha: str) -> dict[int, dict]:
    """The batch records, each bound to the run's stdout (whose SHA-256 is in the journal)."""
    run = ROOT / PANEL_RUN
    out_bytes = (run / "stdout.txt").read_bytes()
    entries = sp.journal()
    after = [e for e in entries if e.get("event") == "after" and e.get("unit") == "s3-panel-run"]
    if len(after) != 1 or after[0].get("stdout_sha256") != hashlib.sha256(out_bytes).hexdigest():
        raise SystemExit("the panel run's stdout is not the journal's (fail closed)")
    said = json.loads(out_bytes.decode("utf-8").strip().splitlines()[-1])["records"]
    folder = ROOT / sp.BATCH_FOLDER / man_sha[:16]
    recs = {}
    for name, sha in said.items():
        rec = json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))
        body = json.dumps(rec["record"], sort_keys=True)
        if rec.get("record_sha256") != sha or hashlib.sha256(body.encode()).hexdigest() != sha:
            raise SystemExit(f"{name}: the batch record differs from the run's report")
        recs[int(rec["record"]["star"])] = rec["record"]
    return recs


def viability(screen_man: dict, log: dict) -> dict:
    pools = json.loads((ROOT / POOLS).read_text(encoding="utf-8"))
    order_t = [int(x) for x in pools["order"]["DEV-T"]]
    order_h = [int(x) for x in pools["order"]["DEV-H"]]
    listed_t = [int(r["tic"]) for r in screen_man["lists"]["DEV-T"]]
    listed_h = [int(r["tic"]) for r in screen_man["lists"]["DEV-H"]]
    screened = log["screened"]
    scr_t = {int(e["tic"]) for e in screened if e["pool"] == "DEV-T"}
    scr_h = {int(e["tic"]) for e in screened if e["pool"] == "DEV-H"}
    n_read = sum(e["class"] in ("quiet", "active", "intermediate") for e in screened)
    counts = {
        c: sum(e["class"] == c for e in screened)
        for c in ("quiet", "active", "intermediate", "unusable")
    }
    n_rest = len([x for x in order_t if x not in scr_t])
    out = {
        "dev_t_eligible_r3": len(order_t),
        "dev_h_eligible_r3": len(order_h),
        "dev_t_listed_in_manifest_3": len(listed_t),
        "dev_t_list_is_prefix_of_r3_order": listed_t == order_t[: len(listed_t)],
        "dev_h_list_equals_r3_order": listed_h == order_h,
        "dev_t_screened": len(scr_t),
        "dev_h_screened": len(scr_h),
        "dev_t_listed_not_screened": len([x for x in listed_t if x not in scr_t]),
        "dev_t_beyond_manifest_3_list": len(order_t) - len(listed_t),
        "dev_t_unscreened_total": n_rest,
        "dev_h_unscreened_total": len([x for x in order_h if x not in scr_h]),
        "screened_classes": counts,
        "read_with_a_class": n_read,
    }
    fr = {}
    for c in ("quiet", "active", "intermediate"):
        k = counts[c]
        p = k / n_read if n_read else float("nan")
        fr[c] = {
            "k": k,
            "n": n_read,
            "p": p,
            "wilson_95": wilson(k, n_read),
            "expected_in_unscreened_dev_t": p * n_rest,
            "p_at_least_20_in_unscreened_dev_t": binom_tail_at_least(n_rest, p, GOAL),
        }
    out["class_fractions_among_read"] = fr
    return out


def class_summary(rows: list[dict], stars: list[dict]) -> dict:
    fails = [p["null_fails"] for p in stars]
    oe = np.array([r["recorded_oe_box"] for r in rows if r["recorded_oe_box"] is not None])
    marks = (2.0, 3.0, 4.0)
    return {
        "null_slots": len(rows),
        "recorded_null_fails": sum(fails),
        "stars": len(stars),
        "stars_holding_half_the_fails": half_count(fails),
        "fails_by_star_desc": sorted(fails, reverse=True),
        "recorded_oe_box": {
            "n": int(oe.size),
            "median": float(np.median(oe)),
            "robust_scale": float(np.median(oe) / 0.6744897501960817),
            "quantiles_90_99": [float(np.quantile(oe, 0.9)), float(np.quantile(oe, 0.99))],
            "frac_above": {str(x): float(np.mean(oe > x)) for x in marks},
            "half_normal_expected_above": {str(x): half_normal_tail(x) for x in marks},
        },
        **{k: summarize(rows, k) for k in SUMMARY_KEYS},
        "fail_rate_by_group": {k: group_rate(rows, k) for k in DISTANCE_KEYS},
        "fail_rate_by_flare": {
            "flare_near": {
                "n": sum(r["n_flare_near"] > 0 for r in rows),
                "fail": sum(r["n_flare_near"] > 0 and r["recorded_state"] == "fail" for r in rows),
            },
            "no_flare_near": {
                "n": sum(r["n_flare_near"] == 0 for r in rows),
                "fail": sum(r["n_flare_near"] == 0 and r["recorded_state"] == "fail" for r in rows),
            },
        },
        "recorded_fails_with_abs_z_white_raw_above_3": sum(
            r["recorded_state"] == "fail" and abs(r["z_white_raw"]) > 3 for r in rows
        ),
        "recorded_fails_with_abs_z_white_det_above_3": sum(
            r["recorded_state"] == "fail" and abs(r["z_white_det"]) > 3 for r in rows
        ),
    }


def run() -> int:
    out = Path(os.environ["REFUTE_RUN_OUT"])
    man_bytes = (ROOT / MANIFEST_R).read_bytes()
    man_sha = hashlib.sha256(man_bytes).hexdigest()
    if man_sha != sc.blob_sha(MANIFEST_R):
        print(json.dumps({"refused": "manifest R differs from its committed blob"}))
        return 4
    man = json.loads(man_bytes.decode("utf-8"))
    recs = panel_records(man_sha)
    with ProcessPoolExecutor(max_workers=sp.workers()) as pool:
        work = list(pool.map(star_work, [(i, man_sha) for i in range(len(man["stars"]))]))
    refused = [w for w in work if w.get("refused")]
    if refused:
        print(json.dumps({"refused": refused[0]}))
        return 4
    log = json.loads((ROOT / SELECTION_LOG).read_text(encoding="utf-8"))
    a_of = {int(r["tic"]): r.get("A") for r in log.get("stars") or [] if "tic" in r}
    all_rows, per_star = [], []
    for w in work:
        rec = recs[w["star"]]
        nulls = {r["slot"]: r for r in rec["rows"] if r["arm"] == "null"}
        for r in w["rows"]:
            r["recorded_state"] = nulls[r["slot"]]["state"]
            r["recorded_oe_box"] = nulls[r["slot"]].get("oe_box")
            r["tic"], r["class"] = w["tic"], w["class"]
            all_rows.append(r)
        per_star.append(
            {
                "tic": w["tic"],
                "class": w["class"],
                "activity_A": a_of.get(int(w["tic"])),
                "dumps": w["dumps"],
                "null_fails": sum(r["state"] == "fail" for r in nulls.values()),
                "chi2_point_median": summarize(w["rows"], "chi2_point").get("median"),
                "chi2_window_median": summarize(w["rows"], "chi2_window").get("median"),
                "chi2_bins_median": summarize(w["rows"], "chi2_bins").get("median"),
                "z_white_det_robust_sd": summarize(w["rows"], "z_white_det").get("robust_sd"),
                "z_ref_det_robust_sd": summarize(w["rows"], "z_ref_det").get("robust_sd"),
            }
        )
    classes = {}
    for cls in ("quiet", "active", "all"):
        rows = [r for r in all_rows if cls == "all" or r["class"] == cls]
        stars = [p for p in per_star if cls == "all" or p["class"] == cls]
        classes[cls] = class_summary(rows, stars)
    non_eval = []
    for s in man["stars"]:
        for slot in s["slots"]:
            if not slot.get("evaluable") and "reference" in slot:
                vals = depth_values(slot["reference"], slot["target_snr"], slot["deeper"])
                non_eval.append(
                    {"tic": s["tic"], "class": s["class"], "slot": slot["slot"],
                     "target_snr": slot["target_snr"], **vals}
                )  # fmt: skip
    screen_man = json.loads((ROOT / SCREEN_MANIFEST).read_text(encoding="utf-8"))
    doc = {
        "schema": SCHEMA,
        "labels": LABELS,
        "plan": PLAN,
        "plan_sha256": sc.blob_sha(PLAN),
        "manifest_r_sha256": man_sha,
        "not_a_rerun": "no F1 call, no OE_box, no pass or fail, no class and no evaluability is "
        "computed; recorded states and OE_box values are read from the batch records only",
        "near_days": NEAR_DAYS,
        "classes": classes,
        "per_star": per_star,
        "non_evaluable_slots": non_eval,
        "viability": viability(screen_man, log),
        "rows": all_rows,
    }
    text = json.dumps(clean(doc), indent=1, allow_nan=False) + "\n"
    (out / "bm-diagnostic.json").write_text(text, encoding="utf-8", newline="\n")
    summary = {"null_slots": len(all_rows), "stars": len(per_star), "non_evaluable": len(non_eval)}
    print(json.dumps(summary))
    return 0


def main() -> int:
    if sys.argv[1:] == ["run"]:
        return run()
    sys.stderr.write(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
