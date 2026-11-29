"""AU3's diagnostic tool: its cases are Part S's anchored-block null construction, and its seed
range is disjoint from the reserved ones. No F1 call. Exploratory, method_status: not_validated."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "docs" / "validation" / "v0.5.13" / "tools" / "au3_diag.py"
_spec = importlib.util.spec_from_file_location("au3_diag", TOOL)
au3 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(au3)


def test_the_cases_are_part_s_anchored_nulls():
    g = au3.mc.geometry()
    labels = au3.s3.labels_for(g, "anchored")
    part_s_cell = au3.s3.CELLS[9]
    assert part_s_cell["kind"] == "anchored" and part_s_cell["family"] == "B6"
    seed = 123
    t, f, s = au3.build("B6", seed, g, labels)
    t2, f2, s2 = au3.s3.background(g, part_s_cell, labels, seed)
    assert np.array_equal(f, f2) and np.array_equal(s, s2) and np.array_equal(t, t2)
    tu, fu, su = au3.build("U", seed, g, labels)
    assert np.array_equal(tu, t) and not np.array_equal(su, s)  # paired: same seed, U's sigma


def test_the_seed_range_is_disjoint_from_the_reserved_ranges():
    lo, hi = au3.BASE, au3.BASE + au3.N - 1
    assert au3.disjoint(lo, hi, list(au3.RESERVED.values())) == []
    assert au3.disjoint(lo, hi, [[hi, hi + 5]]) == [[hi, hi + 5]]
    assert au3.disjoint(lo, hi, [[lo - 5, lo - 1]]) == []
