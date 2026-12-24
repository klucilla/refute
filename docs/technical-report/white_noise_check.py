"""White noise through our detrending: what does the odd-even test make of it?

    python docs/technical-report/white_noise_check.py [cases] [workers]

Exploratory and post hoc, on synthetic data only. Each case is one sector of 2-minute cadences of
pure white noise with 2.5-hour box transits of EQUAL depth, at a period between 1 and 6 days, as in
the test on real light curves (section 7 of the report). The transit windows are masked and the
trend is fitted and removed with the project's own code; then its odd-even test runs three times:
before; after, on every cadence, as in the test on real stars; and after, without the points that
the upper clip of the battery removes. It writes ``white-noise-check.json`` beside itself.
"""

from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from refute.packs.tess.detrend import detrend_parts
from refute.packs.tess.params import DetrendParams
from refute.packs.tess.screen_d5 import f1_box
from refute.packs.tess.types import LightCurveData

SEED, BOX, SIGMA, DEPTH = 20261223, 2.5 / 24, 1e-3, 2e-3
TIME = np.arange(0, 27, 2 / 1440)
TIME = TIME[(TIME < 13) | (TIME > 14.2)]  # the gap between the two orbits of a sector
POINTS = 75  # cadences in a full box


def scatter(series: np.ndarray, group: np.ndarray) -> tuple[float, int]:
    """Reduced chi-square of the group means about their weighted mean, and the groups used."""
    count = np.bincount(group)
    used = count >= POINTS // 2
    mean = np.bincount(group, series)[used] / count[used]
    centre = np.average(mean, weights=count[used])
    chi2 = np.sum(count[used] * (mean - centre) ** 2) / SIGMA**2
    return float(chi2 / (used.sum() - 1)), int(used.sum())


def case(index: int) -> dict:
    rng = np.random.default_rng([SEED, index])
    while True:
        period, first = float(np.exp(rng.uniform(0, np.log(6)))), float(rng.uniform())
        t0 = first * period
        epoch = np.round((TIME - t0) / period).astype(int)
        away = np.abs(TIME - t0 - epoch * period)
        epoch += 1  # the first window may lie before t0
        inside, masked = away <= BOX / 2, away <= BOX
        full = np.nonzero(np.bincount(epoch[inside]) >= POINTS // 2)[0]
        if min((full % 2 == 0).sum(), (full % 2 == 1).sum()) >= 2:
            break
    flux = 1 + SIGMA * rng.standard_normal(TIME.size) - DEPTH * inside
    one, error = np.ones(TIME.size, dtype=int), np.full(TIME.size, SIGMA)
    curve = LightCurveData(TIME, flux, error, one, one)
    _, trend, keep = detrend_parts(curve, DetrendParams(), masked)
    out = {}
    every = np.ones(TIME.size, dtype=bool)
    for name, series, err, ok in (
        ("before", flux, error, every),
        ("after", flux / trend, error / trend, every),
        ("after_clip", flux / trend, error / trend, keep),
    ):
        test = f1_box(TIME[ok], series[ok], err[ok], period, t0, BOX)
        out[name] = {"state": test["state"]}
        if name != "after_clip":  # there, only the outcome is asked for
            out[name] |= {
                "windows": scatter(series[inside], epoch[inside])[0],
                "baseline": scatter(series[~masked], (TIME[~masked] / BOX).astype(int))[0],
            }
    return out


def main() -> None:
    cases = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    with ProcessPoolExecutor(workers) as pool:
        rows = list(pool.map(case, range(cases), chunksize=25))
    result = {
        "what": "white noise, equal-depth transits, before and after the detrending; exploratory",
        "seed": SEED,
        "cases": cases,
    }
    for name in ("before", "after", "after_clip"):
        seen = [r[name] for r in rows]
        result[name] = {
            "rejected": sum(r["state"] == "fail" for r in seen),
            "not_assessed": sum(r["state"] == "not_assessed" for r in seen),
        }
        if name != "after_clip":
            result[name] |= {
                "windows_median": round(float(np.median([r["windows"] for r in seen])), 3),
                "windows_mean": round(float(np.mean([r["windows"] for r in seen])), 3),
                "baseline_median": round(float(np.median([r["baseline"] for r in seen])), 3),
            }
    text = json.dumps(result, indent=1) + "\n"
    Path(__file__).with_name("white-noise-check.json").write_text(text, "utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    main()
