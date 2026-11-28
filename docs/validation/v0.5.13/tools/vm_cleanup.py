"""AA3, second part (#218, recorded at comment 7240923686): part E of the VM decommissioning
checklist (#135), inside the project only.

    vm_cleanup.py --mode check|delete

The targets are literals:
- the folders ``.cache/vm/media``, ``.cache/vm/evidence`` and ``.cache/v0513/vm-admin-copy``;
- the ten scripts and JSON files at the top of ``.cache/vm``.

``.cache/vm/ssh`` and ``.cache/vm/gnupg`` (the SSH key and the keyring) are never targets, and the
script never enters them: it only checks, in the listing of ``.cache/vm``, that both names are
there as plain folders before and after. Nothing outside the project is touched.

**Checks, in both modes** (nothing is deleted if any check fails):
1. The gate: AA3's first part recorded problems 0 (``vm-archive/summary-d0.json``) for D0's CSV as
   it is now, and the Drive's copies of D0's and A4's CSVs have the recorded SHA-256.
2. ``.cache``, ``.cache/vm``, ``.cache/v0513`` and every target are plain folders or files (no
   reparse point), inside the project's ``.cache``, outside ``ssh`` and ``gnupg``.
3. The walk: each target folder is walked with ``os.scandir`` and ``lstat``, without following
   links; any reparse point, any entry that is neither a plain file nor a plain folder, any
   enumeration error and any path of 240 characters or more is a problem.
4. Each file is archived with the same bytes. A file of ``.cache/vm`` must have a ``cache-vm`` row
   in the Drive's ``manifest.tsv``, with the same SHA-256 as the file now, and its copy on the
   Drive (``cache-vm/<path>``) must have it too. A file of ``vm-admin-copy`` must have a row in
   ``manifest-admin-copy.tsv`` and its copy under ``admin-copy/``. Each manifest's SHA-256 must
   equal the one in its committed summary.

**Delete mode,** after every check passes: only the checked inventory is deleted. Right before
each removal, the file's path and ancestors are validated again and its bytes hashed again; a
change stops the deletion (a residual race between that check and the removal remains, on a
machine where the launcher's lock serializes the phase's units). Each listed file is removed by its
path (a read-only flag is cleared first), then each listed folder, deepest first, with
``os.rmdir``, which fails on anything not in the inventory. A Drive copy counts only if it is a
plain file that resolves inside the Drive folder and is not the source itself. An error stops the
deletion, and the final verification is recorded all the same: ``exists`` on every target (it
must be false), the two protected names, and the listing of ``.cache/vm``.

Writes ``$REFUTE_RUN_OUT/vm-cleanup-<mode>.json``. Exit 1 on any problem.
Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import stat
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[4]
CACHE = PROJECT / ".cache"
VM = CACHE / "vm"
V0513 = CACHE / "v0513"
DEST = Path("K:/Meu Drive/Pessoal/Projetos/refute/vm-decommission-2026-11-27")
RECORD = PROJECT / "docs" / "validation" / "v0.5.13" / "vm-archive"
D0_CSV = V0513 / "vm-pre-d1-hashes.csv"
A4_NAME = "vm-admin-copy-source-hashes.csv"
DIRS = [VM / "media", VM / "evidence", V0513 / "vm-admin-copy"]
FILES = [
    VM / name
    for name in (
        "default-switch.json",
        "last-plan.json",
        "refute-step.ps1",
        "run-partB.ps1",
        "show-acls.ps1",
        "stop-all.ps1",
        "switch-to-build.ps1",
        "switch-to-pull.ps1",
        "switch-to-run-phase.ps1",
        "watch.ps1",
    )
]
PROTECTED = ("ssh", "gnupg")
REPARSE = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
MAX_PATH = 240


class CheckError(Exception):
    pass


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while block := fh.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def plain(st: os.stat_result) -> bool:
    return not (getattr(st, "st_file_attributes", 0) & REPARSE) and not stat.S_ISLNK(st.st_mode)


def protected_state() -> dict[str, bool]:
    with os.scandir(VM) as it:
        names = {e.name: e for e in it}
    return {
        n: n in names and names[n].is_dir(follow_symlinks=False)
        and plain(names[n].stat(follow_symlinks=False))
        for n in PROTECTED
    }  # fmt: skip


def walk(root: Path, files: list[Path], dirs: list[Path]) -> None:
    """Collect plain files and folders under root, without following links; raise on anything
    else."""

    def fail(e: OSError) -> None:
        raise CheckError(f"enumeration error under {root}: {e.strerror}")

    dirs.append(root)
    try:
        entries = list(os.scandir(root))
    except OSError as e:
        fail(e)
    for e in entries:
        p = Path(e.path)
        if len(str(p)) >= MAX_PATH:
            raise CheckError(f"a path of {len(str(p))} characters: {p}")
        st = e.stat(follow_symlinks=False)
        if not plain(st):
            raise CheckError(f"a reparse point: {p}")
        if stat.S_ISDIR(st.st_mode):
            walk(p, files, dirs)
        elif stat.S_ISREG(st.st_mode):
            files.append(p)
        else:
            raise CheckError(f"neither a file nor a folder: {p}")


def manifest(fname: str, summary: str) -> dict[str, list[str]]:
    data = (DEST / fname).read_bytes()
    want = json.loads((RECORD / summary).read_text(encoding="utf-8"))["manifest_sha256"]
    if hashlib.sha256(data).hexdigest() != want:
        raise CheckError(f"the Drive's {fname} differs from its committed summary")
    rows: dict[str, list[str]] = {}
    for row in csv.DictReader(io.StringIO(data.decode("utf-8")), delimiter="\t"):
        if fname == "manifest.tsv":
            if row["label"] != "cache-vm":
                continue
            key, hashes = "cache-vm/" + row["path"], [row["sha256_source"], row["sha256_copy"]]
        else:
            key, hashes = "admin-copy/" + row["path"], [row["sha256_staging"], row["sha256_drive"]]
        if key in rows:
            raise CheckError(f"a duplicate row in {fname}: {key}")
        rows[key] = hashes
    return rows


def validate_path(p: Path) -> None:
    """p and its ancestors up to .cache are plain (no reparse point) and p resolves to itself,
    inside .cache and outside ssh and gnupg."""
    for a in (p, *[x for x in p.parents if x == CACHE or CACHE in x.parents]):
        if not plain(os.lstat(a)):
            raise CheckError(f"a reparse point: {a}")
    r = Path(os.path.realpath(p))
    if r != p:
        raise CheckError(f"a path that resolves elsewhere: {p} -> {r}")
    if p != CACHE and CACHE not in p.parents:
        raise CheckError(f"outside .cache: {p}")
    if any((VM / n) == p or (VM / n) in p.parents for n in PROTECTED):
        raise CheckError(f"inside a protected folder: {p}")


def drive_copy_sha256(copy: Path, source: Path) -> str | None:
    """The SHA-256 of an independent copy on the Drive, or None: the copy must be a plain file
    that resolves inside the Drive folder and is not the source itself."""
    try:
        st = os.lstat(copy)
    except FileNotFoundError:
        return None
    dest = Path(os.path.realpath(DEST))
    if not (plain(st) and stat.S_ISREG(st.st_mode)):
        return None
    if dest not in Path(os.path.realpath(copy)).parents or os.path.samefile(copy, source):
        return None
    return sha256(copy)


def check(listing: list[dict]) -> tuple[dict[Path, str], list[Path]]:
    summary = json.loads((RECORD / "summary-d0.json").read_text(encoding="utf-8"))
    h_d0 = sha256(D0_CSV)
    if not (
        summary.get("schema") == "refute-v0513-vm-d0-archive-1"
        and summary.get("problems") == []
        and summary.get("d0_csv_sha256") == h_d0
        and sha256(DEST / D0_CSV.name) == h_d0
        and sha256(DEST / A4_NAME) == summary["a4_csv_sha256"]["summary"]
        and sha256(DEST / "manifest-d0.tsv") == summary["manifest_sha256"]
    ):
        raise CheckError("the gate: AA3's archive of D0's CSV is not recorded with problems 0")
    for p in (*DIRS, *FILES):
        validate_path(p)
    files: list[Path] = []
    dirs: list[Path] = []
    for d in DIRS:
        walk(d, files, dirs)
    for f in FILES:
        if not stat.S_ISREG(os.lstat(f).st_mode):
            raise CheckError(f"not a plain file: {f}")
        files.append(f)
    archived = {
        **manifest("manifest.tsv", "summary.json"),
        **manifest("manifest-admin-copy.tsv", "summary-admin-copy.json"),
    }
    bad = []
    inventory: dict[Path, str] = {}
    for x in files:
        if VM in x.parents:
            key = "cache-vm/" + x.relative_to(VM).as_posix()
        else:
            key = "admin-copy/" + x.relative_to(DIRS[2]).as_posix()
        h = sha256(x)
        h_copy = drive_copy_sha256(DEST / key, x)
        ok = key in archived and all(v == h for v in archived[key]) and h_copy == h
        if not ok:
            bad.append(str(x))
        inventory[x] = h
        listing.append({"path": x.relative_to(PROJECT).as_posix(), "bytes": x.stat().st_size,
                        "sha256": h, "archived_as": key, "drive_copy_equal": ok})  # fmt: skip
    if bad:
        raise CheckError(f"{len(bad)} file(s) not archived with the same bytes: {bad}")
    return inventory, dirs


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("check", "delete"), required=True)
    mode = ap.parse_args(argv).mode
    out = Path(os.environ["REFUTE_RUN_OUT"])
    targets = [*DIRS, *FILES]
    problems: list[str] = []
    listing: list[dict] = []
    result: dict = {
        "schema": "refute-v0513-vm-cleanup-2",
        "labels": ["exploratory", "method_status: not_validated"],
        "decision": "#218, item AA3 (recorded at comment 7240923686); checklist #135, part E",
        "mode": mode,
        "targets": [t.relative_to(PROJECT).as_posix() for t in targets],
    }
    inventory: dict[Path, str] = {}
    dirs: list[Path] = []
    try:
        for p in (CACHE, VM, V0513):
            validate_path(p)
        result["top_of_cache_vm_before"] = sorted(os.listdir(VM))
        result["protected_before"] = protected_state()
        if not all(result["protected_before"].values()):
            raise CheckError("ssh or gnupg is not a plain folder in .cache/vm")
        inventory, dirs = check(listing)
    except (CheckError, OSError, KeyError, ValueError) as e:
        problems.append(f"check: {e}")
    result["files"] = listing
    result["file_count"] = len(listing)
    result["folder_count"] = len(dirs)
    result["bytes"] = sum(x["bytes"] for x in listing)
    if mode == "delete" and not problems:
        deleted_files = deleted_dirs = 0
        try:
            for f, h in inventory.items():
                # Checked again right before the removal: the path and its ancestors, the type
                # and the bytes (a residual race between this check and the removal remains).
                validate_path(f)
                if not stat.S_ISREG(os.lstat(f).st_mode) or sha256(f) != h:
                    raise CheckError(f"changed since the check: {f}")
                if os.lstat(f).st_file_attributes & stat.FILE_ATTRIBUTE_READONLY:
                    os.chmod(f, stat.S_IWRITE)
                os.remove(f)
                deleted_files += 1
            for d in sorted(dirs, key=lambda p: len(p.parts), reverse=True):
                validate_path(d)
                os.rmdir(d)
                deleted_dirs += 1
        except (CheckError, OSError) as e:
            problems.append(f"delete stopped: {e}")
        result["deleted"] = {"files": deleted_files, "folders": deleted_dirs}
        try:
            result["exists_after"] = {
                t.relative_to(PROJECT).as_posix(): os.path.lexists(t) for t in targets
            }
            result["protected_after"] = protected_state()
            result["top_of_cache_vm_after"] = sorted(os.listdir(VM))
            if any(result["exists_after"].values()):
                problems.append("a target still exists")
            if not all(result["protected_after"].values()):
                problems.append("ssh or gnupg is missing after the deletion")
        except OSError as e:
            problems.append(f"final verification: {e}")
    result["problems"] = problems
    text = json.dumps(result, indent=1)
    (out / f"vm-cleanup-{mode}.json").write_text(text + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"mode": mode, "files": len(listing), "folders": len(dirs),
                      "bytes": result["bytes"], "problems": problems,
                      "exists_after": result.get("exists_after")}))  # fmt: skip
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
