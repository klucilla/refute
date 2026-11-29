"""AX4 (#218): the freeze record of correction 3 revision 4's tests (section 6: "The tests' push
freezes every test ID, every fixture (with its seeds), the independent oracle and its
tolerances"; B1: "the new generator, the new manifest and its SHA-256 are in the tests' push").
Read only.

    sc3_freeze.py run

It writes the SHA-256 and size of each frozen file below, and the 34 expected failing IDs' count.
Output: ``v0513_sc3_freeze.json``. Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
FROZEN = [
    "tests/test_v0513_sc3.py",
    "tests/v0513_sc3_oracle.py",
    "tests/v0513_sc3_seeds.py",
    "tests/v0513_sc3_golden.json",
    "tests/v0513_sc3_clip_seeds.json",
    "tests/v0513_sc3_goldens.json",
    "tests/v0513_sc3_expected_failing.json",
    "tests/v0513_sc3_swap.py",
    "tests/test_v0511_screen.py",
    "tests/test_v0512_correction2.py",
    "tests/test_v0513_av1_check.py",
    "docs/validation/v0.5.13/tools/m227_sc3_expect.py",
    "docs/validation/v0.5.13/tools/m227_sc3_write.py",
    "docs/validation/v0.5.13/manifests/m227-sc3-manifest.json",
]


def main() -> int:
    if sys.argv[1:] != ["run"]:
        sys.stderr.write(__doc__)
        return 2
    files = {}
    for rel in FROZEN:
        b = (ROOT / rel).read_bytes()
        files[rel] = {"sha256": hashlib.sha256(b).hexdigest(), "bytes": len(b)}
    expected = json.loads((ROOT / FROZEN[6]).read_text(encoding="utf-8"))["expected_failing"]
    doc = {"schema": "refute-v0513-sc3-freeze-1",
           "labels": ["exploratory", "method_status: not_validated"],
           "what": "the files frozen by the push of correction 3 r4's tests (section 6 and B1)",
           "expected_failing": len(expected), "files": files}  # fmt: skip
    (Path(os.environ["REFUTE_RUN_OUT"]) / "v0513_sc3_freeze.json").write_text(
        json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n"
    )
    print(json.dumps({"files": len(files), "manifest_sha256": files[FROZEN[-1]]["sha256"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
