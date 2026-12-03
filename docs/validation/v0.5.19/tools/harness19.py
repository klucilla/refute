"""v0.5.19 (#218, #224, block DD): the harness of the charter's section 3, for #224's third and last
round (one confirmatory measurement of F1 correction 5 on fresh stars).

Labels: ``exploratory``, ``method_status: not_validated`` until the lock (the charter's header);
written and tested on synthetic data only. Nothing here reads a light curve, a target list or an
index, downloads anything or calls F1 by itself: every read and the scorer are callables handed in
by the caller, so the lock fixes them with the runner that uses this file.

What it holds (the charter, section 3):

- **The pool walk** (``docs/plans/v0.5.17-pool-rule.md`` revision 3, sections 3 and 5): TIC
  matching (``canonical_tic``), the deduplicated frame assigned to each TIC's earliest eligible
  sector (``build_frame``), the seed (``pool_seed``: the lowercase SHA-256 hex digest of the UTF-8
  lowercase lock commit ID), the global order (``walk_order``: ascending SHA-256 of
  ``<seed>/<TIC>``, ties by numeric TIC), the activity class (``classify_curve``: v0.5.13's
  statistic A with an empty mask; quiet below 1.5, active from 3) and the walk itself (``walk``:
  the first G quiet and the first G active distinct TICs; every position consumed; stop at full
  quotas, frame exhaustion or the walk-completion cutoff). Path 2 (the charter, section 4) stops at
  the quiet quota.
- **The panel manifest, slots 0 to 19** (``size_star``): Manifest R's geometry and parity rules,
  reused from ``docs/validation/v0.5.13/tools/s3_panel.py`` (``draw_geometry``, ``band_of``,
  ``deeper_parity``, ``reference_terms``, ``inject``, ``input_sha256``), pinned with
  ``s3_screen.py`` and the module ``s3_panel`` imports by their SHA-256 (``PINNED``); each slot's
  PCG64 seed is the first 16 hex digits of SHA-256(``<seed>/v0519-f1c5-confirm/<TIC>/<slot>``).
- **The null and R-a red arms, D = 2.00** (``docs/plans/v0.5.17-gates-spec.md``, section 5): the
  common depth b = s x sigma_ref on both parities (s = 12.5 for slots 0 to 16, 22.5 for 17 to 19),
  and b + D x sigma_ref on the deeper parity (odd for an even slot). A slot outside (0, 0.20], with
  an exhausted geometry or without a sizing reference is a harness loss in both arms.
- **The sigma_ref estimator** (``sigma_ref``, named by this file and its SHA-256 in the lock):
  Manifest R's sizing reference on the contrast scale, computed with no F1 output; see its
  docstring for the reading it takes.
- **The scoring** (``score_star``): each arm injected into the normalized, un-detrended flux
  (multiplicative), its input SHA-256 checked, then the scorer called with ``mode="am2"`` and the
  product's sector (correction 5 detrends inside: AM2).
- **The gate count** (``decide``): per class and gated arm, rejections, assessed and lost rows
  (harness losses apart from F1's), the null, red and coverage gates, and the check under Path 1
  or 2 (the charter, sections 4 and 5), with the measurement's status kept apart from the check.
"""

from __future__ import annotations

import hashlib
import math
import re
import sys
from collections.abc import Callable, Iterable
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
V0513_TOOLS = ROOT / "docs" / "validation" / "v0.5.13" / "tools"

# The reused v0.5.13 files, unchanged since 341eec55 (SHA-256 of the committed LF bytes).
PINNED = {
    "docs/validation/v0.5.13/tools/s3_panel.py": (
        "baa34a50eda2764fa564e297964b590ff6a0a8f47ede6799e30ed7c32cf5b7b6"
    ),
    "docs/validation/v0.5.13/tools/s3_screen.py": (
        "8b6802d7f72cd473c1700e18789eb57bd95645c39b186e89571545b5404b22dd"
    ),
    "docs/validation/v0.5.13/tools/m227_sc3_probe_v2.py": (
        "bc316e1dea03fc5e265822ef1b6985c1913bcefc90704b415c73c8c535354119"
    ),
}


