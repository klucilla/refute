"""v0.5.29, step 2: F1 of the v0.5.27 freeze review, its junction form, reproduced under
Amendment 1, item 1 (b).

Run unchanged on the reviewed commit V = 6d48396fd5898c5aa0f6ee4aeb39ba52a3b539b1, copied into the
``tests/`` folder of a clean clone of V. Synthetic data only: the world, its lock and its clones are
made by the helpers of ``tests/test_v0527_run.py`` at V; no real input is read.

The start is the one edit after the lock that the lock must detect (Amendment 1, item 1 (b): "except
where the modification itself is the edit the lock must detect"): in the clone of K made for E4, a
folder of the bundle (``compare/``, or the bundle's folder itself) is replaced by a junction (a
symbolic link elsewhere) to the same folder of another fresh clean clone of K, as the procedure
makes them (``.cache/v0527/c1``). Nothing else is changed and nothing is hand-made.

The stated reason: ``compare/bundle.py`` takes ``TOP`` from its own resolved place (lines 35 and 44)
and ``check_bundle.py`` checks ``bundle.TOP`` (line 313), so the junction moves the whole lock check
to the other clone: the receipt passes, a wrong verification status for the clone that was edited.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from test_v0527_run import FOLDER, link, made, program, remove_inside  # noqa: F401 (made: fixture)


@pytest.mark.parametrize("where", ["compare", "."])
def test_f1_a_junction_in_the_e4_clone_is_never_a_passing_lock_check(made, tmp_path, where):  # noqa: F811
    e4 = made.fresh("e4")
    other = made.clone("c1")  # another fresh clean clone of K
    place = Path(os.path.abspath(e4 / FOLDER / where))
    remove_inside(made.root, place)
    link(Path(os.path.abspath(other / FOLDER / where)), place)
    out = tmp_path / "lock.json"
    try:
        ran = program(e4, "check_bundle.py", "lock", "--commit", made.commit,
                      "--frozen", made.frozen, "--out", out)  # fmt: skip
    finally:
        remove_inside(made.root, place)  # the junction only; its target is not followed
        made.clone("e4")
    receipt = json.loads(out.read_bytes())
    assert receipt["pass"] is False and ran.returncode == 1, (
        f"the lock check passed a clone whose {where} is a junction to another clone"
    )
    assert receipt["raw_bundle"]["result"] != "SAME"
