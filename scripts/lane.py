"""The lane of a change (CLAUDE.md, "## Two lanes"; Process diet 3, adopted in #218, comment
7293536206; fixed under PD3-FIX-1, comment 7296319123). The standard library only: CI runs it on
the runner's own python3, from the trusted revision, against the candidate's git objects.

    python scripts/lane.py classify <path> [<status>]   # the class of one path at HEAD
    python scripts/lane.py commit <sha>                  # check one commit (reads the comments)
    python scripts/lane.py ci                            # the lane job: a push's or a PR's commits

The repository is the one holding the current directory (``git rev-parse --show-toplevel``); the
script's own location is never used, so the trusted copy can run from anywhere. Candidate files
are read as git objects (data), never imported or run.

**Classes** (Two lanes, section 2.1). ``classify`` gives ``phase``, ``guarded`` or ``free``; a path
matching no pattern is ``guarded``. Patterns match by path segment (``*`` never crosses ``/``;
``dir/**`` is everything under ``dir/``). The named ``phase`` paths, then the named ``guarded``
paths (``tests/vm/**`` included) come before the generic rules. ``RULE_TEXT`` is the text of the
three lists word for word; ``NAMED``, ``CONDITIONAL`` and ``WORDS`` hold, per class, every name the
text puts in backticks (tests compare them class by class). ``RECORDED_VALUE_TESTS`` is read from
``scripts/ci_plan.py`` in the parent's and the commit's snapshot, accepted only as one literal
tuple assignment (any other binding is an error); a path in either is ``phase``. A rename keeps
its status for both names: a renamed test file (either name under ``tests/``) is ``guarded``;
otherwise the old name is classified as deleted and the new as added. A copy's destination is
added. An error never passes: the path is ``phase`` and the error is a problem.

**Trailers** are Git's own: the message is cleaned as ``git commit`` cleans it (``git
stripspace``) and parsed by ``git interpret-trailers --parse --no-divider``.

**Conditions** (sections 2.1, 2.3, "Open locks", the run rule; Working mode (v0.3), item 1). They
add up per path:

- **Approval** (PD3-FIX-1, D1): a ``guarded`` path, or outside an open phase a modified file under
  ``docs/plans/``, needs exactly one ``Lane-Approval: <comment id>`` trailer. Only then is the
  comment read. Its first line is compared literally (a CRLF line end aside). Outside an open
  phase it must be in #218, by the maintainer, never edited, with the first line
  ``LANE-APPROVAL <tree sha>`` of the landed tree. In an open phase it must be by the maintainer,
  never edited, in the phase's issue, posted after the phase opened (at the opening instant only
  the opening comment itself), with a first line ``<TOKEN> <40-hex commit sha>``; whether it
  covers the edit is conduct, named in the commit message. A missing token, an API error or any
  mismatch fails.
- **Phase:** a ``phase`` path needs an open phase.
- **Opening** (PD3-FIX-2, item 2): when the commit's ROADMAP.md opens a phase or changes the open
  phase's identity, the linked opening comment must be the maintainer's, never edited, in that
  issue, posted at the stated instant, with the first line exactly
  ``OPEN-<PHASE-ID> <charter commit>``: ``<PHASE-ID>`` is ``V`` and the version's digits
  (``v0.5.15`` gives ``V0515``), and the SHA is the charter's commit that the paragraph cites
  (``the charter's commit `<sha>```, exactly once), a commit in the history.
- **Open locks** (D3): once in force, ``calibration/OPEN-LOCKS.json`` must be a regular file that
  parses (a JSON list of claim ids) in the parent and in the commit. While either lists a claim, a
  change to ``src/**``, ``pyproject.toml`` or ``uv.lock`` needs ``Open-Lock: <claim id>`` for a
  listed claim. Removing a claim needs ``Open-Lock: <that claim>``; deleting the file fails.
- **Engineering log:** ``docs/engineering/log.jsonl`` stays a regular file whose old content is a
  prefix of the new; deleting it fails.

**A phase is open** (the paragraph under ``## Current phase`` in ROADMAP.md): it begins
``**No phase is open.**`` (closed), or ``**v<version> <name>.** Open since <UTC timestamp>`` (a
real date) and links the opening comment as
``https://github.com/klucilla/refute/issues/<n>#issuecomment-<id>`` (open). Anything else is an
error. Both the parent's and the commit's ROADMAP.md must parse; the commit is in an open phase
when either is open.

**In force** (the "Applies" paragraph): the activation record is a ROADMAP.md line exactly
``Lanes in force from `<sha>`.``, added by a commit whose only parent is ``<sha>``, which changes
only ROADMAP.md and there only adds that line (and blank lines); any other line that begins
``Lanes in force from`` is an error. ROADMAP.md is read at every commit of the history (one
``git cat-file --batch``), never found by a pickaxe search. A commit is checked when the
activation commit is in its parent's history; removing the record later does not end enforcement.
Every git exit status is checked before its output is used.

**The lane job** (D2): on a push, ``before`` must be present and non-zero, an ancestor of the new
tip (a fast-forward, not forced), and the range must hold new commits and no merge commit; on a pull
request, the range ``base..head`` must hold no merge commit. When the trusted base is active, the
range's first parent must descend from the activation commit (a branch forked before activation is
refused). Each commit is checked against its parent. The workflow repeats the range rules in its
own wrapper, and runs the trusted copy from a worktree of the trusted revision in the runner's
temporary folder, so an older checker that takes its repository from its own location works too.
The checks guard against mistakes and accidental bypass, not against a committer who crafts
commits or edits the workflow on purpose (PD3-FIX-2, item 1; docs/plans/process-diet-3-impl/
limits.md).

Exit code: 0 when every checked commit passes, 1 when one fails or the range is refused, 2 on a
usage error.
"""

