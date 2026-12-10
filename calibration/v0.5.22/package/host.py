"""The trusted host steps of the v0.5.22 workflow (lock-spec, section 7; standard library only).

    python3 -I -B host.py STEP CASE BUNDLE WORK [ARGS...]

``STEP`` is one of ``fetch``, ``install``, ``run``, ``c4``, ``compare``, ``finish`` (and, for the
synthetic cases of stop (b2) only, ``plant`` and ``taint``). ``CASE`` is ``real`` or one of the
synthetic cases of ``synthetic/expected.json``. ``BUNDLE`` is the frozen ``calibration/v0.5.22``
folder at the dispatched Refute commit, already passed by ``bundle_check.py``; ``WORK`` is an empty
folder in the runner's temporary space.

Every step except ``finish``, ``plant`` and ``taint`` records what happened in ``WORK/meta/*.json``
and exits 0 whatever the author's code, the install or the comparator did (charter amendment 1,
section A: the job ends the same way for any verdict). Nothing here prints a value: the workflow
redirects this script's output to files that never leave the runner, and the only log writer is
``status.py``.

**The scratch boundary** (lock-spec, section 7, "Containers"). The author's code can write
anything under the scratch, including symbolic links and special files. Every host operation on
a path the author's code could have written walks it component by component with ``lstat`` and
refuses a link or a special file instead of following it: the deletion of E before a command,
the installation of a captured standard output, the copy of each regenerated path, and the C4
copy and patch. Standard output is captured in the host-owned ``meta`` folder and installed in
the scratch only after the command exits.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import secrets
import shutil
import stat
import subprocess
import sys
import tarfile
import urllib.request
from pathlib import Path, PurePosixPath
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bundle_check  # noqa: E402

COMMAND_TIMEOUT = 150 * 60
C4_TIMEOUT = 20 * 60
# growth of the runner disk after which no further author command starts (lock-spec, section 7,
# "Caps ledger"); the charter's cap is 14 GB of peak disk
DISK_STOP = 10 * 1024**3
SEARCH_LOG = "selection/out/log_{}.txt"
# O_NOFOLLOW on the runner (Linux); O_BINARY keeps the bytes unchanged where it exists
NOFOLLOW = getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0)
PROBE = (
    "import socket,sys\n"
    "try:\n socket.create_connection(('1.1.1.1', 443), 5)\nexcept OSError:\n sys.exit(7)\n"
    "sys.exit(0)\n"
)
PREFLIGHT_TOOLS = ("bash", "nice", "shasum")
SYNTHETIC = {
    "syn-valid-a": "valid-a",
    "syn-valid-b": "valid-b",
    "syn-tamper": "valid-a",
    "syn-badkey": "valid-a",
    "syn-print": "valid-a",
    "syn-nolock": "valid-a",
    "syn-badlock": "valid-a",
    "syn-raw": "valid-a",
    "syn-row": "valid-a",
}
ZERO40 = "0" * 40
ARCHIVE_V1 = "tyc7188-gaia-dr4-search-v1.tar.xz"


class UnsafePathError(Exception):
    """A path below the scratch reached through a link or a special file."""


def config_dir(case: str, bundle: Path) -> Path:
    return bundle if case == "real" else bundle / "synthetic" / SYNTHETIC[case]


def pins(bundle: Path) -> dict:
    return json.loads((bundle / "pins.json").read_text(encoding="utf-8"))


def save(work: Path, name: str, data) -> None:
    (work / "meta").mkdir(parents=True, exist_ok=True)
    (work / "meta" / name).write_text(json.dumps(data, sort_keys=True, indent=1), encoding="utf-8")


def load(work: Path, name: str, default):
    p = work / "meta" / name
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else default


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def git_blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def tree_files(root: Path) -> list[str]:
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for name in filenames:
            out.append((Path(dirpath) / name).relative_to(root).as_posix())
    return sorted(out)


def regular_tree(root: Path) -> bool:
    """True when ``root`` is a real directory whose every entry, at any depth and ``.git``
    included, is a real directory or a regular file: no link, no device, no pipe, no socket.
    It checks exactly the set of paths that ``shutil.copytree`` then copies."""
    try:
        if not stat.S_ISDIR(os.lstat(root).st_mode):
            return False
        for dirpath, dirnames, filenames in os.walk(root):
            for name in dirnames:
                if not stat.S_ISDIR(os.lstat(Path(dirpath) / name).st_mode):
                    return False
            for name in filenames:
                if not stat.S_ISREG(os.lstat(Path(dirpath) / name).st_mode):
                    return False
    except OSError:
        return False
    return True


def disk_growth(work: Path) -> int:
    """Bytes the runner disk grew by since the first sample (after the image pull)."""
    disk_sample(work)
    rec = load(work, "disk.json", {"first": 0, "max": 0})
    return int(rec["max"]) - int(rec["first"])


def disk_sample(work: Path) -> None:
    """Record the runner disk's used bytes (lock-spec, section 7, "Caps ledger")."""
    try:
        used = shutil.disk_usage(work).used
    except OSError:
        return
    rec = load(work, "disk.json", {"first": used, "max": used})
    rec["max"] = max(rec["max"], used)
    save(work, "disk.json", rec)


def git(*args: str, cwd: Path) -> str:
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True, timeout=600
    ).stdout.strip()


# ---------------------------------------------------------------- the scratch boundary


def _rel_parts(rel: str) -> tuple[str, ...]:
    p = PurePosixPath(rel)
    if p.is_absolute() or ".." in p.parts or not p.parts:
        raise UnsafePathError("path")
    return tuple(part for part in p.parts if part != ".")


