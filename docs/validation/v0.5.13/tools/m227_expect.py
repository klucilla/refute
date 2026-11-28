"""Step 2 (#227), unit ``m227-expect``: the branch-to-assertion manifest, from the recipes, the
fixtures and the spec only (the approved plan, ``step2/plan-proposed-r2.md``, AD2, with reading A
of AD1). It imports nothing from ``src/``, no oracle, and reads no case record: its inputs are
``step2/recipes.json`` (the recipe-only input), ``step2/schema.json`` (the field names, AE1) and
``tests/v0512_fixtures.py`` (the generator's geometry and model).

**No estimator runs on a seeded fixture.** Every recipe's ``seed`` is removed before the fixture
is built, so the flux is the noiseless model. The noise enters only through its law: white
Gaussian, with the recipe's sigma, equal on every cadence.

**The spec's quantities** (``docs/plans/v0.5.11-spec.md`` section 5; F1 by correction 2 r1,
``docs/plans/v0.5.12-spec-correction-2-r1.md`` section 4):
- **The geometry.**
  - d(t, φ) = |((t − t0 − φP + P/2) mod P) − P/2|.
  - The baseline is d(t, 0) > T.
  - The in-transit set is |t − (t0 + kP)| ≤ T/2, with k = ⌊(t − t0)/P + 0.5⌋.
  - The bins have width T from the first valid time; only bins with n ≥ 2 points are retained.
- **The MES cells (reading A).** The reference is the baseline ∩ d(t, φ) > T, and the event is
  d(t, φ) ≤ T/2. A cell needs at least 3 events and 10 references.
  - δ(φ) = x̄(reference) − x̄(event).
  - σ_tr = √(σ_w²/n + σ_r²/N), with σ_w² the baseline's weighted variance, and
    σ_r² = max(0, σ_bin² − mean(σ_w²/n_b)).
- **The F1 noise (correction 2).**
  - s² = Σ(f − m)²/((n_b − 1)σ²) over the baseline.
  - Q₀ = Σ W_k(μ_k − μ̄)², with C its prefix sum, and σ_r² = max(0, (Q₀ − s²(M − 1))/C).
  - σ_par² = s²/W_par + σ_r²/N_eff,par, and OE_box = |m_odd − m_even|/√(σ_odd² + σ_even²).

**The laws, exact for equal weights.** These are projections of independent Gaussians, so their
nonzero eigenvalues are equal:
- δ at a fixed cell, and δ_par, are Gaussian, with mean from the noiseless profile and SE from the
  counts.
- n_b·σ_w²/σ² ~ χ′²(n_b − 1, λ_w), with λ_w = Σ(f₀ − f̄₀)²/σ² over the baseline.
- Σn_k·σ_bin²/σ² ~ χ′²(M − 1, λ_b), with λ_b = Σn_k(μ₀,k − μ̄₀)²/σ².
- (n_b − 1)s² ~ χ′²(n_b − 1, λ_w).
- Q₀ ~ χ′²(M − 1, λ_b).

**The tolerance rule,** frozen in the plan, item 4, before any expectation:
- **The tail.** Every assertion has the two-sided five-Gaussian-SE tail, α = 2Φ(−5).
- **Its split.** The tail is split equally across the assertion's components, and across the
  admissible cells for a cell-bound value (Bonferroni).
- **The bounds.** They come from the exact quantiles above, propagated by monotonicity: MES rises
  with δ and falls with σ_w² and σ_r²; OE and σ_par likewise.
- **Exact quantities** (counts, FA1 and FA2, the star's radius) have no tolerance, except the
  interval between both roundings of a cadence lying exactly on a boundary.
- **The phase allowance.** It is verified against every competing cell under simultaneous bounds.
  If it cannot be verified, AF1 applies (the maintainer's decision of 2026-11-28, #218): the phase
  is realization-dependent, the accepted cells are computed (every eligible candidate whose upper
  bound reaches the lower bound of the best cell), and δ and MES stay asserted at the returned
  cell, failing outside the accepted cells. If AF1 does not fit (no admissible cell accepted, or an
  accepted secondary cell near the primary), or a bound cannot support the criterion, the unit
  stops (exit 3) and publishes nothing.

**Ties.** A cadence within 1e-9 d of a set boundary (T/2, T or 2T) may fall either way under
floating-point rounding:
- each such set is taken both ways;
- the extreme means over its tie points are computed exactly;
- the bin edges are taken both ways.

Every bound is the envelope.

**The legacy values.** The 6 legacy model values (C05's F4 V, b and dF; C06's F3 dF,
R_star_rsun and Rp_earth) keep their v0.5.12 tolerances, inherited and named as such
(``cases_build.py``, ``FITTED_MODEL`` and the ``tol("model", …)`` calls).

Writes ``$REFUTE_RUN_OUT/manifest.json`` and ``manifest-README.md``, and prints only the counts.
Labels: exploratory, method_status: not_validated.
"""

# ruff: noqa: N806 - T, dF, tT and tF are the spec's own notation

from __future__ import annotations

import hashlib
import json
import math
import os
import sys
from pathlib import Path

import numpy as np
from scipy.special import erfcinv
from scipy.stats import chi2, ncx2, norm

ROOT = Path(__file__).resolve().parents[4]
STEP2 = ROOT / "docs" / "validation" / "v0.5.13" / "step2"
sys.path.insert(0, str(ROOT / "tests"))
import v0512_fixtures as fx  # noqa: E402

ALPHA = 2.0 * norm.sf(5.0)
TIE = 1e-9
MIN_EVENT, MIN_REF = 3, 10
PROBE = "docs/validation/v0.5.13/step2/probe_m227.py"
STAR_LEGACY = {"F3": ("dF", "R_star_rsun", "Rp_earth"), "F4": ("V", "b", "dF")}
# The records whose state the v0.5.12 case design fixes as computed (or assessed, for F1):
# docs/validation/v0.5.12/step2/cases_build.py, its intended states (C01 pass, C02 fail, C06
# and C07 pass; C01's F1_trap; C05's F4; C06's F3; F2 and U1 of C01, C03, C04 and C08), not its
# oracle values. A field of any other record is not asserted, because its state depends on the
# nonlinear fit's convergence and refusal rules, which have no closed form.
FIXED = {
    ("C01", "F1"), ("C02", "F1"), ("C06", "F1"), ("C07", "F1"), ("C08", "F1"),
    ("C01", "F1_trap"), ("C05", "F4"), ("C06", "F3"),
    ("C01", "F2"), ("C01", "U1"), ("C03", "F2"), ("C03", "U1"),
    ("C04", "F2"), ("C04", "U1"), ("C08", "F2"), ("C08", "U1"),
}  # fmt: skip
NOT_FIXED = ("model-determined if the record is computed, but the case design does not fix this "
             "record's state, which depends on the nonlinear fit's convergence and refusal rules: "
             "not asserted")  # fmt: skip


