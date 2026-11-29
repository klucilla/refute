"""Block BN (#218): the exploratory, post hoc diagnostic of Part R's failed panel (#224), version 2,
a RERUN to be approved by the maintainer (its detrend repeats the panel's detrend on the same
frozen null inputs).

    bm_diag_v2.py run    # through launch_v9.py, unit bm-diag-v2, once; writes bm-diagnostic-v2.json

Labels: exploratory, post hoc, method_status: not_validated. The plan is
``docs/validation/v0.5.13/step3/bm/plan-v2.md``. Version 1 (``bm_diag.py``, commit b575ff17) stays
as the record of the plan Codex refuted in BM1; this file is new and covers that round's findings.

**What makes it a rerun, and what it does not record.** The "with detrend" measure calls the
repository's ``detrend_parts`` with the panel's parameters on the same frozen null inputs. The
detrend's upper-clip mask is returned by that call but never counted or written. F1 is never
called. No OE_box, pass or fail state, activity class, evaluability or decision count is computed:
the panel's null fail counts per star and per class are READ from ``s3-result-r.json``, and the
per-slot states and OE_box values are READ from the batch records (bound to the panel run's
journaled stdout) as labels and as a recorded distribution. The output replaces and re-scores
nothing, and is reported beside the result.

**Single use.** It refuses unless:
- the maintainer's approval record ``step3/bm/rerun-approval.json`` (unit ``bm-approval``) is
  committed as it is, names the plan's SHA-256 in its line ``APPROVE-BM-DIAG <SHA-256>``, and its
  comment's body names this tool's and its unit's SHA-256;
- the plan, this tool and its unit are committed as they are;
- this is the unit's only launch in the journal, by ``launch_v9.py``, with no extra argument and
  no retry;
- the exclusive consumption marker ``step3/bm/bm-diag-v2-consumed.json`` does not exist (it is
  created before any curve is read).

**Inputs, all exposed, each bound to its committed blob:** manifest R, ``s3-result-r.json``,
``pools-r3.json``, the screening manifest -3 and the selection log -2; the panel's batch records
(each checked against the run's stdout, whose SHA-256 is in the journal; the run's ``after`` entry
must show status ok and exit 0, and its stdout no refusal, no star left and 40 stars run); the
40 cached screened curves of ``v0513-s3-screen-2`` (``s3_panel.lc_bytes``: a missing or different
file fails closed; no download).

The quantities are those of plan-v2.md.
"""

from __future__ import annotations

import hashlib
import io
import json
import math
import os
import re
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
SCHEMA = "refute-v0513-bm-diagnostic-2"
LABELS = ["exploratory", "post hoc", "method_status: not_validated"]
UNIT_NAME = "bm-diag-v2"
LAUNCHER = "launch_v9.py"
PLAN = "docs/validation/v0.5.13/step3/bm/plan-v2.md"
TOOL = "docs/validation/v0.5.13/tools/bm_diag_v2.py"
UNIT = "docs/validation/v0.5.13/units/bm-diag-v2.json"
APPROVAL = "docs/validation/v0.5.13/step3/bm/rerun-approval.json"
APPROVAL_SCHEMA = "refute-v0513-bm-rerun-approval-1"
MARKER = "docs/validation/v0.5.13/step3/bm/bm-diag-v2-consumed.json"
MAINTAINER = "klucilla"
MANIFEST_R = sp.MANIFEST_R
RESULT_R = "docs/validation/v0.5.13/step3/s3-result-r.json"
POOLS = "docs/validation/v0.5.13/step3/pools-r3.json"
SCREEN_MANIFEST = sp.SCREEN_MANIFEST
SELECTION_LOG = sp.SELECTION_LOG
RECORD_FILES = (MANIFEST_R, RESULT_R, POOLS, SCREEN_MANIFEST, SELECTION_LOG)
PANEL_RUN = ".cache/v0513/runs/s3-panel-run__86132ae97728"
PANEL_UNIT = "s3-panel-run"
GAP_DAYS = 20.0 / 1440.0
ORBIT_GAP_DAYS = 0.5
NEAR_DAYS = 0.5
FLARE_SIGMA = 4.0
GOAL = 20
FIRST_FREE_DEV_T = 121  # amendment 10 (proposed): positions 1 to 120 are exposed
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