from __future__ import annotations

import ast
import difflib
import fnmatch
import json
import os
import re
import subprocess
import sys
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

MAINTAINER = "klucilla"
REPO = "klucilla/refute"
GOVERNANCE_ISSUE = 218
API_ISSUE = f"https://api.github.com/repos/{REPO}/issues/"
OPEN_LOCKS = "calibration/OPEN-LOCKS.json"
ENGINEERING_LOG = "docs/engineering/log.jsonl"
CI_PLAN = "scripts/ci_plan.py"
ZERO = "0" * 40
ACTIVATION_WORDS = re.compile(r"lanes\s+in\s+force\s+from", re.IGNORECASE)
ACTIVATION_LINE = re.compile(r"Lanes in force from `([0-9a-f]{40})`\.")  # used with fullmatch
TOKEN_LINE = re.compile(r"^[A-Z][A-Z0-9-]* [0-9a-f]{40}$")
CLOSED = "**No phase is open.**"
OPEN = re.compile(r"^\*\*(v\d+(?:\.\d+)+ [^*]*\S\.)\*\* Open since (\S+?Z)\b")
OPENING_LINK = re.compile(
    r"https://github\.com/klucilla/refute/issues/(\d+)#issuecomment-(\d+)(?![0-9A-Za-z])"
)
ANY_ISSUE_LINK = re.compile(r"https?://[^)\s]*/issues/\d+#issuecomment-\d+")
CHARTER = re.compile(r"the charter's commit `([0-9a-f]{40})`")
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
    return _match(path, pattern)


def _match(path: str, pattern: str) -> bool:
    if pattern.endswith("/**"):
        return path.startswith(pattern[:-2]) and len(path) > len(pattern) - 2
    ps, qs = path.split("/"), pattern.split("/")
    return len(ps) == len(qs) and all(
        fnmatch.fnmatchcase(p, q) for p, q in zip(ps, qs, strict=True)
    )


def classify(path: str, status: str, recorded: frozenset[str] = frozenset()) -> str:
    """The class of one path. Raises ``LaneError`` on an unknown status. The path is also
    classified in lower case and the strictest class is kept: a wrong letter case (which a
    case-insensitive disk accepts) never makes a path looser (PD3-FIX-5, item 2, B3)."""
    if status not in STATUSES:
        raise LaneError(f"{path}: unknown status {status!r}")
    first = _classify(path, status, recorded)
    if path == path.lower():
        return first
    return strictest([first, _classify(path.lower(), status, recorded, fold=True)])


def _classify(path: str, status: str, recorded: frozenset[str], fold: bool = False) -> str:
    """One pass; with ``fold`` the path is already lower-cased and every pattern, name and
    recorded entry is compared lower-cased too (the prefixes below are lower case)."""
    if fold:
        recorded = frozenset(r.lower() for r in recorded)

    def match(p: str, x: str) -> bool:  # the case-folding view of the module's match
        return _match(p, x.lower() if fold else x)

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
    if any(match(p, x) for x in NAMED["guarded"]):
        return "guarded"
    if p.startswith("docs/plans/") and base in ("M", "D"):
        return "phase"
    if p.startswith("tests/") and not p.endswith(".py"):
        return "phase"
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


RVT = "RECORDED_VALUE_TESTS"
RVT_ENTRY = re.compile(r"tests/[A-Za-z0-9_]+\.py")


