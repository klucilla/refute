"""AC1 (#218, recorded at comment 7241590825): the noiseless expected depth of the secondary of
C03 and C04 under two readings of the MES reference set. Read only; it imports no ``src/`` and
no oracle, and reads no case record.

    c04_readings.py

The inputs:
- the geometry of ``tests/v0512_fixtures.py`` (times, P, t0, T, the box model);
- the recipes of C03 and C04, copied literally from ``docs/validation/v0.5.12/step2/cases_build.py``
  (lines 87 to 114), without their seeds, so that the flux is the noiseless model;
- the spec's section 5 (``docs/plans/v0.5.11-spec.md``):
  - line 182: "The out-of-transit baseline [choice]: the points with d(t, 0) > T (strict). Every
    box depth uses this one baseline.";
  - line 203: "delta(phi) = mean(baseline points with d(t, phi) > T) - mean(points with
    d(t, phi) <= T/2)";
  - line 206: the grid phi_j = j (T/4)/P, j = 0 .. ceil(4P/T) - 1;
  - line 209: a cell needs at least 3 in-event points and 10 reference points;
  - lines 211 to 215: the events (pri: the largest MES; sec: the largest MES at least 2T from pri;
    ties to the smallest j; distances circular, in days).

The two readings of the reference set at phase phi:
- **A:** the defined baseline (d(t, 0) > T) restricted to d(t, phi) > T: the primary's window is
  excluded;
- **B:** all points with d(t, phi) > T: the primary's window is included.

MES is evaluated as delta * sqrt(n) / sigma, with the recipe's sigma (1e-4 by default) and
sigma_r = 0 (white noise): the noiseless limit of sigma_tr. The weights are equal. For each
reading it prints the primary and the secondary cell (phase, delta, n_in, n_ref, MES) and, for
reference, the cell nearest the injected secondary phase.
Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tests"))
import v0512_fixtures as fx  # noqa: E402

RECIPES = {  # cases_build.py, lines 87 to 114, seeds removed (noiseless)
    "C03": {"model": "box", "depth": 0.01, "secondary": {"offset_days": 1.6, "depth": 0.004}},
    "C04": {"model": "box", "depth": 0.01, "secondary": {"offset_days": 1.85, "depth": 0.0005}},
}


def cell(t, f, p, t0, dur, phi, reading):
    d_phi = fx.phase_distance(t, p, t0, phi)
    event = d_phi <= dur / 2.0
    ref = d_phi > dur
    if reading == "A":
        ref = ref & (fx.phase_distance(t, p, t0, 0.0) > dur)
    n_in, n_ref = int(event.sum()), int(ref.sum())
    if n_in < 3 or n_ref < 10:
        return None
    delta = float(f[ref].mean() - f[event].mean())
    return {"phi": phi, "delta": delta, "n_in": n_in, "n_ref": n_ref}


def circ_days(a, b, p):
    x = abs((a - b) * p) % p
    return min(x, p - x)


def run(cid, recipe, reading):
    fixture = fx.build(recipe)
    t, f = fixture["t"], np.asarray(fixture["f"], float)
    p, t0, dur = fixture["period"], fixture["t0"], fixture["duration"]
    sigma = recipe.get("sigma", 1e-4)
    m = math.ceil(4.0 * p / dur)
    cells = []
    for j in range(m):
        c = cell(t, f, p, t0, dur, j * (dur / 4.0) / p, reading)
        if c is not None:
            c["j"] = j
            c["mes"] = c["delta"] * math.sqrt(c["n_in"]) / sigma
            cells.append(c)
    pri = max(cells, key=lambda c: (c["mes"], -c["j"]))
    far = [c for c in cells if circ_days(c["phi"], pri["phi"], p) >= 2.0 * dur]
    sec = max(far, key=lambda c: (c["mes"], -c["j"]))
    phi_inj = recipe["secondary"]["offset_days"] / p
    near = min(cells, key=lambda c: (circ_days(c["phi"], phi_inj, p), c["j"]))
    return {
        "case": cid,
        "reading": reading,
        "grid_cells": m,
        "grid_step_phase": (dur / 4.0) / p,
        "injected": {"secondary_phase": phi_inj, "secondary_depth": recipe["secondary"]["depth"]},
        "pri": pri,
        "sec": sec,
        "cell_nearest_injected_secondary": near,
    }


def main() -> int:
    out = [run(cid, r, rd) for cid, r in RECIPES.items() for rd in ("A", "B")]
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
