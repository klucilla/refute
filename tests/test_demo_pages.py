"""The pages of ``refute demo`` (the v0.5.21 charter, sections 2, 4 and 7, criteria 1 and 2;
OPEN-V0521, #218 comment 7456706960, items 2 and 4): ``run.json`` written once, and
``report.html``, ``animation.html``, ``report.pt-BR.html`` and ``animation.pt-BR.html`` rendered
from it alone, self-contained, with the labels on every scene and section, every value and every
drawn coordinate equal to ``run.json`` (also for a record whose values were changed on purpose),
the forbidden words absent, the six scenes in order, the script-free fallback, and identical bytes
from two runs at the default seed, the second one under different matplotlib settings.

No test here executes the animation's script (that would need a JavaScript engine, which the
project does not depend on): the transitions are checked through the scene table the script
follows (each scene's next one, where Restart goes) and the markup it toggles. The suite runs
with ``--disable-socket``; the demo runs here in this process and in two workers.
"""

from __future__ import annotations

import copy
import html
import json
import math
import pathlib
import re
from html.parser import HTMLParser

import pytest

import refute.demo as demo
from refute.demo import pages
from refute.demo.text import CLASS_WORDS, INJECTED_TEXT, PLAIN_NAMES, QUESTIONS

EN_PAGES = ("report.html", "animation.html")
PT_PAGES = ("report.pt-BR.html", "animation.pt-BR.html")
ALL_PAGES = EN_PAGES + PT_PAGES
LABELS = {
    "en": (
        "synthetic demonstration", "exploratory", "method_status: not_validated",
        "not a verdict on any real star", "fast_plan_dict()",
    ),
    "pt-BR": (
        "demonstração sintética", "exploratório", "method_status: not_validated",
        "não é um veredito sobre nenhuma estrela real", "fast_plan_dict()",
    ),
}  # fmt: skip
# the same labels in the short line on every scene and section (charter, section 4)
SHORT_LABELS = {
    "en": ("synthetic", "exploratory", "method_status: not_validated",
           "not a verdict on any real star", "fast_plan_dict()", "not a v0.5-line battery"),
    "pt-BR": ("sintético", "exploratório", "method_status: not_validated",
              "não é um veredito sobre nenhuma estrela real", "fast_plan_dict()",
              "não uma bateria da linha v0.5"),
}  # fmt: skip
LANG_OF = {"report.html": "en", "animation.html": "en", "report.pt-BR.html": "pt-BR",
           "animation.pt-BR.html": "pt-BR"}  # fmt: skip
SCENE_IDS = ("star", "dims", "guess", "tests", "curtain", "seal")
# matplotlib settings a caller might have; the report figures must not depend on them
CALLER_RC = {"svg.id": "caller", "svg.hashsalt": "caller", "font.size": 17.0,
             "font.family": ["serif"], "path.simplify": True, "lines.linewidth": 3.0,
             "axes.facecolor": "#eeeeee"}  # fmt: skip


@pytest.fixture(scope="module")
def runs(tmp_path_factory):
    """The real demo at the default seed, twice: in this process, counting every file write, then
    with two workers under a caller's different matplotlib settings."""
    import matplotlib

    base = tmp_path_factory.mktemp("pages")
    writes: dict[str, int] = {}
    original = pathlib.Path.write_text

    def counting(self, *args, **kwargs):
        writes[self.name] = writes.get(self.name, 0) + 1
        return original(self, *args, **kwargs)

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(pathlib.Path, "write_text", counting)
        first = demo.run_demo(base / "a", workers=1)
    with matplotlib.rc_context(CALLER_RC):
        second = demo.run_demo(base / "b", workers=2)
    return first, second, writes


def _read(result, name: str) -> str:
    return (result.out / name).read_text(encoding="utf-8")


def _run(result) -> dict:
    return json.loads(_read(result, demo.RUN_FILE))


# --- criterion 1 and 2: nothing external --------------------------------------------------------

LOADING_ATTRS = {"src", "srcset", "poster", "action", "formaction", "background", "data", "ping"}


