"""``refute demo``: Refute's core idea on synthetic data, offline and in seconds.

The v0.5.15 charter (docs/plans/v0.5.15-charter.md), sections 2, 4 and 6, and
docs/plans/refute-demo-proposal.md, section 2. **Exploratory**, a synthetic demonstration:
``method_status: not_validated``; not a verdict on any real star.

It writes no science of its own. It only wires existing code: the generator
``refute.packs.tess.synthetic.scenario_data``, the test suite's fast plan ``fast_plan_dict()``
(not a v0.5-line battery), ``refute.packs.tess.pipeline.analyze_data`` and the dossier figure
``plot_odd_even`` (``plot_full`` when nothing was found); it renders their outputs as
``report.md`` and compares each scenario's class with ``expected.json``. A difference prints
``DEMO MISMATCH`` and exits 1. Changing ``expected.json`` is a reviewed change, never an update to
make the demo pass.

From v0.5.21 (docs/plans/v0.5.21-charter.md, section 2; OPEN-V0521, #218 comment 7456706960) it
also captures each scenario's plot inputs (the detrended curve binned to one hour, the dips the
search found, the candidate's even and odd dips folded and binned), writes everything once as
``run.json`` and renders four self-contained pages from that file alone (``refute.demo.pages``):
``report.html`` and ``animation.html``, and their Brazilian Portuguese versions
``report.pt-BR.html`` and ``animation.pt-BR.html``. The plot inputs are binned with the dossier
figures' own rule; nothing of the search, the tests, their thresholds or the classes changes.

No network and no data cache: the light curves are made in memory. It writes only under its
output folder, which must be new or empty and whose parent must exist; matplotlib's configuration
and font cache go to ``<out>/.matplotlib`` for the run. At most two worker processes. A test that
examined no data is shown ``INCONCLUSIVE``, whatever it recorded. The tests' own messages are not
shown (the holdout's wording, written for real claims, would break the forbidden-word rule).
"""

from __future__ import annotations

import json
import os
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

SCENARIOS = ("planet", "eb_secondary", "eb_odd_even", "blend", "noise")
DEFAULT_SEED = 3
MAX_WORKERS = 2
EXPECTED_FILE = Path(__file__).with_name("expected.json")
METHOD_STATUS = "not_validated"
MPL_ENV = "MPLCONFIGDIR"
# docs/plans/refute-demo-proposal.md, section 2.2, item 5: no output says these words
FORBIDDEN_WORDS = ("confirmed", "discovery", "planet found")
# The v0.5.21 charter, section 4: the pages also never say "new planet"; OPEN-V0521, item 4: the
# Brazilian Portuguese pages never say these either (case-insensitive substrings: "descob" covers
# descoberta, descobrir, descobriu; "confirm" covers confirmado, confirmada, confirmou;
# "comprovad" covers comprovado, comprovada).
FORBIDDEN_WORDS_PAGES = (*FORBIDDEN_WORDS, "new planet")
FORBIDDEN_WORDS_PT_BR = (
    "descob",
    "confirm",
    "comprovad",
    "novo planeta",
    "planeta novo",
    "planeta encontrado",
    "encontramos um planeta",
    "é verdade",
)
RUN_FILE = "run.json"
RUN_SCHEMA = "refute-demo-run-1"
# The plot inputs: the detrended curve is shown in one-hour bins, sectors side by side with the
# gaps removed (3 days between sectors, as the dossier's full-curve figure lays them out).
CURVE_BIN_DAYS = 1.0 / 24.0
SECTOR_GAP_DAYS = 3.0