def _bindings(tree: ast.AST) -> list[ast.AST]:
    """Every node anywhere in the module that binds or deletes ``RECORDED_VALUE_TESTS``."""
    found: list[ast.AST] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and node.id == RVT and not isinstance(node.ctx, ast.Load):
            found.append(node)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            # a wildcard import can rebind any name: it counts as a binding
            if any(a.name == "*" or (a.asname or a.name.split(".")[0]) == RVT for a in node.names):
                found.append(node)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if node.name == RVT:
                found.append(node)
        elif isinstance(node, (ast.Global, ast.Nonlocal)) and RVT in node.names:
            found.append(node)
        elif isinstance(node, ast.arg) and node.arg == RVT:
            found.append(node)
        elif isinstance(node, ast.ExceptHandler) and node.name == RVT:
            found.append(node)
        elif isinstance(node, (ast.MatchAs, ast.MatchStar)) and node.name == RVT:
            found.append(node)
        elif isinstance(node, ast.MatchMapping) and node.rest == RVT:
            found.append(node)
    return found


def recorded_value_tests(ci_plan: str | None) -> frozenset[str]:
    """``RECORDED_VALUE_TESTS`` from a snapshot's scripts/ci_plan.py (absent file: none). It is
    accepted only as one top-level ``RECORDED_VALUE_TESTS = (<string literals>,)``: one plain
    assignment to that one name, of a literal tuple of strings, and no other binding of the name
    anywhere in the module (an augmented, annotated or unpacking assignment, an import, a loop or
    ``with`` target, a ``del``, ...). Anything else raises (PD3-FIX-2, item 4)."""
    if ci_plan is None:
        return frozenset()
    try:
        tree = ast.parse(ci_plan)
    except SyntaxError as error:
        raise LaneError(f"{CI_PLAN} does not parse: {error}") from error
    bindings = _bindings(tree)
    assigns = [
        n
        for n in tree.body
        if isinstance(n, ast.Assign)
        and len(n.targets) == 1
        and isinstance(n.targets[0], ast.Name)
        and n.targets[0].id == RVT
    ]
    if len(bindings) != 1 or len(assigns) != 1 or bindings[0] is not assigns[0].targets[0]:
        raise LaneError(f"{CI_PLAN}: {RVT} is not bound exactly once, by one plain assignment")
    value = assigns[0].value
    if not isinstance(value, ast.Tuple) or not all(
        isinstance(e, ast.Constant) and isinstance(e.value, str) for e in value.elts
    ):
        raise LaneError(f"{CI_PLAN}: {RVT} is not a literal tuple of strings")
    entries = [e.value for e in value.elts]
    bad = [e for e in entries if not RVT_ENTRY.fullmatch(e)]
    if bad:
        # PD3-FIX-5, item 2, B4: every entry names one file tests/<name>.py
        raise LaneError(f"{CI_PLAN}: {RVT} entries that are not tests/<name>.py: {bad!r}")
    return frozenset(entries)


def parse_time(text: str) -> datetime:
    try:
        return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)
    except (TypeError, ValueError) as error:
        raise LaneError(f"not a UTC timestamp: {text!r}") from error


@dataclass(frozen=True)
class PhaseState:
    open: bool
    name: str | None = None
    issue: int | None = None
    since: str | None = None  # the UTC timestamp the phase opened
    comment: str | None = None  # the opening comment's id
    charter: str | None = None  # the charter's commit ROADMAP.md cites

    @property
    def version(self) -> str:
        """The full dotted version: ``v0.5.15 ...`` gives ``v0.5.15``. It alone decides whether
        a change switches phases (PD3-FIX-5, item 2)."""
        return (self.name or "").split(" ", 1)[0]

    @property
    def phase_id(self) -> str:
        """``V`` and the version's digits: ``v0.5.15 ...`` gives ``V0515`` (PD3-FIX-2, item 2).
        Used in comment tokens only; two versions can share it (``v0.5.14``, ``v0.51.4``)."""
        return "V" + self.version[1:].replace(".", "")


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
    links = ANY_ISSUE_LINK.findall(text)
    link = OPENING_LINK.search(text)
    charters = CHARTER.findall(text)
    if m and re.search(r"\bclosed\b", text, re.IGNORECASE):
        # PD3-FIX-5, item 2, A3: an open form that says "closed" is neither form
        raise LaneError("ROADMAP.md: the open-phase paragraph says 'closed'")
    if m and link and links and links[0] == link.group(0):
        parse_time(m.group(2))  # a real date
        if len(charters) != 1:
            raise LaneError("ROADMAP.md: the open phase does not cite its charter's commit once")
        return PhaseState(
            open=True,
            name=m.group(1),
            issue=int(link.group(1)),
            since=m.group(2),
            comment=link.group(2),
            charter=charters[0],
        )
    raise LaneError("ROADMAP.md: the line under '## Current phase' has neither form")


