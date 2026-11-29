"""The metered launcher of v0.5.13, version 8: launch_v7.py, unchanged, with the download ceiling
of amendment 8.

    .venv/Scripts/python.exe -I -B docs/validation/v0.5.13/tools/launch_v8.py <unit spec> [...]

The maintainer's decision BA0 (#218) adopts amendment 8
(``docs/plans/v0.5.13-charter-amendment-8-download-ceiling.md``, commit ``47cc20de``): the phase's
download ceiling is 8 GB (8,000,000,000 bytes) from then on. As decision BB1 states, this version
changes only the download ceiling and records its name and SHA-256 in every ``before`` event.
``launch_v5.py``'s ``main`` writes ``DOWNLOAD_CEILING_5B`` into ``CAPS`` when it runs, so this
version sets that module constant before it runs. Everything else is ``launch_v7.py``'s: the CPU
ceiling of amendment 7, ``launch_v6.py``'s consumable approval and what ``launch_v5.py`` added.
Past charges are not recomputed.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
CPU_CEILING_7 = 12 * 3600.0
DOWNLOAD_CEILING_8 = 8_000_000_000


def patch(v1) -> None:
    """Set amendment 7's CPU ceiling in launch_v1's ``CAPS`` and tag every ``before`` event with
    this launcher's name and committed SHA-256. Nothing else changes."""
    v1.CAPS["cpu_s"] = CPU_CEILING_7
    me = Path(__file__).resolve().relative_to(v1.ROOT).as_posix()
    my_sha = v1.committed_sha256(me)
    inner = v1.append_log

    def tagged(entry: dict) -> None:
        if entry.get("event") == "before":
            entry = dict(entry)
            entry["launcher"] = "launch_v8.py"
            entry["identity_sha256"] = {me: my_sha, **entry.get("identity_sha256", {})}
        inner(entry)

    v1.append_log = tagged


def main() -> int:
    spec = importlib.util.spec_from_file_location("launch_v6", _HERE / "launch_v6.py")
    v6 = importlib.util.module_from_spec(spec)
    sys.modules["launch_v6"] = v6
    spec.loader.exec_module(v6)
    inner_load = v6._load

    def load(name: str):
        mod = inner_load(name)
        if name == "launch_v5":
            patch(mod.v1)
            # amendment 8: launch_v5.main writes this constant into CAPS["download_bytes"]
            mod.DOWNLOAD_CEILING_5B = DOWNLOAD_CEILING_8
        return mod

    v6._load = load
    return v6.main()


if __name__ == "__main__":
    sys.exit(main())