# What each scenario injects, as refute.packs.tess.synthetic.scenario_data makes it.
INJECTED = {
    "planet": "a transit-like dip: period 3.7 d, depth 2000 ppm, duration 2.5 h (PLANET)",
    "eb_secondary": (
        "an eclipsing binary: period 2.9 d, primary depth 5000 ppm, duration 3 h, "
        "and a secondary eclipse of 1500 ppm at phase 0.5"
    ),
    "eb_odd_even": (
        "an eclipsing binary: period 1.8 d, depth 6000 ppm, duration 2 h, "
        "odd eclipses at 0.75 of the even depth"
    ),
    "blend": (
        "no signal on the target; a neighbour 2 pixels away, at 0.3 of the target's flux, "
        "eclipses with period 2.3 d and depth 80000 ppm (BLEND_NEIGHBOR, BLEND_SCENE)"
    ),
    "noise": "no signal: noise and a slow trend only",
}
# The same, as values (run.json records them; the pages format them in each language with
# refute.demo.text.INJECTED_TEXT, whose English templates give INJECTED back exactly).
INJECTED_VALUES: dict[str, dict[str, Any]] = {
    "planet": {"kind": "transit", "period_days": 3.7, "depth_ppm": 2000, "duration_hours": 2.5,
               "truth": "PLANET"},
    "eb_secondary": {"kind": "eb_secondary", "period_days": 2.9, "depth_ppm": 5000,
                     "duration_hours": 3, "secondary_depth_ppm": 1500, "secondary_phase": 0.5},
    "eb_odd_even": {"kind": "eb_odd_even", "period_days": 1.8, "depth_ppm": 6000,
                    "duration_hours": 2, "odd_depth_factor": 0.75},
    "blend": {"kind": "blend", "neighbour_pixels": 2, "neighbour_flux_ratio": 0.3,
              "period_days": 2.3, "depth_ppm": 80000, "truth": "BLEND_NEIGHBOR, BLEND_SCENE"},
    "noise": {"kind": "noise"},
}  # fmt: skip

INTRO = (
    "Each light curve below is made by Refute's own generator: four carry a known injected "
    "signal, and one (noise) carries none. Each is checked by the same code that checks real "
    "data. It is not a verdict on any real star, and it validates nothing:"
)
HEADER = f"**Exploratory: a synthetic demonstration.** {INTRO} `method_status: {METHOD_STATUS}`."
PLAN_NAME = "refute.packs.tess.synthetic.fast_plan_dict()"


class DemoError(Exception):
    """The demo cannot run as asked (for example, the output folder is not empty)."""


@dataclass(frozen=True)
class DemoResult:
    out: Path
    seed: int
    scenarios: list[dict[str, Any]]
    expected: dict[str, str] | None  # None when the seed is not the fixed one
    mismatches: list[str]
    elapsed_s: float


def plan_dict() -> dict:
    from refute.packs.tess.synthetic import fast_plan_dict

    return fast_plan_dict()


def load_expected() -> dict[str, Any]:
    return json.loads(EXPECTED_FILE.read_text(encoding="utf-8"))


class _Folder:
    """The ``writer`` the dossier figures expect: ``path(rel)`` under one folder."""

    def __init__(self, base: Path):
        self.base = base

    def path(self, rel: str) -> Path:
        p = self.base / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        return p


def shown_status(test: dict[str, Any]) -> str:
    """The status the report shows. A test that examined no data (zero or no declared coverage) is
    shown ``INCONCLUSIVE`` whatever it recorded (the charter, section 6), with the recorded status
    beside it and which of the two it was (``0`` is zero coverage, ``None`` no coverage declared);
    the analysis's own result is not changed."""
    if not test["coverage"]:
        if test["status"] == "INCONCLUSIVE":
            return "INCONCLUSIVE"
        why = "no coverage declared" if test["coverage"] is None else "zero coverage"
        return f"INCONCLUSIVE ({why}; recorded {test['status']})"
    return test["status"]


def _candidate(cand: Any) -> dict[str, Any] | None:
    if cand is None:
        return None
    return {
        "period_days": cand.period,
        "depth_ppm": cand.depth * 1e6,
        "duration_hours": cand.duration * 24.0,
        "snr": cand.snr,
        "n_transits": cand.n_transits,
    }


def _rounded(values: Any, digits: int) -> list[float]:
    return [round(float(v), digits) for v in values]