def open_locks(entry: tuple[str, bytes] | None) -> list[str]:
    """The claim ids in calibration/OPEN-LOCKS.json, a regular file holding a JSON list of
    non-empty strings."""
    if entry is None:
        raise LaneError(f"{OPEN_LOCKS} is missing")
    mode, data = entry
    if mode not in REGULAR_MODES:
        raise LaneError(f"{OPEN_LOCKS} is not a regular file (mode {mode})")
    try:
        value = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise LaneError(f"{OPEN_LOCKS} does not parse: {error}") from error
    if not isinstance(value, list) or not all(isinstance(x, str) and x for x in value):
        raise LaneError(f"{OPEN_LOCKS} must be a JSON list of claim ids")
    return value


def parse_trailers(message: str) -> list[tuple[str, str]]:
    """Git's own trailers of a commit message: cleaned as ``git commit`` cleans it, then parsed
    by ``git interpret-trailers --parse``."""

    def run(*args: str, data: bytes) -> bytes:
        out = subprocess.run(  # noqa: S603,S607
            ["git", "-c", "trailer.separators=:", *args], input=data, capture_output=True
        )
        if out.returncode != 0:
            raise LaneError(f"git {args[0]} failed: {out.stderr.decode(errors='replace')}")
        return out.stdout

    cleaned = run("stripspace", data=message.encode("utf-8"))
    # --no-divider: a commit message has no patch, so '---' never ends it (PD3-FIX-2, item 4)
    parsed = run("interpret-trailers", "--parse", "--no-divider", data=cleaned).decode("utf-8")
    out = []
    for line in parsed.split("\n"):  # git's lines only: never str.splitlines (U+2028 etc.)
        if not line:
            continue
        key, sep, value = line.partition(":")
        if not sep:
            raise LaneError(f"an unreadable trailer line: {line!r}")
        out.append((key.strip(), value.strip()))
    return out


# --- the check ----------------------------------------------------------------------------------


@dataclass
class Snapshot:
    """What the check reads from one side of a change (``None``: the path is absent)."""

    roadmap: str | None = None
    locks: tuple[str, bytes] | None = None  # (mode, bytes)
    log: tuple[str, bytes] | None = None  # (mode, bytes)
    ci_plan: str | None = None
    errors: list[str] = field(default_factory=list)  # a text that could not be decoded
    # problems found in the snapshot (a missing ci_plan.py, a recorded-value entry that names no
    # file): reported by check, and failing once in force (PD3-FIX-5, item 2, B4 and B5)
    notes: list[str] = field(default_factory=list)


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
    """The first line, literal: only a CRLF line end is removed."""
    line = (body or "").split("\n", 1)[0]
    return line[:-1] if line.endswith("\r") else line


def _common(cid: str, c: dict, issue: int) -> list[str]:
    problems = []
    if (c.get("user") or {}).get("login") != MAINTAINER:
        problems.append(f"comment {cid}: not the maintainer's comment")
    if not c.get("created_at") or c.get("created_at") != c.get("updated_at"):
        problems.append(f"comment {cid}: the comment was edited")
    if (c.get("issue_url") or "") != f"{API_ISSUE}{issue}":
        problems.append(f"comment {cid}: not a comment in {REPO}#{issue}")
    return problems


def check_approval(
    cid: str, tree: str, phase: PhaseState, read: CommentReader, closing: bool = False
) -> list[str]:
    """D1: the comment a Lane-Approval trailer names. When the change closes the phase (its
    parent's ROADMAP.md has it open, its own has no phase open), the comment's first line must be
    ``CLOSE-<PHASE-ID> <40-hex sha>`` for the phase being closed (PD3-FIX-2, item 2)."""
    c = read(cid)
    first = _first_line(c.get("body") or "")
    if not phase.open:
        problems = _common(cid, c, GOVERNANCE_ISSUE)
        if first != f"LANE-APPROVAL {tree}":
            problems.append(f"comment {cid}: the first line is not 'LANE-APPROVAL {tree}'")
        return problems
    problems = _common(cid, c, phase.issue or -1)
    created = parse_time(c.get("created_at") or "")
    since = parse_time(phase.since or "")
    if created < since or (created == since and cid != phase.comment):
        problems.append(f"comment {cid}: not posted after the phase opened")
    if closing:
        if not re.fullmatch(rf"CLOSE-{re.escape(phase.phase_id)} [0-9a-f]{{40}}", first):
            problems.append(
                f"comment {cid}: the first line is not 'CLOSE-{phase.phase_id} <commit sha>'"
            )
    elif not TOKEN_LINE.match(first):
        problems.append(f"comment {cid}: the first line is not '<TOKEN> <commit sha>'")
    return problems


