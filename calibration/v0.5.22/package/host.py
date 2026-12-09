"""The trusted host steps of the v0.5.22 workflow (lock-spec, section 7; standard library only).

    python3 -I host.py STEP CASE BUNDLE WORK

``STEP`` is one of ``fetch``, ``install``, ``run``, ``c4``, ``compare``, ``finish``. ``CASE`` is
``real`` or one of the synthetic cases of ``synthetic/expected.json``. ``BUNDLE`` is the frozen
``calibration/v0.5.22`` folder at the dispatched Refute commit, already passed by
``bundle_check.py``; ``WORK`` is an empty folder in the runner's temporary space.

Every step except ``finish`` records what happened in ``WORK/meta/*.json`` and exits 0 whatever
the author's code, the install or the comparator did (charter amendment 1, section A: the job ends
the same way for any verdict). Nothing here prints a value: the workflow redirects this script's
output to files that never leave the runner, and the only log writer is ``status.py``.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import tarfile
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bundle_check  # noqa: E402

COMMAND_TIMEOUT = 150 * 60
C4_TIMEOUT = 20 * 60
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


def git(*args: str, cwd: Path) -> str:
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True, timeout=600
    ).stdout.strip()


# ---------------------------------------------------------------- fetch


def fetch(case: str, bundle: Path, work: Path) -> None:
    p = pins(bundle)
    src = work / "src"
    record = {
        "author_commit": ZERO40,
        "author_commit_ok": False,
        "zenodo": {"files": 0, "md5_ok": 0},
        "archive_v1": {"equal": 0, "differing": 0, "missing": 0},
        "fetched": False,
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
            record["zenodo"], zen = fetch_zenodo(p, work / "zen")
            record["archive_v1"] = archive_identity(p, src, zen)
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
        record["fetched"] = True
        reference, scratch = work / "reference", work / "scratch"
        shutil.copytree(src, reference, symlinks=True)
        shutil.copytree(src, scratch, symlinks=True)
        sums = {rel: sha256_file(reference / rel) for rel in tree_files(reference)}
        save(work, "reference.json", sums)
        make_read_only(reference)
        record["reference_files"] = len(sums)
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, IndexError):
        record["fetched"] = False
    save(work, "fetch.json", record)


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


def fetch_zenodo(p: dict, dest: Path):
    dest.mkdir(parents=True, exist_ok=True)
    ok = 0
    for f in p["zenodo"]:
        url = p["zenodo_url_template"].format(record=f["record"], file=f["file"])
        target = dest / f["file"]
        with urllib.request.urlopen(url, timeout=120) as resp, open(target, "wb") as out:
            shutil.copyfileobj(resp, out)
        data = target.read_bytes()
        ok += int(hashlib.md5(data).hexdigest() == f["md5"] and len(data) == f["bytes"])
    return {"files": len(p["zenodo"]), "md5_ok": ok}, dest


def archive_identity(p: dict, src: Path, zen: Path) -> dict:
    git("fetch", "-q", "--depth", "1", p["author_repository"], p["author_tag_v1_commit"], cwd=src)
    listing = git("ls-tree", "-r", p["author_tag_v1_commit"], cwd=src)
    tree = {}
    for line in listing.splitlines():
        meta, path = line.split("\t", 1)
        tree[path] = meta.split()[2]
    out = zen / "v1"
    with tarfile.open(zen / "tyc7188-gaia-dr4-search-v1.tar.xz") as tar:
        tar.extractall(out, filter="data")
    files = tree_files(out)
    tops = {f.split("/", 1)[0] for f in files}
    strip = len(tops) == 1 and all("/" in f for f in files)
    counts = {"equal": 0, "differing": 0, "missing": 0}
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
) -> int:
    cmd = [
        "docker",
        "run",
        "--rm",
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
    try:
        return subprocess.run(
            cmd,
            stdout=stdout or subprocess.DEVNULL,
            stderr=stderr or subprocess.DEVNULL,
            timeout=timeout,
        ).returncode
    except subprocess.TimeoutExpired:
        return -1


def probe(image: str) -> int:
    """1 when the network probe fails inside a network-less container, as it must."""
    return int(docker(image, [], ["python3", "-I", "-c", PROBE], "/", timeout=60) == 7)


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
    record = {"status": "failed", "wheels_verified": 0, "wheels_total": total, "wheels": []}
    mounts = [(req, "/req.txt", "ro"), (wh, "/wh", "rw")]
    code = docker(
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
    if code != 0:
        record["attribution"] = "sandbox"
        save(work, "install.json", record)
        return
    record["wheels"] = sorted(sha256_file(p) for p in wh.iterdir() if p.is_file())
    mounts = [(req, "/req.txt", "ro"), (wh, "/wh", "ro"), (env, "/env", "rw")]
    code = docker(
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
    if code == 0:
        record["status"] = "installed"
        record["wheels_verified"] = total
    else:
        record["attribution"] = "author"
    save(work, "install.json", record)


# ---------------------------------------------------------------- author commands


def commands_config(case: str, bundle: Path):
    cfg = config_dir(case, bundle)
    cmds = json.loads((cfg / "c2_commands.json").read_text(encoding="utf-8"))["commands"]
    inv = {}
    with open(cfg / "c2_inventory.csv", encoding="utf-8", newline="") as f:
        import csv

        for row in csv.DictReader(f):
            inv.setdefault(int(row["command"]), []).append(row["path"])
    return cmds, inv


def run(case: str, bundle: Path, work: Path, image: str) -> None:
    cmds, inv = commands_config(case, bundle)
    scratch, meta = work / "scratch", work / "meta"
    installed = load(work, "install.json", {}).get("status") == "installed"
    fetched = load(work, "fetch.json", {}).get("fetched", False)
    record = {"probes": {"author": probe(image)}, "preflight": preflight(image), "commands": []}
    go = installed and fetched and record["probes"]["author"] == 1
    for c in cmds:
        i = int(c["index"])
        rec = {
            "index": i,
            "skipped": not go,
            "exit_code": None,
            "cwd": c["cwd"],
            "label": " ".join(c["argv"]).replace("{py}", "python"),
        }
        if go:
            for rel in inv.get(i, []):
                target = scratch / rel
                if target.is_file() or target.is_symlink():
                    target.unlink()
            argv = [a.replace("{py}", "/env/bin/python") for a in c["argv"]]
            err = meta / f"cmd_{i}.err"
            if c.get("stdout"):
                out_path = scratch / c["cwd"] / c["stdout"]
                out_path.parent.mkdir(parents=True, exist_ok=True)
            else:
                out_path = meta / f"cmd_{i}.out"
                rec["stdout_file"] = out_path.name
            rec["stderr_file"] = err.name
            workdir = "/work" if c["cwd"] == "." else f"/work/{c['cwd']}"
            with open(out_path, "wb") as so, open(err, "wb") as se:
                rec["exit_code"] = docker(
                    image,
                    [(scratch, "/work", "rw"), (work / "env", "/env", "ro")],
                    argv,
                    workdir,
                    env={
                        "PY": "/env/bin/python",
                        "PYTHONDONTWRITEBYTECODE": "1",
                        "MPLBACKEND": "Agg",
                    },
                    stdout=so,
                    stderr=se,
                )
        record["commands"].append(rec)
    save(work, "run.json", record)


def preflight(image: str) -> dict:
    out = {}
    for tool in (*PREFLIGHT_TOOLS, "python3"):
        out["python" if tool == "python3" else tool] = (
            docker(image, [], ["sh", "-c", f"command -v {tool}"], "/", timeout=60) == 0
        )
    return out


# ---------------------------------------------------------------- C4


def c4(case: str, bundle: Path, work: Path, image: str) -> None:
    cfg = config_dir(case, bundle)
    seeds = json.loads((cfg / "c4_seeds.json").read_text(encoding="utf-8"))["seeds"]
    run_rec = load(work, "run.json", {"commands": []})
    search = next((c for c in run_rec["commands"] if c["index"] == 0), None)
    runs = 0
    root = work / "c4"
    root.mkdir(parents=True, exist_ok=True)
    if search and not search["skipped"] and search["exit_code"] == 0:
        import c4_patch

        for seed in seeds:
            sel = root / str(seed) / "selection"
            shutil.copytree(work / "scratch" / "selection", sel, symlinks=True)
            try:
                c4_patch.apply(sel, int(seed))
            except (ValueError, OSError):
                continue
            for name in ("s6_summary.json", "s7_summary.json"):
                (sel / "out" / name).unlink(missing_ok=True)
            for script in ("s6_inject.py", "s7_tyc_field.py"):
                docker(
                    image,
                    [(sel, "/work/selection", "rw"), (work / "env", "/env", "ro")],
                    ["/env/bin/python", script],
                    "/work/selection",
                    env={"PYTHONDONTWRITEBYTECODE": "1", "MPLBACKEND": "Agg"},
                    timeout=C4_TIMEOUT,
                )
            runs += 1
    save(work, "c4.json", {"c4_runs": runs})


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


def compare(case: str, bundle: Path, work: Path, image: str, lock_sha256: str) -> None:
    results, meta = work / "results", work / "meta"
    results.mkdir(parents=True, exist_ok=True)
    ref_sums = load(work, "reference.json", {})
    ref_now = {rel: sha256_file(work / "reference" / rel) for rel in tree_files(work / "reference")}
    containment = {
        "bundle_unchanged": bundle_check.check(bundle, lock_sha256) is None,
        "reference_unchanged": bool(ref_sums) and ref_now == ref_sums,
        "results_clean": not any(results.iterdir()),
    }
    fetch_rec, run_rec = load(work, "fetch.json", {}), load(work, "run.json", {"commands": []})
    host = {
        "commands": run_rec["commands"],
        "author_commit_ok": fetch_rec.get("author_commit_ok"),
        "install": load(work, "install.json", {}),
    }
    save(work, "host.json", host)
    comparator_probe = probe(image)
    if all(containment.values()) and comparator_probe == 1:
        cfg = "/bundle" if case == "real" else f"/bundle/synthetic/{SYNTHETIC[case]}"
        mounts = [
            (bundle, "/bundle", "ro"),
            (work / "reference", "/reference", "ro"),
            (work / "scratch", "/scratch", "ro"),
            (meta, "/meta", "ro"),
            (work / "c4", "/c4", "ro"),
            (results, "/results", "rw"),
        ]
        docker(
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
    complete_results(results)
    save(work, "compare.json", {"containment": containment, "comparator_probe": comparator_probe})


def complete_results(results: Path) -> None:
    """A missing or unreadable comparator file is replaced by a fixed record, and every claim
    becomes INCONCLUSIVE (lock-spec, section 7, "Failures": partial output)."""
    import scan

    bad = []
    for name in EXPECTED_RESULTS:
        p = results / name
        try:
            scan.scan_file(p)
        except (OSError, scan.ScanError):
            bad.append(name)
    for p in results.iterdir():
        if p.name not in EXPECTED_RESULTS:
            p.unlink()
    if not bad:
        return
    empty = {
        "c1.json": {"claim": "C1", "rows": [], "files_read": []},
        "c2.json": {"claim": "C2", "items": []},
        "c3.json": {"claim": "C3", "units": []},
        "c4.json": {"diagnostic": "C4", "status": "not_run", "seeds": []},
        "c5.json": {"diagnostic": "C5", "status": "not_assessed_artifact_missing"},
        "attribution.json": {},
        "integrity.json": {},
    }
    for name in bad:
        if name in empty:
            (results / name).write_text(json.dumps(empty[name]), encoding="utf-8")
    zero = {
        "verdict": "INCONCLUSIVE",
        "expected": 0,
        "completed": 0,
        "failed": 0,
        "integrity_checked": 0,
        "integrity_total": 0,
    }
    (results / "verdicts.json").write_text(
        json.dumps(
            {
                "verdicts": {c: dict(zero) for c in ("C1", "C2", "C3")},
                "comparator_errors": {"run": "partial"},
            }
        ),
        encoding="utf-8",
    )


# ---------------------------------------------------------------- finish


def finish(
    case: str,
    bundle: Path,
    work: Path,
    image: str,
    lock_sha256: str,
    refute_commit: str,
    workflow_blob: str,
    gpg_version: str,
) -> None:
    p = pins(bundle)
    fetch_rec, run_rec = load(work, "fetch.json", {}), load(work, "run.json", {})
    inst, cmp_rec = load(work, "install.json", {}), load(work, "compare.json", {})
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
            {"bundle_unchanged": False, "reference_unchanged": False, "results_clean": False},
        ),
        "commands": [
            {"index": c["index"], "skipped": c["skipped"], "exit_code": c["exit_code"]}
            for c in run_rec.get("commands", [])
        ],
        "c4_runs": int(load(work, "c4.json", {}).get("c4_runs", 0)),
        "reference_files": int(fetch_rec.get("reference_files", 0)),
        "zenodo": fetch_rec.get("zenodo", {"files": 0, "md5_ok": 0}),
        "archive_v1": fetch_rec.get("archive_v1", {"equal": 0, "differing": 0, "missing": 0}),
    }
    results = work / "results"
    (results / "provenance.json").write_text(
        json.dumps(provenance, sort_keys=True, indent=1), encoding="utf-8"
    )
    (results / "status.json").write_text(json.dumps({"lines": status_lines[:40]}), encoding="utf-8")


def plant(bundle: Path, work: Path) -> int:
    """Case syn-print: hand each planted string of synthetic/expected.json to the log writer.
    The writer must refuse every one; a refusal fails the step (exit 3), and an accepted line
    would be a failed test that the check before (b3) catches in the real log."""
    planted = json.loads((bundle / "synthetic" / "expected.json").read_text(encoding="utf-8"))
    refused = 0
    for text in planted["planted"]:
        for argv in (["commands-step-done", text], [text]):
            code = subprocess.run(
                [sys.executable, "-I", "-B", str(HERE / "status.py"), *argv],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            ).returncode
            refused += int(code != 0)
    save(work, "plant.json", {"refused": refused})
    return 3


# An ID-free Gaia-like row: position, magnitude, parallax and proper motions, no source id.
GAIA_LIKE_ROW = [83.12345, -71.2345, 17.6675, 0.0213, -12.3, 45.6]


def taint(case: str, work: Path) -> int:
    """Cases syn-raw and syn-row: put into the results folder, after the comparator, what the
    scan must refuse (a raw author output; an ID-free Gaia-like row inside a result JSON). The
    scan that follows fails the job, so no package is built."""
    results = work / "results"
    if case == "syn-raw":
        shutil.copyfile(work / "scratch" / "check" / "probe_out.txt", results / "probe_out.txt")
    elif case == "syn-row":
        c2 = json.loads((results / "c2.json").read_text(encoding="utf-8"))
        c2["items"][0]["row"] = GAIA_LIKE_ROW
        (results / "c2.json").write_text(json.dumps(c2), encoding="utf-8")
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
            finish(case, bundle, work, image, *argv[4:8])
            return 0
        else:
            return 2
    except Exception:  # noqa: BLE001 - a host failure is recorded by what is missing, never raised
        save(work, f"host_error_{step}.json", {"step": step})
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