class _Refs(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.bad: list[str] = []
        self.tags: set[str] = set()

    def handle_starttag(self, tag, attrs):
        self.tags.add(tag)
        for name, value in attrs:
            value = (value or "").strip()
            if name in LOADING_ATTRS and not (name == "src" and value.startswith("data:")):
                self.bad.append(f"<{tag} {name}={value!r}>")
            if name.endswith("href") and not value.startswith("#"):
                self.bad.append(f"<{tag} {name}={value!r}>")

    handle_startendtag = handle_starttag


def _external(page: str) -> list[str]:
    parser = _Refs()
    parser.feed(page)
    bad = list(parser.bad)
    bad += [f"<{t}>" for t in ("link", "iframe", "object", "embed", "img", "source", "base")
            if t in parser.tags]  # fmt: skip
    bad += re.findall(r"@import[^;]*", page, re.I)
    bad += re.findall(r"url\(\s*(?![\"']?#)[^)]*\)", page, re.I)
    bad += re.findall(r"image-set\(", page, re.I)
    bad += re.findall(r"(?:https?:)?//[a-z0-9.-]+\.[a-z]{2,}", page, re.I)
    return bad


@pytest.mark.parametrize("name", ALL_PAGES)
def test_no_page_loads_anything(runs, name):
    first, _, _ = runs
    assert _external(_read(first, name)) == []


def test_the_external_resource_check_catches_each_kind():
    for bad in ('<img src="a.png">', '<a href="https://x.org">x</a>', '<link href="s.css">',
                "<style>@import 'x.css';</style>", "<style>@IMPORT 'x.css';</style>",
                "<style>b{background:url(x.png)}</style>",
                "<style>b{background:URL(x.png)}</style>",
                "<style>b{background:url( 'x.png' )}</style>", '<script src="a.js"></script>',
                '<svg><use xlink:href="f.svg#a"/></svg>', '<img srcset="a.png 2x">',
                '<video poster="p.png"></video>', '<form action="/x"></form>',
                '<picture><source srcset="a.webp"></picture>', "<base href=\"/\">",
                "<style>b{background:image-set('a.png' 1x)}</style>",
                "<style>b{background:url(//cdn.example.com/a.png)}</style>"):  # fmt: skip
        assert _external(bad), bad
    for good in ('<a href="#scene-1">x</a>', '<svg><use xlink:href="#m1"/></svg>',
                 '<g clip-path="url(#p1)"></g>', '<img-free src-less="x">'):  # fmt: skip
        assert _external(good) == [], good


def test_the_record_is_written_once_and_the_pages_come_from_it_alone(runs):
    first, _, writes = runs
    assert writes[demo.RUN_FILE] == 1
    for name in ALL_PAGES:
        assert writes[name] == 1, name
    # the pages written are exactly what the record alone renders
    run = _run(first)
    for lang in ("en", "pt-BR"):
        report, animation = pages.PAGE_FILES[lang]
        assert _read(first, report) == pages.render_report(run, lang)
        assert _read(first, animation) == pages.render_animation(run, lang)


def test_the_run_record_holds_the_run(runs):
    first, _, _ = runs
    run = _run(first)
    assert run["schema"] == demo.RUN_SCHEMA
    assert run["exploratory"] is True and run["synthetic"] is True
    assert run["method_status"] == "not_validated"
    assert run["plan"] == {"name": demo.PLAN_NAME, "value": demo.plan_dict()}
    assert [s["scenario"] for s in run["scenarios"]] == list(demo.SCENARIOS)
    # the record is the run's: the classes and every test's status and coverage, unchanged
    for s, r in zip(run["scenarios"], first.scenarios, strict=True):
        assert s["class"] == r["class"] and s["reason"] == r["reason"]
        assert [(t["name"], t["status"], t["coverage"]) for t in s["tests"]] == [
            (t["name"], t["status"], t["coverage"]) for t in r["tests"]
        ]
        assert s["injected"] == demo.INJECTED[s["scenario"]]
        assert s["injected_values"] == demo.INJECTED_VALUES[s["scenario"]]
        assert s["curve"]["x_days"] and len(s["curve"]["x_days"]) == len(s["curve"]["flux"])
        hold = next(t for t in s["tests"] if t["name"] == "holdout_by_year")
        for r in hold["rounds"].values():
            assert set(r) == {"status", "read_hidden", "reads", "n_predicted_transits",
                              "n_windows_with_data"}  # fmt: skip
            assert r["read_hidden"] == bool(r["reads"])
    # nothing that changes from run to run, no path (it could name the user), no test message
    text = _read(first, demo.RUN_FILE)
    assert str(first.out.parent) not in text and "elapsed" not in text
    assert '"message"' not in text


def test_the_injected_values_say_what_the_generator_injects():
    from refute.packs.tess import synthetic

    for name in demo.SCENARIOS:
        values = demo.INJECTED_VALUES[name]
        assert INJECTED_TEXT["en"][values["kind"]].format(**values) == demo.INJECTED[name]
        assert set(INJECTED_TEXT["pt-BR"]) == set(INJECTED_TEXT["en"])
    planet, p = demo.INJECTED_VALUES["planet"], synthetic.PLANET
    assert (planet["period_days"], planet["depth_ppm"], planet["duration_hours"]) == pytest.approx(
        (p.period, p.depth * 1e6, p.duration * 24)
    )
    blend, n, scene = demo.INJECTED_VALUES["blend"], synthetic.BLEND_NEIGHBOR, synthetic.BLEND_SCENE
    assert (blend["period_days"], blend["depth_ppm"]) == pytest.approx((n.period, n.depth * 1e6))
    assert blend["neighbour_flux_ratio"] == pytest.approx(scene.neighbor_ratio)
    assert blend["neighbour_pixels"] == pytest.approx(math.dist(scene.target_xy, scene.neighbor_xy))


# --- labels and words ---------------------------------------------------------------------------


@pytest.mark.parametrize("name", ALL_PAGES)
def test_the_labels_are_on_every_scene_and_section(runs, name):
    first, _, _ = runs
    page = _read(first, name)
    lang = LANG_OF[name]
    assert f'<html lang="{lang}">' in page
    kind = "scene" if name.startswith("animation") else "scenario"
    sections = re.findall(rf'<section class="{kind}".*?</section>', page, re.DOTALL)
    assert len(sections) == (6 if kind == "scene" else 5)
    short = str(pages.T[lang]["labels_short"])
    for label in SHORT_LABELS[lang]:
        assert label in short.lower(), (lang, label)
    short_line = f'<p class="labels short">{html.escape(short)}</p>'
    for section in sections:
        # one short line per scene or section, not the full strip repeated
        assert section.count(short_line) == 1
        assert '<p class="labels">' not in section
    low = html.unescape(page).lower()
    for label in LABELS[lang]:
        assert label in low, (name, label)
    # the full strip: once at the top and once at the end of the page
    full_line = f'<p class="labels">{html.escape(str(pages.T[lang]["labels"]))}</p>'
    assert page.count(full_line) == 2
    assert page.index(full_line) < page.index(sections[0])
    assert page.rindex(full_line) > page.index(sections[-1])


@pytest.mark.parametrize("name", ALL_PAGES)
def test_the_technical_details_are_in_one_closed_section(runs, name):
    """STOPA-V0521, item 1 a: the plan dictionary, the seed and "every number comes from run.json"
    (with the reasons and units as the code writes them) in one collapsed section per page, closed
    until the reader opens it; on the animation the event log is in it too."""
    first, _, _ = runs
    page = _read(first, name)
    run = _run(first)
    t = pages.T[LANG_OF[name]]
    assert page.count("<details") == 1 and page.count('<details class="tech">') == 1
    tech = re.search(r'<details class="tech">(.*?)</details>', page, re.S).group(1)
    assert tech.lstrip().startswith(f"<summary>{html.escape(str(t['tech_title']))}</summary>")
    lang = LANG_OF[name]
    for text in (str(t["from_run"]), pages.plan_text(run, lang),
                 str(t["seed"]).format(seed=run["seed"]),
                 pages.expectation_text(run, lang)):  # fmt: skip
        assert html.escape(text) in tech
        assert page.count(html.escape(text)) == 1, text  # nowhere outside it
    # the code's own words (its reasons, its coverage units) and the seed: only in the details
    outside = html.unescape(_outside_details(page))
    tech_text = html.unescape(tech)
    word = "reason" if lang == "en" else "motivo"
    for s in run["scenarios"]:
        assert f"{s['scenario']}: {s['class']}; {word}: {s['reason']}." in tech_text
        assert s["reason"] not in outside, s["reason"]
        # the scenes show coverage counts; the report's rows keep the coverage as the code writes
        # it, because v0.5.15's test (tests/test_demo.py, unchanged) pins report.html's rows
        if name.startswith("animation"):
            for test in s["tests"]:
                if test["coverage_unit"]:
                    assert test["coverage_unit"] not in outside, test["coverage_unit"]
    assert not re.search(rf"\b(seed|semente) {run['seed']}\b", outside, re.I)
    assert pages.expectation_short(run, lang) in outside
    if name.startswith("animation"):
        for s in run["scenarios"]:
            assert f'<ol data-scenario="{s["scenario"]}">' in tech


def _forbidden(text: str, words) -> list[str]:
    return [w for w in words if re.search(re.escape(w), text, re.IGNORECASE)]


@pytest.mark.parametrize("name", ALL_PAGES)
def test_no_page_says_a_forbidden_word(runs, name):
    first, _, _ = runs
    text = html.unescape(_read(first, name))
    words = demo.FORBIDDEN_WORDS_PAGES
    if LANG_OF[name] == "pt-BR":
        words = (*words, *demo.FORBIDDEN_WORDS_PT_BR)
    assert _forbidden(text, words) == []
    assert _forbidden(html.unescape(_read(first, demo.RUN_FILE)), demo.FORBIDDEN_WORDS_PAGES) == []


def test_the_word_lists():
    assert demo.FORBIDDEN_WORDS_PAGES == (*demo.FORBIDDEN_WORDS, "new planet")
    for phrase in ("descoberta", "descobrir", "descobriu", "confirmado", "confirmada",
                   "comprovado", "um novo planeta", "um planeta novo", "o planeta encontrado",
                   "encontramos um planeta", "isto é verdade"):  # fmt: skip
        assert _forbidden(phrase, demo.FORBIDDEN_WORDS_PT_BR), phrase
    # every word of the pages' own text, in both languages, passes its list
    both = (*demo.FORBIDDEN_WORDS_PAGES, *demo.FORBIDDEN_WORDS_PT_BR)
    for lang, words in (("en", demo.FORBIDDEN_WORDS_PAGES), ("pt-BR", both)):
        blob = "".join(
            json.dumps(x, ensure_ascii=False)
            for x in (pages.T[lang], pages.QUESTIONS[lang], INJECTED_TEXT[lang],
                      pages.SCENARIO_NAMES[lang], pages.STATUS_GLOSS[lang],
                      PLAIN_NAMES[lang], CLASS_WORDS[lang])
        )  # fmt: skip
        assert _forbidden(blob, words) == [], lang


# --- values equal to run.json, written independently here ----------------------------------------


def _found(found, lang: str) -> str:
    if found is None:
        return "no candidate" if lang == "en" else "nenhum candidato"
    p, d, h, snr, n = (found["period_days"], found["depth_ppm"], found["duration_hours"],
                       found["snr"], found["n_transits"])  # fmt: skip
    if lang == "en":
        return (
            f"period {p:.4f} d, depth {d:.0f} ppm, duration {h:.2f} h, SNR {snr:.1f}, {n} transits"
        )
    return (f"período {p:.4f} d, profundidade {d:.0f} ppm, duração {h:.2f} h, SNR {snr:.1f}, "
            f"{n} trânsitos")  # fmt: skip


def _status(test, lang: str) -> str:
    if test["coverage"]:
        return test["status"]
    if test["status"] == "INCONCLUSIVE":
        return "INCONCLUSIVE"
    if lang == "en":
        why = "no coverage declared" if test["coverage"] is None else "zero coverage"
        return f"INCONCLUSIVE ({why}; recorded {test['status']})"
    why = "nenhuma cobertura declarada" if test["coverage"] is None else "cobertura zero"
    return f"INCONCLUSIVE ({why}; registrado {test['status']})"


def _cov(test, lang: str) -> str:
    if test["coverage"] is None:
        return "none declared" if lang == "en" else "nenhuma declarada"
    return f"{test['coverage']} {test['coverage_unit']}".strip()


def _count(test, lang: str) -> str:
    """The coverage count alone, as the scenes and the report's rows show it."""
    if test["coverage"] is None:
        return "none declared" if lang == "en" else "nenhuma declarada"
    return str(test["coverage"])


def _cov_short(test, lang: str) -> str:
    return f"{'coverage' if lang == 'en' else 'cobertura'}: {_count(test, lang)}"


def _broke(s: dict, lang: str) -> str:
    """The tests that broke (shown FAIL), by plain name, as the pages say it."""
    names = [PLAIN_NAMES[lang][t["name"]] for t in s["tests"]
             if t["ran"] and _status(t, lang) == "FAIL"]  # fmt: skip
    if not names:
        return "No test broke." if lang == "en" else "Nenhum teste quebrou."
    lead = "Tests that broke" if lang == "en" else "Testes que quebraram"
    return f"{lead}: {'; '.join(f'"{n}"' for n in names)}."


def _outside_details(page: str) -> str:
    return re.sub(r'<details class="tech">.*?</details>', "", page, flags=re.S)


def _round(year: str, r: dict, lang: str) -> str:
    if r["read_hidden"]:
        n, m = r["n_windows_with_data"], r["n_predicted_transits"]
        if lang == "en":
            return f"hidden year {year}: {r['status']}, read; {n} of {m} predicted dip windows"
        return f"ano escondido {year}: {r['status']}, lido; {n} de {m} janelas previstas"
    if lang == "en":
        return f"hidden year {year}: {r['status']}, stopped before reading the hidden year"
    return f"ano escondido {year}: {r['status']}, parou antes de ler o ano escondido"


def _injected(s: dict, lang: str) -> list[str]:
    """The injected values as the page must write them (``g`` format), each one."""
    v = s["injected_values"]
    return [f"{v[k]:g}" for k in sorted(v) if isinstance(v[k], int | float)]


def _hold(s: dict) -> dict:
    return next(t for t in s["tests"] if t["name"] == "holdout_by_year")


def _report_section(page: str, scenario: str) -> str:
    return page.split(f"<h2>{scenario}</h2>", 1)[1].split("</section>", 1)[0]


def _check_report(page: str, run: dict, lang: str) -> None:
    for s in run["scenarios"]:
        section = _report_section(page, s["scenario"])
        rows = re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td><td>(.*?)</td><td>(.*?)</td></tr>",
                          section)  # fmt: skip
        assert [[html.unescape(c) for c in r] for r in rows] == [
            [t["name"], _status(t, lang), t["severity"], _cov(t, lang)] for t in s["tests"]
        ]
        text = html.unescape(section)
        assert _found(s["found"], lang) in text
        assert _found(s["tested"], lang) in text
        assert s["class"] in text and _broke(s, lang) in text
        for value in _injected(s, lang):
            assert value in text, value
        if run["expected"] is not None:
            assert run["expected"][s["scenario"]] in text
        for year, r in (_hold(s).get("rounds") or {}).items():
            assert _round(year, r, lang) in text
        _check_figure(section, s)
    text = html.unescape(page)
    expectation = "every class as expected" if lang == "en" else "todas as classes como esperado"
    assert (expectation in text) == (run["expected"] is not None and not run["mismatches"])
    # the ten figures of a page share no element id
    ids = re.findall(r'\bid="([^"]+)"', page)
    assert len(ids) == len(set(ids))


