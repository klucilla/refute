"""The four pages of ``refute demo``, rendered from ``run.json`` only (the v0.5.21 charter,
section 2; OPEN-V0521, #218 comment 7456706960, items 2 and 4).

- ``report.html`` and ``report.pt-BR.html``: per scenario, the injected truth, what the search
  found, the candidate the tests attacked, every test with its status and coverage (zero coverage
  shown ``INCONCLUSIVE``), the class with its reason and the expectation check; one figure per
  scenario, matplotlib's SVG output drawn from ``run.json``'s plot inputs, inline.
- ``animation.html`` and ``animation.pt-BR.html``: the six scenes of OPEN-V0521, item 2, for each
  of the five scenarios, with inline SVG, CSS and a short script. Without the script, every scene
  and scenario is shown, one below the other. The script only shows and hides what is already on
  the page, following the scene table embedded in it (``<script type="application/json"
  id="scene-table">``); it computes nothing. ``prefers-reduced-motion`` turns off every animation
  and the autoplay.

Every page is self-contained: no file, font, script, style sheet or URL is loaded (no ``src``, no
``href`` other than ``#``, no ``@import``, no ``url(`` other than ``url(#``). Nothing that changes
from one run to the next (time, paths) is written, so two runs at the same seed give identical
bytes. Exploratory, a synthetic demonstration: ``method_status: not_validated``; not a verdict on
any real star.
"""

from __future__ import annotations

import html
import io
import json
import re
from pathlib import Path
from typing import Any

from refute.demo.text import (
    CLASS_WORDS,
    INJECTED_TEXT,
    LANGS,
    PLAIN_NAMES,
    QUESTIONS,
    SCENARIO_NAMES,
    SCENE_KEYS,
    STATUS_GLOSS,
    T,
)

PAGE_FILES = {
    "en": ("report.html", "animation.html"),
    "pt-BR": ("report.pt-BR.html", "animation.pt-BR.html"),
}
PAGES = tuple(name for lang in LANGS for name in PAGE_FILES[lang])

# The animation's stage: the star on the left, the light-curve panel on the right (viewBox units).
STAGE_W, STAGE_H = 1000, 320
CURVE_BOX = (270.0, 40.0, 700.0, 240.0)  # x0, y0, width, height of the curve inside the panel
FOLD_BOX = (50.0, 20.0, 530.0, 180.0)  # the odd/even panel of scene 4 (viewBox 600 x 230)
# How long each scene stays on screen when the animation plays by itself (milliseconds).
DWELL_MS = (6000, 7000, 8000, 14000, 9000, 12000)

e = html.escape


# --- values from run.json, written the same way on every page -----------------------------------


def _num(value: Any, spec: str) -> str:
    return "n/a" if value is None else format(value, spec)


def found_text(found: dict[str, Any] | None, lang: str) -> str:
    t = T[lang]
    if found is None:
        return str(t["no_candidate"])
    return str(t["found_text"]).format(
        period=_num(found.get("period_days"), ".4f"),
        depth=_num(found.get("depth_ppm"), ".0f"),
        duration=_num(found.get("duration_hours"), ".2f"),
        snr=_num(found.get("snr"), ".1f"),
        n=_num(found.get("n_transits"), "d"),
    )


def shown(test: dict[str, Any], lang: str) -> str:
    """``refute.demo.shown_status`` in the page's language (the status codes stay Refute's)."""
    from refute.demo import shown_status

    if lang == "en" or test.get("coverage"):
        return shown_status(test)
    if test["status"] == "INCONCLUSIVE":
        return "INCONCLUSIVE"
    key = "no_cov" if test.get("coverage") is None else "zero_cov"
    return str(T[lang][key]).format(status=test["status"])


def coverage_text(test: dict[str, Any], lang: str) -> str:
    if test.get("coverage") is None:
        return str(T[lang]["none_declared"])
    return f"{test['coverage']} {test.get('coverage_unit') or ''}".strip()


def coverage_n(test: dict[str, Any], lang: str) -> str:
    """The coverage count alone (its unit, as the code writes it, is in the technical details)."""
    if test.get("coverage") is None:
        return str(T[lang]["none_declared"])
    return str(test["coverage"])


def coverage_short(test: dict[str, Any] | None, lang: str) -> str:
    t = T[lang]
    n = coverage_n(test, lang) if test is not None else str(t["none_declared"])
    return f"{t['cov_word']}: {n}"


def expectation_text(run: dict[str, Any], lang: str) -> str:
    """The expectation check in full (with the seeds): in the technical details."""
    t = T[lang]
    if run["expected"] is None:
        return str(t["expect_none"]).format(seed=run["seed"], fixed=run["fixed_seed"])
    if run["mismatches"]:
        return str(t["expect_bad"]).format(items="; ".join(run["mismatches"]))
    return str(t["expect_ok"]).format(fixed=run["fixed_seed"])


def expectation_short(run: dict[str, Any], lang: str) -> str:
    """The expectation check's outcome, without the seeds: on the pages themselves."""
    t = T[lang]
    if run["expected"] is None:
        return str(t["expect_none_short"])
    if run["mismatches"]:
        return str(t["expect_bad"]).format(items="; ".join(run["mismatches"]))
    return str(t["expect_ok_short"])


def plan_text(run: dict[str, Any], lang: str) -> str:
    return str(T[lang]["plan"]).format(plan=json.dumps(run["plan"]["value"], sort_keys=True))


def injected_text(s: dict[str, Any], lang: str) -> str:
    """What the scenario injects, from run.json's ``injected_values``, in the page's language; a
    record without them (a scenario the demo does not define) shows its ``injected`` text."""
    values = s.get("injected_values")
    if not values or values.get("kind") not in INJECTED_TEXT[lang]:
        return str(s["injected"])
    return str(INJECTED_TEXT[lang][values["kind"]]).format(**values)


def holdout(s: dict[str, Any]) -> dict[str, Any] | None:
    return next((t for t in s["tests"] if t["name"] == "holdout_by_year"), None)


def round_text(year: str, r: dict[str, Any], lang: str) -> str:
    """One hidden-year round: its status, and whether it read the hidden year at all."""
    t = T[lang]
    if r["read_hidden"]:
        return str(t["round_read"]).format(
            year=year, status=r["status"], with_data=_num(r.get("n_windows_with_data"), "d"),
            predicted=_num(r.get("n_predicted_transits"), "d"),
        )  # fmt: skip
    return str(t["round_unread"]).format(year=year, status=r["status"])


