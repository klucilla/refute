"""The lane of a change (CLAUDE.md, "## Two lanes"; Process diet 3, adopted in #218, comment
7293536206; fixed under PD3-FIX-1, comment 7296319123). The standard library only: CI runs it on
the runner's own python3, from the trusted revision, against the candidate's git objects.

    python scripts/lane.py classify <path> [<status>]   # the class of one path at HEAD
    python scripts/lane.py commit <sha>                  # check one commit (reads the comment)
    python scripts/lane.py ci                            # the lane job: a push's or a PR's commits

The repository is the one holding the current directory (``git rev-parse --show-toplevel``); the
script's own location is never used, so the trusted copy can run from anywhere. Candidate files
are read as git objects (data), never imported or run.

**Classes** (Two lanes, section 2.1). ``classify`` gives ``phase``, ``guarded`` or ``free``; a path
matching no pattern is ``guarded``. Patterns match by path segment (``*`` never crosses ``/``;
``dir/**`` is everything under ``dir/``). ``RULE_TEXT`` is the text of the three lists word for
word; ``NAMED``, ``CONDITIONAL`` and ``WORDS`` hold, per class, every name the text puts in
backticks (tests compare them class by class). The files of ``RECORDED_VALUE_TESTS`` are read from
``scripts/ci_plan.py`` in the parent's and the commit's own snapshot (a path in either is
``phase``). A rename keeps its status for both names: a renamed test file (either name under
``tests/``) is ``guarded``; otherwise the old name is classified as deleted and the new as added.
A copy's destination is added. An error never passes: the path is ``phase`` and the error is a
problem.

**Conditions** (sections 2.1, 2.3, "Open locks", the run rule; Working mode (v0.3), item 1). They
add up per path:

- **Approval** (PD3-FIX-1, D1): a ``guarded`` path, or outside an open phase a modified file under
  ``docs/plans/``, needs ``Lane-Approval: <comment id>`` exactly once in the message's final trailer
  block (anywhere else it is not read). Only then is the comment looked up. Outside an open phase
  it must be in #218, by the maintainer, never edited, with its first line exactly
  ``LANE-APPROVAL <tree sha>`` equal to the landed commit's tree. In an open phase it must be by
  the maintainer, never edited, in the phase's issue, posted at or after the phase opened, with a
  first line ``<TOKEN> <40-hex commit sha>``; whether it covers the edit is conduct, named in the
  commit message. A missing token, an API error or any mismatch fails.
- **Phase:** a ``phase`` path needs an open phase.
- **Open locks** (D3): once in force, ``calibration/OPEN-LOCKS.json`` (a JSON list of claim ids)
  must exist and parse in the parent and in the commit. While either lists a claim, a change to
  ``src/**``, ``pyproject.toml`` or ``uv.lock`` needs ``Open-Lock: <claim id>`` for a listed claim
  in the final trailer block. Removing a claim needs ``Open-Lock: <that claim>``; deleting the file
  fails.
- **Engineering log:** ``docs/engineering/log.jsonl`` stays a regular file whose old content is a
  prefix of the new; deleting it fails.

**A phase is open** (the paragraph under ``## Current phase`` in ROADMAP.md): it begins
``**No phase is open.**`` (closed), or ``**v<version> <name>.** Open since <UTC timestamp>`` and
names the phase's issue by a comment link (open). Anything else is an error. Both the parent's and
the commit's ROADMAP.md must parse; the commit is in an open phase when either is open (the
opening and the closing commit included).

**In force** (the "Applies" paragraph): a commit is checked when its parent's history holds the
activation record, the first ROADMAP.md that says ``lanes in force from `<sha>``` (exactly once,
``<sha>`` a commit that is an ancestor of the recording commit). Removing the record later does not
end enforcement. Before activation, results are reported and nothing fails.

**The lane job** (D2): on a push, ``before`` must be present and non-zero, an ancestor of the new
tip (a fast-forward, not forced), and the range must hold new commits and no merge commit; on a pull
request, the range ``base..head`` must hold no merge commit. Each commit is checked against its
parent.

Exit code: 0 when every checked commit passes, 1 when one fails or the range is refused, 2 on a
usage error.
"""

from __future__ import annotations

import fnmatch
import json
import os
import re
import subprocess
import sys
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

