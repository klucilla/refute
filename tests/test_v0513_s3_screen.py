"""The screening rules of step 3 (#224): the masks, the activity statistic, the hash-checked
records, the approval gate and the selection walk. Synthetic values only; no network.
Exploratory, method_status: not_validated."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "docs" / "validation" / "v0.5.13" / "tools" / "s3_screen.py"
_spec = importlib.util.spec_from_file_location("s3_screen", TOOL)
sc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sc)


def test_masks():
    t = np.arange(0.0, 10.0, 0.01)
    keep = sc.apply_masks(t, [{"period_days": 2.0, "epoch_btjd": 1.0, "half_width_days": 0.1}])
    centres = [1.0, 3.0, 5.0, 7.0, 9.0]
    for c in centres:
        assert not keep[np.argmin(np.abs(t - c))]
    assert keep[np.argmin(np.abs(t - 2.0))]


def test_activity_white_is_near_one_and_classes():
    rng = np.random.default_rng(3)
    t = np.arange(0.0, 20.0, 2.0 / 1440.0)
    s = np.full(t.size, 1e-3)
    res = sc.activity(t, 1.0 + s * rng.standard_normal(t.size), s)
    assert res["class"] == "quiet" and 0.8 < res["A"] < 1.2 and res["bins"] >= 24
    slow = 5e-3 * np.sin(2 * np.pi * t / 1.3)
    res = sc.activity(t, 1.0 + slow + s * rng.standard_normal(t.size), s)
    assert res["class"] == "active"
    res = sc.activity(t[:1000], np.ones(1000), np.full(1000, 1e-3))
    assert res["class"] == "unusable"


def test_records_are_hash_checked(tmp_path):
    p = tmp_path / "r.json"
    sc.write_record(p, {"class": "quiet", "A": 1.0})
    assert sc.read_record(p) == {"class": "quiet", "A": 1.0}
    p.write_text(p.read_text(encoding="utf-8").replace("quiet", "active"), encoding="utf-8")
    assert sc.read_record(p) is None


def test_preflight_requires_the_approval_record(tmp_path, monkeypatch):
    monkeypatch.setattr(sc, "ROOT", tmp_path)
    for rel in sc.CODE:
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(rel, encoding="utf-8")
    man = {
        "schema": sc.SCHEMA,
        "code_sha256": {r: sc.sha_file(r) for r in sc.CODE},
        "parts": sc.PARTS,
    }
    assert sc.preflight(man, "a" * 64, "part-1") == "no committed approval record"
    appr = tmp_path / sc.APPROVAL
    appr.parent.mkdir(parents=True, exist_ok=True)
    appr.write_text('{"screening_manifest_sha256": "' + "b" * 64 + '"}', encoding="utf-8")
    assert sc.preflight(man, "a" * 64, "part-1") == "the approval record names another manifest"
    appr.write_text('{"screening_manifest_sha256": "' + "a" * 64 + '"}', encoding="utf-8")
    assert sc.preflight(man, "a" * 64, "part-1") is None
    assert sc.preflight(man, "a" * 64, "part-99") == "not a frozen part ID"
    (tmp_path / sc.CODE[1]).write_text("changed", encoding="utf-8")
    assert "differs" in sc.preflight(man, "a" * 64, "part-1")


def test_walk_fills_from_dev_t_only_for_shortfall():
    classes = {**{i: "quiet" for i in range(1, 31)}, **{i: "active" for i in range(31, 41)}}
    classes.update({100 + i: ("active" if i % 2 else "quiet") for i in range(40)})
    seen = []

    def classify(pool, tic):
        seen.append((pool, tic))
        return classes[tic]

    out = sc.walk(list(range(1, 41)), [100 + i for i in range(40)], classify)
    assert len(out["selected"]["quiet"]) == 20
    assert len(out["selected"]["active"]) == 20
    assert all(t >= 100 for t in out["selected"]["active"][10:])
    assert all(t < 100 for t in out["selected"]["quiet"])
    assert out["shortfall"] == {}
    assert sum(1 for p, _ in seen if p == "DEV-T") == 20
