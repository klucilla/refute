"""Step 2 (#227), unit ``m227-probe``: the probe, once, and its decision from the JUnit XML (the
approved plan, ``step2/plan-proposed-r2.md``, section 3, unit 8, and section 4).

    m227_probe.py <the #218 approval comment URL>

**When.** Only after the maintainer approves the probe in #218, and only if:
- the launcher's order-proof check passes: the unit names the binding
  ``manifests/m227-binding.json`` in ``order_proof``, so the launcher refuses to start without a
  passing receipt of ``order_proof_v2.py`` for its committed blob (the evidence commit touches
  only ``manifests/``, is on ``origin/main``, carries the trailer ``CI: order-proof``, and its
  push run of ``ci.yml`` was created before now and is record-only);
- its one argument is a #218 comment URL (the approval; the launcher records it with
  ``--approval``);
- the manifest's, its README's and every identity file's SHA-256 equal the binding's;
- ``HEAD`` descends from the bound source commit, and the binding's frozen paths (``src/``,
  ``tests/``, ``scripts/``, ``pyproject.toml``, ``uv.lock``, the phase's tools, the probe file,
  the recipes and the probe unit) have no local change or untracked file and are identical to
  the bound source commit (AG2, finding 4);
- **one approval, one run** (AG2, finding 5): the journal holds exactly one ``before`` entry of
  ``m227-probe``, this run's, whose ``--approval`` is this same URL; and the consumption marker
  ``step2/m227-probe-consumed.json`` does not exist. The tool creates the marker exclusively
  before pytest starts, so the lock is consumed by the first launch, whatever its outcome. A
  re-probe needs a new binding with a new order proof and its own approval (plan r2, section 4).

**What.** ``scripts/run_tests_affinity.ps1`` (threads 8 to 31) runs pytest on
``docs/validation/v0.5.13/step2/probe_m227.py`` alone, with ``--junitxml`` into this run's folder
and ``PYTEST_ADDOPTS=-o xfail_strict=true`` set by this tool for pytest's process (the
launcher's allow-list refuses it in the unit; AG2, finding 3). Then, from the XML only:
- every frozen test ID occurs exactly once, with the probe module's class name, and no other test
  case occurs;
- every one passed: zero failures, errors, skips and expected failures (pytest writes an expected
  failure as a skip, and a strict unexpected pass as a failure);
- the suite's own totals agree (tests = frozen; failures, errors and skipped = 0);
- pytest exited 0.

Writes ``$REFUTE_RUN_OUT/junit.xml`` and ``probe-result.json`` (the counts, the IDs that failed and
the decision: ``pass`` only if all hold). Exit 0 on ``pass``, 3 otherwise; a refusal before the
run exits 2 and runs nothing. Failed attempts are kept, as the plan requires.
Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET  # noqa: N817 - the standard alias
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
V = ROOT / "docs" / "validation" / "v0.5.13"
BINDING = V / "manifests" / "m227-binding.json"
CONSUMED = V / "step2" / "m227-probe-consumed.json"
PROBE = "docs/validation/v0.5.13/step2/probe_m227.py"
CLASSNAME = "docs.validation.v0.5.13.step2.probe_m227"
APPROVAL = re.compile(r"^https://github\.com/klucilla/refute/issues/218#issuecomment-\d+$")


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=False)  # noqa: S603, S607


def this_attempt(out: Path) -> tuple[list[dict], dict | None]:
    """Every journal ``before`` entry of this unit, and this run's own (the launcher names the
    run folder ``m227-probe__<first 12 characters of the attempt id>``)."""
    log = V / "log.jsonl"
    entries = [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines() if x.strip()]
    mine = [e for e in entries if e.get("event") == "before" and e.get("unit") == "m227-probe"]
    tag = out.parent.name.rsplit("__", 1)[-1]
    own = next((e for e in mine if e["attempt_id"].startswith(tag)), None)
    return mine, own


def refusals(approval: str | None, out: Path) -> list[str]:
    bad = []
    if not approval or not APPROVAL.match(approval):
        bad.append("no #218 approval comment URL")
    b = json.loads(BINDING.read_text(encoding="utf-8"))
    files = {
        b["manifest"]["path"]: b["manifest"]["sha256"],
        b["manifest_readme"]["path"]: b["manifest_readme"]["sha256"],
        **b["identity_sha256"],
    }
    for path, want in files.items():
        if hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != want:
            bad.append(f"{path} differs from the binding")
    # Codex round 3 of thread 01a2233b, finding 4 (AG2): the executable inputs (src/ and the
    # rest of the frozen paths) must be clean and identical to the bound source commit; a
    # descendant commit or a local change there is refused.
    frozen = b["frozen_paths"]
    if git("merge-base", "--is-ancestor", b["source_commit"], "HEAD").returncode != 0:
        bad.append("HEAD does not descend from the bound source commit")
    if git("status", "--porcelain", "--untracked-files=all", "--", *frozen).stdout.strip():
        bad.append("the frozen paths have local changes or untracked files")
    if git("diff", "--quiet", b["source_commit"], "--", *frozen).returncode != 0:
        bad.append("the frozen paths differ from the bound source commit")
    # Finding 5 (AG2): one approval launches at most ONE run. The lock is consumed by the
    # first launch: the journal may hold only this run's before entry for this unit, with this
    # same approval; and the consumption marker must not exist yet.
    mine, own = this_attempt(out)
    if own is None or len(mine) != 1:
        bad.append("the probe was launched before: the approval is consumed")
    elif own.get("approval_or_trigger") != approval:
        bad.append("the launcher's --approval differs from the tool's approval")
    if CONSUMED.exists():
        bad.append("the consumption marker exists: the approval is consumed")
    return bad


def main() -> int:
    out = Path(os.environ["REFUTE_RUN_OUT"])
    approval = sys.argv[1] if len(sys.argv) > 1 else None
    bad = refusals(approval, out)
    if bad:
        sys.stdout.write(json.dumps({"refused": bad}) + "\n")
        return 2
    binding = json.loads(BINDING.read_text(encoding="utf-8"))
    # Consume the lock before anything runs: an exclusive creation, so a second launch is
    # refused even if the journal were not read.
    _, own = this_attempt(out)
    with open(CONSUMED, "x", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps({"approval": approval, "attempt_id": own["attempt_id"],
                             "binding_sha256": hashlib.sha256(BINDING.read_bytes()).hexdigest()},
                            indent=1) + "\n")  # fmt: skip
    manifest = json.loads((ROOT / binding["manifest"]["path"]).read_text(encoding="utf-8"))
    frozen = [f"test_m227[{a['id']}]" for a in manifest["assertions"]]
    if [f"{PROBE}::{n}" for n in frozen] != binding["test_ids"]:
        sys.stdout.write(json.dumps({"refused": ["the manifest's IDs differ from the binding"]}))
        return 2
    junit = out / "junit.xml"
    cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
           str(ROOT / "scripts" / "run_tests_affinity.ps1"), "-Junit", str(junit),
           "-Tests", PROBE]  # fmt: skip
    # Finding 3 (AG2): the launcher's env allow-list refuses PYTEST_ADDOPTS in the unit, so this
    # versioned wrapper sets it for pytest's process only.
    env = {**os.environ, "PYTEST_ADDOPTS": "-o xfail_strict=true"}
    res = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False, env=env)  # noqa: S603
    doc: dict = {
        "labels": ["exploratory", "method_status: not_validated"],
        "approval": approval,
        "manifest_sha256": binding["manifest"]["sha256"],
        "pytest_exit": res.returncode,
        "frozen": len(frozen),
    }
    if not junit.exists():
        doc.update({"decision": "fail: no JUnit XML", "pass": False})
    else:
        root = ET.parse(junit).getroot()
        suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))
        totals = {k: sum(int(s.get(k, 0)) for s in suites)
                  for k in ("tests", "failures", "errors", "skipped")}  # fmt: skip
        cases = list(root.iter("testcase"))
        names = Counter(c.get("name") for c in cases)
        wrong_class = sorted(c.get("name") for c in cases if c.get("classname") != CLASSNAME)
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
        ok = (
            not (missing or extra or twice or not_passed or wrong_class)
            and len(cases) == len(frozen)
            and totals == {"tests": len(frozen), "failures": 0, "errors": 0, "skipped": 0}
            and res.returncode == 0
        )
        doc.update({
            "testcases": len(cases),
            "suite_totals": totals,
            "passed": counts.get("passed", 0),
            "failures": counts.get("failure", 0),
            "errors": counts.get("error", 0),
            "skipped_or_xfail": counts.get("skipped", 0),
            "missing": missing,
            "extra": extra,
            "more_than_once": twice,
            "wrong_class": wrong_class,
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
