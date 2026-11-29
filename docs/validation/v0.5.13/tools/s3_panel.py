"""Step 3 (#224), Part R: manifest R, the panel run and its decision (the approved plan, section 3
and section 8, item 2; section 4, items 3 and 5; AM2 for the detrending; block BG3, #218).

    s3_panel.py freeze                                # manifest R, from the pushed selection log
    s3_panel.py run docs/validation/v0.5.13/manifests/s3-manifest-r.json      # once (single use)
    s3_panel.py decide docs/validation/v0.5.13/manifests/s3-manifest-r.json   # from the records

Nothing here runs before the maintainer's approval of the screening manifest and its chain, and
the run and the decision only after manifest R is pushed with its order proof. Written in block
BG with tests on synthetic data and fake fixtures only; no light curve was read to write it.

**The freeze** (manifest R) refuses unless:
- amendment 9's adoption record checks (``s3_screen.amendment9_problems``, BH0);
- the imported ``refute`` and adapter come from ``src/``, and the binding to the corrected F1
  and S2 (``s3_screen.binding_problems``) checks;
- the screening manifest is committed, its approval record checks (``s3_gate.check`` with the
  screen kind, ``screen2`` from BJ4,
  the maintainer's single approval of the chain) and its order-proof receipt is bound to its
  commit and its metered run (``s3_screen.receipt_problems``);
- the selection log (``manifests/s3-screening-log-2.json``, written by the screening's last part)
  is committed, was pushed alone with its own passed order-proof receipt, names the screening
  manifest's SHA-256, has no class shortfall (20 quiet and 20 active distinct TICs), and its
  selection is reproduced by ``s3_screen.walk`` from its classification log by position alone;
- each selected star's light curve is the screening's cached bytes, whose SHA-256 equals the
  screening manifest's product SHA-256 (no MAST access here).

For each of the 40 selected stars (the plan, section 3):
- the read: the adapter's ``read_spoc_lightcurve`` with the manifest's quality bitmask (finite
  time, flux and error, the sector's median normalization), cadences with a non-positive error
  dropped, and the star's frozen masks applied (masked cadences removed, as in the screening);
- 50 geometry slots, each with its own PCG64 seed: the first 16 hex digits of
  SHA-256(``<base seed>/<measurement ID>/<TIC>/<slot>``), where the base seed is the SHA-256 of
  the lowercase hexadecimal ID of the plan's approval commit (ASCII) and the measurement ID is
  the plan's preapproved ``v0513-s3-initial``. Slots 0 to 16, 17 to 33 and 34 to 49 are the
  expected-SNR bands [10, 15), [15, 30) and [30, inf) with targets 12.5, 22.5 and 45;
- the geometry: 2.5-hour boxes, the period log-uniform over 1 to 6 days, the epoch uniform over
  one period from the first cadence; the first of at most 128 draws with at least two epochs per
  parity holding at least 80 % of their NOMINAL cadences (BH1 item 1: the SPOC two-minute
  product's 75 in a 150-minute box, so 60); a slot that exhausts its draws is unassessed;
- the sizing, on the uninjected curve, with inverse-variance weights ``w = 1/s^2`` (BH1 item 2,
  the plan's lines 115 to 119 exactly): ``W_odd`` and ``W_even`` the in-box weight sums by
  parity; the red term ``sigma_r^2`` = max(0, the variance of the out-of-box bin means
  (inverse-variance weighted means of nonoverlapping box-width bins anchored at the first
  cadence; no bin minimum), minus the mean of ``1/W_b``); the effective epoch
  counts ``N_eff = (sum W_e)^2 / sum W_e^2`` over the epochs (all, odd, even); the reference
  standard error of the common depth ``SE = sqrt(1/(W_odd + W_even) + sigma_r^2 / N_eff)``;
  the mean depth ``delta = target * SE``;
- four arms per slot on the same background: equal depth (the null); alternating depths at the
  same mean depth, shallow to deep 0.60 (``0.75 delta`` and ``1.25 delta``); the white control,
  ``delta + 5 sqrt(1/W_odd + 1/W_even)`` on the deeper parity; the red control,
  ``delta + 5 sqrt(1/W_odd + 1/W_even + sigma_r^2 (1/N_eff,odd + 1/N_eff,even))`` on the deeper
  parity. The deeper parity is odd for an even slot and even for an odd slot. A non-finite
  reference, or a depth outside (0, 0.20], makes the slot non-evaluable; it stays in the planned
  denominator;
- one stress case: an equal-depth trapezoid of 2.5 hours total, 10 % ingress and 10 % egress, at
  the target expected SNR 45, its geometry from the same rule with the slot ID ``stress``;
- every case's input SHA-256 (time, injected flux, error) is frozen.

**The run** (single use, as S2's): unit ``s3-panel-run``, launched once by ``launch_v9.py`` with
no argument, no approval and no retry. It refuses unless every freeze check still holds, manifest
R is committed with its passed, journaled order-proof receipt, ``scripts/ci_evidence.py <src/
commit> --level full`` passes, the code is committed and clean, ``refute`` comes from ``src/``
in the run and every worker, and the process is the meter's child. An exclusive consumption
marker holding the SHA-256 of a single-use credential is created before any F1 call, and every
batch (one star) checks it. Per case: the injection into the normalized flux (multiplicative),
the input SHA-256 checked before F1, ``detrend_parts`` with the default ``DetrendParams`` and the
scheduled transit windows (``transit_mask_half_width_durations`` boxes either side) masked from
the trend fit, the flux and its error divided by the trend at EVERY cadence (no cadence removed;
the count the upper clip would have removed is recorded), then F1
(``refute.packs.tess.screen_d5.f1_box``) at the injected ephemeris. A refused or incomplete run is
a stop, never resumed.

**BH1** (the maintainer's decisions on BG4 round 1): the run also checks manifest R's per-star
fields (stars in selection order, pool, class, product, masks, bitmask, base seed, every slot
seed) against the screened selection; the decision refuses a record whose row has an input
SHA-256 other than manifest R's, a duplicate row, an unknown state or a scored non-evaluable
slot or stress case (a missing planned row counts as not_assessed, the plan's line 146), and
checks its own code's SHA-256; manifest R and the result carry the default detrend's
upper-clip would-be removals per star and per class, AM2's declared limit in the maintainer's
words (read from ``step3/approval.md``), the red-control approximation and S2's four limits
word for word (read from S2's committed result); JSON is written with no NaN or Infinity.

**The decision** (from manifest R and the batch records only): per activity class, the null arm
fails at most 3 of 1,000 with zero ``not_assessed``, and the red control fails at least 937 of
1,000 with zero ``not_assessed``; a missing, exhausted or non-evaluable planned null or red-control
slot counts as ``not_assessed``. Reported: the alternating arm by class and band, the white
control beside the red, per-star counts, a star-cluster resampling interval and the stress cases.
Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import io
import json
import math
import os
import re
import secrets
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
if os.environ.get("REFUTE_RUN_OUT"):
    sys.pycache_prefix = str(Path(os.environ["REFUTE_RUN_OUT"]) / "pycache")
sys.path.insert(0, str(TOOLS))

import m227_sc3_probe_v2 as guard  # noqa: E402
import numpy as np  # noqa: E402
import s3_screen as sc  # noqa: E402

ROOT = TOOLS.parents[3]
SCHEMA = "refute-v0513-s3-manifest-r-1"
RESULT_SCHEMA = "refute-v0513-s3-result-r-1"
MEASUREMENT_ID = "v0513-s3-initial"  # the plan's preapproved initial measurement ID (section 8)
PLAN = "docs/validation/v0.5.13/step3/plan-proposed.md"
COST_PROBE_MANIFEST = "docs/validation/v0.5.13/manifests/s3-costprobe-manifest.json"
# BJ4 (#218): the new screening measurement's manifest and selection log (BI2's stay untouched)
SCREEN_MANIFEST = "docs/validation/v0.5.13/manifests/s3-screening-manifest-3.json"
SELECTION_LOG = "docs/validation/v0.5.13/manifests/s3-screening-log-2.json"
SELECTION_SCHEMA = "refute-v0513-s3-screening-log-1"
MANIFEST_R = "docs/validation/v0.5.13/manifests/s3-manifest-r.json"
LC_CACHE = sc.LC_DIR_REL  # the screening measurement's own cache (BJ3 round 1, item 1)
BATCH_FOLDER = ".cache/v0513/s3-panel"
MARKER_DIR = "docs/validation/v0.5.13/step3/panel"
RUN_UNIT_NAME = "s3-panel-run"
RUN_UNIT = "docs/validation/v0.5.13/units/s3-panel-run.json"
DECIDE_UNIT = "docs/validation/v0.5.13/units/s3-panel-decide.json"
LAUNCHER = "launch_v9.py"  # amendment 9: the panel runs only after its adoption
LAUNCHER_REL = "docs/validation/v0.5.13/tools/launch_v9.py"
CODE = [
    "docs/validation/v0.5.13/tools/s3_panel.py",
    "docs/validation/v0.5.13/tools/s3_screen.py",
    "docs/validation/v0.5.13/tools/s3_gate.py",
    "docs/validation/v0.5.13/tools/s3_pools.py",
    "docs/validation/v0.5.13/tools/m227_sc3_probe_v2.py",
    "src/refute/packs/tess/adapter.py",
    "src/refute/packs/tess/detrend.py",
    "src/refute/packs/tess/params.py",
    "src/refute/packs/tess/types.py",
    "src/refute/packs/tess/screen_d5.py",
    "scripts/ci_evidence.py",
    "scripts/ci_plan.py",
    "scripts/ci_shard.py",
    "pyproject.toml",
    "uv.lock",
    RUN_UNIT,
    DECIDE_UNIT,
]
GOAL = 20
SLOTS = 50
BANDS = [(0, 17, 10.0, 15.0, 12.5), (17, 34, 15.0, 30.0, 22.5), (34, 50, 30.0, math.inf, 45.0)]
STRESS_SNR = 45.0
BOX_DAYS = 2.5 / 24.0
P_MIN, P_MAX = 1.0, 6.0
MAX_DRAWS = 128
MIN_EPOCH_FRACTION = 0.80
# BH1 item 1: the 80 % rule counts the NOMINAL cadences of the SPOC two-minute product (the plan,
# line 113; the cost probe): a 150-minute box holds 75 nominal cadences, so a good epoch has 60
NOMINAL_CADENCE_MIN = 2
NOMINAL_PER_EPOCH = 150 // NOMINAL_CADENCE_MIN  # 75
MIN_PER_EPOCH = (NOMINAL_PER_EPOCH * 4) // 5  # 60, 80 % of 75 in integers
MIN_GOOD_EPOCHS_PER_PARITY = 2
SHALLOW_TO_DEEP = 0.60
CONTROL_SIGMA = 5.0
DEPTH_MAX = 0.20
TRAP_FRACTION = 0.10
ARMS = ("null", "alternating", "white", "red")
NULL_MAX_FAIL = 3
RED_MIN_FAIL = 937
PLANNED_PER_CLASS = GOAL * SLOTS
PART_SECONDS = 25 * 60
BOOTSTRAP = 2000
Z = 1.959963984540054


# --- seeds -----------------------------------------------------------------------------------


def plan_approval_commit() -> str:
    """The plan's approval commit, read from the committed cost-probe manifest (AM1) and checked
    to exist in the repository; never typed."""
    if not sc.git_clean(COST_PROBE_MANIFEST):  # BG4 round 2, item 5: its committed blob only
        raise SystemExit("the cost-probe manifest is not committed as it is")
    text = json.loads(sc.head_text(COST_PROBE_MANIFEST))["plan"]
    m = re.search(r"approval commit ([0-9a-f]{40})", text)
    if not m or sc._git("cat-file", "-e", f"{m.group(1)}^{{commit}}").returncode != 0:  # noqa: SLF001
        raise SystemExit("the plan's approval commit is not recorded or not in the repository")
    return m.group(1)


def base_seed(commit: str) -> str:
    return hashlib.sha256(commit.encode("ascii")).hexdigest()


def slot_seed(base: str, tic: int, slot: int | str) -> int:
    text = f"{base}/{MEASUREMENT_ID}/{int(tic)}/{slot}"
    return int(hashlib.sha256(text.encode("ascii")).hexdigest()[:16], 16)


def band_of(slot: int) -> tuple[int, float, float, float]:
    for i, (lo, hi, smin, smax, target) in enumerate(BANDS):
        if lo <= slot < hi:
            return i, smin, smax, target
    raise ValueError(f"slot {slot} outside 0 to {SLOTS - 1}")


# --- the curve, the geometry and the sizing ---------------------------------------------------


def input_sha256(t: np.ndarray, f: np.ndarray, s: np.ndarray) -> str:
    h = hashlib.sha256()
    for a in (t, f, s):
        h.update(np.ascontiguousarray(a, dtype="<f8").tobytes())
    return h.hexdigest()


def star_curve(data: bytes, bitmask: int, masks: list[dict]) -> tuple[np.ndarray, ...]:
    """The screening's read of the product's bytes, then the frozen masks (masked cadences
    removed) and positive finite errors only."""
    from refute.packs.tess.adapter import read_spoc_lightcurve  # noqa: PLC0415

    lc = read_spoc_lightcurve(io.BytesIO(data), int(bitmask))
    t, f, s = lc["time"], lc["flux"], lc["flux_err"]
    good = np.isfinite(t) & np.isfinite(f) & np.isfinite(s) & (s > 0)
    t, f, s = t[good], f[good], s[good]
    keep = sc.apply_masks(t, masks)
    return t[keep], f[keep], s[keep]


def epochs(t: np.ndarray, period: float, t0: float) -> np.ndarray:
    return np.floor((t - t0) / period + 0.5)


def in_box(t: np.ndarray, period: float, t0: float, width: float = BOX_DAYS) -> np.ndarray:
    k = epochs(t, period, t0)
    return np.abs(t - (t0 + k * period)) <= width / 2.0


def cadence_days(t: np.ndarray) -> float:
    return float(np.median(np.diff(t))) if t.size > 1 else float("nan")


def draw_geometry(t: np.ndarray, seed: int) -> dict:
    """The first of at most 128 draws meeting the timestamp rule, or exhausted. A good epoch
    holds at least 60 of the 75 nominal two-minute cadences of its box (BH1 item 1)."""
    rng = np.random.Generator(np.random.PCG64(seed))
    for draw in range(1, MAX_DRAWS + 1):
        period = math.exp(rng.uniform(math.log(P_MIN), math.log(P_MAX)))
        t0 = float(t[0] + rng.uniform(0.0, period))
        k = epochs(t, period, t0)
        sel = in_box(t, period, t0)
        ks, counts = np.unique(k[sel], return_counts=True)
        good = ks[counts >= MIN_PER_EPOCH]
        n_odd = int((np.mod(good, 2) == 1).sum())
        n_even = int((np.mod(good, 2) == 0).sum())
        if n_odd >= MIN_GOOD_EPOCHS_PER_PARITY and n_even >= MIN_GOOD_EPOCHS_PER_PARITY:
            return {"period_days": period, "t0_btjd": t0, "draws": draw, "exhausted": False,
                    "good_epochs_odd": n_odd, "good_epochs_even": n_even}  # fmt: skip
    return {"draws": MAX_DRAWS, "exhausted": True}


def _n_eff(weights_by_epoch: np.ndarray) -> float:
    total = float(np.sum(weights_by_epoch))
    sq = float(np.sum(weights_by_epoch**2))
    return total * total / sq if sq > 0 else float("nan")


def reference_terms(t: np.ndarray, f: np.ndarray, s: np.ndarray, period: float, t0: float) -> dict:
    """The sizing's reference terms on the uninjected curve (the plan, section 8, item 2)."""
    w = 1.0 / s**2
    k = epochs(t, period, t0)
    sel = in_box(t, period, t0)
    odd = sel & (np.mod(k, 2) == 1)
    even = sel & (np.mod(k, 2) == 0)
    w_odd, w_even = float(w[odd].sum()), float(w[even].sum())
    base = ~sel
    idx = np.floor((t[base] - t[0]) / BOX_DAYS).astype(np.int64)
    wb = np.bincount(idx, weights=w[base])
    fb = np.bincount(idx, weights=w[base] * f[base])
    ok = wb > 0
    if not np.any(ok):
        sigma_r2 = float("nan")  # no out-of-transit bin: a non-finite reference (plan, line 129)
    else:
        # BH1 item 2, the plan's lines 115 to 119 exactly: the variance of the nonoverlapping
        # duration-width out-of-transit bin means (inverse-variance weighted means), minus their
        # expected white variance (the mean of 1/W_b), floored at zero; no bin minimum
        mu = fb[ok] / wb[ok]
        raw = float(np.var(mu)) - float(np.mean(1.0 / wb[ok]))
        # the floor applies to a finite value only: a non-finite one stays non-finite, so the
        # slot is non-evaluable (Codex BG4 round 2, item 3; the plan, line 129)
        sigma_r2 = max(0.0, raw) if math.isfinite(raw) else float("nan")

    def by_epoch(mask: np.ndarray) -> np.ndarray:
        if not np.any(mask):
            return np.zeros(0)
        _, inv = np.unique(k[mask], return_inverse=True)
        return np.bincount(inv.ravel(), weights=w[mask])

    n_all, n_odd, n_even = _n_eff(by_epoch(sel)), _n_eff(by_epoch(odd)), _n_eff(by_epoch(even))
    se = math.sqrt(1.0 / (w_odd + w_even) + sigma_r2 / n_all) if w_odd + w_even > 0 else math.nan
    return {"w_odd": w_odd, "w_even": w_even, "sigma_r2": sigma_r2, "n_eff": n_all,
            "n_eff_odd": n_odd, "n_eff_even": n_even, "se_common": se,
            "red_bins": int(ok.sum())}  # fmt: skip


