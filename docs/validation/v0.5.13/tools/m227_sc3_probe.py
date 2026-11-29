"""Correction 3, revision 4, section 6 (lines 492 to 494): run #227's 183 assertions (the 16
derived again and the other 167) on the src/ commit, once, by JUnit (unit ``m227-sc3-probe``).
PROPOSED: it runs only after the maintainer approves this exact procedure in #218.

    m227_sc3_probe.py

**Before pytest, it refuses (exit 2, nothing run) unless:**
- the src/ commit is the one AY2's committed evidence names
  (``step3/s2/ay2-ci-evidence.json``, ``after_sha``, ``ok`` true). It is also the last commit that
  touched ``src/refute/packs/tess/screen_d5.py``;
- ``src/`` at HEAD and in the working tree equals that commit's;
- the probe file, both manifests, ``step2/recipes.json``, ``tests/v0512_case_eval.py`` and this
  tool are committed and equal to HEAD;
- the new manifest names #227's manifest and the recipes by the SHA-256 of their bytes now, and its
  16 IDs are a subset of #227's 183.

**The run:** ``scripts/run_tests_affinity.ps1`` (threads 8 to 31) runs pytest on
``step3/s2/probe_m227_sc3.py`` alone, with ``--junitxml``. Its environment is #227's probe's
(``m227_launch_check.pytest_env``'s rules): no inherited ``PYTHON*``/``PYTEST*`` variable, no user
site, plugins not autoloaded, the project's ``pyproject.toml``, and bytecode in this run's folder.
It carries the bound SHA-256 values.

**The record** (``m227-sc3-junit.json``, the fields S2's launch reads):
- ``src_commit`` and the bound SHA-256 values;
- the JUnit totals and the counts by outcome;
- ``assertion_ids`` (183), ``passed``, ``failing``, ``errors``, ``skipped``;
- the IDs that did not pass, missing, extra or repeated;
- ``ok``: 183 test cases, each once, every one passed, pytest exit 0.

It also writes ``junit.xml``. Any failure is a stop: the unit is scientific and gets no retry.
Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import xml.etree.ElementTree as ET  # noqa: S405 - a local JUnit file written by pytest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PROBE = "docs/validation/v0.5.13/step3/s2/probe_m227_sc3.py"
M227 = "docs/validation/v0.5.13/manifests/m227-manifest.json"
SC3 = "docs/validation/v0.5.13/manifests/m227-sc3-manifest.json"
RECIPES = "docs/validation/v0.5.13/step2/recipes.json"
EVALUATOR = "tests/v0512_case_eval.py"
THIS = "docs/validation/v0.5.13/tools/m227_sc3_probe.py"
AY2 = "docs/validation/v0.5.13/step3/s2/ay2-ci-evidence.json"
SRC_F1 = "src/refute/packs/tess/screen_d5.py"
CLASSNAME = "docs.validation.v0.5.13.step3.s2.probe_m227_sc3"


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(  # noqa: S603
        ["git", *args],  # noqa: S607
        cwd=ROOT,
        capture_output=True,
        check=False,
    )


def sha(rel: str) -> str:
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def refusals() -> tuple[list[str], str]:
    bad = []
    ev = json.loads((ROOT / AY2).read_text(encoding="utf-8"))
    commit = str(ev.get("after_sha") or "")
    if ev.get("ok") is not True:
        bad.append("AY2's evidence does not hold")
    last = _git("log", "-1", "--format=%H", "--", SRC_F1).stdout.decode().strip()
    if last != commit:
        bad.append("the last commit of screen_d5.py is not AY2's src/ commit")
    if _git("diff", "--quiet", commit, "HEAD", "--", "src/").returncode != 0:
        bad.append("src/ at HEAD differs from the src/ commit")
    if _git("diff", "--quiet", "HEAD", "--", "src/").returncode != 0:
        bad.append("src/ in the working tree differs from HEAD")
    for rel in (PROBE, M227, SC3, RECIPES, EVALUATOR, THIS, AY2):
        tracked = _git("ls-files", "--error-unmatch", rel).returncode == 0
        if not tracked or _git("diff", "--quiet", "HEAD", "--", rel).returncode != 0:
            bad.append(f"{rel} is not committed as it is")
    sc3 = json.loads((ROOT / SC3).read_text(encoding="utf-8"))
    m227 = json.loads((ROOT / M227).read_text(encoding="utf-8"))
    if sc3["frozen_manifest"]["sha256"] != sha(M227):
        bad.append("the new manifest names another #227 manifest")
    if sc3["inputs"]["recipes.json"] != sha(RECIPES):
        bad.append("the new manifest names other recipes")
    new, old = {a["id"] for a in sc3["assertions"]}, [a["id"] for a in m227["assertions"]]
    if len(new) != 16 or not new <= set(old) or len(old) != 183 or len(set(old)) != 183:
        bad.append("the IDs are not 16 within #227's 183")
    return bad, commit


def main() -> int:
    out = Path(os.environ["REFUTE_RUN_OUT"])
    bad, commit = refusals()
    if bad:
        sys.stdout.write(json.dumps({"refused": bad}) + "\n")
        return 2
    m227 = json.loads((ROOT / M227).read_text(encoding="utf-8"))
    new = {a["id"] for a in json.loads((ROOT / SC3).read_text(encoding="utf-8"))["assertions"]}
    frozen = [f"test_m227[{a['id']}]" for a in m227["assertions"]]
    sums = {"m227": sha(M227), "sc3": sha(SC3), "recipes": sha(RECIPES),
            "evaluator": sha(EVALUATOR), "probe": sha(PROBE)}  # fmt: skip
    env = {k: v for k, v in os.environ.items()
           if not k.upper().startswith(("PYTHON", "PYTEST"))}  # fmt: skip
    env.update({
        "PYTHONNOUSERSITE": "1",
        "PYTHONSAFEPATH": "1",
        "PYTHONPYCACHEPREFIX": str(out / "pycache"),
        "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
        "PYTEST_ADDOPTS": (f"-c {(ROOT / 'pyproject.toml').as_posix()} --rootdir={ROOT.as_posix()} "
                           "--noconftest -p pytest_socket -p pytest_timeout "
                           "-o xfail_strict=true"),
        "REFUTE_M227SC3_RUN": "1",
        "REFUTE_M227SC3_M227_SHA256": sums["m227"],
        "REFUTE_M227SC3_SC3_SHA256": sums["sc3"],
        "REFUTE_M227SC3_RECIPES_SHA256": sums["recipes"],
    })  # fmt: skip
    junit = out / "junit.xml"
    cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
           str(ROOT / "scripts" / "run_tests_affinity.ps1"), "-Junit", str(junit),
           "-Tests", PROBE]  # fmt: skip
    res = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False, env=env)  # noqa: S603
    doc: dict = {"schema": "refute-v0513-m227-sc3-junit-1",
                 "labels": ["exploratory", "method_status: not_validated"],
                 "src_commit": commit, "sha256": sums, "pytest_exit": res.returncode,
                 "assertion_ids": len(frozen), "derived_again": sorted(new)}  # fmt: skip
    if not junit.exists():
        doc.update({"passed": 0, "failing": None, "ok": False, "decision": "no JUnit XML"})
    else:
        root = ET.parse(junit).getroot()  # noqa: S314 - a local JUnit file written by pytest
        suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))
        totals = {k: sum(int(s.get(k, 0)) for s in suites)
                  for k in ("tests", "failures", "errors", "skipped")}  # fmt: skip
        cases = list(root.iter("testcase"))
        names = Counter(c.get("name") for c in cases)
        status = {}
        for c in cases:
            kids = {k.tag for k in c}
            status[c.get("name")] = ("failure" if "failure" in kids else "error" if "error" in kids
                                     else "skipped" if "skipped" in kids else "passed")  # fmt: skip
        counts = Counter(status.values())
        not_passed = sorted(n for n, s in status.items() if s != "passed")
        missing = sorted(set(frozen) - set(names))
        extra = sorted(set(names) - set(frozen))
        twice = sorted(n for n, k in names.items() if k != 1)
        wrong_class = sorted(c.get("name") for c in cases if c.get("classname") != CLASSNAME)
        clean = {"tests": len(frozen), "failures": 0, "errors": 0, "skipped": 0}
        ok = (res.returncode == 0 and len(cases) == len(frozen)
              and not (not_passed or missing or extra or twice or wrong_class)
              and totals == clean)  # fmt: skip
        doc.update({
            "suite_totals": totals, "testcases": len(cases),
            "passed": counts.get("passed", 0), "failing": counts.get("failure", 0),
            "errors": counts.get("error", 0), "skipped": counts.get("skipped", 0),
            "not_passed": not_passed, "missing": missing, "extra": extra, "repeated": twice,
            "wrong_classname": wrong_class,
            "junit_sha256": hashlib.sha256(junit.read_bytes()).hexdigest(),
            "ok": ok,
        })  # fmt: skip
    (out / "m227-sc3-junit.json").write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8",
                                             newline="\n")  # fmt: skip
    keys = ("ok", "assertion_ids", "passed", "failing", "errors", "skipped")
    sys.stdout.write(json.dumps({k: doc.get(k) for k in keys}) + "\n")
    return 0 if doc.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