def plot_inputs(data: Any, flat: Any, found: Any, cand: Any) -> dict[str, Any]:
    """What the pages draw, from the same analysis: the detrended curve in one-hour bins, sectors
    side by side (gaps removed), with the found candidate's dip centres on that axis; and, when a
    candidate was attacked, its even and odd dips folded within three durations and binned as the
    dossier's odd/even figure bins them. Bins follow ``refute.packs.tess.plots._binned`` (bins
    with fewer than three points dropped)."""
    import numpy as np

    from refute.packs.tess.events import phase_offset_days
    from refute.packs.tess.plots import _binned

    xs: list[float] = []
    fs: list[float] = []
    spans: list[dict[str, Any]] = []
    dips: list[float] = []
    offset = 0.0
    for sector in sorted(data.sectors, key=lambda s: s.t_start):
        sel = flat.sector == sector.sector
        t, f = flat.time[sel], flat.flux[sel]
        xb, yb = _binned(t - sector.t_start + offset, f, CURVE_BIN_DAYS)
        xs += _rounded(xb, 4)
        fs += _rounded(yb, 6)
        spans.append({
            "sector": int(sector.sector), "year": int(sector.year), "x_start": round(offset, 4),
            "x_end": round(offset + sector.t_end - sector.t_start, 4),
        })  # fmt: skip
        if found is not None and t.size:
            first = np.ceil((t.min() - found.t0) / found.period)
            last = np.floor((t.max() - found.t0) / found.period)
            for n in np.arange(first, last + 1):
                dips.append(round(float(found.t0 + n * found.period - sector.t_start + offset), 4))
        offset += (sector.t_end - sector.t_start) + SECTOR_GAP_DAYS
    curve = {
        "x_days": xs, "flux": fs, "bin_days": CURVE_BIN_DAYS, "n_cadences": int(flat.time.size),
        "sectors": spans, "found_dips_x": dips,
    }  # fmt: skip
    fold = None
    if cand is not None:
        epoch = np.round((flat.time - cand.t0) / cand.period).astype(int)
        window = 3.0 * cand.duration
        fold = {"window_hours": round(window * 24.0, 4), "model_depth_ppm": float(cand.depth * 1e6)}
        for parity, name in ((0, "even"), (1, "odd")):
            lc = flat.select(epoch % 2 == parity)
            dt = phase_offset_days(lc.time, cand.period, cand.t0)
            sel = np.abs(dt) <= window
            hours = dt[sel] * 24.0
            width = max(cand.duration * 24.0 / 12.0, 5.0 / 60.0)
            xb, yb = _binned(hours, lc.flux[sel], width)
            fold[name] = {
                "hours": _rounded(xb, 3),
                "flux": _rounded(yb, 6),
                "n_cadences": int(sel.sum()),
            }
    return {"curve": curve, "fold": fold}


def holdout_rounds(rounds: Any) -> dict[str, dict[str, Any]]:
    """Each hidden-year round of the holdout, for scene 5: its status, whether it read the hidden
    year at all (a round can stop before, on the other years alone), what it read (the access
    log's entries by kind) and how many predicted dip windows held data. Structured values only:
    never the rounds' messages."""
    out: dict[str, dict[str, Any]] = {}
    for r in sorted(rounds, key=lambda r: r.hidden_year):
        reads: dict[str, int] = {}
        for entry in r.access_log:
            reads[str(entry["kind"])] = reads.get(str(entry["kind"]), 0) + 1
        out[str(r.hidden_year)] = {
            "status": r.status.value,
            "read_hidden": bool(r.access_log),
            "reads": dict(sorted(reads.items())),
            "n_predicted_transits": r.metrics.get("n_predicted_transits"),
            "n_windows_with_data": r.metrics.get("n_windows_with_data"),
        }
    return out


def run_scenario(task: tuple[str, int, str]) -> dict[str, Any]:
    """Top-level (picklable): generate, analyse and plot one scenario; a plain summary."""
    from refute.packs.tess.params import TessTestPlan
    from refute.packs.tess.pipeline import analyze_data
    from refute.packs.tess.plots import plot_full, plot_odd_even
    from refute.packs.tess.synthetic import scenario_data

    name, seed, out = task
    data = scenario_data(name, seed)
    analysis = analyze_data(data, TessTestPlan.model_validate(plan_dict()))
    cand = analysis.gauntlet.candidate  # the refitted candidate the tests attacked
    flat = analysis.gauntlet.flattened or analysis.flattened_search
    folder = _Folder(Path(out) / name)
    if cand is not None:
        plot = plot_odd_even(folder, flat, cand)
    else:
        plot = plot_full(folder, data, flat, None)
    tests = [
        {
            "name": t.name,
            "status": t.status.value,
            "severity": t.severity.value,
            "coverage": t.coverage,
            "coverage_unit": t.coverage_unit,
        }
        # the tests' own messages are not shown: they are the pack's wording for real claims
        # (the holdout's says its predictions were "confirmed"), which the demo may not print
        for t in analysis.tests
    ]
    for t, row in zip(analysis.tests, tests, strict=True):
        # with no candidate, the gauntlet runs only snr and lists every other test as not run
        # (refute.packs.tess.pipeline.run_gauntlet); the holdout runs on its own in every case
        row["ran"] = cand is not None or t.name in ("snr", "holdout_by_year")
        if t.name == "holdout_by_year":
            row["rounds"] = holdout_rounds(analysis.holdout.rounds)
    return {
        **plot_inputs(data, flat, analysis.search.candidate, cand),
        "scenario": name,
        "seed": seed,
        "injected": INJECTED[name],
        "injected_values": INJECTED_VALUES[name],
        "found": _candidate(analysis.search.candidate),
        "tested": _candidate(cand),
        "tests": tests,
        "class": analysis.verdict,
        "reason": analysis.verdict_reason,
        "plot": f"{name}/{plot}",
    }