REF_TERMS = ("w_odd", "w_even", "sigma_r2", "n_eff", "n_eff_odd", "n_eff_even", "se_common")


def reference_problem(ref: dict) -> str | None:
    """None if every reference term is finite and the weights and effective epoch counts are
    positive; otherwise why the slot (or stress case) is non-evaluable (the plan, line 129)."""
    values = [ref.get(k) for k in REF_TERMS]
    if not all(isinstance(v, (int, float)) and math.isfinite(v) for v in values):
        return "a reference term or a depth is not finite"
    if min(ref["w_odd"], ref["w_even"], ref["n_eff_odd"], ref["n_eff_even"], ref["n_eff"]) <= 0:
        return "a reference weight or epoch count is not positive"
    return None


def slot_depths(ref: dict, target: float, deeper: str) -> dict:
    """The four arms' depths per parity, or the reason the slot is non-evaluable. Every reference
    term is checked finite, and the weights and effective epoch counts positive, before any
    division (Codex BG4 round 2, item 3): a slot that fails is non-evaluable, never an error."""
    why = reference_problem(ref)
    if why:
        return {"evaluable": False, "reason": why}
    d = target * ref["se_common"]
    white = CONTROL_SIGMA * math.sqrt(1.0 / ref["w_odd"] + 1.0 / ref["w_even"])
    red = CONTROL_SIGMA * math.sqrt(
        1.0 / ref["w_odd"]
        + 1.0 / ref["w_even"]
        + ref["sigma_r2"] * (1.0 / ref["n_eff_odd"] + 1.0 / ref["n_eff_even"])
    )
    other = "even" if deeper == "odd" else "odd"
    deep = 2.0 * d / (1.0 + SHALLOW_TO_DEEP)
    arms = {
        "null": {"odd": d, "even": d},
        "alternating": {deeper: deep, other: SHALLOW_TO_DEEP * deep},
        "white": {deeper: d + white, other: d},
        "red": {deeper: d + red, other: d},
    }
    values = [v for a in arms.values() for v in a.values()]
    if not all(math.isfinite(x) for x in [*values, *ref.values()]):
        return {"evaluable": False, "reason": "a reference term or a depth is not finite"}
    if any(not (0.0 < x <= DEPTH_MAX) for x in values):
        return {"evaluable": False, "reason": "a depth outside (0, 0.20]"}
    return {"evaluable": True, "mean_depth": d, "arms": arms}


