"""The gate's Codex second opinion: its prompt and its clean checkout (v0.5.13; the maintainer's
block BS, item 3, recorded in #218 comment 7267291617; the gate's authorization is #218 comment
7267283203).

    unit bs3-gate-prepare:  {python} -I -B docs/validation/v0.5.13/tools/bs3_gate.py prepare
    unit bs3-gate-remove:   {python} -I -B docs/validation/v0.5.13/tools/bs3_gate.py remove

``prepare``:
- reads ``.claude/commands/gate-review.md`` at the reviewed commit and refuses unless its SHA-256 is
  the one the authorization names;
- writes the prompt: that file's bytes with ``$ARGUMENTS`` replaced by ``v0.5.13 (Part A)``, and
  nothing else (to the run's ``out/``; the meter copies it to ``docs/gates/``);
- refuses unless the reviewed commit is an ancestor of ``HEAD`` and its report carries block BS's
  label;
- creates the detached worktree ``.cache/v0513/gate-checkout`` at that commit, and checks that its
  ``HEAD`` is the commit and its tree is clean.

``remove``: removes that worktree by its literal path, after a prefix guard (directly inside
``.cache/v0513/``) and a check that git lists it as a worktree at the reviewed commit; then prunes
git's record of it and checks that the path is gone.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
REVIEWED = "76ac68c89a90f23e30bb1f0a27ca7f4f8c3ccb14"  # block BS's label commit (git-read output)
PROTOCOL = ".claude/commands/gate-review.md"
PROTOCOL_SHA256 = "6d8f2188216d7c62e96a03748c81a6e093e8219c735addde3e46eef91b82f498"
PHASE_NAME = "v0.5.13 (Part A)"
CHECKOUT_REL = ".cache/v0513/gate-checkout"
PREFIX = (ROOT / ".cache" / "v0513").resolve()
LABEL = "criterion 6 not\n> met: X8 and X2-r21 recorded late"


def git(*args: str, cwd: Path = ROOT) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True)  # noqa: S603, S607


def prepare() -> int:
    bad = []
    proto = git("show", f"{REVIEWED}:{PROTOCOL}").stdout
    if hashlib.sha256(proto).hexdigest() != PROTOCOL_SHA256:
        bad.append("the protocol's SHA-256 at the reviewed commit is not the authorized one")
    if git("merge-base", "--is-ancestor", REVIEWED, "HEAD").returncode != 0:
        bad.append("the reviewed commit is not an ancestor of HEAD")
    report = git("show", f"{REVIEWED}:docs/reports/v0.5.13-report.md").stdout.decode("utf-8")
    if LABEL not in report:
        bad.append("the reviewed commit's report does not carry block BS's label")
    path = (ROOT / CHECKOUT_REL).resolve()
    if path.exists():
        bad.append(f"{CHECKOUT_REL} exists already")
    if bad:
        print(json.dumps({"refused": bad}))
        return 2
    text = proto.decode("utf-8")
    prompt = text.replace("$ARGUMENTS", PHASE_NAME).encode("utf-8")
    out = Path(os.environ["REFUTE_RUN_OUT"])
    (out / "prompt.md").write_bytes(prompt)
    add = git("worktree", "add", "--detach", CHECKOUT_REL, REVIEWED)
    head = git("rev-parse", "HEAD", cwd=path).stdout.decode().strip() if path.is_dir() else ""
    status = git("status", "--porcelain", cwd=path).stdout.decode() if path.is_dir() else "x"
    rec = {
        "reviewed": REVIEWED,
        "checkout": CHECKOUT_REL,
        "worktree_add_exit": add.returncode,
        "checkout_head": head,
        "checkout_clean": status == "",
        "protocol": PROTOCOL,
        "protocol_sha256": PROTOCOL_SHA256,
        "arguments_replaced_by": PHASE_NAME,
        "prompt_sha256": hashlib.sha256(prompt).hexdigest(),
        "prompt_bytes": len(prompt),
    }
    print(json.dumps(rec))
    return 0 if add.returncode == 0 and head == REVIEWED and status == "" else 1


def remove() -> int:
    path = (ROOT / CHECKOUT_REL).resolve()
    listed = git("worktree", "list", "--porcelain").stdout.decode().splitlines()
    trees = [Path(x[len("worktree ") :]).resolve() for x in listed if x.startswith("worktree ")]
    bad = []
    if path.parent != PREFIX:
        bad.append("the checkout is not directly inside .cache/v0513/")
    if path not in trees:
        bad.append("git does not list the checkout as a worktree")
    if path.is_dir() and git("rev-parse", "HEAD", cwd=path).stdout.decode().strip() != REVIEWED:
        bad.append("the checkout is not at the reviewed commit")
    if bad:
        print(json.dumps({"refused": bad}))
        return 2
    rm = git("worktree", "remove", "--force", CHECKOUT_REL)
    prune = git("worktree", "prune")
    rec = {"removed": CHECKOUT_REL, "remove_exit": rm.returncode, "prune_exit": prune.returncode,
           "gone": not path.exists()}  # fmt: skip
    print(json.dumps(rec))
    return 0 if rec["gone"] and rm.returncode == 0 else 1


def check() -> int:
    """Block BT: the checkout is at the reviewed commit and clean (read only)."""
    path = (ROOT / CHECKOUT_REL).resolve()
    head = git("rev-parse", "HEAD", cwd=path).stdout.decode().strip() if path.is_dir() else ""
    status = git("status", "--porcelain", cwd=path).stdout.decode() if path.is_dir() else "x"
    rec = {"checkout": CHECKOUT_REL, "head": head, "at_reviewed": head == REVIEWED,
           "clean": status == ""}  # fmt: skip
    print(json.dumps(rec))
    return 0 if rec["at_reviewed"] and rec["clean"] else 1


def main() -> int:
    if sys.argv[1:] == ["prepare"]:
        return prepare()
    if sys.argv[1:] == ["check"]:
        return check()
    if sys.argv[1:] == ["remove"]:
        return remove()
    sys.stderr.write(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
