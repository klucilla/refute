"""How often question 1 would mislead or stay silent, on invented numbers only.

Three shapes of the two classes. ``published``: one cloud each, with the medians and the counts
beyond 20 days of the technical report. ``two kinds``: the same, but 18 % of the planets are giants
(deep, a few days), which a ranking with squares and products cannot follow exactly. ``far apart``:
one cloud each, farther apart than the report says.

Blind batteries react to the four numbers and never to the class. Seeing batteries refute a planet
less often than a false positive with the same numbers (odds 17 times lower, before a ceiling of
60 % for every signal; the report has 17 and 1). Every world is tuned to 18 refuted on average.

Printed: the share of all rounds with each answer, with 5 and with 10 groups; the share of rounds
with totals like the claim's (12 to 22 false positives, 0 to 3 planets); and the share of A among
those."""

import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import compare as c
import numpy as np

ROUNDS = 1500
SHAPES = ("published", "two kinds", "far apart")
BLIND = ("depth", "signal to noise", "faintness", "soft corner", "hard corner")
SEEING = ("any signal", "signal to noise", "depth")


def cloud(rng, n, period, spread_p, depth, spread_d, mag):
    p = rng.normal(period, spread_p, n)
    duration = 0.25 + 0.33 * p + rng.normal(0, 0.12, n)
    return np.column_stack([p, rng.normal(depth, spread_d, n), duration, rng.normal(mag, 1.1, n)])


def sample(rng, shape):
    if shape == "far apart":
        planets, fps = (
            cloud(rng, 150, 0.85, 0.4, 3.0, 0.4, 11.0),
            cloud(rng, 150, 0.3, 0.5, 3.5, 0.55, 11.4),
        )
    else:
        fps = cloud(rng, 150, 0.346, 0.57, 3.258, 0.60, 11.4)
        planets = cloud(rng, 150, 0.7235, 0.52, 3.149, 0.45, 11.0)
        if shape == "two kinds":
            giants = rng.binomial(150, 0.18)
            small = cloud(rng, 150 - giants, 0.80, 0.50, 3.05, 0.32, 11.0)
            planets = np.vstack([small, cloud(rng, giants, 0.55, 0.15, 3.9, 0.12, 11.0)])
    return np.vstack([planets, fps]), np.r_[np.zeros(150, bool), np.ones(150, bool)]


def chance(x, kind, bonus):
    """The probability that each signal is refuted, tuned to 18 in all."""
    deep, short = (x[:, 1] - 3.2) / 0.5, -(x[:, 0] - 0.55) / 0.55
    if kind == "hard corner":
        v = np.minimum(deep, short)
        return 0.6 * (v >= np.sort(v)[-30])
    noise = 0.2 * np.clip(x[:, 3] - 9, 0, None) + 0.1 * np.clip(x[:, 3] - 13, 0, None)
    v = (
        bonus
        + {
            "depth": 2.5 * deep,
            "signal to noise": (x[:, 1] - noise + 0.5 * x[:, 2] - 0.5 * x[:, 0]) / 0.15,
            "faintness": 2.5 * (x[:, 3] - 11.2) / 1.1,
            "soft corner": 5 * np.minimum(deep, short),
            "any signal": np.zeros(len(x)),
        }[kind]
    )
    lo, hi = -100.0, 100.0
    for _ in range(45):
        mid = (lo + hi) / 2
        low = (0.6 / (1 + np.exp(-np.clip(v + mid, -50, 50)))).sum() < 18
        lo, hi = (mid, hi) if low else (lo, mid)
    return 0.6 / (1 + np.exp(-np.clip(v + lo, -50, 50)))


def world(job):
    sees, kind, shape, seed = job
    rng, got = np.random.default_rng([c.FOLD_SEED, seed]), []
    for _ in range(ROUNDS):
        x, is_fp = sample(rng, shape)
        flag = rng.random(300) < chance(x, kind, np.log(17) * is_fp * sees)
        a, b = int((flag & is_fp).sum()), int((flag & ~is_fp).sum())
        d = c.design(x)
        score = d @ c.fit(d, is_fp.astype(float))
        letters = [
            c.answer(c.stratified(c.tables(c.groups(score, n), flag, is_fp)))
            for n in (c.GROUPS, c.OTHER)
        ]
        got.append((*letters, 12 <= a <= 22 and b <= 3))
    like = [g for g in got if g[2]]
    row = {"sees the class": sees, "reacts to": kind, "shape": shape}
    for i, n in enumerate((c.GROUPS, c.OTHER)):
        row |= {f"{k}, {n} groups": round(sum(g[i] == k for g in got) / ROUNDS, 3) for k in "ABC"}
        row[f"A among totals like ours, {n} groups"] = (
            round(sum(g[i] == "A" for g in like) / len(like), 3) if len(like) >= 50 else None
        )
    row["totals like ours"] = round(len(like) / ROUNDS, 3)
    return row


if __name__ == "__main__":
    cells = [
        (s, k, w) for s, kinds in ((False, BLIND), (True, SEEING)) for k in kinds for w in SHAPES
    ]
    with ProcessPoolExecutor(7) as pool:
        rows = list(pool.map(world, [(*cell, i) for i, cell in enumerate(cells)]))
    Path(__file__).with_name("worlds.json").write_text(json.dumps(rows, indent=1) + "\n", "utf-8")
    print("; ".join(list(rows[0])[3:]))
    for r in rows:
        name = (
            f"{'sees ' if r['sees the class'] else 'blind'} {r['reacts to']:16s} {r['shape']:10s}"
        )
        print(name, " ".join(f"{v!s:>6}" for v in list(r.values())[3:]))
