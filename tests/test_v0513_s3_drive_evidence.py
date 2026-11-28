"""The Drive-evidence tool of step 3 (#224; the maintainer's decision AN2, #218): synthetic zips
only, no network and no Drive. A verified archive yields products only from data/manifest.json
members whose file is a SPOC 2-minute light curve and whose TIC agrees with the dossier folder and
the target key; an unverified archive authorizes nothing. Exploratory, method_status:
not_validated."""

from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "docs" / "validation" / "v0.5.13" / "tools" / "s3_drive_evidence.py"
_spec = importlib.util.spec_from_file_location("s3_drive_evidence", TOOL)
de = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(de)

SHA = "a" * 64
GOOD = "tess2019085135100-s0010-0000000123456789-0140-s_lc.fits"


def _manifest(key: str, files: list[dict]) -> bytes:
    doc = {"target_key": key, "product": {"author": "SPOC"}, "files": files}
    return json.dumps(doc).encode()


def _zip(members: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for name, data in members.items():
            zf.writestr(name, data)
    return buf.getvalue()


def test_good_entry_is_a_product():
    data = _zip(
        {
            "TIC-123456789/data/manifest.json": _manifest(
                "TIC 123456789", [{"name": GOOD, "sector": 10, "sha256": SHA}]
            )
        }
    )
    products, refused = de.evidence("x.zip", data)
    assert refused == []
    assert products[0]["tic"] == 123456789
    assert products[0]["sector"] == 10
    assert products[0]["member"] == "TIC-123456789/data/manifest.json"


def test_refusals():
    files = [
        {"name": GOOD, "sector": 10, "sha256": SHA, "kind": "target pixel file"},
        {"name": GOOD.replace("s_lc", "a_fast-lc"), "sector": 10, "sha256": SHA},
        {"name": GOOD, "sector": 11, "sha256": SHA},
        {"name": GOOD, "sector": 10, "sha256": "short"},
    ]
    data = _zip({"TIC-123456789/data/manifest.json": _manifest("TIC 123456789", files)})
    products, refused = de.evidence("x.zip", data)
    assert products == []
    assert [r["reason"] for r in refused] == [
        "target pixel file",
        "not a SPOC 2-minute light-curve file name",
        "sector differs from the file name",
        "no 64-hex SHA-256",
    ]


def test_verdict_json_objects():
    verdict = {
        "tests": [
            {"inputs": [{"file": GOOD, "sector": 10, "sha256": SHA}]},
            {"inputs": [{"file": GOOD, "sector": 12, "sha256": SHA}]},
            {"note": {"name": "plot.png", "sector": 10, "sha256": SHA}},
        ]
    }
    data = _zip(
        {
            "funnel-s1/TIC-123456789/verdict.json": json.dumps(verdict).encode(),
            "funnel-s1/TIC-5/verdict.json": json.dumps(verdict).encode(),
        }
    )
    products, refused = de.evidence("x.zip", data)
    assert [(p["tic"], p["sector"], p["source"]) for p in products] == [
        (123456789, 10, "json object")
    ]
    assert sorted(r["reason"] for r in refused) == [
        "sector differs from the file name",
        "sector differs from the file name",
        "the dossier folder's TIC differs",
    ]


def test_tic_disagreement_is_refused():
    good = [{"name": GOOD, "sector": 10, "sha256": SHA}]
    data = _zip(
        {
            "TIC-999/data/manifest.json": _manifest("TIC 123456789", good),
            "TIC-123456789/data/manifest.json": _manifest("TIC 999", good),
        }
    )
    products, refused = de.evidence("x.zip", data)
    assert products == []
    assert sorted(r["reason"] for r in refused) == [
        "the dossier folder's TIC differs",
        "the manifest's target_key differs",
    ]


def test_nested_zip_and_other_members():
    inner = _zip(
        {
            "TIC-123456789/data/manifest.json": _manifest(
                "TIC 123456789", [{"name": GOOD, "sector": 10, "sha256": SHA}]
            ),
            "TIC-123456789/verdict.json": b"{}",
        }
    )
    products, _ = de.evidence("x.zip", _zip({"inner.zip": inner}))
    assert products[0]["member"] == "inner.zip!/TIC-123456789/data/manifest.json"


def test_unverified_archive_authorizes_nothing(tmp_path, monkeypatch):
    blob = _zip({"a.txt": b"x"})
    path = tmp_path / "a.zip"
    path.write_bytes(blob)
    rec = tmp_path / "rec.json"
    monkeypatch.setattr(de, "ROOT", tmp_path)
    for value, ok in (
        (hashlib.sha256(blob).hexdigest(), True),
        ("0" * 64, False),
    ):
        rec.write_text(json.dumps({"k": {"sha256": value}}), encoding="utf-8")
        archive = {
            "name": "a.zip",
            "path": str(path),
            "records": [("rec.json", ("key", ["k", "sha256"]))],
        }
        data, row = de.check(archive)
        assert row["verified"] is ok
        assert (data is not None) is ok
    archive = {"name": "a.zip", "path": str(path), "records": [("rec.json", ("key", ["none"]))]}
    data, row = de.check(archive)
    assert data is None and row["reason"] == "no repository record to compare with"


def test_entry_locator_rows(tmp_path, monkeypatch):
    monkeypatch.setattr(de, "ROOT", tmp_path)
    (tmp_path / "m.json").write_text(
        json.dumps({"rows": [{"source": "s", "source_sha256": SHA}]}), encoding="utf-8"
    )
    assert de.record_value("m.json", ("entry", "source", "s", "source_sha256")) == SHA
    assert de.record_value("m.json", ("entry", "source", "t", "source_sha256")) is None
