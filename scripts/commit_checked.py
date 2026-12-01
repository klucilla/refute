"""Commit only when ruff passes on the staged Python files, as they will be committed.

CLAUDE.md: ruff runs before each commit, and the commit runs only if ruff exits with code 0.
The command guard (.claude/hooks/command_guard.py) refuses a direct ``git commit``; this
script is the way to commit.

Usage: python scripts/commit_checked.py [-q] (-m MESSAGE | -F FILE) [--no-edit]
       python scripts/commit_checked.py [-q] --no-edit        (a merge prepared with --no-commit)

1. The script must run from a virtual environment; when the repository has a ``uv.lock``,
   the version of ``python -m ruff`` must be the locked one.
2. The staged tree is written (``git write-tree``) and the staged Python files (``.py``,
   ``.pyi``, ``.ipynb``; added, copied, modified, renamed or with a changed type) are listed
   with their blobs (``git ls-files -s``; an unresolved conflict is refused).
3. Ruff reads the **staged blobs** themselves (``git cat-file blob``), on its standard input
   with ``--stdin-filename``: the bytes ruff checks are the bytes git commits, whatever the
   work tree holds and whatever filters the repository defines. A partial commit is fine.
4. Ruff finds its configuration in the work tree, so every ruff configuration file that can
   apply (``pyproject.toml``, ``ruff.toml``, ``.ruff.toml`` in each file's folder and every
   parent folder up to the root, and every file they name with ``extend``, followed
   recursively) must hold the same content in the work tree and in the index, or be absent
   from both (line endings are not compared). An ``extend`` outside the repository, or
   with ``~`` or ``$``, is refused.
5. ``ruff check`` (with every fix mode forced off: ``--no-fix``, ``fix = false``,
   ``fix-only = false``, so it judges the blob and not a fixed copy) and
   ``ruff format --check`` run on each staged file, with the folders CI excludes
   (``--force-exclude``). If any run exits with a code other than 0, nothing is committed
   and the script exits with that code (1 for a negative code, a run ended by a signal).
   The output says how many staged files ruff checked and how many fall in the excluded
   folders.
6. Just before the commit, the staged tree, the list and the configuration are read again;
   any change refuses the commit.
6a. **Privacy** (the maintainer's decision of 2026-11-21, 22:30, item 2, #218): every staged
   text file (its staged blob) and the commit message are searched for the Windows user-profile
   path prefix (with either slash), the application-data folder's name and the Windows user
   name; the terms are built in ``privacy_pattern``, so that this file and its tests hold none
   of them literally. Any hit refuses the commit (exit 2);
   the output names the file and line, never the matched text or the name. The only lines let
   through are the exact (file, line) pairs of ``PRIVACY_EXCEPTIONS``: the passage of CLAUDE.md
   that names the forbidden deletion roots.
6b. **Lane** (Process diet 3, #218 comments 7293536206 and 7296319123; CLAUDE.md, "Two lanes"):
   once ``HEAD``'s history holds the activation record ("lanes in force from"),
   ``scripts/lane.py`` checks the staged paths against ``HEAD`` and the message's final trailer
   block (``check_lane``); a failure or an error refuses the commit (exit 2). The comment a
   ``Lane-Approval`` trailer names is read by the ``lane`` job, not here. Before activation,
   nothing is refused.
7. ``git commit`` runs with the given options. **Limit:** between step 6 and the moment
   git writes the commit, another process or a git hook could still change the index; this
   is not prevented. Afterwards the tree of the new commit is compared with the checked
   tree, and a difference is reported (exit 1): that detects it, it does not undo it.

Only the options above are accepted. ``-a``/``--all``, ``--include``, ``--only``, pathspecs
and any other option are refused (exit 2) before anything runs, because they would commit
content that ruff did not check, or change what is committed.
"""

from __future__ import annotations

import getpass
import posixpath
import re
import subprocess
import sys
import tomllib
from pathlib import Path

# the folders CI never lints (.github/workflows/ci.yml, CLAUDE.md): published records
EXCLUDE = (
    "calibration/*/audit",
    "docs/validation/v0.2.1/pre-document-runs",
    "docs/validation/v0.2.1/population",
    "docs/validation/v0.5.8/zenodo",  # the published Zenodo record's files, byte for byte
    # the .cache cleanups' scripts and records of 2026-11-24, byte for byte (#220)
    "docs/maintenance/cache-archive-2026-11-24/a",
    "docs/maintenance/cache-archive-2026-11-24/b",
)
PYTHON_SUFFIXES = (".py", ".pyi", ".ipynb")
CONFIG_NAMES = ("pyproject.toml", "ruff.toml", ".ruff.toml")
VALUE_OPTIONS = {"-m", "--message", "-F", "--file"}
FLAG_OPTIONS = {"-q", "--quiet", "--no-edit"}


