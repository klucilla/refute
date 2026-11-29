"""launch_v7.py (amendment 7, AU5): only the CPU ceiling changes, and every ``before`` event names
this launcher with its SHA-256. No unit is launched. Exploratory, method_status: not_validated."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "docs" / "validation" / "v0.5.13" / "tools" / "launch_v7.py"
_spec = importlib.util.spec_from_file_location("launch_v7_under_test", TOOL)
l7 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(l7)


def test_only_the_cpu_ceiling_changes_and_before_events_are_tagged():
    logged = []
    caps = {"cpu_s": 8 * 3600.0, "download_bytes": 6_000_000_000, "disk_bytes": 5_000_000_000}
    v1 = SimpleNamespace(
        CAPS=caps,
        ROOT=ROOT,
        committed_sha256=lambda rel: "f" * 64,
        append_log=logged.append,
    )
    l7.patch(v1)
    assert caps == {"cpu_s": 43_200.0, "download_bytes": 6_000_000_000, "disk_bytes": 5_000_000_000}
    v1.append_log({"event": "before", "launcher": "launch_v6.py", "identity_sha256": {"a": "b"}})
    v1.append_log({"event": "after", "x": 1})
    before, after = logged
    assert before["launcher"] == "launch_v7.py"
    rel = "docs/validation/v0.5.13/tools/launch_v7.py"
    assert before["identity_sha256"] == {rel: "f" * 64, "a": "b"}
    assert after == {"event": "after", "x": 1}
