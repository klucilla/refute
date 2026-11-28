"""The approval gate of step 3 (#224): the approval line names the kind and the exact manifest
SHA-256, and a record that is not committed refuses. Offline. Exploratory, method_status:
not_validated."""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "docs" / "validation" / "v0.5.13" / "tools" / "s3_gate.py"
_spec = importlib.util.spec_from_file_location("s3_gate", TOOL)
gate = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gate)


def test_approval_line():
    assert gate.approval_line("screen", "a" * 64) == "APPROVE-S3-SCREEN " + "a" * 64
    assert gate.approval_line("synth", "b" * 64) == "APPROVE-S3-SYNTH " + "b" * 64


def test_uncommitted_record_refuses(monkeypatch):
    monkeypatch.setattr(gate, "RECORD", "docs/validation/v0.5.13/step3/no-such-{kind}.json")
    why = gate.check("screen", "docs/validation/v0.5.13/step3/plan-proposed.md")
    assert why == "the approval record is not committed"
