"""Step 2 (#227): the launch check of the probe, shared by ``launch_v6.py`` (before the launcher
loads) and ``m227_probe.py`` (before pytest starts). Standard library only.

The maintainer's decision AH (#218, block AH, 2026-11-28) set its threat model (AH1, recorded in
``docs/validation/v0.5.13/manifests/m227-launch-threat-model.md``) and its rule, the simplest
form (AH2):

1. **The whole working tree, clean and equal to the bound commit.**
   - ``HEAD`` must be the order-proof receipt's evidence commit, whose only parent is the
     binding's source commit and whose only changes are the three files of the evidence
     (``manifests/m227-manifest.json``, ``m227-manifest-README.md``, ``m227-binding.json``).
   - ``git status --porcelain --untracked-files=all`` (ignored paths, such as ``.cache/``, are not
     listed) may show only what the meter itself writes in the meantime: the journal
     ``docs/validation/v0.5.13/log.jsonl`` and ``caps-ledger.json`` modified, and the receipt
     ``docs/validation/v0.5.13/order-proofs/<binding blob SHA-256>.v2.json`` untracked. Anything
     else refuses.
   - No index entry may carry an ``assume-unchanged`` or ``skip-worktree`` flag
     (``git ls-files -v``, whole repository). Any ``git`` failure refuses.
2. **The approval** is compared by exact equality: it must be exactly
   ``https://github.com/klucilla/refute/issues/218#issuecomment-<ASCII digits>``, with nothing
   before or after (no space, no line break).
3. **The receipt** is read once: its SHA-256, its schema (``refute-v0513-order-proof-2``), its
   ``passed``, its ``manifest_sha256`` (the binding's committed blob) and its evidence commit all
   come from those same bytes.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
V = "docs/validation/v0.5.13"
BINDING = f"{V}/manifests/m227-binding.json"
EVIDENCE = {
    f"{V}/manifests/m227-manifest.json",
    f"{V}/manifests/m227-manifest-README.md",
    BINDING,
}
METER = {f"{V}/log.jsonl", f"{V}/caps-ledger.json"}
SCHEMA = "refute-v0513-order-proof-2"
_APPROVAL = re.compile(r"https://github\.com/klucilla/refute/issues/218#issuecomment-[0-9]+")


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=False)  # noqa: S603, S607


def approval_ok(url: object) -> bool:
    return isinstance(url, str) and _APPROVAL.fullmatch(url) is not None


def binding_snapshot() -> tuple[bytes, str]:
    """The binding's bytes, read once, which must be its committed blob at HEAD."""
    data = (ROOT / BINDING).read_bytes()
    blob = git("show", f"HEAD:{BINDING}")
    if blob.returncode != 0 or blob.stdout != data:
        raise ValueError("the binding is not committed at HEAD with the bytes on disk")
    return data, hashlib.sha256(data).hexdigest()


def receipt_snapshot(binding_sha: str) -> tuple[str, str, dict]:
    """(name, SHA-256, parsed) of the receipt, from ONE read, validated on those bytes."""
    name = f"{binding_sha}.v2.json"
    data = (ROOT / V / "order-proofs" / name).read_bytes()
    r = json.loads(data)
    if r.get("schema") != SCHEMA or r.get("passed") is not True:
        raise ValueError("the order-proof receipt is not a passing version-2 receipt")
    if r.get("manifest") != BINDING or r.get("manifest_sha256") != binding_sha:
        raise ValueError("the order-proof receipt is not this binding's")
    return name, hashlib.sha256(data).hexdigest(), r


def tree_problems(binding: dict, receipt_name: str, receipt: dict) -> list[str]:
    bad = []
    head = git("rev-parse", "HEAD")
    head = head.stdout.decode().strip() if head.returncode == 0 else ""
    evidence = receipt.get("evidence_commit")
    if not head or head != evidence:
        bad.append("HEAD is not the receipt's evidence commit")
    parents = git("rev-list", "--parents", "-n", "1", "HEAD")
    if parents.returncode != 0 or parents.stdout.decode().split()[1:] != [binding["source_commit"]]:
        bad.append("the evidence commit's only parent is not the bound source commit")
    names = git("diff", "--name-only", binding["source_commit"], "HEAD")
    if names.returncode != 0 or set(names.stdout.decode().split()) != EVIDENCE:
        bad.append("the evidence commit changes more, or other, than the three evidence files")
    flags = git("ls-files", "-v")
    if flags.returncode != 0:
        bad.append("git ls-files failed")
    else:
        for line in flags.stdout.decode("utf-8", "replace").splitlines():
            if line and (line[0].islower() or line[0] in "Ss"):
                bad.append(f"an assume-unchanged or skip-worktree flag: {line[2:]}")
    st = git("status", "--porcelain", "--untracked-files=all")
    if st.returncode != 0:
        bad.append("git status failed")
    else:
        allowed = {f" M {p}" for p in METER} | {f"?? {V}/order-proofs/{receipt_name}"}
        for line in st.stdout.decode("utf-8", "replace").splitlines():
            if line not in allowed:
                bad.append(f"the working tree is not clean: {line}")
    return bad