class Stop(Exception):  # noqa: N818 - a stop condition of the maintainer's block AD
    pass


# ---------------------------------------------------------------- quantiles of the laws
def q_ncx2(p: float, df: int, lam: float) -> float:
    if df < 1:
        raise Stop("a quadratic form with no degree of freedom")
    return float(chi2.ppf(p, df) if lam <= 0 else ncx2.ppf(p, df, lam))


def split(v: np.ndarray, thr: float, op: str) -> tuple[np.ndarray, np.ndarray]:
    """(sure, tie) masks of v op thr; tie = within TIE of thr."""
    tie = np.abs(v - thr) <= TIE
    sure = (v < thr - TIE) if op == "le" else (v > thr + TIE)
    return sure, tie


def mean_range(sure_vals: np.ndarray, tie_vals: np.ndarray) -> tuple[float, float, int, int]:
    """Extreme means over sure ∪ any subset of the ties; and the count range."""
    n0 = sure_vals.size

    def extreme(sign):
        s, n = float(np.sum(sure_vals)), n0
        for v in sorted(tie_vals.tolist(), key=lambda x: -sign * x):
            if n == 0 or sign * v > sign * (s / n):
                s, n = s + v, n + 1
        return s / n if n else math.nan

    lo, hi = extreme(-1), extreme(+1)
    return lo, hi, n0, n0 + tie_vals.size


# ---------------------------------------------------------------- the noiseless fixture
def build(recipe: dict) -> dict:
    r = {k: v for k, v in recipe.items() if k != "seed"}
    b = fx.build(r)
    t = np.asarray(b["t"], float)
    f = np.asarray(b["f"], float)
    s = np.asarray(b["s"], float)
    if not (np.all(np.isfinite(f)) and np.all(s == s[0]) and s[0] > 0):
        raise Stop("a fixture outside the equal-weight model")
    return {"t": t, "f": f, "sigma": float(s[0]), "p": float(b["period"]),
            "t0": float(b["t0"]), "T": float(b["duration"]), "star": b["star"]}  # fmt: skip


def baseline_variants(g):
    """The baseline mask d(t,0) > T, both ways at ties."""
    d0 = fx.phase_distance(g["t"], g["p"], g["t0"], 0.0)
    sure, tie = split(d0, g["T"], "gt")
    return [sure, sure | tie] if tie.any() else [sure]


def bins_of(g, base: np.ndarray, shift: float):
    """Retained bins (n >= 2) of width T from the first valid time, over the baseline."""
    t = g["t"]
    m = np.floor((t - t[0]) / g["T"] + shift).astype(np.int64)
    out = []
    for k in np.unique(m[base]):
        sel = base & (m == k)
        if sel.sum() >= 2:
            out.append(sel)
    return out


def noise_laws(g):
    """For each tie and bin-edge variant: the parameters of the baseline's laws."""
    res = []
    for base in baseline_variants(g):
        f0 = g["f"][base]
        nb = int(base.sum())
        lam_w = float(np.sum((f0 - f0.mean()) ** 2) / g["sigma"] ** 2)
        for shift in (+TIE, -TIE):
            bins = bins_of(g, base, shift)
            nk = np.array([int(b.sum()) for b in bins], float)
            mu = np.array([g["f"][b].mean() for b in bins])
            mubar = float(np.sum(nk * mu) / np.sum(nk))
            lam_b = float(np.sum(nk * (mu - mubar) ** 2) / g["sigma"] ** 2)
            pre = np.concatenate([[0.0], np.cumsum(nk)[:-1]])
            c_sig2 = 2.0 * float(np.sum(nk * pre)) / float(np.sum(nk))  # C·σ²
            res.append({"base": base, "nb": nb, "lam_w": lam_w, "M": len(bins), "nk": nk,
                        "sum_nk": float(np.sum(nk)), "lam_b": lam_b, "c_sig2": c_sig2})  # fmt: skip
    if any(r["M"] < 3 for r in res):
        raise Stop("fewer than 3 retained bins")
    return res


# ---------------------------------------------------------------- the MES series (section 5)
def cells(g, base: np.ndarray):
    p, t0, T, t = g["p"], g["t0"], g["T"], g["t"]
    m = math.ceil(4.0 * p / T)
    out = []
    for j in range(m):
        phi = j * (T / 4.0) / p
        d = fx.phase_distance(t, p, t0, phi)
        ev_s, ev_t = split(d, T / 2.0, "le")
        rf_s, rf_t = split(d, T, "gt")
        ref_s, ref_t = base & rf_s, base & rf_t
        lo_r, hi_r, nr0, nr1 = mean_range(g["f"][ref_s], g["f"][ref_t])
        lo_e, hi_e, ne0, ne1 = mean_range(g["f"][ev_s], g["f"][ev_t])
        ev_all = ev_s | ev_t
        k = np.floor((t - t0 - phi * p) / p + 0.5)
        n_ep_lo = len(np.unique(k[ev_s]))
        n_ep_hi = len(np.unique(k[ev_all]))
        elig_lo = ne0 >= MIN_EVENT and nr0 >= MIN_REF
        elig_hi = ne1 >= MIN_EVENT and nr1 >= MIN_REF
        data = ne1 >= 1
        out.append({"j": j, "phi": phi, "d_lo": lo_r - hi_e, "d_hi": hi_r - lo_e,
                    "ne": (ne0, ne1), "nr": (nr0, nr1), "N": (n_ep_lo, n_ep_hi),
                    "elig": (elig_lo, elig_hi), "data": data})  # fmt: skip
    return out


def circ(a: float, b: float) -> float:
    x = abs(a - b) % 1.0
    return min(x, 1.0 - x)