def rounds_text(test: dict[str, Any] | None, lang: str) -> str:
    rounds = (test or {}).get("rounds") or {}
    if not rounds:
        return str(T[lang]["no_rounds"])
    return "; ".join(round_text(year, r, lang) for year, r in sorted(rounds.items()))


def years_text(curve: dict[str, Any]) -> str:
    return ", ".join(str(y) for y in sorted({sec["year"] for sec in curve["sectors"]}))


def expected_of(run: dict[str, Any], s: dict[str, Any]) -> str | None:
    return None if run["expected"] is None else run["expected"].get(s["scenario"])


# --- the report pages -----------------------------------------------------------------------------

REPORT_CSS = (
    "body{font-family:system-ui,-apple-system,'Segoe UI',Roboto,Arial,sans-serif;max-width:62em;"
    "margin:2em auto;padding:0 1em;line-height:1.45;color:#1b1d2a}"
    "table{border-collapse:collapse;margin:.6em 0}td,th{border:1px solid #ccc;padding:.2em .5em;"
    "text-align:left;vertical-align:top}.labels{color:#555;font-size:.85em;border-left:3px solid "
    "#7cc6ff;padding-left:.6em}figure{margin:1em 0}figure svg{max-width:100%;height:auto}"
    "figcaption{font-size:.85em;color:#555}code{font-size:.95em}"
    "details.tech{border:1px solid #ccc;border-radius:8px;padding:.3em .8em;margin:.8em 0}"
    "details.tech summary{cursor:pointer;font-weight:600}"
)


def labels_line(lang: str) -> str:
    """The labels of the charter, section 4, as one short line: on every scene and section."""
    return f'<p class="labels short">{e(str(T[lang]["labels_short"]))}</p>'


def reason_lines(run: dict[str, Any], lang: str) -> list[str]:
    """Each scenario's class and its reason as the code writes it (technical details only)."""
    t = T[lang]
    line = str(t["reason_line"])
    items = "".join(
        "<li>"
        + e(line.format(scenario=x["scenario"], klass=x["class"], reason=x["reason"]))
        + "</li>"
        for x in run["scenarios"]
    )
    return [f"<p>{e(str(t['tech_reasons']))}</p>", f'<ul class="reasons">{items}</ul>']


def broke_text(s: dict[str, Any], lang: str) -> str:
    """Which tests broke (their shown status is FAIL), by plain name: read from run.json."""
    t = T[lang]
    names = [
        PLAIN_NAMES[lang].get(x["name"], x["name"])
        for x in s["tests"]
        if light_of(x, shown(x, lang).split(" ", 1)[0]) == "broke"
    ]
    if not names:
        return str(t["broke_none"])
    return str(t["broke_some"]).format(names="; ".join(f'"{n}"' for n in names))


def tech_details(run: dict[str, Any], lang: str, extra: list[str] | None = None) -> list[str]:
    """The page's one collapsed "Technical details" section (STOPA-V0521, item 1 a): where the
    values come from (run.json; names, units and reasons as the code writes them), the plan
    dictionary, the seed, the expectation check in full and each scenario's reason; closed until
    the reader opens it."""
    t = T[lang]
    return [
        '<details class="tech">',
        f"<summary>{e(str(t['tech_title']))}</summary>",
        f"<p>{e(str(t['from_run']))}</p>",
        f"<p>{e(plan_text(run, lang))}</p>",
        f"<p>{e(str(t['seed']).format(seed=run['seed']))}</p>",
        f"<p>{e(expectation_text(run, lang))}</p>",
        *reason_lines(run, lang),
        *(extra or []),
        "</details>",
    ]


def render_report(run: dict[str, Any], lang: str) -> str:
    t = T[lang]
    labels = f'<p class="labels">{e(str(t["labels"]))}</p>'
    head = t["summary_head"]
    parts = [
        "<!doctype html>",
        f'<html lang="{t["html_lang"]}"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{e(str(t['report_title']))}</title>",
        f"<style>{REPORT_CSS}</style>",
        "</head><body>",
        f"<h1>{e(str(t['report_title']))}</h1>",
        labels,
        f"<p><strong>{e(str(t['lead']))}</strong> {e(str(t['intro']))} "
        f"<code>method_status: {e(run['method_status'])}</code>.</p>",
        f"<p>{e(expectation_short(run, lang))}</p>",
        *tech_details(run, lang),
        f'<table class="summary"><tr><th>{e(head[0])}</th><th>{e(head[1])}</th>'
        f"<th>{e(head[2])}</th></tr>",
    ]
    for s in run["scenarios"]:
        expected = expected_of(run, s)
        parts.append(
            f'<tr><th scope="row">{e(s["scenario"])}</th><td>{e(s["class"])}</td>'
            f"<td>{e(expected if expected is not None else str(t['not_checked']))}</td></tr>"
        )
    parts.append("</table>")
    for k, s in enumerate(run["scenarios"]):
        parts += _report_section(run, s, k, lang)
    parts += [
        f"<h2>{e(str(t['limits_title']))}</h2>",
        labels,
        f"<p>{e(str(t['limits']))}</p>",
        "</body></html>",
        "",
    ]
    return "\n".join(parts)


def _report_section(run: dict[str, Any], s: dict[str, Any], k: int, lang: str) -> list[str]:
    t = T[lang]
    expected = expected_of(run, s)
    klass = e(s["class"]) + (
        f" ({e(str(t['expected_word']))} {e(expected)})" if expected is not None else ""
    )
    head = t["table_head"]
    parts = [
        f'<section class="scenario" id="scenario-{e(s["scenario"])}">',
        f"<h2>{e(s['scenario'])}</h2>",
        labels_line(lang),
        f"<p><em>{e(SCENARIO_NAMES[lang].get(s['scenario'], s['scenario']))}</em></p>",
        "<ul>",
        f"<li><strong>{e(str(t['injected']))}:</strong> {e(injected_text(s, lang))}.</li>",
        f"<li><strong>{e(str(t['found']))}:</strong> {e(found_text(s['found'], lang))}.</li>",
        f"<li><strong>{e(str(t['tested']))}:</strong> {e(found_text(s['tested'], lang))}.</li>",
        f"<li><strong>{e(str(t['klass']))}:</strong> {klass}. {e(broke_text(s, lang))}</li>",
        "</ul>",
        f"<table><tr><th>{e(head[0])}</th><th>{e(head[1])}</th><th>{e(head[2])}</th>"
        f"<th>{e(head[3])}</th></tr>",
    ]
    for test in s["tests"]:
        parts.append(
            f"<tr><td>{e(test['name'])}</td><td>{e(shown(test, lang))}</td>"
            f"<td>{e(test['severity'])}</td><td>{e(coverage_text(test, lang))}</td></tr>"
        )
    parts.append("</table>")
    hold = holdout(s)
    if hold is not None and hold.get("rounds"):
        parts.append(f"<p>{e(str(t['rounds']).format(rounds=rounds_text(hold, lang)))}</p>")
    if s.get("curve"):
        parts += [
            "<figure>",
            figure_svg(s, lang, f"refute-demo-{lang}-{k}-{s['scenario']}"),
            f"<figcaption>{e(str(t['figure_caption']))}</figcaption>",
            "</figure>",
        ]
    else:
        parts.append(f"<p>{e(str(t['fig_no_curve']))}</p>")
    parts.append("</section>")
    return parts


