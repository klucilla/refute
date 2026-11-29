"""AX4 and AX5 (#218): the test IDs of a JUnit XML file, by outcome, and an optional comparison
with an expected set of failing IDs. Read only; test counts come from the JUnit file, never from
the console (CLAUDE.md).

    junit_ids.py <junit.xml> [<expected-failing.json>]

The ID of a test case is ``<file>::<name>``, the file taken from the ``classname`` (dots to
slashes, plus ``.py``), as pytest prints it. A case with a ``failure`` or ``error`` child is
failing; with ``skipped`` it is skipped; otherwise it passed. The expected file is a JSON object
with a list ``expected_failing``; the comparison is set equality. Output: one JSON line (counts,
the failing IDs, and the differences when an expected file is given).
"""

from __future__ import annotations

import json
import sys
import xml.etree.ElementTree as ET  # noqa: S405 - a local JUnit file written by pytest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]


def ids(path: Path) -> dict:
    tree = ET.parse(path)  # noqa: S314 - a local JUnit file written by pytest
    out = {"passed": [], "failing": [], "skipped": []}
    for case in tree.iter("testcase"):
        cls = case.get("classname", "")
        parts = cls.split(".")
        # pytest writes classname as the module path, dotted (and a class name after it, if any)
        file_parts, rest = [], []
        for i in range(len(parts), 0, -1):
            cand = ROOT / ("/".join(parts[:i]) + ".py")
            if cand.is_file():
                file_parts, rest = parts[:i], parts[i:]
                break
        name = case.get("name", "")
        node = "/".join(file_parts) + ".py" if file_parts else cls
        tid = "::".join([node, *rest, name])
        kinds = {child.tag for child in case}
        if kinds & {"failure", "error"}:
            out["failing"].append(tid)
        elif "skipped" in kinds:
            out["skipped"].append(tid)
        else:
            out["passed"].append(tid)
    return out


def main() -> int:
    got = ids(ROOT / sys.argv[1])
    doc = {"junit": sys.argv[1], "counts": {k: len(v) for k, v in got.items()},
           "failing": sorted(got["failing"])}  # fmt: skip
    if len(sys.argv) > 2:
        want = set(json.loads((ROOT / sys.argv[2]).read_text(encoding="utf-8"))["expected_failing"])
        have = set(got["failing"])
        doc["expected"] = sys.argv[2]
        doc["unexpected_failing"] = sorted(have - want)
        doc["expected_but_not_failing"] = sorted(want - have)
        doc["equal"] = have == want
    print(json.dumps(doc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
