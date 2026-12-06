"""Block DW, step 1: read the published Zenodo record of Refute 0.5.20 and the GitHub release
v0.5.20 through their public APIs (no token), download the record's archive file once to check
Zenodo's MD5 and compute its SHA-256, and print the public facts as one JSON record.

Pattern of docs/validation/v0.5.8/zenodo_check.py. Read-only towards both services: GETs only.
Usage (from the project root):
``.venv/Scripts/python.exe -I docs/releases/v0.5.20-checks/publication_check.py <download folder>
[--out <json>]``. The archive file stays in the download folder (regenerable); a file already there
with the record's size is reused rather than downloaded again, and its MD5 and SHA-256 are computed
either way. The release body is compared with the notes body at 3a09ae7b both as bytes and with
CRLF line endings normalized to LF.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ZENODO = "https://zenodo.org/api/records/24882631"
GITHUB = "https://api.github.com/repos/klucilla/refute/releases/tags/v0.5.20"
NEW_LINK = "https://github.com/klucilla/refute/releases/tag/v0.5.20"
OLD_LINK = "blob/v0.5.20/docs/releases/v0.5.20.md"
UA = {"User-Agent": "refute-record-check"}


def get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:  # noqa: S310 - fixed https URLs
        return json.loads(r.read().decode("utf-8"))


def download(url: str, dst: Path) -> None:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=300) as r, open(dst, "wb") as fh:  # noqa: S310
        for block in iter(lambda: r.read(1 << 20), b""):
            fh.write(block)


def digest(path: Path, name: str) -> str:
    h = hashlib.new(name)
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def notes_body(commit: str) -> str:
    notes = subprocess.run(
        ["git", "cat-file", "blob", f"{commit}:docs/releases/v0.5.20.md"],
        capture_output=True,
        check=True,
    ).stdout.decode("utf-8")
    return notes.split("\n---\n\n", 1)[1]


def main() -> None:
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    read_utc = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    z = get_json(ZENODO)
    meta = z.get("metadata", {})
    description = meta.get("description", "")
    files = []
    for f in z.get("files", []):
        name = f["key"]
        local = folder / Path(name).name
        reused = local.exists() and local.stat().st_size == f.get("size")
        if not reused:
            download(f["links"]["self"], local)
        remote_md5 = str(f.get("checksum", "")).removeprefix("md5:")
        files.append(
            {
                "file": name,
                "size": f.get("size"),
                "earlier_download_reused": reused,
                "zenodo_md5": remote_md5,
                "downloaded_bytes": local.stat().st_size,
                "downloaded_md5": digest(local, "md5"),
                "downloaded_sha256": digest(local, "sha256"),
                "md5_match": digest(local, "md5") == remote_md5,
                "size_match": local.stat().st_size == f.get("size"),
            }
        )
    g = get_json(GITHUB)
    body = notes_body("3a09ae7bf48369dc68fe0354de09e1b5eb0ef229")
    out = {
        "read_utc": read_utc,
        "zenodo": {
            "api": ZENODO,
            "id": z.get("id"),
            "status": z.get("status"),
            "is_published": z.get("is_published"),
            "doi": z.get("doi"),
            "conceptdoi": z.get("conceptdoi"),
            "created": z.get("created"),
            "updated": z.get("updated"),
            "revision": z.get("revision"),
            "version": meta.get("version"),
            "title": meta.get("title"),
            "publication_date": meta.get("publication_date"),
            "license": meta.get("license"),
            "description_has_release_link": NEW_LINK in description,
            "description_has_old_notes_link": OLD_LINK in description,
            "files": files,
        },
        "github": {
            "api": GITHUB,
            "html_url": g.get("html_url"),
            "name": g.get("name"),
            "tag_name": g.get("tag_name"),
            "draft": g.get("draft"),
            "prerelease": g.get("prerelease"),
            "created_at": g.get("created_at"),
            "published_at": g.get("published_at"),
            "assets": [a["name"] for a in g.get("assets", [])],
            "body_sha256": hashlib.sha256(g.get("body", "").encode("utf-8")).hexdigest(),
            "body_equals_notes_at_3a09ae7b": g.get("body") == body,
            "body_crlf_count": g.get("body", "").count("\r\n"),
            "body_lf_normalized_sha256": hashlib.sha256(
                g.get("body", "").replace("\r\n", "\n").encode("utf-8")
            ).hexdigest(),
            "body_lf_normalized_equals_notes_at_3a09ae7b": (
                g.get("body", "").replace("\r\n", "\n") == body
            ),
            "notes_body_sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
        },
    }
    text = json.dumps(out, indent=1) + "\n"
    if len(sys.argv) > 3 and sys.argv[2] == "--out":
        Path(sys.argv[3]).write_text(text, "utf-8", newline="\n")
    print(text, end="")


if __name__ == "__main__":
    main()
