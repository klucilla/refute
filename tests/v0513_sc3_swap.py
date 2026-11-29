"""A pytest plugin, active only when named (``-ptests.v0513_sc3_swap``): it replaces, in
``refute.packs.tess.screen_d5``, ``f1_box`` by the correction-3 oracle
(``tests/v0513_sc3_oracle.py``) and gives ``_noise_f1`` and ``_red_grid`` the oracle's values,
in the form the tests' contract states (``tests/test_v0513_sc3.py``), for the whole run.
AX4's tool (#218), used twice before the tests are pushed:
- to find, from the oracle and not from a draft of the ``src/`` change, the existing tests whose
  expected values are correction 2 revision 1's (those that pass at HEAD and fail under the swap);
- to check the new tests against the oracle (they must pass under the swap, except where they
  ask bit identity with the current code, which the oracle need not give).

Nothing else is patched (``_noise``, F2, U1 and the report-only quantities keep the code at HEAD).
Exploratory, ``method_status: not_validated``.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v0513_sc3_oracle as oracle  # noqa: E402


def _noise_f1(t, f, w, period, t0, duration):
    nz = oracle.noise(t, f, w, period, t0, duration)
    if "why" in nz:
        return None
    return nz["s2"], nz["sigma_r2"], nz["m_b"], nz["metrics"]


def _red_grid(tb, fb, wt, s2, t_min, duration, j):
    g = oracle.grid(tb, fb, wt, s2, t_min, duration, j)
    return None if isinstance(g, str) else g


def pytest_configure(config):
    import refute.packs.tess.screen_d5 as screen  # noqa: PLC0415

    screen.f1_box = oracle.f1
    screen._noise_f1 = _noise_f1
    screen._red_grid = _red_grid
    config._sc3_swapped = True
