"""The known results of the v0.5.14 charter draft (#218, block BW, item 2), generated so that no
SHA-256 is typed by hand.

    known_results.py <output.md>

Read only, offline; the output must not exist. For every record below it reads the committed blob
at ``HEAD`` (``git show HEAD:<path>``), writes its SHA-256 and the commit that last changed it,
and checks that the working tree holds the same bytes. A record that is not committed, or that
differs from the working tree, stops the tool with no output. Labels: exploratory,
method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ISSUE = "https://github.com/klucilla/refute/issues/218#issuecomment-"
V = "docs/validation/v0.5.13/"
S3 = V + "step3/"

# (group, label, path); the groups are the block's list, in its order.
RECORDS = (
    ("Part S", "Part S result (`part_s_passes: false`)", S3 + "s3-result-s.json"),
    ("Part S", "Part S diagnosis", S3 + "part-s-diagnosis.md"),
    ("Part S", "Manifest S (Part S's inputs)", V + "manifests/s3-manifest-s.json"),
    ("Part S", "AU3, the exploratory diagnostic (result)", S3 + "au3-diagnostic.json"),
    ("Part S", "AU3 (cases)", S3 + "au3-diagnostic-cases.json"),
    ("Part S", "AV1, the exploratory check of rule 2 (result)", S3 + "av1-check.json"),
    ("Part S", "AV1 (cases)", S3 + "av1-check-cases.json"),
    ("Correction 3 and S2", "Specification correction 3, revision 4 (adopted)",
     "docs/plans/v0.5.13-spec-correction-3-r4.md"),
    ("Correction 3 and S2", "Its adoption record",
     "docs/plans/v0.5.13-spec-correction-3-r4/adoption.md"),
    ("Correction 3 and S2", "Its blind review (round 2), README",
     "docs/plans/v0.5.13-spec-correction-3-r4-blind-review/README.md"),
    ("Correction 3 and S2", "Manifest S2", V + "manifests/s3-manifest-s2.json"),
    ("Correction 3 and S2", "S2 result (`s2_passes: true`)", S3 + "s3-result-s2.json"),
    ("Correction 3 and S2", "S2 decision", S3 + "s2-decision.md"),
    ("Panel R", "The frozen DEV-T and DEV-H order (`pools-r3.json`)", S3 + "pools-r3.json"),
    ("Panel R", "Screening manifest -3 (positions listed)",
     V + "manifests/s3-screening-manifest-3.json"),
    ("Panel R", "The first screening log (reads refused at a redirect)",
     V + "manifests/s3-screening-log.json"),
    ("Panel R", "Screening log -2 (positions walked)", V + "manifests/s3-screening-log-2.json"),
    ("Panel R", "Manifest R (the 40 stars)", V + "manifests/s3-manifest-r.json"),
    ("Panel R", "Panel result (`panel_passes: false`)", S3 + "s3-result-r.json"),
    ("Panel R", "The approved step 3 plan's record (AM2)", S3 + "approval.md"),
    ("BM diagnostic", "BM1 plan (stopped before running)", S3 + "bm/plan.md"),
    ("BM diagnostic", "BM1, Codex's review (`REFUTED`), English record",
     S3 + "bm/codex-bm1-answer-en.md"),
    ("BM diagnostic", "Plan, version 2", S3 + "bm/plan-v2.md"),
    ("BM diagnostic", "Output `bm-diagnostic-v2.json`", S3 + "bm/bm-diagnostic-v2.json"),
    ("BM diagnostic", "Report BO2", S3 + "bm/bo2-report.md"),
    ("Correction 4 and its blind review", "Specification correction 4 (not adopted)",
     "docs/plans/v0.5.13-spec-correction-4.md"),
    ("Correction 4 and its blind review", "Charter amendment 10, revision 2 (not adopted)",
     "docs/plans/v0.5.13-charter-amendment-10-rev2.md"),
    ("Correction 4 and its blind review", "Blind review, README (`NOT_APPROVABLE`, both)",
     "docs/plans/v0.5.13-spec-correction-4-blind-review/README.md"),
    ("Correction 4 and its blind review", "Blind review, the answer (the proxy, the oracle bound, "
     "the honest-noise estimate)",
     "docs/plans/v0.5.13-spec-correction-4-blind-review/result/answer.md"),
    ("Correction 4 and its blind review", "Status of 2026-11-30 (not adopted)",
     "docs/plans/v0.5.13-spec-correction-4-status-2026-11-30.md"),
    ("Stage A", "Stage A plan", S3 + "c4a/plan.md"),
    ("Stage A", "Stage A record (exit 1)", S3 + "c4a/c4a-stage-a.json"),
    ("Stage A", "Note of 2026-11-30 (the table)", S3 + "c4a/note-2026-11-30-stage-a-exit-1.md"),
    ("Stage A", "The read-only recount", S3 + "c4a/br-recount.json"),
    ("The two gates", "Fable gate review (`REFUTED`)", "docs/gates/v0.5.13-review.md"),
    ("The two gates", "Fable gate, English translation",
     "docs/gates/v0.5.13-review-translation-en.md"),
    ("The two gates", "Fable gate, record", "docs/gates/v0.5.13-review-record.md"),
    ("The two gates", "Codex second opinion (`REFUTED`)", "docs/gates/v0.5.13-review-codex.md"),
    ("The two gates", "Codex second opinion, English translation",
     "docs/gates/v0.5.13-review-codex-translation-en.md"),
    ("The two gates", "Codex second opinion, record", "docs/gates/v0.5.13-review-codex-record.md"),
    ("The phase", "v0.5.13 report (approved)", "docs/reports/v0.5.13-report.md"),
    ("The phase", "v0.5.13 charter", "docs/plans/v0.5.13-charter.md"),
)  # fmt: skip

# The decisions, as the approved v0.5.13 report cites them (copied from it, not typed anew).
DECISIONS = (
    ("Part S ran once", "7247334194"),
    ("Correction 3, revision 4, adopted", "7250204519"),
    ("The `src/` diff of F1 approved (commit 774ce6e8)", "7254908070"),
    ("S2 approved", "7260069141"),
    ("The screening rerun approved", "7262979454"),
    ("The panel's stop (block BL)", "7263318128"),
    ("The BM diagnostic's rerun approved", "7264151266"),
    ("Stage A approved", "7265818771"),
    ("The gate authorized", "7267283203"),
    ("v0.5.13 closed with declared limits", "7281328672"),
)


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=False)  # noqa: S603,S607


def main() -> int:
    if len(sys.argv) != 2:
        print(json.dumps({"ok": False, "error": "usage: known_results.py <output.md>"}))
        return 2
    out_path = ROOT / sys.argv[1]
    if out_path.exists():
        print(json.dumps({"ok": False, "error": "the output exists"}))
        return 2
    head = _git("rev-parse", "HEAD").stdout.decode().strip()
    rows, problems = [], []
    for group, label, rel in RECORDS:
        blob = _git("show", f"HEAD:{rel}")
        if blob.returncode != 0:
            problems.append(f"{rel}: not committed at HEAD")
            continue
        sha = hashlib.sha256(blob.stdout).hexdigest()
        work = ROOT / rel
        if not work.is_file() or hashlib.sha256(work.read_bytes()).hexdigest() != sha:
            problems.append(f"{rel}: the working tree differs from HEAD")
            continue
        last = _git("log", "-1", "--format=%H", "HEAD", "--", rel).stdout.decode().strip()
        rows.append((group, label, rel, sha, last))
    if problems:
        print(json.dumps({"ok": False, "problems": problems}))
        return 1
    lines = [
        "# v0.5.14 charter draft: the known results (generated)",
        "",
        "Generated by `docs/plans/v0.5.14-charter-prep/known_results.py` from the blobs "
        f"committed at `{head}`; no SHA-256 is typed by hand. Each is cited again in every "
        "pre-registration of the phase. Labels: `exploratory`, `method_status: not_validated`.",
        "",
        "| Group | Record | SHA-256 (committed blob) | Last changed in |",
        "| --- | --- | --- | --- |",
    ]
    for group, label, rel, sha, last in rows:
        link = "../../../" + rel
        lines.append(f"| {group} | [{label}]({link}) | `{sha}` | `{last}` |")
    lines += ["", "## The decisions in #218 (as the approved v0.5.13 report cites them)", ""]
    for what, cid in DECISIONS:
        lines.append(f"- {what}: [comment {cid}]({ISSUE}{cid})")
    lines.append("")
    data = "\n".join(lines).encode("utf-8")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(data)
    digest = hashlib.sha256(data).hexdigest()
    print(json.dumps({"ok": True, "head": head, "records": len(rows), "sha256": digest}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