def shape(t: np.ndarray, period: float, t0: float, trapezoid: bool) -> np.ndarray:
    """The transit profile, 1 at full depth: a box, or a trapezoid with 10 % ingress and egress."""
    k = epochs(t, period, t0)
    dt = np.abs(t - (t0 + k * period))
    half = BOX_DAYS / 2.0
    if not trapezoid:
        return (dt <= half).astype(float)
    ramp = TRAP_FRACTION * BOX_DAYS
    out = np.clip((half - dt) / ramp, 0.0, 1.0)
    return np.where(dt <= half, out, 0.0)


def inject(t, f, period, t0, depths: dict, trapezoid: bool = False) -> np.ndarray:
    """Multiplicative injection into the normalized flux, by parity."""
    prof = shape(t, period, t0, trapezoid)
    odd = np.mod(epochs(t, period, t0), 2) == 1
    depth = np.where(odd, depths["odd"], depths["even"])
    return f * (1.0 - depth * prof)


def deeper_parity(slot: int) -> str:
    return "odd" if slot % 2 == 0 else "even"


def size_star(t, f, s, base: str, tic: int) -> dict:
    """Every slot of one star: its seed, geometry, band, reference terms, depths and the input
    SHA-256 of each arm; and the stress case."""
    slots = []
    for slot in range(SLOTS):
        seed = slot_seed(base, tic, slot)
        band, smin, smax, target = band_of(slot)
        row = {"slot": slot, "seed": seed, "band": [smin, smax], "target_snr": target,
               "deeper": deeper_parity(slot)}  # fmt: skip
        geo = draw_geometry(t, seed)
        row["geometry"] = geo
        if geo["exhausted"]:
            row |= {"evaluable": False, "reason": "the slot exhausted its 128 draws"}
            slots.append(row)
            continue
        ref = reference_terms(t, f, s, geo["period_days"], geo["t0_btjd"])
        row["reference"] = ref
        depths = slot_depths(ref, target, row["deeper"])
        row |= depths
        if depths["evaluable"]:
            row["input_sha256"] = {
                arm: input_sha256(
                    t, inject(t, f, geo["period_days"], geo["t0_btjd"], depths["arms"][arm]), s
                )
                for arm in ARMS
            }
        slots.append(row)
    seed = slot_seed(base, tic, "stress")
    geo = draw_geometry(t, seed)
    stress = {"slot": "stress", "seed": seed, "target_snr": STRESS_SNR, "geometry": geo}
    if geo["exhausted"]:
        stress |= {"evaluable": False, "reason": "the stress case exhausted its 128 draws"}
    else:
        ref = reference_terms(t, f, s, geo["period_days"], geo["t0_btjd"])
        stress["reference"] = ref
        why = reference_problem(ref)  # every term, as for the slots (BG4 round 3, item 1)
        d = STRESS_SNR * ref["se_common"] if why is None else float("nan")
        if why is not None:
            stress |= {"evaluable": False, "reason": why}
        elif not (math.isfinite(d) and 0.0 < d <= DEPTH_MAX):
            stress |= {"evaluable": False, "reason": "a depth outside (0, 0.20] or not finite"}
        else:
            depths = {"odd": d, "even": d}
            f_in = inject(t, f, geo["period_days"], geo["t0_btjd"], depths, trapezoid=True)
            stress |= {
                "evaluable": True,
                "depths": depths,
                "input_sha256": input_sha256(t, f_in, s),
            }
    return {"slots": slots, "stress": stress}


# --- one case: detrending and F1 --------------------------------------------------------------


def detrend_every_cadence(t, f, s, sector: int, period: float, t0: float) -> tuple:
    """AM2: ``detrend_parts`` with the default ``DetrendParams``, the scheduled windows masked
    from the trend fit; the flux and its error divided by the trend at every cadence; the count
    the upper clip would have removed, as a diagnostic."""
    from refute.packs.tess.detrend import detrend_parts  # noqa: PLC0415
    from refute.packs.tess.params import DetrendParams  # noqa: PLC0415
    from refute.packs.tess.types import LightCurveData  # noqa: PLC0415

    params = DetrendParams()
    width = 2.0 * params.transit_mask_half_width_durations * BOX_DAYS
    mask = in_box(t, period, t0, width=width)
    n = t.size
    lc = LightCurveData(t, f, s, np.full(n, int(sector)), np.zeros(n, dtype=int))
    _, trend, keep = detrend_parts(lc, params, mask)
    return f / trend, s / trend, int((~keep).sum())


def run_case(t, f, s, sector, period, t0, depths, trapezoid, want_sha) -> dict:
    """Inject, check the input SHA-256 (no F1 call if it differs), detrend, F1."""
    from refute.packs.tess.screen_d5 import f1_box  # noqa: PLC0415

    f_in = inject(t, f, period, t0, depths, trapezoid)
    got = input_sha256(t, f_in, s)
    if got != want_sha:
        return {"state": "refused", "reason": "input SHA-256 differs (no F1 call)"}
    ff, ss, clipped = detrend_every_cadence(t, f_in, s, sector, period, t0)
    res = f1_box(t, ff, ss, period, t0, BOX_DAYS)
    m = res.get("metrics") or {}
    return {"state": res["state"], "reason": res["reason"], "oe_box": m.get("oe_box"),
            "upper_clip_would_remove": clipped, "input_sha256": got}  # fmt: skip


# --- the records: the screening, the selection log, manifest R --------------------------------