MAINTAINER = "klucilla"
GOVERNANCE_ISSUE = 218
OPEN_LOCKS = "calibration/OPEN-LOCKS.json"
ENGINEERING_LOG = "docs/engineering/log.jsonl"
CI_PLAN = "scripts/ci_plan.py"
ZERO = "0" * 40
IN_FORCE = re.compile(r"lanes in force from `([0-9a-f]{40})`")
IN_FORCE_WORDS = "lanes in force from"
TRAILER_LINE = re.compile(r"^([A-Za-z0-9][A-Za-z0-9-]*):[ \t]+(\S.*?)\s*$")
TOKEN_LINE = re.compile(r"^[A-Z][A-Z0-9-]* [0-9a-f]{40}$")
CLOSED = "**No phase is open.**"
OPEN = re.compile(
    r"^\*\*(v\d+(?:\.\d+)+ [^*]*\S\.)\*\* Open since (\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ)\b"
)
PHASE_ISSUE = re.compile(r"/issues/(\d+)#issuecomment-\d+")
REGULAR_MODES = ("100644", "100755")

# CLAUDE.md, Two lanes, section 2.1: the three lists, word for word (a test compares them).
RULE_TEXT = {
    "free": (
        "`src/refute/cli.py`; `src/refute/packs/tess/plots.py`; `src/refute/experimental/**`; a "
        "`.py` file added or modified under `tests/`, except those named below; a file **added** "
        "under `scripts/` outside `scripts/vm/`; `docs/cli.md`, `docs/testing/**`; a file "
        "**added** under `docs/maintenance/`; `docs/backlog/**`, `docs/engineering/**`; "
        "`CHANGELOG.md`; a file **added** under `docs/plans/`."
    ),
    "phase": (
        "every other path under `src/refute/`, except `src/refute/__init__.py`; `calibration/**`; "
        "`docs/validation/**`, `docs/gates/**`, `docs/reports/**`; a modified or deleted file "
        "under `docs/plans/`; `tests/fixtures/**`, every other file under `tests/` that is not a "
        "`.py` file, `tests/baseline_code*.py`, `tests/test_v0511_identity.py`, the files of "
        "`RECORDED_VALUE_TESTS` in `scripts/ci_plan.py`, `tests/test_lock_compat.py`, "
        "`tests/test_canonical_lock.py`, `tests/test_codehash.py`, `tests/test_holdout*.py`; "
        "`scripts/verify_locked_tags.py`, `scripts/lock_compat_snapshot.py`."
    ),
    "guarded": (
        "everything else. Among it: `src/refute/__init__.py`, `pyproject.toml`, `uv.lock`, "
        "`.github/**`, `.claude/**`, `.gitattributes`, `.python-version`, "
        "`.pre-commit-config.yaml`, `scripts/lane.py`, `scripts/ci_*.py`, "
        "`scripts/commit_checked.py`, `tests/conftest.py`, `tests/test_lane*.py`, "
        "`tests/test_command_guard.py`, `tests/test_commit_checked.py`, `tests/test_ci_*.py`, "
        "`tests/vm/**`, a deleted or renamed test file, every existing file under `scripts/` not "
        "named as `phase`, a modified or deleted file under `docs/maintenance/`, `README*.md`, "
        "`CITATION.cff`, `.zenodo.json`, `LICENSE`, `docs/sources/**`, `CLAUDE.md`, `ROADMAP.md`."
    ),
}