# matplotlib's settings for the report figures: its built-in defaults (style "default", so no
# matplotlibrc or setting of the caller counts), the bundled font, text kept as text, no path
# simplification (every binned point is drawn) and no document id.
FIGURE_RC = {
    "font.family": ["DejaVu Sans"],
    "svg.fonttype": "none",
    "svg.id": None,
    "path.simplify": False,
}


def sector_runs(curve: dict[str, Any]) -> list[tuple[list[float], list[float]]]:
    """The curve's points split by sector (each sector's ``x_start`` to ``x_end``), so that no
    line is drawn across the gap between two sectors."""
    runs = []
    for sec in curve["sectors"]:
        pts = [
            (x, f)
            for x, f in zip(curve["x_days"], curve["flux"], strict=True)
            if sec["x_start"] <= x <= sec["x_end"]
        ]
        if pts:
            runs.append(([x for x, _ in pts], [f for _, f in pts]))
    return runs


def figure_svg(s: dict[str, Any], lang: str, salt: str) -> str:
    """One scenario's figure from ``run.json``'s plot inputs: matplotlib's SVG output, cleaned of
    its XML header, document type, metadata and namespace declarations so that it can sit inline
    and names no URL; every element id is prefixed with ``salt`` (distinct per figure), so the ten
    figures of a page share no id. The artists carry ids the tests read back: ``curve-<k>`` per
    sector, ``dip-<k>``, ``fold-even``, ``fold-odd``, ``fold-box``."""
    import matplotlib
    import matplotlib.style
    from matplotlib.figure import Figure

    t = T[lang]
    curve, fold = s["curve"], s.get("fold")
    with (
        matplotlib.style.context("default"),
        matplotlib.rc_context({**FIGURE_RC, "svg.hashsalt": salt}),
    ):
        fig = Figure(figsize=(9, 5.6))
        top, bottom = fig.subplots(2, 1, gridspec_kw={"height_ratios": [1.0, 1.1]})
        for k, (xs, fs) in enumerate(sector_runs(curve)):
            top.plot(xs, fs, "-", lw=0.6, color="0.3", gid=f"curve-{k}")
        for k, x in enumerate(curve.get("found_dips_x") or []):
            top.axvline(x, color="tab:red", alpha=0.3, lw=0.8, gid=f"dip-{k}")
        top.set_xlabel(str(t["fig_curve_x"]))
        top.set_ylabel(str(t["fig_curve_y"]))
        top.set_title(s["scenario"], fontsize=10)
        if fold:
            bottom.plot(fold["even"]["hours"], fold["even"]["flux"], "o", ms=2.5,
                        color="#2b7bba", label=str(t["fig_even"]), gid="fold-even")  # fmt: skip
            bottom.plot(fold["odd"]["hours"], fold["odd"]["flux"], "o", ms=2.5,
                        color="#e0533f", label=str(t["fig_odd"]), gid="fold-odd")  # fmt: skip
            bottom.axhline(1.0 - fold["model_depth_ppm"] / 1e6, color="0.4", lw=0.8,
                           label=str(t["fig_box"]), gid="fold-box")  # fmt: skip
            bottom.set_xlabel(str(t["fig_fold_x"]))
            bottom.set_ylabel(str(t["fig_curve_y"]))
            bottom.legend(fontsize=8)
        else:
            bottom.set_axis_off()
            bottom.text(0.5, 0.5, str(t["fig_none"]), ha="center", va="center")
        fig.tight_layout()
        buf = io.StringIO()
        fig.savefig(buf, format="svg", metadata={"Date": None, "Creator": None})
    return clean_svg(buf.getvalue(), salt)


def clean_svg(svg: str, prefix: str) -> str:
    svg = re.sub(r"<\?xml[^>]*\?>\s*", "", svg)
    svg = re.sub(r"<!DOCTYPE[^>]*>\s*", "", svg)
    svg = re.sub(r"\s*<metadata>.*?</metadata>", "", svg, flags=re.DOTALL)
    svg = re.sub(r'\s+xmlns(:\w+)?="[^"]*"', "", svg)
    # every id, and every local reference to it, gets the figure's prefix
    ids = set(re.findall(r'\bid="([^"]+)"', svg))
    if ids:
        alt = "|".join(re.escape(i) for i in sorted(ids, key=len, reverse=True))
        svg = re.sub(rf'\bid="({alt})"', lambda m: f'id="{prefix}-{m.group(1)}"', svg)
        svg = re.sub(rf"url\(#({alt})\)", lambda m: f"url(#{prefix}-{m.group(1)})", svg)
        svg = re.sub(rf'href="#({alt})"', lambda m: f'href="#{prefix}-{m.group(1)}"', svg)
    return svg.strip()


# --- the animation pages --------------------------------------------------------------------------

