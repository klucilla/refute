"""v0.5.19 block DQ (END-V0519, #218 comment 7425888757, step 2): summarize the probe's plan output.

The plan (``probe.py plan``) listed names and sizes only; its output, ``plan.json`` (35 MB, a list
of paths and sizes), is archived to the Drive with a SHA-256 manifest
(``docs/maintenance/cache-archive-2026-12-04/manifest-v0519dp.json``) and is not committed. This
summary keeps counts and sizes only: no path, no file name, no value. The bytes by suffix are
sums over the file names' last suffix (the plan has no format: the read step, which reads magic
bytes, did not run). The CPU projection uses the synthetic benchmark's rates recorded in
``README.md`` (52 s of CPU per GiB for binary and zlib bytes, 84 for text, 156 for a NumPy layer);
it is a projection, not a measurement.

Labels: ``exploratory``, ``method_status: not_validated``. Plan only; read step not run (charter
§7 caps); END-V0519.

    plan_summary.py <plan.json> <output.json>
"""

import hashlib
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

GIB = 2**30
SIZE_BINS = [
    (0, "0"),
    (1, "1 B to 1 KiB"),
    (2**10, "1 KiB to 1 MiB"),
    (2**20, "1 MiB to 64 MiB"),
    (2**26, "64 MiB to 1 GiB"),
    (2**30, "1 GiB or more"),
]
NUMPY_LIKE = (".npy", ".npz", ".pkl", ".pickle")
COMPRESSED = (".zip", ".gz", ".tgz", ".bz2", ".xz", ".bundle", ".pack")


def size_bin(s: int) -> str:
    label = SIZE_BINS[0][1]
    for lo, lab in SIZE_BINS:
        if s >= lo:
            label = lab
    return label


def main() -> int:
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    raw = src.read_bytes()
    p = json.loads(raw)
    suffix, bins = Counter(), {lab: [0, 0] for _, lab in SIZE_BINS}
    units = Counter()
    for u in p["units"]:
        units["drive" if u["drive"] else "cache"] += 1
        for path, size in u["files"]:
            suffix[Path(path).suffix.lower()[:12] or "(none)"] += size
            b = bins[size_bin(size)]
            b[0], b[1] = b[0] + 1, b[1] + size
    total = p["listed"]["bytes"]
    numpy_like = sum(suffix[s] for s in NUMPY_LIKE)
    cnt = subprocess.run(["git", "count-objects", "-v"], capture_output=True, text=True, check=True)
    kv = dict(line.split(": ") for line in cnt.stdout.strip().splitlines())
    git_b = (int(kv["size-pack"]) + int(kv["size"])) * 1024
    low = (total - numpy_like) / GIB * 52 + numpy_like / GIB * 156 + git_b / GIB * 52
    high = (total - numpy_like) / GIB * 84 + numpy_like / GIB * 156 + 3 * git_b / GIB * 84
    res = {
        "schema": "refute-v0519-probe-plan-summary-1",
        "labels": ["exploratory", "method_status: not_validated"],
        "note": "plan only; read step not run (charter §7 caps); END-V0519",
        "plan_output": {
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "schema": p["schema"],
            "created_utc": p["created_utc"],
            "archived": "docs/maintenance/cache-archive-2026-12-04/manifest-v0519dp.json",
        },
        "roots": [lab for lab, _ in p["roots"]],
        "listed": p["listed"],
        "listed_by_root": {
            k: {"files": v[0], "bytes": v[1]} for k, v in p["listed_by_root"].items()
        },
        "guarded_never_opened": {
            k: {"files": v[0], "bytes": v[1]} for k, v in p["guarded"].items()
        },
        "unlisted": p["unlisted"],
        "outside_root": p["outside"],
        "git_stores_found": len(p["git_dirs"]),
        "file_units": dict(units),
        "files_by_size": {k: {"files": v[0], "bytes": v[1]} for k, v in bins.items()},
        "bytes_by_name_suffix_top20": dict(suffix.most_common(20)),
        "numpy_or_pickle_bytes_by_name": numpy_like,
        "compressed_bytes_by_name": sum(suffix[s] for s in COMPRESSED),
        "this_repository_git_bytes": git_b,
        "projected_cpu_s": {
            "low": round(low),
            "high_git_x3": round(high),
            "cap_80_percent": 0.8 * 3 * 3600,
        },
        "charter_section_7_caps": {"downloads_bytes": 6 * 10**9, "peak_disk_bytes": 8 * 10**9},
        "read_step_needs": {
            "drive_bytes_to_read": p["listed_by_root"]["drive"][1],
            "per_worker_bitmap_bytes": 2**29,
            "workers_outside_business_hours": 20,
        },
    }
    out.write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", "utf-8", newline="\n")
    print(out, hashlib.sha256(out.read_bytes()).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
