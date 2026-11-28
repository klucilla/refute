"""The metered launcher of v0.5.13, version 5: launch_v4.py, unchanged, with the download ceiling
of amendment 5b and one more named network kind.

    .venv/Scripts/python.exe -I -B docs/validation/v0.5.13/tools/launch_v5.py <unit spec> [...]

The maintainer's decision D1 (#218, recorded at comment 7240923686) approves amendment 5b
(``docs/plans/v0.5.13-charter-amendment-5b-download-ceiling.md``, commit ``184797cd``): the phase's
download ceiling is 6 GB from then on. This version sets that ceiling in the meter and names the
network kind ``zenodo`` (endpoint ``zenodo.org``), for D2's read-only check of the public API. It
touches nothing else: the CPU and disk caps, how a unit runs, how it is metered, how a network unit
is charged (its measured bytes, or its declared conservative estimate) and the version-2 order
proof are those of ``launch_v4.py``. Every ``before`` entry names this launcher and carries its
SHA-256.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("launch_v4", _HERE / "launch_v4.py")
v4 = importlib.util.module_from_spec(_spec)
sys.modules["launch_v4"] = v4
_spec.loader.exec_module(v4)
v1 = v4.v1

DOWNLOAD_CEILING_5B = 6_000_000_000


def main() -> int:
    v1.CAPS["download_bytes"] = DOWNLOAD_CEILING_5B
    v1.NETWORK_KINDS = (*v1.NETWORK_KINDS, "zenodo")
    me = Path(__file__).resolve().relative_to(v1.ROOT).as_posix()
    my_sha = v1.committed_sha256(me)
    inner = v1.append_log

    def tagged(entry: dict) -> None:
        if entry.get("event") == "before":
            entry = dict(entry)
            entry["launcher"] = "launch_v5.py"
            entry["identity_sha256"] = {me: my_sha, **entry.get("identity_sha256", {})}
        inner(entry)

    v1.append_log = tagged
    return v4.main()


if __name__ == "__main__":
    sys.exit(main())