def committed_problems(rels: list[str]) -> list[str]:
    """Each file tracked, with no change in the tree or the index against HEAD."""
    bad = []
    for rel in rels:
        tracked = sc._git("ls-files", "--error-unmatch", "--", rel).returncode == 0  # noqa: SLF001
        tree = sc._git("diff", "--quiet", "HEAD", "--", rel).returncode != 0  # noqa: SLF001
        index = sc._git("diff", "--cached", "--quiet", "HEAD", "--", rel).returncode != 0  # noqa: SLF001
        if not tracked or tree or index or not (ROOT / rel).is_file():
            bad.append(f"{rel} is not committed as it is")
    return bad


def journal() -> list[dict]:
    lines = (ROOT / sc.JOURNAL).read_text(encoding="utf-8").splitlines()
    return [json.loads(x) for x in lines if x.strip()]


def selection_problems(log: dict, screen_sha: str, screen_man: dict) -> list[str]:
    """The selection log names the screening manifest, has no shortfall, holds 20 quiet and 20
    active distinct TICs, and its selection is reproduced from its classification log alone."""
    bad = []
    if log.get("schema") != SELECTION_SCHEMA or log.get("manifest_sha256") != screen_sha:
        bad.append("the selection log does not name the screening manifest")
    if log.get("shortfall") != {}:
        bad.append("the selection log has a class shortfall (the real-curve check is unmet)")
    sel = log.get("selected") or {}
    quiet, active = list(sel.get("quiet") or []), list(sel.get("active") or [])
    if len(quiet) != GOAL or len(active) != GOAL or len(set(quiet) | set(active)) != 2 * GOAL:
        bad.append("the selection is not 20 quiet and 20 active distinct TICs")
    screened = log.get("screened") or []
    classes = {(e["pool"], e["tic"]): e["class"] for e in screened}
    order_h = [r["tic"] for r in screen_man["lists"]["DEV-H"]]
    order_t = [r["tic"] for r in screen_man["lists"]["DEV-T"]]
    try:
        again = sc.walk(order_h, order_t, lambda p, t: classes[(p, t)])
    except KeyError:
        return [*bad, "the classification log does not cover the walk"]
    if again["selected"] != sel or again["screened"] != screened:
        bad.append("the selection is not reproduced from the classification log")
    return bad


def selected_stars(log: dict, screen_man: dict) -> list[dict]:
    """The 40 selected stars in selection order (quiet then active), with their records."""
    rows = {(r["tic"]): (p, r) for p in ("DEV-H", "DEV-T") for r in screen_man["lists"][p]}
    recs = {(r.get("pool"), r.get("tic")): r for r in log.get("stars") or []}
    pool_of = {e["tic"]: e["pool"] for e in log["screened"] if e.get("selected")}
    out = []
    for cls in ("quiet", "active"):
        for tic in log["selected"][cls]:
            pool, row = rows[tic]
            rec = recs.get((pool_of[tic], tic)) or {}
            out.append({"tic": tic, "pool": pool_of[tic], "class": cls, "row": row, "record": rec})
    return out


AM2_RECORD = "docs/validation/v0.5.13/step3/approval.md"
RED_APPROXIMATION = (
    "the red control's added depth 5 sqrt(1/W_odd + 1/W_even + sigma_r^2 (1/N_eff,odd + "
    "1/N_eff,even)) uses the independent uninjected reference noise; this approximation (the "
    "plan, section 8, item 2) is reported with both controls' results"
)


def am2_limit(text: str) -> str:
    """AM2's declared limit, as written by the maintainer, read from the committed approval
    record (whitespace joined to single spaces)."""
    m = re.search(r'as written by the maintainer: "(.+?)"', text, flags=re.DOTALL)
    if not m:
        raise SystemExit("AM2's declared limit is not found in the approval record")
    return " ".join(m.group(1).split())


def s2_limits() -> list[str]:
    """S2's four limits, word for word, from S2's committed result (bound by its SHA-256)."""
    data = (ROOT / sc.S2_RESULT).read_bytes()
    if hashlib.sha256(data).hexdigest() != sc.blob_sha(sc.S2_RESULT):
        raise SystemExit("S2's result differs from its committed blob")
    limits = json.loads(data.decode("utf-8")).get("limits")
    if not isinstance(limits, list) or len(limits) != 4:
        raise SystemExit("S2's result does not hold its four limits")
    return limits


def clean(x):
    """JSON without NaN or Infinity: a non-finite float becomes None (BG4 round 1, item 7)."""
    if isinstance(x, float) and not math.isfinite(x):
        return None
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    return x


def dump(doc: dict) -> str:
    return json.dumps(clean(doc), indent=1, allow_nan=False) + "\n"


def lc_bytes(product_sha: str) -> bytes:
    data = (ROOT / LC_CACHE / f"{product_sha}.fits").read_bytes()
    if len(data) > sc.PRODUCT_BYTES_BOUND or hashlib.sha256(data).hexdigest() != product_sha:
        raise SystemExit(f"the cached light curve {product_sha[:12]} differs (fail closed)")
    return data


def chain_problems(entries: list[dict]) -> tuple[list[str], dict]:
    """The checks the freeze and the run share: code origin, the F1 binding, the screening
    manifest's approval and receipt, and the selection log's commit, receipt and content."""
    import s3_gate  # noqa: PLC0415

    bad = sc.refute_origin_problems() + sc.amendment9_problems()
    out: dict = {}
    if bad:
        return bad, out
    bad += committed_problems([SCREEN_MANIFEST, SELECTION_LOG])
    if bad:
        return bad, out
    screen_bytes = (ROOT / SCREEN_MANIFEST).read_bytes()
    screen_sha = hashlib.sha256(screen_bytes).hexdigest()
    screen_man = json.loads(screen_bytes.decode("utf-8"))
    bad += sc.binding_problems(screen_man.get("f1_binding") or {})
    bad += sc.chain_code_problems(screen_man.get("chain_code_sha256") or {})
    # the screening manifest's own code, which binds the approval gate (BF3 round 2, item 2)
    bad += [f"{rel} differs from the screening manifest" for rel, sha in
            (screen_man.get("code_sha256") or {}).items()
            if sc.blob_sha(rel) != sha or not sc.git_clean(rel)]  # fmt: skip
    why = s3_gate.check(sc.SCREEN_KIND, SCREEN_MANIFEST, screen_sha)
    if why:
        bad.append(f"the screening manifest's approval: {why}")
    else:
        bad += sc.chain_approval_problems(SCREEN_MANIFEST, screen_sha)
    runs = ROOT / ".cache" / "v0513" / "runs"
    bad += [f"screening: {x}" for x in sc.receipt_problems(SCREEN_MANIFEST, screen_sha, entries,
                                                            runs)]  # fmt: skip
    log_bytes = (ROOT / SELECTION_LOG).read_bytes()
    log_sha = hashlib.sha256(log_bytes).hexdigest()
    log = json.loads(log_bytes.decode("utf-8"))
    bad += [f"selection log: {x}" for x in sc.receipt_problems(SELECTION_LOG, log_sha, entries,
                                                                runs)]  # fmt: skip
    bad += sc.metered_output_problems(entries, sc.SCREEN_UNIT_NAME, SELECTION_LOG, log_sha)
    bad += selection_problems(log, screen_sha, screen_man)
    out = {"screen_sha": screen_sha, "screen_man": screen_man, "log_sha": log_sha, "log": log}
    return bad, out


def manifest_r_problems(man: dict, screen_man: dict, log: dict, base: str) -> list[str]:
    """Manifest R's per-star fields equal the screened selection's (BG4 round 1, item 3): the
    stars in selection order with their pool, class, product (file, SHA-256, sector) and masks;
    the quality bitmask; the base seed and the measurement ID; every slot's seed."""
    bad = []
    if man.get("measurement_id") != MEASUREMENT_ID:
        bad.append("manifest R's measurement ID is not v0513-s3-initial")
    if (man.get("seeds") or {}).get("base_seed") != base:
        bad.append("manifest R's base seed is not the plan's approval commit's")
    if (man.get("read") or {}).get("quality_bitmask_value") != int(
        screen_man["read"]["quality_bitmask_value"]
    ):
        bad.append("manifest R's quality bitmask is not the screening manifest's")
    want = selected_stars(log, screen_man)
    stars = man.get("stars") or []
    if [(s.get("tic"), s.get("pool"), s.get("class")) for s in stars] != [
        (w["tic"], w["pool"], w["class"]) for w in want
    ]:
        return [*bad, "manifest R's stars are not the selection, in its order"]
    for s, w in zip(stars, want, strict=True):
        p = w["row"]["product"]
        if s.get("product") != {"file": p["file"], "sha256": p["sha256"], "sector": p["sector"]}:
            bad.append(f"{s['tic']}: manifest R's product is not the screened product")
        if s.get("mask") != w["row"]["mask"]:
            bad.append(f"{s['tic']}: manifest R's masks are not the screening manifest's")
        # each seed bound to its declared slot ID, the slots 0 to 49 in order (BG4 round 3, 4)
        pairs = [(r.get("slot"), r.get("seed")) for r in s.get("slots") or []]
        stress = s.get("stress") or {}
        if pairs != [(i, slot_seed(base, s["tic"], i)) for i in range(SLOTS)] or (
            stress.get("slot") != "stress"
            or stress.get("seed") != slot_seed(base, s["tic"], "stress")
        ):
            bad.append(f"{s['tic']}: manifest R's slot seeds are not the rule's")
    return bad


