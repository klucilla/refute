"""The out-of-band identity check of the run repository (lock-spec, section 7, "Run identity").

    python3 -I -B run_identity.py RUN_REPO_CLONE HEAD_SHA WORKFLOW_FILE [TAG RULESETS_JSON]

``RUN_REPO_CLONE`` is a fresh clone of ``klucilla/refute-replications`` made on the maintainer's
machine (never inside a run), ``HEAD_SHA`` the commit to check (the dispatch tag's commit before a
dispatch; a run's ``head_sha`` after it) and ``WORKFLOW_FILE`` the locked bundle's
``workflow/replicate.yml``. It passes only if, at ``HEAD_SHA``, the repository's tree holds exactly
one file, ``.github/workflows/replicate.yml``, whose git blob id is the blob id of the locked file
with LF line endings.

When ``TAG`` is given, ``RULESETS_JSON`` must be given too: a JSON list of the run repository's
rulesets, each as ``gh api repos/<owner>/<repo>/rulesets/<id>`` returns it. Then it also requires
that:

- the clone's tag ``TAG`` points at ``HEAD_SHA``;
- no branch named ``TAG`` exists in the clone (``refs/heads`` or ``refs/remotes/origin``), so the
  unqualified ``--ref TAG`` of the dispatch can only name the tag;
- the two rulesets locked beside the workflow (``ruleset-tags.json``: no update or deletion of a
  tag ``v0522-*``; ``ruleset-branches.json``: no creation of a branch ``v0522-*``) are active in
  the repository with the same target, conditions and rules and no bypass actor, so the tag
  cannot move, and no branch can take its name, between this check and the run.

Runs are dispatched only with ``--ref`` set to such a tag, so the revision checked before the
dispatch is the revision the job runs. This check, run outside the workflow, is the anchor of the
workflow's identity; the workflow's own check of its blob is defence in depth only, since it runs
inside the code being checked.

It prints one line, ``run-identity: pass <blob>`` or ``run-identity: fail <reason>``, and exits 0
or 3. It runs ``git`` read-only and nothing else.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

WORKFLOW_PATH = ".github/workflows/replicate.yml"
HEX40 = re.compile(r"[0-9a-f]{40}\Z")
TAG = re.compile(r"v0522-[a-z0-9-]{1,40}\Z")
LOCKED_RULESETS = ("ruleset-tags.json", "ruleset-branches.json")


def git_blob_id(data: bytes) -> str:
    data = data.replace(b"\r\n", b"\n")
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def tree_entries(clone: Path, head: str) -> list[tuple[str, str, str]]:
    """``(mode, blob, path)`` of every entry of ``head``'s tree, recursively."""
    out = subprocess.run(
        ["git", "-C", str(clone), "ls-tree", "-r", "-z", "--full-tree", head],
        check=True,
        capture_output=True,
        timeout=120,
    ).stdout
    entries = []
    for rec in out.split(b"\0"):
        if not rec:
            continue
        meta, path = rec.split(b"\t", 1)
        mode, kind, obj = meta.decode("ascii").split()
        entries.append((mode if kind == "blob" else kind, obj, path.decode("utf-8")))
    return entries


def _rev(clone: Path, ref: str) -> str:
    return subprocess.run(
        ["git", "-C", str(clone), "rev-parse", "--verify", "-q", ref],
        check=False,
        capture_output=True,
        text=True,
        timeout=120,
    ).stdout.strip()  # empty when the ref is missing


def tag_commit(clone: Path, tag: str) -> str:
    return _rev(clone, f"refs/tags/{tag}^{{commit}}")


def branch_exists(clone: Path, name: str) -> bool:
    return bool(_rev(clone, f"refs/heads/{name}") or _rev(clone, f"refs/remotes/origin/{name}"))


def _essence(rs: dict) -> tuple:
    cond = rs["conditions"]["ref_name"]
    return (
        rs["name"],
        rs["target"],
        rs["enforcement"],
        tuple(sorted(cond["include"])),
        tuple(sorted(cond["exclude"])),
        tuple(sorted(r["type"] for r in rs["rules"])),
    )


def rulesets_ok(fetched: list, locked_dir: Path) -> bool:
    """Every locked ruleset is active in ``fetched``, identical in what it protects, with no
    bypass actor and ``current_user_can_bypass`` reported as ``never`` (a missing field fails)."""
    want = [json.loads((locked_dir / n).read_text(encoding="utf-8")) for n in LOCKED_RULESETS]
    if not isinstance(fetched, list):
        return False
    for w in want:
        found = False
        for rs in fetched:
            try:
                if (
                    _essence(rs) == _essence(w)
                    and rs.get("bypass_actors") == []
                    and rs.get("current_user_can_bypass") == "never"
                ):
                    found = True
                    break
            except (KeyError, TypeError, AttributeError):
                continue
        if not found:
            return False
    return True


def check(
    clone: Path,
    head: str,
    workflow_file: Path,
    tag: str | None = None,
    rulesets: list | None = None,
) -> tuple[str | None, str]:
    want = git_blob_id(Path(workflow_file).read_bytes())
    if not HEX40.match(head):
        return "head", want
    try:
        if tag is not None:
            if not TAG.match(tag) or tag_commit(clone, tag) != head:
                return "tag", want
            if branch_exists(clone, tag):
                return "branch", want
            if not rulesets_ok(rulesets, Path(workflow_file).parent):
                return "rulesets", want
        entries = tree_entries(clone, head)
    except (OSError, subprocess.SubprocessError, ValueError):
        return "git", want
    if [(m, p) for m, _, p in entries] != [("100644", WORKFLOW_PATH)]:
        return "tree", want
    if entries[0][1] != want:
        return "blob", want
    return None, want


def main(argv: list[str]) -> int:
    try:
        if len(argv) == 3:
            reason, blob = check(Path(argv[0]), argv[1], Path(argv[2]))
        elif len(argv) == 5:
            fetched = json.loads(Path(argv[4]).read_text(encoding="utf-8"))
            reason, blob = check(Path(argv[0]), argv[1], Path(argv[2]), argv[3], fetched)
        else:
            raise IndexError
    except (IndexError, OSError, ValueError):
        reason, blob = "input", ""
    print(f"run-identity: pass {blob}" if reason is None else f"run-identity: fail {reason}")
    return 0 if reason is None else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