ANIMATION_CSS = """
:root{--bg:#0a0d1f;--panel:#121735;--line:#262d5c;--text:#eef1ff;--soft:#a9b1e0;--star:#ffe7a8;
--held:#7cc6ff;--broke:#ff7a6b;--undecided:#c3c6dd}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);line-height:1.45;
font-family:system-ui,-apple-system,'Segoe UI',Roboto,'Helvetica Neue',Arial,sans-serif}
header,main,footer,.controls,.log{max-width:68em;margin:0 auto;padding:0 1em}
h1{margin:.8em 0 .1em}.motto{color:var(--star);margin:.2em 0 .6em}
.labels{color:var(--soft);font-size:.8em;border-left:3px solid var(--held);padding-left:.6em}
[hidden]{display:none!important}
.controls:not([hidden]){display:flex;flex-wrap:wrap;gap:.6em;align-items:center;margin-top:.6em}
.controls fieldset{border:1px solid var(--line);border-radius:10px;padding:.3em .6em}
.controls label{margin-right:.6em;white-space:nowrap}
button{background:var(--panel);color:var(--text);border:1px solid var(--soft);border-radius:8px;
padding:.35em .8em;font:inherit;cursor:pointer}
:focus-visible{outline:3px solid var(--star);outline-offset:2px}
.bar{flex:1 1 10em;height:.5em;background:var(--line);border-radius:4px;overflow:hidden}
.bar span{display:block;height:100%;width:0;background:var(--star)}
.scene{border:1px solid var(--line);background:var(--panel);border-radius:14px;
padding:.8em 1.1em;margin:1em 0}
.scene h2{margin:.2em 0}.sc h3{margin:.6em 0 .2em;color:var(--soft);font-size:1em}
.story{font-size:1.25em;margin:.4em 0}.real{color:var(--soft)}
svg.stage,svg.fold{width:100%;height:auto;display:block}svg.fold{max-width:36em}
svg text{fill:var(--text);font-family:inherit}
.tests{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(15em,1fr));
gap:.6em}
.shield{border:2px solid var(--undecided);border-radius:12px;padding:.5em .7em;background:#0e1230;
color:var(--undecided)}
.shield.lit-held{border-color:var(--held);color:var(--held)}
.shield.lit-broke{border-color:var(--broke);color:var(--broke)}
.shield.lit-not_run{border-style:dashed}
.shield .top{display:flex;align-items:center;gap:.5em}
.shield .badge{width:44px;height:44px;flex:none}
.shield .plain{color:var(--text);font-size:1.1em;font-weight:700}
.shield .light{font-weight:800;text-transform:uppercase;letter-spacing:.05em;margin:.2em 0}
.shield .question{color:var(--text);font-size:.9em}
.shield .small{color:var(--soft);font-size:.78em;margin-top:.3em}
.shield .name{font-family:ui-monospace,Consolas,monospace}
.figs{display:flex;align-items:center;gap:1.2em;flex-wrap:wrap}
.vault{display:flex;align-items:center;gap:.8em;margin:.4em 0}
.robot{display:flex;align-items:center;gap:.8em;flex-wrap:wrap}
.labels.short{font-size:.75em}
.stamp-code{color:var(--soft);font-size:.8em}
details.tech{border:1px solid var(--line);border-radius:10px;padding:.4em .9em;margin:1em 0}
details.tech summary{cursor:pointer;font-weight:700}
.card{display:inline-block;border:2px dashed var(--star);border-radius:12px;padding:.6em .9em;
margin:.4em 0;background:#0e1230}
.stamp{display:inline-block;border:4px solid var(--held);color:var(--held);border-radius:10px;
padding:.2em .7em;font-size:1.8em;font-weight:800;letter-spacing:.06em;transform:rotate(-6deg);
margin:.4em 0}
.stamp.c-REFUTED{border-color:var(--broke);color:var(--broke)}
.stamp.c-INCONCLUSIVE,.stamp.c-WEAKENED{border-color:var(--undecided);color:var(--undecided)}
table.side{border-collapse:collapse;margin:.6em 0}
table.side td,table.side th{border:1px solid var(--line);padding:.25em .6em;text-align:left}
.limits{border:2px solid var(--soft);border-radius:12px;padding:.6em .9em;margin:.6em 0}
.log ol{padding-left:1.4em;color:var(--soft);font-size:.9em}
.log li.now{color:var(--star);font-weight:600}
.dip{stroke:var(--broke);stroke-width:2;opacity:.75}
.curve{fill:none;stroke:var(--star);stroke-width:1.2}
.curtain{fill:#5b3c99;transform-box:fill-box;transform-origin:right center}
.curtain.read{opacity:0}
.curtain.shut{opacity:.55;stroke:var(--undecided);stroke-width:2;stroke-dasharray:6 5}
.frame{fill:none;stroke:var(--soft);stroke-width:1.5;opacity:.7}
@keyframes rise{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
@keyframes open{from{opacity:.55;transform:scaleX(1)}to{opacity:.55;transform:scaleX(0)}}
@keyframes orbit{to{transform:rotate(360deg)}}
@keyframes twinkle{50%{opacity:.35}}
@keyframes light{from{border-color:var(--line);color:var(--line);box-shadow:none}
60%{box-shadow:0 0 14px currentColor}to{box-shadow:none}}
.js .scene.on .appear{animation:rise .7s ease-out both}
.js .scene.on .shield.appear{animation:rise .7s ease-out both,light 1.2s ease-out both}
.js .scene.on .draw{stroke-dasharray:1;animation:draw 3.5s linear both}
.js .scene.on .curtain.read{animation:open 2.4s ease-in-out 1.4s both}
.js .scene.on .glow{animation:twinkle 3s ease-in-out infinite}
.js .scene.on .orbit{transform-box:view-box;transform-origin:60px 60px;
animation:orbit 4s linear infinite}
.js .scene:not(.on){display:none}
.js [data-scenario]:not(.on){display:none}
.still *,.still *::before,.still *::after{animation:none!important}
@media (prefers-reduced-motion: reduce){*,*::before,*::after{animation:none!important;
transition:none!important}}
""".strip()

