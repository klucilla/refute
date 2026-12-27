"""The battery against what the catalogue already says, on the 300 objects of the locked claim
v0.5.6 part B. Exploratory and post hoc: it changes no verdict and re-scores no recorded result.
The question, the groups and the sentences for each answer are in PLAN.md, written before any run.
``method_status: not_validated``. Limits label of the battery: 'WEAKENED; does not meet D1, D2,
D4, T2a'.

Usage: compare.py check|run <repository root>

``check`` reads the two input files, checks them and prints how many objects lack a number. It
computes no score and compares nothing. ``run`` does the same checks, then the comparison, once:
it writes ``result.json`` beside this file and refuses to write over it.
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

DRAW = "calibration/v0.5.6/part-b-draw.json"
RECORDS = "docs/validation/v0.5.6/part-b-records.json"
LABEL = "WEAKENED; does not meet D1, D2, D4, T2a"
CLASSES = ("planet", "fp")
LOGS = ("period_days", "depth_ppm", "duration_hours")  # used as base-10 logarithms
MAGNITUDE = "tmag"  # already a logarithm of brightness
GROUPS, OTHER = 5, 10
ALLOWED_PLANETS = (0, 1, 2, 5, 7)
FOLDS, FOLD_SEED, RESAMPLES = 10, 20261227, 2000
# published in the technical report, section 5: (refuted, own signal found, own signal decided)
PUBLISHED = {"fp": (17, 87, 30), "planet": (1, 100, 24)}
OUT = Path(__file__).resolve().with_name("result.json")
HEAD = f"Exploratory, post hoc (battery: {LABEL}): "
SENTENCES = {
    "A": HEAD + "among objects that these four catalogue numbers rank alike, the battery still "
    "refuted the signals labelled false positive more often than those of the confirmed planets. "
    "So this ranking alone does not explain the difference.",
    "B": HEAD + "among objects that these four catalogue numbers rank alike, this test does not "
    "show the difference. It may come from the four numbers, or the test may lack the power to "
    "see it.",
    "C": HEAD + "the refuted signals sit in groups with too few planets. This test cannot answer.",
    "D": HEAD + "the one refuted planet lacks a catalogue number. This test cannot answer.",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# --- statistics --------------------------------------------------------------------------------


def null_counts(tables: list[tuple[int, int, int, int]]) -> list[int]:
    """The number of ways to get each total of flagged false positives, with the margins of every
    group held fixed: the exact distribution when the flag and the class are independent inside
    each group. ``tables`` holds (fp flagged, fp, planets flagged, planets)."""
    ways = [1]
    for a, n1, c, n2 in tables:
        k = a + c
        row = [math.comb(n1, x) * math.comb(n2, k - x) for x in range(min(n1, k) + 1)]
        out = [0] * (len(ways) + len(row) - 1)
        for i, w in enumerate(ways):
            for j, r in enumerate(row):
                out[i + j] += w * r
        ways = out
    return ways


def stratified(tables: list[tuple[int, int, int, int]]) -> dict:
    """The one-sided exact test of no difference inside the groups (alternative: false positives
    are refuted more often), its smallest reachable p, and the exact 90 % interval (5 % on each
    side) of the common
    odds ratio."""
    ways = null_counts(tables)
    seen, total = sum(t[0] for t in tables), sum(ways)
    possible = [k for k, w in enumerate(ways) if w]
    logs = [math.log(w) if w else -math.inf for w in ways]

    def tail(log_odds: float, upper: bool) -> float:
        terms = [v + k * log_odds for k, v in enumerate(logs)]
        top = max(terms)
        weights = [math.exp(t - top) for t in terms]
        return sum(weights[seen:] if upper else weights[: seen + 1]) / sum(weights)

    def solve(upper: bool) -> float:
        lo, hi = -30.0, 30.0
        for _ in range(200):
            mid = (lo + hi) / 2
            if (tail(mid, upper) < 0.05) == upper:
                lo = mid
            else:
                hi = mid
        return math.exp((lo + hi) / 2)

    flagged = sum(a + c for a, _, c, _ in tables)
    exposed = sum(n1 for a, n1, c, _ in tables if a + c)
    around = sum(n1 + n2 for a, n1, c, n2 in tables if a + c)
    return {
        "one_sided_p": float(Fraction(sum(ways[seen:]), total)),
        "smallest_reachable_p": float(Fraction(ways[possible[-1]], total)),
        "odds_ratio_exact90": [
            0.0 if seen == possible[0] else solve(True),
            None if seen == possible[-1] else solve(False),
        ],
        "flagged": flagged,
        "fp_share_of_the_groups_with_a_flag": exposed / around if around else None,
    }


def answer(test: dict) -> str:
    """Which of the plan's sentences applies (D is decided before the test)."""
    if test["one_sided_p"] <= 0.05:
        return "A"
    return "C" if test["smallest_reachable_p"] > 0.05 else "B"


