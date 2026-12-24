"""The technical report says what the committed records say. No network, no light curve."""

from __future__ import annotations

import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "docs" / "technical-report"
FIGURES = (
    "fig1-power-to-fail",
    "fig2-plain-threshold",
    "fig3-locked-run",
    "fig4-stability",
    "fig5-odd-even",
)
LABEL = "WEAKENED; does not meet D1, D2, D4, T2a"


def build():
    spec = importlib.util.spec_from_file_location("technical_report_build", FOLDER / "build.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_report_matches_the_records():
    files = build().render(ROOT)[1]
    assert set(files) == {"README.md", "numbers.json", "sources.json"}
    for name, text in files.items():
        assert (FOLDER / name).read_text("utf-8") == text, f"run build.py ({name} is stale)"


def test_a_changed_record_changes_the_text(tmp_path):
    module = build()
    for name in module.SOURCES.values():
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / name).read_bytes())
    path = tmp_path / module.SOURCES["locked"]
    record = json.loads(path.read_text("utf-8"))
    record["strata"]["fp"]["events"] += 1
    path.write_text(json.dumps(record), "utf-8")
    files = module.render(tmp_path)[1]
    assert files["README.md"] != (FOLDER / "README.md").read_text("utf-8")
    assert files["sources.json"] != (FOLDER / "sources.json").read_text("utf-8")


def test_the_figures_and_the_readme_numbers_exist():
    text = (FOLDER / "README.md").read_text("utf-8")
    names = re.findall(r"\]\(figures/([^)]+)\.svg\)", text)
    assert names == list(FIGURES)
    for name in names:
        assert (FOLDER / "figures" / f"{name}.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
        assert "<svg" in (FOLDER / "figures" / f"{name}.svg").read_text("utf-8")
    values = json.loads((FOLDER / "numbers.json").read_text("utf-8"))
    front = " ".join((ROOT / "README.md").read_text("utf-8").split())
    for key in (
        "P_old_kept",
        "P_new_kept",
        "P_need",
        "REAL_new_kept",
        "REAL_need",
        "strong_undecided",
    ):
        assert values[key] in front, key
    assert front.count(LABEL) >= 2 and LABEL in " ".join(text.split())
    for phrase in (
        "went from {false_old_survived} to {false_new_survived} of {false_count}",
        "binaries from {EB_old_survived} to {EB_new_survived} of {EB_count}",
        "{cut_new} of those binaries are still kept",
        "search found {P_count}",
        "{REAL_attempted} transits",
        "search found {REAL_count}",
        "{EB1_new_kept_count} and {EB2_new_kept_count} of those binaries are kept",
        "{planet_events} of {planet_drawn} known planets",
        "{fp_inconclusive} of the {fp_drawn} false positives",
        "Another {fp_errors} and {planet_errors} ended in a software error",
        "{planet_inconclusive} of the {planet_drawn} planets",
        "{planet_refuted} of the {planet_drawn} planets were rejected; in {planet_fraction} of",
    ):
        assert phrase.format(**values) in front, phrase
    for a, b in (("EB1_new_survived", "EB1_count"), ("EB2_new_survived", "EB2_count"),
                 ("false_new_survived", "false_count"), ("px_new_refuted", "px_count"),
                 ("fp_events", "fp_drawn")):  # fmt: skip
        assert f"{values[a]} of {values[b]}" in front, a
    assert f"p = {values['fisher']}" in front
    methods = " ".join((ROOT / "docs" / "methods-tess.md").read_text("utf-8").split())
    for phrase in (
        "{EB1_new_survived} of {EB1_count} and {EB2_new_survived} of {EB2_count} binaries survived",
        "{EB_new_survived} that survived, {half_survivors} had been found at half their period",
        "{planet_fraction} of the {planet_refuted} known planets that were refuted",
        "In the {half_survivors} synthetic binaries that survived at half their period",
        "differed by {half_difference_low} to {half_difference_high} % of the folded depth",
    ):
        assert phrase.format(**values) in methods, phrase