ANIMATION_JS = """
(function(){
var d=document,root=d.documentElement,controls=d.getElementById('controls');
try{
var table=JSON.parse(d.getElementById('scene-table').textContent);
var mq=window.matchMedia?window.matchMedia('(prefers-reduced-motion: reduce)'):null;
function reduced(){return !!(mq&&mq.matches);}
var scenes=[].slice.call(d.querySelectorAll('.scene'));
var pause=d.getElementById('b-pause'),nextB=d.getElementById('b-next');
var bar=d.getElementById('bar-fill'),prog=d.getElementById('prog');
var st={scene:table.order[0],sc:table.scenarios[0],playing:!reduced(),timer:null};
function each(sel,fn){[].forEach.call(d.querySelectorAll(sel),fn);}
function key(v){return String(v);}
function show(){
 var i=table.order.indexOf(st.scene),nxt=table.next[key(st.scene)];
 scenes.forEach(function(s){s.classList.toggle('on',s.getAttribute('data-scene')===key(st.scene));});
 each('[data-scenario]',function(el){
  el.classList.toggle('on',el.getAttribute('data-scenario')===st.sc);});
 each('.log li',function(li){
  li.classList.toggle('now',li.getAttribute('data-scene')===key(st.scene));});
 bar.style.width=(100*(i+1)/table.order.length)+'%';
 prog.textContent=table.labels.progress.replace('{i}',key(i+1));
 root.classList.toggle('still',!st.playing);
 pause.textContent=st.playing?table.labels.pause:table.labels.resume;
 var focused=(d.activeElement===nextB);
 nextB.disabled=(nxt===null);
 if(nextB.disabled&&focused){pause.focus();}
 clearTimeout(st.timer);st.timer=null;
 if(st.playing){st.timer=setTimeout(nxt===null?stop:advance,table.dwell_ms[i]);}
}
function stop(){st.playing=false;show();}
function advance(){var n=table.next[key(st.scene)];if(n!==null){st.scene=n;}show();}
function restart(play){st.scene=table.restart_to;st.playing=play;show();}
pause.addEventListener('click',function(){
 if(st.playing){stop();}
 else if(table.next[key(st.scene)]===null){restart(true);}
 else{st.playing=true;show();}});
nextB.addEventListener('click',function(){st.playing=false;advance();});
d.getElementById('b-restart').addEventListener('click',function(){restart(!reduced());});
each('input[name=scenario]',function(r){r.addEventListener('change',function(){
 st.sc=r.value;restart(!reduced());});});
function onMotion(){if(reduced()){stop();}}
if(mq){if(mq.addEventListener){mq.addEventListener('change',onMotion);}
 else if(mq.addListener){mq.addListener(onMotion);}}
show();
root.classList.add('js');
controls.hidden=false;
}catch(err){root.classList.remove('js');root.classList.remove('still');controls.hidden=true;}
})();
""".strip()


def _scale(values: list[float], lo: float, hi: float, a: float, b: float) -> list[float]:
    """Map ``values`` from [lo, hi] linearly onto [a, b] (the middle when lo == hi)."""
    if hi == lo:
        return [(a + b) / 2.0 for _ in values]
    return [a + (v - lo) / (hi - lo) * (b - a) for v in values]


def _points(xs: list[float], ys: list[float]) -> str:
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys, strict=True))


def curve_points(curve: dict[str, Any]) -> list[str]:
    """The curve's polylines in the stage, one per sector (no line across a gap): x from [min,
    max] of ``x_days`` onto the box's width, y from [min, max] of ``flux`` onto its height
    (brighter is higher)."""
    x0, y0, w, h = CURVE_BOX
    xd, fl = curve["x_days"], curve["flux"]
    return [
        _points(_scale(xs, min(xd), max(xd), x0, x0 + w), _scale(fs, min(fl), max(fl), y0 + h, y0))
        for xs, fs in sector_runs(curve)
    ]


def _x_of(curve: dict[str, Any], values: list[float]) -> list[float]:
    x0, _, w, _ = CURVE_BOX
    xd = curve["x_days"]
    return _scale(values, min(xd), max(xd), x0, x0 + w)


def _stage(s: dict[str, Any], scene: str, lang: str) -> str:
    """The stage of scenes 1, 2 and 5: the star and the run's curve, with the dips (2) or the
    curtains over each hidden year (5)."""
    t = T[lang]
    curve = s["curve"]
    x0, y0, w, h = CURVE_BOX
    out = [
        f'<svg class="stage" viewBox="0 0 {STAGE_W} {STAGE_H}" role="img" '
        f'aria-label="{e(s["scenario"])}">',
        '<circle class="glow" cx="130" cy="160" r="92" fill="#ffe7a8" opacity="0.18"/>',
        '<circle cx="130" cy="160" r="64" fill="#ffe7a8"/>',
        f'<rect x="{x0 - 10:.0f}" y="{y0 - 20:.0f}" width="{w + 20:.0f}" height="{h + 40:.0f}" '
        'rx="12" fill="#121735" stroke="#262d5c"/>',
        *(
            f'<polyline class="curve draw" pathLength="1" data-series="curve" '
            f'data-sector="{k}" points="{pts}"/>'
            for k, pts in enumerate(curve_points(curve))
        ),
    ]
    if scene == "dims":
        lo, hi = min(curve["x_days"]), max(curve["x_days"])
        for x in _x_of(curve, [v for v in curve.get("found_dips_x") or [] if lo <= v <= hi]):
            out.append(
                f'<line class="dip appear" x1="{x:.1f}" y1="{y0:.1f}" x2="{x:.1f}" '
                f'y2="{y0 + h:.1f}"/>'
            )
    if scene == "curtain":
        rounds = (holdout(s) or {}).get("rounds") or {}
        for year in sorted({sec["year"] for sec in curve["sectors"]}):
            secs = [sec for sec in curve["sectors"] if sec["year"] == year]
            a, b = _x_of(curve, [min(x["x_start"] for x in secs), max(x["x_end"] for x in secs)])
            a, b = max(a, x0), min(b, x0 + w)
            r = rounds.get(str(year))
            # a curtain opens only over a year its round read (still, it is shown open); a round
            # that stopped before reading leaves its year behind a closed curtain, dashed edge
            state = "read" if r and r["read_hidden"] else "shut"
            out.append(
                f'<rect class="frame" x="{a:.1f}" y="{y0:.1f}" width="{max(b - a, 1.0):.1f}" '
                f'height="{h:.1f}"/>'
            )
            out.append(
                f'<rect class="curtain {state}" data-year="{year}" x="{a:.1f}" y="{y0:.1f}" '
                f'width="{max(b - a, 1.0):.1f}" height="{h:.1f}"/>'
            )
            if r is not None:
                label = str(t["hidden_year"]).format(year=year, status=r["status"])
                out.append(
                    f'<text class="appear" x="{(a + b) / 2:.1f}" y="{y0 + h + 18:.1f}" '
                    f'text-anchor="middle" font-size="15">{e(label)}</text>'
                )
    out.append("</svg>")
    return "".join(out)


def _fold_svg(s: dict[str, Any], lang: str) -> str:
    fold = s["fold"]
    x0, y0, w, h = FOLD_BOX
    half = fold["window_hours"]
    flux = fold["even"]["flux"] + fold["odd"]["flux"]
    lo, hi = min(flux), max(flux)
    out = [
        '<svg class="fold" viewBox="0 0 600 230" role="img" aria-label="odd_even">',
        f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="#0e1230" stroke="#262d5c"/>',
    ]
    for part, color in (("even", "#7cc6ff"), ("odd", "#ff7a6b")):
        xs = _scale(fold[part]["hours"], -half, half, x0, x0 + w)
        ys = _scale(fold[part]["flux"], lo, hi, y0 + h, y0)
        out.append(
            f'<polyline fill="none" stroke="{color}" stroke-width="2" data-series="{part}" '
            f'points="{_points(xs, ys)}"/>'
        )
    out.append(
        f'<text x="{x0}" y="{y0 + h + 22}" font-size="14">{e(str(T[lang]["fig_even"]))} · '
        f"{e(str(T[lang]['fig_odd']))}</text></svg>"
    )
    return "".join(out)


