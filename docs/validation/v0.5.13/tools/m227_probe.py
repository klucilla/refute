"""Step 2 (#227), unit ``m227-probe``: the probe, once, and its decision from the JUnit XML (the
approved plan, ``step2/plan-proposed-r2.md``, section 3, unit 8, and section 4).

    m227_probe.py

**When.** Only after the maintainer approves the probe in #218 (the launcher's ``--approval``),
and only if the launcher's order-proof check passes: the unit names the manifest in
``order_proof``, so the launcher refuses to start without a passing receipt of
``order_proof_v2.py`` for the manifest's committed blob (the evidence commit on ``origin/main``,
with the trailer ``CI: order-proof``, its push run of ``ci.yml`` created before now and
record-only).

**What.** ``scripts/run_tests_affinity.ps1`` (threads 8 to 31) runs pytest on
``docs/validation/v0.5.13/step2/probe_m227.py`` alone, with ``--junitxml`` into this run's folder.
Then, from the XML only:
- every frozen test ID of the manifest occurs exactly once, and no other test case occurs;
- every one passed: zero failures, errors, skips and expected failures (pytest writes an
  expected failure as a skip);
- the counts are read from the XML's test cases.

Writes ``$REFUTE_RUN_OUT/junit.xml`` and ``probe-result.json`` (the counts, the failed IDs and
the decision: ``pass`` only if all hold). Exit 0 on ``pass``, 3 otherwise. Failed attempts are
kept, as the plan requires. Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import xml.etree.ElementTree as ET  # noqa: N817 - the standard alias
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
STEP2 = ROOT / "docs" / "validation" / "v0.5.13" / "step2"
PROBE = "docs/validation/v0.5.13/step2/probe_m227.py"


def main() -> int:
    out = Path(os.environ["REFUTE_RUN_OUT"])
    manifest_bytes = (STEP2 / "manifest.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    frozen = [f"test_m227[{a['id']}]" for a in manifest["assertions"]]
    junit = out / "junit.xml"
    cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
           str(ROOT / "scripts" / "run_tests_affinity.ps1"), "-Junit", str(junit),
           "-Tests", PROBE]  # fmt: skip
    res = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False)  # noqa: S603
    doc: dict = {
        "labels": ["exploratory", "method_status: not_validated"],
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "pytest_exit": res.returncode,
        "frozen": len(frozen),
    }
    if not junit.exists():
        doc.update({"decision": "no JUnit XML", "pass": False})
    else:
        cases = list(ET.parse(junit).getroot().iter("testcase"))
        names = Counter(c.get("name") for c in cases)
        status = {}
        for c in cases:
            kids = {k.tag for k in c}
            st = ("failure" if "failure" in kids else "error" if "error" in kids
                  else "skipped" if "skipped" in kids else "passed")  # fmt: skip
            status[c.get("name")] = st
        counts = Counter(status.values())
        missing = sorted(set(frozen) - set(names))
        extra = sorted(set(names) - set(frozen))
        twice = sorted(n for n, k in names.items() if k != 1)
        not_passed = sorted(n for n, s in status.items() if s != "passed")
        ok = not (missing or extra or twice or not_passed) and len(cases) == len(frozen)
        doc.update({
            "testcases": len(cases),
            "passed": counts.get("passed", 0),
            "failures": counts.get("failure", 0),
            "errors": counts.get("error", 0),
            "skipped_or_xfail": counts.get("skipped", 0),
            "missing": missing,
            "extra": extra,
            "more_than_once": twice,
            "not_passed": not_passed,
            "decision": "pass" if ok else "fail",
            "pass": ok,
        })  # fmt: skip
    text = json.dumps(doc, indent=1) + "\n"
    (out / "probe-result.json").write_text(text, encoding="utf-8", newline="\n")
    sys.stdout.write(json.dumps({k: doc[k] for k in ("decision", "pass")}) + "\n")
    return 0 if doc["pass"] else 3


if __name__ == "__main__":
    raise SystemExit(main())