def sigma_bounds(law, sigma, a_w, a_b):
    """(σ_w² lo, σ_w² hi, σ_r² hi) at tails a_w (two-sided) and a_b (upper)."""
    nb, s2 = law["nb"], sigma**2
    w_lo = s2 / nb * q_ncx2(a_w / 2, nb - 1, law["lam_w"])
    w_hi = s2 / nb * q_ncx2(1 - a_w / 2, nb - 1, law["lam_w"])
    bin_hi = s2 / law["sum_nk"] * q_ncx2(1 - a_b, law["M"] - 1, law["lam_b"])
    r_hi = max(0.0, bin_hi - w_lo * float(np.mean(1.0 / law["nk"])))
    return w_lo, w_hi, r_hi


def mes_bounds(c, sigma, wl, wh, rh, a_d):
    z = norm.isf(a_d / 2)
    ne_min, nr_min = c["ne"][0], c["nr"][0]
    se = sigma * math.sqrt(1.0 / max(ne_min, 1) + 1.0 / max(nr_min, 1))
    dl, dh = c["d_lo"] - z * se, c["d_hi"] + z * se
    n_lo, n_hi = c["ne"]
    N_lo = max(c["N"][0], 1)  # noqa: N806 - the spec's N
    den_lo = math.sqrt(wl / n_hi)
    den_hi = math.sqrt(wh / max(n_lo, 1) + rh / N_lo)
    m_lo = dl / den_hi if dl >= 0 else dl / den_lo
    m_hi = dh / den_lo if dh >= 0 else dh / den_hi
    return dl, dh, m_lo, m_hi


def mes_assertions(g, case_id, secondary, null=False):
    """Phase, δ and MES expectations of pri (and sec if injected), bound to the returned cell.
    A null fixture (no injected transit, C08) has no target: its selected extrema are
    realization-dependent (plan r2, item 2), and only its coverage is asserted."""
    T, p, sigma = g["T"], g["p"], g["sigma"]
    step = (T / 4.0) / p
    laws = noise_laws(g)
    per_variant = []
    for law in laws:
        cs = cells(g, law["base"])
        per_variant.append((law, cs))
    m = len(per_variant[0][1])
    elig = [
        all(pv[1][j]["elig"][0] and pv[1][j]["elig"][1] for pv in per_variant) for j in range(m)
    ]
    amb = [any(pv[1][j]["elig"][0] != pv[1][j]["elig"][1] for pv in per_variant) for j in range(m)]
    if any(amb):
        raise Stop(f"{case_id}: a cell's eligibility depends on a tie")
    data = [all(pv[1][j]["data"] for pv in per_variant) for j in range(m)]
    targets = [("pri", 0.0)] + ([("sec", secondary)] if secondary is not None else [])
    if null:
        cov = {"eligible_cells": int(sum(elig)), "cells_with_data": int(sum(data))}
        return [], cov, {"n_cells": m, "lambda_w": [lw["lam_w"] for lw in laws]}
    adm = {name: [j for j in range(m) if circ(j * step, ph) <= step * (1 + 1e-12) and elig[j]]
           for name, ph in targets}  # fmt: skip
    # The phase allowance, verified under simultaneous bounds (the tail split over the deltas of
    # every eligible cell and the two shared noise components). sigma_w^2 and sigma_r^2 are
    # SHARED by every cell, so a winner and a competitor are compared at the same noise point,
    # over the corners of the noise box (the ratio of two sigma_tr is quasi-linear in them).
    n_el = sum(elig)
    a3 = ALPHA / 3.0

    def wins(adm_cells, comp_cells) -> bool:
        for law, cs in per_variant:
            wl, wh, rh = sigma_bounds(law, sigma, a3, a3)
            corners = [(w, r) for w in (wl, wh) for r in (0.0, rh)]
            dbound = {j: mes_bounds(cs[j], sigma, wl, wh, rh, a3 / n_el)[:2] for j in range(m)
                      if elig[j]}  # fmt: skip

            def s_tr(j, w, r, cs=cs):
                return math.sqrt(w / max(cs[j]["ne"][0], 1) + r / max(cs[j]["N"][0], 1))

            def beats(j, k, dbound=dbound, corners=corners, s_tr=s_tr) -> bool:
                dlo_j, dhi_k = dbound[j][0], dbound[k][1]
                if dlo_j <= 0:
                    return False
                if dhi_k <= 0:
                    return True
                return all((dlo_j / s_tr(j, w, r)) > (dhi_k / s_tr(k, w, r)) for w, r in corners)

            if not any(all(beats(j, k) for k in comp_cells) for j in adm_cells):
                lost = {}
                for j in adm_cells:
                    bad = [k for k in comp_cells if not beats(j, k)]
                    lost[j] = [
                        {"cell": k, "phase": round(k * step, 6),
                         "delta_noiseless": round(cs[k]["d_lo"], 8),
                         "delta_bound": [round(x, 8) for x in dbound[k]]}
                        for k in bad[:3]
                    ]  # fmt: skip
                    head = {"admissible_cell": j, "phase": round(j * step, 6),
                            "delta_noiseless": round(cs[j]["d_lo"], 8),
                            "delta_bound": [round(x, 8) for x in dbound[j]]}  # fmt: skip
                    lost[j].insert(0, head)
                failed.append(lost)
                return False
        return True

    failed: list = []

    def accepted_set(adm_cells, candidates, allowed):
        """AF1 (the maintainer's decision, #218): when the allowance cannot be verified, the
        accepted cells are every eligible candidate whose upper bound reaches the lower bound of
        the best cell, under the same simultaneous bounds and shared noise corners as ``wins``.
        The best cell maximizes its lowest MES over the corners. The set is the union over the
        tie variants; the computation is returned with it."""
        acc, calc = set(), []
        for v, (law, cs) in enumerate(per_variant):
            wl, wh, rh = sigma_bounds(law, sigma, a3, a3)
            corners = [(w, r) for w in (wl, wh) for r in (0.0, rh)]
            dbound = {j: mes_bounds(cs[j], sigma, wl, wh, rh, a3 / n_el)[:2] for j in candidates}

            def s_tr(j, w, r, cs=cs):
                return math.sqrt(w / max(cs[j]["ne"][0], 1) + r / max(cs[j]["N"][0], 1))

            lo = {j: min(dbound[j][0] / s_tr(j, w, r) for w, r in corners) for j in candidates}
            best = max(candidates, key=lambda j: (lo[j], -j))
            rows = []
            for k in candidates:
                per_corner = []
                reach = False
                for w, r in corners:
                    b_lo = dbound[best][0] / s_tr(best, w, r)
                    dhi = dbound[k][1]
                    k_hi = dhi / s_tr(k, w, r)
                    per_corner.append({"best_lo": b_lo, "cell_hi": k_hi})
                    if dbound[best][0] <= 0 or (dhi > 0 and k_hi >= b_lo):
                        reach = True
                if k == best:
                    reach = True
                if reach:
                    acc.add(k)
                rows.append({"cell": k, "phase": k * step, "delta_bound": list(dbound[k]),
                             "corners": per_corner, "accepted": reach})  # fmt: skip
            calc.append({"variant": v, "best_cell": best, "noise_corners": corners,
                         "tail_delta_per_cell": a3 / n_el, "tail_noise": a3,
                         "cells": rows})  # fmt: skip
        acc_l = sorted(acc)
        if not set(acc_l) & set(adm_cells):
            raise Stop(f"{case_id}: no admissible cell is among the accepted cells (outside AF1)")
        if not set(acc_l) <= set(allowed):
            raise Stop(f"{case_id}: an accepted cell lies near the primary (outside AF1)")
        return acc_l, calc

    accepted: dict = {}
    pri_adm = adm["pri"]
    pri_comp = [j for j in range(m) if elig[j] and j not in pri_adm]
    if not wins(pri_adm, pri_comp):
        cand = [j for j in range(m) if elig[j]]
        accepted["pri"] = accepted_set(pri_adm, cand, cand) + (failed[-1],)
    if secondary is not None:
        sec_adm = adm["sec"]
        far = [j for j in range(m) if elig[j]
               and all(circ(j * step, i * step) * p >= 2 * T for i in pri_adm)]  # fmt: skip
        maybe = [j for j in range(m) if elig[j] and j not in far
                 and any(circ(j * step, i * step) * p >= 2 * T for i in pri_adm)]  # fmt: skip
        if not set(sec_adm) <= set(far):
            raise Stop(f"{case_id}: an admissible secondary cell is near the primary")
        if not wins(sec_adm, [j for j in far + maybe if j not in sec_adm]):
            cand = sorted(set(far + maybe) | set(sec_adm))
            accepted["sec"] = accepted_set(sec_adm, cand, far) + (failed[-1],)
    out = []
    for name, ph in targets:
        cellmap = {}
        cells_used = accepted[name][0] if name in accepted else adm[name]
        a_cell = ALPHA / len(cells_used)
        for j in cells_used:
            dlo, dhi, mlo, mhi = math.inf, -math.inf, math.inf, -math.inf
            for law, cs in per_variant:
                wl, wh, rh = sigma_bounds(law, sigma, a_cell / 3, a_cell / 3)
                dl, dh, ml, mh = mes_bounds(cs[j], sigma, wl, wh, rh, a_cell / 3)
                dlo, dhi, mlo, mhi = min(dlo, dl), max(dhi, dh), min(mlo, ml), max(mhi, mh)
            c0 = per_variant[0][1][j]
            cellmap[str(j)] = {
                "phase": j * step,
                "delta_noiseless": [float(c0["d_lo"]), float(c0["d_hi"])],
                "delta": [float(dlo), float(dhi)],
                "MES": [float(mlo), float(mhi)],
                "n_event": list(c0["ne"]),
                "n_reference": list(c0["nr"]),
                "epochs": list(c0["N"]),
            }
        ev = {"event": name, "injected_phase": ph, "grid_step": step, "n_cells": m,
              "admissible": list(adm[name]), "admissible_cells": cellmap}  # fmt: skip
        if name in accepted:
            acc_l, calc, lost = accepted[name]
            ev["af1"] = {"accepted_cells": acc_l, "allowance_check": lost, "computation": calc}
        out.append(ev)
    cov = {"eligible_cells": int(sum(elig)), "cells_with_data": int(sum(data))}
    return out, cov, {"n_cells": m, "lambda_w": [lw["lam_w"] for lw in laws]}