def check_opening(phase: PhaseState, read: CommentReader) -> list[str]:
    """A phase opened or changed: its linked opening comment, whose first line must be exactly
    ``OPEN-<PHASE-ID> <the charter's commit>`` as ROADMAP.md cites it (PD3-FIX-2, item 2)."""
    cid = phase.comment or ""
    c = read(cid)
    problems = _common(cid, c, phase.issue or -1)
    if parse_time(c.get("created_at") or "") != parse_time(phase.since or ""):
        problems.append(f"comment {cid}: not posted at the opening instant {phase.since}")
    expected = f"OPEN-{phase.phase_id} {phase.charter}"
    if _first_line(c.get("body") or "") != expected:
        problems.append(f"comment {cid}: the first line is not '{expected}'")
    return problems


def check(change: Change, read: CommentReader | None, remote: bool = True) -> dict:
    """The problems of one change (empty: it passes) and its classes. ``remote`` is False at
    commit time (no network): no comment is read there."""
    problems = list(change.errors) + change.parent.errors + change.own.errors
    problems += change.parent.notes + change.own.notes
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
        po = pn = phase = None
    try:
        block = parse_trailers(change.message)
    except LaneError as error:
        problems.append(str(error))
        block = []
    approvals = [v for k, v in block if k.lower() == "lane-approval"]
    claims = [v for k, v in block if k.lower() == "open-lock"]

    # an opened or changed phase: its opening comment
    if remote and pn is not None and pn.open and pn != po:
        if read is None:
            problems.append("the phase's opening comment cannot be read (no GitHub token)")
        else:
            try:
                problems += check_opening(pn, read)
            except Exception as error:  # noqa: BLE001 - any error fails
                problems.append(f"the phase's opening comment: cannot read ({error})")

    # phase paths and approvals
    need_approval = False
    for p, s, c in classes:
        if c == "guarded":
            need_approval = True
        elif c == "phase" and phase is not None and not phase.open:
            if p.startswith("docs/plans/") and s == "M":
                need_approval = True
            else:
                problems.append(f"{p}: phase, and no phase is open")
    if need_approval:
        if len(approvals) != 1 or not approvals[0].isdigit():
            problems.append(
                "a path needs approval: the trailers must hold 'Lane-Approval: <comment id>' "
                "exactly once"
            )
        elif remote and phase is not None:
            if read is None:
                problems.append("Lane-Approval: the comment cannot be read (no GitHub token)")
            elif not change.tree:
                problems.append("Lane-Approval: the landed tree is unknown")
            else:
                try:
                    # closing the open phase, or switching from it to another: the comment must
                    # be that phase's CLOSE comment (PD3-FIX-2, item 2; PD3-FIX-3, item 2)
                    # only the version identifier decides a switch: a correction of the open
                    # phase's title or text needs no CLOSE comment (PD3-FIX-4, item 1)
                    closing = (
                        po is not None
                        and po.open
                        and pn is not None
                        and (not pn.open or pn.version != po.version)
                    )
                    target = po if closing else phase
                    problems += check_approval(approvals[0], change.tree, target, read, closing)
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
    if any(p == ENGINEERING_LOG for p, _ in change.paths):
        new, old = change.own.log, change.parent.log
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


def is_ancestor(root: Path, a: str, b: str) -> bool:
    out = subprocess.run(  # noqa: S603,S607
        ["git", "merge-base", "--is-ancestor", a, b], cwd=root, capture_output=True, check=False
    )
    if out.returncode not in (0, 1):
        raise LaneError(f"git merge-base failed: {out.stderr.decode(errors='replace').strip()}")
    return out.returncode == 0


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


def _text(entry: tuple[str, bytes] | None, what: str = "a file") -> str | None:
    """The UTF-8 text of an entry; an undecodable one raises ``LaneError`` (it fails closed)."""
    if entry is None:
        return None
    try:
        return entry[1].decode("utf-8")
    except UnicodeDecodeError as error:
        raise LaneError(f"{what} is not valid UTF-8: {error}") from error