def design(x: np.ndarray) -> np.ndarray:
    """The numbers, their squares and their products, after centring and scaling."""
    z = (x - x.mean(0)) / x.std(0)
    pairs = [z[:, i] * z[:, j] for i in range(z.shape[1]) for j in range(i, z.shape[1])]
    return np.column_stack([np.ones(len(z)), z, *pairs])


def fit(d: np.ndarray, y: np.ndarray, ridge: float = 1.0) -> np.ndarray:
    """Logistic regression with a small penalty on everything but the constant, so that it always
    has one finite answer."""
    penalty = np.diag([0.0] + [ridge] * (d.shape[1] - 1))
    beta = np.zeros(d.shape[1])

    def loss(b: np.ndarray) -> float:
        return float(np.logaddexp(0, d @ b).sum() - y @ (d @ b) + 0.5 * b @ penalty @ b)

    for _ in range(200):
        p = 1 / (1 + np.exp(-np.clip(d @ beta, -500, 500)))
        step = np.linalg.solve(
            (d * (p * (1 - p))[:, None]).T @ d + penalty, d.T @ (y - p) - penalty @ beta
        )
        if np.abs(step).max() < 1e-9:
            return beta + step
        size, now = 1.0, loss(beta)
        while size > 1e-9 and loss(beta + size * step) > now + 1e-12 * abs(now):
            size /= 2  # a full step may overshoot when an object is far from the others
        beta = beta + size * step
    raise SystemExit("the fit did not converge")


def groups(scores: np.ndarray, count: int) -> np.ndarray:
    """Equal groups by score, cut without looking at the battery."""
    edges = np.quantile(scores, [i / count for i in range(1, count)])
    return np.searchsorted(edges, scores, side="right")


def tables(group: np.ndarray, flag: np.ndarray, is_fp: np.ndarray) -> list[tuple[int, ...]]:
    out = []
    for g in range(int(group.max()) + 1):
        here = group == g
        out.append(
            (
                int((flag & is_fp & here).sum()),
                int((is_fp & here).sum()),
                int((flag & ~is_fp & here).sum()),
                int((~is_fp & here).sum()),
            )
        )
    return out


def held_out(x: np.ndarray, is_fp: np.ndarray) -> np.ndarray:
    """The score of every object from a fit that did not see it (ten folds, balanced by class)."""
    rng, fold = np.random.default_rng(FOLD_SEED), np.empty(len(x), dtype=int)
    for mask in (is_fp, ~is_fp):
        index = rng.permutation(np.flatnonzero(mask))
        fold[index] = np.arange(index.size) % FOLDS
    d, out = design(x), np.empty(len(x))
    for f in range(FOLDS):
        out[fold == f] = d[fold == f] @ fit(d[fold != f], is_fp[fold != f].astype(float))
    return out


def fp_caught(scores: np.ndarray, is_fp: np.ndarray, planets_allowed: int) -> int:
    """False positives strictly above the cut that lets this many planets through."""
    cut = np.sort(scores[~is_fp])[::-1][planets_allowed]
    return int((scores[is_fp] > cut).sum())


def caught(scores: np.ndarray, is_fp: np.ndarray) -> dict:
    rng, fp, planet = np.random.default_rng(FOLD_SEED), scores[is_fp], scores[~is_fp]
    again = {k: [] for k in ALLOWED_PLANETS}
    labels = np.r_[np.ones(fp.size, bool), np.zeros(planet.size, bool)]
    for _ in range(RESAMPLES):
        s = np.r_[rng.choice(fp, fp.size), rng.choice(planet, planet.size)]
        for k in ALLOWED_PLANETS:
            again[k].append(fp_caught(s, labels, k))
    return {
        str(k): {
            "fp": fp_caught(scores, is_fp, k),
            **(
                {"resampled95": [float(q) for q in np.quantile(again[k], [0.025, 0.975])]}
                if k > 1
                else {}
            ),
        }
        for k in ALLOWED_PLANETS
    }


# --- inputs ------------------------------------------------------------------------------------


def number(text: object) -> float | None:
    try:
        value = float(text)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


def catalogue(target: dict) -> list[float] | None:
    logs = [number(target[k]) for k in LOGS]  # an absent field stops here, with its name
    mag = number(target[MAGNITUDE])
    if mag is None or any(v is None or v <= 0 for v in logs):
        return None
    return [math.log10(v) for v in logs] + [mag]