class RefusedError(Exception):
    """A reason not to commit."""


# The only lines the privacy check lets through: exact (file, line) pairs, the passage of
# CLAUDE.md that names the forbidden deletion roots (the maintainer's decision of 2026-11-21,
# 22:30, item 2). A changed line, or the same line in another file, is checked as any other.
APP_DATA = "App" + "Data"  # built, so that this file holds no literal hit
PROFILES = "Us" + "ers"
PRIVACY_EXCEPTIONS = frozenset(
    {
        (
            "CLAUDE.md",
            "  (`%USERPROFILE%` / `$HOME`), "
            f"`%{APP_DATA}%`, `%Local{APP_DATA}%`, `%ProgramFiles%`,",
        ),
    }
)


def privacy_pattern(user: str) -> re.Pattern:
    """The user-profile path prefix, the application-data folder and the Windows user name."""
    parts = [r"C:[\\/]" + PROFILES + r"[\\/]", APP_DATA]
    if user:
        parts.append(r"\b" + re.escape(user) + r"\b")
    return re.compile("|".join(parts), re.IGNORECASE)


def privacy_hits(path: str, text: str, pattern: re.Pattern) -> list[int]:
    """The numbers of the lines of ``text`` that match, the exceptions left out."""
    return [
        n
        for n, line in enumerate(text.splitlines(), 1)
        if pattern.search(line) and (path, line) not in PRIVACY_EXCEPTIONS
    ]


def message_texts(options: list[str]) -> list[str]:
    """The commit message texts the options give (``-m`` values and ``-F`` files)."""
    texts, k = [], 0
    while k < len(options):
        arg = options[k]
        if arg.startswith("--") and "=" in arg:
            name, value = arg.split("=", 1)
        elif arg in VALUE_OPTIONS:
            name, value = arg, options[k + 1]
            k += 1
        else:
            k += 1
            continue
        if name in ("-m", "--message"):
            texts.append(value)
        elif name in ("-F", "--file"):
            texts.append(Path(value).read_text(encoding="utf-8", errors="replace"))
        k += 1
    return texts


def check_privacy(root: str, options: list[str]) -> int:
    """Refuse the commit when a staged text file or the message matches the privacy pattern.
    Returns the number of staged text files searched."""
    pattern = privacy_pattern(getpass.getuser())
    listed = git(root, "diff", "--cached", "--name-only", "--diff-filter=ACMRT", "-z")
    files = [f for f in listed.split("\0") if f]
    found = []
    searched = 0
    for path, sha in index_blobs(root, files).items():
        data = blob(root, sha)
        if b"\0" in data:
            continue  # a binary file
        searched += 1
        text = data.decode("utf-8", errors="replace")
        found += [f"{path}:{n}" for n in privacy_hits(path, text, pattern)]
    for k, text in enumerate(message_texts(options), 1):
        found += [f"the message ({k}):{n}" for n in privacy_hits("", text, pattern)]
    if found:
        raise RefusedError(
            "privacy check: a user path, the application-data folder or the user name in "
            + ", ".join(found)
        )
    return searched


