"""Step 2 (#227), unit ``m227-bind``: the binding record of the pre-registration (the approved
plan, ``step2/plan-proposed-r2.md``, section 2, item 7, and section 3, unit 7).

    m227_bind.py

Writes ``$REFUTE_RUN_OUT/m227-binding.json``, copied to
``docs/validation/v0.5.13/manifests/m227-binding.json``. It is committed with the manifest and its
README in ONE evidence commit whose only parent is the source commit, that touches only those
three files under ``docs/validation/v0.5.13/manifests/``, with the trailer ``CI: order-proof``,
and pushed alone (``order_proof_v2.py`` checks that commit). The probe unit names this file in
``order_proof``; ``launch_v6.py`` and ``m227_probe.py`` refuse the probe unless the receipt passes
and ``HEAD`` is that evidence commit with a clean working tree (``tools/m227_launch_check.py``;
AH2), and ``m227_probe.py`` refuses if any bound hash differs.

**What it binds:**
- the manifest and its README (SHA-256 of the files to be committed);
- the source commit: ``HEAD``, which must be an ancestor of ``origin/main`` (the code is pushed),
  with every identity file below committed at ``HEAD`` with the same bytes as on disk;
- the launch rule: the whole working tree clean and equal to the bound commit (AH2, item 1); it
  is checked here already: ``git status`` may show only the meter's journal (``log.jsonl``,
  ``caps-ledger.json``) modified and the manifest and its README untracked, and no index entry
  may carry an ``assume-unchanged`` or ``skip-worktree`` flag;
- the identity: the SHA-256 of every file the probe, its launch and its decision depend on,
  including the threat model of AH1;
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
    f"{V}/manifests/m227-launch-threat-model.md",
    f"{V}/tools/m227_approval.py",
    f"{V}/units/m227-approval.json",
    f"{V}/step2/probe_m227.py",
    f"{V}/tools/m227_probe.py",
    f"{V}/tools/m227_launch_check.py",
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
    "docs/validation/v0.5.12/tools/jobrun.py",
    "tests/v0512_case_eval.py",
    "tests/v0512_fixtures.py",
    "scripts/run_tests_affinity.ps1",
    "pyproject.toml",
    "uv.lock",
]
REPORTS = [f"{V}/step2/complete.json", f"{V}/step2/collect.json"]
ALLOWED_NOW = {
    f" M {V}/log.jsonl",
    f" M {V}/caps-ledger.json",
    f"?? {MANIFEST}",
    f"?? {README}",
}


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
    flags = git("ls-files", "-v")
    if flags.returncode != 0:
        bad.append("git ls-files failed")
    for line in flags.stdout.decode("utf-8", "replace").splitlines():
        if line and (line[0].islower() or line[0] in "Ss"):
            bad.append(f"an assume-unchanged or skip-worktree flag: {line[2:]}")
    st = git("status", "--porcelain", "--untracked-files=all")
    if st.returncode != 0:
        bad.append("git status failed")
    for line in st.stdout.decode("utf-8", "replace").splitlines():
        if line not in ALLOWED_NOW:
            bad.append(f"the working tree is not clean: {line}")
    identity = {}
    for p in IDENTITY + REPORTS:
        blob = git("show", f"HEAD:{p}")
        disk = (ROOT / p).read_bytes()
        if blob.returncode != 0 or blob.stdout != disk:
            bad.append(f"{p} is not committed at HEAD with the bytes on disk")
        identity[p] = hashlib.sha256(disk).hexdigest()
    # The manifest is read ONCE; its hash and its metadata come from those same bytes (AH3
    # review, round 1, finding 4).
    mbytes = (ROOT / MANIFEST).read_bytes()
    manifest_sha = hashlib.sha256(mbytes).hexdigest()
    manifest = json.loads(mbytes)
    readme_sha = sha(README)
    for r in REPORTS:
        rep = json.loads((ROOT / r).read_text(encoding="utf-8"))
        if rep.get("manifest_sha256") != manifest_sha:
            bad.append(f"{r} names another manifest")
        if not (rep.get("complete") or rep.get("ok")):
            bad.append(f"{r} did not pass")
        if r.endswith("collect.json"):
            pe = rep.get("probe_environment") or {}
            if not (
                pe.get("collection_exit") == 0
                and pe.get("ids_equal_frozen")
                and pe.get("modules_found")
                and pe.get("environment_problems") == []
            ):
                bad.append(f"{r} lacks a passing check of the probe's environment")  # fmt: skip
    unit = json.loads((ROOT / V / "units" / "m227-probe.json").read_text(encoding="utf-8"))
    if unit.get("order_proof") != f"{V}/manifests/m227-binding.json":
        bad.append("the probe unit does not name this binding in order_proof")
    if bad:
        sys.stdout.write(json.dumps({"refused": bad}) + "\n")
        return 3
    doc = {
        "schema": "refute-v0513-m227-binding-2",
        "labels": ["exploratory", "method_status: not_validated"],
        "plan": f"{V}/step2/plan-proposed-r2.md (AD2), reading A (AD1), AF1, AH (#218)",
        "manifest": {"path": MANIFEST, "sha256": manifest_sha},
        "manifest_readme": {"path": README, "sha256": readme_sha},
        "source_commit": head,
        "launch_rule": "AH2 (tools/m227_launch_check.py): HEAD is the order-proof receipt's "
        "evidence commit, whose only parent is source_commit and whose only changes are the "
        "manifest, its README and this binding; the whole working tree is clean but the meter's "
        "journal and the untracked receipt; no assume-unchanged or skip-worktree flag; the "
        "approval is exactly a #218 comment URL, read at its source by launch_v6.py under its "
        "lock just before the consumption (the maintainer's account, the line 'APPROVE-PROBE "
        "m227 <this binding's SHA-256>', created after the order proof's CI run, never edited), "
        "and read again after the run (AI2: an edited or deleted comment marks the result); "
        "no duplicate distribution metadata; the receipt is read once; one run per binding, per "
        "approval and per comment id; pytest in a clean environment with the bound "
        "configuration and plugins. Threat model: manifests/m227-launch-threat-model.md (AH1)",
        "identity_sha256": identity,
        "commands": {
            "probe": (
                ".venv/Scripts/python.exe -I -B docs/validation/v0.5.13/tools/launch_v6.py "
                "docs/validation/v0.5.13/units/m227-probe.json --approval <the #218 "
                "approval comment URL> -- <the same URL>"
            ),
            "approval_preview_optional": (
                ".venv/Scripts/python.exe -I -B docs/validation/v0.5.13/tools/launch_v5.py "
                "docs/validation/v0.5.13/units/m227-approval.json -- <the #218 approval "
                "comment URL>"
            ),
            "probe_unit_argv": unit["argv"],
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