def in_box(t, period, t0, width) -> tuple[np.ndarray, np.ndarray]:
    k = sp.epochs(t, period, t0)
    return k, np.abs(t - (t0 + k * period)) <= width / 2.0


def parity_delta(t, f, w, period, t0, width) -> float:
    """Weighted in-box mean of the odd epochs minus that of the even epochs (inject's parity)."""
    k, box = in_box(t, period, t0, width)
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
    k, box = in_box(t, period, t0, width)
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
    """Bins of the given width anchored at the first cadence of ``t`` (the baseline's)."""
    if t.size == 0:
        return float("nan")
    idx = np.floor((t - t[0]) / width).astype(np.int64)
    n = np.bincount(idx)
    wb = np.bincount(idx, weights=w)
    fb = np.bincount(idx, weights=w * f)
    ok = (n >= 2) & (wb > 0)
    return reduced_chi2(fb[ok] / wb[ok], wb[ok])


def epoch_centres(t, period, t0, width) -> np.ndarray:
    """The centres of the epochs with at least one in-box cadence."""
    k, box = in_box(t, period, t0, width)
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
    """The edges of the DEV-T mask windows that lie within the curve's time span (BN1 round 1,
    item 5: no edge outside the span)."""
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
    return a[(a >= lo) & (a <= hi)]


def flares_near(t, f, period, t0, width, n_sigma=FLARE_SIGMA) -> int:
    """Cadences above +n_sigma robust sigma within one box width of an in-box window, counted only
    around epochs that hold at least one in-box cadence (BM1 round 1, item 6)."""
    base = baseline_mask(t, period, t0, width / 2.0)
    if int(np.sum(base)) < 10:
        return 0
    med = float(np.median(f[base]))
    r = f[base] - med
    sig = 1.4826 * float(np.median(np.abs(r - np.median(r))))
    if not sig > 0:
        return 0
    centres = epoch_centres(t, period, t0, width)
    if centres.size == 0:
        return 0
    high = (f - med) > n_sigma * sig
    near = np.min(np.abs(t[:, None] - centres[None, :]), axis=1) <= width / 2.0 + width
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


def binom_pmf(n: int, p: float, k: int) -> float:
    return math.comb(n, k) * p**k * (1 - p) ** (n - k)


def joint_at_least(n: int, p_a: float, p_b: float, k: int) -> float:
    """P(A >= k and B >= k) for (A, B, rest) ~ Multinomial(n; p_a, p_b, 1 - p_a - p_b), exactly."""
    if p_a + p_b > 1.0 or n < 2 * k:
        return 0.0
    total = 0.0
    q = p_b / (1.0 - p_a) if p_a < 1.0 else 0.0
    for a in range(k, n + 1):
        rest = n - a
        tail = sum(binom_pmf(rest, q, b) for b in range(k, rest + 1))
        total += binom_pmf(n, p_a, a) * tail
    return float(total)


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


