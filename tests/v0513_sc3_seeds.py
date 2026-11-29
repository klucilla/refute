"""The seeds of the tests of correction 3, revision 4 (section 8) and of any timing run of AX5, in
one table. Every seed lies in 228,000,000 to 228,003,999, which ``tests/test_v0513_sc3.py`` checks
is disjoint from every recorded seed range (the prior records, manifest S, Part S, AU3, AV1) and
from the range reserved to S2 (225,000,000 to 225,095,299). Exploratory,
``method_status: not_validated``.
"""

from __future__ import annotations

RANGE = (228_000_000, 228_003_999)
# test 1: the M1 recipe (m1_common.curve), white noise, one seed per family; and U with red noise
# (AR(1) RMS 1e-3, tau 1 h, s3_synth.background)
TEST1_WHITE = {"U": 228_000_001, "S9.5": 228_000_002, "P2.4": 228_000_003, "P9.5": 228_000_004,
               "T2": 228_000_005, "T6": 228_000_006}  # fmt: skip
TEST1_AR1_U = 228_000_010
# test 5: a capped cadence (B6) with red noise (AR(1) RMS 1e-3, tau 1 h), so sigma_r^2 > 0
TEST5_B6_AR1 = 228_000_020
# test 6: T-wide red blocks (RMS 1e-3) on U: anchored half a bin after t_min, and aligned
TEST6_ANCHORED_U = 228_000_030
TEST6_ALIGNED_U = 228_000_031
# test 6, B4's clipping fixtures: the first hit of each class in this range, white U (M1 recipe),
# found by docs/validation/v0.5.13/tools/sc3_clip_seeds.py with the oracle only
CLIP_SEARCH = (228_001_000, 228_001_999)
# small synthetic fixtures (tests 2 to 4, 6, 9): numpy streams default_rng([seed, n])
SMALL = 228_002_000
# AX5's timing runs, if any
TIMING = (228_003_000, 228_003_999)


def all_seeds() -> list[int]:
    return [*TEST1_WHITE.values(), TEST1_AR1_U, TEST5_B6_AR1, TEST6_ANCHORED_U, TEST6_ALIGNED_U,
            *CLIP_SEARCH, SMALL, *TIMING]  # fmt: skip