def outcome(record: dict) -> tuple[bool, bool, bool]:
    """(the claim's event, own signal found, own signal decided), as part_b_evaluate.py counts."""
    if record["status"] == "ERROR":
        return False, False, False
    if record["status"] != "OK":
        raise SystemExit(f"a record with status {record['status']}: not in the denominator")
    if not any((record["tests"].get(n, {}).get("coverage") or 0) > 0 for n in record["decisive"]):
        raise SystemExit("a record with zero coverage: not in the denominator")
    own = bool((record.get("identity") or {}).get("matched"))
    return own and record["outcome"] == "REFUTED", own, own and record["outcome"] != "INCONCLUSIVE"


def load(root: Path) -> dict:
    draw = json.loads((root / DRAW).read_text("utf-8"))
    listed = json.loads((root / RECORDS).read_text("utf-8"))["records"]
    records = {r["content"]["target_key"]: r["content"] for r in listed}
    x, is_fp, flags, counts = [], [], [], {}
    for kind in CLASSES:
        seen = []
        for target in draw["arms"][kind]["chosen"]:
            seen.append(outcome(records.pop(f"TIC-{target['tic_id']}")))
            x.append(catalogue(target))
            is_fp.append(kind == "fp")
            flags.append(seen[-1][0])
        counts[kind] = tuple(sum(s[i] for s in seen) for i in range(3))
        if len(seen) != 150:
            raise SystemExit(f"{len(seen)} objects in {kind}, not 150")
    if records:
        raise SystemExit("a record that the draw does not hold")
    if counts != PUBLISHED:
        raise SystemExit(f"the published counts are not reproduced: {counts}")
    return {"x": x, "is_fp": np.array(is_fp), "flag": np.array(flags), "counts": counts}


# --- steps -------------------------------------------------------------------------------------


def missing(data: dict) -> dict:
    """How many objects lack a catalogue number, and how many of them had a refuted signal."""
    lacks = np.array([v is None for v in data["x"]])
    return {
        kind: {
            "objects": int((lacks & here).sum()),
            "refuted": int((lacks & here & data["flag"]).sum()),
        }
        for kind, here in (("fp", data["is_fp"]), ("planet", ~data["is_fp"]))
    }


def check(root: Path) -> dict:
    return {"published_counts_reproduced": True, "without_a_catalogue_number": missing(load(root))}


def run(root: Path) -> dict:
    data = load(root)
    has = np.array([v is not None for v in data["x"]])
    x = np.array([v for v in data["x"] if v is not None])
    is_fp, flag = data["is_fp"][has], data["flag"][has]
    out: dict = {
        "mode": "exploratory, post hoc",
        "limits_label": LABEL,
        "method_status": "not_validated",
        "published_counts": data["counts"],
        "without_a_catalogue_number": missing(data),
    }
    d = design(x)
    score = d @ fit(d, is_fp.astype(float))
    by = groups(score, GROUPS)
    t = tables(by, flag, is_fp)
    main = stratified(t)
    letter = "D" if out["without_a_catalogue_number"]["planet"]["refuted"] else answer(main)
    out["question_1"] = {
        "answer": letter,
        "sentence": SENTENCES[letter],
        **(main if letter != "D" else {}),
        "groups_fp_flagged_fp_planet_flagged_planet": t,
        "medians_period_depth_duration_magnitude": [
            {
                name: [
                    float(v) for v in np.r_[10 ** np.median(x[m][:, :3], 0), np.median(x[m][:, 3])]
                ]
                if m.any()
                else None
                for name, m in (("fp", is_fp & (by == g)), ("planet", ~is_fp & (by == g)))
            }
            for g in range(GROUPS)
        ],
    }
    if letter != "D":
        beside = tables(groups(score, OTHER), flag, is_fp)
        out[f"question_1_beside_{OTHER}_groups"] = stratified(beside)
    out["question_2_fp_caught_by_planets_allowed"] = {
        "depth alone, deeper is worse": caught(x[:, 1], is_fp),
        "the four numbers, each object scored by a fit that did not see it": caught(
            held_out(x, is_fp), is_fp
        ),
        "battery, as published, on all 300": {
            "planets": PUBLISHED["planet"][0],
            "fp": PUBLISHED["fp"][0],
        },
    }
    return out


def main(argv: list[str]) -> int:
    if len(argv) != 3 or argv[1] not in ("check", "run"):
        print(__doc__)
        return 2
    root = Path(argv[2])
    if argv[1] == "check":
        print(json.dumps(check(root), indent=1))
        return 0
    if OUT.exists():
        raise SystemExit("result.json exists: the comparison runs once")
    here = Path(__file__).resolve()
    doc = run(root)
    doc["sha256"] = {
        "PLAN.md": sha256(here.with_name("PLAN.md")),
        "compare.py": sha256(here),
        DRAW: sha256(root / DRAW),
        RECORDS: sha256(root / RECORDS),
    }
    text = json.dumps(doc, indent=1, allow_nan=False) + "\n"
    with open(OUT, "x", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
