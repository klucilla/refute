"""Step 3 (#224): the approval gate shared by the screening and the synthetic run (Codex's
screening round 2, finding 5).

A run of kind ``screen`` or ``synth`` may start only if all of these hold:
- the approval record ``docs/validation/v0.5.13/step3/prereg-approval-<kind>.json`` is tracked
  by git and equal to HEAD (committed, not modified);
- it was written by ``s3_approval.py`` (its schema), it names issue #218, the maintainer's login,
  an unedited comment (``created_at`` equal to ``updated_at``), and the approval line
  ``APPROVE-S3-<KIND> <manifest SHA-256>`` alone on a line of that comment;
- that SHA-256 is the SHA-256 of the manifest's bytes now;
- the manifest's order-proof receipt ``order-proofs/<SHA-256>.v2.json`` exists, has passed, names
  the same manifest path and SHA-256, its evidence commit is an ancestor of HEAD, and that
  commit's blob of the manifest has the same SHA-256;
- the comment was created after the passed receipt was written (its ``utc``: the time its CI
  run was verified complete).
The SHA-256 is that of the very bytes the caller loaded, when the caller passes it. The approval
line is written only by the maintainer; the agent never writes it. Declared limit (as in the
m227 threat model): the agent posts on #218 through the maintainer's account, so the author test
alone does not tell them apart; the line and its timing do, and deliberate tampering by the
operator is out of scope.
Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
RECORD = "docs/validation/v0.5.13/step3/prereg-approval-{kind}.json"
RECEIPT = "docs/validation/v0.5.13/order-proofs/{sha}.v2.json"
SCHEMA = "refute-v0513-s3-prereg-approval-1"
MAINTAINER = "klucilla"
ISSUE = 218


def approval_line(kind: str, sha: str) -> str:
    return f"APPROVE-S3-{kind.upper()} {sha}"


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=False)


def check(kind: str, manifest_rel: str, manifest_sha: str | None = None) -> str | None:
    """None if the gate passes, else the reason for the refusal. ``manifest_sha`` is the SHA-256
    of the very bytes the caller loaded (Codex's screening round 3, finding 3); without it the
    file is hashed here."""
    rec_rel = RECORD.format(kind=kind)
    if _git("ls-files", "--error-unmatch", rec_rel).returncode != 0:
        return "the approval record is not committed"
    if _git("diff", "--quiet", "HEAD", "--", rec_rel).returncode != 0:
        return "the approval record differs from HEAD"
    rec = json.loads((ROOT / rec_rel).read_text(encoding="utf-8"))
    sha = manifest_sha or hashlib.sha256((ROOT / manifest_rel).read_bytes()).hexdigest()
    expected = {
        "schema": SCHEMA,
        "kind": kind,
        "issue": ISSUE,
        "author": MAINTAINER,
        "manifest": manifest_rel,
        "manifest_sha256": sha,
        "line": approval_line(kind, sha),
    }
    for k, v in expected.items():
        if rec.get(k) != v:
            return f"the approval record's {k} does not match"
    if not rec.get("unedited") or not rec.get("line_alone_on_a_line"):
        return "the approval comment is edited or its line is not alone"
    receipt_path = ROOT / RECEIPT.format(sha=sha)
    if not receipt_path.is_file():
        return "no order-proof receipt for this manifest"
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    if not (
        receipt.get("passed") is True
        and receipt.get("manifest_sha256") == sha
        and receipt.get("manifest") == manifest_rel
    ):
        return "the order-proof receipt does not pass for this manifest"
    commit = str(receipt.get("evidence_commit") or "")
    if _git("merge-base", "--is-ancestor", commit, "HEAD").returncode != 0:
        return "the receipt's evidence commit is not an ancestor of HEAD"
    blob = subprocess.run(
        ["git", "show", f"{commit}:{manifest_rel}"], cwd=ROOT, capture_output=True, check=False
    )
    if blob.returncode != 0 or hashlib.sha256(blob.stdout).hexdigest() != sha:
        return "the evidence commit's blob of the manifest has another SHA-256"
    if str(rec.get("created_at") or "") <= str(receipt.get("utc") or "~"):
        return "the approval comment does not postdate the passed order-proof receipt"
    return None
