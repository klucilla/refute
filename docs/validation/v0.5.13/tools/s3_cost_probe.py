"""Step 3 (#224), unit ``s3-cost-probe``: the cost probe (the approved plan, section 8, items 4
and 5; AM4). EXPLORATORY TIMING on synthetic development curves only: it reads no DEV product,
calls F1 on no step 3 input, and writes no F1 decision into any record (only CPU times).

    s3_cost_probe.py <the probe manifest path>

It refuses unless the manifest (``manifests/s3-costprobe-manifest.json``) names this tool and its
seeds; the launcher binds the tool's committed SHA-256 (the unit's identity) and refuses to start
without a passing order-proof receipt for the manifest. Every timing is process CPU time
(``time.process_time``) in this single process (no worker pool), so the per-item figures are
those of one worker.

**What it times** (each over the manifest's seeds):
1. **S-gen:** one synthetic case on the frozen M1 geometry (``docs/validation/v0.5.12/step1/
   m1_common.py``: two sectors), white noise plus stationary AR(1) red noise (RMS 1e-3, tau 6 h,
   ``rho = exp(-dt/tau)`` between successive cadences, gaps included), and its input SHA-256.
2. **S-F1:** F1 (``refute.packs.tess.screen_d5.f1_box``) on that case.
3. **S-var:** the red contrast variance ``Var_red(odd_mean - even_mean)`` for the AR(1) kernel,
   by an O(N) recursion over the in-transit cadences (no dense matrix).
4. **R-detrend:** ``refute.packs.tess.detrend.detrend_parts`` with the default ``DetrendParams``,
   on a one-sector curve (the M1 geometry's first sector) with the transit windows masked; the
   flux divided by the trend at every cadence (AM2).
5. **R-F1:** F1 on that detrended one-sector curve.
6. **R-size:** one slot's sizing on the one-sector curve: up to 128 geometry draws (2.5-hour
   boxes, periods log-uniform over 1 to 6 days, epochs uniform over one period), each checked by
   the timestamp rule (at least two epochs per parity with at least 80 % of their nominal
   cadences), and the reference standard error of the common depth (inverse-variance weights, the
   red term from duration-width out-of-transit bin means, effective epoch counts).
7. **IO:** writing one batch record of 100 cases (JSON) and checking it back by SHA-256.

Writes ``$REFUTE_RUN_OUT/cost-probe.json``: per item, n, total CPU-s, mean ms; and the totals.
Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "docs" / "validation" / "v0.5.12" / "step1"))
import m1_common as mc  # noqa: E402

RED_RMS, TAU_D = 1e-3, 6.0 / 24.0
BOX_T = 2.5 / 24.0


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


def red_contrast_var(t, d, rms, tau) -> float:
    """sum_ij d_i d_j rms^2 exp(-|t_i - t_j|/tau), by a forward recursion (t sorted)."""
    acc, total, prev = 0.0, 0.0, None
    for ti, di in zip(t, d, strict=True):
        acc = di + (acc * math.exp(-(ti - prev) / tau) if prev is not None else 0.0)
        total += di * acc
        prev = ti
    return rms * rms * (2.0 * total - float(np.sum(d * d)))


def size_slot(t, f, s, rng, p_lo=1.0, p_hi=6.0, draws=128):
    """Representative work of one slot's sizing: the draws, the timestamp rule, and the
    reference standard error of the common depth (its exact formula is manifest R's)."""
    w = 1.0 / s**2
    nominal = BOX_T / (2.0 / 1440.0)
    for _ in range(draws):
        p = math.exp(rng.uniform(math.log(p_lo), math.log(p_hi)))
        t0 = t[0] + rng.uniform(0.0, p)
        k = np.floor((t - t0) / p + 0.5)
        intr = np.abs(t - (t0 + k * p)) <= BOX_T / 2.0
        eps, counts = np.unique(k[intr], return_counts=True)
        good = eps[counts >= 0.8 * nominal]
        if (np.mod(good, 2) == 1).sum() < 2 or (np.mod(good, 2) == 0).sum() < 2:
            continue
        base = ~intr
        idx = np.floor((t[base] - t[0]) / BOX_T).astype(np.int64)
        wb = np.bincount(idx, weights=w[base])
        fb = np.bincount(idx, weights=w[base] * f[base])
        ok = wb > 0
        mu = fb[ok] / wb[ok]
        mu_bar = float(np.sum(wb[ok] * mu) / np.sum(wb[ok]))
        red = max(0.0, float(np.var(mu - mu_bar)) - float(np.mean(1.0 / wb[ok])))
        we = np.bincount(np.unique(k[intr], return_inverse=True)[1].ravel(), weights=w[intr])
        n_eff = float(we.sum() ** 2 / np.sum(we**2))
        return math.sqrt(1.0 / float(np.sum(w[intr])) + red / n_eff)
    return None


def timed(fn, *args):
    c0 = time.process_time()
    out = fn(*args)
    return out, time.process_time() - c0


def main() -> int:
    from refute.packs.tess.detrend import detrend_parts  # noqa: PLC0415
    from refute.packs.tess.params import DetrendParams  # noqa: PLC0415
    from refute.packs.tess.screen_d5 import f1_box  # noqa: PLC0415
    from refute.packs.tess.types import LightCurveData  # noqa: PLC0415

    man_path = ROOT / sys.argv[1]
    man = json.loads(man_path.read_text(encoding="utf-8"))
    me = Path(__file__).resolve().relative_to(ROOT).as_posix()
    if man.get("tool") != me or man.get("schema") != "refute-v0513-s3-costprobe-1":
        print(json.dumps({"refused": "the manifest does not name this tool"}))
        return 2
    seeds = range(man["seeds"][0], man["seeds"][1] + 1)
    g = mc.geometry()
    t = g["t"]
    one = g["first"]
    t1 = t[one]
    k1 = np.floor((t1 - mc.T0) / mc.P + 0.5)
    mask1 = np.abs(t1 - (mc.T0 + k1 * mc.P)) <= mc.T
    params = DetrendParams()
    items = ("S-gen", "S-F1", "S-var", "R-detrend", "R-F1", "R-size")
    times: dict[str, list[float]] = {k: [] for k in items}
    cases = []
    for seed in seeds:
        rng = np.random.default_rng([seed, 224, 0])

        def gen(rng=rng, seed=seed):
            tt, f, s = mc.curve(g, "U", seed)
            f = f + ar1(tt, RED_RMS, TAU_D, rng)
            return tt, f, s, mc.input_sha256(tt, f, s)

        (tt, f, s, sha), dt = timed(gen)
        times["S-gen"].append(dt)
        _, dt = timed(f1_box, tt, f, s, mc.P, mc.T0, mc.T)
        times["S-F1"].append(dt)
        sel = g["intr"]
        w = 1.0 / s**2
        d = np.where(g["odd"][sel], w[sel] / w[sel & g["odd"]].sum(),
                     -w[sel] / w[sel & ~g["odd"]].sum())  # fmt: skip
        _, dt = timed(red_contrast_var, tt[sel], d, RED_RMS, TAU_D)
        times["S-var"].append(dt)
        lc = LightCurveData(t1, f[one], s[one], np.full(t1.size, 1), np.full(t1.size, 1))

        def det(lc=lc):
            _, trend, keep = detrend_parts(lc, params, mask1)
            return lc.flux / trend, lc.flux_err / trend, int((~keep).sum())

        (ff, ss, _), dt = timed(det)
        times["R-detrend"].append(dt)
        _, dt = timed(f1_box, t1, ff, ss, mc.P, mc.T0, mc.T)
        times["R-F1"].append(dt)
        _, dt = timed(size_slot, t1, f[one], s[one], np.random.default_rng([seed, 224, 1]))
        times["R-size"].append(dt)
        cases.append({"seed": seed, "input_sha256": sha})
    out = Path(os.environ["REFUTE_RUN_OUT"])

    def io():
        p = out / "batch-probe.json"
        data = (json.dumps(cases * 5, indent=1) + "\n").encode()
        p.write_bytes(data)
        return hashlib.sha256(p.read_bytes()).hexdigest() == hashlib.sha256(data).hexdigest()

    ok, dt_io = timed(io)
    summary = {k: {"n": len(v), "cpu_s": sum(v), "mean_ms": 1000 * sum(v) / len(v)}
               for k, v in times.items()}  # fmt: skip
    summary["IO-batch-100"] = {"n": 1, "cpu_s": dt_io, "mean_ms": 1000 * dt_io, "checked": ok}
    doc = {
        "schema": "refute-v0513-s3-costprobe-result-1",
        "labels": ["exploratory", "method_status: not_validated"],
        "manifest": sys.argv[1],
        "cadences": {"two_sector": int(t.size), "one_sector": int(t1.size)},
        "items": summary,
        "note": "process CPU time in one process; no F1 decision is recorded",
    }
    (out / "cost-probe.json").write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8",
                                         newline="\n")  # fmt: skip
    print(json.dumps({k: round(v["mean_ms"], 2) for k, v in summary.items()}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