# ---------------------------------------------------------------- F1 (correction 2)
def f1_quantities(g):
    t, p, t0, T, sigma = g["t"], g["p"], g["t0"], g["T"], g["sigma"]
    k = np.floor((t - t0) / p + 0.5)
    dk = np.abs(t - (t0 + k * p))
    in_s, in_t = split(dk, T / 2.0, "le")
    if in_t.any():
        raise Stop("an in-transit cadence on the T/2 boundary")
    odd = np.mod(k, 2) == 1
    res = {"valid": int(t.size), "dropped": 0}
    par = {}
    for name, sel in (("odd", in_s & odd), ("even", in_s & ~odd)):
        ks, counts = np.unique(k[sel], return_counts=True)
        n = int(sel.sum())
        neff = float(n * n / np.sum(counts.astype(float) ** 2)) if n else math.nan
        m0 = float(g["f"][sel].mean()) if n else math.nan
        par[name] = {"sel": sel, "n": n, "N": int(ks.size), "Neff": neff,
                     "weight": n / sigma**2, "m0": m0}  # fmt: skip
    ks_all, cnt_all = np.unique(k[in_s], return_counts=True)
    res["coverage"] = int(np.sum(cnt_all >= 3))
    return res, par


def f1_assertions(g, case_id):
    sigma = g["sigma"]
    base_res, par = f1_quantities(g)
    laws = noise_laws(g)
    out = {}
    out["metrics.valid"] = ("exact", base_res["valid"])
    out["metrics.dropped"] = ("exact", 0)
    out["coverage"] = ("exact", base_res["coverage"])
    for name in ("odd", "even"):
        pz = par[name]
        out[f"metrics.n_{name}"] = ("exact", pz["n"])
        out[f"metrics.epochs_{name}"] = ("exact", pz["N"])
        out[f"metrics.epochs_eff_{name}"] = ("rel", pz["Neff"], 1e-12)
        out[f"metrics.weight_{name}"] = ("rel", pz["weight"], 1e-12)
    # delta_par = x̄(baseline) − x̄(in-transit of the parity): Gaussian
    z = norm.isf(ALPHA / 2)
    for name in ("odd", "even"):
        pz = par[name]
        lo, hi = math.inf, -math.inf
        for law in laws:
            fb = g["f"][law["base"]]
            mean = float(fb.mean()) - pz["m0"]
            se = sigma * math.sqrt(1.0 / law["nb"] + 1.0 / pz["n"])
            lo, hi = min(lo, mean - z * se), max(hi, mean + z * se)
        out[f"metrics.delta_{name}"] = ("interval", lo, hi)
    # s2, sigma_r, sigma_par and OE: chi-square laws and monotone propagation
    s2_lo = s2_hi = None
    acc = {"s2": [math.inf, -math.inf], "sr": [0.0, -math.inf]}
    sp = {n: [math.inf, -math.inf] for n in ("odd", "even")}
    oe = [math.inf, -math.inf]
    d_true = abs(par["odd"]["m0"] - par["even"]["m0"])
    se_num = sigma * math.sqrt(1.0 / par["odd"]["n"] + 1.0 / par["even"]["n"])
    for law in laws:
        dfs, lam = law["nb"] - 1, law["lam_w"]
        s2_lo = q_ncx2(ALPHA / 2, dfs, lam) / dfs
        s2_hi = q_ncx2(1 - ALPHA / 2, dfs, lam) / dfs
        acc["s2"] = [min(acc["s2"][0], s2_lo), max(acc["s2"][1], s2_hi)]
        a2 = ALPHA / 2
        sl2 = q_ncx2(a2 / 2, dfs, lam) / dfs
        q0_hi = q_ncx2(1 - a2, law["M"] - 1, law["lam_b"])
        c = law["c_sig2"] / sigma**2
        sr_hi = max(0.0, (q0_hi - sl2 * (law["M"] - 1)) / c)
        acc["sr"][1] = max(acc["sr"][1], sr_hi)
        a3 = ALPHA / 3
        sl3 = q_ncx2(a3 / 2, dfs, lam) / dfs
        sh3 = q_ncx2(1 - a3 / 2, dfs, lam) / dfs
        q3 = q_ncx2(1 - a3, law["M"] - 1, law["lam_b"])
        sr3 = max(0.0, (q3 - sl3 * (law["M"] - 1)) / c)
        for name in ("odd", "even"):
            pz = par[name]
            lo = math.sqrt(sl3 * sigma**2 / pz["n"])
            hi = math.sqrt(sh3 * sigma**2 / pz["n"] + sr3 / pz["Neff"])
            sp[name] = [min(sp[name][0], lo), max(sp[name][1], hi)]
        zn = norm.isf(a3 / 2)
        num_lo, num_hi = max(0.0, d_true - zn * se_num), d_true + zn * se_num
        den_lo = math.sqrt(sl3 * sigma**2 * (1 / par["odd"]["n"] + 1 / par["even"]["n"]))
        den_hi = math.sqrt(sh3 * sigma**2 * (1 / par["odd"]["n"] + 1 / par["even"]["n"])
                           + sr3 * (1 / par["odd"]["Neff"] + 1 / par["even"]["Neff"]))  # fmt: skip
        oe = [min(oe[0], num_lo / den_hi), max(oe[1], num_hi / den_lo)]
    out["metrics.s2"] = ("interval", acc["s2"][0], acc["s2"][1])
    out["metrics.sigma_r"] = ("interval", 0.0, math.sqrt(acc["sr"][1]))
    for name in ("odd", "even"):
        out[f"metrics.sigma_{name}"] = ("interval", sp[name][0], sp[name][1])
    ratio = d_true / se_num
    if ratio >= 5.0:
        out["metrics.oe_box"] = ("interval", oe[0], oe[1])
    else:
        out["metrics.oe_box"] = ("realization", f"sampled parity means differ by {ratio:.3g} SE "
                                 "(below 5): a noise draw")  # fmt: skip
    return out