def depth_terms(ref: dict, target: float) -> dict:
    """Each arm's depth on the deeper parity, from a slot's reference terms and target, with the
    terms that make it: the white and red parts of SE^2 and of the controls' added variance. No
    limit is applied (BM1 round 1, item 1)."""
    white_se2 = 1.0 / (ref["w_odd"] + ref["w_even"])
    red_se2 = ref["sigma_r2"] / ref["n_eff"]
    d = target * ref["se_common"]
    white_ctrl2 = 1.0 / ref["w_odd"] + 1.0 / ref["w_even"]
    red_ctrl2 = ref["sigma_r2"] * (1.0 / ref["n_eff_odd"] + 1.0 / ref["n_eff_even"])
    depths = {
        "null": d,
        "alternating_deep": 2.0 * d / (1.0 + sp.SHALLOW_TO_DEEP),
        "white_deep": d + sp.CONTROL_SIGMA * math.sqrt(white_ctrl2),
        "red_deep": d + sp.CONTROL_SIGMA * math.sqrt(white_ctrl2 + red_ctrl2),
    }
    largest = max(depths, key=lambda k: depths[k])
    return {
        "depths": depths,
        "largest_arm": largest,
        "largest_depth": depths[largest],
        "se_common": ref["se_common"],
        "se2_white_part": white_se2,
        "se2_red_part": red_se2,
        "red_share_of_se2": red_se2 / (white_se2 + red_se2),
        "control_var_white_part": white_ctrl2,
        "control_var_red_part": red_ctrl2,
        "sigma_r2": ref["sigma_r2"],
        "n_eff": ref["n_eff"],
        "n_eff_odd": ref["n_eff_odd"],
        "n_eff_even": ref["n_eff_even"],
    }


