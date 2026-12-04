"""v0.5.19 block DQ, step 6: a summary of an archive manifest and its deletion log, for the
repository, when the full files pass the 5 MB rule (CLAUDE.md, operating rules).

The full manifest and deletion log are copied to the Drive
(K:/Meu Drive/Pessoal/Projetos/refute/cache-archive-2026-12-04/), with the SHA-256 of each copy
checked, then moved out of the repository's working tree; the summary records, per top folder,
the files and bytes archived and deleted, and the SHA-256 and size of both full files.

    summarize.py <name> <keep folder>
"""

import hashlib
import json
import shutil
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DRIVE = Path("K:/Meu Drive/Pessoal/Projetos/refute/cache-archive-2026-12-04")


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    name, keep = sys.argv[1], Path(sys.argv[2])
    man_p, del_p = HERE / f"manifest-{name}.json", HERE / f"deleted-{name}.json"
    man, dele = json.loads(man_p.read_text("utf-8")), json.loads(del_p.read_text("utf-8"))
    per = defaultdict(lambda: {"archived_files": 0, "archived_bytes": 0, "deleted_files": 0,
                               "deleted_bytes": 0})  # fmt: skip
    for r in man["rows"]:
        top = "/".join(r["source"].split("/")[:2])
        per[top]["archived_files"] += 1
        per[top]["archived_bytes"] += r["bytes"]
    regenerable = []
    for e in dele["entries"]:
        top = "/".join(e["path"].split("/")[:2])
        per[top]["deleted_files"] += e.get("files", 1)
        per[top]["deleted_bytes"] += e["bytes"]
        if e["status"] != "deleted (archived)":
            regenerable.append(e)
    full = {}
    for p in (man_p, del_p):
        dst = DRIVE / p.name
        if p is del_p:
            shutil.copyfile(p, dst)
        if sha(dst) != sha(p):
            raise SystemExit(f"refused: the Drive copy of {p.name} differs")
        full[p.name] = {"bytes": p.stat().st_size, "sha256": sha(p), "drive": dst.as_posix()}
    doc = {"schema": "refute-v0519-cache-archive-summary-1", "name": name,
           "decision": man["decision"], "archive_utc": man["utc"], "clean_utc": dele["utc"],
           "folders": man["folders"], "files_archived": man["files"],
           "bytes_archived": man["bytes"], "all_match": man["all_match"],
           "entries_deleted": dele["files_deleted"], "bytes_deleted": dele["bytes_deleted"],
           "folders_removed": len(dele["folders_removed"]), "regenerable_deleted": regenerable,
           "per_folder": dict(sorted(per.items())), "full_files": full}  # fmt: skip
    out = HERE / f"summary-{name}.json"
    out.write_text(json.dumps(doc, indent=1) + "\n", "utf-8", newline="\n")
    keep.mkdir(parents=True, exist_ok=True)
    for p in (man_p, del_p):
        shutil.move(p, keep / p.name)
    print(out.name, sha(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