def freeze() -> int:
    bad, ctx = chain_problems(journal())
    if bad:
        print(json.dumps({"refused": bad}))
        return 2
    screen_man, log = ctx["screen_man"], ctx["log"]
    commit = plan_approval_commit()
    base = base_seed(commit)
    bitmask = int(screen_man["read"]["quality_bitmask_value"])
    stars = []
    for st in selected_stars(log, screen_man):
        prod = st["row"]["product"]
        rec_prod = (st["record"].get("product") or {}).get("sha256")
        if rec_prod != prod["sha256"] or st["record"].get("class") != st["class"]:
            print(json.dumps({"refused": f"{st['tic']}: the screening record does not match"}))
            return 2
        t, f, s = star_curve(lc_bytes(prod["sha256"]), bitmask, st["row"]["mask"])
        sized = size_star(t, f, s, base, st["tic"])
        stars.append({
            "tic": st["tic"], "pool": st["pool"], "class": st["class"],
            "product": {"file": prod["file"], "sha256": prod["sha256"], "sector": prod["sector"]},
            "mask": st["row"]["mask"], "cadences": int(t.size),
            "cadence_days": cadence_days(t), "curve_input_sha256": input_sha256(t, f, s),
            "screening_activity": {k: st["record"].get(k) for k in ("A", "bins", "class")},
            **sized,
        })  # fmt: skip
    from refute.packs.tess.params import DetrendParams  # noqa: PLC0415

    doc = {
        "schema": SCHEMA,
        "labels": ["exploratory", "method_status: not_validated"],
        "decisions": "the approved step 3 plan (AM), sections 3 and 8; AM2 (detrend_parts, every "
        "cadence); revision 4, line 555 (AT1); amendment 6 rev3; BG3 (#218)",
        "measurement_id": MEASUREMENT_ID,
        "seeds": {
            "plan_approval_commit": commit,
            "base_seed": base,
            "rule": "base = SHA-256(the approval commit's lowercase hex ID, ASCII); a slot's PCG64 "
            "seed = int(first 16 hex digits of SHA-256('<base>/<measurement ID>/<TIC>/<slot>')), "
            "slot 0 to 49 or 'stress'",
        },
        "f1_binding": sc.f1_binding(),
        "screening_manifest": {"file": SCREEN_MANIFEST, "sha256": ctx["screen_sha"]},
        "selection_log": {"file": SELECTION_LOG, "sha256": ctx["log_sha"]},
        "code_sha256": {rel: sc.sha_file(rel) for rel in CODE},
        "read": {
            "reader": "refute.packs.tess.adapter.read_spoc_lightcurve",
            "quality_bitmask_value": bitmask,
            "source": LC_CACHE + "/<product sha256>.fits",
            "masks": "the screening manifest's, masked cadences removed",
            "errors": "positive finite only",
        },  # fmt: skip
        "detrend": {
            "function": "refute.packs.tess.detrend.detrend_parts",
            "params": DetrendParams().model_dump(),
            "rule": "the flux and its error divided by the trend at every cadence; no "
            "cadence removed; the scheduled windows (the box widened by "
            "transit_mask_half_width_durations either side) masked from the trend fit; "
            "the upper clip's would-be removals counted",
        },  # fmt: skip
        "f1": "refute.packs.tess.screen_d5.f1_box(t, flux/trend, err/trend, period, t0, 2.5 h)",
        "geometry": {
            "box_days": BOX_DAYS,
            "period_days": [P_MIN, P_MAX],
            "max_draws": MAX_DRAWS,
            "min_epoch_fraction": MIN_EPOCH_FRACTION,
            "nominal_cadence_minutes": NOMINAL_CADENCE_MIN,
            "nominal_cadences_per_epoch": NOMINAL_PER_EPOCH,
            "min_cadences_per_good_epoch": MIN_PER_EPOCH,
            "min_good_epochs_per_parity": MIN_GOOD_EPOCHS_PER_PARITY,
        },  # fmt: skip
        "sizing": "w = 1/s^2 (inverse variance); W_odd, W_even the in-box weight sums; sigma_r^2 "
        "= max(0, the variance of the inverse-variance weighted means of the nonoverlapping "
        "box-width out-of-box bins, anchored at the first cadence, minus the mean of 1/W_b); no "
        "bin minimum; N_eff = (sum W_e)^2/sum W_e^2 over the epoch weight sums; SE = "
        "sqrt(1/(W_odd+W_even) + sigma_r^2/N_eff); mean depth = target x SE; a non-finite "
        "reference makes the slot non-evaluable (the plan, lines 115 to 119 and 129; BH1)",
        "red_control_approximation": RED_APPROXIMATION,
        "am2": {
            "record": {"file": AM2_RECORD, "sha256": sc.blob_sha(AM2_RECORD)},
            "declared_limit": am2_limit(sc.head_text(AM2_RECORD)),  # its committed blob
            "reported": "the default detrend's upper-clip would-be removals per star and per class",
        },  # fmt: skip
        "arms": {
            "null": "equal depth",
            "alternating": "shallow to deep 0.60 at the same mean",
            "white": "deeper + 5 sqrt(1/W_odd + 1/W_even)",
            "red": "deeper + 5 sqrt(1/W_odd + 1/W_even + sigma_r^2 (1/N_eff,odd + 1/N_eff,even))",
            "deeper": "odd for an even slot, even for an odd slot",
            "valid_depth": "(0, 0.20]",
        },  # fmt: skip
        "bands": [
            {"slots": [lo, hi - 1], "snr": [smin, smax], "target": tg}
            for lo, hi, smin, smax, tg in BANDS
        ],  # fmt: skip
        "stress": {
            "shape": "trapezoid, 2.5 h total, 10 % ingress and egress",
            "target_snr": STRESS_SNR,
            "reported": "separately",
        },  # fmt: skip
        "rule": {
            "null": f"per class, at most {NULL_MAX_FAIL} fails of {PLANNED_PER_CLASS} and "
            "zero not_assessed",
            "red": f"per class, at least {RED_MIN_FAIL} fails of "
            f"{PLANNED_PER_CLASS} and zero not_assessed",
            "losses": "a missing, exhausted "
            "or non-evaluable planned null or red slot counts as not_assessed",
        },  # fmt: skip
        "single_use": {
            "unit": RUN_UNIT,
            "launcher": LAUNCHER,
            "marker_dir": MARKER_DIR,
            "batches": "one per star, under " + BATCH_FOLDER,
            "resume": "never: a refused or incomplete run is a stop",
        },  # fmt: skip
        "declared_limits": [
            "sensitivity is gated on the five-reference-sigma contrast",
            "the 1 % criterion is an engineering check",
            "with 20 stars per class, the Wilson upper endpoint is about 16 % even at zero "
            "affected stars",
            "repeated injections on one star establish neither independent-target confidence "
            "nor a population-wide bound",
        ],
        "s2_limits": s2_limits(),
        "stars": stars,
    }
    out = Path(os.environ["REFUTE_RUN_OUT"]) / "s3-manifest-r.json"
    out.write_text(dump(doc), encoding="utf-8", newline="\n")
    n_eval = sum(1 for s in stars for r in s["slots"] if r.get("evaluable"))
    print(json.dumps({"stars": len(stars), "evaluable_slots": n_eval}))
    return 0


# --- single use (as S2's, BE2; the launcher is launch_v9.py, amendment 9) ---------------------


def run_launch_problems(entries: list[dict], out: Path, runs: Path, unit_argv: list) -> list[str]:
    """The run is the live run of the unit's ONLY launch: one 'before' entry, the journal's
    last and open, in its own run folder, by launch_v9.py with the unit's argv, no approval and
    no retry."""
    befores = [e for e in entries if e.get("event") == "before" and e.get("unit") == RUN_UNIT_NAME]
    if len(befores) != 1:
        return [f"the journal holds {len(befores)} launches of {RUN_UNIT_NAME}, not exactly one"]
    own = befores[0]
    bad = []
    folder = out.resolve().parent
    tag = own.get("attempt_id", "")[:12]
    if (
        out.name != "out"
        or folder.parent != runs.resolve()
        or folder.name != (f"{RUN_UNIT_NAME}__{tag}")
    ):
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