def fold_status(s: dict[str, Any], lang: str) -> str | None:
    """``odd_even``'s shown status (zero coverage shown INCONCLUSIVE), or None if absent."""
    test = next((x for x in s["tests"] if x["name"] == "odd_even"), None)
    return None if test is None else shown(test, lang).split(" ", 1)[0]


def fold_text(s: dict[str, Any], lang: str) -> str:
    """What the odd/even panel may say, from ``odd_even``'s status only: agreement within the
    limit (PASS), a difference beyond it with two stars as one possible cause (FAIL), or no
    decision."""
    t = T[lang]
    code = fold_status(s, lang)
    if code is None:
        return ""
    if code in ("PASS", "FAIL"):
        return str(t[f"fold_{code}"])
    return str(t["fold_other"]).format(status=code)


TWO_STARS = (
    '<svg viewBox="0 0 120 120" width="120" height="120" aria-hidden="true">'
    '<g class="orbit"><circle cx="38" cy="60" r="20" fill="#7cc6ff"/>'
    '<circle cx="86" cy="60" r="14" fill="#ff7a6b"/></g></svg>'
)
ROBOT = (
    '<svg viewBox="0 0 140 150" width="140" height="150" aria-hidden="true">'
    '<line x1="70" y1="8" x2="70" y2="28" stroke="#a9b1e0" stroke-width="3"/>'
    '<circle cx="70" cy="8" r="6" fill="#ffe7a8"/>'
    '<rect x="25" y="28" width="90" height="64" rx="16" fill="#262d5c" stroke="#a9b1e0"/>'
    '<circle cx="52" cy="58" r="9" fill="#7cc6ff"/><circle cx="88" cy="58" r="9" fill="#7cc6ff"/>'
    '<rect x="45" y="98" width="50" height="40" rx="8" fill="#262d5c" stroke="#a9b1e0"/></svg>'
)
# The vault of scene 3, open and empty: this run locks nothing (no padlock, no hash is drawn).
VAULT = (
    '<svg viewBox="0 0 170 130" width="170" height="130" aria-hidden="true">'
    '<rect x="10" y="15" width="100" height="100" rx="8" fill="#262d5c" stroke="#a9b1e0" '
    'stroke-width="3"/>'
    '<rect x="22" y="27" width="76" height="76" rx="4" fill="#0a0d1f"/>'
    '<path d="M110 15 L160 30 L160 100 L110 115 Z" fill="#1a2048" stroke="#a9b1e0" '
    'stroke-width="3"/>'
    '<circle cx="138" cy="65" r="9" fill="none" stroke="#a9b1e0" stroke-width="3"/></svg>'
)
# One small drawing per test, inside its shield (stroke in the shield's colour).
SHIELD_PATH = "M22 2 L40 9 V22 C40 33 31 40 22 42 C13 40 4 33 4 22 V9 Z"
ICONS = {
    "snr": '<path d="M11 24 L14 17 L17 28 L20 14 L23 27 L26 18 L29 25 L32 21" fill="none"/>',
    "odd_even": '<circle cx="17" cy="22" r="5"/><circle cx="28" cy="22" r="3.5"/>',
    "secondary_eclipse": '<circle cx="22" cy="22" r="8" fill="none"/>'
    '<path d="M22 14 A8 8 0 0 1 22 30 Z"/>',
    "plausibility": '<rect x="11" y="18" width="22" height="8" fill="none"/>'
    '<path d="M15 18 V22 M19 18 V24 M23 18 V22 M27 18 V24" fill="none"/>',
    "centroid_shift": '<circle cx="22" cy="22" r="7" fill="none"/>'
    '<path d="M22 11 V33 M11 22 H33" fill="none"/>',
    "aperture_depth": '<rect x="13" y="13" width="18" height="18" fill="none"/>'
    '<rect x="18" y="18" width="8" height="8" fill="none"/>',
    "nearby_contamination": '<circle cx="18" cy="24" r="5"/>'
    '<path d="M29 13 L30.5 17 L34 17.5 L31.5 20 L32 23.5 L29 22 L26 23.5 L26.5 20 L24 17.5 '
    'L27.5 17 Z"/>',
    "period_alias": '<path d="M10 22 C14 12 18 12 22 22 C26 32 30 32 34 22" fill="none"/>',
    "systematics": '<rect x="11" y="16" width="22" height="15" rx="3" fill="none"/>'
    '<circle cx="22" cy="23.5" r="4.5" fill="none"/><rect x="15" y="13" width="6" height="3"/>',
    "holdout_by_year": '<rect x="12" y="12" width="20" height="20" fill="none"/>'
    '<path d="M17 12 V32 M22 12 V32 M27 12 V32" fill="none"/>',
}
ICON_DEFAULT = '<circle cx="22" cy="22" r="8" fill="none"/>'


def shield_badge(name: str) -> str:
    """The shield-shaped badge with the test's own drawing; its colour is the shield's."""
    icon = ICONS.get(name, ICON_DEFAULT)
    return (
        '<svg class="badge" viewBox="0 0 44 44" aria-hidden="true">'
        f'<path d="{SHIELD_PATH}" fill="none" stroke="currentColor" stroke-width="2.5"/>'
        f'<g fill="currentColor" stroke="currentColor" stroke-width="1.8">{icon}</g></svg>'
    )


def light_of(test: dict[str, Any], code: str) -> str:
    """What a shield lights up with: ``held`` (PASS), ``broke`` (FAIL), ``not_run`` (a test the
    code did not run) or ``undecided`` (INCONCLUSIVE, zero or no declared coverage included)."""
    if not test.get("ran", True):
        return "not_run"
    return {"PASS": "held", "FAIL": "broke"}.get(code, "undecided")