def run_demo(out: Path, seed: int = DEFAULT_SEED, workers: int = MAX_WORKERS) -> DemoResult:
    """Run the five scenarios, write the two reports under ``out`` and compare the classes."""
    from refute.core.runner import run_processes

    out = Path(out)
    if seed < 0:
        raise DemoError(f"the seed must be 0 or more, got {seed}")
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise DemoError(f"the output folder is not empty: {out}; choose a new --out")
    if not out.absolute().parent.is_dir():
        raise DemoError(f"the folder that holds --out does not exist: {out.absolute().parent}")
    spec = load_expected() if seed == DEFAULT_SEED else None
    if spec is not None and (spec.get("seed") != DEFAULT_SEED or spec.get("plan") != PLAN_NAME):
        raise DemoError(f"{EXPECTED_FILE.name} is for seed {spec.get('seed')} and plan "
                        f"{spec.get('plan')}, not seed {DEFAULT_SEED} and {PLAN_NAME}")  # fmt: skip
    out.mkdir(exist_ok=True)
    workers = max(1, min(MAX_WORKERS, workers))
    start = time.perf_counter()
    tasks = [(name, seed, str(out)) for name in SCENARIOS]
    # matplotlib keeps its configuration and font cache under --out for this run: worker processes
    # inherit the variable; in this process, where matplotlib may already have memoized its
    # folders, its two folder functions point there too. Both are restored afterwards.
    mpl_dir = (out / ".matplotlib").absolute()
    mpl_dir.mkdir(exist_ok=True)
    saved = os.environ.get(MPL_ENV)
    os.environ[MPL_ENV] = str(mpl_dir)
    mpl = sys.modules.get("matplotlib")
    replaced = {}
    if mpl is not None:
        for name in ("get_cachedir", "get_configdir"):
            replaced[name] = getattr(mpl, name)
            setattr(mpl, name, lambda folder=str(mpl_dir): folder)
    try:
        scenarios = run_processes(run_scenario, tasks, workers)
        expected = None
        mismatches = []
        if spec is not None:
            expected = dict(spec["classes"])
            for s in scenarios:
                if expected.get(s["scenario"]) != s["class"]:
                    mismatches.append(
                        f"{s['scenario']}: expected {expected.get(s['scenario'])}, got {s['class']}"
                    )
        (out / "report.md").write_text(
            render_markdown(DemoResult(out, seed, scenarios, expected, mismatches, 0.0)),
            encoding="utf-8",
            newline="\n",
        )
        # run.json is written once; the four pages are rendered from that file alone. The report
        # figures use matplotlib, so this stays inside the block that keeps its folders under --out.
        (out / RUN_FILE).write_text(
            json.dumps(run_record(seed, scenarios, expected, mismatches), sort_keys=True,
                       indent=1, ensure_ascii=True, allow_nan=False) + "\n",
            encoding="utf-8", newline="\n",
        )  # fmt: skip
        from refute.demo.pages import write_pages

        write_pages(out, json.loads((out / RUN_FILE).read_text(encoding="utf-8")))
    finally:
        for name, fn in replaced.items():
            setattr(mpl, name, fn)
        if saved is None:
            os.environ.pop(MPL_ENV, None)
        else:
            os.environ[MPL_ENV] = saved
    return DemoResult(out, seed, scenarios, expected, mismatches, time.perf_counter() - start)


