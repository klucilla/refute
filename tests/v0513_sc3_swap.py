"""A pytest plugin, active only when named (``-ptests.v0513_sc3_swap``): it replaces
``refute.packs.tess.screen_d5.f1_box`` by the correction-3 oracle (``tests/v0513_sc3_oracle.py``)
for the whole run. It is the tool of AX4 (#218) that finds, from the oracle and not from a draft
of the ``src/`` change, the existing tests whose expected values are correction 2 revision 1's:
those that pass at HEAD and fail under the swap. Nothing else is patched (``_noise``, F2, U1 and
the report-only quantities keep the code at HEAD). Exploratory, ``method_status: not_validated``.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v0513_sc3_oracle as oracle  # noqa: E402


def pytest_configure(config):
    import refute.packs.tess.screen_d5 as screen  # noqa: PLC0415

    screen.f1_box = oracle.f1
    config._sc3_swapped = True
