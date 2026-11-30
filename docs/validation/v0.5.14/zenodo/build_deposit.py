"""The v0.5.14 Zenodo draft's files and manifest (the charter, section 3; choice Z: no token, no
API; the maintainer creates the draft in a browser from these files).

    build_deposit.py <commit> [<manifest path>]

(The optional manifest path was added after the first run, whose manifest described the first
deposit README; the default stays ``MANIFEST-sha256.json``.)

Offline. It copies each source file from its committed blob at ``<commit>`` (``git show``) into
``docs/validation/v0.5.14/zenodo/deposit/`` (a copy that exists already must be byte-equal, or the
tool stops), checks every deposit file against its source, and writes
``docs/validation/v0.5.14/zenodo/MANIFEST-sha256.json`` (which must not exist). ``README.md`` is
written by hand in the deposit folder and is checked against its committed blob. It never reads
the working tree for a source. Prints the manifest's SHA-256.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DEPOSIT = "docs/validation/v0.5.14/zenodo/deposit"
MANIFEST = "docs/validation/v0.5.14/zenodo/MANIFEST-sha256.json"
SOURCES = {
    "s3-result-r.json": "docs/validation/v0.5.13/step3/s3-result-r.json",
    "bm-diagnostic-v2.json": "docs/validation/v0.5.13/step3/bm/bm-diagnostic-v2.json",
    "c4a-stage-a.json": "docs/validation/v0.5.13/step3/c4a/c4a-stage-a.json",
    "table1.csv": "docs/validation/v0.5.14/note/table1.csv",
    "make_table.py": "docs/validation/v0.5.14/note/make_table.py",
    "LICENSE": "LICENSE",
    "README.md": "docs/validation/v0.5.14/zenodo/deposit/README.md",
}


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=False)  # noqa: S603,S607


def main() -> int:
    if len(sys.argv) not in (2, 3):
        print(json.dumps({"ok": False, "error": "usage: build_deposit.py <commit> [<manifest>]"}))
        return 2
    manifest_rel = sys.argv[2] if len(sys.argv) == 3 else MANIFEST
    commit = _git("rev-parse", "--verify", sys.argv[1] + "^{commit}").stdout.decode().strip()
    if not commit or (ROOT / manifest_rel).exists():
        print(json.dumps({"ok": False, "error": "not a commit, or the manifest exists"}))
        return 2
    files = []
    for name, src in SOURCES.items():
        blob = _git("show", f"{commit}:{src}")
        if blob.returncode != 0:
            print(json.dumps({"ok": False, "error": f"{src} is not committed at {commit}"}))
            return 1
        dst = ROOT / DEPOSIT / name
        if dst.exists():
            if dst.read_bytes() != blob.stdout:
                print(json.dumps({"ok": False, "error": f"{name} differs from its source"}))
                return 1
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(blob.stdout)
        data = dst.read_bytes()
        files.append({"file": name, "bytes": len(data),
                      "sha256": hashlib.sha256(data).hexdigest(),
                      "source": src, "equal_to_source_at_commit": data == blob.stdout})  # fmt: skip
    if not all(f["equal_to_source_at_commit"] for f in files):
        print(json.dumps({"ok": False, "error": "a file differs from its source"}))
        return 1
    manifest = {
        "schema": "refute-v0514-zenodo-manifest-1",
        "labels": ["exploratory", "method_status: not_validated"],
        "repository": "https://github.com/klucilla/refute",
        "commit": commit,
        "files": files,
    }
    data = (json.dumps(manifest, indent=1) + "\n").encode("utf-8")
    (ROOT / manifest_rel).write_bytes(data)
    print(json.dumps({"ok": True, "commit": commit, "files": len(files),
                      "manifest_sha256": hashlib.sha256(data).hexdigest()}))  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