def snapshot(root: Path, rev: str | None) -> Snapshot:
    """One side of a change. A text that cannot be decoded is left out and recorded in
    ``errors``, which ``check`` reports and which makes the change fail as if in force
    (PD3-FIX-3, item 2)."""
    if rev is None:
        return Snapshot()
    snap = Snapshot(
        locks=read_path(root, rev, OPEN_LOCKS),
        log=read_path(root, rev, ENGINEERING_LOG),
    )
    for name, path in (("roadmap", "ROADMAP.md"), ("ci_plan", CI_PLAN)):
        try:
            setattr(snap, name, _text(read_path(root, rev, path), f"{path} at {rev}"))
        except LaneError as error:
            snap.errors.append(str(error))
    if snap.ci_plan is None and not any(CI_PLAN in e for e in snap.errors):
        # B5: after the root commit a missing scripts/ci_plan.py is an error, not "no list"
        snap.notes.append(f"{CI_PLAN} is missing at {rev}")
    elif snap.ci_plan is not None:
        # B4: every entry names a file present in this snapshot's tree
        try:
            entries = recorded_value_tests(snap.ci_plan)
        except LaneError:
            entries = frozenset()  # check reports the parse error itself
        for entry in sorted(entries):
            if read_path(root, rev, entry) is None:
                snap.notes.append(f"{RVT} names {entry}, which is not in the tree at {rev}")
    return snap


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


def parents(root: Path, sha: str) -> list[str]:
    return git(root, "rev-list", "--parents", "-n", "1", sha).decode().split()[1:]


def activation_record(text: str | None) -> str | None:
    """The SHA of the activation line of a ROADMAP.md, or None. Every line that contains the
    words "lanes in force from", in any letter case and anywhere in the line, is a candidate;
    there must be exactly one, and it must be exactly ``Lanes in force from `<40-hex>`.``, alone
    on its line; anything else raises (PD3-FIX-5, items 2 (A1) and 3)."""
    if text is None:
        return None
    lines = [x for x in text.splitlines() if ACTIVATION_WORDS.search(x)]
    if not lines:
        return None
    m = ACTIVATION_LINE.fullmatch(lines[0])
    if len(lines) != 1 or not m:
        raise LaneError("ROADMAP.md: a malformed or repeated 'Lanes in force from' line")
    return m.group(1)


_RECORDS: dict[str, str | None] = {}  # blob id -> the activation SHA its text records
_TEXTS: dict[str, str] = {}  # blob id -> its decoded text


def _batch(root: Path, mode: str, lines: list[str]) -> bytes:
    out = subprocess.run(  # noqa: S603,S607
        ["git", "cat-file", mode],
        cwd=root,
        input=("\n".join(lines) + "\n").encode("utf-8"),
        capture_output=True,
        check=False,
    )
    if out.returncode != 0:
        raise LaneError(f"git cat-file {mode} failed: {out.stderr.decode(errors='replace')}")
    return out.stdout


def _roadmap_blobs(root: Path, commits: list[str]) -> dict[str, str | None]:
    """For each commit, its ROADMAP.md blob id (None: no file); every blob's text is decoded
    into ``_TEXTS`` (an undecodable one raises)."""
    listing = _batch(root, "--batch-check=%(objectname) %(objecttype)",
                     [f"{c}:ROADMAP.md" for c in commits]).decode().split("\n")  # fmt: skip
    blobs: dict[str, str | None] = {}
    for c, line in zip(commits, listing, strict=False):
        parts = line.split()
        if len(parts) == 2 and parts[1] == "blob":
            blobs[c] = parts[0]
        elif line.endswith(" missing"):
            blobs[c] = None
        else:
            raise LaneError(f"ROADMAP.md at {c}: unexpected object listing {line!r}")
    if len(blobs) != len(commits):
        raise LaneError("ROADMAP.md: the object listing is incomplete")
    todo = sorted({b for b in blobs.values() if b and b not in _TEXTS})
    if todo:
        raw = _batch(root, "--batch", todo)
        k = 0
        for blob in todo:
            nl = raw.index(b"\n", k)
            name, kind, size = raw[k:nl].decode().split()
            if name != blob or kind != "blob":
                raise LaneError(f"git cat-file --batch: unexpected header for {blob}")
            body = raw[nl + 1 : nl + 1 + int(size)]
            k = nl + 1 + int(size) + 1
            _TEXTS[blob] = _text(("", body), f"ROADMAP.md blob {blob}") or ""
    return blobs


def _roadmap_records(root: Path, commits: list[str]) -> dict[str, str | None]:
    """For each commit, the activation SHA its ROADMAP.md records (None: none, or no file)."""
    blobs = _roadmap_blobs(root, commits)
    for b in {b for b in blobs.values() if b and b not in _RECORDS}:
        _RECORDS[b] = activation_record(_TEXTS[b])
    return {c: (_RECORDS[b] if b else None) for c, b in blobs.items()}