def check_lane(root: str, options: list[str]) -> str:
    """Step 6b, the lane check (CLAUDE.md, Working mode (v0.3), item 1; Two lanes): once HEAD's
    history holds the activation record, refuse a ``guarded`` path without the
    ``Lane-Approval`` trailer, a ``phase`` path outside an open phase (a modified file under
    ``docs/plans/`` passes with the trailer), a change to ``src/``, ``pyproject.toml`` or
    ``uv.lock`` while a lock is open without its ``Open-Lock`` trailer, and an engineering log
    that is not appended to. The tree check needs the issue comment, so it runs in the ``lane``
    job only. Returns a one-line summary."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import lane  # noqa: PLC0415 - scripts/lane.py, beside this file

    texts = message_texts(options)
    if not texts:  # --no-edit: a prepared merge's message
        merge_msg = git(root, "rev-parse", "--git-path", "MERGE_MSG").strip()
        path = Path(merge_msg) if Path(merge_msg).is_absolute() else Path(root) / merge_msg
        texts = [path.read_text(encoding="utf-8", errors="replace")] if path.is_file() else []
    try:
        # git joins several -m values as separate paragraphs; lane cleans and parses the
        # message as git commit does (git stripspace, git interpret-trailers)
        change, forced = lane.staged_change(Path(root), "\n\n".join(texts))
        problems = lane.check(change, None, remote=False)["problems"]
    except Exception as error:  # noqa: BLE001 - an error never passes once in force
        try:
            has_head = subprocess.run(
                ["git", "-C", root, "rev-parse", "--verify", "-q", "HEAD"], capture_output=True
            ).returncode == 0  # fmt: skip
            forced = has_head and lane.activation(Path(root), "HEAD") is not None
        except Exception:  # noqa: BLE001
            forced = True
        if forced:
            raise RefusedError(f"lane check: {error}") from error
        return "lane check: the lanes are not in force"
    if not forced:
        return "lane check: the lanes are not in force"
    if problems:
        raise RefusedError("lane check: " + "; ".join(problems))
    return f"lane check passed on {len(change.paths)} staged path(s)"


def parse(args: list[str]) -> tuple[list[str] | None, str]:
    """The git commit options, or None and the reason they are refused."""
    out: list[str] = []
    message = False
    k = 0
    while k < len(args):
        arg = args[k]
        name = arg.split("=", 1)[0] if arg.startswith("--") else arg
        if name in VALUE_OPTIONS:
            if "=" in arg and arg.startswith("--"):
                out.append(arg)
            else:
                if k + 1 >= len(args):
                    return None, f"{arg} needs a value"
                out += [arg, args[k + 1]]
                k += 1
            message = True
        elif arg in FLAG_OPTIONS:
            out.append(arg)
        else:
            return None, f"'{arg}' is not accepted (it could commit unchecked content)"
        k += 1
    if not message and "--no-edit" not in out:
        return None, "give a message (-m or -F), or --no-edit for a prepared merge"
    return out, ""


def git(root: str, *args: str) -> str:
    out = subprocess.run(
        ["git", "-C", root, *args], capture_output=True, text=True, encoding="utf-8"
    )
    if out.returncode != 0:
        raise RefusedError(f"git {args[0]} failed: {out.stderr.strip()}")
    return out.stdout


def blob(root: str, sha: str) -> bytes:
    out = subprocess.run(["git", "-C", root, "cat-file", "blob", sha], capture_output=True)
    if out.returncode != 0:
        raise RefusedError(f"cannot read the blob {sha}")
    return out.stdout


def index_blobs(root: str, paths: list[str]) -> dict[str, str]:
    """The blob of each path in the index (stage 0); a path not in the index is left out."""
    if not paths:
        return {}
    blobs: dict[str, str] = {}
    for entry in git(root, "ls-files", "-s", "-z", "--", *paths).split("\0"):
        if not entry:
            continue
        meta, path = entry.split("\t", 1)
        _mode, sha, stage = meta.split()
        if stage != "0":
            raise RefusedError(f"{path} has an unresolved conflict")
        blobs[path] = sha
    return blobs


def ruff_version_check(root: str) -> None:
    """With a uv.lock, the ruff this interpreter runs must be the locked version."""
    lock = posixpath.join(root, "uv.lock")
    if not posixpath.isfile(lock):
        return
    with open(lock, "rb") as handle:
        packages = tomllib.load(handle).get("package", [])
    locked = {p.get("version") for p in packages if p.get("name") == "ruff"}
    out = subprocess.run(
        [sys.executable, "-m", "ruff", "--version"], capture_output=True, text=True
    )
    running = out.stdout.split()[-1] if out.returncode == 0 and out.stdout.split() else ""
    if locked and running not in locked:
        raise RefusedError(
            f"ruff {running or '(not found)'} is not the version in uv.lock {locked}"
        )


def _config_text(data: bytes) -> bytes:
    return data.replace(b"\r\n", b"\n")


def _extends(path: str, data: bytes) -> list[str]:
    """The files a ruff configuration names with ``extend``, relative to the repository."""
    try:
        document = tomllib.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
        raise RefusedError(f"{path} is not valid TOML: {error}") from error
    # ruff reads [tool.ruff] only from a file named exactly pyproject.toml; any other name
    # (base-pyproject.toml included) holds its options at the top level
    is_pyproject = posixpath.basename(path) == "pyproject.toml"
    section = document.get("tool", {}).get("ruff", {}) if is_pyproject else document
    value = section.get("extend") if isinstance(section, dict) else None
    if value is None:
        return []
    if not isinstance(value, str) or "~" in value or "$" in value:
        raise RefusedError(f"{path}: extend {value!r} cannot be checked")
    target = posixpath.normpath(posixpath.join(posixpath.dirname(path), value.replace("\\", "/")))
    if posixpath.isabs(target) or ":" in target or target.startswith(".."):
        raise RefusedError(f"{path}: extend {value!r} is outside the repository")
    return [target]


def config_state(root: str, files: list[str]) -> dict[str, bytes | None]:
    """The ruff configuration files that can apply to the files, with their content; the
    work tree and the index must agree on each one."""
    pending: list[str] = []
    for f in files:
        folder = posixpath.dirname(f)
        while True:
            pending += [posixpath.join(folder, n) if folder else n for n in CONFIG_NAMES]
            if not folder:
                break
            folder = posixpath.dirname(folder)
    state: dict[str, bytes | None] = {}
    while pending:
        path = pending.pop()
        if path in state:
            continue
        staged = index_blobs(root, [path]).get(path)
        staged_data = _config_text(blob(root, staged)) if staged else None
        full = posixpath.join(root, path)
        work_data = None
        if posixpath.isfile(full):
            with open(full, "rb") as handle:
                work_data = _config_text(handle.read())
        if staged_data != work_data:
            raise RefusedError(
                f"the work tree differs from the index for {path} (a ruff configuration): "
                "stage the change or set it aside"
            )
        state[path] = staged_data
        if staged_data is not None:
            pending += _extends(path, staged_data)
    return state


def staged_state(root: str) -> tuple[str, dict[str, str], dict[str, bytes | None]]:
    """The staged tree, the staged Python files with their blobs, and the configuration."""
    tree = git(root, "write-tree").strip()
    listed = git(root, "diff", "--cached", "--name-only", "--diff-filter=ACMRT", "-z")
    files = [f for f in listed.split("\0") if f.endswith(PYTHON_SUFFIXES)]
    blobs = index_blobs(root, files)
    return tree, blobs, config_state(root, files) if files else {}


class CheckFailedError(Exception):
    """A ruff run on a staged file exited with a code other than 0."""

    def __init__(self, message: str, code: int) -> None:
        super().__init__(message)
        self.code = code


# a configuration may turn fixes on: ruff check would then judge its fixed output, not the
# blob that is committed, so every fix mode is forced off (--no-fix alone does not undo
# fix-only)
NO_FIX = ("--no-fix", "--config", "fix = false", "--config", "fix-only = false")


def ruff_command(*args: str) -> list[str]:
    """``python -m ruff`` with this interpreter, the CI exclusions enforced."""
    excludes = [x for e in EXCLUDE for x in ("--extend-exclude", e)]
    return [sys.executable, "-m", "ruff", *args, "--force-exclude", *excludes]


def check_staged(root: str, blobs: dict[str, str]) -> int:
    """Run ruff on the staged blobs. Returns the number of files ruff checked (the others
    are in excluded folders); raises CheckFailedError when any run exits with a code
    other than 0 (a negative code, a process ended by a signal, included)."""
    files = sorted(blobs)
    missing = [f for f in files if not posixpath.isfile(posixpath.join(root, f))]
    if missing:  # --show-files needs the path; a staged file deleted from the work tree
        raise RefusedError(
            "a staged Python file is missing from the work tree: " + ", ".join(missing)
        )
    shown = subprocess.run(
        [*ruff_command("check", "--show-files"), "--", *files],
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if shown.returncode != 0:
        raise RefusedError(f"ruff --show-files exited with {shown.returncode}")
    checked = len([line for line in shown.stdout.splitlines() if line.strip()])
    for f in files:
        data = blob(root, blobs[f])
        for step in (["check", *NO_FIX], ["format", "--check"]):
            command = [*ruff_command(*step, "--stdin-filename", f), "-"]
            result = subprocess.run(command, cwd=root, input=data)
            if result.returncode != 0:
                raise CheckFailedError(
                    f"ruff {step[0]} exited with {result.returncode} on the staged {f}",
                    result.returncode if result.returncode > 0 else 1,
                )
    return checked


def main(argv: list[str]) -> int:
    options, reason = parse(argv)
    if options is None:
        print(f"commit_checked: {reason}; nothing was committed", file=sys.stderr)
        return 2
    try:
        if sys.prefix == sys.base_prefix:
            raise RefusedError("run this script with the project's virtual environment (.venv)")
        top = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        if top.returncode != 0:
            raise RefusedError("not inside a git repository")
        root = top.stdout.strip()
        state = staged_state(root)
        tree, blobs, _config = state
        searched = check_privacy(root, options)
        print(f"commit_checked: privacy check passed on {searched} staged text file(s)")
        print(f"commit_checked: {check_lane(root, options)}")
        if blobs:
            ruff_version_check(root)
            checked = check_staged(root, blobs)
            if staged_state(root) != state:
                raise RefusedError("the index or the ruff configuration changed while ruff ran")
            print(
                f"commit_checked: ruff passed on {checked} of {len(blobs)} staged Python "
                f"file(s) ({len(blobs) - checked} in folders CI excludes)"
            )
    except CheckFailedError as error:
        print(f"commit_checked: {error}; nothing was committed", file=sys.stderr)
        return error.code
    except RefusedError as error:
        print(f"commit_checked: {error}; nothing was committed", file=sys.stderr)
        return 2
    commit = subprocess.run(["git", "-C", root, "commit", *options])
    if commit.returncode != 0:
        return commit.returncode
    head_tree = git(root, "rev-parse", "HEAD^{tree}").strip()
    if head_tree != tree:
        print(
            f"commit_checked: the new commit's tree {head_tree} is not the checked tree {tree}; "
            "do not push it, and tell the maintainer",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