def stress_terms(ref: dict, target: float) -> dict:
    """The stress case's single equal-parity trapezoid depth (``target * SE``, as s3_panel sizes
    it), with the white and red parts of SE^2. It has no arms (BN1 round 1, item 5); no limit is
    applied."""
    white_se2 = 1.0 / (ref["w_odd"] + ref["w_even"])
    red_se2 = ref["sigma_r2"] / ref["n_eff"]
    return {
        "depth": target * ref["se_common"],
        "se_common": ref["se_common"],
        "se2_white_part": white_se2,
        "se2_red_part": red_se2,
        "red_share_of_se2": red_se2 / (white_se2 + red_se2),
        "sigma_r2": ref["sigma_r2"],
        "n_eff": ref["n_eff"],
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


def rate(sel: list[dict]) -> dict:
    k = sum(r["recorded_state"] == "fail" for r in sel)
    n = len(sel)
    return {"n": n, "fail": k, "rate": k / n if n else None, "wilson_95": wilson(k, n)}


def group_rate(rows: list[dict], key: str, near: float = NEAR_DAYS) -> dict:
    """The recorded null fail rate among the slots near (at most ``near`` days) and far."""
    is_near = [r.get(key) is not None and r[key] <= near for r in rows]
    return {
        "near": rate([r for r, x in zip(rows, is_near, strict=True) if x]),
        "far": rate([r for r, x in zip(rows, is_near, strict=True) if not x]),
    }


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


def recorded_fails(result: dict) -> dict:
    """The panel's null fail counts per class and per star, READ from s3-result-r.json."""
    out = {}
    for cls in ("quiet", "active"):
        c = result["classes"][cls]
        out[cls] = {
            "class_null_fail": int(c["null"]["fail"]),
            "class_null_not_assessed": int(c["null"]["not_assessed"]),
            "per_star": {int(p["tic"]): int(p["null"]["fail"]) for p in c["per_star"]},
        }
    return out


# --- the guards ---------------------------------------------------------------------------------


def committed_problems(rels) -> list[str]:
    return [f"{rel} is not committed as it is" for rel in rels if not sc.git_clean(rel)]


def procedure_commit() -> str:
    """The last commit that touched the plan, the tool or the unit: the commit the approval's
    procedure names (BN1 round 1, item 4)."""
    out = sc._git("log", "-1", "--format=%H", "HEAD", "--", PLAN, TOOL, UNIT)  # noqa: SLF001
    return out.stdout.decode().strip() if out.returncode == 0 else ""


def has_token(body: str, token: str) -> bool:
    """``token`` (a hexadecimal hash) appears in ``body`` as a whole word, not inside a longer
    hexadecimal string (BN1 round 1, item 4)."""
    return re.search(rf"(?<![0-9a-fA-F]){re.escape(token)}(?![0-9a-fA-F])", body) is not None


def approval_problems(
    rec: dict | None, plan_sha: str, tool_sha: str, unit_sha: str, commit: str
) -> list[str]:
    """The maintainer's approval record names this plan in its line, and its comment names this
    tool's and unit's SHA-256 and the commit that holds them (pure). Every check is made on the
    hashed body itself, not only on the record's stored flags (BN1 round 1, item 4)."""
    if not rec:
        return ["no approval record"]
    bad = []
    if rec.get("schema") != APPROVAL_SCHEMA or rec.get("issue") != 218:
        bad.append("the approval record's schema or issue does not match")
    created, updated = rec.get("created_at"), rec.get("updated_at")
    if not (isinstance(created, str) and created and created == updated):
        bad.append("the approval comment's timestamps are missing or differ (edited)")
    if rec.get("author") != MAINTAINER or rec.get("unedited") is not True:
        bad.append("the approval comment is not the maintainer's or is edited")
    line = f"APPROVE-BM-DIAG {plan_sha}"
    if rec.get("line") != line or rec.get("line_alone_on_a_line") is not True:
        bad.append("the approval record's line does not name this plan alone on a line")
    body = rec.get("body")
    if not isinstance(body, str) or hashlib.sha256(body.encode("utf-8")).hexdigest() != rec.get(
        "body_sha256"
    ):
        return [*bad, "the approval record does not hold the comment's body"]
    lines = [x.strip() for x in body.replace("\r\n", "\n").split("\n")]
    if line not in lines:
        bad.append("the comment's body does not hold the approval line alone on a line")
    for name, token in (("tool", tool_sha), ("unit", unit_sha), ("commit", commit)):
        if not token or not has_token(body, token):
            bad.append(f"the approval comment does not name this {name}")
    return bad


def single_launch_problems(
    entries: list[dict], out: Path, runs: Path, unit_argv: list
) -> list[str]:
    """The run is the live run of the unit's ONLY launch (as s3_panel.run_launch_problems): one
    'before' entry, the journal's last and open (no 'after' or 'abandoned' for its attempt), in
    its own run folder, by launch_v9.py with exactly the unit's argv, no approval and no retry
    (pure; BN1 round 1, item 3)."""
    befores = [e for e in entries if e.get("event") == "before" and e.get("unit") == UNIT_NAME]
    if len(befores) != 1:
        return [f"the journal holds {len(befores)} launches of {UNIT_NAME}, not exactly one"]
    own = befores[0]
    bad = []
    folder = out.resolve().parent
    tag = str(own.get("attempt_id", ""))[:12]
    if out.name != "out" or folder.parent != runs.resolve() or folder.name != f"{UNIT_NAME}__{tag}":
        bad.append("this is not the run folder of the unit's launch")
    if entries[-1] is not own or any(
        e.get("event") in ("after", "abandoned") and e.get("attempt_id") == own.get("attempt_id")
        for e in entries
    ):
        bad.append("the unit's launch is not the journal's last, open entry")
    if own.get("launcher") != LAUNCHER:
        bad.append(f"the unit was not launched by {LAUNCHER}")
    if own.get("argv") != unit_argv:
        bad.append("the launch carried arguments")
    if own.get("approval_or_trigger") is not None or own.get("retry") is not None:
        bad.append("the launch carried an approval or a retry")
    return bad


def panel_run_problems(entries: list[dict], stdout: bytes) -> list[str]:
    """The panel run succeeded and is complete, and its stdout is the journal's (pure)."""
    after = [e for e in entries if e.get("event") == "after" and e.get("unit") == PANEL_UNIT]
    if len(after) != 1:
        return ["not one recorded panel run"]
    a = after[0]
    bad = []
    if a.get("stdout_sha256") != hashlib.sha256(stdout).hexdigest():
        bad.append("the panel run's stdout is not the journal's")
    if a.get("status") != "ok" or a.get("exit_code") != 0:
        bad.append("the panel run did not succeed")
    said = json.loads(stdout.decode("utf-8").strip().splitlines()[-1])
    if said.get("refused") or said.get("left") != 0 or said.get("stars_run") != 40:
        bad.append("the panel run is not complete")
    return bad


# --- the per-star work ----------------------------------------------------------------------------


def detrend_flux(t, f, s, sector, period, t0):
    """The panel's detrend (AM2): detrend_parts with the default DetrendParams, the scheduled
    windows masked from the fit, the flux and error divided by the trend at every cadence. The
    upper-clip mask it returns is not counted or kept."""
    from refute.packs.tess.detrend import detrend_parts  # noqa: PLC0415
    from refute.packs.tess.params import DetrendParams  # noqa: PLC0415
    from refute.packs.tess.types import LightCurveData  # noqa: PLC0415

    params = DetrendParams()
    width = 2.0 * params.transit_mask_half_width_durations * sp.BOX_DAYS
    mask = sp.in_box(t, period, t0, width=width)
    n = t.size
    lc = LightCurveData(t, f, s, np.full(n, int(sector)), np.zeros(n, dtype=int))
    trend = detrend_parts(lc, params, mask)[1]
    return f / trend, s / trend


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

    dumps = np.asarray(read_spoc_lightcurve(io.BytesIO(data), bitmask)["dump_times"], dtype=float)
    sector = int(star["product"]["sector"])
    width = sp.BOX_DAYS
    edges_gap = gap_edges(t, GAP_DAYS)
    edges_orbit = gap_edges(t, ORBIT_GAP_DAYS)
    edges_mask = mask_edges(t, star["mask"])
    rows = []
    for slot in star["slots"]:
        if not slot.get("evaluable"):  # manifest R's recorded evaluability, read
            continue
        g = slot["geometry"]
        period, t0 = g["period_days"], g["t0_btjd"]
        f_in = sp.inject(t, f, period, t0, slot["arms"]["null"])
        if sp.input_sha256(t, f_in, s) != slot["input_sha256"]["null"]:
            return {"star": index, "refused": f"slot {slot['slot']}: the null input differs"}
        w = 1.0 / s**2
        d_raw = parity_delta(t, f_in, w, period, t0, width)
        ff, ss = detrend_flux(t, f_in, s, sector, period, t0)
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
    return {"star": index, "tic": star["tic"], "class": star["class"], "rows": rows}


# --- the records --------------------------------------------------------------------------------


def panel_records(man_sha: str, stdout: bytes) -> dict[int, dict]:
    """The batch records, each bound to the run's stdout (whose SHA-256 is in the journal)."""
    said = json.loads(stdout.decode("utf-8").strip().splitlines()[-1])["records"]
    folder = ROOT / sp.BATCH_FOLDER / man_sha[:16]
    recs = {}
    for name, sha in said.items():
        rec = json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))
        body = json.dumps(rec["record"], sort_keys=True)
        if rec.get("record_sha256") != sha or hashlib.sha256(body.encode()).hexdigest() != sha:
            raise SystemExit(f"{name}: the batch record differs from the run's report")
        recs[int(rec["record"]["star"])] = rec["record"]
    return recs