# Per class: the patterns the text names (NAMED), the folders it names with a condition
# (CONDITIONAL), and the other words it puts in backticks (WORDS).
NAMED = {
    "free": (
        "src/refute/cli.py",
        "src/refute/packs/tess/plots.py",
        "src/refute/experimental/**",
        "docs/cli.md",
        "docs/testing/**",
        "docs/backlog/**",
        "docs/engineering/**",
        "CHANGELOG.md",
    ),
    "phase": (
        "calibration/**",
        "docs/validation/**",
        "docs/gates/**",
        "docs/reports/**",
        "tests/fixtures/**",
        "tests/baseline_code*.py",
        "tests/test_v0511_identity.py",
        "tests/test_lock_compat.py",
        "tests/test_canonical_lock.py",
        "tests/test_codehash.py",
        "tests/test_holdout*.py",
        "scripts/verify_locked_tags.py",
        "scripts/lock_compat_snapshot.py",
    ),
    "guarded": (
        "src/refute/__init__.py",
        "pyproject.toml",
        "uv.lock",
        ".github/**",
        ".claude/**",
        ".gitattributes",
        ".python-version",
        ".pre-commit-config.yaml",
        "scripts/lane.py",
        "scripts/ci_*.py",
        "scripts/commit_checked.py",
        "tests/conftest.py",
        "tests/test_lane*.py",
        "tests/test_command_guard.py",
        "tests/test_commit_checked.py",
        "tests/test_ci_*.py",
        "tests/vm/**",
        "README*.md",
        "CITATION.cff",
        ".zenodo.json",
        "LICENSE",
        "docs/sources/**",
        "CLAUDE.md",
        "ROADMAP.md",
    ),
}
CONDITIONAL = {
    "free": ("tests/", "scripts/", "scripts/vm/", "docs/maintenance/", "docs/plans/"),
    "phase": ("src/refute/", "docs/plans/", "tests/"),
    "guarded": ("scripts/", "docs/maintenance/"),
}
WORDS = {
    "free": (".py",),
    "phase": ("src/refute/__init__.py", ".py", "RECORDED_VALUE_TESTS", "scripts/ci_plan.py"),
    "guarded": ("phase",),
}

STATUSES = ("A", "M", "D", "RO", "RN")  # added, modified, deleted, a rename's old and new name


class LaneError(Exception):
    """A git error, an unreadable record, or a refused range: the check fails."""


def match(path: str, pattern: str) -> bool:
    """Segment-aware: ``*`` stays inside one segment; ``dir/**`` matches everything under it."""
    if pattern.endswith("/**"):
        return path.startswith(pattern[:-2]) and len(path) > len(pattern) - 2
    ps, qs = path.split("/"), pattern.split("/")
    return len(ps) == len(qs) and all(
        fnmatch.fnmatchcase(p, q) for p, q in zip(ps, qs, strict=True)
    )


def classify(path: str, status: str, recorded: frozenset[str] = frozenset()) -> str:
    """The class of one path. Raises ``LaneError`` on an unknown status."""
    if status not in STATUSES:
        raise LaneError(f"{path}: unknown status {status!r}")
    p = path
    renamed = status in ("RO", "RN")
    base = {"RO": "D", "RN": "A"}.get(status, status)
    free_src = NAMED["free"][:3]
    if p.startswith("src/refute/") and not (
        any(match(p, f) for f in free_src) or p == "src/refute/__init__.py"
    ):
        return "phase"
    if any(match(p, x) for x in NAMED["phase"]) or p in recorded:
        return "phase"
    if p.startswith("docs/plans/") and base in ("M", "D"):
        return "phase"
    if p.startswith("tests/") and not p.endswith(".py"):
        return "phase"
    if any(match(p, x) for x in NAMED["guarded"]):
        return "guarded"
    if p.startswith("tests/") and (base == "D" or renamed):
        return "guarded"  # a deleted or renamed test file
    if p.startswith("scripts/") and base in ("M", "D"):
        return "guarded"  # every existing file under scripts/ not named as phase
    if p.startswith("docs/maintenance/") and base in ("M", "D"):
        return "guarded"
    if any(match(p, x) for x in NAMED["free"]):
        return "free"
    if p.startswith("tests/") and p.endswith(".py") and base in ("A", "M"):
        return "free"
    if p.startswith("scripts/") and not p.startswith("scripts/vm/") and base == "A":
        return "free"
    if p.startswith("docs/maintenance/") and base == "A":
        return "free"
    if p.startswith("docs/plans/") and base == "A":
        return "free"
    return "guarded"


STRICTNESS = {"free": 0, "guarded": 1, "phase": 2}


def strictest(classes: list[str]) -> str:
    return max(classes, key=STRICTNESS.__getitem__) if classes else "free"


# --- records read from a snapshot ---------------------------------------------------------------


def recorded_value_tests(ci_plan: str | None) -> frozenset[str]:
    """``RECORDED_VALUE_TESTS`` from a snapshot's scripts/ci_plan.py (absent file: none)."""
    if ci_plan is None:
        return frozenset()
    m = re.search(r"^RECORDED_VALUE_TESTS = \((.*?)^\)", ci_plan, flags=re.S | re.M)
    if not m:
        raise LaneError(f"{CI_PLAN}: RECORDED_VALUE_TESTS not found")
    return frozenset(re.findall(r'"([^"]+)"', m.group(1)))