def split_cmdline(cmdline: str) -> list[str]:
    """A Windows command line split as CPython splits it (``CommandLineToArgvW``)."""
    import ctypes  # noqa: PLC0415 - Windows only
    from ctypes import wintypes  # noqa: PLC0415

    shell32 = ctypes.WinDLL("shell32", use_last_error=True)
    shell32.CommandLineToArgvW.restype = ctypes.POINTER(wintypes.LPWSTR)
    shell32.CommandLineToArgvW.argtypes = [wintypes.LPCWSTR, ctypes.POINTER(ctypes.c_int)]
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    n = ctypes.c_int(0)
    argv = shell32.CommandLineToArgvW(cmdline, ctypes.byref(n))
    try:
        return [argv[i] for i in range(n.value)]
    finally:
        k32.LocalFree(argv)


def launcher_cmdline_problems(args: list[str] | None, unit_rel: str) -> list[str]:
    """The meter's own command line: launch_v9.py followed by EXACTLY the unit's spec; only
    interpreter options before the script."""
    if not args:
        return ["the launcher's command line could not be read"]
    norm = [a.replace("\\", "/") for a in args]
    script = [i for i, a in enumerate(norm) if a.endswith(LAUNCHER_REL)]
    if len(script) != 1:
        return [f"the ancestor process is not {LAUNCHER}"]
    i = script[0]
    bad = []
    if norm[i + 1 :] != [unit_rel]:
        bad.append("the launch carried an option or an argument besides the unit's spec")
    if any(not a.startswith("-") for a in norm[1:i]):
        bad.append(f"the interpreter carried an argument before {LAUNCHER}")
    return bad


def launcher_cmdline(levels: int = 6) -> str | None:
    """The command line of the nearest ancestor process running launch_v9.py (CIM)."""
    script = (
        f"$p = {int(os.getppid())}; for ($i = 0; $i -lt {levels} -and $p; $i++) {{ "
        '$w = Get-CimInstance Win32_Process -Filter "ProcessId=$p"; if (-not $w) { break }; '
        "if ($w.CommandLine -match 'launch_v9\\.py') { $w.CommandLine; break }; "
        "$p = $w.ParentProcessId }"
    )
    res = subprocess.run(  # noqa: S603
        ["powershell", "-NoProfile", "-Command", script],  # noqa: S607
        capture_output=True, text=True, check=False,
    )  # fmt: skip
    return res.stdout.strip() or None


