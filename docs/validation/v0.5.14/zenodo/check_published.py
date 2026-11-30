"""Check the published Zenodo record of v0.5.14 against the approved package (#218, block CC,
item 3). Read only, apart from its two outputs.

    check_published.py <record-id> <raw-out.json> <report-out.json>

It reads the public API (``https://zenodo.org/api/records/<record-id>``, no token), saves the raw
answer, and writes a report (both outputs must not exist): the record's state, DOI and dates; for
each published file, its md5 against the md5 of the local file it must equal (the seven files of
``deposit/`` and ``MANIFEST-sha256-r2.json`` published as ``MANIFEST-sha256.json``), with the local
SHA-256; and the published description against ``metadata.json``'s, where the only accepted
difference is the one phrase the close comment names. Prints one JSON summary; exits 1 if any check
fails.
"""

from __future__ import annotations

import difflib
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
ZEN = ROOT / "docs/validation/v0.5.14/zenodo"
OLD = "Proposed dataset license, pending the maintainer's approval:"
NEW = "Dataset license:"
LOCAL = {p.name: p for p in sorted((ZEN / "deposit").iterdir()) if p.is_file()}
LOCAL["MANIFEST-sha256.json"] = ZEN / "MANIFEST-sha256-r2.json"


def _files(rec: dict) -> list[dict]:
    files = rec.get("files")
    if isinstance(files, dict):
        files = list((files.get("entries") or {}).values())
    out = []
    for f in files or []:
        out.append({"key": f.get("key"), "size": f.get("size"), "checksum": f.get("checksum")})
    return out


def main() -> int:
    if len(sys.argv) != 4:
        print(json.dumps({"ok": False, "error": "usage: check_published.py <id> <raw> <report>"}))
        return 2
    rid, raw_out, rep_out = sys.argv[1], ROOT / sys.argv[2], ROOT / sys.argv[3]
    if raw_out.exists() or rep_out.exists():
        print(json.dumps({"ok": False, "error": "an output exists"}))
        return 2
    url = f"https://zenodo.org/api/records/{rid}"
    req = urllib.request.Request(url, headers={"Accept": "application/json",  # noqa: S310
                                               "User-Agent": "refute-record-check"})  # fmt: skip
    with urllib.request.urlopen(req, timeout=60) as resp:  # noqa: S310
        raw = resp.read()
    raw_out.parent.mkdir(parents=True, exist_ok=True)
    raw_out.write_bytes(raw)
    rec = json.loads(raw)
    md = rec.get("metadata") or {}
    rows, files_ok = [], True
    published = {f["key"]: f for f in _files(rec)}
    for key in sorted(set(published) | set(LOCAL)):
        pub, loc = published.get(key), LOCAL.get(key)
        data = loc.read_bytes() if loc else b""
        local_md5 = "md5:" + hashlib.md5(data).hexdigest() if loc else None  # noqa: S324
        row = {"file": key, "published_md5": pub["checksum"] if pub else None,
               "published_size": pub["size"] if pub else None, "local_file":
               loc.relative_to(ROOT).as_posix() if loc else None, "local_md5": local_md5,
               "local_size": len(data) if loc else None,
               "local_sha256": hashlib.sha256(data).hexdigest() if loc else None}  # fmt: skip
        row["equal"] = bool(pub and loc and pub["checksum"] == local_md5
                            and pub["size"] == len(data))  # fmt: skip
        files_ok &= row["equal"]
        rows.append(row)
    local_desc = json.loads((ZEN / "metadata.json").read_text(encoding="utf-8"))["description"]
    pub_desc = md.get("description") or ""
    expected = local_desc.replace(OLD, NEW)
    desc = {
        "phrase_in_local": local_desc.count(OLD),
        "phrase_in_published": pub_desc.count(NEW),
        "equal_after_the_accepted_change": pub_desc == expected,
        "diff": "" if pub_desc == expected else "\n".join(
            difflib.unified_diff(expected.split("</p>"), pub_desc.split("</p>"), lineterm="")),
    }  # fmt: skip
    report = {
        "schema": "refute-v0514-zenodo-published-check-1",
        "url": url,
        "doi": rec.get("doi") or md.get("doi"),
        "state": rec.get("state") or rec.get("status"),
        "submitted": rec.get("submitted"),
        "publication_date": md.get("publication_date"),
        "created": rec.get("created"),
        "modified": rec.get("modified") or rec.get("updated"),
        "title": md.get("title"),
        "files_published": len(published),
        "files": rows,
        "files_equal": files_ok,
        "description": desc,
        "raw_sha256": hashlib.sha256(raw).hexdigest(),
    }
    rep_out.write_bytes((json.dumps(report, indent=1) + "\n").encode("utf-8"))
    ok = files_ok and desc["equal_after_the_accepted_change"] and len(published) == 8
    print(json.dumps({"ok": ok, "doi": report["doi"], "state": report["state"],
                      "files_published": len(published), "files_equal": files_ok,
                      "description_ok": desc["equal_after_the_accepted_change"]}))  # fmt: skip
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