def pinned_problems(pinned: dict[str, str] = PINNED, root: Path = ROOT) -> list[str]:
    """Each reused file present with its pinned SHA-256."""
    out = []
    for rel, want in pinned.items():
        p = root / rel
        if not p.is_file():
            out.append(f"{rel}: missing")
            continue
        got = hashlib.sha256(p.read_bytes()).hexdigest()
        if got != want:
            out.append(f"{rel}: SHA-256 {got} is not the pinned {want}")
    return out


_problems = pinned_problems()
if _problems:
    raise SystemExit("refused: " + "; ".join(_problems))
sys.path.insert(0, str(V0513_TOOLS))

import s3_panel as sp  # noqa: E402
import s3_screen as sc  # noqa: E402

LABELS = ["exploratory", "method_status: not_validated"]
MEASUREMENT_ID = "v0519-f1c5-confirm"

# the gates (docs/plans/v0.5.17-gates-spec.md, section 5); the lock restates them, never changes
G = 100  # distinct stars per class
M = 20  # contrast slots per star, IDs 0 to 19
N = G * M  # 2,000 planned rows per class and gated arm
C_N = 17  # null: pass iff at most 17 rejections among the assessed rows, at least one assessed
D = 2.00  # R-a: D x sigma_ref added to the deeper parity
C_R = 61  # red: pass iff at least 61 rejections among the N rows
C_L = 199  # coverage: pass iff at most 199 lost rows in each gated arm
ARMS = ("null", "red")
CLASSES = ("quiet", "active")
PATHS = (1, 2)
MEASUREMENT_STATES = ("complete", "interrupted", "not run")
QUIET_BELOW = sc.QUIET_BELOW  # 1.5 (the pool rule, section 5)
ACTIVE_FROM = sc.ACTIVE_FROM  # 3.0
BOX_DAYS = sp.BOX_DAYS  # 2.5 hours
DEPTH_MAX = sp.DEPTH_MAX  # 0.20
MODE = "am2"  # the product's own pipeline: AM2 inside correction 5

HEX40 = re.compile(r"[0-9a-fA-F]{40}")  # always with fullmatch: no trailing newline passes
HEX64 = re.compile(r"[0-9a-f]{64}")
TIC_TEXT = re.compile(r"(?:TIC)?[ ]*([0-9]+)")


class HarnessRefused(Exception):  # noqa: N818 (a refusal, not a bug)
    """A check before a scorer call failed: nothing is scored."""


class WalkStop(Exception):  # noqa: N818 (a stop, not a bug)
    """Raised by the runner's ``read_class`` or ``cutoff_reached`` for a stop that must end the
    walk (a deadline, a cap, an integrity failure): ``walk`` re-raises it instead of logging it as
    a read failure that consumes the position."""


# --- the pool (the pool rule, sections 3 and 5) -------------------------------------------------


def canonical_tic(raw: str | int) -> int:
    """A TIC as an integer, after stripping a ``TIC`` prefix and leading zeros; anything else is
    refused (``ValueError``)."""
    if isinstance(raw, bool):
        raise ValueError(f"not a TIC: {raw!r}")
    if isinstance(raw, int | np.integer):
        tic = int(raw)
    else:
        m = TIC_TEXT.fullmatch(str(raw).strip())
        if not m:
            raise ValueError(f"not a TIC: {raw!r}")
        tic = int(m.group(1))
    if tic <= 0:
        raise ValueError(f"not a TIC: {raw!r}")
    return tic


def pool_seed(lock_commit: str) -> str:
    """The lowercase SHA-256 hex digest of the UTF-8 lowercase lock commit ID."""
    if not isinstance(lock_commit, str) or not HEX40.fullmatch(lock_commit):
        raise ValueError("the lock commit ID must be 40 hexadecimal digits")
    return hashlib.sha256(lock_commit.lower().encode("utf-8")).hexdigest()


def _check_seed(seed: str) -> None:
    if not isinstance(seed, str) or not HEX64.fullmatch(seed):
        raise ValueError("the seed must be 64 lowercase hexadecimal digits")


def order_key(seed: str, tic: int) -> tuple[str, int]:
    """The walk's sort key: SHA-256 of the UTF-8 bytes of ``<seed>/<TIC>`` (canonical decimal),
    then the numeric TIC."""
    tic = canonical_tic(tic)
    return hashlib.sha256(f"{seed}/{tic}".encode()).hexdigest(), tic