@dataclass(frozen=True)
class PhaseState:
    open: bool
    issue: int | None = None
    since: str | None = None  # the UTC timestamp the phase opened


def phase_state(roadmap: str | None) -> PhaseState:
    """From the paragraph under ``## Current phase``. Raises ``LaneError`` unless it has one of
    the two forms."""
    if roadmap is None:
        raise LaneError("ROADMAP.md is missing")
    lines = roadmap.splitlines()
    try:
        k = lines.index("## Current phase")
    except ValueError as error:
        raise LaneError("ROADMAP.md has no '## Current phase'") from error
    para: list[str] = []
    for line in lines[k + 1 :]:
        if not line.strip():
            if para:
                break
            continue
        if line.startswith("#"):
            break
        para.append(line.strip())
    text = " ".join(para)
    if text.startswith(CLOSED):
        return PhaseState(open=False)
    m = OPEN.match(text)
    issue = PHASE_ISSUE.search(text)
    if m and issue:
        return PhaseState(open=True, issue=int(issue.group(1)), since=m.group(2))
    raise LaneError("ROADMAP.md: the line under '## Current phase' has neither form")


def open_locks(text: str | None) -> list[str]:
    """The claim ids in calibration/OPEN-LOCKS.json (a JSON list of non-empty strings)."""
    if text is None:
        raise LaneError(f"{OPEN_LOCKS} is missing")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise LaneError(f"{OPEN_LOCKS} does not parse: {error}") from error
    if not isinstance(data, list) or not all(isinstance(x, str) and x for x in data):
        raise LaneError(f"{OPEN_LOCKS} must be a JSON list of claim ids")
    return data


def trailers(message: str) -> list[tuple[str, str]]:
    """The final trailer block: the last paragraph, when the message has more than one and every
    line of it is ``Key: value``. Anything else gives no trailer."""
    paras = [p for p in re.split(r"\n[ \t]*\n", message.strip("\n")) if p.strip()]
    if len(paras) < 2:
        return []
    out = []
    for line in paras[-1].splitlines():
        m = TRAILER_LINE.match(line)
        if not m:
            return []
        out.append((m.group(1), m.group(2)))
    return out


# --- the check ----------------------------------------------------------------------------------


@dataclass
class Snapshot:
    """What the check reads from one side of a change (``None``: the path is absent)."""

    roadmap: str | None = None
    locks: str | None = None
    log: tuple[str, bytes] | None = None  # (mode, bytes)
    ci_plan: str | None = None


@dataclass
class Change:
    paths: list[tuple[str, str]]  # (path, status)
    message: str
    parent: Snapshot
    own: Snapshot
    tree: str = ""  # the landed commit's tree (empty: the comment is not read)
    errors: list[str] = field(default_factory=list)


CommentReader = Callable[[str], dict]


def _first_line(body: str) -> str:
    lines = (body or "").lstrip("\ufeff").splitlines()
    return lines[0].strip() if lines else ""


def check_approval(cid: str, tree: str, phase: PhaseState, read: CommentReader) -> list[str]:
    """D1: the comment a Lane-Approval trailer names."""
    c = read(cid)
    problems = []
    if (c.get("user") or {}).get("login") != MAINTAINER:
        problems.append(f"Lane-Approval {cid}: not the maintainer's comment")
    if not c.get("created_at") or c.get("created_at") != c.get("updated_at"):
        problems.append(f"Lane-Approval {cid}: the comment was edited")
    issue_url = c.get("issue_url") or ""
    first = _first_line(c.get("body") or "")
    if not phase.open:
        if not issue_url.endswith(f"/issues/{GOVERNANCE_ISSUE}"):
            problems.append(f"Lane-Approval {cid}: not a comment in #{GOVERNANCE_ISSUE}")
        if first != f"LANE-APPROVAL {tree}":
            problems.append(f"Lane-Approval {cid}: the first line is not 'LANE-APPROVAL {tree}'")
    else:
        if not issue_url.endswith(f"/issues/{phase.issue}"):
            problems.append(f"Lane-Approval {cid}: not a comment in the phase's issue")
        if not phase.since or (c.get("created_at") or "") < phase.since:
            problems.append(f"Lane-Approval {cid}: posted before the phase opened")
        if not TOKEN_LINE.match(first):
            problems.append(f"Lane-Approval {cid}: the first line is not '<TOKEN> <commit sha>'")
    return problems


