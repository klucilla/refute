"""v0.5.29, step 2: F3 of the v0.5.27 freeze review, reproduced under Amendment 1, item 1 (b).

Run unchanged on the reviewed commit V = 6d48396fd5898c5aa0f6ee4aeb39ba52a3b539b1, copied into the
``tests/`` folder of a clean clone of V. Synthetic data only: the author's file is written by the
helpers of ``tests/test_v0527_run.py`` at V; no real input is read and no row of the real manifest
is evaluated.

The start is an input that the documented procedure accepts: a JSON value of the author's that is
an integer-valued float (``253.0``), compared with ``exact`` inside a list, the form of the real
manifest's list rows (C1-02, C1-10). The comparator itself writes the package: nothing is hand-made.
The stated reason: ``rows_of()`` names the type and then raises ``not_recordable``, so the error row
keeps ``value_type``; ``row_problem()`` refuses an error row with both keys, so the package that the
comparator wrote is not complete (charter of v0.5.27, section 5.3): C1 would be ``INCONCLUSIVE`` in
the private record, criterion 4 unmet and the one run lost, where the comparator's own verdict for
that package is a complete ``INCONCLUSIVE`` that criterion 4 can carry.
"""

from __future__ import annotations

import json

from test_v0527_run import FILES, ONE, ROWS, Case, m  # noqa: F401 (m is the fixture)

ROW = ("R5", "[J('s1_summary.json', 'one'), 2]", "1", "exact", "[253, 2]")


def test_f3_an_exact_list_with_an_integer_valued_float_leaves_a_complete_package(m, tmp_path):  # noqa: F811
    files = FILES | {ONE: json.dumps({"n": 12, "frac": 0.9961, "one": 253.0}).encode()}
    case = Case(m, tmp_path, files=files, rows=[*ROWS, ROW]).run()
    row = case.read("c1.json")["rows"][4]
    assert row["status"] == "error" and row["error_class"] == "not_recordable"
    assert case.record()["verdict"] == "INCONCLUSIVE"
    problems, rebuilt = case.problems()
    assert problems == [], f"the comparator's own package is refused: {problems}"
    assert rebuilt == case.record()