def safe_parent(root: Path, rel: str, create: bool) -> Path | None:
    """The real directory that holds ``root/rel``, reached without following a link. ``None``
    when a component is missing and ``create`` is false; ``UnsafePathError`` when a component
    exists and is not a real directory."""
    parts = _rel_parts(rel)
    path = Path(root)
    for part in parts[:-1]:
        path = path / part
        try:
            st = os.lstat(path)
        except FileNotFoundError:
            if not create:
                return None
            os.mkdir(path)
            continue
        if not stat.S_ISDIR(st.st_mode):
            raise UnsafePathError("component")
    return path


def remove_leaf(root: Path, rel: str) -> None:
    """Delete ``root/rel`` before its command (a file or a link, never followed)."""
    parent = safe_parent(root, rel, create=False)
    if parent is None:
        return
    leaf = parent / _rel_parts(rel)[-1]
    try:
        st = os.lstat(leaf)
    except FileNotFoundError:
        return
    if stat.S_ISDIR(st.st_mode):
        raise UnsafePathError("directory")
    os.unlink(leaf)


def install_file(root: Path, rel: str, source: Path) -> None:
    """Write the bytes of the host-owned ``source`` to ``root/rel`` as a new regular file."""
    parent = safe_parent(root, rel, create=True)
    leaf = parent / _rel_parts(rel)[-1]
    try:
        st = os.lstat(leaf)
        if stat.S_ISDIR(st.st_mode):
            raise UnsafePathError("directory")
        os.unlink(leaf)
    except FileNotFoundError:
        pass
    fd = os.open(leaf, os.O_WRONLY | os.O_CREAT | os.O_EXCL | NOFOLLOW, 0o644)
    with os.fdopen(fd, "wb") as out, open(source, "rb") as src:
        shutil.copyfileobj(src, out)


def snapshot(root: Path, rel: str, dest: Path) -> str:
    """The state of ``root/rel`` when its command exited: ``regular`` (then copied, without
    following a link, to ``dest/rel``), ``absent`` or ``not_regular``. A copy that fails after
    the file was seen regular is ``copy_failed`` (Refute's side): the copy is written under a
    temporary name and renamed only when complete, so no partial file is ever published."""
    try:
        parent = safe_parent(root, rel, create=False)
    except UnsafePathError:
        return "not_regular"
    if parent is None:
        return "absent"
    leaf = parent / _rel_parts(rel)[-1]
    try:
        st = os.lstat(leaf)
    except FileNotFoundError:
        return "absent"
    if not stat.S_ISREG(st.st_mode):
        return "not_regular"
    try:
        fd = os.open(leaf, os.O_RDONLY | NOFOLLOW | getattr(os, "O_NONBLOCK", 0))
    except OSError:
        # it was seen regular, and no container runs now: a failed open is the host's
        return "copy_failed"
    target = dest.joinpath(*_rel_parts(rel))
    part = target.with_name(target.name + f".part-{secrets.token_hex(4)}")
    try:
        with os.fdopen(fd, "rb") as src:
            if not stat.S_ISREG(os.fstat(src.fileno()).st_mode):
                return "not_regular"
            target.parent.mkdir(parents=True, exist_ok=True)
            with open(part, "xb") as out:
                shutil.copyfileobj(src, out)
        os.replace(part, target)
    except OSError:
        try:
            os.unlink(part)
        except OSError:
            pass
        return "copy_failed"
    return "regular"


# ---------------------------------------------------------------- fetch


def fetch(case: str, bundle: Path, work: Path) -> None:
    disk_sample(work)
    p = pins(bundle)
    src = work / "src"
    record = {
        "author_commit": ZERO40,
        "author_commit_ok": False,
        "zenodo": {"files": 0, "md5_ok": 0, "sha256": []},
        "archive_v1": {"verified": False, "equal": 0, "differing": 0, "missing": 0},
        "fetched": False,
        "author_tree_bytes": 0,
    }
    try:
        if case == "real":
            src.mkdir(parents=True)
            git("init", "-q", cwd=src)
            git("fetch", "-q", "--depth", "1", p["author_repository"], p["author_commit"], cwd=src)
            git("checkout", "-q", "FETCH_HEAD", cwd=src)
            head = git("rev-parse", "HEAD", cwd=src)
            record["author_commit"] = head
            record["author_commit_ok"] = head == p["author_commit"]
            if not record["author_commit_ok"]:
                # another commit is never executed: the fetch fails, nothing of the author runs
                raise ValueError("head")
            # Zenodo and archive v1 are reported apart from the claims: a failure here never
            # stops the fetch, and an unverified file is never used (lock-spec, section 2)
            try:
                record["zenodo"], record["archive_v1"] = zenodo_and_archive(p, src, work / "zen")
            except (OSError, subprocess.SubprocessError, ValueError, KeyError, tarfile.TarError):
                pass
            shutil.rmtree(src / ".git")
        else:
            shutil.copytree(config_dir(case, bundle) / "tree", src)
            sums = (src / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
            ok = all(
                sha256_file(src / ln.split(None, 1)[1].strip()) == ln.split()[0]
                for ln in sums
                if ln.strip()
            )
            record["author_commit_ok"] = ok
            if not ok:
                raise ValueError("head")
        if not regular_tree(src):
            raise ValueError("not_regular")  # a link or a special file in the pinned tree
        reference, scratch = work / "reference", work / "scratch"
        shutil.copytree(src, reference)
        shutil.copytree(src, scratch)
        sums = {rel: sha256_file(reference / rel) for rel in tree_files(reference)}
        save(work, "reference.json", sums)
        make_read_only(reference)
        record["reference_files"] = len(sums)
        record["author_tree_bytes"] = sum((reference / rel).stat().st_size for rel in sums)
        record["fetched"] = True
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, IndexError):
        record["fetched"] = False
    save(work, "fetch.json", record)
    disk_sample(work)