def run_key(man_sha: str, src_commit: str, code: dict, unit_sha: str | None) -> str:
    doc = {"manifest_sha256": man_sha, "src_commit": src_commit,
           "code_sha256": dict(sorted(code.items())), "run_unit_sha256": unit_sha}  # fmt: skip
    text = json.dumps(doc, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def run_marker(key: str, folder: Path | None = None) -> Path:
    return (folder or ROOT / MARKER_DIR) / f"s3-panel-run-consumed-{key[:16]}.json"


_WORKER_READY = False


def _worker_init(prefix: str) -> None:
    global _WORKER_READY  # noqa: PLW0603 - set once per worker, before any task
    sys.pycache_prefix = prefix
    bad = sc.refute_origin_problems()
    if bad:
        raise RuntimeError("; ".join(bad))
    _WORKER_READY = True


def batch_authorization_problems(gated_sha: str, folder: str, key: str, token: str) -> list[str]:
    bad = []
    if not _WORKER_READY:
        bad.append("the worker was not initialized by the guarded run")
    if Path(folder).resolve() != (ROOT / BATCH_FOLDER / gated_sha[:16]).resolve():
        bad.append("the batch folder is not the manifest's")
    try:
        m = json.loads(run_marker(key).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return [*bad, "no consumption marker of this run"]
    tsha = hashlib.sha256(token.encode("utf-8")).hexdigest() if token else None
    if m.get("key") != key or m.get("manifest_sha256") != gated_sha:
        bad.append("the consumption marker names another run")
    if not tsha or m.get("token_sha256") != tsha:
        bad.append("not this run's single-use credential")
    return bad


def ci_evidence_problems(commit: str, prefix: str) -> list[str]:
    ev = subprocess.run(  # noqa: S603
        [sys.executable, "-I", "-B", "-X", f"pycache_prefix={prefix}",
         str(ROOT / "scripts" / "ci_evidence.py"), commit, "--level", "full"],
        capture_output=True, text=True, check=False, cwd=ROOT,
    )  # fmt: skip
    return [] if ev.returncode == 0 else ["ci_evidence.py <src/ commit> --level full fails"]


def single_use_problems(man: dict, man_sha: str, out: Path, entries: list[dict]) -> tuple:
    bad = committed_problems([*CODE, MANIFEST_R, SCREEN_MANIFEST, SELECTION_LOG])
    stray = guard.stray_src_files(sc._git("ls-files", "--others", "--", "src/").stdout.decode())  # noqa: SLF001
    if stray:
        bad.append(f"untracked or ignored files in src/: {stray[:5]}")
    unit = json.loads((ROOT / RUN_UNIT).read_text(encoding="utf-8"))
    bad += run_launch_problems(entries, out, ROOT / ".cache" / "v0513" / "runs", unit["argv"])
    own = next((e for e in entries if e.get("event") == "before"
                and e.get("unit") == RUN_UNIT_NAME), {})  # fmt: skip
    unit_sha = sc.blob_sha(RUN_UNIT)
    me = CODE[0]
    ident = own.get("identity_sha256") or {}
    if ident.get(RUN_UNIT) != unit_sha or ident.get(me) != sc.blob_sha(me):
        bad.append("the launch's identity SHA-256 of the tool or the unit differ from their blobs")
    import msvcrt  # noqa: PLC0415 - Windows only

    stdout_path = guard._final_path(msvcrt.get_osfhandle(sys.stdout.fileno()))  # noqa: SLF001
    lock = ROOT / ".cache" / "v0513" / "launcher.lock"
    bad += guard.launcher_problems(out, lock, stdout_path, guard.in_job())
    cmd = launcher_cmdline()
    bad += launcher_cmdline_problems(split_cmdline(cmd) if cmd else None, RUN_UNIT)
    commit = str((man.get("f1_binding") or {}).get("src_commit") or "")
    key = run_key(man_sha, commit, man.get("code_sha256") or {}, unit_sha)
    if run_marker(key).exists():
        bad.append("the consumption marker of this run exists")
    return bad, key


def workers() -> int:
    from refute.core.runner import default_workers  # noqa: PLC0415

    def business(t: datetime) -> bool:
        return t.weekday() < 5 and 8 <= t.hour < 18

    now = datetime.now()
    window = [now + timedelta(minutes=m) for m in range(0, 31)]
    limit = 10 if any(business(t) for t in window) else 20
    return max(1, min(limit, default_workers()))


def run_star(args) -> dict:
    man_path, gated_sha, index, folder, key, token = args
    why = batch_authorization_problems(gated_sha, folder, key, token)
    if why:
        return {"star": index, "refused": why}
    man_bytes = Path(man_path).read_bytes()
    if hashlib.sha256(man_bytes).hexdigest() != gated_sha:
        return {"star": index, "refused": "manifest bytes changed"}
    man = json.loads(man_bytes.decode("utf-8"))
    star = man["stars"][index]
    name = f"star-{index:02d}-{star['tic']}"
    try:
        fd = os.open(Path(folder, f"{name}.started"), os.O_WRONLY | os.O_CREAT | os.O_EXCL)
    except FileExistsError:
        return {"star": index, "refused": "star already started"}
    os.fsync(fd)
    os.close(fd)
    bitmask = int(man["read"]["quality_bitmask_value"])
    t, f, s = star_curve(lc_bytes(star["product"]["sha256"]), bitmask, star["mask"])
    if input_sha256(t, f, s) != star["curve_input_sha256"]:
        return {"star": index, "refused": "the uninjected curve differs (no F1 call)"}
    sector = int(star["product"]["sector"])
    rows = []
    for slot in star["slots"]:
        for arm in ARMS:
            row = {"slot": slot["slot"], "arm": arm}
            if not slot.get("evaluable"):
                rows.append({**row, "state": "not_assessed", "reason": slot["reason"]})
                continue
            g = slot["geometry"]
            res = run_case(t, f, s, sector, g["period_days"], g["t0_btjd"],
                           slot["arms"][arm], False, slot["input_sha256"][arm])  # fmt: skip
            if res["state"] == "refused":
                return {"star": index, "refused": f"slot {slot['slot']} {arm}: {res['reason']}"}
            rows.append({**row, **res})
    st = star["stress"]
    if st.get("evaluable"):
        g = st["geometry"]
        res = run_case(t, f, s, sector, g["period_days"], g["t0_btjd"], st["depths"], True,
                       st["input_sha256"])  # fmt: skip
        if res["state"] == "refused":
            return {"star": index, "refused": f"stress: {res['reason']}"}
        stress = {"slot": "stress", **res}
    else:
        stress = {"slot": "stress", "state": "not_assessed", "reason": st.get("reason")}
    doc = {"star": index, "tic": star["tic"], "class": star["class"],
           "manifest_sha256": gated_sha, "rows": rows, "stress": stress}  # fmt: skip
    body = json.dumps(doc, sort_keys=True)
    rec = {"record": doc, "record_sha256": hashlib.sha256(body.encode("utf-8")).hexdigest()}
    tmp = Path(folder, f"{name}.tmp")
    tmp.write_text(json.dumps(rec) + "\n", encoding="utf-8", newline="\n")
    os.replace(tmp, Path(folder, f"{name}.json"))
    return {"star": index, "n": len(rows), "name": name, "record_sha256": rec["record_sha256"]}


def run(man_rel: str) -> int:
    out = Path(os.environ["REFUTE_RUN_OUT"])
    prefix = str(out / "pycache")
    sys.pycache_prefix = prefix
    if man_rel != MANIFEST_R:
        print(json.dumps({"refused": "not manifest R's path"}))
        return 2
    man_bytes = (ROOT / man_rel).read_bytes()
    man_sha = hashlib.sha256(man_bytes).hexdigest()
    man = json.loads(man_bytes.decode("utf-8"))
    if man.get("schema") != SCHEMA:
        print(json.dumps({"refused": "not manifest R of this schema"}))
        return 2
    for rel in CODE:
        if man.get("code_sha256", {}).get(rel) != sc.sha_file(rel):
            print(json.dumps({"refused": f"{rel} differs from manifest R"}))
            return 2
    entries = journal()
    bad, ctx = chain_problems(entries)
    if not bad and (man.get("screening_manifest") or {}).get("sha256") != ctx["screen_sha"]:
        bad.append("manifest R names another screening manifest")
    if not bad and (man.get("selection_log") or {}).get("sha256") != ctx["log_sha"]:
        bad.append("manifest R names another selection log")
    if not bad:
        base = base_seed(plan_approval_commit())
        bad += manifest_r_problems(man, ctx["screen_man"], ctx["log"], base)
    runs = ROOT / ".cache" / "v0513" / "runs"
    bad += [f"manifest R: {x}" for x in sc.receipt_problems(man_rel, man_sha, entries, runs)]
    bad += sc.metered_output_problems(entries, "s3-panel-freeze", man_rel, man_sha)
    bad += sc.binding_problems(man.get("f1_binding") or {})
    if bad:
        print(json.dumps({"refused": bad}))
        return 2
    bad, key = single_use_problems(man, man_sha, out, entries)
    bad += ci_evidence_problems(str(man["f1_binding"]["src_commit"]), prefix)
    if bad:
        print(json.dumps({"refused": bad}))
        return 2
    folder = ROOT / BATCH_FOLDER / man_sha[:16]
    if folder.exists() and any(folder.iterdir()):
        print(json.dumps({"refused": "the batch folder of manifest R is not empty"}))
        return 2
    token = secrets.token_hex(32)  # the run's single-use credential, never written
    (ROOT / MARKER_DIR).mkdir(parents=True, exist_ok=True)
    try:
        guard.claim_marker(run_marker(key), {
            "key": key, "manifest": man_rel, "manifest_sha256": man_sha,
            "src_commit": man["f1_binding"]["src_commit"],
            "run_unit_sha256": sc.blob_sha(RUN_UNIT), "code_sha256": man.get("code_sha256"),
            "token_sha256": hashlib.sha256(token.encode("utf-8")).hexdigest(),
        })  # fmt: skip
    except FileExistsError:
        print(json.dumps({"refused": "the consumption marker of this run exists"}))
        return 2
    folder.mkdir(parents=True, exist_ok=True)
    todo = [(str(ROOT / man_rel), man_sha, i, str(folder), key, token)
            for i in range(len(man["stars"]))]  # fmt: skip
    t0 = time.monotonic()
    results = []
    n = workers()
    with ProcessPoolExecutor(max_workers=n, initializer=_worker_init, initargs=(prefix,)) as pool:
        pending = list(todo)
        while pending and time.monotonic() - t0 < PART_SECONDS:
            wave, pending = pending[:n], pending[n:]
            got = list(pool.map(run_star, wave))
            results.extend(got)
            if any("refused" in r for r in got):
                break
    refused = [r for r in results if "refused" in r]
    # the batch records this launch wrote, by their hashes: the decision's witness (BF3 round 2,
    # item 5)
    records = {r["name"]: r["record_sha256"] for r in results if "record_sha256" in r}
    print(json.dumps({"consumption_key": key, "stars_run": len(results), "left": len(pending),
                      "refused": refused, "records": records}))  # fmt: skip
    return 5 if refused else 6 if pending else 0


def run_witness_problems(entries: list[dict], runs: Path, written: dict[str, str]) -> list[str]:
    """The decision's records come from the panel's single successful run (Codex BF3 round 2,
    item 5): exactly one launch of s3-panel-run, by launch_v9.py, with an 'after' entry of exit
    0; its stdout (the SHA-256 the journal records) reports no refusal, nothing left, and the
    same record hashes as the batch files, one per star."""
    befores = [e for e in entries if e.get("event") == "before" and e.get("unit") == RUN_UNIT_NAME]
    if len(befores) != 1 or befores[0].get("launcher") != LAUNCHER:
        return ["not exactly one launch of the panel run by launch_v9.py"]
    aid = befores[0].get("attempt_id", "")
    after = [e for e in entries if e.get("event") == "after" and e.get("attempt_id") == aid]
    if len(after) != 1 or after[0].get("exit_code") != 0:
        return ["the panel run did not end with exit 0"]
    out = runs / f"{RUN_UNIT_NAME}__{aid[:12]}" / "stdout.txt"
    if not out.is_file() or sc.sha_bytes(out.read_bytes()) != after[0].get("stdout_sha256"):
        return ["the panel run's stdout is missing or differs from the journal"]
    try:
        said = json.loads(out.read_text(encoding="utf-8").strip().splitlines()[-1])
    except (ValueError, IndexError):
        return ["the panel run's stdout is not readable"]
    if said.get("refused") != [] or said.get("left") != 0:
        return ["the panel run reported a refusal or stars left"]
    if said.get("records") != written:
        return ["the batch records are not the ones the panel run wrote"]
    return []


# --- the decision, from manifest R and the batch records only ---------------------------------


def wilson(k: int, n: int) -> list[float] | None:
    if n == 0:
        return None
    p = k / n
    den = 1 + Z * Z / n
    centre = p + Z * Z / (2 * n)
    half = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n))
    return [(centre - half) / den, (centre + half) / den]


def read_star(path: Path, man_sha: str, hashes: dict | None = None) -> dict | None:
    """A batch record, only if its hash and manifest check; its record hash is put in
    ``hashes`` under the batch's name."""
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
    if hashes is not None:
        hashes[path.stem] = doc["record_sha256"]
    return rec


STATES = ("pass", "fail", "not_assessed")


