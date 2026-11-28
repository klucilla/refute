"""Step 2 (#227), unit ``m227-bind``: the binding record of the pre-registration (the approved
plan, ``step2/plan-proposed-r2.md``, section 2, item 7, and section 3, unit 7).

    m227_bind.py

Writes ``$REFUTE_RUN_OUT/m227-binding.json``, copied to
``docs/validation/v0.5.13/manifests/m227-binding.json``. It is committed with the manifest and its
README in ONE evidence commit that touches only ``docs/validation/v0.5.13/manifests/``, with the
trailer ``CI: order-proof``, and pushed alone (``order_proof_v2.py`` checks that commit). The
probe unit names this file in ``order_proof``, so the launcher refuses the probe without a
passing receipt for it, and ``m227_probe.py`` refuses if any bound hash differs.

**What it binds:**
- the manifest and its README (SHA-256 of the files to be committed);
- the source commit: ``HEAD``, which must be an ancestor of ``origin/main`` (the code is pushed),
  with every identity file below committed at ``HEAD`` with the same bytes as on disk;
- the frozen paths (``src/`` and the other executable inputs), which must be clean now; the
  probe refuses unless they are still clean and identical to the source commit (AG2);
- the identity: the SHA-256 of every file the probe and its decision depend on;
- the commands: the probe unit's argv and the launcher's command line, and the order-proof unit;
- the case IDs, the test IDs and the strict expected failures, read from the manifest;
- the reports of ``m227-complete`` and ``m227-collect``, which must name this manifest's SHA-256
  and have passed;
- the approval trigger.

It refuses (exit 3, nothing written) if any of these checks fails.
Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
V = "docs/validation/v0.5.13"
MANIFEST = f"{V}/manifests/m227-manifest.json"
README = f"{V}/manifests/m227-manifest-README.md"
IDENTITY = [
    f"{V}/step2/probe_m227.py",
    f"{V}/tools/m227_probe.py",
    f"{V}/units/m227-probe.json",
    f"{V}/step2/recipes.json",
    f"{V}/step2/schema.json",
    f"{V}/tools/m227_expect.py",
    f"{V}/tools/m227_complete.py",
    f"{V}/tools/m227_guard.py",
    f"{V}/tools/m227_collect.py",
    f"{V}/tools/launch_v5.py",
    f"{V}/tools/launch_v6.py",
    f"{V}/tools/order_proof_v2.py",
    "tests/v0512_case_eval.py",
    "tests/v0512_fixtures.py",
    "scripts/run_tests_affinity.ps1",
    "pyproject.toml",
    "uv.lock",
]
REPORTS = [f"{V}/step2/complete.json", f"{V}/step2/collect.json"]
# The executable inputs that must stay identical to the source commit until the probe runs
# (AG2, finding 4): m227_probe.py refuses any local change, untracked file or difference there.
FROZEN_PATHS = [
    "src",
    "tests",
    "scripts",
    "pyproject.toml",
    "uv.lock",
    f"{V}/tools",
    f"{V}/step2/probe_m227.py",
    f"{V}/step2/recipes.json",
    f"{V}/units/m227-probe.json",
    # The launcher's runner, loaded by launch_v1.py (AG2 review, thread 01a2235f, finding 2).
    "docs/validation/v0.5.12/tools/jobrun.py",
    # pytest's configuration and collection points in the probe's ancestors (the same review):
    # absent today, so any one created later is refused as untracked or changed.
    *[
        f"{d}{name}"
        for d in ("", "docs/", "docs/validation/", f"{V}/", f"{V}/step2/")
        for name in (
            "conftest.py",
            "pytest.ini",
            ".pytest.ini",
            "tox.ini",
            "setup.cfg",
            "pyproject.toml",
        )
    ],
]


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=False)  # noqa: S603, S607


def sha(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def main() -> int:
    out = Path(os.environ["REFUTE_RUN_OUT"])
    bad: list[str] = []
    head = git("rev-parse", "HEAD").stdout.decode().strip()
    if git("merge-base", "--is-ancestor", head, "origin/main").returncode != 0:
        bad.append("HEAD is not an ancestor of origin/main: the code is not pushed")
    flags = git("ls-files", "-v", "--", *FROZEN_PATHS)
    if flags.returncode != 0:
        bad.append("git ls-files failed")
    for line in flags.stdout.decode("utf-8", "replace").splitlines():
        if line and (line[0].islower() or line[0] in "Ss"):
            bad.append(f"an assume-unchanged or skip-worktree flag: {line[2:]}")
    st = git("status", "--porcelain", "--ignored", "--untracked-files=all", "--", *FROZEN_PATHS)
    if st.returncode != 0:
        bad.append("git status failed")
    for line in st.stdout.decode("utf-8", "replace").splitlines():
        if not (line.startswith("!! ") and "__pycache__" in Path(line[3:]).parts):
            bad.append(f"a frozen path is changed, untracked or ignored: {line[3:]}")
    identity = {}
    for p in IDENTITY + REPORTS:
        blob = git("show", f"HEAD:{p}")
        disk = (ROOT / p).read_bytes()
        if blob.returncode != 0 or blob.stdout != disk:
            bad.append(f"{p} is not committed at HEAD with the bytes on disk")
        identity[p] = hashlib.sha256(disk).hexdigest()
    manifest_sha = sha(MANIFEST)
    manifest = json.loads((ROOT / MANIFEST).read_text(encoding="utf-8"))
    for r in REPORTS:
        rep = json.loads((ROOT / r).read_text(encoding="utf-8"))
        if rep.get("manifest_sha256") != manifest_sha:
            bad.append(f"{r} names another manifest")
        if not (rep.get("complete") or rep.get("ok")):
            bad.append(f"{r} did not pass")
    unit = json.loads((ROOT / V / "units" / "m227-probe.json").read_text(encoding="utf-8"))
    if unit.get("order_proof") != f"{V}/manifests/m227-binding.json":
        bad.append("the probe unit does not name this binding in order_proof")
    if bad:
        sys.stdout.write(json.dumps({"refused": bad}) + "\n")
        return 3
    doc = {
        "schema": "refute-v0513-m227-binding-1",
        "labels": ["exploratory", "method_status: not_validated"],
        "plan": f"{V}/step2/plan-proposed-r2.md (AD2), reading A (AD1), AF1 (#218)",
        "manifest": {"path": MANIFEST, "sha256": manifest_sha},
        "manifest_readme": {"path": README, "sha256": sha(README)},
        "source_commit": head,
        "frozen_paths": FROZEN_PATHS,
        "identity_sha256": identity,
        "commands": {
            "probe": (
                ".venv/Scripts/python.exe -I -B docs/validation/v0.5.13/tools/launch_v6.py "
                "docs/validation/v0.5.13/units/m227-probe.json --approval <the #218 "
                "approval comment URL> -- <the same URL>"
            ),
            "probe_unit_argv": unit["argv"],
            "probe_unit_env": unit.get("env", {}),
            "order_proof": (
                ".venv/Scripts/python.exe -I -B docs/validation/v0.5.13/tools/"
                "launch_v5.py docs/validation/v0.5.13/units/order-proof-v2.json -- "
                f"{V}/manifests/m227-binding.json"
            ),
        },  # fmt: skip
        "case_ids": [c["id"] for c in manifest["cases"]],
        "test_ids": [a["test_id"] for a in manifest["assertions"]],
        "strict_expected_failures": manifest["strict_expected_failures"],
        "approval_trigger": "the maintainer's explicit approval of the probe in #218, after the "
        "pre-registration stop; the probe runs once, after the order-proof receipt passes",
        "decision": "pass only if every frozen test ID occurs exactly once and passes in the "
        "final JUnit, with zero failures, errors, skips or expected failures, and pytest exits 0",
    }
    (out / "m227-binding.json").write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8",
                                           newline="\n")  # fmt: skip
    sys.stdout.write(json.dumps({"bound": True, "tests": len(doc["test_ids"])}) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