def viability(pools: dict, screen_man: dict, log: dict) -> dict:
    """By pool. The class fractions come from the DEV-T stars read; the free DEV-T positions are
    amendment 10's (proposed): from position 121 in the frozen order, not screened."""
    order_t = [int(x) for x in pools["order"]["DEV-T"]]
    order_h = [int(x) for x in pools["order"]["DEV-H"]]
    listed_t = [int(r["tic"]) for r in screen_man["lists"]["DEV-T"]]
    screened = log["screened"]
    scr = {(e["pool"], int(e["tic"])) for e in screened}
    read_t = [e for e in screened if e["pool"] == "DEV-T" and e["class"] != "unusable"]
    n_read = len(read_t)
    counts = {c: sum(e["class"] == c for e in read_t) for c in ("quiet", "active", "intermediate")}
    free_t = [x for x in order_t[FIRST_FREE_DEV_T - 1 :] if ("DEV-T", x) not in scr]
    p = {c: (counts[c] / n_read if n_read else float("nan")) for c in counts}
    n = len(free_t)
    return {
        "dev_t": {
            "eligible_r3": len(order_t),
            "listed_in_manifest_3": len(listed_t),
            "list_is_prefix_of_r3_order": listed_t == order_t[: len(listed_t)],
            "screened": sum(1 for pl, _ in scr if pl == "DEV-T"),
            "listed_not_screened": len([x for x in listed_t if ("DEV-T", x) not in scr]),
            "free_from_position_121": n,
            "read_with_a_class": n_read,
            "classes_read": counts,
            "class_fractions": {
                c: {"p": p[c], "wilson_95": wilson(counts[c], n_read)} for c in counts
            },
            "expected_in_free": {c: p[c] * n for c in counts},
            "p_at_least_20_quiet": sum(binom_pmf(n, p["quiet"], k) for k in range(GOAL, n + 1)),
            "p_at_least_20_active": sum(binom_pmf(n, p["active"], k) for k in range(GOAL, n + 1)),
            "p_at_least_20_quiet_and_20_active": joint_at_least(n, p["quiet"], p["active"], GOAL),
        },
        "dev_h": {
            "eligible_r3": len(order_h),
            "screened": sum(1 for pl, _ in scr if pl == "DEV-H"),
            "free": len([x for x in order_h if ("DEV-H", x) not in scr]),
        },
    }