def shield(test: dict[str, Any], i: int, lang: str) -> str:
    """One test of scene 4: first its plain-language name, drawing and what it lit up with; then
    its question; the code name, status (with its gloss), coverage and severity in smaller text."""
    t = T[lang]
    status = shown(test, lang)
    code = status.split(" ", 1)[0]
    if not test.get("ran", True):
        answer = t["not_run"]
    elif code == "INCONCLUSIVE" and test.get("coverage") is None:
        answer = t["undecided_none"]
    elif code == "INCONCLUSIVE" and not test.get("coverage"):
        answer = t["undecided_zero"]
    else:
        answer = STATUS_GLOSS[lang].get(code, code)
    lit = light_of(test, code)
    name = test["name"]
    return (
        f'<li class="shield appear st-{e(code)} lit-{lit}" '
        f'style="animation-delay:{0.6 + 1.1 * i:.1f}s">'
        f'<div class="top">{shield_badge(name)}'
        f'<span class="plain">{e(PLAIN_NAMES[lang].get(name, name))}</span></div>'
        f'<div class="light">{e(str(t["light"][lit]))}</div>'  # type: ignore[index]
        f'<div class="question">{e(QUESTIONS[lang].get(name, name))}</div>'
        f'<div class="small"><span class="name">{e(name)}</span> · '
        f'<span class="verdict">{e(status)} · {e(str(answer))}</span> · '
        f"{e(coverage_short(test, lang))} · {e(test['severity'])}</div></li>"
    )


def _scene_block(run: dict[str, Any], s: dict[str, Any], scene: str, lang: str) -> list[str]:
    t = T[lang]
    sc = e(s["scenario"])
    out = [
        f'<div class="sc" data-scenario="{sc}">',
        f"<h3>{sc}: {e(SCENARIO_NAMES[lang].get(s['scenario'], s['scenario']))}</h3>",
    ]
    curve = s.get("curve")
    wh = f"<strong>{e(str(t['what_happens']))}</strong> "
    if scene == "star":
        if curve:
            out.append(_stage(s, scene, lang))
            real = str(t["star_real"]).format(
                injected=injected_text(s, lang), n=curve["n_cadences"],
                k=len(curve["sectors"]), years=years_text(curve),
            )  # fmt: skip
        else:
            real = str(t["fig_no_curve"])
        out += [
            f'<p class="story">{e(str(t["star_story"]))}</p>',
            f'<p class="real">{wh}{e(real)}</p>',
        ]
    elif scene == "dims":
        if curve:
            out.append(_stage(s, scene, lang))
        if s["found"] is None:
            story, real = t["dims_story_none"], t["dims_real_none"]
        else:
            story = t["dims_story_found"]
            real = str(t["dims_real_found"]).format(found=found_text(s["found"], lang))
        out += [f'<p class="story">{e(str(story))}</p>', f'<p class="real">{wh}{e(str(real))}</p>']
    elif scene == "guess":
        card = found_text(s["tested"], lang) if s["tested"] is not None else str(t["card_empty"])
        real = (
            str(t["guess_real_found"]).format(tested=found_text(s["tested"], lang))
            if s["tested"] is not None
            else str(t["guess_real_none"])
        )
        out += [
            '<div class="appear figs">',
            f'<div class="robot">{ROBOT}<p><strong>{e(str(t["robot_label"]))}</strong><br>'
            f"<small>{e(str(t['robot_sub']))}</small></p></div>",
            f'<div class="card"><strong>{e(str(t["card_title"]))}</strong><br>{e(card)}</div>',
            f'<div class="vault">{VAULT}<p><strong>{e(str(t["vault_label"]))}</strong><br>'
            f"<small>{e(str(t['vault_sub']))}</small></p></div>",
            "</div>",
            f'<p class="story">{e(str(t["guess_story"]))}</p>',
            f'<p class="real">{wh}{e(real)}</p>',
        ]
    elif scene == "tests":
        out += [
            f'<p class="story">{e(str(t["tests_story"]))}</p>',
            f'<p class="real">{wh}{e(str(t["tests_real"]))}</p>',
            '<ol class="tests">',
        ]
        out += [shield(test, i, lang) for i, test in enumerate(s["tests"])]
        out.append("</ol>")
        if s.get("fold"):
            out += [
                '<div class="appear">',
                TWO_STARS if fold_status(s, lang) == "FAIL" else "",
                _fold_svg(s, lang),
                f'<p class="real">{e(str(t["fold_caption"]))} {e(fold_text(s, lang))}</p>',
                "</div>",
            ]
    elif scene == "curtain":
        hold = holdout(s)
        if curve:
            out.append(_stage(s, scene, lang))
        status = shown(hold, lang) if hold else "INCONCLUSIVE"
        code = status.split(" ", 1)[0]
        outcome = {"PASS": t["curtain_pass"], "FAIL": t["curtain_fail"]}.get(
            code, t["curtain_undecided"]
        )
        cov = coverage_short(hold, lang)
        real = str(t["curtain_real"]).format(status=status, coverage=cov)
        out += [
            f'<p class="story">{e(str(t["curtain_story"]))}</p>',
            f'<p class="story appear" style="animation-delay:3.9s">{e(str(outcome))}</p>',
            f'<p class="real">{wh}{e(real)} {e(rounds_text(hold, lang))}.</p>',
        ]
    elif scene == "seal":
        klass = s["class"]
        expected = expected_of(run, s)
        if expected is None:
            check = str(t["seal_unchecked"])
        else:
            verdict = t["seal_match"] if expected == klass else t["seal_mismatch"]
            check = str(t["seal_expected"]).format(expected=expected, verdict=verdict)
        story = t["seal_story"].get(klass, klass)  # type: ignore[union-attr]
        word = CLASS_WORDS[lang].get(klass, klass)
        out += [
            f'<div class="stamp appear c-{e(klass)}">{e(word)}</div>',
            *(
                [f'<p class="stamp-code">{e(str(t["seal_code"]).format(klass=klass))}</p>']
                if t["seal_code"]
                else []
            ),
            f'<p class="story">{e(str(story))}</p>',
            f'<p class="real">{wh}{e(str(t["seal_real"]))} {e(broke_text(s, lang))} {e(check)}</p>',
        ]
    out.append("</div>")
    return out