def earlier_openings(root: Path, rev: str) -> tuple[set[str], set[str]]:
    """The opening comment ids and the phase ids (and versions) that an ancestor's ROADMAP.md
    (``rev`` included) showed open. A historical text in another form is skipped."""
    commits = git(root, "rev-list", "--topo-order", rev).decode().split()
    blobs = _roadmap_blobs(root, commits)
    comments: set[str] = set()
    ids: set[str] = set()
    for b in {b for b in blobs.values() if b}:
        try:
            state = phase_state(_TEXTS[b])
        except LaneError:
            continue
        if state.open:
            comments.add(state.comment or "")
            ids |= {state.phase_id, state.version}
    return comments, ids


def reopening_errors(root: Path, change: Change, rev: str) -> list[str]:
    """PD3-FIX-5, item 2, A2: a phase opening (the commit's ROADMAP.md opens a phase whose
    version differs from the parent's, or the parent has none open) is refused when its opening
    comment, its phase id or its version was already open in an ancestor's ROADMAP.md (a closed
    phase does not reopen on its old comment)."""
    try:
        po, pn = phase_state(change.parent.roadmap), phase_state(change.own.roadmap)
    except LaneError:
        return []
    if not pn.open or (po.open and po.version == pn.version):
        return []
    comments, ids = earlier_openings(root, rev)
    problems = []
    if pn.comment in comments:
        problems.append(f"ROADMAP.md: the opening comment {pn.comment} already opened a phase")
    if pn.phase_id in ids or pn.version in ids:
        problems.append(f"ROADMAP.md: the phase {pn.version} ({pn.phase_id}) was already open")
    return problems


def _check_transition(root: Path, a: str, sha: str) -> None:
    """The activation commit's only parent is ``sha``, it touches only ROADMAP.md, and its
    change there only adds the record line (and blank lines)."""
    if parents(root, a) != [sha]:
        raise LaneError(f"activation record at {a}: {sha} is not its only parent")
    raw = git(root, "diff-tree", "--no-commit-id", "-r", "-M", "--name-status", "-z", sha, a)
    paths = name_status(raw)
    if paths != [("ROADMAP.md", "M")]:
        raise LaneError(f"activation record at {a}: the commit changes more than ROADMAP.md")
    _check_lines(
        _text(read_path(root, sha, "ROADMAP.md")), _text(read_path(root, a, "ROADMAP.md")), a
    )


def _check_lines(old_text: str | None, new_text: str | None, where: str) -> None:
    """ROADMAP.md's change only adds the record line (and blank lines)."""
    old = (old_text or "").splitlines()
    new = (new_text or "").splitlines()
    for tag, _i1, _i2, j1, j2 in difflib.SequenceMatcher(
        a=old, b=new, autojunk=False
    ).get_opcodes():
        if tag == "equal":
            continue
        if tag != "insert" or any(
            line.strip() and not ACTIVATION_LINE.fullmatch(line) for line in new[j1:j2]
        ):
            raise LaneError(
                f"activation record at {where}: ROADMAP.md changes more than the record"
            )


def activation(root: Path, rev: str) -> str | None:
    """The activation commit in ``rev``'s history (inclusive): the first commit, in topological
    order, whose ROADMAP.md holds the record, read at every commit (PD3-FIX-2, item 4); its
    transition is validated. None before activation."""
    commits = git(root, "rev-list", "--reverse", "--topo-order", rev).decode().split()
    records = _roadmap_records(root, commits)
    for a in commits:
        sha = records[a]
        if sha is None:
            continue
        _check_transition(root, a, sha)
        return a
    return None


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
    change.errors += charter_errors(root, change, sha)
    change.errors += reopening_errors(root, change, parent)
    if change.parent.errors or change.own.errors:
        return change, True  # an undecodable ROADMAP.md or ci_plan.py fails closed
    if not forced:
        # the activation commit itself: its transition is validated now, not only by the next
        # commit (an invalid one fails as if in force)
        try:
            recorded = activation_record(change.own.roadmap)
        except LaneError as error:
            change.errors.append(str(error))
            return change, True
        if recorded is not None:
            try:
                _check_transition(root, sha, recorded)
            except LaneError as error:
                change.errors.append(str(error))
                forced = True
    return change, forced