# ---------------------------------------------------------------- trapezoid windows
def fit_window(g):
    t, p, t0, T = g["t"], g["p"], g["t0"], g["T"]
    k = np.floor((t - t0) / p + 0.5)
    sure, tie = split(np.abs(t - (t0 + k * p)), 2.0 * T, "le")
    odd = np.mod(k, 2) == 1
    total = (int(sure.sum()), int((sure | tie).sum()))
    by = {n: (int((sure & m).sum()), int(((sure | tie) & m).sum()))
          for n, m in (("odd", odd), ("even", ~odd))}  # fmt: skip
    return total, by


def f4_closed_form(depth, f0, q, q_in, p):
    dF = depth / f0
    tT, tF = q * p, q * p * (1 - 2 * q_in)
    ratio = math.sin(tF * math.pi / p) ** 2 / math.sin(tT * math.pi / p) ** 2
    bracket = (1 - math.sqrt(dF)) ** 2 - ratio * (1 + math.sqrt(dF)) ** 2
    b = math.sqrt(bracket / (1 - ratio))
    return {"V": math.sqrt(dF) + b, "b": b, "dF": dF}


# ---------------------------------------------------------------- the manifest
def main() -> int:
    recipes = json.loads((STEP2 / "recipes.json").read_text(encoding="utf-8"))
    schema = json.loads((STEP2 / "schema.json").read_text(encoding="utf-8"))
    keys = sorted({k for fx_ in schema["fixtures"] for k in fx_["fields"]})
    rec_keys = {}
    for k in keys:
        if k.startswith("records."):
            rec, _, rest = k[len("records.") :].partition(".")
            rec_keys.setdefault(rec, set()).add(rest)
    assertions, cases_out = [], []
    exclusions = 0
    classes = {"exact": 0, "model interval": 0, "realization-dependent": 0}
    try:
        for c in recipes["cases"]:
            cid, entry = c["id"], c["entry"]
            item = {"id": cid, "entry": entry, "branches": c["branches"],
                    "patches": c["patches"], "fields": {}}  # fmt: skip
            if not cid.startswith("C"):
                item["note"] = ("an N or R case: its records assert states and reasons only; "
                                "they stay asserted by tests/test_v0512_223_cases.py (legacy), "
                                "and no field of it has a model value")  # fmt: skip
                cases_out.append(item)
                continue
            g = build(c["recipe"])
            sec = c["recipe"].get("secondary")
            sec_phase = (sec["offset_days"] / g["p"]) % 1.0 if sec else None
            recs = {
                "compute_screen": ["F1", "F1_trap", "F2", "U1", "F3", "F4"],
                "f1_box": ["F1"],
                "report_only": ["F1_trap", "F2", "U1", "F3", "F4"],
            }[entry]
            f1 = f1_assertions(g, cid) if "F1" in recs else {}
            null = c["recipe"].get("model", "null") == "null"
            mes, mcov, _ = mes_assertions(g, cid, sec_phase, null) if "F2" in recs else ([], {}, {})
            if mcov and mcov["eligible_cells"] != mcov["cells_with_data"]:
                raise Stop(f"{cid}: the two readings of the F2 coverage differ")
            total, by = fit_window(g)
            star = g["star"]
            for rec in recs:
                fields = {}
                for key in sorted(k for k in rec_keys[rec] if k):
                    spec = classify(cid, rec, key, c["recipe"], g, f1, mes, mcov, total, by, star)
                    if spec.get("assert") and (cid, rec) not in FIXED:
                        spec = {"class": spec["class"], "assert": False, "reason": NOT_FIXED}
                    fields[key] = spec
                item["fields"][rec] = fields
            cases_out.append(item)
        for item in cases_out:
            for rec, fields in item.get("fields", {}).items():
                for key, spec in fields.items():
                    classes[spec["class"]] += 1
                    if spec.get("assert"):
                        tid = f"{item['id']}-{rec}-{key}"
                        spec["test_id"] = f"{PROBE}::test_m227[{tid}]"
                        rest = {k: v for k, v in spec.items() if k not in ("class", "assert")}
                        assertions.append(
                            {"id": tid, "case": item["id"], "record": rec, "key": key, **rest}
                        )
                    else:
                        exclusions += 1
    except Stop as stop:
        print(json.dumps({"stop": str(stop)}))
        return 3
    limits = []
    for cid, rec, ev, acc, step in AF1_CASES:
        if (cid, rec) not in FIXED:
            continue
        cells_txt = ", ".join(f"{j} (phase {j * step:.6f})" for j in acc)
        if (cid, ev) == ("C04", "sec"):
            text = ("C04's secondary phase is not asserted at one grid step, because the model "
                    f"cannot guarantee it at 5σ (cells within the frozen bounds: {cells_txt}); "
                    "this reduces #227's coverage of the secondary phase to C03.")  # fmt: skip
        else:
            word = {"pri": "primary", "sec": "secondary"}[ev]
            text = (
                f"{cid}'s {word} phase is not asserted at one grid step, because the model "
                f"cannot guarantee it at 5σ (cells within the frozen bounds: {cells_txt})."
            )
        limits.append({"case": cid, "record": rec, "event": ev, "accepted_cells": acc,
                       "text": text})  # fmt: skip
    doc = {
        "schema": "refute-v0513-m227-manifest-1",
        "labels": ["exploratory", "method_status: not_validated"],
        "plan": "docs/validation/v0.5.13/step2/plan-proposed-r2.md (AD2)",
        "reading": "A (AD1): MES reference = d(t,0) > T and d(t,phi) > T",
        "tail_per_assertion": ALPHA,
        "inputs": {
            name: hashlib.sha256((STEP2 / name).read_bytes()).hexdigest()
            for name in ("recipes.json", "schema.json")
        },  # fmt: skip
        "probe": PROBE,
        "af1_rule": "AF1 (#218, the maintainer's decision of 2026-11-28): where a phase allowance "
        "cannot be verified, the phase is realization-dependent; the accepted cells are every "
        "eligible candidate whose upper bound reaches the lower bound of the best cell (the "
        "cell with the highest lowest MES), under the frozen simultaneous bounds at the shared "
        "noise corners; delta and MES stay asserted at the returned cell, each with its own "
        "cell's 5-sigma interval split over the accepted cells, and fail outside them",
        "declared_limits": limits,
        "strict_expected_failures": [],
        "counts": {
            "cases": len(cases_out),
            "assertions": len(assertions),
            "fields_by_class": classes,
            "not_asserted": exclusions,
        },  # fmt: skip
        "cases": cases_out,
        "assertions": assertions,
    }
    out = Path(os.environ["REFUTE_RUN_OUT"])
    (out / "manifest.json").write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8",
                                       newline="\n")  # fmt: skip
    (out / "manifest-README.md").write_text(readme(doc), encoding="utf-8", newline="\n")
    print(json.dumps({"cases": len(cases_out), "assertions": len(assertions),
                      "fields_by_class": classes, "not_asserted": exclusions}))  # fmt: skip
    return 0