def _numbers(d: str) -> list[float]:
    return [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?(?:e-?\d+)?", d)]


def _group(svg: str, gid: str) -> str:
    """The SVG from the element whose id ends with ``-<gid>`` to the next element id of an artist
    (a group of the figure's own ids)."""
    m = re.search(rf'id="[^"]*-{re.escape(gid)}"', svg)
    assert m, gid
    rest = svg[m.end() :]
    nxt = re.search(r'id="[^"]*-(?:curve-\d+|dip-\d+|fold-\w+|axes_\d+|patch_\d+|text_\d+|'
                    r'legend_\d+|matplotlib\.axis_\d+|line2d_\d+)"', rest)  # fmt: skip
    return rest[: nxt.start()] if nxt else rest


def _path_points(block: str) -> list[tuple[float, float]]:
    d = re.search(r'<path d="([^"]*)"', block).group(1)
    nums = _numbers(d)
    return list(zip(nums[0::2], nums[1::2], strict=True))


def _axes_box(section: str, n: int) -> tuple[float, float, float, float]:
    """(left, top, right, bottom) of the figure's axes ``n`` (1 top, 2 bottom), in SVG units: the
    first path after the axes' group is its background rectangle."""
    m = re.search(rf'id="[^"]*-axes_{n}"', section)
    assert m, n
    xs, ys = zip(*_path_points(section[m.end() :]), strict=True)
    return min(xs), min(ys), max(xs), max(ys)


def _transform(values, box_lo: float, box_hi: float, flip: bool):
    """The data-to-SVG map that matplotlib's built-in defaults give one axis (``axes.xmargin`` and
    ``axes.ymargin`` 0.05: the data's span is 1/1.1 of the axes, centred), derived here from the
    data and the axes' rectangle only, never from the plotted marks."""
    lo, hi = min(values), max(values)
    lo, hi = lo - 0.05 * (hi - lo), hi + 0.05 * (hi - lo)

    def to_svg(v: float) -> float:
        f = (v - lo) / (hi - lo)
        return box_hi - f * (box_hi - box_lo) if flip else box_lo + f * (box_hi - box_lo)

    return to_svg


def _check_figure(section: str, s: dict) -> None:
    """The report's figure draws run.json's points where matplotlib's default axes put them: per
    sector one line with every binned point, each dip line at its x, and one marker per folded
    point, both coordinates checked against the axes' rectangle and the data's range."""
    assert "<svg" in section
    curve = s["curve"]
    left, top, right, bottom = _axes_box(section, 1)
    to_x = _transform(curve["x_days"], left, right, flip=False)
    to_y = _transform(curve["flux"], top, bottom, flip=True)
    for k, (xs, fs) in enumerate(pages.sector_runs(curve)):
        pts = _path_points(_group(section, f"curve-{k}"))
        assert len(pts) == len(xs), (s["scenario"], k)
        for (px, py), x, f in zip(pts, xs, fs, strict=True):
            assert abs(px - to_x(x)) < 0.01 and abs(py - to_y(f)) < 0.01, (s["scenario"], k, x)
    for k, x in enumerate(curve["found_dips_x"]):
        (px, _), _ = _path_points(_group(section, f"dip-{k}"))
        assert abs(px - to_x(x)) < 0.01, (s["scenario"], "dip", k)
    if s.get("fold"):
        fold = s["fold"]
        left, top, right, bottom = _axes_box(section, 2)
        box = 1.0 - fold["model_depth_ppm"] / 1e6
        to_x = _transform(fold["even"]["hours"] + fold["odd"]["hours"], left, right, flip=False)
        to_y = _transform(fold["even"]["flux"] + fold["odd"]["flux"] + [box], top, bottom, True)
        for part in ("even", "odd"):
            uses = re.findall(r'<use [^>]*x="([^"]+)" y="([^"]+)"', _group(section, f"fold-{part}"))
            assert len(uses) == len(fold[part]["hours"]), (s["scenario"], part)
            for (ux, uy), x, f in zip(uses, fold[part]["hours"], fold[part]["flux"], strict=True):
                assert abs(float(ux) - to_x(x)) < 0.01, (s["scenario"], part, x)
                assert abs(float(uy) - to_y(f)) < 0.01, (s["scenario"], part, x)
        (_, by), _ = _path_points(_group(section, "fold-box"))
        assert abs(by - to_y(box)) < 0.01, (s["scenario"], "box")


@pytest.mark.parametrize("name", ("report.html", "report.pt-BR.html"))
def test_every_value_in_the_report_equals_run_json(runs, name):
    first, _, _ = runs
    _check_report(_read(first, name), _run(first), LANG_OF[name])


def _scenes(page: str) -> list[tuple[str, str, str]]:
    """(data-scene, data-key, body) of each scene section, in page order."""
    return re.findall(
        r'<section class="scene" id="scene-\d+" data-scene="(\d+)" data-key="(\w+)">'
        r"(.*?)</section>",
        page, re.DOTALL,
    )  # fmt: skip


def _block(scene_body: str, scenario: str) -> str:
    part = scene_body.split(f'<div class="sc" data-scenario="{scenario}">', 1)[1]
    return part.split('<div class="sc" data-scenario="', 1)[0]


def _polylines(block: str, series: str) -> list[list[tuple[float, float]]]:
    found = re.findall(rf'<polyline[^>]*data-series="{series}"[^>]*points="([^"]*)"', block)
    assert found, series
    return [[tuple(map(float, p.split(","))) for p in pts.split()] for pts in found]


def _mapped(values, lo, hi, a, b):
    return [(a + b) / 2 if hi == lo else a + (v - lo) / (hi - lo) * (b - a) for v in values]


def _close(points, xs, ys) -> bool:
    return len(points) == len(xs) and all(
        abs(px - x) <= 0.051 and abs(py - y) <= 0.051
        for (px, py), x, y in zip(points, xs, ys, strict=True)
    )


def _check_animation(page: str, run: dict, lang: str) -> None:
    scenes = _scenes(page)
    assert [(n, k) for n, k, _ in scenes] == [(str(i), k) for i, k in enumerate(SCENE_IDS, 1)]
    assert pages.CURVE_BOX == (270.0, 40.0, 700.0, 240.0)
    assert pages.FOLD_BOX == (50.0, 20.0, 530.0, 180.0)
    x0, y0, w, h = pages.CURVE_BOX
    body = {k: b for _, k, b in scenes}
    t = pages.T[lang]
    for s in run["scenarios"]:
        sc = s["scenario"]
        blocks = {k: _block(b, sc) for k, b in body.items()}
        text = {k: html.unescape(b) for k, b in blocks.items()}
        curve = s["curve"]
        lo, hi = min(curve["x_days"]), max(curve["x_days"])
        flo, fhi = min(curve["flux"]), max(curve["flux"])
        # 1: the star and the curve: one polyline per sector, every point run.json's, mapped
        # linearly (x over all sectors, brighter higher)
        expected = [
            (_mapped(xs, lo, hi, x0, x0 + w), _mapped(fs, flo, fhi, y0 + h, y0))
            for xs, fs in pages.sector_runs(curve)
        ]
        for key in ("star", "dims", "curtain"):
            lines = _polylines(blocks[key], "curve")
            assert len(lines) == len(expected) == len(curve["sectors"])
            for points, (xs, ys) in zip(lines, expected, strict=True):
                assert _close(points, xs, ys), (sc, key)
        assert f"{curve['n_cadences']} " in text["star"]
        for value in _injected(s, lang):
            assert value in text["star"], value
        # 2: the dips the search found, each at its own place on the same x scale
        assert _found(s["found"], lang) in text["dims"]
        dips = [
            float(x) for x in re.findall(r'<line class="dip[^"]*" x1="([^"]+)"', blocks["dims"])
        ]
        inside = [x for x in curve["found_dips_x"] if lo <= x <= hi]
        assert len(dips) == len(inside)
        for got, want in zip(dips, _mapped(inside, lo, hi, x0, x0 + w), strict=True):
            assert abs(got - want) <= 0.051
        # 3: the card is the candidate the tests attacked; no lock, no hash shown
        assert _found(s["tested"], lang) in text["guess"]
        assert not re.search(r"\b[0-9a-f]{16,}\b", blocks["guess"])
        # 4: every test of the plan, in run order, with its status and coverage, a test that did
        # not run marked so, and the odd/even caption that its status allows
        shields = re.findall(r'<li class="shield[^"]*"[^>]*>(.*?)</li>', blocks["tests"], re.S)
        assert len(shields) == len(s["tests"])
        for shield, test in zip(shields, s["tests"], strict=True):
            plain = html.unescape(shield)
            assert test["name"] in plain and _status(test, lang) in plain
            assert _cov_short(test, lang) in plain
            assert (str(t["not_run"]) in plain) == (not test["ran"])
        if s.get("fold"):
            fold = s["fold"]
            fx0, fy0, fw, fh = pages.FOLD_BOX
            both = fold["even"]["flux"] + fold["odd"]["flux"]
            for part in ("even", "odd"):
                (points,) = _polylines(blocks["tests"], part)
                xs = _mapped(fold[part]["hours"], -fold["window_hours"], fold["window_hours"],
                             fx0, fx0 + fw)  # fmt: skip
                ys = _mapped(fold[part]["flux"], min(both), max(both), fy0 + fh, fy0)
                assert _close(points, xs, ys), (sc, part)
            odd_even = next(x for x in s["tests"] if x["name"] == "odd_even")
            code = _status(odd_even, lang).split(" ")[0]
            caption = str(t[f"fold_{code}"]) if code in ("PASS", "FAIL") else str(
                t["fold_other"]).format(status=code)  # fmt: skip
            assert caption in text["tests"]
            assert ('class="orbit"' in blocks["tests"]) == (code == "FAIL")
        # 5: the curtain: the holdout's real status and coverage, each round as it went, and a
        # curtain that opens only over a year its round read
        hold = _hold(s)
        assert (
            f"holdout_by_year: {_status(hold, lang)} ({_cov_short(hold, lang)})" in text["curtain"]
        )
        rects = r'<rect class="curtain (read|shut)" data-year="(\d+)"'
        curtains = {y: c for c, y in re.findall(rects, blocks["curtain"])}
        years = {str(sec["year"]) for sec in curve["sectors"]}
        assert set(curtains) == years
        for year, r in (hold.get("rounds") or {}).items():
            assert _round(year, r, lang) in text["curtain"]
            assert curtains[year] == ("read" if r["read_hidden"] else "shut")
        # 6: the seal: the class and its reason, and the check against expected.json
        assert s["class"] in text["seal"] and _broke(s, lang) in text["seal"]
        if run["expected"] is not None:
            assert run["expected"][sc] in text["seal"]
    # 6: the five scenarios side by side, the expectation check and the limits card
    side = re.findall(r'<tr><th scope="row">(\w+)</th><td>(\w+)</td><td>(\w+)</td>',
                      body["seal"])  # fmt: skip
    assert [(a, b) for a, b, _ in side] == [(s["scenario"], s["class"]) for s in run["scenarios"]]
    assert 'class="limits"' in body["seal"]


@pytest.mark.parametrize("name", ("animation.html", "animation.pt-BR.html"))
def test_the_animation_has_the_six_scenes_in_order_with_the_run_values(runs, name):
    first, _, _ = runs
    _check_animation(_read(first, name), _run(first), LANG_OF[name])


def _nudge(values: list[float], k: int) -> None:
    """Move sample ``k`` by a fifth of the range towards the middle (it stays inside the range, so
    the axes' limits do not change)."""
    lo, hi = min(values), max(values)
    step = 0.2 * (hi - lo)
    values[k] = round(values[k] - step if values[k] > (lo + hi) / 2 else values[k] + step, 6)


def test_the_figure_check_sees_one_moved_sample(runs):
    """``_check_figure`` fails when a single plotted sample differs from the record (the real
    page against the record with one curve sample, or one folded sample, moved)."""
    first, _, _ = runs
    page = _read(first, "report.html")
    real = next(x for x in _run(first)["scenarios"] if x["scenario"] == "planet")
    section = _report_section(page, "planet")
    _check_figure(section, real)
    for series in (("curve", "flux"), ("fold", "even", "flux")):
        moved = copy.deepcopy(real)
        target = moved
        for key in series:
            target = target[key]
        _nudge(target, len(target) // 3)
        with pytest.raises(AssertionError):
            _check_figure(section, moved)


def _changed(run: dict) -> dict:
    """The record with distinctive values changed on purpose: what the pages show and draw must
    follow (an injected depth, a found period, the dips' places, the folded fluxes, a test's
    status, a round that stopped before reading its year)."""
    run = copy.deepcopy(run)
    s = next(x for x in run["scenarios"] if x["scenario"] == "planet")
    s["injected_values"]["depth_ppm"] = 4321
    s["injected_values"]["period_days"] = 6.125
    s["found"]["period_days"] = 9.87654
    s["found"]["n_transits"] = 77
    xd = s["curve"]["x_days"]
    lo, hi = min(xd), max(xd)
    s["curve"]["found_dips_x"] = [round(lo + f * (hi - lo), 4) for f in (0.11, 0.5, 0.93)]
    s["curve"]["flux"] = [round(1.0 + (f - 1.0) * 1.7, 6) for f in s["curve"]["flux"]]
    s["fold"]["even"]["flux"] = [round(f - 0.0013, 6) for f in s["fold"]["even"]["flux"]]
    s["fold"]["odd"]["hours"] = [round(x * 0.8, 3) for x in s["fold"]["odd"]["hours"]]
    # single samples, inside the range, so that no rescaling can absorb them
    _nudge(s["curve"]["flux"], len(s["curve"]["flux"]) // 3)
    _nudge(s["fold"]["even"]["flux"], len(s["fold"]["even"]["flux"]) // 2)
    odd_even = next(t for t in s["tests"] if t["name"] == "odd_even")
    odd_even["status"] = "FAIL"
    hold = _hold(s)
    first_year = sorted(hold["rounds"])[0]
    hold["rounds"][first_year].update(status="INCONCLUSIVE", read_hidden=False, reads={},
                                      n_windows_with_data=None)  # fmt: skip
    return run


@pytest.mark.parametrize("lang", ("en", "pt-BR"))
def test_changed_values_reach_every_page(runs, lang):
    first, _, _ = runs
    run = _changed(_run(first))
    report = pages.render_report(run, lang)
    animation = pages.render_animation(run, lang)
    _check_report(report, run, lang)
    _check_animation(animation, run, lang)
    # and the real pages do not carry them
    assert "4321" not in _read(first, pages.PAGE_FILES[lang][0])
    assert "4321" in html.unescape(report) and "9.8765" in html.unescape(animation)


# --- the transitions and the script-free fallback -----------------------------------------------


@pytest.mark.parametrize("name", ("animation.html", "animation.pt-BR.html"))
def test_the_scene_table_drives_the_transitions(runs, name):
    first, _, _ = runs
    page = _read(first, name)
    run = _run(first)
    m = re.search(r'<script type="application/json" id="scene-table">(.*?)</script>', page, re.S)
    table = json.loads(m.group(1))
    scenes = _scenes(page)
    # Next goes 1 -> 2 -> ... -> 6 and stops there; Restart goes to scene 1; one dwell per scene
    assert table["order"] == [int(n) for n, _, _ in scenes] == [1, 2, 3, 4, 5, 6]
    chain, n = [], table["order"][0]
    while n is not None:
        chain.append(n)
        n = table["next"][str(n)]
    assert chain == table["order"]
    assert table["keys"] == list(SCENE_IDS)
    assert table["restart_to"] == 1
    assert len(table["dwell_ms"]) == 6 and all(ms > 0 for ms in table["dwell_ms"])
    assert table["scenarios"] == [s["scenario"] for s in run["scenarios"]]
    # the scenario chooser offers the same scenarios, the first one checked
    radios = re.findall(r'<input type="radio" name="scenario" value="(\w+)"( checked)?>', page)
    assert [v for v, _ in radios] == table["scenarios"]
    assert [v for v, c in radios if c] == [table["scenarios"][0]]
    # the event log: one list per scenario, its entries tied to scenes 1 to 6, in order
    for s in run["scenarios"]:
        log = re.search(rf'<ol data-scenario="{s["scenario"]}">(.*?)</ol>', page, re.S).group(1)
        steps = [int(n) for n in re.findall(r'<li data-scene="(\d)">', log)]
        assert steps == sorted(steps) and set(steps) == {1, 2, 3, 4, 5, 6}
        assert steps.count(4) == len(s["tests"])
    # the script follows that table (its next scenes, its restart), listens to a change of the
    # motion preference, and only toggles what is on the page: no fetch, no new code
    script = re.findall(r"<script>(.*?)</script>", page, re.S)
    assert len(script) == 1
    js = script[0]
    for needed in ("getElementById('scene-table')", "prefers-reduced-motion: reduce",
                   "table.next[", "table.restart_to", "table.dwell_ms[", "'change'",
                   "classList.toggle('still'", "controls.hidden=false"):  # fmt: skip
        assert needed in js, needed
    for word in ("fetch", "XMLHttpRequest", "import(", "eval(", "innerHTML", "document.write",
                 "localStorage", "Date", "length-1"):  # fmt: skip
        assert word not in js, word
    # the controls appear and the page is marked for the script only once everything is wired
    assert js.index("root.classList.add('js')") > js.index("show();")
    assert js.index("controls.hidden=false") > js.index("root.classList.add('js')")


@pytest.mark.parametrize("name", ("animation.html", "animation.pt-BR.html"))
def test_without_the_script_every_scene_shows_one_below_the_other(runs, name):
    first, _, _ = runs
    page = _read(first, name)
    css = re.search(r"<style>(.*?)</style>", page, re.S).group(1)
    # every rule that hides something applies only once the script has marked the page (.js), or
    # to an element marked hidden (the controls)
    for selectors, block in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        if "display:none" in block.replace(" ", ""):
            for selector in selectors.split(","):
                assert selector.strip().startswith(".js ") or selector.strip() == "[hidden]", (
                    selector
                )
    # the controls' own display applies only when they are not hidden
    assert ".controls{" not in css and ".controls:not([hidden]){display:flex" in css
    assert "<html" in page and 'class="js"' not in page
    assert '<div class="controls" id="controls" hidden>' in page
    assert "<noscript>" in page
    # reduced motion: no animation at all; Pause (the class still) stops every animation
    assert re.search(r"@media \(prefers-reduced-motion: reduce\)\{[^}]*animation:none!important",
                     css)  # fmt: skip
    assert ".still *,.still *::before,.still *::after{animation:none!important}" in css
    # all six scenes and the five scenarios of each are in the markup, not built by the script
    for _, _, body in _scenes(page):
        assert body.count('<div class="sc" data-scenario="') == len(demo.SCENARIOS)


def test_two_runs_at_the_default_seed_give_identical_bytes(runs):
    first, second, _ = runs
    for name in (*ALL_PAGES, demo.RUN_FILE):
        assert (first.out / name).read_bytes() == (second.out / name).read_bytes(), name


def test_the_report_figure_ignores_the_callers_matplotlib_settings(runs):
    import matplotlib

    first, _, _ = runs
    s = _run(first)["scenarios"][0]
    plain = pages.figure_svg(s, "en", "x")
    with matplotlib.rc_context(CALLER_RC):
        assert pages.figure_svg(s, "en", "x") == plain
    assert pages.figure_svg(s, "en", "y") != plain  # the prefix makes each figure's ids its own


# --- states the real run may not show: zero coverage, no candidate, no curve --------------------


def _canned_run():
    tests = [
        {"name": "snr", "status": "PASS", "severity": "gate", "coverage": 0,
         "coverage_unit": "transits", "ran": True},
        {"name": "odd_even", "status": "INCONCLUSIVE", "severity": "fatal", "coverage": None,
         "coverage_unit": None, "ran": False},
        {"name": "holdout_by_year", "status": "PASS", "severity": "fatal", "coverage": None,
         "coverage_unit": None, "ran": True,
         "rounds": {"2018": {"status": "INCONCLUSIVE", "read_hidden": False, "reads": {},
                             "n_predicted_transits": 0, "n_windows_with_data": None}}},
    ]  # fmt: skip
    scenario = {
        "scenario": "noise", "seed": 3, "injected": demo.INJECTED["noise"],
        "injected_values": demo.INJECTED_VALUES["noise"], "found": None, "tested": None,
        "tests": tests, "class": "INCONCLUSIVE", "reason": "r", "plot": "p.png",
    }  # fmt: skip
    return json.loads(json.dumps(demo.run_record(3, [scenario], {"noise": "INCONCLUSIVE"}, [])))


def test_no_declared_coverage_is_not_called_zero_coverage():
    """``shown_status`` (also used by report.md) keeps ``None`` and ``0`` apart; both show
    INCONCLUSIVE."""
    assert demo.shown_status({"status": "FAIL", "coverage": None}) == (
        "INCONCLUSIVE (no coverage declared; recorded FAIL)"
    )
    assert demo.shown_status({"status": "FAIL", "coverage": 0}) == (
        "INCONCLUSIVE (zero coverage; recorded FAIL)"
    )
    assert demo.shown_status({"status": "INCONCLUSIVE", "coverage": None}) == "INCONCLUSIVE"


@pytest.mark.parametrize("lang", ("en", "pt-BR"))
def test_zero_coverage_no_candidate_and_tests_not_run_are_shown_as_such(lang):
    run = _canned_run()
    report = html.unescape(pages.render_report(run, lang))
    animation = pages.render_animation(run, lang)
    zero = _status(run["scenarios"][0]["tests"][0], lang)
    assert zero.startswith("INCONCLUSIVE (") and zero in report
    assert zero in html.unescape(animation)
    assert 'class="shield appear st-INCONCLUSIVE lit-undecided"' in animation
    assert "PASS" not in re.sub(
        r"recorded PASS|registrado PASS", "", report.split("<h2>noise</h2>")[1]
    )
    no_candidate = "no candidate" if lang == "en" else "nenhum candidato"
    blocks = {k: _block(b, "noise") for _, k, b in _scenes(animation)}
    assert no_candidate in html.unescape(blocks["dims"])
    assert no_candidate in html.unescape(blocks["guess"])
    assert html.unescape(blocks["tests"]).count(str(pages.T[lang]["not_run"])) == 1
    # zero coverage (snr: 0) and no coverage declared (holdout_by_year: None) are kept apart
    shields = re.findall(r'<li class="shield[^"]*"[^>]*>(.*?)</li>', blocks["tests"], re.DOTALL)
    snr, _, hold = (html.unescape(x) for x in shields)
    t = pages.T[lang]
    assert _status(run["scenarios"][0]["tests"][0], lang) in snr
    assert str(t["undecided_zero"]) in snr and str(t["none_declared"]) not in snr
    assert str(t["undecided_none"]) not in snr
    no_cov = _status(run["scenarios"][0]["tests"][2], lang)
    assert no_cov.startswith("INCONCLUSIVE (") and no_cov in hold and no_cov in report
    assert str(t["undecided_none"]) in hold and str(t["none_declared"]) in hold
    assert str(t["undecided_zero"]) not in hold and "zero" not in hold
    assert _round("2018", run["scenarios"][0]["tests"][2]["rounds"]["2018"], lang) in report
    assert "<polyline" not in animation  # no curve recorded, so none drawn
    assert _external(animation) == [] and _external(pages.render_report(run, lang)) == []


# --- the presentation of STOPA-V0521, item 1 (b to e) --------------------------------------------

LIGHT = {"PASS": "held", "FAIL": "broke"}


def test_the_plain_names_and_the_seal_words_are_one_map_each():
    """The plain names cover exactly the tests that have a question, in both languages, each with
    its own drawing; the seal's words are one map: the code value in English, the Portuguese word
    in pt-BR, for the four discovery classes and nothing else."""
    assert pages.PLAIN_NAMES is PLAIN_NAMES and pages.CLASS_WORDS is CLASS_WORDS
    for lang in pages.LANGS:
        assert set(PLAIN_NAMES[lang]) == set(QUESTIONS[lang]) == set(pages.ICONS)
        names = list(PLAIN_NAMES[lang].values())
        assert len(set(names)) == len(names) and all(names)
    classes = ("SURVIVED", "WEAKENED", "REFUTED", "INCONCLUSIVE")
    assert CLASS_WORDS["en"] == {c: c for c in classes}
    assert CLASS_WORDS["pt-BR"] == {
        "SURVIVED": "SOBREVIVEU",
        "REFUTED": "REFUTADO",
        "WEAKENED": "ENFRAQUECIDO",
        "INCONCLUSIVE": "INCONCLUSIVO",
    }


@pytest.mark.parametrize("name", ("animation.html", "animation.pt-BR.html"))
def test_each_shield_shows_its_plain_name_first_and_lights_from_its_status(runs, name):
    """Scene 4: every test of the plan has a plain name; on each shield the drawing and the plain
    name come first, then the light word (held, broke, could not decide, not run) that its shown
    status gives, then the code name, status and coverage in the smaller text."""
    first, _, _ = runs
    page = _read(first, name)
    run, lang = _run(first), LANG_OF[name]
    t = pages.T[lang]
    body = {k: b for _, k, b in _scenes(page)}
    for s in run["scenarios"]:
        block = _block(body["tests"], s["scenario"])
        shields = re.findall(r'<li class="shield appear st-(\w+) lit-(\w+)"[^>]*>(.*?)</li>',
                             block, re.S)  # fmt: skip
        assert len(shields) == len(s["tests"])
        for (code, lit, inner), test in zip(shields, s["tests"], strict=True):
            assert test["name"] in PLAIN_NAMES[lang], test["name"]
            status = _status(test, lang)
            assert code == status.split(" ")[0]
            want = "not_run" if not test["ran"] else LIGHT.get(code, "undecided")
            assert lit == want, (s["scenario"], test["name"])
            plain = html.escape(PLAIN_NAMES[lang][test["name"]])
            light = html.escape(str(t["light"][lit]))
            assert inner.index('<svg class="badge"') < inner.index(plain)
            assert inner.index(plain) < inner.index(f'<div class="light">{light}</div>')
            small = re.search(r'<div class="small">(.*?)</div>', inner, re.S).group(1)
            assert inner.index(plain) < inner.index(small)
            assert f'<span class="name">{test["name"]}</span>' in small
            assert status in html.unescape(small) and _cov_short(test, lang) in html.unescape(small)


def _six_states_run():
    """One scenario whose tests show the six states a shield can have: held, broke, could not
    decide (with coverage, with zero coverage, with none declared) and not run."""

    def test(name, status, coverage, ran=True):
        return {
            "name": name,
            "status": status,
            "severity": "fatal",
            "coverage": coverage,
            "coverage_unit": None if coverage is None else "transits",
            "ran": ran,
        }

    tests = [
        test("snr", "PASS", 3),
        test("odd_even", "FAIL", 3),
        test("secondary_eclipse", "INCONCLUSIVE", 2),
        test("plausibility", "PASS", 0),
        test("centroid_shift", "FAIL", None),
        test("systematics", "INCONCLUSIVE", None, False),
    ]
    scenario = {
        "scenario": "noise", "seed": 3, "injected": demo.INJECTED["noise"],
        "injected_values": demo.INJECTED_VALUES["noise"], "found": None, "tested": None,
        "tests": tests, "class": "INCONCLUSIVE", "reason": "r", "plot": "p.png",
    }  # fmt: skip
    return json.loads(json.dumps(demo.run_record(3, [scenario], {"noise": "INCONCLUSIVE"}, [])))


@pytest.mark.parametrize("lang", ("en", "pt-BR"))
def test_the_six_shield_states_show_without_the_script(lang):
    """The six states are in the markup and their colours in rules that do not need the script
    (no ``.js`` prefix): a page without script shows each shield lit as its status says."""
    run = _six_states_run()
    page = pages.render_animation(run, lang)
    t = pages.T[lang]
    blocks = {k: _block(b, "noise") for _, k, b in _scenes(page)}
    lits = re.findall(r'<li class="shield appear st-(\w+) lit-(\w+)"[^>]*>(.*?)</li>',
                      blocks["tests"], re.S)  # fmt: skip
    assert [(c, lit) for c, lit, _ in lits] == [
        ("PASS", "held"), ("FAIL", "broke"), ("INCONCLUSIVE", "undecided"),
        ("INCONCLUSIVE", "undecided"), ("INCONCLUSIVE", "undecided"), ("INCONCLUSIVE", "not_run"),
    ]  # fmt: skip
    words = [html.unescape(inner) for _, _, inner in lits]
    for (_, lit, _), text in zip(lits, words, strict=True):
        assert str(t["light"][lit]) in text
    assert str(t["undecided_zero"]) in words[3] and str(t["undecided_none"]) in words[4]
    assert str(t["not_run"]) in words[5]
    css = re.search(r"<style>(.*?)</style>", page, re.S).group(1)
    for rule in (".shield{", ".shield.lit-held{", ".shield.lit-broke{", ".shield.lit-not_run{"):
        assert rule in css, rule
        start = css.rindex("}", 0, css.index(rule)) + 1
        assert ".js" not in css[start : css.index(rule)], rule


@pytest.mark.parametrize("name", ("animation.html", "animation.pt-BR.html"))
def test_scene_3_shows_the_robot_and_the_open_empty_vault(runs, name):
    """STOPA-V0521, item 1 d: the robot ("AI proposes", here the search code) and the vault, open
    and empty, "this run locks nothing"; no lock and no hash is drawn or written."""
    first, _, _ = runs
    page = _read(first, name)
    t = pages.T[LANG_OF[name]]
    body = {k: b for _, k, b in _scenes(page)}
    for s in _run(first)["scenarios"]:
        block = _block(body["guess"], s["scenario"])
        text = html.unescape(block)
        for key in ("robot_label", "robot_sub", "vault_label", "vault_sub"):
            assert str(t[key]) in text, key
        assert pages.ROBOT in block and pages.VAULT in block
        assert not re.search(r"\b[0-9a-f]{16,}\b", block)
    assert str(pages.T["en"]["robot_label"]) == "AI proposes"
    assert str(pages.T["pt-BR"]["robot_label"]) == "IA propõe"
    assert str(pages.T["en"]["vault_label"]) == "this run locks nothing"
    assert str(pages.T["pt-BR"]["vault_label"]) == "esta execução não tranca nada"
    assert "<text" not in pages.VAULT and "lock" not in pages.VAULT


@pytest.mark.parametrize("name", ("animation.html", "animation.pt-BR.html"))
def test_the_seal_shows_the_word_of_its_language_and_ends_its_sentence(runs, name):
    """STOPA-V0521, item 1 c and e: the stamp says the class in the page's language (the code value
    on English pages; the Portuguese word on pt-BR pages, with the code value in smaller text); the
    seal's sentence ends with a period and says which tests broke, the code's own reason being in
    the technical details (Codex round 5)."""
    first, _, _ = runs
    page = _read(first, name)
    lang = LANG_OF[name]
    t = pages.T[lang]
    body = {k: b for _, k, b in _scenes(page)}
    for s in _run(first)["scenarios"]:
        block = _block(body["seal"], s["scenario"])
        klass = s["class"]
        stamp = re.search(r'<div class="stamp appear c-(\w+)">(.*?)</div>', block)
        assert stamp.group(1) == klass and stamp.group(2) == CLASS_WORDS[lang][klass]
        code = re.findall(r'<p class="stamp-code">(.*?)</p>', block)
        if lang == "en":
            assert code == []
        else:
            assert code == [html.escape(str(t["seal_code"]).format(klass=klass))]
            assert klass in code[0]
        line = f"{t['seal_real']} {_broke(s, lang)}"
        assert str(t["seal_real"]).endswith(".") and html.escape(line) in block
        assert s["reason"] not in html.unescape(block)


@pytest.mark.parametrize("name", ("animation.html", "animation.pt-BR.html"))
def test_the_focus_stays_on_a_control_when_next_is_disabled(runs, name):
    """STOPA-V0521, item 1 e: when Next scene becomes disabled while it has the focus, the focus
    moves to Pause, so the keyboard never loses its place."""
    first, _, _ = runs
    js = re.findall(r"<script>(.*?)</script>", _read(first, name), re.S)[0]
    focused = js.index("var focused=(d.activeElement===nextB);")
    disabled = js.index("nextB.disabled=(nxt===null);")
    moved = js.index("if(nextB.disabled&&focused){pause.focus();}")
    assert focused < disabled < moved