def head_exists(root: Path) -> bool:
    """True when HEAD names a commit, False for an unborn branch; any other git failure raises
    (it is never taken for an unborn branch). Every exit status is checked before the output is
    decoded, and an unborn branch is established by two separate checks: HEAD is a symbolic ref
    (``git symbolic-ref``, status 0), and that ref is absent by ``git show-ref --exists``, whose
    status 2 alone means "absent"; status 0 (the ref exists, yet HEAD did not resolve) and any
    other status fail closed (PD3-FIX-4, item 1)."""
    out = subprocess.run(  # noqa: S603,S607
        ["git", "rev-parse", "--verify", "-q", "HEAD"], cwd=root, capture_output=True, check=False
    )
    if out.returncode == 0:
        return True
    if out.returncode != 1:
        raise LaneError(f"git rev-parse HEAD failed (status {out.returncode})")
    sym = subprocess.run(  # noqa: S603,S607
        ["git", "symbolic-ref", "-q", "HEAD"], cwd=root, capture_output=True, check=False
    )
    if sym.returncode != 0:
        raise LaneError(f"git symbolic-ref HEAD failed (status {sym.returncode})")
    ref = sym.stdout.decode("utf-8").strip()
    if not ref.startswith("refs/heads/"):
        raise LaneError(f"HEAD is not a branch ref: {ref!r}")
    exists = subprocess.run(  # noqa: S603,S607
        ["git", "show-ref", "--exists", ref], cwd=root, capture_output=True, check=False
    )
    if exists.returncode == 2:
        return False  # the branch's ref is absent: an unborn branch
    if exists.returncode == 0:
        # the ref exists, yet HEAD did not resolve: a damaged ref, not an unborn branch
        raise LaneError(f"{ref} exists but does not name a commit")
    raise LaneError(f"git show-ref --exists {ref} failed (status {exists.returncode})")


def charter_errors(root: Path, change: Change, rev: str) -> list[str]:
    """When the change opens or changes a phase, the charter commit ROADMAP.md cites must be a
    commit in ``rev``'s history (PD3-FIX-2, item 2). A malformed ROADMAP.md is reported by
    ``check``."""
    try:
        po, pn = phase_state(change.parent.roadmap), phase_state(change.own.roadmap)
    except LaneError:
        return []
    if not pn.open or pn == po:
        return []
    kind = subprocess.run(  # noqa: S603,S607
        ["git", "cat-file", "-t", pn.charter or ""], cwd=root, capture_output=True, check=False
    )
    if kind.returncode != 0 or kind.stdout.strip() != b"commit":
        return [f"ROADMAP.md: the charter's commit {pn.charter} is not a commit"]
    if not is_ancestor(root, pn.charter or "", rev):
        return [f"ROADMAP.md: the charter's commit {pn.charter} is not in the history"]
    return []


def staged_change(root: Path, message: str) -> tuple[Change, bool]:
    """The change the index makes against HEAD (the commit-time check), and whether in force."""
    has_head = head_exists(root)
    forced = activation(root, "HEAD") is not None if has_head else False
    raw = git(root, "diff", "--cached", "-M", "--name-status", "-z")
    change = Change(
        paths=name_status(raw),
        message=message,
        parent=snapshot(root, "HEAD" if has_head else None),
        own=snapshot(root, ":index"),
    )
    if has_head:
        change.errors += charter_errors(root, change, "HEAD")
        change.errors += reopening_errors(root, change, "HEAD")
    if change.parent.errors or change.own.errors:
        return change, True  # an undecodable ROADMAP.md or ci_plan.py fails closed
    if not forced:
        try:
            recorded = activation_record(change.own.roadmap)
        except LaneError as error:  # a malformed record line: refused as if in force
            change.errors.append(str(error))
            return change, True
        if recorded is not None:
            # a commit that records activation: validated at commit time too
            problems = []
            head = git(root, "rev-parse", "HEAD").decode().strip() if has_head else ""
            if recorded != head:
                problems.append(f"activation record: {recorded} is not HEAD")
            if change.paths != [("ROADMAP.md", "M")]:
                problems.append("activation record: the commit changes more than ROADMAP.md")
            else:
                try:
                    _check_lines(change.parent.roadmap, change.own.roadmap, "the staged commit")
                except LaneError as error:
                    problems.append(str(error))
            if problems:
                change.errors += problems
                forced = True
    return change, forced


def github_reader(repo: str, token: str) -> CommentReader:
    def read(comment_id: str) -> dict:
        if not comment_id.isdigit():
            raise LaneError(f"not a comment id: {comment_id!r}")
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
        if not is_ancestor(root, before, sha):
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
    active = activation(root, lo)
    if active and shas:
        first_parent = parents(root, shas[0])
        if len(first_parent) != 1 or not is_ancestor(root, active, first_parent[0]):
            raise LaneError(
                f"the base is active ({active}) and the range does not descend from it: "
                "rebase it onto the activation"
            )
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
        repo = os.environ.get("GITHUB_REPOSITORY", REPO)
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