def walk_order(seed: str, tics: Iterable[int]) -> list[int]:
    """One global order of distinct TICs."""
    _check_seed(seed)
    ids = [canonical_tic(t) for t in tics]
    if len(set(ids)) != len(ids):
        raise ValueError("the frame holds a TIC twice")
    return sorted(ids, key=lambda t: order_key(seed, t))


def build_frame(
    lists: dict[int, Iterable[str | int]], priority: list[int], excluded: Iterable[int]
) -> dict:
    """The deduplicated frame: each TIC assigned to its earliest eligible sector in the locked
    ascending priority; excluded TICs dropped. ``lists`` maps each eligible sector to the TIC
    column of its frozen list."""
    order = [int(s) for s in priority]
    if order != sorted(set(order)):
        raise ValueError("the sector priority must be ascending numeric and distinct")
    if set(lists) != set(order):
        raise ValueError("the lists and the sector priority name different sectors")
    banned = {canonical_tic(t) for t in excluded}
    assigned: dict[int, int] = {}
    counts = {"rows": 0, "excluded": 0, "later_duplicates": 0}
    for sector in order:
        for raw in lists[sector]:
            tic = canonical_tic(raw)
            counts["rows"] += 1
            if tic in banned:
                counts["excluded"] += 1
            elif tic in assigned:
                counts["later_duplicates"] += 1
            else:
                assigned[tic] = sector
    return {"assigned": assigned, "counts": counts | {"eligible": len(assigned)}}