def check(change: Change, read: CommentReader | None, remote: bool = True) -> dict:
    """The problems of one change (empty: it passes) and its classes. ``remote`` is False at
    commit time (no network): the comment is not read there."""
    problems = list(change.errors)
    try:
        recorded = recorded_value_tests(change.parent.ci_plan) | recorded_value_tests(
            change.own.ci_plan
        )
    except LaneError as error:
        problems.append(str(error))
        recorded = frozenset()
    classes = []
    for p, s in change.paths:
        try:
            classes.append((p, s, classify(p, s, recorded)))
        except LaneError as error:
            problems.append(str(error))
            classes.append((p, s, "phase"))
    try:
        po, pn = phase_state(change.parent.roadmap), phase_state(change.own.roadmap)
        phase = pn if pn.open else po
    except LaneError as error:
        problems.append(str(error))
        phase = None
    block = trailers(change.message)
    approvals = [v for k, v in block if k == "Lane-Approval"]
    claims = [v for k, v in block if k == "Open-Lock"]

    # phase paths and approvals
    need_approval = False
    for p, s, c in classes:
        if c == "guarded":
            need_approval = True
        elif c == "phase":
            if phase is None:
                continue  # already a problem
            if not phase.open:
                if p.startswith("docs/plans/") and s == "M":
                    need_approval = True
                else:
                    problems.append(f"{p}: phase, and no phase is open")
    if need_approval:
        if len(approvals) != 1 or not approvals[0].isdigit():
            problems.append(
                "a path needs approval: the final trailer block must hold "
                "'Lane-Approval: <comment id>' exactly once"
            )
        elif remote and phase is not None:
            if read is None:
                problems.append("Lane-Approval: the comment cannot be read (no GitHub token)")
            elif not change.tree:
                problems.append("Lane-Approval: the landed tree is unknown")
            else:
                try:
                    problems += check_approval(approvals[0], change.tree, phase, read)
                except Exception as error:  # noqa: BLE001 - any error fails
                    problems.append(f"Lane-Approval {approvals[0]}: cannot read ({error})")

    # open locks (D3)
    try:
        old_locks = open_locks(change.parent.locks)
        new_locks = open_locks(change.own.locks)
    except LaneError as error:
        problems.append(str(error))
        old_locks, new_locks = [], []
    listed = set(old_locks) | set(new_locks)
    touches_code = any(
        p.startswith("src/") or p in ("pyproject.toml", "uv.lock") for p, _ in change.paths
    )
    if listed and touches_code and not set(claims) & listed:
        problems.append(
            "an open lock is listed and the change touches src/, pyproject.toml or uv.lock "
            "without an Open-Lock trailer for a listed claim"
        )
    for claim in sorted(set(old_locks) - set(new_locks)):
        if claim not in claims:
            problems.append(f"{OPEN_LOCKS}: claim {claim!r} removed without 'Open-Lock: {claim}'")

    # the engineering log
    for p, _s in change.paths:
        if p != ENGINEERING_LOG:
            continue
        new = change.own.log
        old = change.parent.log
        if new is None:
            problems.append(f"{ENGINEERING_LOG}: deleted")
        elif new[0] not in REGULAR_MODES:
            problems.append(f"{ENGINEERING_LOG}: not a regular file (mode {new[0]})")
        elif old is not None and not new[1].startswith(old[1]):
            problems.append(f"{ENGINEERING_LOG}: the old content is not a prefix of the new")
    return {
        "problems": problems,
        "strictest": strictest([c for _, _, c in classes]),
        "classes": [[p, s, c] for p, s, c in classes],
    }


# --- git ----------------------------------------------------------------------------------------


def git(root: Path, *args: str) -> bytes:
    out = subprocess.run(["git", *args], cwd=root, capture_output=True, check=False)  # noqa: S603,S607
    if out.returncode != 0:
        raise LaneError(f"git {args[0]} failed: {out.stderr.decode(errors='replace').strip()}")
    return out.stdout


def repo_root() -> Path:
    out = subprocess.run(  # noqa: S603,S607
        ["git", "rev-parse", "--show-toplevel"], capture_output=True, check=False
    )
    if out.returncode != 0:
        raise LaneError("not inside a git repository")
    return Path(out.stdout.decode().strip())


def _decode(raw: bytes) -> str:
    return raw.decode("utf-8", errors="surrogateescape")