def _plain(value: Any) -> Any:
    """``value`` as plain JSON: numpy numbers as Python numbers, a non-finite number as None."""
    if isinstance(value, dict):
        return {str(k): _plain(v) for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [_plain(v) for v in value]
    if isinstance(value, bool) or value is None or isinstance(value, str):
        return value
    if isinstance(value, int):
        return int(value)
    try:
        number = float(value)
    except (TypeError, ValueError):
        return str(value)
    if number != number or number in (float("inf"), float("-inf")):
        return None
    return int(value) if float(number).is_integer() and "int" in type(value).__name__ else number


def run_record(
    seed: int, scenarios: list[dict[str, Any]], expected: dict[str, str] | None,
    mismatches: list[str],
) -> dict[str, Any]:  # fmt: skip
    """``run.json``: everything the four pages show, from this run, and nothing that changes from
    one run to the next (no time, no path)."""
    return _plain({
        "schema": RUN_SCHEMA,
        "exploratory": True,
        "synthetic": True,
        "method_status": METHOD_STATUS,
        "not_a_verdict_on_any_real_star": True,
        "plan": {"name": PLAN_NAME, "value": plan_dict()},
        "seed": seed,
        "fixed_seed": DEFAULT_SEED,
        "expected": expected,
        "mismatches": mismatches,
        "scenarios": scenarios,
    })  # fmt: skip


def _plan_line() -> str:
    return (
        f"Plan executed: `fast_plan_dict()` = `{json.dumps(plan_dict(), sort_keys=True)}`, the "
        "test suite's fast plan (not a v0.5-line battery)."
    )


def _expectation_line(result: DemoResult) -> str:
    if result.expected is None:
        return (
            f"Seed {result.seed}: the expectations are written for the fixed seed "
            f"{DEFAULT_SEED} only, so they were not checked."
        )
    if result.mismatches:
        return "Expectations (`expected.json`): DEMO MISMATCH: " + "; ".join(result.mismatches)
    return f"Expectations (`expected.json`, seed {DEFAULT_SEED}): every class as expected."


def _coverage(test: dict[str, Any]) -> str:
    if test["coverage"] is None:
        return "none declared"
    return f"{test['coverage']} {test['coverage_unit']}".strip()


def _found_text(found: dict[str, Any] | None) -> str:
    if found is None:
        return "no candidate"
    return (
        f"a periodic dip: period {found['period_days']:.4f} d, depth {found['depth_ppm']:.0f} ppm, "
        f"duration {found['duration_hours']:.2f} h, SNR {found['snr']:.1f}, "
        f"{found['n_transits']} transits"
    )


def render_markdown(result: DemoResult) -> str:
    lines = [
        "# Refute demo: five synthetic scenarios",
        "",
        HEADER,
        "",
        f"- {_plan_line()}",
        f"- Seed: {result.seed}.",
        f"- {_expectation_line(result)}",
        "",
    ]
    for s in result.scenarios:
        expected = result.expected.get(s["scenario"]) if result.expected else None
        lines += [
            f"## {s['scenario']}",
            "",
            f"- **Injected:** {s['injected']}.",
            f"- **The search found:** {_found_text(s['found'])}.",
            "- **The tests attacked** (the candidate after its refit): "
            f"{_found_text(s['tested'])}.",
            f"- **Class:** {s['class']}"
            + (f" (expected {expected})" if expected is not None else "")
            + f". {s['reason']}",
            "",
            "| test | status | severity | coverage |",
            "|---|---|---|---|",
        ]
        for t in s["tests"]:
            lines.append(f"| {t['name']} | {shown_status(t)} | {t['severity']} | {_coverage(t)} |")
        lines += ["", f"![{s['scenario']}]({s['plot']})", ""]
    lines += [
        "---",
        "",
        "Synthetic demonstration; exploratory; `method_status: not_validated`. Not a verdict on "
        "any real star.",
        "",
    ]
    return "\n".join(lines)


def summary_lines(result: DemoResult) -> list[str]:
    """What the command prints."""
    lines = [
        "Refute demo: exploratory, a synthetic demonstration; method_status: not_validated; "
        "not a verdict on any real star.",
        f"plan executed: fast_plan_dict() ({PLAN_NAME}), the test suite's fast plan; "
        f"seed {result.seed}",
    ]
    for s in result.scenarios:
        expected = result.expected.get(s["scenario"]) if result.expected else None
        tail = f" (expected {expected})" if expected is not None else ""
        lines.append(f"  {s['scenario']}: {s['class']}{tail}")
    if result.expected is None:
        lines.append(f"expectations not checked: seed {result.seed} is not the fixed seed 3")
    elif result.mismatches:
        lines += [f"DEMO MISMATCH: {m}" for m in result.mismatches]
    else:
        lines.append(f"DEMO OK: {len(result.scenarios)} of {len(SCENARIOS)} classes as expected")
    lines.append(f"report: {result.out / 'report.md'} and {result.out / 'report.html'}")
    lines.append(
        f"pages: {result.out / 'animation.html'}, {result.out / 'report.pt-BR.html'} and "
        f"{result.out / 'animation.pt-BR.html'}; their record: {result.out / RUN_FILE}"
    )
    lines.append(f"elapsed: {result.elapsed_s:.1f} s")
    return lines