def curve_from_product(data: bytes, bitmask: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """v0.5.13's read of a SPOC product's bytes (quality bitmask, finite values, the sector's
    median normalization, positive errors), with an empty transit mask."""
    return sp.star_curve(data, int(bitmask), [])


def classify_curve(t: np.ndarray, f: np.ndarray, s: np.ndarray) -> dict:
    """v0.5.13's activity statistic A and the class; an unusable curve or an undefined or
    nonfinite A has no class (it consumes its position)."""
    act = sc.activity(np.asarray(t, float), np.asarray(f, float), np.asarray(s, float))
    a = act["A"]
    if a is None:
        return {"class": None, "A": None, "bins": act["bins"], "reason": "unusable curve"}
    if not math.isfinite(a):
        return {"class": None, "A": None, "bins": act["bins"], "reason": "nonfinite A"}
    cls = "quiet" if a < QUIET_BELOW else ("active" if a >= ACTIVE_FROM else "intermediate")
    return {"class": cls, "A": a, "bins": act["bins"], "reason": None}


def _check_path(path: int) -> int:
    if isinstance(path, bool) or path not in PATHS:
        raise ValueError(f"path must be one of {PATHS}")
    return path


def walk(
    order: list[int],
    read_class: Callable[[int], dict],
    path: int,
    cutoff_reached: Callable[[], bool],
    quota: int = G,
) -> dict:
    """Walk each TIC once in order. ``read_class(tic)`` reads the TIC's assigned product and
    returns ``classify_curve``'s record (a class of ``None`` with its reason for a missing,
    unreadable or unusable product); an exception it raises is logged and consumes the position,
    except ``WalkStop``, which ends the walk and propagates (as from ``cutoff_reached``).
    ``cutoff_reached()`` is asked before each position. Path 1 stops when both quotas are full,
    Path 2 when the quiet quota is full; both stop at frame exhaustion or the cutoff."""
    _check_path(path)
    admitted: dict[str, list[int]] = {c: [] for c in CLASSES}
    deciding = CLASSES if path == 1 else ("quiet",)
    log: list[dict] = []
    seen: set[int] = set()

    def done() -> bool:
        return all(len(admitted[c]) >= quota for c in deciding)

    stop = None
    for position, raw in enumerate(order, 1):
        if done():
            break
        if cutoff_reached():
            stop = "walk-completion cutoff"
            break
        tic = canonical_tic(raw)
        if tic in seen:
            raise ValueError(f"TIC {tic} appears twice in the order")
        seen.add(tic)
        try:
            got = read_class(tic)
        except WalkStop:
            raise
        except Exception as exc:  # any read failure is logged and consumes the position
            got = {"class": None, "A": None, "reason": f"read failed: {type(exc).__name__}"}
        cls = got.get("class")
        if cls not in (None, "intermediate", *CLASSES):
            raise ValueError(f"unknown class {cls!r} for TIC {tic}")
        entry = {"position": position, "tic": tic, "class": cls, "A": got.get("A"),
                 "reason": got.get("reason")}  # fmt: skip
        if cls in admitted and len(admitted[cls]) < quota:
            admitted[cls].append(tic)
            entry["admitted"] = cls
        log.append(entry)
    if stop is None:
        stop = "quotas full" if done() else "frame exhausted"
    short = {c: quota - len(admitted[c]) for c in CLASSES if len(admitted[c]) < quota}
    return {
        "path": path,
        "admitted": admitted,
        "log": log,
        "walked": [e["tic"] for e in log],
        "stop": stop,
        "shortfall": short,
        "deciding_short": sorted(c for c in deciding if c in short),
    }


# --- the panel (Manifest R's geometry, the R-a arms) --------------------------------------------


def slot_seed(seed: str, tic: int, slot: int) -> int:
    """A slot's PCG64 seed: the first 16 hex digits of SHA-256(``<seed>/<measurement>/<TIC>/
    <slot>``), as Manifest R's with this phase's seed and measurement ID."""
    _check_seed(seed)
    if isinstance(slot, bool) or not 0 <= int(slot) < M:
        raise ValueError(f"slot must be 0 to {M - 1}")
    text = f"{seed}/{MEASUREMENT_ID}/{canonical_tic(tic)}/{int(slot)}"
    return int(hashlib.sha256(text.encode("ascii")).hexdigest()[:16], 16)


def sigma_ref(ref: dict) -> float:
    """sigma_ref, the sizing reference (no F1 output), from ``s3_panel.reference_terms`` on the
    uninjected curve: sqrt(1/W_odd + 1/W_even + sigma_r^2 (1/N_eff,odd + 1/N_eff,even)), the
    reference standard deviation of the odd-even contrast, the term that multiplies 5 in Manifest
    R's red control (``s3_panel.slot_depths``; "the original 5 sigma_ref of manifest R's red
    control", ``docs/validation/v0.5.18/tools/nrr5.py``). The reading follows the v0.5.16 and
    v0.5.18 D1 records (sigma_ref = sigma_true / a, sigma_true the contrast's SD; b = target x
    sigma_ref; ``sim18.py``). NaN if any reference term is missing, nonfinite or nonpositive."""
    if sp.reference_problem(ref) is not None:
        return math.nan
    v = (1.0 / ref["w_odd"] + 1.0 / ref["w_even"]
         + ref["sigma_r2"] * (1.0 / ref["n_eff_odd"] + 1.0 / ref["n_eff_even"]))  # fmt: skip
    return math.sqrt(v) if math.isfinite(v) and v > 0 else math.nan


def slot_arms(sref: float, target: float, deeper: str) -> dict:
    """The null and R-a red arms' depths by parity, or the harness loss."""
    if not (math.isfinite(sref) and sref > 0):
        return {"evaluable": False, "loss": "missing sizing reference"}
    b = target * sref
    red = b + D * sref
    if not (math.isfinite(red) and 0.0 < b and red <= DEPTH_MAX):
        return {"evaluable": False, "loss": "invalid depth", "common_depth": b, "red_depth": red}
    other = "even" if deeper == "odd" else "odd"
    return {
        "evaluable": True,
        "common_depth": b,
        "arms": {"null": {"odd": b, "even": b}, "red": {deeper: red, other: b}},
    }


def size_star(t: np.ndarray, f: np.ndarray, s: np.ndarray, seed: str, tic: int) -> dict:
    """The 20 slots of one star: seed, band, deeper parity, geometry, reference terms, sigma_ref,
    the arms' depths and each arm's input SHA-256, or the slot's harness loss."""
    _check_seed(seed)
    tic = canonical_tic(tic)
    slots = []
    for slot in range(M):
        seed_i = slot_seed(seed, tic, slot)
        _band, smin, smax, target = sp.band_of(slot)
        row = {"slot": slot, "seed": seed_i, "band": [smin, smax], "target_snr": target,
               "deeper": sp.deeper_parity(slot)}  # fmt: skip
        geo = sp.draw_geometry(t, seed_i)
        row["geometry"] = geo
        if geo["exhausted"]:
            slots.append(row | {"evaluable": False, "loss": "exhausted geometry"})
            continue
        period, t0 = geo["period_days"], geo["t0_btjd"]
        ref = sp.reference_terms(t, f, s, period, t0)
        sref = sigma_ref(ref)
        row |= {"reference": ref, "sigma_ref": sref}
        row |= slot_arms(sref, target, row["deeper"])
        if row["evaluable"]:
            row["input_sha256"] = {
                arm: sp.input_sha256(t, sp.inject(t, f, period, t0, row["arms"][arm]), s)
                for arm in ARMS
            }
        slots.append(row)
    return {"tic": tic, "curve_input_sha256": sp.input_sha256(t, f, s), "slots": slots}


# --- the scoring --------------------------------------------------------------------------------


def score_star(
    t: np.ndarray, f: np.ndarray, s: np.ndarray, sector: int, star: dict, scorer: Callable
) -> list[dict]:
    """Every planned row of one star. ``scorer(t, flux, flux_err, period, t0, duration, mode=,
    sector=)`` returns F1's record (``pass``, ``fail`` or ``not_assessed``). A harness loss is not
    scored. Refuses (``HarnessRefused``) before any scorer call if the curve differs from the
    manifest's, and before a row's call if its injected input differs."""
    if sp.input_sha256(t, f, s) != star["curve_input_sha256"]:
        raise HarnessRefused(f"TIC {star['tic']}: the curve differs from the manifest's")
    rows = []
    for slot in star["slots"]:
        for arm in ARMS:
            row = {"slot": slot["slot"], "arm": arm}
            if not slot["evaluable"]:
                rows.append(row | {"state": "lost", "source": "harness", "reason": slot["loss"]})
                continue
            g = slot["geometry"]
            f_in = sp.inject(t, f, g["period_days"], g["t0_btjd"], slot["arms"][arm])
            if sp.input_sha256(t, f_in, s) != slot["input_sha256"][arm]:
                raise HarnessRefused(f"TIC {star['tic']} slot {slot['slot']} {arm}: input differs")
            rec = scorer(t, f_in, s, g["period_days"], g["t0_btjd"], BOX_DAYS, mode=MODE,
                         sector=int(sector))  # fmt: skip
            state = rec.get("state")
            oe = (rec.get("metrics") or {}).get("oe5")
            if state == "fail":
                rows.append(row | {"state": "rejected", "oe5": oe})
            elif state == "pass":
                rows.append(row | {"state": "accepted", "oe5": oe})
            elif state == "not_assessed":
                rows.append(row | {"state": "lost", "source": "F1", "reason": rec.get("reason")})
            else:
                raise ValueError(f"unknown scorer state {state!r}")
    return rows


# --- the gate count -----------------------------------------------------------------------------


def arm_counts(stars: list[dict], arm: str) -> dict:
    """Over the planned rows of one arm (stars x 20): rejected, accepted, lost by source. A
    missing planned row is lost (``missing``); a duplicate or unknown row is refused."""
    if arm not in ARMS:
        raise ValueError(f"arm must be one of {ARMS}")
    c = {"planned": len(stars) * M, "rejected": 0, "accepted": 0, "lost_harness": 0,
         "lost_f1": 0, "lost_missing": 0}  # fmt: skip
    for star in stars:
        got: dict[int, dict] = {}
        for r in star["rows"]:
            if r["arm"] not in ARMS:
                raise ValueError(f"TIC {star['tic']}: an unknown arm {r}")
            if r["arm"] != arm:
                continue
            if isinstance(r["slot"], bool) or not 0 <= r["slot"] < M or r["slot"] in got:
                raise ValueError(f"TIC {star['tic']}: a duplicate or unknown row {r}")
            got[r["slot"]] = r
        for slot in range(M):
            r = got.get(slot)
            if r is None:
                c["lost_missing"] += 1
            elif r["state"] == "rejected":
                c["rejected"] += 1
            elif r["state"] == "accepted":
                c["accepted"] += 1
            elif r["state"] == "lost" and r.get("source") == "harness":
                c["lost_harness"] += 1
            elif r["state"] == "lost" and r.get("source") == "F1":
                c["lost_f1"] += 1
            else:
                raise ValueError(f"TIC {star['tic']}: unknown row state {r}")
    c["assessed"] = c["rejected"] + c["accepted"]
    c["lost"] = c["lost_harness"] + c["lost_f1"] + c["lost_missing"]
    return c


def class_gates(null: dict, red: dict) -> dict:
    """The three gates of one class (the gates spec, section 5)."""
    if null["assessed"] == 0:
        g_null = "INCONCLUSIVE"
    else:
        g_null = "pass" if null["rejected"] <= C_N else "fail"
    g_red = "pass" if red["rejected"] >= C_R else "fail"
    g_cov = "pass" if null["lost"] <= C_L and red["lost"] <= C_L else "fail"
    return {"null": g_null, "red": g_red, "coverage": g_cov}


def decide(
    results: dict[str, list[dict]] | None,
    path: int,
    measurement: str,
    upstream_inconclusive: Iterable[str] = (),
) -> dict:
    """The check. ``results`` maps each class to its admitted stars (``{"tic", "rows"}``, in walk
    order) once the walk has finished; the runner passes every admitted TIC, with empty rows where
    it has none, so that an omitted result cannot erase planned rows. ``results`` is ``None`` when
    no finished walk exists (it has not run, or stopped before its end): then nothing is inferred
    from it. ``measurement`` is ``complete``, ``interrupted`` or ``not run`` (it never started);
    ``upstream_inconclusive`` names earlier causes (no eligible sector, an unresolved frame).

    The measurement's status is kept apart from the check (the charter, section 5). The check is
    ``INCONCLUSIVE`` for any upstream cause, a short deciding quota of a finished walk, zero
    assessed rows in a deciding arm of a started measurement or an interrupted measurement;
    otherwise ``fail`` on any deciding gate miss and ``pass`` when every deciding gate passes
    (Path 1: six gates; Path 2: the quiet class's three). A measurement ``not run`` has no gates
    (``None``) and its check is ``INCONCLUSIVE`` when an upstream cause or a finished walk's short
    deciding quota explains it, ``not run`` otherwise (no check performed, no cause established);
    the counts of a finished walk (stars and planned rows) are still reported. A started
    measurement needs a finished walk. Without one, ``walk`` is ``none`` and each class's stars
    and counts are ``None``. Gates of a started measurement are reported in every case; under
    Path 2 the active class's are descriptive."""
    _check_path(path)
    if measurement not in MEASUREMENT_STATES:
        raise ValueError(f"measurement must be one of {MEASUREMENT_STATES}")
    started = measurement != "not run"
    walked = results is not None
    if started and not walked:
        raise ValueError("a started measurement needs a finished walk's results")
    results = results if walked else {}
    if set(results) - set(CLASSES):
        raise ValueError(f"unknown class in {sorted(results)}")
    all_tics = [canonical_tic(st["tic"]) for c in CLASSES for st in results.get(c, [])]
    if len(set(all_tics)) != len(all_tics):
        raise ValueError("a TIC appears twice in the panel")
    deciding = CLASSES if path == 1 else ("quiet",)
    reasons = [str(r) for r in upstream_inconclusive]
    classes = {}
    for cls in CLASSES:
        stars = results.get(cls, [])
        if len(stars) > G:
            raise ValueError(f"{cls}: {len(stars)} stars, more than G = {G}")
        counts = {arm: arm_counts(stars, arm) for arm in ARMS} if walked else None
        gates = class_gates(counts["null"], counts["red"]) if started else None
        classes[cls] = {"stars": len(stars) if walked else None, "role": "deciding" if cls in
                        deciding else "descriptive", "counts": counts, "gates": gates}  # fmt: skip
        if cls in deciding:
            if walked and len(stars) < G:
                reasons.append(f"{cls}: short quota ({len(stars)} of {G} stars)")
            for arm in ARMS:
                if started and counts[arm]["assessed"] == 0:
                    reasons.append(f"{cls} {arm}: zero assessed rows")
    if measurement == "interrupted":
        reasons.append("interrupted measurement")
    failed = [
        f"{c} {g}" for c in deciding for g, v in (classes[c]["gates"] or {}).items() if v != "pass"
    ]
    if reasons:
        check = "INCONCLUSIVE"
    elif not started:
        check = "not run"
    elif failed:
        check = "fail"
    else:
        check = "pass"
    return {
        "path": path,
        "measurement": measurement,
        "walk": "finished" if walked else "none",
        "check": check,
        "inconclusive_reasons": reasons,
        "deciding_gates_not_passed": failed,
        "classes": classes,
        "thresholds": {"G": G, "m": M, "N": N, "c_N": C_N, "D": D, "c_R": C_R, "c_L": C_L},
        "labels": LABELS,
    }