def read_path(root: Path, rev: str, path: str) -> tuple[str, bytes] | None:
    """(mode, bytes) of ``path`` at ``rev`` (``:index`` for the index); None when absent. A git
    error raises, so it is never taken for an absent file."""
    if rev == ":index":
        listing = git(root, "ls-files", "-s", "-z", "--", path)
        entries = [e for e in listing.split(b"\0") if e]
        if not entries:
            return None
        mode, sha, _stage = _decode(entries[0].split(b"\t", 1)[0]).split()
    else:
        listing = git(root, "ls-tree", "-z", rev, "--", path)
        entries = [e for e in listing.split(b"\0") if e]
        if not entries:
            return None
        mode, kind, sha = _decode(entries[0].split(b"\t", 1)[0]).split()
        if kind != "blob":
            raise LaneError(f"{path} at {rev} is a {kind}, not a file")
    return mode, git(root, "cat-file", "blob", sha)


def _text(entry: tuple[str, bytes] | None) -> str | None:
    return None if entry is None else entry[1].decode("utf-8")


def snapshot(root: Path, rev: str | None) -> Snapshot:
    if rev is None:
        return Snapshot()
    return Snapshot(
        roadmap=_text(read_path(root, rev, "ROADMAP.md")),
        locks=_text(read_path(root, rev, OPEN_LOCKS)),
        log=read_path(root, rev, ENGINEERING_LOG),
        ci_plan=_text(read_path(root, rev, CI_PLAN)),
    )


def name_status(raw: bytes) -> list[tuple[str, str]]:
    """``--name-status -z -M`` output; a rename gives RO (old) and RN (new), a copy A (new), a
    type change M; anything else raises."""
    fields = [_decode(f) for f in raw.split(b"\0")]
    out: list[tuple[str, str]] = []
    k = 0
    while k < len(fields) and fields[k]:
        st = fields[k]
        if st[:1] == "R":
            out += [(fields[k + 1], "RO"), (fields[k + 2], "RN")]
            k += 3
        elif st[:1] == "C":
            out.append((fields[k + 2], "A"))
            k += 3
        elif st[:1] in ("A", "M", "D", "T"):
            out.append((fields[k + 1], {"T": "M"}.get(st[:1], st[:1])))
            k += 2
        else:
            raise LaneError(f"unknown change status {st!r}")
    return out


def activation(root: Path, rev: str) -> str | None:
    """The activation commit in ``rev``'s history (inclusive): the first commit whose ROADMAP.md
    holds the record; None before it. An invalid record raises."""
    listed = git(root, "log", "--reverse", "--format=%H", f"-S{IN_FORCE_WORDS}", rev, "--",
                 "ROADMAP.md").decode().split()  # fmt: skip
    for a in listed:
        text = _text(read_path(root, a, "ROADMAP.md"))
        if text is None or IN_FORCE_WORDS not in text:
            continue
        found = IN_FORCE.findall(text)
        if len(found) != 1:
            raise LaneError(f"activation record at {a}: not exactly one valid 'lanes in force'")
        sha = found[0]
        kind = subprocess.run(  # noqa: S603,S607
            ["git", "cat-file", "-t", sha], cwd=root, capture_output=True, check=False
        )
        if kind.returncode != 0 or kind.stdout.strip() != b"commit":
            raise LaneError(f"activation record at {a}: {sha} is not a commit")
        anc = subprocess.run(  # noqa: S603,S607
            ["git", "merge-base", "--is-ancestor", sha, a], cwd=root, check=False
        )
        if anc.returncode != 0:
            raise LaneError(f"activation record at {a}: {sha} is not an ancestor")
        return a
    return None


def parents(root: Path, sha: str) -> list[str]:
    return git(root, "rev-list", "--parents", "-n", "1", sha).decode().split()[1:]


def commit_change(root: Path, sha: str) -> tuple[Change, bool]:
    """The change one (non-merge) commit makes, and whether the lanes are in force for it."""
    ps = parents(root, sha)
    if len(ps) != 1:
        raise LaneError(f"{sha}: a merge or a root commit is not checked")
    parent = ps[0]
    forced = activation(root, parent) is not None
    raw = git(root, "diff-tree", "--no-commit-id", "-r", "-M", "--name-status", "-z", parent, sha)
    change = Change(
        paths=name_status(raw),
        message=git(root, "log", "-1", "--format=%B", sha).decode("utf-8", errors="replace"),
        parent=snapshot(root, parent),
        own=snapshot(root, sha),
        tree=git(root, "rev-parse", f"{sha}^{{tree}}").decode().strip(),
    )
    return change, forced