AF1_CASES: list = []
LEGACY_TEXT = ("asserted by tests/test_v0512_223_cases.py (the legacy state, reason and isolation "
               "checks, kept)")  # fmt: skip
CONSTANT_TEXT = "a constant of the spec (a label or a paper threshold), not a value of the model"


def classify(cid, rec, key, recipe, g, f1, mes, mcov, total, by, star):
    """One field's class, and its assertion if the model determines it."""
    if key in ("state", "reason"):
        return {"class": "exact", "assert": False, "reason": LEGACY_TEXT}
    if key in ("coverage_unit", "threshold") or key.startswith("paper_thresholds"):
        return {"class": "exact", "assert": False, "reason": CONSTANT_TEXT}
    if key == "metrics":
        return {"class": "exact", "assert": False, "reason": "the empty-metrics form of an "
                "unavailable record; not reached by this case"}  # fmt: skip
    if rec == "F1":
        spec = f1.get(key)
        if spec is None:
            raise Stop(f"{cid}: F1.{key} has no class")
        return as_spec(spec, "F1 by correction 2 r1, section 4")
    if rec in ("F2", "U1"):
        return mes_field(cid, rec, key, mes, mcov, g)
    if rec == "F1_trap":
        if key == "coverage":
            return {
                "class": "exact",
                "assert": True,
                "kind": "count",
                "range": list(total),
                "basis": "valid fit cadences |t - (t0+kP)| <= 2T (both roundings at ties)",
            }
        if key in ("metrics.fit_cadences_odd", "metrics.fit_cadences_even"):
            name = key.rsplit("_", 1)[1]
            return {
                "class": "exact",
                "assert": True,
                "kind": "count",
                "range": list(by[name]),
                "basis": f"fit cadences of the {name} parity (both roundings at ties)",
            }
        return {"class": "realization-dependent", "assert": False,
                "reason": "OE_trap and OE_trap_T compare fitted parity depths of equal injected "
                "depths: a noise draw of a nonlinear fit"}  # fmt: skip
    if rec in ("F3", "F4"):
        if key == "coverage":
            return {
                "class": "exact",
                "assert": True,
                "kind": "count",
                "range": list(total),
                "basis": "valid fit cadences (both roundings at ties)",
            }
        name = key.split(".", 1)[1]
        if rec == "F3" and name == "R_star_rsun" and star:
            radius = star["radius_rsun"]
            return {"class": "exact", "assert": True, "kind": "rel", "expected": radius,
                    "rtol": 0.0, "basis": "the star record's radius"}  # fmt: skip
        legacy = (rec == "F3" and cid == "C06") or (rec == "F4" and cid == "C05")
        if legacy and name in STAR_LEGACY[rec]:
            return legacy_value(cid, rec, name, recipe, g)
        return {"class": "realization-dependent", "assert": False,
                "reason": "a value of the nonlinear trapezoid fit with no exact sampling bound; "
                "only the 6 legacy model values keep their inherited tolerances"}  # fmt: skip
    raise Stop(f"{cid}: {rec}.{key} has no class")


