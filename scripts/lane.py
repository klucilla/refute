"""The lane of a change (CLAUDE.md, "## Two lanes"; Process diet 3, adopted in #218, comment
7293536206). The standard library only: CI runs it on the runner's own python3.

    python scripts/lane.py classify <path> [<status>]   # the class of one path (status A, M, D)
    python scripts/lane.py commit <sha>                  # check one commit (with the network)
    python scripts/lane.py ci                            # the lane job: the commits of a push or PR

**Classes** (CLAUDE.md, Two lanes, section 2.1). Each path gets one class: ``phase``, ``guarded``
or ``free``; a path matching no pattern is ``guarded``; any error gives ``phase``. The lists are
``RULE_TEXT`` (the text of CLAUDE.md, word for word; a test compares them) and ``classify`` (the
patterns; a test checks that every path named in the text has one).

**Conditions** (sections 2.1, 2.3, "Open locks", the run rule; Working mode (v0.3), item 1). They
add up per path:

- every ``guarded`` path needs the trailer ``Lane-Approval: <comment id>``;
- every ``phase`` path needs an open phase, except that, outside an open phase, a modified file
  under ``docs/plans/`` passes with the ``Lane-Approval`` trailer;
- while ``calibration/OPEN-LOCKS.json`` lists a claim, a change that touches ``src/**``,
  ``pyproject.toml`` or ``uv.lock`` needs the trailer ``Open-Lock: <claim id>`` for a listed claim;
- a change to ``docs/engineering/log.jsonl`` must keep its old content as a prefix (append-only);
- **the tree check** (section 2.3; the ``lane`` job only, since it reads the issue comment): the
  comment a ``Lane-Approval`` trailer names must be by the maintainer, never edited, and must cite
  the landed commit's tree SHA. In a commit when a phase is open, the trailer may cite the
  maintainer's approval of the charter, of a stop or of the phase report (section 2.1); such a
  comment cannot cite a tree that did not exist yet, so the tree check is not applied then, and
  whether that approval covers the edit is left to the gate review (as CLAUDE.md says, conduct).

**When a phase is open** (the first non-blank line under ``## Current phase`` in ROADMAP.md): it
begins ``**No phase is open.**`` (closed), or ``**<name>.** Open since`` (open); anything else is
an error. A commit is in an open phase when its parent's or its own ROADMAP.md says so (the
opening and the closing commit included).

**In force** (the "Applies" paragraph): a commit is checked only when its parent's ROADMAP.md
records ``lanes in force from `<sha>```; before that, the result is reported and nothing fails.

Exit code: 0 when every checked commit passes (or nothing is in force), 1 when one fails, 2 on a
usage error. Any other error fails the check (the class ``phase``).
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

ROOT = Path(__file__).resolve().parents[1]
MAINTAINER = "klucilla"
OPEN_LOCKS = "calibration/OPEN-LOCKS.json"
ENGINEERING_LOG = "docs/engineering/log.jsonl"
IN_FORCE = re.compile(r"lanes in force from `([0-9a-f]{40})`")
APPROVAL = re.compile(r"^Lane-Approval:\s*(\d+)\s*$", re.M)
OPEN_LOCK = re.compile(r"^Open-Lock:\s*(\S+)\s*$", re.M)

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


def recorded_value_tests() -> tuple[str, ...]:
    """``RECORDED_VALUE_TESTS`` of scripts/ci_plan.py, read from its text (no import)."""
    text = (ROOT / "scripts" / "ci_plan.py").read_text(encoding="utf-8")
    m = re.search(r"^RECORDED_VALUE_TESTS = \((.*?)^\)", text, flags=re.S | re.M)
    if not m:
        raise ValueError("RECORDED_VALUE_TESTS not found in scripts/ci_plan.py")
    return tuple(re.findall(r'"([^"]+)"', m.group(1)))


# Patterns, in the order they are tried. Each pattern is a path or an fnmatch pattern; the text
# names each one in backticks (tests/test_lane.py checks that every backticked path of
# RULE_TEXT is here, and the reverse).
PHASE_NAMED = (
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
)
GUARDED_NAMED = (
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
)
FREE_NAMED = (
    "src/refute/cli.py",
    "src/refute/packs/tess/plots.py",
    "src/refute/experimental/**",
    "docs/cli.md",
    "docs/testing/**",
    "docs/backlog/**",
    "docs/engineering/**",
    "CHANGELOG.md",
)
# Folders the text names with a condition (added, modified or deleted), not as a pattern.
CONDITIONAL_FOLDERS = ("src/refute/", "tests/", "scripts/", "scripts/vm/", "docs/maintenance/",
                       "docs/plans/")  # fmt: skip


def match(path: str, pattern: str) -> bool:
    if pattern.endswith("/**"):
        return path.startswith(pattern[:-2])
    return fnmatch.fnmatchcase(path, pattern)


def classify(path: str, status: str = "M") -> str:
    """The class of one path; ``status`` is A (added), M (modified) or D (deleted). A rename is
    given as D for its old name and A for its new one (both names are classified)."""
    try:
        if status not in ("A", "M", "D"):
            return "phase"
        p = path.replace("\\", "/")
        # phase: every other path under src/refute/ (the free and guarded ones first)
        if p.startswith("src/refute/") and not (
            any(match(p, f) for f in FREE_NAMED[:3]) or p == "src/refute/__init__.py"
        ):
            return "phase"
        if any(match(p, x) for x in PHASE_NAMED) or p in recorded_value_tests():
            return "phase"
        if p.startswith("docs/plans/") and status in ("M", "D"):
            return "phase"
        if p.startswith("tests/") and not p.endswith(".py"):
            return "phase"
        if any(match(p, x) for x in GUARDED_NAMED):
            return "guarded"
        if p.startswith("tests/") and status == "D":
            return "guarded"  # a deleted or renamed test file
        if p.startswith("scripts/") and status in ("M", "D"):
            return "guarded"  # every existing file under scripts/ not named as phase
        if p.startswith("docs/maintenance/") and status in ("M", "D"):
            return "guarded"
        if any(match(p, x) for x in FREE_NAMED):
            return "free"
        if p.startswith("tests/") and p.endswith(".py") and status in ("A", "M"):
            return "free"
        if p.startswith("scripts/") and not p.startswith("scripts/vm/") and status == "A":
            return "free"
        if p.startswith("docs/maintenance/") and status == "A":
            return "free"
        if p.startswith("docs/plans/") and status == "A":
            return "free"
        return "guarded"
    except Exception:  # noqa: BLE001 - any error gives phase
        return "phase"


def phase_open(roadmap: str | None) -> bool | None:
    """True or False from ROADMAP.md's first line under ``## Current phase``; None when the file
    or the line cannot be read in one of the two forms (an error)."""
    if roadmap is None:
        return None
    lines = roadmap.splitlines()
    try:
        k = lines.index("## Current phase")
    except ValueError:
        return None
    for line in lines[k + 1 :]:
        if not line.strip():
            continue
        if line.startswith("**No phase is open.**"):
            return False
        if re.match(r"^\*\*[^*]+\*\* Open since\b", line):
            return True
        return None
    return None


def in_force(roadmap: str | None) -> bool:
    return bool(roadmap and IN_FORCE.search(roadmap))


def open_locks(text: str | None) -> list[str]:
    """The claim ids in calibration/OPEN-LOCKS.json (a JSON list of strings); absent is []."""
    if text is None:
        return []
    data = json.loads(text)
    if not isinstance(data, list) or not all(isinstance(x, str) and x for x in data):
        raise ValueError(f"{OPEN_LOCKS} must be a JSON list of claim ids")
    return data


@dataclass
class Change:
    """What one commit (or the staged index) changes, and what it needs to be checked."""

    paths: list[tuple[str, str]]  # (path, status A/M/D)
    message: str
    phase_open: bool | None  # parent's or own ROADMAP.md (None: an error)
    locks: list[str]  # the union of the parent's and own OPEN-LOCKS.json
    log_old: bytes | None = None  # docs/engineering/log.jsonl before and after
    log_new: bytes | None = None
    tree: str = ""  # the commit's tree SHA (empty: the tree check is not run)
    problems: list[str] = field(default_factory=list)


ApprovalReader = Callable[[str], dict]


def check(change: Change, read_approval: ApprovalReader | None = None) -> list[str]:
    """The reasons the change fails (an empty list: it passes)."""
    problems = list(change.problems)
    approvals = APPROVAL.findall(change.message)
    claims = OPEN_LOCK.findall(change.message)
    classes = [(p, s, classify(p, s)) for p, s in change.paths]
    if change.phase_open is None and any(c == "phase" for _, _, c in classes):
        problems.append("ROADMAP.md: cannot tell whether a phase is open")
    for p, s, c in classes:
        if c == "guarded" and not approvals:
            problems.append(f"{p}: guarded, and the message has no Lane-Approval trailer")
        if c == "phase" and change.phase_open is False:
            plans_ok = p.startswith("docs/plans/") and s == "M" and approvals
            if not plans_ok:
                problems.append(f"{p}: phase, and no phase is open")
    touches_code = any(
        p.startswith("src/") or p in ("pyproject.toml", "uv.lock") for p, _ in change.paths
    )
    if change.locks and touches_code and not set(claims) & set(change.locks):
        problems.append(
            "an open lock is listed and the change touches src/, pyproject.toml or uv.lock "
            "without an Open-Lock trailer for a listed claim"
        )
    for p, s in change.paths:
        if p == ENGINEERING_LOG:
            old, new = change.log_old or b"", change.log_new
            if s == "D" or new is None or not new.startswith(old):
                problems.append(f"{ENGINEERING_LOG}: the old content is not a prefix of the new")
    tree_check = approvals and change.tree and change.phase_open is not True
    if tree_check and read_approval is None:
        problems.append("Lane-Approval: the tree check cannot run (no GitHub token)")
    elif tree_check:
        for cid in approvals:
            try:
                c = read_approval(cid)
                if c.get("user", {}).get("login") != MAINTAINER:
                    problems.append(f"Lane-Approval {cid}: not the maintainer's comment")
                if c.get("created_at") != c.get("updated_at"):
                    problems.append(f"Lane-Approval {cid}: the comment was edited")
                if change.tree not in (c.get("body") or ""):
                    problems.append(
                        f"Lane-Approval {cid}: the comment does not cite tree {change.tree}"
                    )
            except Exception as error:  # noqa: BLE001 - any error fails the check
                problems.append(f"Lane-Approval {cid}: cannot read the comment ({error})")
    return problems


# --- git ----------------------------------------------------------------------------------------


def git(*args: str, root: Path = ROOT) -> bytes:
    out = subprocess.run(["git", *args], cwd=root, capture_output=True, check=False)  # noqa: S603,S607
    if out.returncode != 0:
        raise RuntimeError(f"git {args[0]} failed: {out.stderr.decode(errors='replace').strip()}")
    return out.stdout


def show(rev: str, path: str, root: Path = ROOT) -> bytes | None:
    out = subprocess.run(  # noqa: S603,S607
        ["git", "cat-file", "-e", f"{rev}:{path}"], cwd=root, capture_output=True, check=False
    )
    if out.returncode != 0:
        return None
    return git("show", f"{rev}:{path}", root=root)


def name_status(raw: bytes) -> list[tuple[str, str]]:
    """Parse ``--name-status -z -M`` output: a rename gives D (old) and A (new)."""
    fields = raw.decode("utf-8").split("\0")
    out: list[tuple[str, str]] = []
    k = 0
    while k < len(fields) and fields[k]:
        st = fields[k]
        if st[0] in ("R", "C"):
            old, new = fields[k + 1], fields[k + 2]
            if st[0] == "R":
                out.append((old, "D"))
            out.append((new, "A"))
            k += 3
            continue
        code = {"A": "A", "M": "M", "D": "D", "T": "M"}.get(st[0], "X")
        out.append((fields[k + 1], code))
        k += 2
    return out


def _text(data: bytes | None) -> str | None:
    return None if data is None else data.decode("utf-8")


def commit_change(sha: str, root: Path = ROOT) -> tuple[Change, bool]:
    """The change one commit makes against its first parent, and whether lanes are in force."""
    parent = f"{sha}^"
    paths = name_status(
        git(
            "diff-tree", "--no-commit-id", "-r", "-M", "--name-status", "-z", parent, sha, root=root
        )
    )
    message = git("log", "-1", "--format=%B", sha, root=root).decode("utf-8")
    road_old, road_new = (
        _text(show(parent, "ROADMAP.md", root)),
        _text(show(sha, "ROADMAP.md", root)),
    )
    po, pn = phase_open(road_old), phase_open(road_new)
    opened = None if po is None and pn is None else bool(po or pn)
    change = Change(
        paths=paths,
        message=message,
        phase_open=opened,
        locks=sorted(
            set(open_locks(_text(show(parent, OPEN_LOCKS, root))))
            | set(open_locks(_text(show(sha, OPEN_LOCKS, root))))
        ),
        log_old=show(parent, ENGINEERING_LOG, root),
        log_new=show(sha, ENGINEERING_LOG, root),
        tree=git("rev-parse", f"{sha}^{{tree}}", root=root).decode().strip(),
    )
    return change, in_force(road_old)


def staged_change(message: str, root: Path = ROOT) -> tuple[Change, bool]:
    """The change the index makes against HEAD (the commit-time check), and whether in force."""
    paths = name_status(git("diff", "--cached", "-M", "--name-status", "-z", root=root))
    has_head = (
        subprocess.run(  # noqa: S603,S607
            ["git", "rev-parse", "--verify", "-q", "HEAD"],
            cwd=root,
            capture_output=True,
            check=False,
        ).returncode
        == 0
    )
    road_old = _text(show("HEAD", "ROADMAP.md", root)) if has_head else None
    road_new = _text(show("", "ROADMAP.md", root))  # ":ROADMAP.md", the index
    po, pn = phase_open(road_old), phase_open(road_new)
    opened = None if po is None and pn is None else bool(po or pn)
    locks_old = open_locks(_text(show("HEAD", OPEN_LOCKS, root))) if has_head else []
    change = Change(
        paths=paths,
        message=message,
        phase_open=opened,
        locks=sorted(set(locks_old) | set(open_locks(_text(show("", OPEN_LOCKS, root))))),
        log_old=show("HEAD", ENGINEERING_LOG, root) if has_head else None,
        log_new=show("", ENGINEERING_LOG, root),
    )
    return change, in_force(road_old)


def github_reader(repo: str, token: str) -> ApprovalReader:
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


def check_commit(sha: str, reader: ApprovalReader | None, root: Path = ROOT) -> dict:
    try:
        change, forced = commit_change(sha, root)
        problems = check(change, reader)
    except Exception as error:  # noqa: BLE001 - any error gives phase: it fails
        return {"commit": sha, "in_force": True, "problems": [f"error: {error}"]}
    return {"commit": sha, "in_force": forced, "problems": problems}


def ci_range() -> list[str]:
    event = os.environ.get("EVENT", "")
    zero = "0" * 40
    if event == "push":
        sha, before = os.environ["SHA"], os.environ.get("BEFORE", "")
        if not before or before == zero:
            return [sha]
        return git("rev-list", "--reverse", f"{before}..{sha}").decode().split()
    if event == "pull_request":
        base, head = os.environ["PR_BASE"], os.environ["PR_HEAD"]
        return git("rev-list", "--reverse", f"{base}..{head}").decode().split()
    return []  # a tag, the schedule or a dispatch: no new commit to check


def main(argv: list[str]) -> int:
    if len(argv) >= 2 and argv[0] == "classify":
        print(classify(argv[1], argv[2] if len(argv) > 2 else "M"))
        return 0
    if argv and argv[0] in ("commit", "ci"):
        token = os.environ.get("GITHUB_TOKEN", "")
        repo = os.environ.get("GITHUB_REPOSITORY", "klucilla/refute")
        reader = github_reader(repo, token) if token else None
        try:
            shas = [argv[1]] if argv[0] == "commit" and len(argv) == 2 else ci_range()
        except Exception as error:  # noqa: BLE001
            print(json.dumps({"ok": False, "error": str(error)}))
            return 1
        results = [check_commit(s, reader) for s in shas]
        failed = [r for r in results if r["in_force"] and r["problems"]]
        print(json.dumps({"ok": not failed, "results": results}, indent=1))
        return 1 if failed else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
