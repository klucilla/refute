"""Builds the technical report from the committed records: its measured numbers and its figures.

    python docs/technical-report/build.py [--check] [--repo <checkout>]

It reads only the files named in ``SOURCES`` and ``BESIDE`` and analyses no light curve. It also
checks the hashes of the plan and the program in ``catalogue-ranking``. It writes
beside itself ``README.md`` (from ``report.template.md``), ``figures/``, ``numbers.json`` and
``sources.json`` (the SHA-256 of each file read). A placeholder without a value stops it.
``--check`` writes nothing and exits 1 if the committed text, numbers or hashes are not what the
records give; the figures depend on the fonts of the machine, so they are not compared.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import re
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
SOURCES = {
    "v01": "calibration/results/20261007T221214Z-5701c54c/summary.json",
    "v02": "calibration/v0.2/results/20261009T155044Z-c9f341d2/summary.json",
    "synthetic": "calibration/v0.5/runs/c1-confirmation/report.json",
    "real": "calibration/v0.5/runs/c2/report.json",
    "controls": "calibration/v0.5/runs/c3/report.json",
    "locked": "calibration/v0.5.6/part-b-verdict.json",
    "draw": "calibration/v0.5.6/part-b-draw.json",
    "ledger": "calibration/v0.5.6/part-b-ledger.json",
    "strata": "docs/validation/v0.5.6/part-b-strata.json",
    "records": "docs/validation/v0.5.6/part-b-records.json",
    "stability": "docs/validation/v0.5.8/stability-report.json",
    "reruns": "docs/validation/v0.5.8/stability-records.json",
    "snr": "docs/validation/v0.5.8/snr-direction-recount.json",
    "panel": "docs/validation/v0.5.13/step3/s3-result-r.json",
    "diagnostic": "docs/validation/v0.5.13/step3/bm/bm-diagnostic-v2.json",
    "recount": "docs/validation/v0.5.18/nrr5/nrr5-recount.json",
}
BESIDE = {
    "signals": "signals.csv",
    "white": "white-noise-check.json",
    "ranking": "catalogue-ranking/result.json",
    "worlds": "catalogue-ranking/worlds.json",
}
# the tests of the v0.5 battery that can decide (refute.packs.tess.calib05.values.V05_DECISIVE)
DECISIVE = (
    "snr odd_even secondary_eclipse plausibility aperture_depth nearby_contamination period_alias "
    "systematics eb_catalog edge_events sinusoid duty_cycle"
).split()
KEPT = ("SURVIVED", "WEAKENED")
FALSE_SIGNALS = ("NR", "V1", "V2", "SE", "ER")
INK, SOFT, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
OUTCOMES = {
    "SURVIVED": "#1757ac",
    "WEAKENED": "#6aabf1",
    "INCONCLUSIVE": "#dedede",
    "REFUTED": "#f47230",
}
BLUE, ORANGE = "#257de0", "#f47230"
PLAIN = {"facecolor": "#ffffff", "edgecolor": "none", "pad": 1.5}
Z95 = 1.959963984540054
FAMILIES = [
    ("Transits, synthetic stars", None),
    ("P", "planet"),
    ("PG", "grazing planet"),
    ("PV", "planet, variable star"),
    ("PA", "planet, pixel artifact"),
    ("Transits injected in real stars", None),
    ("REAL", "planet-like dip"),
    ("False signals, synthetic stars", None),
    ("EB1", "eclipsing binary"),
    ("EB2", "eclipsing binary, for P/2"),
    ("PX", "neighbour's eclipse"),
    ("NR", "correlated noise"),
    ("V1", "sinusoidal variability"),
    ("V2", "multi-periodic variability"),
    ("SE", "single-event systematic"),
    ("ER", "ramps at orbit edges"),
]


def load(repo: Path) -> tuple[dict, dict]:
    data, hashes = {}, {}
    files = [(key, name, repo / name) for key, name in SOURCES.items()]
    files += [(key, f"docs/technical-report/{name}", HERE / name) for key, name in BESIDE.items()]
    for key, name, path in files:
        raw = path.read_bytes().replace(b"\r\n", b"\n")
        data[key] = (
            list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))
            if name.endswith(".csv")
            else json.loads(raw)
        )
        hashes[name] = hashlib.sha256(raw).hexdigest()
    for name, seen in data["ranking"]["sha256"].items():
        now = (
            hashes.get(name)
            or hashlib.sha256(
                (HERE / "catalogue-ranking" / name).read_bytes().replace(b"\r\n", b"\n")
            ).hexdigest()
        )
        if now != seen:
            raise SystemExit(f"the comparison of section 5 read another {name}")
    return data, hashes


def attacked(data: dict, *families: str) -> list[dict]:
    """The lines of ``signals.csv`` for the signals that both batteries attacked."""
    rows = [r for r in data["signals"] if r["attacked"] == "yes" and r["family"] in families]
    for name in families:
        seen = data["synthetic"]["families"][name]
        for side in ("v04", "v05"):
            mine = Counter(r[f"verdict_{side}"] for r in rows if r["family"] == name)
            if mine != Counter(seen[side]["counts"]):
                raise SystemExit(f"signals.csv does not give the recorded counts of {name}, {side}")
    return rows


def at_half(row: dict) -> bool:
    """An eclipsing binary found at half its true period, so that both eclipses fall on phase 0.

    The second family (EB2) records as injected period that half, the one the design aims at."""
    ratio = float(row["found_period_days"]) / float(row["injected_period_days"])
    return abs(ratio - {"EB1": 0.5, "EB2": 1.0}[row["family"]]) < 0.01


def attacked_snr(row: dict) -> float:
    """The injected signal-to-noise ratio at the period attacked. For a binary of the first family
    the record gives the primary eclipse alone; at half the period there are twice as many events,
    of mean depth (1 + ratio) / 2."""
    snr = float(row["injected_snr"])
    if row["family"] == "EB1" and at_half(row):
        snr *= (1 + float(row["secondary_ratio"])) / math.sqrt(2)
    return snr


def found_snr(row: dict) -> float:
    return float(row["found_snr"])


def plain_threshold(data: dict, words: tuple[str, ...], snr=found_snr) -> dict:
    """The v0.4 battery with a higher threshold on ``snr`` that keeps as many planets as v0.5."""
    planets, binaries = attacked(data, "P"), attacked(data, "EB1", "EB2")
    target = sum(r["verdict_v05"] in words for r in planets)

    def compare(p_snr, p_old, p_new, b_snr, b_old, b_new):
        cut = np.sort(p_snr[p_old])[::-1][p_new.sum() - 1]
        return cut, int((b_old & (b_snr >= cut)).sum()), int(b_new.sum())

    def columns(rows):
        old, new = (np.array([r[f"verdict_{s}"] in words for r in rows]) for s in ("v04", "v05"))
        return np.array([snr(r) for r in rows]), old, new

    p, b = columns(planets), columns(binaries)
    cut, old, new = compare(*p, *b)
    rng, spread = np.random.default_rng(1), []
    for _ in range(4000):
        i = rng.integers(0, len(planets), len(planets))
        j = rng.integers(0, len(binaries), len(binaries))
        _, a, c = compare(*(x[i] for x in p), *(x[j] for x in b))
        spread.append(c - a)
    low, high = np.percentile(spread, [2.5, 97.5])
    return {"planets": target, "cut": cut, "old": old, "new": new, "low": low, "high": high}


def wilson(k: int, n: int) -> tuple[float, float]:
    p, z2 = k / n, Z95**2
    middle, half = p + z2 / (2 * n), Z95 * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n))
    return (middle - half) / (1 + z2 / n), (middle + half) / (1 + z2 / n)


def tail(sigma: float) -> float:
    """The two-sided Gaussian probability beyond ``sigma``."""
    return math.erfc(sigma / math.sqrt(2))


def percent(x: float, digits: int = 1) -> str:
    return f"{100 * x:.{digits}f} %"


def span(pair) -> str:
    return f"{100 * pair[0]:.1f} to {100 * pair[1]:.1f} %"


def fraction_of_its_period(identity: dict) -> bool:
    """The found period is a/b of the catalogued one (b up to 4), and its times include it."""
    found, known = identity["found_period_days"], identity["toi_period_days"]
    ratios = [a / b for b in range(2, 5) for a in range(1, b)]
    turn = 24 * found
    late = (identity["epoch_offset_hours"] + turn / 2) % turn - turn / 2
    near = any(abs(found / known / r - 1) < 1e-3 for r in ratios)
    return near and abs(late) <= identity["toi_duration_hours"] / 2


def pairs(data: dict) -> dict[str, tuple[int, dict, dict]]:
    """For each family: the signals attacked, and the outcomes of the first and second battery."""
    out = {
        name: (row["eligible"], row["v04"]["counts"], row["v05"]["counts"])
        for name, row in data["synthetic"]["families"].items()
    }
    seen = data["real"]["injections"]["original_gate_negative"]["among_recovered"]
    out["REAL"] = (seen["denominator"], seen["v04_stage_verdicts"], seen["v05_stage_verdicts"])
    return out


def catalogue_ranking(data: dict) -> dict[str, str]:
    """The comparison added to section 5: its fixed sentence, its two tables and its error rates."""
    result = data["ranking"]
    one, ten = result["question_1"], result["question_1_beside_10_groups"]
    groups, middles = (
        one["groups_fp_flagged_fp_planet_flagged_planet"],
        one["medians_period_depth_duration_magnitude"],
    )
    n = {
        "rank_sentence": one["sentence"],
        "rank_p": f"{one['one_sided_p']:.5f}",
        "rank_p_ten": f"{ten['one_sided_p']:.5f}",
        "rank_least": f"{one['smallest_reachable_p']:.6f}",
        "rank_odds": "{:.1f} to {:.0f}".format(*one["odds_ratio_exact90"]),
        "rank_fp_share": percent(one["fp_share_of_the_groups_with_a_flag"], 0),
        "rank_lacking": str(
            sum(v["objects"] for v in result["without_a_catalogue_number"].values())
        ),
        "fp_not_found": str(150 - result["published_counts"]["fp"][1]),
        "planet_not_found": str(150 - result["published_counts"]["planet"][1]),
        "rank_fourth": str(groups[3][0]),
        "rank_fourth_fp_depth": f"{middles[3]['fp'][1]:.0f}",
        "rank_fourth_planet_depth": f"{middles[3]['planet'][1]:.0f}",
    }
    lines = []
    for i, (group, middle) in enumerate(zip(groups, middles, strict=True), 1):
        for name, key, hit, count in (
            ("false positives", "fp", *group[:2]),
            ("planets", "planet", *group[2:]),
        ):
            period, depth, duration, magnitude = middle[key]
            lines.append(
                f"| {i} | {name} | {count} | {hit} | {period:.1f} | {depth:.0f} | {duration:.1f} "
                f"| {magnitude:.1f} |"
            )
    n["rank_groups"] = "\n".join(lines)
    caught = result["question_2_fp_caught_by_planets_allowed"]
    rows = {
        "depth": ("depth alone (deeper is worse)", "depth alone, deeper is worse"),
        "four": (
            "the four numbers together",
            "the four numbers, each object scored by a fit that did not see it",
        ),
    }
    for key, (_, name) in rows.items():
        n[f"rank_{key}_0"] = str(caught[name]["0"]["fp"])
    n["rank_caught"] = "\n".join(
        f"| {label} | "
        + " | ".join(
            f"{cell['fp']}"
            + (" ({:.0f} to {:.0f})".format(*cell["resampled95"]) if "resampled95" in cell else "")
            for cell in caught[name].values()
        )
        + " |"
        for label, name in rows.values()
    )
    # how often a battery that never looks at the class gets the same answer, on invented numbers
    blind = [w for w in data["worlds"] if not w["sees the class"]]
    fits = [w for w in blind if w["shape"] != "far apart"]
    corner = [w for w in fits if "corner" in w["reacts to"] and w["shape"] == "two kinds"]
    rest = [w["A, 5 groups"] for w in blind if w not in corner]
    worst = [w["A, 5 groups"] for w in corner]
    like = [w["A among totals like ours, 5 groups"] for w in fits]

    def whole(x: float) -> int:
        return math.floor(100 * x + 0.5)

    n["rank_wrong_rest"] = f"at most {whole(max(rest))} %"
    n["rank_wrong_worst"] = f"{whole(min(worst))} to {whole(max(worst))} %"
    n["rank_wrong_like"] = f"{whole(min(like))} to {whole(max(like))} %"
    return n


def numbers(data: dict) -> dict[str, str]:
    n: dict[str, str] = {}
    # the two self-claims
    for key in ("v01", "v02"):
        for row in data[key]["self_claim"]["criteria"]:
            name = row["criterion"].split()[0]
            n[f"{key}_{name}"] = f"{row['value']} of {row['of']}"
            n[f"{key}_{name}_need"] = (
                row["requirement"].replace(">=", "at least").replace("<=", "at most")
            )
    refuted = [
        t for t in data["v02"]["targets"] if t["kind"] == "planet" and t["verdict"] == "REFUTED"
    ]
    n["v02_by_holdout"] = str(sum(t["tests"]["holdout_by_year"] == "FAIL" for t in refuted))
    n["v02_by_catalog"] = str(sum(t["tests"]["eb_catalog"] == "FAIL" for t in refuted))
    # the two batteries on the same curves
    both = pairs(data)
    for name in ("P", "EB1", "EB2", "REAL"):
        count, old, new = both[name]
        for side, c in (("old", old), ("new", new)):
            kept = c["SURVIVED"] + c["WEAKENED"]
            n[f"{name}_{side}_kept"] = percent(kept / count)
            n[f"{name}_{side}_kept_ci"] = span(wilson(kept, count))
            n[f"{name}_{side}_survived"] = str(c["SURVIVED"])
            n[f"{name}_{side}_survived_share"] = percent(c["SURVIVED"] / count)
            n[f"{name}_{side}_undecided"] = percent(c["INCONCLUSIVE"] / count)
            n[f"{name}_{side}_refuted"] = str(c["REFUTED"])
            n[f"{name}_{side}_refuted_share"] = percent(c["REFUTED"] / count)
            n[f"{name}_{side}_refuted_upper"] = percent(wilson(c["REFUTED"], count)[1])
            n[f"{name}_{side}_kept_count"] = str(kept)
        n[f"{name}_count"] = str(count)
    quiet = FALSE_SIGNALS
    double = [both["EB1"], both["EB2"]]
    n["EB_count"] = str(sum(b[0] for b in double))
    for side, at in (("old", 1), ("new", 2)):
        full = sum(b[at]["SURVIVED"] for b in double)
        kept = full + sum(b[at]["WEAKENED"] for b in double)
        n[f"EB_{side}_survived"], n[f"EB_{side}_kept"] = str(full), str(kept)
        n[f"EB_{side}_survived_share"] = percent(full / int(n["EB_count"]), 0)
        n[f"EB_{side}_kept_share"] = percent(kept / int(n["EB_count"]), 0)
    moved = data["synthetic"]["families"]["EB1"]["transitions"]["REFUTED"]
    n["EB1_refuted_to_weakened"] = str(moved["WEAKENED"])
    halves = [r for r in attacked(data, "EB1", "EB2") if r["verdict_v05"] == "SURVIVED"]
    halves = [r for r in halves if at_half(r)]
    n["half_survivors"] = str(len(halves))
    for name in ("EB1", "EB2"):
        n[f"half_survivors_{name}"] = str(sum(r["family"] == name for r in halves))
    ratios = [float(r["secondary_ratio"]) for r in halves]
    gaps = [100 * (1 - q) / ((1 + q) / 2) for q in ratios]  # as a share of the folded depth
    n["half_difference_low"], n["half_difference_high"] = f"{min(gaps):.0f}", f"{max(gaps):.0f}"
    n["half_difference"] = f"{np.median(gaps):.0f}"
    tried = data["real"]["injections"]["original_gate_negative"]["attempted"]
    n["REAL_attempted"] = str(tried)
    n["REAL_new_kept_of_all"] = percent(int(n["REAL_new_kept_count"]) / tried, 0)
    n["false_count"] = str(sum(both[f][0] for f in quiet))
    n["false_old_survived"] = str(sum(both[f][1]["SURVIVED"] for f in quiet))
    n["false_new_survived"] = str(sum(both[f][2]["SURVIVED"] for f in quiet))
    n["white_eligible"] = str(both["NW"][0])
    n["px_new_refuted"], n["px_count"] = str(both["PX"][2]["REFUTED"]), str(both["PX"][0])
    rules = data["synthetic"]["decision_rules"]
    n["strong_count"] = str(rules["D4"]["subset"])
    n["strong_undecided"] = percent(rules["D4"]["v05_inconclusive_fraction"])
    n["EB1_upper"] = percent(rules["D1"]["EB1"]["v05_survived_upper_wilson"])
    n["EB2_upper"] = percent(rules["D1"]["EB2"]["v05_survived_upper_wilson"])
    n["P_need"] = percent(rules["D2"]["v04_kept"] - 0.10)
    n["D1_quiet_upper"] = percent(max(rules["D1"][f]["v05_survived_upper_wilson"] for f in quiet))
    n["D3_most"] = percent(max(r["v05_refuted_fraction"] for r in rules["D3"].values()))
    n["D3_upper"] = percent(max(r["v05_refuted_upper_wilson"] for r in rules["D3"].values()))
    n["PX_refuted_share"] = percent(rules["D5"]["v05_refuted_fraction"])
    for key in ("T3a", "T3b"):
        seen = data["controls"]["targets"][key]["counts"]["without_catalog"]["v05"]
        for word in ("SURVIVED", "WEAKENED", "REFUTED"):
            n[f"{key}_{word.lower()}"] = str(seen[word])
        n[f"{key}_undecided"] = str(seen["INCONCLUSIVE"])
        n[f"{key}_kept"] = str(seen["SURVIVED"] + seen["WEAKENED"])
    half = [r["verdict_v05"] in KEPT for r in attacked(data, "EB2") if at_half(r)]
    n["EB2_half"], n["EB2_half_kept"] = str(len(half)), str(sum(half))
    n["REAL_need"] = percent(data["real"]["targets"]["T2a"]["v04_survival"] - 0.10)
    for word in ("inverted", "rotated"):
        row = data["real"]["targets"][f"T2b-{word}"]
        n[f"{word}_count"] = str(row["denominator"])
        n[f"{word}_old"] = str(row["v04_surviving_detections"])
        n[f"{word}_new"] = str(row["v05_surviving_detections"])
    # which test left each planet undecided, and a plain higher threshold instead of the rule
    planets = attacked(data, "P")
    weak = [r for r in planets if float(r["injected_snr"]) < 15]
    n["weak_count"] = str(len(weak))
    n["weak_undecided"] = str(sum(r["verdict_v05"] == "INCONCLUSIVE" for r in weak))
    open_by = [
        {t for t in r["undecided_v05"].split("+") if t in DECISIVE}
        for r in planets
        if r["verdict_v05"] == "INCONCLUSIVE"
    ]
    n["undecided_planets"] = str(len(open_by))
    for word in ("aperture_depth", "sinusoid", "odd_even", "systematics"):
        n[f"undecided_{word}"] = str(sum(word in tests for tests in open_by))
        n[f"undecided_only_{word}"] = str(sum(tests == {word} for tests in open_by))
    slow = [r for r in planets if float(r["found_period_days"]) >= 10]
    n["slow_planets"] = str(len(slow))
    n["slow_undecided"] = str(sum(r["verdict_v05"] == "INCONCLUSIVE" for r in slow))

    def only_the_gap(row: dict) -> bool:
        """Undecided for one reason: the wave test, at a period where it is not defined."""
        tests = {t for t in row["undecided_v05"].split("+") if t in DECISIVE}
        undecided = row["verdict_v05"] == "INCONCLUSIVE" and tests == {"sinusoid"}
        return undecided and float(row["found_period_days"]) >= 10

    gap = [r for r in planets if only_the_gap(r)]
    kept = sum(r["verdict_v05"] in KEPT for r in planets) + len(gap)
    n["gap_planets"], n["gap_kept"] = str(len(gap)), str(kept)
    n["gap_kept_share"] = percent(kept / len(planets), 0)
    strong = [r for r in planets if float(r["injected_snr"]) >= 15]
    left = [r for r in strong if r["verdict_v05"] == "INCONCLUSIVE" and not only_the_gap(r)]
    n["gap_strong"] = percent(len(left) / len(strong))
    for name, words, snr in (
        ("cut", KEPT, found_snr),
        ("cut_full", KEPT[:1], found_snr),
        ("ideal", KEPT, attacked_snr),
        ("ideal_full", KEPT[:1], attacked_snr),
    ):
        row = plain_threshold(data, words, snr)
        # the threshold as recorded, not rounded: a reader must get the same counts from it
        n[f"{name}_planets"], n[f"{name}_at"] = str(row["planets"]), f"{row['cut']:g}"
        n[f"{name}_old"], n[f"{name}_new"] = str(row["old"]), str(row["new"])
        n[f"{name}_ci"] = f"{row['low']:+.0f} to {row['high']:+.0f}".replace("-", "\u2212")
    # the ratio of the search over the injected one, on stars with and without correlated noise
    for word, mark in (("red", "yes"), ("plain", "no")):
        seen = [r for r in attacked(data, "P", "EB1") if r["correlated"] == mark]
        n[f"snr_{word}"] = f"{np.median([found_snr(r) / attacked_snr(r) for r in seen]):.1f}"
    # a pass can count only from this ratio on: (3 + 1.645) k / f
    for name, k, f in (("odd_even", 2.0, 1.0), ("aperture", math.sqrt(2), 0.5)):
        n[f"floor_{name}"] = f"{(3 + 1.6449) * k / f:.1f}"
    blocked = [r for r in planets if r["verdict_v05"] == "INCONCLUSIVE"]
    blocked = [r for r in blocked if "aperture_depth" in r["undecided_v05"].split("+")]
    floor = float(n["floor_aperture"])
    n["aperture_above"] = str(sum(found_snr(r) > floor for r in blocked))
    n["aperture_above_injected"] = str(sum(attacked_snr(r) > floor for r in blocked))
    false = attacked(data, *quiet)
    noise = [found_snr(r) for r in false if r["verdict_v04"] in KEPT]
    cut = plain_threshold(data, KEPT)["cut"]
    n["cut_noise_old"] = str(sum(v >= cut for v in noise))
    n["cut_noise_new"] = str(sum(r["verdict_v05"] in KEPT for r in false))
    through = [r for r in attacked(data, "EB1", "EB2") if r["verdict_v04"] in KEPT]
    n["noise_clean_binaries"] = str(sum(found_snr(r) > max(noise) for r in through))
    clean = [r for r in planets if float(r["found_snr"]) > max(noise)]
    clean = sum(r["verdict_v04"] in KEPT for r in clean)
    n["noise_kept_old"], n["noise_top"] = str(len(noise)), f"{max(noise):.1f}"
    n["noise_clean_planets"] = str(clean)
    n["noise_clean_share"] = percent(clean / len(planets), 0)
    # the locked run
    locked = data["locked"]
    n["fisher"] = f"{locked['tests']['primary_fisher_one_sided_p']:.1e}".replace("e-0", "e-")
    for key in ("planet", "fp"):
        row = locked["strata"][key]
        n[f"{key}_drawn"], n[f"{key}_events"] = str(row["drawn"]), str(row["events"])
        n[f"{key}_rate"], n[f"{key}_ci"] = percent(row["event_rate"]), span(row["event_wilson95"])
        n[f"{key}_errors"] = str(row["statuses"]["ERROR"])
        for word, value in row["outcomes"].items():
            n[f"{key}_{word.lower()}"] = str(value)
        other = row["outcomes_by_identity"].get("REFUTED/not matched", 0)
        n[f"{key}_refuted_other"] = str(other)
        own = {k.split("/")[0]: v for k, v in row["outcomes_by_identity"].items() if "/m" in k}
        n[f"{key}_own"] = str(sum(own.values()))
        n[f"{key}_own_decided"] = str(sum(own.values()) - own["INCONCLUSIVE"])
        n[f"{key}_own_kept"] = str(own["SURVIVED"] + own["WEAKENED"])
        n[f"{key}_undecided_share"] = percent(row["outcomes"]["INCONCLUSIVE"] / row["drawn"], 0)
        strata = data["strata"]["strata"][key]
        n[f"{key}_depth"] = f"{strata['depth_ppm']['median']:.0f}"
        n[f"{key}_period"] = f"{strata['period_days']['median']:.2f}"
    n["planet_plain"] = percent(locked["strata"]["planet"]["refuted"] / 150)
    n["planet_plain_ci"] = span(locked["strata"]["planet"]["refuted_wilson95"])
    first = locked["strata"]["fp"]["event_first_decisive_fatal_fail"]
    for word in ("aperture_depth", "odd_even", "period_alias"):
        n[f"first_{word}"] = str(first[word])
    runs = [r["content"] for r in data["records"]["records"]]
    runs = [r for r in runs if r["status"] == "OK"]
    planets = [r for r in runs if r["arm"] == "planet" and r["outcome"] == "REFUTED"]
    fractions = [r for r in planets if fraction_of_its_period(r["identity"])]
    n["planet_fraction"] = str(len(fractions))
    n["planet_fraction_odd_even"] = str(
        sum(r["tests"]["odd_even"]["status"] == "FAIL" for r in fractions)
    )
    beyond = [r["identity"]["toi_period_days"] > 20 for r in fractions]
    n["planet_fraction_long"] = str(sum(beyond))
    for key in ("planet", "fp"):
        known = [r["identity"]["toi_period_days"] for r in runs if r["arm"] == key]
        n[f"{key}_unreachable"] = str(sum(p > 20 for p in known))
    long = Counter(
        r["outcome"] for r in runs if r["candidate"] and r["candidate"]["period_days"] >= 10
    )
    n["long_found"] = str(long.total())
    n["long_undecided"], n["long_refuted"] = str(long["INCONCLUSIVE"]), str(long["REFUTED"])
    n["long_kept"] = str(long["SURVIVED"] + long["WEAKENED"])
    drawn, ledger = data["draw"], data["ledger"]
    n["t_lock"] = drawn["round"]["github_time_utc"]
    n["t_beacon"] = drawn["round"]["round_time_utc"].replace("+00:00", "Z")
    n["t_draw"], n["round"] = drawn["written_utc"], str(drawn["round"]["round"])
    n["t_run"], n["t_end"] = ledger["batches"][0]["started_utc"], ledger["terminal"]["utc"]
    n["cpu"] = f"{ledger['terminal']['cpu_hours_charged']:.2f}"
    # stability
    doors, flips = data["stability"]["doors_total"], data["stability"]["flips_total"]
    n["stable_all"] = str(flips["outputs_changed"]["n"])
    n["same_pairs"] = str(data["stability"]["flips_same"]["pairs"])
    again = [r["content"] for r in data["reruns"]["records"] if r["content"]["status"] == "OK"]
    n["stable_finished"] = str(len(again))
    left = [r["ephemeris"] for r in again if r["identity"]["matched"] is False]
    n["stable_left"] = str(len(left))
    off = [(abs(e["final_epoch_offset_hours"]), e["toi_duration_hours"]) for e in left]
    far = [(hours, hours / long) for hours, long in off if hours > long]
    n["left_far"] = str(len(far))
    for key, values in zip(("hours", "durations"), zip(*far, strict=True), strict=True):
        n[f"left_far_{key}"] = f"{min(values):.1f} to {max(values):.1f}"
    n["left_near_hours"] = f"{max(hours for hours, long in off if hours <= long):.1f}"
    row = doors["door_1"]["rate"]
    n["stable_changed"], n["stable_decided"] = str(row["k"]), str(row["n"])
    n["stable_rate"], n["stable_ci"] = percent(row["rate"], 0), span(row["wilson95"])

    def finished(moves: dict) -> tuple[dict, int]:
        """Changes of a decided outcome, and all decided outcomes, in runs that finished."""
        seen = {k: v for k, v in moves.items() if not k.startswith("INC") and "ERR" not in k}
        return {k: v for k, v in seen.items() if len(set(k.split(" -> "))) == 2}, sum(seen.values())

    same, count = finished(data["stability"]["flips_same"]["per_output"])
    n["same_ran"], n["same_done"] = str(sum(same.values())), str(count)
    ran, done = finished(flips["per_output"])
    n["stable_ran"] = str(sum(ran.values()))
    n["stable_done"] = str(done)
    n["stable_done_rate"] = percent(sum(ran.values()) / done, 0)
    n["stable_done_ci"] = span(wilson(sum(ran.values()), done))
    n["stable_to_undecided"] = str(sum(v for k, v in ran.items() if k.endswith("INCONCLUSIVE")))
    near = doors["door_2"]
    n["near"], n["status_changes"] = str(near["near"]), str(near["status_changes"])
    n["events_stay"] = str(doors["door_4"]["fp_stay_refuted"])
    n["snr_moved"], n["snr_lower"] = (str(data["snr"]["total"][k]) for k in ("moved", "lower"))
    # the odd-even test
    for key in ("quiet", "active"):
        row = data["panel"]["classes"][key]
        n[f"{key}_null"], n[f"{key}_lost"] = (
            str(row["null"]["fail"]),
            str(row["null"]["not_assessed"]),
        )
        n[f"{key}_red"] = str(row["red"]["fail"])
        n[f"{key}_null_ci"] = span(row["null_cluster_95"])
        n[f"{key}_stars_hit"] = str(sum(s["null"]["fail"] > 0 for s in row["per_star"]))
        seen = data["diagnostic"]["classes"][key]["recorded_oe_box"]
        n[f"{key}_above"] = percent(seen["frac_above"]["3.0"])
        n[f"{key}_q99"] = f"{seen['quantiles_90_99'][1]:.1f}"
        rows = [r for r in data["diagnostic"]["rows"] if r["class"] == key]
        failed = [r for r in rows if r["recorded_state"] == "fail"]
        n[f"{key}_raw_before"] = str(sum(abs(r["z_white_raw"]) > 3 for r in failed))
        n[f"{key}_raw_after"] = str(sum(abs(r["z_white_det"]) > 3 for r in failed))
        n[f"{key}_assessed"] = str(len(rows))
        n[f"{key}_all_before"] = str(sum(abs(r["z_white_raw"]) > 3 for r in rows))
        n[f"{key}_all_after"] = str(sum(abs(r["z_white_det"]) > 3 for r in rows))
        seen = data["diagnostic"]["classes"][key]
        for word, group in (
            ("orbit", seen["fail_rate_by_group"]["d_orbit"]),
            ("flare", {k.split("_")[0]: v for k, v in seen["fail_rate_by_flare"].items()}),
        ):
            near, far = group.get("near") or group["flare"], group.get("far") or group["no"]
            n[f"{key}_{word}_near"], n[f"{key}_{word}_far"] = (
                f"{100 * near['rate']:.1f}",
                f"{100 * far['rate']:.1f}",
            )
        for word in ("window", "bins"):
            value = data["diagnostic"]["classes"][key][f"chi2_{word}"]["median"]
            n[f"{key}_{word}"] = f"{value:.2f}"
        for arm in ("null", "red"):
            n[f"{key}_{arm}_c5"] = str(
                data["recount"]["report"][key][arm]["correction_5"]["rejected"]
            )
        lost = {data["recount"]["report"][key][a]["correction_5"]["lost"] for a in ("null", "red")}
        (n[f"{key}_lost_c5"],) = map(str, lost)  # the same in both arms, or this stops
    n["gauss_above"] = percent(tail(3), 2)
    white = data["white"]
    n["white_cases"] = f"{white['cases']:,}"
    n["white_after_clip"] = str(white["after_clip"]["rejected"])
    for side in ("before", "after"):
        row = white[side]
        n[f"white_{side}"] = str(row["rejected"])
        n[f"white_{side}_rate"] = f"{1000 * row['rejected'] / white['cases']:.0f}"
        n[f"white_{side}_window"] = f"{row['windows_median']:.2f}"
        n[f"white_{side}_bins"] = f"{row['baseline_median']:.2f}"
    mean, rejected = white["after"]["windows_mean"], white["after"]["rejected"]
    n["white_window_mean"], n["white_limit"] = f"{mean:.2f}", f"{3 / math.sqrt(mean):.1f} sigma"
    n["white_expected"] = percent(tail(3 / math.sqrt(mean)))
    # the share of the rate in quiet stars: a normal approximation on the logarithm of the ratio
    quiet = data["panel"]["classes"]["quiet"]
    share = rejected / white["cases"] / (quiet["null"]["fail"] / 1000)
    low, high = quiet["null_cluster_95"]
    spread = Z95 * math.hypot(1 / math.sqrt(rejected), math.log(high / low) / (2 * Z95))
    n["white_share"] = percent(share, 0)
    n["white_share_ci"] = (
        f"{100 * share * math.exp(-spread):.0f} to {100 * share * math.exp(spread):.0f} %"
    )
    # could the two limits of section 7 be met together?
    p = tail(3)
    fine = sum(math.comb(1000, k) * p**k * (1 - p) ** (1000 - k) for k in range(4))
    n["perfect_breaks"] = percent(1 - fine, 0)
    # the injected difference is 5 reference errors, measured before the detrending
    seen = data["diagnostic"]["classes"]["quiet"]["z_ref_det"]
    n["ref_spread"], n["ref_sd"] = f"{seen['robust_sd']:.2f}", f"{seen['sd']:.2f}"
    n["real_power"] = percent(1 - tail(5 / seen["robust_sd"] - 3) / 2, 0)
    return n | catalogue_ranking(data)


def style() -> None:
    plt.rcParams.update(
        {
            "font.family": ["Segoe UI", "DejaVu Sans"],
            "font.size": 10,
            "text.color": INK,
            "axes.edgecolor": AXIS,
            "axes.labelcolor": SOFT,
            "axes.titlecolor": INK,
            "axes.titlelocation": "left",
            "axes.titlesize": 11,
            "axes.titleweight": "semibold",
            "xtick.color": SOFT,
            "ytick.color": SOFT,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "svg.fonttype": "path",
            "svg.hashsalt": "refute-technical-report",
            "savefig.facecolor": "#ffffff",
        }
    )


def save(fig, name: str) -> None:
    folder = HERE / "figures"
    folder.mkdir(exist_ok=True)
    fig.savefig(folder / f"{name}.svg", metadata={"Date": None})
    fig.savefig(folder / f"{name}.png", dpi=200, metadata={"Software": None})
    plt.close(fig)
    svg = folder / f"{name}.svg"
    lines = [x.rstrip() for x in svg.read_text("utf-8").splitlines()]
    svg.write_text("\n".join(lines) + "\n", "utf-8", newline="\n")


def legend(fig, y: float, names=OUTCOMES, x: float = 0.0) -> None:
    marks = [plt.Rectangle((0, 0), 1, 1, color=c) for c in names.values()]
    fig.legend(
        marks,
        list(names),
        loc="upper left",
        bbox_to_anchor=(x, y),
        ncols=len(names),
        frameon=False,
        handlelength=0.9,
        handleheight=0.9,
        columnspacing=1.6,
        fontsize=9.5,
    )


def figure_power(data: dict) -> None:
    """What happened to the same signals under the two batteries."""
    both = pairs(data)
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 6.6), sharey=True)
    fig.subplots_adjust(left=0.265, right=0.985, top=0.835, bottom=0.075, wspace=0.07)
    titles = ("Battery v0.4: every pass counts", "Battery v0.5: a pass needs power to fail")
    y, places = 0.0, []
    for name, label in FAMILIES:
        if label is None:
            y += 0.35
            axes[0].text(
                -0.62,
                y,
                name,
                transform=axes[0].get_yaxis_transform(),
                va="center",
                fontsize=9.5,
                fontweight="semibold",
                color=INK,
            )
        else:
            places.append((y, name, label))
        y += 1
    for ax, title, side in zip(axes, titles, (1, 2), strict=True):
        for place, name, _ in places:
            left, count = 0.0, both[name][0]
            for word, colour in OUTCOMES.items():
                share = 100 * both[name][side][word] / count
                if share:
                    ax.barh(
                        place, share, 0.66, left=left, color=colour, edgecolor="#ffffff", lw=1.4
                    )
                    if share >= 9:
                        dark = word in ("SURVIVED", "REFUTED")
                        ax.text(
                            left + share / 2,
                            place,
                            f"{share:.0f}",
                            ha="center",
                            va="center",
                            fontsize=8.5,
                            color="#ffffff" if dark else INK,
                        )
                left += share
        ax.set_title(title, pad=8)
        ax.set_xlim(0, 100)
        ax.set_xticks(range(0, 101, 25))
        ax.set_xlabel("share of the signals attacked (%)")
        ax.tick_params(length=0)
        ax.spines["left"].set_visible(False)
    axes[0].set_yticks([p for p, _, _ in places])
    axes[0].set_yticklabels([f"{label} ({both[name][0]})" for _, name, label in places], color=INK)
    axes[0].set_ylim(y - 0.4, -0.35)
    fig.text(
        0.012,
        0.965,
        "Two batteries on the same signals: fewer false survivors, "
        "and far more signals left undecided",
        fontsize=12.5,
        fontweight="semibold",
    )
    legend(fig, 0.945, x=0.004)
    save(fig, "fig1-power-to-fail")


def figure_threshold(data: dict) -> None:
    """The stricter battery beside a plain higher threshold on the older one."""
    planets = attacked(data, "P")
    panels = (
        (attacked(data, "EB1", "EB2"), "Eclipsing binaries", dict.fromkeys(range(41), (10, -12))),
        (attacked(data, *FALSE_SIGNALS), "Noise, variability and instruments", {15: (-12, -3)}),
    )
    cuts = np.concatenate([[7.1], np.arange(8, 60.5, 0.5)])

    def share(rows, words, cut):
        hit = [r["verdict_v04"] in words and float(r["found_snr"]) >= cut for r in rows]
        return 100 * sum(hit) / len(rows)

    fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.5))
    fig.subplots_adjust(left=0.075, right=0.985, top=0.755, bottom=0.125, wspace=0.17)
    for ax, (rows, title, places) in zip(axes, panels, strict=True):
        x = [share(planets, KEPT, c) for c in cuts]
        y = [share(rows, KEPT, c) for c in cuts]
        ax.plot(x, y, color=BLUE, lw=2)
        for cut in (7.1, 15, 20, 25, 30, 40):
            at = (share(planets, KEPT, cut), share(rows, KEPT, cut))
            ax.plot(*at, "o", ms=6, color=BLUE, mec="#ffffff", mew=1.2)
            place = places.get(int(cut), (0, 8))
            ax.annotate(
                f"{cut:g}", at, place, textcoords="offset points", ha="center", fontsize=8.5
            )
        new = [100 * sum(r["verdict_v05"] in KEPT for r in s) / len(s) for s in (planets, rows)]
        ax.plot(*new, "D", ms=9, color=ORANGE, mec="#ffffff", mew=1.4)
        ax.set_title(title)
        ax.set_xlim(0, 104)
        ax.set_xlabel("synthetic planets kept (%)")
        ax.grid(color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(length=0)
    axes[0].set_ylim(0, 60)
    axes[1].set_ylim(-0.06, 2.75)
    axes[0].set_ylabel("false signals kept (%)")
    fig.text(
        0.012,
        0.935,
        "With as many planets kept, a plain higher threshold lets through "
        "about as many false signals",
        fontsize=12.5,
        fontweight="semibold",
    )
    marks = [
        plt.Line2D([], [], color=BLUE, lw=2, marker="o", ms=6, mec="#ffffff"),
        plt.Line2D([], [], color=ORANGE, lw=0, marker="D", ms=8, mec="#ffffff"),
    ]
    names = ["battery v0.4, with a rising threshold on signal-to-noise", "battery v0.5"]
    fig.legend(
        marks, names, loc="upper left", bbox_to_anchor=(0.004, 0.915), ncols=2, frameon=False
    )
    save(fig, "fig2-plain-threshold")


def figure_locked(data: dict) -> None:
    strata = data["locked"]["strata"]
    fig, (left, right) = plt.subplots(
        1, 2, figsize=(9.6, 3.5), gridspec_kw={"width_ratios": [1, 1.75]}
    )
    fig.subplots_adjust(left=0.135, right=0.985, top=0.70, bottom=0.15, wspace=0.08)
    rows = [
        ("fp", 0, "TOIs dispositioned\nfalse positive"),
        ("planet", 1, "TOIs matched\nto planets"),
    ]
    for key, y, _ in rows:
        low, high = (100 * v for v in strata[key]["event_wilson95"])
        rate = 100 * strata[key]["event_rate"]
        left.plot([low, high], [y, y], color=BLUE, lw=2, solid_capstyle="round")
        left.plot(rate, y, "o", ms=9, color=BLUE, mec="#ffffff", mew=1.6)
        left.text(
            max(high + 0.8, 5.9),
            y,
            f"{strata[key]['events']} of {strata[key]['drawn']}",
            va="center",
            fontsize=9.5,
        )
    left.plot([5, 5], [0.62, 1.38], color=SOFT, lw=1.5, ls=(0, (4, 2.7)))
    left.text(
        5.5, 1.42, "limit for planets, 5 %", fontsize=8.5, color=SOFT, va="center", bbox=PLAIN
    )
    left.set_xlim(0, 24)
    left.set_xticks([0, 5, 10, 15, 20])
    left.set_ylim(1.6, -0.5)
    left.set_yticks([0, 1])
    left.set_yticklabels([r[2] for r in rows], color=INK)
    left.set_xlabel("refuted on the TOI's own signal (%)")
    left.set_title("The locked question")
    left.grid(axis="x", color=GRID, lw=0.8)
    left.set_axisbelow(True)
    names = dict(OUTCOMES)
    names.pop("REFUTED")
    names |= {
        "REFUTED, not matched to the TOI": "#fbc9ae",
        "REFUTED, the TOI's signal": OUTCOMES["REFUTED"],
    }
    for key, y, _ in rows:
        seen, at = strata[key]["outcomes_by_identity"], 0
        parts = [strata[key]["outcomes"][w] for w in ("SURVIVED", "WEAKENED", "INCONCLUSIVE")]
        parts += [seen.get("REFUTED/not matched", 0), seen.get("REFUTED/matched", 0)]
        for value, (word, colour) in zip(parts, names.items(), strict=True):
            right.barh(y, value, 0.42, left=at, color=colour, edgecolor="#ffffff", lw=1.4)
            if value >= 6:
                dark = word == "SURVIVED" or word.endswith("TOI's signal")
                right.text(
                    at + value / 2,
                    y,
                    str(value),
                    ha="center",
                    va="center",
                    fontsize=9,
                    color="#ffffff" if dark else INK,
                )
            at += value
    right.set_ylim(1.6, -0.5)
    right.set_yticks([])
    right.set_xlim(0, 150)
    right.set_xticks(range(0, 151, 30))
    right.spines["left"].set_visible(False)
    right.set_xlabel("TOIs drawn (runs that ended in an error are the gap at the right)")
    right.set_title("Everything that came out")
    for ax in (left, right):
        ax.tick_params(length=0)
    fig.text(
        0.012,
        0.93,
        "One claim, locked before its 300 targets were drawn, and run once",
        fontsize=12.5,
        fontweight="semibold",
    )
    legend(fig, 0.905, names, x=0.004)
    save(fig, "fig3-locked-run")


def figure_odd_even(data: dict) -> None:
    rows = data["diagnostic"]["rows"]
    fig, (left, right) = plt.subplots(1, 2, figsize=(9.6, 4.3))
    fig.subplots_adjust(left=0.075, right=0.985, top=0.82, bottom=0.135, wspace=0.24)
    x = np.linspace(0, 20, 801)
    colours = {"quiet": BLUE, "active": ORANGE}
    for key, colour in colours.items():
        seen = np.sort([r["recorded_oe_box"] for r in rows if r["class"] == key])
        above = 100 * (len(seen) - np.searchsorted(seen, x, side="right")) / len(seen)
        left.plot(x, np.where(above > 0, above, np.nan), color=colour, lw=2)
    normal = [100 * math.erfc(v / math.sqrt(2)) for v in x]
    left.plot(x, normal, color=SOFT, lw=1.5, ls=(0, (4, 2.7)))
    left.axvline(3, color=AXIS, lw=1)
    left.set_yscale("log")
    left.set_ylim(0.08, 130)
    left.set_xlim(0, 15)
    left.set_yticks([0.1, 1, 10, 100])
    left.set_yticklabels(["0.1", "1", "10", "100"])
    left.minorticks_off()
    left.text(3.3, 58, "the test rejects above 3", fontsize=8.5, color=SOFT)
    left.text(3.55, 0.12, "Gaussian\nexpectation", fontsize=8.5, color=SOFT)
    left.text(11.6, 0.29, "20 quiet stars", fontsize=9.5, va="center")
    left.text(11.6, 1.75, "20 active stars", fontsize=9.5, va="center")
    left.set_xlabel("odd-even statistic of equal-depth transits")
    left.set_ylabel("share of injections above it (%)")
    left.set_title("The tail is far heavier than expected")
    stars = data["diagnostic"]["per_star"]
    ends = [s[k] for s in stars for k in ("chi2_bins_median", "chi2_window_median")]
    limits = (0.7 * min(ends), 1.5 * max(ends))
    right.plot(limits, limits, color=SOFT, lw=1.5, ls=(0, (4, 2.7)))
    for key, colour in colours.items():
        mine = [s for s in stars if s["class"] == key]
        right.plot(
            [s["chi2_bins_median"] for s in mine],
            [s["chi2_window_median"] for s in mine],
            "o",
            ms=8,
            color=colour,
            mec="#ffffff",
            mew=1.2,
            label=f"{key} stars",
        )
    white = data["white"]["after"]
    right.plot(
        white["baseline_median"],
        white["windows_median"],
        "D",
        ms=8,
        color=INK,
        mec="#ffffff",
        mew=1.2,
        label="white noise, same detrending",
    )
    right.set_xscale("log")
    right.set_yscale("log")
    right.set_xlim(*limits)
    right.set_ylim(*limits)
    ticks = [t for t in (1, 10, 100, 1000) if limits[0] < t < limits[1]]
    right.set_xticks(ticks, [str(t) for t in ticks])
    right.set_yticks(ticks, [str(t) for t in ticks])
    right.minorticks_off()
    right.text(60, 34, "equal variance", fontsize=8.5, color=SOFT)
    right.legend(frameon=False, loc="upper left", fontsize=9.5, handletextpad=0.2)
    right.set_xlabel("variance in the baseline (reduced chi-square)")
    right.set_ylabel("variance inside the transit windows")
    right.set_title("The windows vary more than the baseline")
    for ax in (left, right):
        ax.grid(color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(length=0)
    fig.text(
        0.012,
        0.93,
        "An odd-even test that held on synthetic noise rejects too many "
        "equal-depth transits in real data",
        fontsize=12.5,
        fontweight="semibold",
    )
    save(fig, "fig5-odd-even")


def figure_stability(data: dict) -> None:
    moves = Counter(data["stability"]["flips_total"]["per_output"])
    rows = ("SURVIVED", "WEAKENED", "REFUTED", "INCONCLUSIVE")
    columns = (*rows, "ERROR")
    table = np.array([[moves[f"{a} -> {b}"] for b in columns] for a in rows])
    share = table / table.sum(axis=1, keepdims=True)
    ramp = matplotlib.colors.LinearSegmentedColormap.from_list(
        "blue", ["#ffffff", "#84b9f3", "#2370cd"]
    )
    fig, ax = plt.subplots(figsize=(7.4, 3.9))
    fig.subplots_adjust(left=0.235, right=0.985, top=0.75, bottom=0.03)
    ax.imshow(share, cmap=ramp, vmin=0, vmax=1.05, aspect="auto")
    for i, j in np.ndindex(table.shape):
        if table[i, j]:
            ax.text(
                j,
                i,
                str(table[i, j]),
                ha="center",
                va="center",
                fontsize=11,
                color="#ffffff" if share[i, j] > 0.7 else INK,
            )
    ax.set_xticks(range(5), columns, color=INK, fontsize=9)
    ax.xaxis.tick_top()
    ax.set_yticks(
        range(4),
        [f"{w} ({t})" for w, t in zip(rows, table.sum(axis=1), strict=True)],
        color=INK,
        fontsize=9,
    )
    ax.set_xticks(np.arange(-0.5, 5), minor=True)
    ax.set_yticks(np.arange(-0.5, 4), minor=True)
    ax.grid(which="minor", color="#ffffff", lw=3)
    ax.tick_params(which="both", length=0)
    for side in ax.spines.values():
        side.set_visible(False)
    ax.set_xlabel("outcome when the fit starts from the catalogued ephemeris", labelpad=8)
    ax.xaxis.set_label_position("top")
    ax.set_ylabel("first outcome (TOIs)")
    fig.text(
        0.016,
        0.93,
        "Another starting point for the fit, the same tests: what moves goes mostly to undecided",
        fontsize=11.5,
        fontweight="semibold",
    )
    save(fig, "fig4-stability")


def render(repo: Path) -> tuple[dict, dict[str, str]]:
    """The records, and the text files that follow from them."""
    data, hashes = load(repo)
    values = numbers(data)
    text = (HERE / "report.template.md").read_text("utf-8")
    wanted = set(re.findall(r"\[\[(\w+)\]\]", text))
    if missing := wanted - set(values):
        raise SystemExit(f"no value for: {sorted(missing)}")
    files = {"README.md": re.sub(r"\[\[(\w+)\]\]", lambda m: values[m[1]], text)}
    used = {k: values[k] for k in sorted(wanted)}
    for name, content in (("numbers.json", used), ("sources.json", hashes)):
        files[name] = json.dumps(content, indent=1, ensure_ascii=False) + "\n"
    return data, files


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--repo", type=Path, default=HERE.parents[1])
    args = parser.parse_args()
    data, files = render(args.repo)
    groups = data["ranking"]["question_1"]["groups_fp_flagged_fp_planet_flagged_planet"]
    strata = data["locked"]["strata"]
    if [sum(g[i] for g in groups) for i in range(4)] != [
        strata[k][v] for k in ("fp", "planet") for v in ("events", "drawn")
    ]:
        raise SystemExit("the groups of the comparison do not add up to the locked run")
    if args.check:
        stale = [n for n, text in files.items() if (HERE / n).read_text("utf-8") != text]
        print(f"stale: {stale}" if stale else "the report matches the records")
        return 1 if stale else 0
    for name, text in files.items():
        (HERE / name).write_text(text, "utf-8", newline="\n")
    style()
    figures = (figure_power, figure_threshold, figure_locked, figure_stability, figure_odd_even)
    for figure in figures:
        figure(data)
    count = len(json.loads(files["numbers.json"]))
    print(f"{count} values written, {len(SOURCES) + len(BESIDE)} files read")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