def class_summary(rows: list[dict], fails: dict) -> dict:
    per_star = list(fails["per_star"].values())
    oe = np.array([r["recorded_oe_box"] for r in rows if r["recorded_oe_box"] is not None])
    marks = (2.0, 3.0, 4.0)
    return {
        "read_from_result": {
            "class_null_fail": fails["class_null_fail"],
            "class_null_not_assessed": fails["class_null_not_assessed"],
            "per_star_null_fail_desc": sorted(per_star, reverse=True),
        },
        "stars_holding_half_the_fails": half_count(per_star),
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
            "flare_near": rate([r for r in rows if r["n_flare_near"] > 0]),
            "no_flare_near": rate([r for r in rows if r["n_flare_near"] == 0]),
        },
        "fail_rate_by_abs_z_white_raw_above_3": {
            "above": rate([r for r in rows if abs(r["z_white_raw"]) > 3]),
            "not_above": rate([r for r in rows if not abs(r["z_white_raw"]) > 3]),
        },
        "fail_rate_by_abs_z_white_det_above_3": {
            "above": rate([r for r in rows if abs(r["z_white_det"]) > 3]),
            "not_above": rate([r for r in rows if not abs(r["z_white_det"]) > 3]),
        },
    }


def exclusive_marker(text: str) -> bool:
    try:
        fd = os.open(ROOT / MARKER, os.O_WRONLY | os.O_CREAT | os.O_EXCL)
    except FileExistsError:
        return False
    try:
        os.write(fd, text.encode("utf-8"))
        os.fsync(fd)
    finally:
        os.close(fd)
    return True