def _seal_common(run: dict[str, Any], lang: str) -> list[str]:
    t = T[lang]
    head = t["side_head"]
    out = [
        f"<h3>{e(str(t['side_title']))}</h3>",
        f'<table class="side"><tr><th>{e(head[0])}</th><th>{e(head[1])}</th><th>{e(head[2])}</th>'
        f"<th>{e(head[3])}</th></tr>",
    ]
    for s in run["scenarios"]:
        expected = expected_of(run, s)
        if expected is None:
            check = str(t["seal_unchecked"])
        else:
            check = str(t["seal_match"] if expected == s["class"] else t["seal_mismatch"])
        out.append(
            f'<tr><th scope="row">{e(s["scenario"])}</th><td>{e(s["class"])}</td>'
            f"<td>{e(expected if expected is not None else str(t['not_checked']))}</td>"
            f"<td>{e(check)}</td></tr>"
        )
    out += [
        "</table>",
        f"<p>{e(expectation_short(run, lang))}</p>",
        f'<div class="limits"><strong>{e(str(t["limits_title"]))}</strong>'
        f"<p>{e(str(t['limits']))}</p></div>",
    ]
    return out


def _events(run: dict[str, Any], s: dict[str, Any], lang: str) -> list[str]:
    t = T[lang]
    curve = s.get("curve")
    out = [f'<ol data-scenario="{e(s["scenario"])}">']
    if curve:
        data = str(t["ev_data"]).format(
            n=curve["n_cadences"], k=len(curve["sectors"]), years=years_text(curve)
        )
        out.append(f'<li data-scene="1">{e(data)}</li>')
    search = str(t["ev_search"]).format(found=found_text(s["found"], lang))
    guess = str(t["ev_guess"]).format(tested=found_text(s["tested"], lang))
    out.append(f'<li data-scene="2">{e(search)}</li>')
    out.append(f'<li data-scene="3">{e(guess)}</li>')
    for test in s["tests"]:
        line = str(t["ev_test"]).format(
            name=test["name"], status=shown(test, lang), coverage=coverage_text(test, lang)
        )
        if not test.get("ran", True):
            line += f"; {t['not_run']}"
        out.append(f'<li data-scene="4">{e(line)}</li>')
    hold = holdout(s)
    curtain = str(t["ev_curtain"]).format(
        status=shown(hold, lang) if hold else "INCONCLUSIVE", rounds=rounds_text(hold, lang)
    )
    out.append(f'<li data-scene="5">{e(curtain)}</li>')
    expected = expected_of(run, s)
    tail = f" ({t['expected_word']} {expected})" if expected is not None else ""
    out.append(
        f'<li data-scene="6">{e(str(t["ev_seal"]).format(klass=s["class"], expected=tail))}</li>'
    )
    out.append("</ol>")
    return out


def scene_table(run: dict[str, Any], lang: str) -> dict[str, Any]:
    """What the script follows: the scene order (1 to 6), each scene's next one (none after the
    last), where Restart goes (and Continue on the last scene), how long each scene stays when
    playing by itself, the scenarios in run.json's order, and the controls' words."""
    c = T[lang]["controls"]
    order = list(range(1, len(SCENE_KEYS) + 1))
    return {
        "order": order,
        "next": {
            str(n): (order[k + 1] if k + 1 < len(order) else None) for k, n in enumerate(order)
        },
        "keys": list(SCENE_KEYS),
        "restart_to": 1,
        "dwell_ms": list(DWELL_MS),
        "scenarios": [s["scenario"] for s in run["scenarios"]],
        "labels": {k: c[k] for k in ("pause", "resume", "progress")},  # type: ignore[index]
        "autoplay": "unless prefers-reduced-motion",
    }


def render_animation(run: dict[str, Any], lang: str) -> str:
    t = T[lang]
    c = t["controls"]
    labels = f'<p class="labels">{e(str(t["labels"]))}</p>'
    first = run["scenarios"][0]["scenario"] if run["scenarios"] else ""
    radios = "".join(
        f'<label><input type="radio" name="scenario" value="{e(s["scenario"])}"'
        f"{' checked' if s['scenario'] == first else ''}> {e(s['scenario'])}</label>"
        for s in run["scenarios"]
    )
    parts = [
        "<!doctype html>",
        f'<html lang="{t["html_lang"]}"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{e(str(t['animation_title']))}</title>",
        f"<style>{ANIMATION_CSS}</style>",
        "</head><body>",
        "<header>",
        f"<h1>{e(str(t['animation_title']))}</h1>",
        f'<p class="motto">{e(str(t["motto"]))}</p>',
        labels,
        f"<noscript><p>{e(str(t['noscript']))}</p></noscript>",
        "</header>",
        '<div class="controls" id="controls" hidden>',
        f"<fieldset><legend>{e(c['scenario'])}</legend>{radios}</fieldset>",  # type: ignore[index]
        f'<button type="button" id="b-pause">{e(c["pause"])}</button>',  # type: ignore[index]
        f'<button type="button" id="b-next">{e(c["next"])}</button>',  # type: ignore[index]
        f'<button type="button" id="b-restart">{e(c["restart"])}</button>',  # type: ignore[index]
        '<div class="bar"><span id="bar-fill"></span></div>',
        '<span id="prog" aria-live="polite"></span>',
        "</div>",
        "<main>",
    ]
    for n, key in enumerate(SCENE_KEYS, start=1):
        parts += [
            f'<section class="scene" id="scene-{n}" data-scene="{n}" data-key="{key}">',
            f"<h2>{e(str(t['scene_title'][key]))}</h2>",  # type: ignore[index]
            labels_line(lang),
        ]
        for s in run["scenarios"]:
            parts += _scene_block(run, s, key, lang)
        if key == "seal":
            parts += _seal_common(run, lang)
        parts.append("</section>")
    log = [f"<h2>{e(str(t['events']))}</h2>", labels_line(lang)]
    for s in run["scenarios"]:
        log += _events(run, s, lang)
    table = json.dumps(scene_table(run, lang), sort_keys=True, ensure_ascii=True)
    parts += [
        "</main>",
        '<aside class="log">',
        *tech_details(run, lang, extra=log),
        "</aside>",
        f"<footer>{labels}</footer>",
        f'<script type="application/json" id="scene-table">{table.replace("</", "<\\/")}</script>',
        f"<script>{ANIMATION_JS}</script>",
        "</body></html>",
        "",
    ]
    return "\n".join(parts)


def write_pages(out: Path, run: dict[str, Any]) -> list[str]:
    """Write the four pages under ``out`` from ``run`` (``run.json`` as loaded). Returns their
    names."""
    for lang in LANGS:
        report, animation = PAGE_FILES[lang]
        (out / report).write_text(render_report(run, lang), encoding="utf-8", newline="\n")
        (out / animation).write_text(render_animation(run, lang), encoding="utf-8", newline="\n")
    return list(PAGES)