def as_spec(spec, basis):
    kind = spec[0]
    if kind == "exact":
        return {"class": "exact", "assert": True, "kind": "count",
                "range": [spec[1], spec[1]], "basis": basis}  # fmt: skip
    if kind == "rel":
        return {"class": "exact", "assert": True, "kind": "rel", "expected": spec[1],
                "rtol": spec[2], "basis": basis}  # fmt: skip
    if kind == "interval":
        return {"class": "model interval", "assert": True, "kind": "interval",
                "interval": [spec[1], spec[2]], "basis": basis}  # fmt: skip
    return {"class": "realization-dependent", "assert": False, "reason": spec[1]}


def mes_field(cid, rec, key, mes, mcov, g):
    name = key.split(".", 1)[-1]
    if key == "coverage":
        return {"class": "exact", "assert": True, "kind": "count",
                "range": [mcov["eligible_cells"]] * 2,
                "basis": "valid phase cells (>= 3 events, >= 10 references); equal to the cells "
                "with data on this fixture, so both readings agree"}  # fmt: skip
    if name in ("FA1", "FA2"):
        fa = math.sqrt(2.0) * float(erfcinv(g["T"] / g["p"]))
        return {
            "class": "exact",
            "assert": True,
            "kind": "rel",
            "expected": fa,
            "rtol": 1e-12,
            "basis": "sqrt(2) erfcinv(T/(P N_TCE)), N_TCE = 1 (spec section 5)",
        }
    events = {e["event"]: e for e in mes}
    for ev in ("pri", "sec"):
        if name in (f"phase_{ev}", f"delta_{ev}", f"MES_{ev}") and ev in events:
            e = events[ev]
            af1 = e.get("af1")
            if name.startswith("phase"):
                if af1:
                    AF1_CASES.append((cid, rec, ev, af1["accepted_cells"], e["grid_step"]))
                    return {
                        "class": "realization-dependent",
                        "assert": False,
                        "reason": "AF1: the model cannot guarantee the returned cell within one "
                        "grid step at 5 sigma; the cells within the frozen bounds are "
                        f"{af1['accepted_cells']} (computed; see accepted_cells and the "
                        "computation in the event's record); delta and MES stay asserted, bound "
                        "to the returned cell, and fail outside these cells",
                        "accepted_cells": af1["accepted_cells"],
                        "admissible_cells": e["admissible"],
                        "injected": e["injected_phase"],
                        "grid_step": e["grid_step"],
                    }
                return {
                    "class": "model interval",
                    "assert": True,
                    "kind": "phase",
                    "injected": e["injected_phase"],
                    "grid_step": e["grid_step"],
                    "n_cells": e["n_cells"],
                    "cells": sorted(int(j) for j in e["admissible_cells"]),
                    "basis": "one circular grid step of the injected phase; the allowance "
                    "is verified against every competing cell under simultaneous bounds",
                }
            which = "delta" if name.startswith("delta") else "MES"
            spec = {"class": "model interval", "assert": True, "kind": "cell",
                    "phase_key": f"metrics.phase_{ev}", "grid_step": e["grid_step"],
                    "n_cells": e["n_cells"],
                    "by_cell": {j: v[which] for j, v in e["admissible_cells"].items()},
                    "basis": f"{which} at the returned cell: the noiseless profile under reading "
                    "A, with exact laws, split over the admissible cells"}  # fmt: skip
            if af1:
                spec["basis"] = (
                    f"{which} at the returned cell (AF1): the noiseless profile under "
                    "reading A, with exact laws, split over the accepted cells "
                    f"{af1['accepted_cells']}; a returned cell outside them fails"
                )
                spec["af1_accepted_cells"] = af1["accepted_cells"]
            return spec
    if name.rsplit("_", 1)[-1] in ("pri", "sec") and name.split("_")[0] in (
        "phase",
        "delta",
        "MES",
    ):
        return {
            "class": "realization-dependent",
            "assert": False,
            "reason": "the selected extremum where nothing is injected at this event (the null "
            "C08's extrema and C01's selected secondary, plan r2, item 2): a noise draw",
        }
    return {
        "class": "realization-dependent",
        "assert": False,
        "reason": "an extremum of the noise, or a quantity built on F_red: a noise draw",
    }


def legacy_value(cid, rec, name, recipe, g):
    tr = recipe["trapezoid"]
    if rec == "F4":
        val = f4_closed_form(tr["depth"], tr["f0"], tr["q"], tr["q_in"], g["p"])[name]
        tol = {"atol": 1e-6, "rtol": 1e-3}
    elif name == "dF":
        val, tol = tr["depth"] / tr["f0"], {"atol": 1e-6, "rtol": 1e-3}
    elif name == "R_star_rsun":
        val, tol = g["star"]["radius_rsun"], {"atol": 0.0, "rtol": 0.0}
    else:
        val = fx.rp_earth(g["star"]["radius_rsun"], tr["depth"] / tr["f0"])
        tol = {"atol": 1e-3, "rtol": 1e-3}
    return {"class": "model interval", "assert": True, "kind": "legacy", "expected": val, **tol,
            "basis": "a legacy model value of v0.5.12 with its inherited tolerance "
            "(cases_build.py, FITTED_MODEL)"}  # fmt: skip


