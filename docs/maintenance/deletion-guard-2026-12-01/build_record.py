"""The inventory of the deletion tools for #59, finding 1 (block CJ, step 3, #218).

    .venv/Scripts/python.exe -I -B \
        docs/maintenance/deletion-guard-2026-12-01/build_record.py <base> [<out>]

Revision 2 (after Codex's review of 881c6ea9): it adds the tools that review found missing or
misclassified (``MISSED``) and writes ``inventory-r2.json``; ``inventory.json`` (revision 1) stays
as it was written.

For each deletion tool of the repository that deletes inside ``.cache`` under a guard, at the
commit ``<base>`` (the commit before the fix): its SHA-256 and git blob id, and every tracked file
at ``<base>`` that cites either, in full or by a 12-hex prefix, from any committed version of the
tool. A tool with a citation is a hashed record: it is never edited (CLAUDE.md, Process diet 2,
item 5) and is listed with the reason. The others were changed to call ``scripts/cache_guard.py``
(``EDITED``), or are listed with a note.
Files that delete only their own temporary files, markers or ledgers are listed by name, out of
scope. Writes ``<out>`` (default ``inventory-r2.json``) beside this script; it must not exist.
Read-only otherwise; offline.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent

CANDIDATES = [
    "docs/validation/v0.5.14/tools/bz2_delete.py",
    "docs/validation/v0.5.14/tools/ca_gate.py",
    "docs/validation/v0.5.14/tools/cc_cleanup.py",
    "docs/validation/v0.5.14/tools/cc_codex.py",
    "docs/validation/v0.5.13/tools/by2_delete.py",
    "docs/validation/v0.5.13/tools/bv3_delete.py",
    "docs/validation/v0.5.13/tools/bu1_gate_fable.py",
    "docs/validation/v0.5.13/tools/delete_bt3.py",
    "docs/validation/v0.5.13/tools/delete_br5.py",
    "docs/validation/v0.5.13/tools/delete_bq1.py",
    "docs/validation/v0.5.13/tools/bp1.py",
    "docs/validation/v0.5.13/tools/bg0_cleanup.py",
    "docs/validation/v0.5.13/tools/delete_ax1.py",
    "docs/validation/v0.5.13/tools/delete_aw1.py",
    "docs/validation/v0.5.13/tools/delete_au6.py",
    "docs/validation/v0.5.13/tools/delete_ag3.py",
    "docs/validation/v0.5.13/tools/vm_cleanup.py",
    "docs/validation/v0.5.13/tools/cleanup_i5.py",
    "docs/validation/v0.5.13/tools/delete_leftovers.py",
    "docs/validation/v0.5.12/tools/cache_cleanup.py",
    "docs/maintenance/cleanup-2026-11-24-v0511-charter/cleanup.py",
    "docs/maintenance/cleanup-2026-11-25-r1124f/cleanup.py",
    "docs/maintenance/cleanup-2026-11-25-v0511-close/cleanup.py",
    "docs/maintenance/cleanup-2026-11-25-v0511-gate-prompt/cleanup.py",
    "docs/maintenance/cleanup-2026-11-25-v0511-stop5/cleanup.py",
    "docs/maintenance/cleanup-2026-11-26-v0512-close/cleanup.py",
    "docs/maintenance/cleanup-2026-11-26-v0512-rest/cleanup.py",
    "docs/maintenance/cache-archive-2026-11-24/a/archive_and_clean.py",
    "docs/maintenance/cache-archive-2026-11-24/b/cleanup2.py",
    "docs/maintenance/cache-archive-2026-11-24/c/cleanup_v059.py",
    "docs/maintenance/cache-archive-2026-11-24/d/cleanup_d.py",
    "docs/validation/v0.5.10/cleanup/cleanup_r1124d.py",
    "docs/validation/v0.5.10/cleanup/cleanup_scratch.py",
    "docs/validation/v0.5.10/cleanup/cleanup_v0510.py",
    "docs/validation/v0.5.5/archive/archive_cache_2026_11_21.py",
    "docs/validation/v0.5.2/archive/archive_v04_cache.py",
    "docs/validation/v0.5.2/stage2/dispose_t10k.py",
    "docs/validation/v0.5.1/archive/archive_v051_cache.py",
]

# found missing or misclassified by Codex's review of 881c6ea9 (revision 2)
MISSED = [
    "scripts/verify_locked_tags.py",
    "src/refute/packs/tess/adapter.py",
    "docs/validation/v0.5.6/part_a_run.py",
    "calibration/v0.5.6/part_b_run.py",
    "docs/validation/v0.5.7/seeded_run.py",
    "docs/validation/v0.5.8/stability_run.py",
    "docs/validation/v0.5.9/prototype_run.py",
    "docs/validation/v0.5.9/pilot_run.py",
]

EDITED = {
    "docs/validation/v0.5.14/tools/bz2_delete.py",
    "docs/validation/v0.5.14/tools/ca_gate.py",
    "docs/validation/v0.5.14/tools/cc_cleanup.py",
    "docs/validation/v0.5.14/tools/cc_codex.py",
    "docs/maintenance/cleanup-2026-11-24-v0511-charter/cleanup.py",
    "docs/maintenance/cleanup-2026-11-26-v0512-rest/cleanup.py",
    "docs/maintenance/cache-archive-2026-11-24/c/cleanup_v059.py",
    "docs/maintenance/cache-archive-2026-11-24/d/cleanup_d.py",
    "docs/validation/v0.5.10/cleanup/cleanup_r1124d.py",
    "docs/validation/v0.5.10/cleanup/cleanup_scratch.py",
    "docs/validation/v0.5.10/cleanup/cleanup_v0510.py",
    "docs/validation/v0.5.5/archive/archive_cache_2026_11_21.py",
    "docs/validation/v0.5.2/archive/archive_v04_cache.py",
    "docs/validation/v0.5.2/stage2/dispose_t10k.py",
    "docs/validation/v0.5.1/archive/archive_v051_cache.py",
}

NOTES = {
    "docs/validation/v0.5.9/pilot_run.py": "deletes through prototype_run.py's guard; no guard "
    "of its own",
}

OWN_TEMP = {
    "docs/validation/v0.5.13/tools/ay1_apply.py": "its own index.tmp",
    "docs/validation/v0.5.13/tools/s3_synth2.py": "its own index.tmp",
    "docs/validation/v0.5.13/tools/demo.py": "its own probe file",
    "docs/validation/v0.5.13/tools/g7_prepare.py": "its own earlier scratch copy",
    "docs/validation/v0.5.13/tools/make_patch.py": "its own earlier scratch copy",
    "docs/validation/v0.5.12/step0/demo.py": "its own probe file",
    "docs/validation/v0.5.12/step0/tmpdir_fixture.py": "its own temporary folders",
    "docs/validation/v0.5.5/ledger_v055.py": "its own ledger lock and temporary file",
    "docs/validation/v0.5.4/ledger_i.py": "its own ledger lock",
    "docs/validation/v0.5.3/stageB/ledger_b.py": "its own ledger lock",
    "docs/validation/v0.5.3/stageB/b1_data.py": "its own partial download",
    "docs/validation/v0.5.3/stageA/above20.py": "its own temporary and open-marker files",
    "docs/validation/v0.5.2/stage2/driver.py": "its own stop file",
    "docs/validation/v0.5.2/stage2/probe_a0v4_cost.py": "its own output folder",
    "calibration/v0.5/deviation/prepare_tess_eb.py": "its own temporary file",
    "calibration/v0.3/main/claims/2302.12465/counts/count_likes_edges.py": "its own work folder",
    "docs/validation/v0.2.1/population/population.py": "its own temporary files",
    "docs/validation/v0.2.1/population/population_v2.py": "its own temporary files",
    "docs/validation/v0.2.1/population/x2_study.py": "its own temporary file",
    "scripts/vm/count_population.py": "its own work folder and log, on the VM",
    "scripts/vm/measure_paper.py": "its own work folder and log, on the VM",
}


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=False)  # noqa: S603,S607


def citing(pattern: str, base: str) -> set[str]:
    out = git("grep", "-l", "-i", "-F", "-e", pattern, base, "--").stdout.decode("utf-8", "replace")
    return {line.split(":", 1)[1] for line in out.splitlines() if ":" in line}


def main() -> int:
    out = HERE / (sys.argv[2] if len(sys.argv) == 3 else "inventory-r2.json")
    if len(sys.argv) not in (2, 3) or out.exists() or out.parent != HERE:
        print(json.dumps({"ok": False, "error": "usage: build_record.py <base> [<out>]; exists?"}))
        return 2
    base = git("rev-parse", "--verify", sys.argv[1] + "^{commit}").stdout.decode().strip()
    if not base:
        print(json.dumps({"ok": False, "error": "unknown base"}))
        return 2
    rows = []
    for rel in [*CANDIDATES, *MISSED]:
        blob = git("show", f"{base}:{rel}")
        if blob.returncode != 0:
            print(json.dumps({"ok": False, "error": f"{rel} not at {base}"}))
            return 1
        sha = hashlib.sha256(blob.stdout).hexdigest()
        oid = git("rev-parse", f"{base}:{rel}").stdout.decode().strip()
        patterns = set()
        for c in git("log", "--format=%H", base, "--", rel).stdout.decode().split():
            b = git("show", f"{c}:{rel}")
            if b.returncode == 0:
                patterns.add(hashlib.sha256(b.stdout).hexdigest()[:12])
            o = git("rev-parse", f"{c}:{rel}").stdout.decode().strip()
            if o:
                patterns.add(o[:12])
        cited = sorted(set().union(*(citing(p, base) for p in patterns)) - {rel})
        if cited and rel in EDITED:
            print(json.dumps({"ok": False, "error": f"{rel} is cited and was edited"}))
            return 1
        if cited:
            status = "hashed record: not edited"
        elif rel in EDITED:
            status = "edited: uses cache_guard"
        else:
            status = "not edited: " + NOTES.get(rel, "no reason recorded")
        rows.append(
            {
                "path": rel,
                "found_by": "Codex's review of 881c6ea9" if rel in MISSED else "revision 1",
                "sha256_at_base": sha,
                "blob_at_base": oid,
                "cited_by": cited,
                "status": status,
            }
        )
    doc = {
        "base": base,
        "rule": "a tool whose bytes a tracked record cites (SHA-256 or blob id, full or a 12-hex "
        "prefix, of any committed version) is a hashed record and is never edited",
        "tools": len(rows),
        "hashed_not_edited": sum(1 for r in rows if r["status"].startswith("hashed")),
        "edited": sum(1 for r in rows if r["status"].startswith("edited")),
        "not_edited_other": sum(1 for r in rows if r["status"].startswith("not edited")),
        "rows": rows,
        "out_of_scope_own_temporary_files": OWN_TEMP,
    }
    out.write_text(json.dumps(doc, indent=1) + "\n", "utf-8", newline="\n")
    keys = ("base", "tools", "hashed_not_edited", "edited", "not_edited_other")
    print(json.dumps({k: doc[k] for k in keys}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