def staged_change(root: Path, message: str) -> tuple[Change, bool]:
    """The change the index makes against HEAD (the commit-time check), and whether in force."""
    has_head = (
        subprocess.run(  # noqa: S603,S607
            ["git", "rev-parse", "--verify", "-q", "HEAD"], cwd=root, capture_output=True
        ).returncode
        == 0
    )
    forced = activation(root, "HEAD") is not None if has_head else False
    raw = git(root, "diff", "--cached", "-M", "--name-status", "-z")
    change = Change(
        paths=name_status(raw),
        message=message,
        parent=snapshot(root, "HEAD" if has_head else None),
        own=snapshot(root, ":index"),
    )
    return change, forced


def github_reader(repo: str, token: str) -> CommentReader:
    def read(comment_id: str) -> dict:
        req = urllib.request.Request(  # noqa: S310 - a fixed https URL
            f"https://api.github.com/repos/{repo}/issues/comments/{comment_id}",
            headers={
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {token}",
                "X-GitHub-Api-Version": "2022-11-28",
            },
        )
        with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310
            return json.loads(resp.read().decode("utf-8"))

    return read


def check_commit(root: Path, sha: str, read: CommentReader | None) -> dict:
    try:
        change, forced = commit_change(root, sha)
        result = check(change, read)
    except Exception as error:  # noqa: BLE001 - any error fails the check
        return {"commit": sha, "in_force": True, "problems": [f"error: {error}"]}
    return {"commit": sha, "in_force": forced, **result}


def ci_range(root: Path, env: dict[str, str]) -> list[str]:
    """D2: the commits a push or a pull request introduces; refused ranges raise."""
    event = env.get("EVENT", "")
    if event == "push":
        sha, before = env.get("SHA", ""), env.get("BEFORE", "")
        if not before or before == ZERO:
            raise LaneError("push: 'before' is absent or all zeros")
        if env.get("FORCED", "") == "true":
            raise LaneError("push: a forced push")
        anc = subprocess.run(  # noqa: S603,S607
            ["git", "merge-base", "--is-ancestor", before, sha], cwd=root, check=False
        )
        if anc.returncode != 0:
            raise LaneError("push: not a fast-forward of 'before'")
        lo, hi = before, sha
    elif event == "pull_request":
        lo, hi = env.get("PR_BASE", ""), env.get("PR_HEAD", "")
        if not lo or not hi:
            raise LaneError("pull_request: base or head missing")
    else:
        return []
    shas = git(root, "rev-list", "--reverse", f"{lo}..{hi}").decode().split()
    if event == "push" and not shas:
        raise LaneError("push: no new commit (a reset to an ancestor?)")
    merges = git(root, "rev-list", "--min-parents=2", f"{lo}..{hi}").decode().split()
    if merges:
        raise LaneError(f"the range holds a merge commit: {merges[0]}")
    return shas


def main(argv: list[str]) -> int:
    try:
        root = repo_root()
    except LaneError as error:
        print(json.dumps({"ok": False, "error": str(error)}))
        return 1
    if len(argv) >= 2 and argv[0] == "classify":
        status = argv[2] if len(argv) > 2 else "M"
        recorded = recorded_value_tests(_text(read_path(root, "HEAD", CI_PLAN)))
        print(classify(argv[1], status, recorded))
        return 0
    if argv and argv[0] in ("commit", "ci"):
        token = os.environ.get("GITHUB_TOKEN", "")
        repo = os.environ.get("GITHUB_REPOSITORY", "klucilla/refute")
        read = github_reader(repo, token) if token else None
        try:
            if argv[0] == "commit":
                if len(argv) != 2:
                    print(__doc__)
                    return 2
                shas = [argv[1]]
            else:
                shas = ci_range(root, dict(os.environ))
        except LaneError as error:
            print(json.dumps({"ok": False, "error": str(error)}))
            return 1
        results = [check_commit(root, s, read) for s in shas]
        failed = [r for r in results if r["in_force"] and r["problems"]]
        print(json.dumps({"ok": not failed, "results": results}, indent=1))
        return 1 if failed else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