def records_problems(man: dict, records: list[dict]) -> list[str]:
    """Every star's record matches manifest R (BH1 item 3): its TIC and class; at most one row
    per planned (slot, arm), each with a known state (a missing one counts as not_assessed); an
    evaluable slot's row carries manifest R's input SHA-256 for its arm; a non-evaluable slot's
    rows are not_assessed with no input; the stress row has a known state and, if evaluable,
    manifest R's input SHA-256, otherwise it is not_assessed with no input."""
    bad = []
    if len(records) != len(man["stars"]):
        return ["not one record per star of manifest R"]
    for s, rec in zip(man["stars"], records, strict=True):
        tag = f"star {s['tic']}"
        if rec.get("tic") != s["tic"] or rec.get("class") != s["class"]:
            bad.append(f"{tag}: the record's TIC or class differs from manifest R")
            continue
        rows = rec.get("rows")
        if (
            not isinstance(rows, list)
            or not all(isinstance(r, dict) for r in rows)
            or (not isinstance(rec.get("stress"), dict))
        ):  # the shape decide_from reads (BG4 round 3, item 2)
            bad.append(f"{tag}: the record has no list of rows or no stress row")
            continue
        seen = set()
        slots = {r["slot"]: r for r in s["slots"]}
        for row in rows:
            key = (row.get("slot"), row.get("arm"))
            if key in seen:
                bad.append(f"{tag}: a duplicate row {key}")
                continue
            seen.add(key)
            if row.get("slot") not in slots or row.get("arm") not in ARMS:
                bad.append(f"{tag}: a row outside the planned slots and arms {key}")
                continue
            if row.get("state") not in STATES:
                bad.append(f"{tag}: an unknown state in row {key}")
                continue
            slot = slots[row["slot"]]
            if slot.get("evaluable"):
                if row.get("input_sha256") != slot["input_sha256"][row["arm"]]:
                    bad.append(f"{tag}: row {key}'s input SHA-256 differs from manifest R")
            elif row["state"] != "not_assessed" or row.get("input_sha256") is not None:
                bad.append(f"{tag}: a non-evaluable slot's row {key} was scored")
        # a missing planned row is not refused: it counts as not_assessed in its class (the plan,
        # line 146; Codex BG4 round 2, item 2), as decide_from does
        st, frozen = rec.get("stress") or {}, s.get("stress") or {}
        if st.get("state") not in STATES:
            bad.append(f"{tag}: the stress row has an unknown state")
        elif frozen.get("evaluable"):
            if st.get("input_sha256") != frozen.get("input_sha256"):
                bad.append(f"{tag}: the stress row's input SHA-256 differs from manifest R")
        elif st["state"] != "not_assessed" or st.get("input_sha256") is not None:
            bad.append(f"{tag}: a non-evaluable stress case was scored")
    return bad


def decide_code_problems(man: dict) -> list[str]:
    """The decision's own code and unit have manifest R's SHA-256 (BH1 item 3)."""
    code = man.get("code_sha256") or {}
    return [f"{rel} differs from manifest R" for rel in (CODE[0], DECIDE_UNIT)
            if code.get(rel) != sc.sha_file(rel)]  # fmt: skip


def clip_counts(rows: list[dict]) -> int:
    return int(sum(int(r.get("upper_clip_would_remove") or 0) for r in rows))


def tally(rows: list[dict]) -> dict:
    n = len(rows)
    fail = sum(r["state"] == "fail" for r in rows)
    na = sum(r["state"] == "not_assessed" for r in rows)
    return {"n": n, "fail": fail, "not_assessed": na, "wilson_95": wilson(fail, n)}


def cluster_interval(per_star: list[tuple[int, int]], seed: int) -> list[float] | None:
    """A star-cluster bootstrap 95 % interval of the fail fraction (reported only)."""
    if not per_star:
        return None
    rng = np.random.Generator(np.random.PCG64(seed))
    fails = np.array([a for a, _ in per_star], dtype=float)
    ns = np.array([b for _, b in per_star], dtype=float)
    idx = rng.integers(0, len(per_star), size=(BOOTSTRAP, len(per_star)))
    rates = fails[idx].sum(axis=1) / np.maximum(ns[idx].sum(axis=1), 1.0)
    return [float(np.quantile(rates, 0.025)), float(np.quantile(rates, 0.975))]


def decide_from(man: dict, records: list[dict]) -> dict:
    """The rule of manifest R from its records (pure: no file access)."""
    base = man["seeds"]["base_seed"]
    out = {}
    passes = True
    for cls in ("quiet", "active"):
        stars = [s for s in man["stars"] if s["class"] == cls]
        by_star = {r["tic"]: r for r in records if r["class"] == cls}
        planned = {arm: [] for arm in ARMS}
        per_star = []
        stress = []
        for s in stars:
            rec = by_star.get(s["tic"])
            rows = rec["rows"] if rec else []
            got = {(r["slot"], r["arm"]): r for r in rows}
            star_counts = {}
            for arm in ARMS:
                arm_rows = [
                    got.get((slot, arm))
                    or {"slot": slot, "arm": arm, "state": "not_assessed", "reason": "missing"}
                    for slot in range(SLOTS)
                ]
                planned[arm].extend(arm_rows)
                star_counts[arm] = tally(arm_rows)
            st = (rec or {}).get("stress") or {"state": "missing"}
            per_star.append({"tic": s["tic"], **{a: star_counts[a] for a in ARMS},
                             "upper_clip_would_remove": clip_counts(rows),
                             "upper_clip_would_remove_stress": clip_counts([st])})  # fmt: skip
            stress.append({"tic": s["tic"], **st})
        null, red = tally(planned["null"]), tally(planned["red"])
        null_ok = (
            null["n"] == PLANNED_PER_CLASS
            and null["fail"] <= NULL_MAX_FAIL
            and (null["not_assessed"] == 0)
        )
        red_ok = (
            red["n"] == PLANNED_PER_CLASS
            and red["fail"] >= RED_MIN_FAIL
            and (red["not_assessed"] == 0)
        )
        passes = passes and null_ok and red_ok and len(stars) == GOAL
        bands = {}
        for lo, hi, smin, smax, _ in BANDS:
            alt = [r for r in planned["alternating"] if lo <= r.get("slot", -1) < hi]
            bands[f"[{smin}, {smax})"] = tally(alt)
        seed = int(hashlib.sha256(f"{base}/{MEASUREMENT_ID}/bootstrap/{cls}".encode()).hexdigest()
                   [:16], 16)  # fmt: skip
        out[cls] = {
            "stars": len(stars), "null": null, "red": red, "white": tally(planned["white"]),
            "alternating": tally(planned["alternating"]), "alternating_by_band": bands,
            "null_ok": null_ok, "red_ok": red_ok,
            "null_cluster_95": cluster_interval(
                [(p["null"]["fail"], p["null"]["n"]) for p in per_star], seed),
            "red_cluster_95": cluster_interval(
                [(p["red"]["fail"], p["red"]["n"]) for p in per_star], seed + 1),
            "per_star": per_star, "stress": stress,
            "upper_clip_would_remove": sum(p["upper_clip_would_remove"] for p in per_star),
            "upper_clip_would_remove_stress": sum(
                p["upper_clip_would_remove_stress"] for p in per_star),
        }  # fmt: skip
    return {"classes": out, "panel_passes": passes}


def decide(man_rel: str) -> int:
    if man_rel != MANIFEST_R:
        print(json.dumps({"refused": "not manifest R's path"}))
        return 4
    man_bytes = (ROOT / man_rel).read_bytes()
    man_sha = hashlib.sha256(man_bytes).hexdigest()
    man = json.loads(man_bytes.decode("utf-8"))
    if man.get("schema") != SCHEMA:
        print(json.dumps({"refused": "not manifest R of this schema"}))
        return 4
    bad = decide_code_problems(man)
    if bad:
        print(json.dumps({"refused": bad}))
        return 4
    folder = ROOT / BATCH_FOLDER / man_sha[:16]
    records, hashes = [], {}
    for i, s in enumerate(man["stars"]):
        rec = read_star(folder / f"star-{i:02d}-{s['tic']}.json", man_sha, hashes)
        if rec is None:
            print(json.dumps({"refused": f"missing or unchecked record of star {i} ({s['tic']})"}))
            return 4
        records.append(rec)
    bad = run_witness_problems(journal(), ROOT / ".cache" / "v0513" / "runs", hashes)
    bad += records_problems(man, records)
    if bad:
        print(json.dumps({"refused": bad}))
        return 4
    res = decide_from(man, records)
    doc = {
        "schema": RESULT_SCHEMA,
        "measurement_id": MEASUREMENT_ID,
        "labels": ["exploratory", "method_status: not_validated"],
        "manifest": man_rel,
        "manifest_sha256": man_sha,
        **res,
        "rule": man["rule"],
        "declared_limits": man["declared_limits"],
        "am2_declared_limit": man["am2"]["declared_limit"],
        "red_control_approximation": man["red_control_approximation"],
        "s2_limits": man["s2_limits"],
    }
    out = Path(os.environ["REFUTE_RUN_OUT"]) / "s3-result-r.json"
    out.write_text(dump(doc), encoding="utf-8", newline="\n")
    print(json.dumps({"panel_passes": res["panel_passes"]}))
    return 0


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "freeze" and len(sys.argv) == 2:
        return freeze()
    if mode == "run" and len(sys.argv) == 3:  # single use: no further argument
        return run(sys.argv[2])
    if mode == "decide" and len(sys.argv) == 3:
        return decide(sys.argv[2])
    sys.stderr.write(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
