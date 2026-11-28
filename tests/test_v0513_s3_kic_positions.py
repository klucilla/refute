"""The KIC-position parser of step 3 (#224, AQ2): one row for the KIC gives its position;
none or several give none. Offline. Exploratory, method_status: not_validated."""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "docs" / "validation" / "v0.5.13" / "tools" / "s3_kic_positions.py"
_spec = importlib.util.spec_from_file_location("s3_kic_positions", TOOL)
kp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(kp)


def test_parse_one_row():
    text = "Kepler ID,RA (J2000),Dec (J2000)\ninteger,ra,dec\n2436378,290.123,38.5\n"
    assert kp.parse(text, 2436378) == ([290.123, 38.5], "one row for the KIC")


def test_parse_none_or_many():
    assert kp.parse("Kepler ID,RA,Dec\n", 5)[0] is None
    assert kp.parse("5,1,2\n5,3,4\n", 5) == (None, "2 rows for the KIC")


def test_url():
    u = kp.url_for(2436378)
    assert u.startswith("https://archive.stsci.edu/kepler/kic10/search.php?")
    assert "kic_kepler_id=2436378" in u and "outputformat=CSV" in u
