"""``refute demo``: Refute's core idea on synthetic data, offline and in seconds.

The v0.5.15 charter (docs/plans/v0.5.15-charter.md), sections 2, 4 and 6, and
docs/plans/refute-demo-proposal.md, section 2. **Exploratory**, a synthetic demonstration:
``method_status: not_validated``; not a verdict on any real star.

It writes no science of its own. It only wires existing code: the generator
``refute.packs.tess.synthetic.scenario_data``, the test suite's fast plan ``fast_plan_dict()``
(not a v0.5-line battery), ``refute.packs.tess.pipeline.analyze_data`` and the dossier figure
``plot_odd_even`` (``plot_full`` when nothing was found); it renders their outputs as
``report.md`` and ``report.html`` and compares each scenario's class with ``expected.json``. A
difference prints ``DEMO MISMATCH`` and exits 1. Changing ``expected.json`` is a reviewed change,
never an update to make the demo pass.

No network and no data cache: the light curves are made in memory. It writes only under its
output folder, which must be new or empty and whose parent must exist; matplotlib's configuration
and font cache go to ``<out>/.matplotlib`` for the run. At most two worker processes. A test that
examined no data is shown ``INCONCLUSIVE``, whatever it recorded. The tests' own messages are not
shown (the holdout's wording, written for real claims, would break the forbidden-word rule).
"""

from __future__ import annotations

import html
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
    beside it; the analysis's own result is not changed."""
    if not test["coverage"]:
        if test["status"] == "INCONCLUSIVE":
            return "INCONCLUSIVE"
        return f"INCONCLUSIVE (zero coverage; recorded {test['status']})"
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
    return {
        "scenario": name,
        "seed": seed,
        "injected": INJECTED[name],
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
    finally:
        for name, fn in replaced.items():
            setattr(mpl, name, fn)
        if saved is None:
            os.environ.pop(MPL_ENV, None)
        else:
            os.environ[MPL_ENV] = saved
    expected = None
    mismatches = []
    if spec is not None:
        expected = dict(spec["classes"])
        for s in scenarios:
            if expected.get(s["scenario"]) != s["class"]:
                mismatches.append(
                    f"{s['scenario']}: expected {expected.get(s['scenario'])}, got {s['class']}"
                )
    result = DemoResult(out, seed, scenarios, expected, mismatches, time.perf_counter() - start)
    (out / "report.md").write_text(render_markdown(result), encoding="utf-8", newline="\n")
    (out / "report.html").write_text(render_html(result), encoding="utf-8", newline="\n")
    return result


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


def render_html(result: DemoResult) -> str:
    e = html.escape
    parts = [
        "<!doctype html>",
        '<html lang="en"><head><meta charset="utf-8">',
        "<title>Refute demo: five synthetic scenarios</title>",
        "<style>body{font-family:sans-serif;max-width:60em;margin:2em auto;padding:0 1em}"
        "table{border-collapse:collapse}td,th{border:1px solid #ccc;padding:.2em .5em;"
        "text-align:left;vertical-align:top}img{max-width:100%}</style>",
        "</head><body>",
        "<h1>Refute demo: five synthetic scenarios</h1>",
        f"<p><strong>Exploratory: a synthetic demonstration.</strong> {e(INTRO)} "
        f"<code>method_status: {METHOD_STATUS}</code>.</p>",
        "<ul>",
        f"<li>{e(_plan_line())}</li>",
        f"<li>Seed: {result.seed}.</li>",
        f"<li>{e(_expectation_line(result))}</li>",
        "</ul>",
    ]
    for s in result.scenarios:
        expected = result.expected.get(s["scenario"]) if result.expected else None
        klass = e(s["class"]) + (f" (expected {e(expected)})" if expected is not None else "")
        parts += [
            f"<h2>{e(s['scenario'])}</h2>",
            "<ul>",
            f"<li><strong>Injected:</strong> {e(s['injected'])}.</li>",
            f"<li><strong>The search found:</strong> {e(_found_text(s['found']))}.</li>",
            "<li><strong>The tests attacked</strong> (the candidate after its refit): "
            f"{e(_found_text(s['tested']))}.</li>",
            f"<li><strong>Class:</strong> {klass}. {e(s['reason'])}</li>",
            "</ul>",
            "<table><tr><th>test</th><th>status</th><th>severity</th><th>coverage</th></tr>",
        ]
        for t in s["tests"]:
            parts.append(
                f"<tr><td>{e(t['name'])}</td><td>{e(shown_status(t))}</td>"
                f"<td>{e(t['severity'])}</td><td>{e(_coverage(t))}</td></tr>"
            )
        parts += ["</table>", f'<p><img src="{e(s["plot"])}" alt="{e(s["scenario"])}"></p>']
    parts += [
        "<hr><p>Synthetic demonstration; exploratory; <code>method_status: not_validated</code>. "
        "Not a verdict on any real star.</p>",
        "</body></html>",
        "",
    ]
    return "\n".join(parts)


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
    lines.append(f"elapsed: {result.elapsed_s:.1f} s")
    return lines