def readme(doc) -> str:
    a = {x["id"]: x for x in doc["assertions"]}
    c04 = {k: a.get(f"C04-F2-metrics.{k}") for k in ("phase_sec", "delta_sec", "MES_sec")}
    c04_case = next((c for c in doc["cases"] if c["id"] == "C04"), None)
    c04_ps = c04_case["fields"]["F2"]["metrics.phase_sec"] if c04_case else None
    if c04_ps and c04_ps.get("assert"):
        c04_phase = f"asserted, cells {c04_ps['cells']}, injected {c04_ps['injected']}"
    elif c04_ps:
        c04_phase = (f"realization-dependent (AF1), accepted cells {c04_ps['accepted_cells']}, "
                     f"admissible cells {c04_ps['admissible_cells']}, injected "
                     f"{c04_ps['injected']}")  # fmt: skip
    else:
        c04_phase = "absent"
    lines = [
        "# #227: the branch-to-assertion manifest (step 2 of v0.5.13, Part A)",
        "",
        "Generated by `docs/validation/v0.5.13/tools/m227_expect.py` (unit `m227-expect`). Labels: "
        "`exploratory`, `method_status: not_validated`. Approved plan: "
        "`step2/plan-proposed-r2.md` (AD2), with reading A of the MES reference set (AD1).",
        "",
        "## Inputs, and what is not read",
        "- `step2/recipes.json` (the recipe-only input of unit `m227-recipes`), "
        "`step2/schema.json` (the field names of unit `m227-schema`, AE1), "
        "`tests/v0512_fixtures.py` (the geometry and the model), the spec "
        "(`docs/plans/v0.5.11-spec.md`, section 5 and 6; F1 by "
        "`docs/plans/v0.5.12-spec-correction-2-r1.md`, section 4).",
        "- Not read: `src/`, `tests/v0512_oracles.py`, `cases.json`. Every recipe's seed is "
        "removed before its fixture is built: no estimator runs on a seeded fixture.",
        "- The records whose state is fixed come from the case design of "
        "`docs/validation/v0.5.12/step2/cases_build.py` (its intended states, not its values).",
        "",
        "## The rule (frozen in the plan, item 4)",
        f"- Each assertion's tail is two-sided five-sigma, alpha = {ALPHA:.4g}, split equally "
        "over its components and over the admissible cells of a cell-bound value.",
        "- delta at a fixed cell and delta_par: Gaussian, mean from the noiseless profile, "
        "SE = sigma sqrt(1/n_event + 1/n_reference). n_b sigma_w^2/sigma^2 ~ "
        "chi'^2(n_b - 1, lambda_w); sum(n_k) sigma_bin^2/sigma^2 ~ chi'^2(M - 1, lambda_b); "
        "(n_b - 1) s^2 ~ chi'^2(n_b - 1, lambda_w); Q0 ~ chi'^2(M - 1, lambda_b): exact for "
        "equal weights (each is a projection of independent Gaussians with equal eigenvalues). "
        "lambda_w and lambda_b carry the injected signal inside the baseline (a secondary "
        "eclipse raises both).",
        "- MES = delta / sqrt(sigma_w^2/n + sigma_r^2/N), sigma_r^2 = max(0, sigma_bin^2 - "
        "mean(sigma_w^2/n_b)): bounded by monotonicity (it rises with delta and falls with "
        "sigma_w^2 and sigma_r^2; sigma_r^2 >= 0 for the upper bound). F1 by correction 2: "
        "sigma_par^2 = s^2 sigma^2/n_par + sigma_r^2/N_eff,par, sigma_r^2 = max(0, (Q0 - "
        "s^2 (M - 1))/C), OE_box = |m_odd - m_even| / sqrt(sigma_odd^2 + sigma_even^2).",
        "- Phases: one circular grid step of the injected phase; the allowance is verified "
        "under simultaneous bounds (every eligible cell) before the manifest is written: the "
        "lowest MES of the best admissible cell exceeds the highest MES of every competing "
        "cell. delta and MES are bound to the returned cell (its phase). Where the allowance "
        "cannot be verified, AF1 applies (below).",
        "- Exact: counts, FA1 = FA2 = sqrt(2) erfcinv(T/P), the star's radius; a cadence on a "
        "boundary (within 1e-9 d of T/2, T or 2T) is taken both ways and every value is the "
        "envelope; the bin edges likewise.",
        "- The 6 legacy model values keep their v0.5.12 tolerances (inherited, named as such).",
        "",
        "## Readings checked (none discriminating on these fixtures)",
        "- The MES reference set: reading A (AD1), frozen.",
        "- The F2 and U1 coverage: 'valid phase cells' (>= 3 events and >= 10 references) and "
        "'cells with data' give the same count on every case where it is asserted (the "
        "generator stops otherwise).",
        "- Strict or inclusive at T/2, T and 2T, and the bin edges at multiples of T: both "
        "roundings are covered by the envelope.",
        "- The bin edges start at the first valid time (spec section 5); the bin means are "
        "weighted by the bin's total weight, which equals the count for equal weights.",
        "",
        "## Counts",
        f"- Cases: {doc['counts']['cases']} (C01 to C08 carry the fields; the N and R cases "
        "keep their legacy state and reason checks).",
        f"- Fields by class: {json.dumps(doc['counts']['fields_by_class'])}.",
        f"- Assertions (one test ID each): {doc['counts']['assertions']}; fields not asserted, "
        f"each with its reason: {doc['counts']['not_asserted']}.",
        "- Strict expected failures: none.",
        "",
        "## C04's secondary (reading A)",
        f"- phase_sec: {c04_phase}.",
        f"- delta_sec by cell: {c04['delta_sec']['by_cell'] if c04['delta_sec'] else None}.",
        f"- MES_sec by cell: {c04['MES_sec']['by_cell'] if c04['MES_sec'] else None}.",
        "",
        "## AF1: phases the model cannot guarantee at one grid step",
        f"- The rule: {doc['af1_rule']}.",
        *[
            f"- {x['case']} {x['record']} ({x['event']}): accepted cells {x['accepted_cells']}."
            for x in doc["declared_limits"]
        ],
        "",
        "## The declared limits",
        *[f"- {x['text']}" for x in doc["declared_limits"] if x["record"] == "F2"],
        "",
        "## The declared limit of the plan (section 5)",
        "#227's model assertions were written after the agent had seen part of the v0.5.12 "
        "oracle values (V5, 2026-11-27) and the C03 value in the v0.5.12 gate review "
        "(section 3, row 4); the expected values come only from a recipe-only input, and the "
        "tolerance rule was frozen before they were generated, but the choice of fields and "
        "tolerances is not blind.",
        "",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    raise SystemExit(main())