def run() -> int:
    out = Path(os.environ["REFUTE_RUN_OUT"])
    entries = sp.journal()
    bad = committed_problems([PLAN, TOOL, UNIT, APPROVAL, *RECORD_FILES])
    rec = None
    if not bad:
        unit_argv = json.loads(sc.head_text(UNIT))["argv"]
        bad += single_launch_problems(entries, out, ROOT / ".cache" / "v0513" / "runs", unit_argv)
        # the record is the output of a successful metered bm-approval launch (BN1 round 1, 3)
        bad += sc.metered_output_problems(entries, "bm-approval", APPROVAL, sc.blob_sha(APPROVAL))
        rec = json.loads(sc.head_text(APPROVAL))
        bad += approval_problems(
            rec, sc.blob_sha(PLAN), sc.blob_sha(TOOL), sc.blob_sha(UNIT), procedure_commit()
        )
    stdout = (ROOT / PANEL_RUN / "stdout.txt").read_bytes()
    bad += panel_run_problems(entries, stdout)
    if (ROOT / MARKER).exists():
        bad.append("the consumption marker exists (single use)")
    if bad:
        print(json.dumps({"refused": bad}))
        return 4
    if not exclusive_marker(json.dumps({"unit": UNIT_NAME, "approval": rec["url"]}) + "\n"):
        print(json.dumps({"refused": "the consumption marker exists (single use)"}))
        return 4
    man_bytes = (ROOT / MANIFEST_R).read_bytes()
    man_sha = hashlib.sha256(man_bytes).hexdigest()
    man = json.loads(man_bytes.decode("utf-8"))
    recs = panel_records(man_sha, stdout)
    result = json.loads((ROOT / RESULT_R).read_text(encoding="utf-8"))
    fails = recorded_fails(result)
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
        rec_rows = {r["slot"]: r for r in recs[w["star"]]["rows"] if r["arm"] == "null"}
        for r in w["rows"]:
            r["recorded_state"] = rec_rows[r["slot"]]["state"]
            r["recorded_oe_box"] = rec_rows[r["slot"]].get("oe_box")
            r["tic"], r["class"] = w["tic"], w["class"]
            all_rows.append(r)
        per_star.append(
            {
                "tic": w["tic"],
                "class": w["class"],
                "activity_A": a_of.get(int(w["tic"])),
                "null_fail_read_from_result": fails[w["class"]]["per_star"].get(int(w["tic"])),
                **{
                    f"{k}_median": summarize(w["rows"], k).get("median")
                    for k in ("chi2_point", "chi2_window", "chi2_bins")
                },
                **{
                    f"{k}_robust_sd": summarize(w["rows"], k).get("robust_sd")
                    for k in ("z_white_raw", "z_white_det", "z_ref_det")
                },
            }
        )
    classes = {}
    for cls in ("quiet", "active"):
        rows = [r for r in all_rows if r["class"] == cls]
        classes[cls] = class_summary(rows, fails[cls])
    non_eval = []
    for s in man["stars"]:
        for slot in s["slots"]:
            if not slot.get("evaluable") and "reference" in slot:
                terms = depth_terms(slot["reference"], slot["target_snr"])
                non_eval.append(
                    {"tic": s["tic"], "class": s["class"], "slot": slot["slot"],
                     "recorded_reason": slot.get("reason"), "target_snr": slot["target_snr"],
                     **terms}
                )  # fmt: skip
        st = s.get("stress") or {}
        if not st.get("evaluable") and "reference" in st:
            terms = stress_terms(st["reference"], st["target_snr"])
            non_eval.append(
                {"tic": s["tic"], "class": s["class"], "slot": "stress",
                 "recorded_reason": st.get("reason"), "target_snr": st["target_snr"], **terms}
            )  # fmt: skip
    pools = json.loads((ROOT / POOLS).read_text(encoding="utf-8"))
    screen_man = json.loads((ROOT / SCREEN_MANIFEST).read_text(encoding="utf-8"))
    doc = {
        "schema": SCHEMA,
        "labels": LABELS,
        "plan": PLAN,
        "plan_sha256": sc.blob_sha(PLAN),
        "tool_sha256": sc.blob_sha(TOOL),
        "unit_sha256": sc.blob_sha(UNIT),
        "approval": rec["url"],
        "inputs_sha256": {rel: sc.blob_sha(rel) for rel in RECORD_FILES},
        "what_is_not_recorded": "no F1 call, no OE_box, no pass or fail, no class, no "
        "evaluability and no decision count is computed; the detrend's upper-clip mask is not "
        "counted; recorded states, OE_box values and fail counts are read",
        "near_days": NEAR_DAYS,
        "classes": classes,
        "per_star": per_star,
        "non_evaluable_terms": non_eval,
        "viability": viability(pools, screen_man, log),
        "rows": all_rows,
    }
    text = json.dumps(clean(doc), indent=1, allow_nan=False) + "\n"
    (out / "bm-diagnostic-v2.json").write_text(text, encoding="utf-8", newline="\n")
    print(json.dumps({"written": "bm-diagnostic-v2.json"}))
    return 0


def main() -> int:
    if sys.argv[1:] == ["run"]:
        return run()
    sys.stderr.write(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