def make_read_only(root: Path) -> None:
    for dirpath, _dirnames, filenames in os.walk(root):
        for name in filenames:
            p = Path(dirpath) / name
            if not p.is_symlink():
                p.chmod(stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
    for dirpath, _dirnames, _filenames in sorted(os.walk(root), key=lambda t: -len(t[0])):
        Path(dirpath).chmod(
            stat.S_IRUSR | stat.S_IXUSR | stat.S_IRGRP | stat.S_IXGRP | stat.S_IROTH | stat.S_IXOTH
        )


def zenodo_and_archive(p: dict, src: Path, dest: Path):
    """Each pinned Zenodo file: downloaded, its size and MD5 checked against ``pins.json``, its
    SHA-256 recorded (in the order of ``pins.json``). Archive v1 is extracted and compared with
    tag ``v1`` only if its own size and MD5 were verified first."""
    dest.mkdir(parents=True, exist_ok=True)
    ok, digests, verified, total = 0, [], set(), 0
    for f in p["zenodo"]:
        url = p["zenodo_url_template"].format(record=f["record"], file=f["file"])
        target = dest / f["file"]
        # streamed with a bound: never more than the pinned size plus one byte is written
        with urllib.request.urlopen(url, timeout=120) as resp, open(target, "wb") as out:
            left = int(f["bytes"]) + 1
            while left > 0:
                block = resp.read(min(1 << 20, left))
                if not block:
                    break
                out.write(block)
                left -= len(block)
        data = target.read_bytes()
        total += len(data)
        digests.append(hashlib.sha256(data).hexdigest())
        if hashlib.md5(data).hexdigest() == f["md5"] and len(data) == f["bytes"]:
            ok += 1
            verified.add(f["file"])
        else:
            target.unlink()  # never used
    zen = {"files": len(p["zenodo"]), "md5_ok": ok, "sha256": digests, "bytes": total}
    archive = {"verified": False, "equal": 0, "differing": 0, "missing": 0}
    if ARCHIVE_V1 in verified:
        archive = archive_identity(p, src, dest)
    return zen, archive


def archive_identity(p: dict, src: Path, zen: Path) -> dict:
    git("fetch", "-q", "--depth", "1", p["author_repository"], p["author_tag_v1_commit"], cwd=src)
    listing = git("ls-tree", "-r", p["author_tag_v1_commit"], cwd=src)
    tree = {}
    for line in listing.splitlines():
        meta, path = line.split("\t", 1)
        tree[path] = meta.split()[2]
    out = zen / "v1"
    with tarfile.open(zen / ARCHIVE_V1) as tar:
        tar.extractall(out, filter="data")
    files = tree_files(out)
    tops = {f.split("/", 1)[0] for f in files}
    strip = len(tops) == 1 and all("/" in f for f in files)
    counts = {"verified": True, "equal": 0, "differing": 0, "missing": 0}
    for f in files:
        rel = f.split("/", 1)[1] if strip else f
        if rel not in tree:
            counts["missing"] += 1
        elif git_blob_id((out / f).read_bytes()) == tree[rel]:
            counts["equal"] += 1
        else:
            counts["differing"] += 1
    return counts


# ---------------------------------------------------------------- docker


class Ran(NamedTuple):
    """One container: its exit code (-1 on a timeout), whether it was created and started
    (``started``), and whether the host saw it stopped before going on (``stopped``)."""

    code: int
    started: bool
    stopped: bool
    timed_out: bool = False
    oom: bool = False


def _docker_quiet(args: list[str], timeout: int) -> subprocess.CompletedProcess | None:
    try:
        return subprocess.run(
            ["docker", *args], capture_output=True, text=True, timeout=timeout, check=False
        )
    except (OSError, subprocess.SubprocessError):
        return None


def container_state(name: str) -> tuple[bool, bool, int | None, bool]:
    """``(exists_or_unknown, running_or_unknown, exit_code, oom_killed)`` of a named container.
    Anything the host cannot establish is reported as the unsafe answer (it exists and may be
    running)."""
    got = _docker_quiet(
        [
            "inspect",
            "--format",
            "{{.State.Running}}|{{.State.StartedAt}}|{{.State.ExitCode}}|{{.State.OOMKilled}}",
            name,
        ],
        60,
    )
    if got is not None and got.returncode == 0:
        running, started_at, code, oom = (got.stdout.strip().split("|") + ["", "", "", ""])[:4]
        started = bool(started_at) and not started_at.startswith("0001-01-01")
        try:
            exit_code = int(code)
        except ValueError:
            exit_code = None
        return True, running != "false", exit_code if started else None, oom == "true"
    listed = _docker_quiet(["ps", "-a", "-q", "--filter", f"name=^/{name}$"], 60)
    if listed is not None and listed.returncode == 0 and not listed.stdout.strip():
        return False, False, None, False  # never created
    return True, True, None, False


def docker(
    image: str,
    mounts: list[tuple[Path, str, str]],
    argv: list[str],
    workdir: str,
    network: bool = False,
    env: dict | None = None,
    timeout: int = COMMAND_TIMEOUT,
    stdout=None,
    stderr=None,
) -> Ran:
    """Run one named container and return only after the host has seen it stop (lock-spec,
    section 7, "Containers"). On a timeout the client is killed, then the container itself
    (``docker kill``, ``docker wait``); ``stopped`` is true only when ``docker inspect`` then
    shows it not running, or shows that it was never created. The container is removed after."""
    name = f"refute-v0522-{os.getpid()}-{secrets.token_hex(8)}"
    cmd = [
        "docker",
        "run",
        "--name",
        name,
        "--pull",
        "never",
        "--user",
        f"{os.getuid()}:{os.getgid()}",
        "--cap-drop",
        "ALL",
        "--security-opt",
        "no-new-privileges",
        "--pids-limit",
        "4096",
        "-w",
        workdir,
        "-e",
        "HOME=/tmp",
        "-e",
        "MPLCONFIGDIR=/tmp/mpl",
    ]
    if not network:
        cmd += ["--network", "none"]
    for key, value in (env or {}).items():
        cmd += ["-e", f"{key}={value}"]
    for host, target, mode in mounts:
        cmd += ["-v", f"{host}:{target}:{mode}"]
    cmd += [image, *argv]
    timed_out, client_code = False, -1
    try:
        client_code = subprocess.run(
            cmd,
            stdout=stdout or subprocess.DEVNULL,
            stderr=stderr or subprocess.DEVNULL,
            timeout=timeout,
        ).returncode
    except subprocess.TimeoutExpired:
        timed_out = True
        _docker_quiet(["kill", name], 60)
        _docker_quiet(["wait", name], 120)
    except OSError:
        pass
    exists, running, exit_code, oom = container_state(name)
    if exists and not running:
        _docker_quiet(["rm", "-f", name], 120)
    started = exists and (exit_code is not None or running)
    if timed_out:
        code = -1
    elif exit_code is not None:
        code = exit_code
    else:
        code = client_code
    return Ran(code=code, started=started, stopped=not running, timed_out=timed_out, oom=oom)


def halted(work: Path) -> bool:
    """True once any container was not seen stopped: no later step touches the scratch."""
    return (work / "meta" / "halted.json").is_file()


def halt(work: Path, step: str) -> None:
    save(work, "halted.json", {"step": step})


def probe(image: str, work: Path) -> int:
    """1 when the network probe fails inside a network-less container, as it must."""
    ran = docker(image, [], ["python3", "-I", "-c", PROBE], "/", timeout=60)
    if not ran.stopped:
        halt(work, "probe")
    return int(ran.started and ran.stopped and ran.code == 7)


def image_bytes(image: str) -> int:
    try:
        out = subprocess.run(
            ["docker", "image", "inspect", "--format", "{{.Size}}", image],
            check=True,
            capture_output=True,
            text=True,
            timeout=120,
        ).stdout.strip()
        return int(out)
    except (OSError, subprocess.SubprocessError, ValueError):
        return 0


# ---------------------------------------------------------------- install


def install(case: str, bundle: Path, work: Path, image: str) -> None:
    req = bundle / "author-requirements.txt"
    total = sum(
        1
        for line in req.read_text(encoding="utf-8").splitlines()
        if line and not line.startswith((" ", "#", "-"))
    )
    wh, env = work / "wh", work / "env"
    wh.mkdir(parents=True, exist_ok=True)
    env.mkdir(parents=True, exist_ok=True)
    record = {
        "status": "failed",
        "wheels_verified": 0,
        "wheels_total": total,
        "wheels": [],
        "wheel_bytes": 0,
        "image_bytes": image_bytes(image),
    }
    if halted(work):
        save(work, "install.json", record)
        return
    mounts = [(req, "/req.txt", "ro"), (wh, "/wh", "rw")]
    ran = docker(
        image,
        mounts,
        [
            "python3",
            "-I",
            "-m",
            "pip",
            "download",
            "--no-deps",
            "--only-binary=:all:",
            "--require-hashes",
            "-d",
            "/wh",
            "-r",
            "/req.txt",
        ],
        "/",
        network=True,
    )
    if not ran.stopped:
        # the download container may still write the wheelhouse: nothing in it is read
        halt(work, "install")
        record["attribution"] = "sandbox"
        save(work, "install.json", record)
        return
    files = [p for p in wh.iterdir() if p.is_file() and not p.is_symlink()]
    record["wheel_bytes"] = sum(p.stat().st_size for p in files)
    if ran.code != 0:
        record["attribution"] = "sandbox"  # the download, with the network: never the author's
        save(work, "install.json", record)
        disk_sample(work)
        return
    record["wheels"] = sorted(sha256_file(p) for p in files)
    mounts = [(req, "/req.txt", "ro"), (wh, "/wh", "ro"), (env, "/env", "rw")]
    ran = docker(
        image,
        mounts,
        [
            "sh",
            "-c",
            "python3 -I -m venv /env && /env/bin/python -I -m "
            "pip install --no-index --no-deps --require-hashes "
            "--find-links /wh -r /req.txt",
        ],
        "/",
    )
    if not ran.stopped:
        halt(work, "install")
    if ran.code == 0 and ran.stopped:
        record["status"] = "installed"
        record["wheels_verified"] = total
    else:
        # an exit code cannot tell a broken wheel from an image or transcription fault:
        # Refute's side (lock-spec, section 6), never a demonstrated artifact defect
        record["attribution"] = "unknown"
    save(work, "install.json", record)
    disk_sample(work)


# ---------------------------------------------------------------- author commands


def commands_config(case: str, bundle: Path):
    cfg = config_dir(case, bundle)
    cmds = json.loads((cfg / "c2_commands.json").read_text(encoding="utf-8"))["commands"]
    inv = {}
    with open(cfg / "c2_inventory.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            inv.setdefault(int(row["command"]), []).append(row["path"])
    return cmds, inv


def stdout_rel(c: dict) -> str:
    return (PurePosixPath(c["cwd"]) / c["stdout"]).as_posix()


def run(case: str, bundle: Path, work: Path, image: str) -> None:
    cmds, inv = commands_config(case, bundle)
    regen = work / "regen"
    regen.mkdir(parents=True, exist_ok=True)
    installed = load(work, "install.json", {}).get("status") == "installed"
    fetched = load(work, "fetch.json", {}).get("fetched", False)
    record = {"probes": {"author": probe(image, work)}, "preflight": preflight(image, work)}
    record["commands"] = []
    record["host_stop"] = "none"
    go = installed and fetched and record["probes"]["author"] == 1 and not halted(work)
    for c in cmds:
        i = int(c["index"])
        rec = {
            "index": i,
            "skipped": not go,
            "exit_code": None,
            "cwd": c["cwd"],
            "label": " ".join(c["argv"]).replace("{py}", "python"),
            "outputs": {},
        }
        if go:
            run_one(c, i, inv.get(i, []), rec, work, image)
            if halted(work):
                go = False  # a container not seen stopped: nothing more touches the scratch
            elif rec.get("cleanup_failed"):
                # a stale file could remain in the scratch: no later command reads it (Refute's
                # side, their units not completed), and the comparator still runs
                go, record["host_stop"] = False, "cleanup"
            elif disk_growth(work) > DISK_STOP:
                # the runner disk outgrew its bound: the later commands are skipped (Refute's
                # side, their units not completed), and the comparator still runs
                go, record["host_stop"] = False, "disk"
        record["commands"].append(rec)
    save(work, "run.json", record)
    disk_sample(work)


def run_one(c: dict, i: int, paths: list[str], rec: dict, work: Path, image: str) -> None:
    """One author command (lock-spec, section 4, rule 3). Each path of E it owns is deleted
    first; a deletion that fails makes that path ``cleanup_failed`` (Refute's side) and it is
    never copied. Standard output is installed, and the paths are copied, only when the
    container was started and has been seen stopped; a container that never started leaves
    its paths ``not_started`` and the command ``skipped`` with ``not_started``."""
    scratch, meta, regen = work / "scratch", work / "meta", work / "regen"
    cleanup_failed = set()
    for rel in paths:
        try:
            remove_leaf(scratch, rel)
        except (UnsafePathError, OSError):
            cleanup_failed.add(rel)
    if cleanup_failed:
        # a stale output could remain: the command never runs against it (Refute's side)
        rec["skipped"], rec["cleanup_failed"] = True, True
        rec["outputs"] = {rel: "cleanup_failed" for rel in paths}
        return
    argv = [a.replace("{py}", "/env/bin/python") for a in c["argv"]]
    out, err = meta / f"cmd_{i}.out", meta / f"cmd_{i}.err"
    rec["stdout_file"], rec["stderr_file"] = out.name, err.name
    workdir = "/work" if c["cwd"] == "." else f"/work/{c['cwd']}"
    with open(out, "wb") as so, open(err, "wb") as se:
        ran = docker(
            image,
            [(scratch, "/work", "rw"), (work / "env", "/env", "ro")],
            argv,
            workdir,
            env={"PY": "/env/bin/python", "PYTHONDONTWRITEBYTECODE": "1", "MPLBACKEND": "Agg"},
            stdout=so,
            stderr=se,
        )
    if not ran.stopped:
        halt(work, f"command_{i}")
        rec["exit_code"] = None
        rec["outputs"] = {rel: "halted" for rel in paths}
        return
    if not ran.started:
        rec["skipped"], rec["not_started"] = True, True
        rec["outputs"] = {rel: "not_started" for rel in paths}
        return
    rec["exit_code"] = ran.code
    rec["timed_out"] = ran.timed_out
    rec["oom"] = ran.oom
    if c["cwd"] == "selection" and c["argv"] == ["bash", "run_all.sh"]:
        # the search's per-step logs, as they were when the search exited: the attribution
        # reads these copies, never the scratch, which later commands can change
        capture_search_logs(scratch, meta / "search_logs")
    if c.get("stdout") and stdout_rel(c) not in cleanup_failed:
        # reproduce.py writes this file from the command's standard output; the host writes
        # it after the command exits, so no placeholder exists while it runs
        try:
            install_file(scratch, stdout_rel(c), out)
        except (UnsafePathError, OSError):
            cleanup_failed.add(stdout_rel(c))
    if cleanup_failed:
        rec["cleanup_failed"] = True  # the captured output could not be written: stop after
    for rel in paths:
        if rel in cleanup_failed:
            rec["outputs"][rel] = "cleanup_failed"
            continue
        try:
            rec["outputs"][rel] = snapshot(scratch, rel, regen)
        except (UnsafePathError, OSError):
            rec["outputs"][rel] = "copy_failed"


def capture_search_logs(scratch: Path, dest: Path) -> None:
    """Copy each regular ``selection/out/log_<step>.txt`` of the scratch into ``dest``."""
    try:
        parent = safe_parent(scratch, SEARCH_LOG.format("x"), create=False)
        names = sorted(os.listdir(parent)) if parent is not None else []
    except (UnsafePathError, OSError):
        return
    for name in names:
        if name.startswith("log_s") and name.endswith(".txt") and name[4:-4].isidentifier():
            try:
                snapshot(scratch, f"selection/out/{name}", dest)
            except (UnsafePathError, OSError):
                continue


def preflight(image: str, work: Path) -> dict:
    out = {}
    for tool in (*PREFLIGHT_TOOLS, "python3"):
        ran = docker(image, [], ["sh", "-c", f"command -v {tool}"], "/", timeout=60)
        if not ran.stopped:
            halt(work, "preflight")
        out["python" if tool == "python3" else tool] = ran.started and ran.code == 0
    return out


# ---------------------------------------------------------------- C4


def clean_exit(cmd: dict) -> bool:
    """A command that ran and exited 0, with no timeout and no kill for memory."""
    code = cmd.get("exit_code")
    if cmd.get("skipped") or cmd.get("timed_out") or cmd.get("oom"):
        return False
    return isinstance(code, int) and not isinstance(code, bool) and code == 0


def c4(case: str, bundle: Path, work: Path, image: str) -> None:
    cfg = config_dir(case, bundle)
    seeds = json.loads((cfg / "c4_seeds.json").read_text(encoding="utf-8"))["seeds"]
    run_rec = load(work, "run.json", {"commands": []})
    search = next((c for c in run_rec["commands"] if c["index"] == 0), None)
    runs, refused, stop = 0, False, run_rec.get("host_stop", "none")
    root = work / "c4"
    root.mkdir(parents=True, exist_ok=True)
    # the same success check as the attribution's: a timeout, a kill for memory or an exit
    # that is not a recorded integer is never a success, whatever the code (lock-spec, section 6)
    go = search is not None and clean_exit(search) and not halted(work)
    if go and stop == "none":  # any host stop of the main loop (disk, cleanup) stops C4 too
        import c4_patch

        source = work / "scratch" / "selection"
        base = work / "reference" / "selection"
        # every container has been seen stopped (``halted`` is false), so nothing writes the
        # scratch now; the copy is taken only from a tree of real directories and regular files,
        # ``.git`` included, the same set of paths that copytree copies, and it is checked again
        refused = not regular_tree(source)
        for seed in [] if refused else seeds:
            if disk_growth(work) > DISK_STOP:
                stop = "disk"  # no further copy or container (lock-spec, section 7)
                break
            sel = root / str(seed) / "selection"
            shutil.copytree(source, sel, symlinks=True)
            if not regular_tree(sel):
                refused = True
                break
            try:
                # the pinned scripts of the reference tree are the patch base (lock-spec, section 9)
                c4_patch.apply(sel, int(seed), base)
                for name in ("s6_summary.json", "s7_summary.json"):
                    remove_leaf(sel, f"out/{name}")
            except (ValueError, OSError, UnsafePathError):
                continue
            ran_all = True
            for script in ("s6_inject.py", "s7_tyc_field.py"):
                if disk_growth(work) > DISK_STOP:
                    stop, ran_all = "disk", False
                    break
                ran = docker(
                    image,
                    [(sel, "/work/selection", "rw"), (work / "env", "/env", "ro")],
                    ["/env/bin/python", script],
                    "/work/selection",
                    env={"PYTHONDONTWRITEBYTECODE": "1", "MPLBACKEND": "Agg"},
                    timeout=C4_TIMEOUT,
                )
                ran_all = ran_all and ran.started and ran.stopped
                if not ran.stopped:
                    halt(work, "c4")
                    break
            if halted(work) or stop == "disk":
                break
            runs += int(ran_all)
    save(work, "c4.json", {"c4_runs": runs, "c4_refused": refused, "stop": stop})
    disk_sample(work)


# ---------------------------------------------------------------- compare


EXPECTED_RESULTS = (
    "c1.json",
    "c2.json",
    "c3.json",
    "c4.json",
    "c5.json",
    "attribution.json",
    "integrity.json",
    "verdicts.json",
)
# which claims each comparator file is evidence for (lock-spec, section 7, "Partial output")
DEPENDS = {
    "c1.json": ("C1",),
    "c2.json": ("C2",),
    "c3.json": ("C3",),
    "c4.json": (),
    "c5.json": (),
    "attribution.json": ("C2", "C3"),
    "integrity.json": ("C1", "C2", "C3"),
    "verdicts.json": ("C1", "C2", "C3"),
}
STUBS = {
    "c1.json": {"claim": "C1", "rows": [], "files_read": []},
    "c2.json": {"claim": "C2", "items": []},
    "c3.json": {"claim": "C3", "units": []},
    "c4.json": {"diagnostic": "C4", "status": "not_run", "seeds": []},
    "c5.json": {"diagnostic": "C5", "status": "not_assessed_artifact_missing"},
    "attribution.json": {},
    "integrity.json": {},
}


def expected_units(cfg: Path) -> dict[str, int]:
    """The frozen expected coverage (as ``compare/run.py`` computes it)."""
    with open(cfg / "c1_manifest.csv", encoding="utf-8", newline="") as f:
        n1 = sum(1 for _ in csv.DictReader(f))
    with open(cfg / "c2_inventory.csv", encoding="utf-8", newline="") as f:
        n2 = sum(1 for _ in csv.DictReader(f))
    return {"C1": n1, "C2": n2, "C3": 6}


def compare(case: str, bundle: Path, work: Path, image: str, lock_sha256: str) -> None:
    results, meta = work / "results", work / "meta"
    results.mkdir(parents=True, exist_ok=True)
    (work / "regen").mkdir(parents=True, exist_ok=True)
    ref_sums = load(work, "reference.json", {})
    ref_now = {rel: sha256_file(work / "reference" / rel) for rel in tree_files(work / "reference")}
    containment = {
        "bundle_unchanged": bundle_check.check(bundle, lock_sha256) is None,
        "reference_unchanged": bool(ref_sums) and ref_now == ref_sums,
        "results_clean": not any(results.iterdir()),
        "containers_stopped": not halted(work),
    }
    fetch_rec, run_rec = load(work, "fetch.json", {}), load(work, "run.json", {"commands": []})
    host = {
        "commands": run_rec["commands"],
        "author_commit_ok": fetch_rec.get("author_commit_ok"),
        "install": load(work, "install.json", {}),
    }
    save(work, "host.json", host)
    comparator_probe = probe(image, work) if containment["containers_stopped"] else 0
    if all(containment.values()) and comparator_probe == 1:
        cfg = "/bundle" if case == "real" else f"/bundle/synthetic/{SYNTHETIC[case]}"
        mounts = [
            (bundle, "/bundle", "ro"),
            (work / "reference", "/reference", "ro"),
            (work / "scratch", "/scratch", "ro"),
            (work / "regen", "/regen", "ro"),
            (meta, "/meta", "ro"),
            (work / "c4", "/c4", "ro"),
            (results, "/results", "rw"),
        ]
        ran = docker(
            image,
            mounts,
            [
                "python3",
                "-I",
                "-B",
                "/bundle/compare/run.py",
                "--config",
                cfg,
                "--reference",
                "/reference",
                "--scratch",
                "/scratch",
                "--regen",
                "/regen",
                "--meta",
                "/meta",
                "--c4",
                "/c4",
                "--results",
                "/results",
                "--scratch-root",
                "/work",
            ],
            "/",
            timeout=60 * 60,
        )
        if not ran.stopped:
            # the comparator's container may still write the results: nothing is packaged
            halt(work, "compare")
            containment["containers_stopped"] = False
            save(work, "compare.json", {"containment": containment, "comparator_probe": 0})
            return
    complete_results(results, expected_units(config_dir(case, bundle)))
    save(work, "compare.json", {"containment": containment, "comparator_probe": comparator_probe})
    disk_sample(work)


def complete_results(results: Path, expected: dict[str, int]) -> None:
    """Partial output (lock-spec, section 7). A comparator file that is **missing** is replaced
    by a fixed stub, and only the claims that file is evidence for (``DEPENDS``) become
    INCONCLUSIVE, with their frozen expected coverage; the other claims keep their verdicts.
    A file that is present is never replaced: if it breaks its schema, the final scan refuses
    it and fails the job, so a schema violation is never hidden behind a stub. A file the
    comparator should not have written is left in place for the same reason."""
    import scan

    bad = [name for name in EXPECTED_RESULTS if not os.path.lexists(results / name)]
    if not bad:
        return
    if "verdicts.json" not in bad:
        try:
            # read without following a link and only from a regular file (scan.read_regular)
            raw = scan.read_regular(results / "verdicts.json")
            scan.scan_file(results / "verdicts.json")
        except (OSError, scan.ScanError):
            return  # left as written: the final scan refuses it
    for name in bad:
        if name in STUBS:
            create_new(results / name, json.dumps(STUBS[name]))
    if "verdicts.json" in bad:
        doc = {"verdicts": {}, "comparator_errors": {}}
    else:
        doc = json.loads(raw.decode("utf-8"))
    affected = {claim for name in bad for claim in DEPENDS[name]}
    for claim in ("C1", "C2", "C3"):
        if claim in affected or claim not in doc["verdicts"]:
            doc["verdicts"][claim] = {
                "verdict": "INCONCLUSIVE",
                "expected": expected[claim],
                "completed": 0,
                "failed": 0,
                "integrity_checked": 0,
                "integrity_total": 0,
            }
    doc["comparator_errors"]["partial"] = "+".join(bad)
    tmp = results.parent / "verdicts.json.new"
    create_new(tmp, json.dumps(doc))
    os.replace(tmp, results / "verdicts.json")


def create_new(path: Path, text: str) -> None:
    """Write ``text`` to ``path``, which must not exist (no link is followed)."""
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | NOFOLLOW, 0o644)
    with os.fdopen(fd, "wb") as out:
        out.write(text.encode("utf-8"))


# ---------------------------------------------------------------- finish


def host_stop(run_rec: dict, c4_rec: dict) -> str:
    """Why the host stopped starting the author's code early: ``disk``, ``cleanup`` or
    ``none`` (sealed in the provenance)."""
    if "disk" in (run_rec.get("host_stop"), c4_rec.get("stop")):
        return "disk"
    return "cleanup" if run_rec.get("host_stop") == "cleanup" else "none"


def finish(
    case: str,
    bundle: Path,
    work: Path,
    image: str,
    lock_sha256: str,
    refute_commit: str,
    workflow_blob: str,
    gpg_version: str,
) -> int:
    disk_sample(work)
    p = pins(bundle)
    fetch_rec, run_rec = load(work, "fetch.json", {}), load(work, "run.json", {})
    inst, cmp_rec = load(work, "install.json", {}), load(work, "compare.json", {})
    c4_rec, disk = load(work, "c4.json", {}), load(work, "disk.json", {"first": 0, "max": 0})
    status_lines = []
    lines_file = work / "status.lines"
    if lines_file.is_file():
        status_lines = [ln.split() for ln in lines_file.read_text(encoding="ascii").splitlines()]
    install_rec = {
        "status": inst.get("status", "skipped"),
        "wheels_verified": int(inst.get("wheels_verified", 0)),
        "wheels_total": int(inst.get("wheels_total", 0)),
    }
    if inst.get("attribution"):
        install_rec["attribution"] = inst["attribution"]
    zen = fetch_rec.get("zenodo", {})
    provenance = {
        "case": case,
        "run_id": int(os.environ.get("GITHUB_RUN_ID", "0")),
        "run_attempt": int(os.environ.get("GITHUB_RUN_ATTEMPT", "0")),
        "refute_commit": refute_commit,
        "author_commit": fetch_rec.get("author_commit", ZERO40),
        "author_commit_ok": bool(fetch_rec.get("author_commit_ok", False)),
        "image_digest": p["image"].split("@", 1)[1],
        "lock_sha256": lock_sha256,
        "workflow_blob": workflow_blob,
        "key_fingerprint": p["public_key_fingerprint"].lower(),
        "gpg_version": gpg_version,
        "wheels": inst.get("wheels", [])[:20],
        "install": install_rec,
        "probes": {
            "author": int(run_rec.get("probes", {}).get("author", 0)),
            "comparator": int(cmp_rec.get("comparator_probe", 0)),
        },
        "preflight": {
            k: bool(v)
            for k, v in run_rec.get(
                "preflight", {"bash": False, "nice": False, "shasum": False, "python": False}
            ).items()
        },
        "containment": cmp_rec.get(
            "containment",
            {
                "bundle_unchanged": False,
                "reference_unchanged": False,
                "results_clean": False,
                "containers_stopped": False,
            },
        ),
        "commands": [
            {"index": c["index"], "skipped": c["skipped"], "exit_code": c["exit_code"]}
            for c in run_rec.get("commands", [])
        ],
        "c4_runs": int(c4_rec.get("c4_runs", 0)),
        "c4_refused": bool(c4_rec.get("c4_refused", False)),
        "host_stop": host_stop(run_rec, c4_rec),
        "reference_files": int(fetch_rec.get("reference_files", 0)),
        "zenodo": {
            "files": int(zen.get("files", 0)),
            "md5_ok": int(zen.get("md5_ok", 0)),
            "sha256": list(zen.get("sha256", []))[:6],
        },
        "archive_v1": {
            "verified": bool(fetch_rec.get("archive_v1", {}).get("verified", False)),
            **{
                k: int(fetch_rec.get("archive_v1", {}).get(k, 0))
                for k in ("equal", "differing", "missing")
            },
        },
        "bytes": {
            "author_tree": int(fetch_rec.get("author_tree_bytes", 0)),
            "zenodo": int(zen.get("bytes", 0)),
            "wheels": int(inst.get("wheel_bytes", 0)),
            "image": int(inst.get("image_bytes", 0)),
        },
        "disk_peak": max(0, int(disk["max"]) - int(disk["first"])),
    }
    results = work / "results"
    # the two host-owned files are created, never overwritten: if the comparator wrote either,
    # that output is unexpected, so no package is built (exit 3, the step fails)
    try:
        create_new(results / "provenance.json", json.dumps(provenance, sort_keys=True, indent=1))
        create_new(results / "status.json", json.dumps({"lines": status_lines[:40]}))
    except OSError:
        return 3
    return 0


# ---------------------------------------------------------------- synthetic cases only


def plant(bundle: Path, work: Path) -> int:
    """Case syn-print: hand each planted string of synthetic/expected.json to the log writer,
    whose standard output is the job's real log (the workflow pipes this step into it). The
    writer must refuse every one; then the step writes ``planted-refused <count>`` through the
    writer and exits 3, which fails the job. An accepted string would reach the real log, where
    the check before (b3) looks for it, and the count would be short."""
    planted = json.loads((bundle / "synthetic" / "expected.json").read_text(encoding="utf-8"))
    refused = 0
    for text in planted["planted"]:
        for argv in (["commands-step-done", text], [text]):
            code = subprocess.run(
                [sys.executable, "-I", "-B", str(HERE / "status.py"), *argv],
                stderr=subprocess.DEVNULL,
            ).returncode
            refused += int(code != 0)
    sys.stdout.flush()
    subprocess.run(
        [sys.executable, "-I", "-B", str(HERE / "status.py"), "planted-refused", str(refused)],
        check=False,
    )
    save(work, "plant.json", {"refused": refused})
    return 3


# An ID-free Gaia-like row: position, magnitude, parallax and proper motions, no source id.
GAIA_LIKE_ROW = [83.12345, -71.2345, 17.6675, 0.0213, -12.3, 45.6]


def taint(case: str, work: Path) -> int:
    """Cases syn-raw and syn-row: put into the results folder, after the comparator, what the
    scan must refuse (a raw author output; an ID-free Gaia-like row inside a result JSON). It
    exits 0 only when the fixture is in place, so the workflow writes ``taint-done`` before the
    scan; the scan then refuses with its own code and fails the job, so no package is built."""
    results = work / "results"
    if halted(work):
        return 2  # nothing is read after a container that was not seen stopped
    if case == "syn-raw":
        # the host's copy taken when the command exited, never the scratch
        create_new(
            results / "probe_out.txt",
            (work / "regen" / "check" / "probe_out.txt").read_text(encoding="utf-8"),
        )
    elif case == "syn-row":
        import scan

        # read as a regular file, without following a link or blocking; written as a new file
        # and renamed over the result
        c2 = json.loads(scan.read_regular(results / "c2.json").decode("utf-8"))
        c2["items"][0]["row"] = GAIA_LIKE_ROW
        tmp = work / "c2.json.new"
        create_new(tmp, json.dumps(c2))
        os.replace(tmp, results / "c2.json")
    else:
        return 2
    return 0


def main(argv: list[str]) -> int:
    step, case, bundle, work = argv[0], argv[1], Path(argv[2]), Path(argv[3])
    if case != "real" and case not in SYNTHETIC:
        return 2
    if step == "plant":
        return plant(bundle, work) if case == "syn-print" else 2
    if step == "taint":
        return taint(case, work)
    image = pins(bundle)["image"]
    try:
        if step == "fetch":
            fetch(case, bundle, work)
        elif step == "install":
            install(case, bundle, work, image)
        elif step == "run":
            run(case, bundle, work, image)
        elif step == "c4":
            c4(case, bundle, work, image)
        elif step == "compare":
            compare(case, bundle, work, image, argv[4])
        elif step == "finish":
            if load(work, "halted.json", {}).get("step") == "compare":
                return 3  # the comparator was not seen stopped: no package (lock-spec, section 7)
            return finish(case, bundle, work, image, *argv[4:8])
        else:
            return 2
    except Exception:  # noqa: BLE001 - a host failure is recorded by what is missing, never raised
        save(work, f"host_error_{step}.json", {"step": step})
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
