"""Step 3 (#224), Part R's screening (the approved plan, sections 3 and 8 items 2 and 3; AO1 to
AO5, #218), revised after Codex's rounds 1 and 2 on the screening manifest, and rebuilt on paper
under amendment 6, revision 3 (adopted in AT1; rebuilt under AT4).

    s3_screen.py manifest                  # the screening manifest, from step3/pools-r3.json
    s3_screen.py screen <manifest> <part>  # the MAST reads and the activity classification
                                           # (only after the maintainer's approval)

**The manifest** freezes, from the committed ``step3/pools-r3.json`` (its SHA-256 recorded): the
DEV-H list (its whole frozen eligible order, at most 40) and the DEV-T list (the first 120 entries
of its frozen eligible order, amendment 6 rev3); for each star its chosen product and every
eligible product with its provenance, its masks, whether a mask covers every phase, and its
stage-1 manifest and verdict hashes; the quality bitmask value, the activity and selection rules,
the frozen part IDs, and the code SHA-256 of this tool, the gate, ``s3_pools.py``, the adapter and
``uv.lock``.
- **DEV-T masks (amendment 6 rev3, the rule of non-blocking item 7):** every recorded TOI of the
  TIC, from the union of the three committed TOI snapshots (``s3_pools.TOI``). Each distinct
  complete row (period, epoch, duration) of each TOI is masked within one recorded duration either
  side of each predicted centre. A TOI with no complete row in any snapshot makes the star
  ``skipped``: it keeps and consumes its position and is never read.
- **DEV-H masks:** unchanged (AO5, from the star's anchored stage-1 ``verdict.json``).
- **The 9 Kepler certified FPs without a TIC** (AP3, AQ2): their positions are converted from the
  recorded MAST responses in ``step3/kic-positions.json`` (each response's SHA-256 checked), and
  no listed star may lie within 60 arcsec of one (fail closed). Each position is also reported
  against the Kepler-field region of ``pools-r3.json``, which stays the eligibility rule.
- **The differences** between the manifest's lists and ``pools-r3.json`` (its ``screened`` lists,
  masks and flags) are listed, each with its reason.
- **The binding to the corrected F1** (block BF2, #218; revision 4, line 555, AT1: the real panel
  runs only with the corrected F1, after its adoption and its own manifests): manifest S2, the
  maintainer's approval record of it, S2's passed result (``s2_passes`` true), S2's order-proof
  receipt, revision 4 and the src/ commit S2 was bound to, each record by the SHA-256 of its
  committed blob at HEAD, equal to the working tree. The freeze refuses unless every check
  passes, and src/ at HEAD and in the working tree equals that commit's.
- **The projection** (BF2; amendment 9's ceilings and reading, BG3): the CPU and the downloads
  from this freeze to the panel, fitting ``consumed + 1.1 x remaining projection <= ceiling``
  (50,400 CPU-s with the 9,000 CPU-s of reserves inside the projection; 9 GB), from recorded costs
  only (the ledger at the freeze, S2's metered run, the cost probe, each routine unit's journal
  CPU and declared inbound estimate, the enforced bound per product); a projection, not a
  measurement. The freeze refuses if the high end, or the meter's reservations on top of it,
  do not fit.
- **BF3 round 1** (Codex): the imported ``refute`` and adapter must come from ``src/`` and the
  bytecode only from the run's folder; a redirect is followed only to ``https://mast.stsci.edu``;
  a transfer above the product bound is refused; the order-proof receipt must be committed, its
  evidence commit checked locally and its metered ``order-proof-v2`` run found in the journal.
- **BJ2 and BJ4:** the transfer rule follows the principle of ``refute.core.reproduce`` and
  ``refute.packs.ml.fetch``: integrity from the frozen SHA-256 and the byte bound, not from the
  address. A redirect is followed only over https, only to the hosts BJ1's diagnostic showed
  (``ALLOWED_HOSTS``), at most 5 times; every hop is recorded in the star's record. A new
  measurement (``v0513-s3-screen-2``: new units, manifest, log, cache folder and approval kinds
  ``screen2``/``chain2``) reuses nothing of BI2's attempt, which the manifest cites.
- **BH0/BH1:** the freeze and every screening part refuse unless amendment 9's adoption record
  (``docs/plans/v0.5.13-amendment-9/adoption.md``) checks (``amendment9_problems``).

**The screening** runs only if all of these hold, checked before any access:
- the binding to the corrected F1 still checks (every bound record's committed blob equal to the
  manifest's SHA-256 and to the working tree; S2 passed; src/ equal to the bound commit);
- ``s3_gate.check("screen", <manifest>)``: the committed approval record, written by
  ``s3_approval.py`` from the maintainer's unedited #218 comment holding
  ``APPROVE-S3-SCREEN <this manifest's SHA-256>`` alone on a line, and this manifest's passed
  order-proof receipt (the launcher also requires it);
- the tool, the gate, the adapter and ``uv.lock`` have the manifest's SHA-256;
- the part is one of the manifest's frozen part IDs; parts run in their frozen order; a part is
  marked started by an exclusive, fsynced file, and a part that started cannot run again without
  an approval.

It walks DEV-H in its frozen order, then DEV-T for a class shortfall only:
- a star whose masks cover every phase is classified ``unusable`` with no access (every cadence
  would be masked); it counts as screened;
- otherwise, before the access, a durable ``<star>.started`` marker is written and the decision
  with its reason (listed and eligible in the pushed manifest, the product's SHA-256, the checked
  code hashes) is appended to the log with a timestamp, flushed; a star that started without a
  complete record refuses the run (a repeated read needs an approval);
- the read: the exact file from MAST (``mast:TESS/product/<file>``); its bytes are read once,
  refused unless their SHA-256 equals the manifest's (fail closed), and parsed from those same
  bytes by ``refute.packs.tess.adapter.read_spoc_lightcurve`` (the quality bitmask, finite time,
  flux and error, the sector's median normalization); cadences with a non-positive error dropped;
- the masks: every cadence within ``half_width_days`` of a predicted transit centre is removed;
- **the activity statistic** ``A``: nonoverlapping two-hour bins anchored at the first remaining
  cadence; a bin counts with at least 45 cadences; at least 24 such bins are needed, otherwise the
  star is ``unusable``; ``m_b`` the bin's inverse-variance weighted mean and ``W_b`` its weight
  sum; ``A = sqrt(mean((m_b - mean(m_b))^2)) / sqrt(mean(1 / W_b))``;
- the class: ``quiet`` if ``A < 1.5``, ``active`` if ``A >= 3``, otherwise ``intermediate``;
- the selection (amendment 6 rev3): the panel is the first 20 quiet and the first 20 active
  distinct TICs in walk order, DEV-H then DEV-T, counted over both pools together. DEV-H is walked
  first, over its whole frozen list up to 40. DEV-T is walked, for the short class(es) only, over
  the first 120 entries of the manifest's DEV-T order, and stops at the first position at which
  both classes have 20. An entry that is skipped, fails its pre-read check, fails to download, or
  is intermediate or unusable consumes its position and is not replaced. The selection is a
  function of the classification log by position alone. A class shortfall leaves the real-curve
  check unmet (AN3).
Each star's record is written atomically with the SHA-256 of its content; a resumed part trusts a
record only if that hash checks and it matches the manifest's SHA-256, the pool, the TIC and the
product's SHA-256. A part stops starting stars after 25 minutes. Downloads are
sequential. The inbound bytes are written to ``transfer.json``. The selection log is pushed with
its order proof before manifest R and before any F1 call on a real curve. Labels: exploratory,
method_status: not_validated.
"""

from __future__ import annotations

import csv
import hashlib
import http.client
import importlib.util
import io
import json
import math
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

if os.environ.get("REFUTE_RUN_OUT"):
    # bytecode only under the run's own folder, never a stale __pycache__ (BF3 round 1, item 2,
    # as S2's tool does)
    sys.pycache_prefix = str(Path(os.environ["REFUTE_RUN_OUT"]) / "pycache")

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[4]
POOLS = "docs/validation/v0.5.13/step3/pools-r3.json"
POOLS_SHA256 = "b4aaa92f020d63cf45bce5c88be3113d88e3d118c2415c3e6fcbc3b6b3dccb1f"
KIC = "docs/validation/v0.5.13/step3/kic-positions.json"
CENSUS_ROWS = "docs/validation/v0.5.13/step3/census-rows.json"
PRODUCT = re.compile(r"^tess(\d{13})-s(\d{4})-(\d{16})-(\d{4})-s_lc\.fits$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
AMENDMENT = "docs/plans/v0.5.13-charter-amendment-6-rev3.md"
APPROVAL = "docs/validation/v0.5.13/step3/prereg-approval-screen2.json"
SCHEMA = "refute-v0513-s3-screening-manifest-6"
# BJ4 (#218): a new measurement, so that nothing of BI2's attempt is reused: a new measurement
# ID and cache folder, new units, a new manifest and log path, and new approval kinds (BI2's
# approval records of the earlier manifest stay as they are)
MEASUREMENT_ID = "v0513-s3-screen-2"
SCREEN_KIND = "screen2"
CHAIN_KIND = "chain2"
EARLIER_ATTEMPT = {
    "id": "BI2 (#218)",
    "manifest": "docs/validation/v0.5.13/manifests/s3-screening-manifest-2.json",
    "selection_log": "docs/validation/v0.5.13/manifests/s3-screening-log.json",
    "what": "every one of the 123 readable products was refused at MAST's redirect by the "
    "earlier transfer rule (0 bytes read), 5 positions have a mask covering every phase; no "
    "class was computed; shortfall 20 quiet and 20 active; the chain stopped",
}
S2_MANIFEST = "docs/validation/v0.5.13/manifests/s3-manifest-s2.json"
S2_APPROVAL = "docs/validation/v0.5.13/step3/prereg-approval-synth2.json"
S2_RESULT = "docs/validation/v0.5.13/step3/s3-result-s2.json"
S2_RECEIPT = "docs/validation/v0.5.13/order-proofs/{sha}.v2.json"
S2_RUN_UNIT = "s3-synth2-run"
S2_CASES = 36000
COST_PROBE = "docs/validation/v0.5.13/step3/cost-probe.json"
JOURNAL = "docs/validation/v0.5.13/log.jsonl"
LEDGER = "docs/validation/v0.5.13/caps-ledger.json"
# amendment 9 (BG1, #218): the ceilings and the one reading of a projection's margin,
# consumed + 1.1 x remaining projection <= ceiling, the CPU reserves inside the projection; the
# freeze runs only after its adoption, through launch_v9.py
CPU_CAP_S = 50400.0
DOWNLOAD_CAP_BYTES = 9_000_000_000
MARGIN_FACTOR = 1.1
RESERVES_CPU_S = 9000.0  # the reason map (1 CPU-h) and the seal and final review (1.5 CPU-h)
PANEL_CASES = 8040  # 8,000 planned F1 calls and 40 stress cases (the plan, section 3)
# a declared bound per SPOC 2-minute light curve (the plan: about 2 to 3 MB), enforced by fetch
PRODUCT_BYTES_BOUND = 4_000_000
UNITS_DIR = "docs/validation/v0.5.13/units"
# The routine units from this freeze to the panel, at most (BF3 round 1, item 4): a count per
# unit and phase. Their inbound bytes are each unit's declared estimate, read from its spec; their
# CPU is the highest of the unit's last 20 completed runs in the journal.
PHASES = {
    "the screening manifest's review (Codex, the order proof, the stop)": {
        "codex": 2, "gh2": 6, "gh5": 4, "push": 2, "order-proof-v2": 2,
        "stage": 6, "commit-check": 6, "git-read": 10, "ruff": 6, "pytest": 4, "bd3-blob-sha": 4,
    },
    "the screening (the approval, the parts, the selection log)": {
        "s3-approval": 2, "gh2": 8, "gh5": 4, "push": 3, "order-proof-v2": 2,
        "stage": 6, "commit-check": 6, "git-read": 10, "bd3-blob-sha": 4,
    },
    "manifest R (its tools and tests, Codex, the freeze's order proof)": {
        "codex": 3, "gh2": 8, "gh5": 4, "push": 4, "order-proof-v2": 2,
        "stage": 10, "commit-check": 10, "git-read": 15, "ruff": 10, "pytest": 8,
        "bd3-blob-sha": 4,
    },
    "the panel (the run, the decision, the stop)": {
        "gh2": 8, "gh5": 4, "push": 2, "stage": 4, "commit-check": 4, "git-read": 6,
        "bd3-blob-sha": 4,
    },
}  # fmt: skip
PANEL_REREADS = 40  # the 40 selected curves read again, if not taken from the screening's bytes
CAPS = {"DEV-H": 40, "DEV-T": 120}
GOAL = 20
MATCH_ARCSEC = 60.0
BIN_DAYS = 2.0 / 24.0
MIN_PER_BIN = 45
MIN_BINS = 24
QUIET_BELOW = 1.5
ACTIVE_FROM = 3.0
PART_SECONDS = 25 * 60
PARTS = [f"part-{i}" for i in range(1, 13)]
MAST = "https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/"
CODE = [
    "docs/validation/v0.5.13/tools/s3_screen.py",
    "docs/validation/v0.5.13/tools/s3_gate.py",
    "src/refute/packs/tess/adapter.py",
    "uv.lock",
    "docs/validation/v0.5.13/tools/s3_pools.py",
]
NO_ACCESS = ("skipped", "unusable")
# the code of the rest of the chain the maintainer's single approval covers (BH3, BH4): bound in
# the screening manifest by its committed blobs; s3_panel refuses to freeze or run unless each
# file is still committed as it is with that SHA-256
CHAIN_CODE = [
    "docs/validation/v0.5.13/tools/s3_panel.py",
    "docs/validation/v0.5.13/units/s3-panel-freeze.json",
    "docs/validation/v0.5.13/units/s3-panel-run.json",
    "docs/validation/v0.5.13/units/s3-panel-decide.json",
    "docs/validation/v0.5.13/units/s3-screen-r6.json",
    "docs/validation/v0.5.13/units/s3-approval.json",
    "docs/validation/v0.5.13/units/order-proof-v2.json",
    "docs/validation/v0.5.13/tools/s3_approval.py",
    "docs/validation/v0.5.13/tools/order_proof_v2.py",
    "docs/validation/v0.5.13/tools/launch_v9.py",
    # the launcher implementations launch_v9 loads, the panel's launch guard and CI checker
    # (Codex BF3 round 2, item 2)
    *(f"docs/validation/v0.5.13/tools/launch_v{i}.py" for i in range(1, 9)),
    "docs/validation/v0.5.13/tools/diskbound.py",
    "docs/validation/v0.5.13/tools/m227_launch_check.py",
    "docs/validation/v0.5.12/tools/jobrun.py",
    "docs/validation/v0.5.13/tools/m227_sc3_probe_v2.py",
    "scripts/ci_evidence.py",
    "scripts/ci_plan.py",
    "scripts/ci_shard.py",
    "src/refute/packs/tess/detrend.py",
    "src/refute/packs/tess/params.py",
    "src/refute/packs/tess/types.py",
    "src/refute/packs/tess/screen_d5.py",
]


def chain_code_problems(recorded: dict, read_blob=None, clean=None) -> list[str]:
    """Each chain file committed as it is, with the SHA-256 the screening manifest records."""
    read_blob = read_blob or blob_sha
    clean = clean or git_clean
    if sorted(recorded) != sorted(CHAIN_CODE):
        return ["the screening manifest does not bind the chain's code"]
    return [f"{rel} differs from the screening manifest's chain" for rel in CHAIN_CODE
            if read_blob(rel) != recorded[rel] or not clean(rel)]  # fmt: skip


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_file(rel: str) -> str:
    return sha_bytes((ROOT / rel).read_bytes())


def now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


# --- the binding to the corrected F1 and S2 (block BF2) -------------------------------------------


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=False)


def blob_sha(rel: str) -> str | None:
    """The SHA-256 of ``rel``'s committed blob at HEAD, or None if it is not committed."""
    out = _git("show", f"HEAD:{rel}")
    return sha_bytes(out.stdout) if out.returncode == 0 else None


def bound_record(rel: str) -> dict:
    return {"file": rel, "sha256": blob_sha(rel)}


def record_problems(rec: dict, read_blob=blob_sha) -> list[str]:
    """A bound record must be committed, with the recorded SHA-256, and equal in the tree."""
    rel, sha = rec.get("file"), rec.get("sha256")
    if not rel or not sha or not HEX64.match(str(sha)):
        return [f"{rel}: no recorded SHA-256"]
    if read_blob(rel) != sha:
        return [f"{rel}: the committed blob differs from the recorded SHA-256"]
    path = ROOT / rel
    if not path.is_file() or sha_file(rel) != sha:
        return [f"{rel}: the working tree differs from the recorded SHA-256"]
    return []


def binding_problems(b: dict, read_blob=blob_sha, git=None) -> list[str]:
    """Every check of the binding to the corrected F1 (BF2), from the recorded binding ``b``."""
    git = git or _git
    keys = ("s2_manifest", "s2_approval", "s2_result", "s2_receipt", "revision_4")
    if any(not isinstance(b.get(k), dict) for k in keys):
        return ["the binding is incomplete"]
    bad = []
    for k in keys:
        bad += record_problems(b[k], read_blob)
    if bad:
        return bad
    s2_sha = b["s2_manifest"]["sha256"]
    s2 = json.loads((ROOT / b["s2_manifest"]["file"]).read_text(encoding="utf-8"))
    sb = s2.get("binding") or {}
    commit = str(b.get("src_commit") or "")
    if not re.fullmatch(r"[0-9a-f]{40}", commit) or sb.get("src_commit") != commit:
        bad.append("the src/ commit is not manifest S2's")
    if (sb.get("revision_4") or {}).get("sha256") != b["revision_4"]["sha256"]:
        bad.append("revision 4's SHA-256 is not manifest S2's")
    if (sb.get("revision_4") or {}).get("file") != b["revision_4"]["file"]:
        bad.append("revision 4's path is not manifest S2's")
    if s2.get("binding_problems") != []:
        bad.append("manifest S2 recorded binding problems")
    appr = json.loads((ROOT / b["s2_approval"]["file"]).read_text(encoding="utf-8"))
    if not (
        appr.get("kind") == "synth2"
        and appr.get("manifest") == b["s2_manifest"]["file"]
        and appr.get("manifest_sha256") == s2_sha
        and appr.get("unedited") is True
        and appr.get("line_alone_on_a_line") is True
        and appr.get("line") == f"APPROVE-S3-SYNTH2 {s2_sha}"
    ):
        bad.append("the approval record does not approve manifest S2")
    res = json.loads((ROOT / b["s2_result"]["file"]).read_text(encoding="utf-8"))
    if res.get("manifest") != b["s2_manifest"]["file"] or res.get("manifest_sha256") != s2_sha:
        bad.append("S2's result is not of manifest S2")
    if res.get("s2_passes") is not True:
        bad.append("S2 did not pass (s2_passes is not true)")
    cells = res.get("cells") or []
    if len(cells) != 10 or not all(c.get("null_ok") and c.get("red_ok") for c in cells):
        bad.append("S2's result does not hold ten passing cells")
    rec = json.loads((ROOT / b["s2_receipt"]["file"]).read_text(encoding="utf-8"))
    if b["s2_receipt"]["file"] != S2_RECEIPT.format(sha=s2_sha) or not (
        rec.get("passed") is True
        and rec.get("manifest_sha256") == s2_sha
        and rec.get("manifest") == b["s2_manifest"]["file"]
    ):
        bad.append("S2's order-proof receipt does not pass for manifest S2")
    if commit and not bad:
        if git("cat-file", "-e", f"{commit}^{{commit}}").returncode != 0:
            bad.append("the src/ commit is not in the repository")
        elif git("diff", "--quiet", commit, "HEAD", "--", "src/").returncode != 0:
            bad.append("src/ at HEAD differs from the bound commit")
        elif git("diff", "--quiet", "HEAD", "--", "src/").returncode != 0:
            bad.append("src/ in the working tree differs from HEAD")
        elif git("diff", "--cached", "--quiet", "HEAD", "--", "src/").returncode != 0:
            bad.append("src/ in the index differs from HEAD")
    return bad


RECEIPT_CHECKS = (
    "one_parent",
    "trailer",
    "only_manifests",
    "pushed_to_origin_main",
    "ci_push_run_found_before_now",
    "ci_run_completed",
    "plan_job_succeeded",
    "record_only_other_jobs_all_skipped",
)


def receipt_problems(
    man_rel: str, man_sha: str, entries: list[dict], runs_dir: Path, read_blob=blob_sha, git=None
) -> list[str]:
    """The manifest's order-proof receipt is bound to committed and journaled bytes (BF3 round 1,
    item 5), beyond s3_gate's check of the receipt in the working tree:
    - the receipt is committed, and its blob equals the working tree;
    - it passed, names this manifest and SHA-256, and every check of order_proof_v2 is true;
    - its evidence commit, read locally: one parent, the ``CI: order-proof`` trailer, this
      manifest alone, the manifest's blob there with this SHA-256, an ancestor of HEAD;
    - a metered run of ``order-proof-v2`` on this manifest wrote it: its journal 'before' entry
      names the manifest, its HEAD descends from the evidence commit, the receipt's ``utc`` lies
      between its 'before' and 'after' entries, its 'after' entry has exit 0, and its stdout (the
      SHA-256 the journal records) reports passed with the receipt's CI run ID and the same
      checks (BG4 round 3, item 3)."""
    git = git or _git
    rel = S2_RECEIPT.format(sha=man_sha)
    bad = record_problems({"file": rel, "sha256": read_blob(rel)}, read_blob)
    if bad:
        return [f"the order-proof receipt: {bad[0]}"]
    r = json.loads((ROOT / rel).read_text(encoding="utf-8"))
    checks = r.get("checks") or {}
    if not (
        r.get("schema") == "refute-v0513-order-proof-2"
        and r.get("passed") is True
        and r.get("manifest") == man_rel
        and r.get("manifest_sha256") == man_sha
        and all(checks.get(k) is True for k in RECEIPT_CHECKS)
        and r.get("evidence_files") == [man_rel]
        and isinstance(r.get("ci_run_id"), int)
    ):
        return ["the order-proof receipt does not pass for this manifest"]
    commit = str(r.get("evidence_commit") or "")
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        return ["the receipt names no evidence commit"]
    parents = git("show", "-s", "--format=%P", commit)
    message = git("show", "-s", "--format=%B", commit)
    files = git("show", "--format=", "--name-only", commit)
    blob = git("show", f"{commit}:{man_rel}")
    if parents.returncode or len(parents.stdout.split()) != 1:
        bad.append("the evidence commit does not have exactly one parent")
    if message.returncode or not any(
        line.strip() == "CI: order-proof" for line in message.stdout.decode().splitlines()
    ):
        bad.append("the evidence commit has no 'CI: order-proof' trailer")
    if files.returncode or [f for f in files.stdout.decode().splitlines() if f] != [man_rel]:
        bad.append("the evidence commit does not hold this manifest alone")
    if blob.returncode or sha_bytes(blob.stdout) != man_sha:
        bad.append("the manifest's blob at the evidence commit differs")
    if git("merge-base", "--is-ancestor", commit, "HEAD").returncode != 0:
        bad.append("the evidence commit is not an ancestor of HEAD")
    befores = {
        e["attempt_id"]: e
        for e in entries
        if e.get("event") == "before"
        and e.get("unit") == "order-proof-v2"
        and (e.get("argv") or [])[-1:] == [man_rel]
    }
    witnessed = False
    for e in entries:
        if not (
            e.get("event") == "after"
            and e.get("unit") == "order-proof-v2"
            and e.get("exit_code") == 0
            and e.get("attempt_id") in befores
        ):
            continue
        # the witness launch is bound to this receipt's revision and time (Codex BG4 round 3,
        # item 3): the evidence commit is an ancestor of (or is) the launch's HEAD, and the
        # receipt was written between the launch's before and after entries
        b = befores[e["attempt_id"]]
        head = str(b.get("head") or "")
        if not re.fullmatch(r"[0-9a-f]{40}", head) or (
            git("merge-base", "--is-ancestor", commit, head).returncode != 0
        ):
            continue
        if not (str(b.get("utc") or "~") <= str(r.get("utc") or "") <= str(e.get("utc") or "")):
            continue
        out = runs_dir / f"order-proof-v2__{e['attempt_id'][:12]}" / "stdout.txt"
        if not out.is_file() or sha_bytes(out.read_bytes()) != e.get("stdout_sha256"):
            continue
        try:
            said = json.loads(out.read_text(encoding="utf-8").strip().splitlines()[-1])
        except (ValueError, IndexError):
            continue
        # the witness launch read exactly this manifest and this evidence commit (BF3 round 2,
        # item 6): at its HEAD, the manifest's blob has this SHA-256 and the last commit that
        # touched it is the receipt's evidence commit (what order_proof_v2.py reads, by git)
        at_head = git("show", f"{head}:{man_rel}")
        last = git("log", "-1", "--format=%H", head, "--", man_rel)
        if at_head.returncode != 0 or sha_bytes(at_head.stdout) != man_sha:
            continue
        if last.returncode != 0 or last.stdout.decode().strip() != commit:
            continue
        if (
            said.get("passed") is True
            and said.get("run") == r["ci_run_id"]
            and said.get("checks") == checks
        ):
            witnessed = True
    if not witnessed:
        bad.append("no metered order-proof-v2 run on this manifest reported this receipt")
    return bad


def chain_approval_problems(man_rel: str, man_sha: str, gate_check=None) -> list[str]:
    """The maintainer's explicit approval of the chain after the screening (Codex BF3 round 2,
    item 4): the gate's ``chain`` record (``APPROVE-S3-CHAIN <this manifest's SHA-256>``, alone on
    a line of an unedited #218 comment by the maintainer, after the passed receipt), from the
    same comment as the ``screen`` record."""
    if gate_check is None:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import s3_gate  # noqa: PLC0415

        gate_check = s3_gate.check
    why = gate_check(CHAIN_KIND, man_rel, man_sha)
    if why:
        return [f"the chain's approval: {why}"]
    recs = {}
    for role, kind in (("screen", SCREEN_KIND), ("chain", CHAIN_KIND)):
        rel = f"docs/validation/v0.5.13/step3/prereg-approval-{kind}.json"
        recs[role] = json.loads(head_text(rel))
    if recs["screen"].get("comment_id") != recs["chain"].get("comment_id"):
        return ["the chain's approval is not in the screening manifest's approval comment"]
    # the comment names the chain's deterministic checks and the stop rule (BF3 round 3, item 4)
    body = recs["chain"].get("body")
    if not isinstance(body, str) or sha_bytes(body.encode("utf-8")) != recs["chain"].get(
        "body_sha256"
    ):
        return ["the chain's approval record does not hold the comment's body"]
    missing = [t for t in CHAIN_TERMS if t not in body]
    if missing:
        return [f"the chain's approval comment does not name {missing}"]
    return []


# what the maintainer's single approval comment must name (BH4): both approval lines' tokens,
# each deterministic check between the steps, and the stop rule
CHAIN_TERMS = (
    "APPROVE-S3-SCREEN",
    "APPROVE-S3-CHAIN",
    "s3_gate.check",
    "preflight",
    "pre_read_check",
    "selection_problems",
    "metered_output_problems",
    "receipt_problems",
    "chain_code_problems",
    "manifest_r_problems",
    "ci_evidence",
    "run_witness_problems",
    "records_problems",
    "panel_passes",
    "Process diet 2, item 2",
)


def metered_output_problems(entries: list[dict], unit: str, rel: str, sha: str) -> list[str]:
    """A handoff is the output of a successful metered launch (Codex BF3 round 2, item 4): an
    'after' entry of ``unit`` with exit 0 whose ``outputs_sha256`` gives ``rel`` this SHA-256,
    launched by launch_v9.py."""
    befores = {e.get("attempt_id"): e for e in entries if e.get("event") == "before"}
    for e in entries:
        if (
            e.get("event") == "after"
            and e.get("unit") == unit
            and e.get("exit_code") == 0
            and (e.get("outputs_sha256") or {}).get(rel) == sha
            and (befores.get(e.get("attempt_id")) or {}).get("launcher") == "launch_v9.py"
        ):
            return []
    return [f"{rel} is not the output of a successful metered {unit} launch"]


AMENDMENT_9 = "docs/plans/v0.5.13-charter-amendment-9-cpu-download.md"
ADOPTION_9 = "docs/plans/v0.5.13-amendment-9/adoption.md"


def git_clean(rel: str) -> bool:
    """Tracked, with no change in the working tree or the index against HEAD, by git's own
    comparison (which applies the checkout's line-ending conversion: a record checked out with
    CRLF over an LF blob is unchanged; Codex BG4 round 2, item 1)."""
    return (
        (ROOT / rel).is_file()
        and _git("ls-files", "--error-unmatch", "--", rel).returncode == 0
        and _git("diff", "--quiet", "HEAD", "--", rel).returncode == 0
        and _git("diff", "--cached", "--quiet", "HEAD", "--", rel).returncode == 0
    )


def head_text(rel: str) -> str:
    """A committed text file's content at HEAD (its blob, not the working tree)."""
    out = _git("show", f"HEAD:{rel}")
    if out.returncode != 0:
        raise SystemExit(f"{rel} is not committed")
    return out.stdout.decode("utf-8")


def amendment9_problems(read_blob=blob_sha, clean=None, read_head=None) -> list[str]:
    """Amendment 9 is adopted (BH0; BG4 round 1, item 4): its adoption record and its stored
    check are committed as they are (git's comparison) and read from their blobs at HEAD; the
    record's machine lines name the amendment's path, its SHA-256 (equal to the amendment's blob
    at HEAD, the amendment committed as it is) and a stored check with ``ok: true``."""
    clean = clean or git_clean
    read_head = read_head or head_text
    if not clean(ADOPTION_9):
        return ["amendment 9's adoption record is not committed as it is"]
    text = read_head(ADOPTION_9)
    fields = dict(re.findall(r"^(amendment|amendment_sha256|approval_comment|check): (\S+)$",
                             text, flags=re.MULTILINE))  # fmt: skip
    if fields.get("amendment") != AMENDMENT_9:
        return ["amendment 9's adoption record does not name the amendment"]
    sha = fields.get("amendment_sha256", "")
    if read_blob(AMENDMENT_9) != sha:
        return ["amendment 9's SHA-256 is not its blob at HEAD"]
    if not clean(AMENDMENT_9):
        return ["amendment 9 in the working tree differs from its adopted blob"]
    check = fields.get("check", "")
    if not check or not clean(check):
        return ["amendment 9's stored adoption check is not committed as it is"]
    try:
        ok = json.loads(read_head(check)).get("ok") is True
    except ValueError:
        ok = False
    if not ok:
        return ["amendment 9's stored adoption check is not ok"]
    if not str(fields.get("approval_comment", "")).startswith(
        "https://github.com/klucilla/refute/issues/218#issuecomment-"
    ):
        return ["amendment 9's adoption record names no #218 comment"]
    return []


def refute_origin_problems() -> list[str]:
    """The adapter actually imported is the checked source under src/ (BF3 round 1, item 2)."""
    import refute  # noqa: PLC0415
    import refute.packs.tess.adapter as adapter  # noqa: PLC0415

    src = (ROOT / "src" / "refute").resolve()
    bad = []
    if Path(str(refute.__file__)).resolve() != src / "__init__.py":
        bad.append(f"refute is imported from {refute.__file__}, not from src/refute")
    if [Path(p).resolve() for p in refute.__path__] != [src]:
        bad.append("refute's package path is not src/refute alone")
    if Path(str(adapter.__file__)).resolve() != src / "packs" / "tess" / "adapter.py":
        bad.append(f"the adapter is imported from {adapter.__file__}")
    return bad


def f1_binding() -> dict:
    s2_sha = blob_sha(S2_MANIFEST)
    s2 = json.loads((ROOT / S2_MANIFEST).read_text(encoding="utf-8"))
    sb = s2.get("binding") or {}
    rev4 = (sb.get("revision_4") or {}).get("file") or ""
    return {
        "rule": "revision 4, line 555 (AT1): the real panel runs only with the corrected F1, "
        "after this adoption and its own manifests; BF2 (#218): the screening manifest is bound "
        "to the corrected F1 (the src/ commit, revision 4), the approved manifest S2 and S2's "
        "passed result. Every record by its committed blob at HEAD, equal to the working tree; "
        "checked at the freeze and again before every screening part",
        "src_commit": sb.get("src_commit"),
        "s2_manifest": bound_record(S2_MANIFEST),
        "s2_approval": bound_record(S2_APPROVAL),
        "s2_result": bound_record(S2_RESULT),
        "s2_receipt": bound_record(S2_RECEIPT.format(sha=s2_sha)),
        "revision_4": bound_record(rev4),
    }


def s2_run_cpu_s(entries: list[dict]) -> float:
    """The metered CPU-s of S2's single run (its journal 'after' entry, exit 0)."""
    after = [
        e
        for e in entries
        if e.get("event") == "after" and e.get("unit") == S2_RUN_UNIT and e.get("exit_code") == 0
    ]
    if len(after) != 1 or not isinstance(after[0].get("unit_cpu_s"), (int, float)):
        raise SystemExit("not exactly one completed run of S2 in the journal")
    return float(after[0]["unit_cpu_s"])


def unit_cpu_high(entries: list[dict], unit: str, last: int = 20) -> float:
    """The highest metered CPU-s of the unit's last ``last`` completed runs in the journal."""
    runs = [
        float(e["cpu_s"])
        for e in entries
        if e.get("event") == "after"
        and e.get("unit") == unit
        and isinstance(e.get("cpu_s"), (int, float))
    ]
    if not runs:
        raise SystemExit(f"no completed run of {unit} in the journal to project its CPU")
    return max(runs[-last:])


def unit_inbound(specs: dict[str, dict], unit: str) -> int:
    net = specs[unit].get("network")
    return int(net.get("inbound_estimate_bytes", 0)) if isinstance(net, dict) else 0


def projection(
    ledger: dict,
    entries: list[dict],
    probe: dict,
    n_products: int,
    specs: dict[str, dict],
) -> dict:
    """The CPU and the downloads from the freeze to the panel: a projection from recorded costs,
    not a measurement (BF2; made conservative in BF3 round 1, item 4)."""
    s2_cpu_s = s2_run_cpu_s(entries)
    items = probe["items"]
    f1_s2 = s2_cpu_s / S2_CASES  # the corrected F1 per synthetic case, all overhead included
    f1_scale = f1_s2 / (items["S-F1"]["mean_ms"] / 1000.0)  # against the cost probe's S-F1
    real_f1 = items["R-F1"]["mean_ms"] / 1000.0 * f1_scale
    detrend = items["R-detrend"]["mean_ms"] / 1000.0
    names = sorted({u for p in PHASES.values() for u in p})
    per_unit = {u: unit_cpu_high(entries, u) for u in names}
    routine = {
        phase: sum(n * per_unit[u] for u, n in counts.items()) for phase, counts in PHASES.items()
    }
    panel_high = PANEL_CASES * detrend * 3.0 + PANEL_CASES * max(real_f1, f1_s2) * 3.0
    rows = {
        "screening (reads, masks, activity)": (100.0, 300.0),
        "sizing (draws and reference terms)": (100.0, 300.0),
        "detrending": (PANEL_CASES * detrend, PANEL_CASES * detrend * 3.0),
        "panel F1": (PANEL_CASES * real_f1, PANEL_CASES * max(real_f1, f1_s2) * 3.0),
        "manifest R freeze and selection log": (300.0, 900.0),
        **{f"routine units: {p}": (v / 2.0, v) for p, v in routine.items()},
    }
    low = sum(v[0] for v in rows.values())
    high = sum(v[1] for v in rows.values())
    charged = ledger["charged"]
    cpu_left = CPU_CAP_S - float(charged["cpu_s"])
    dl = {
        # at most one byte past the bound per transfer (BJ3 round 2, item 2)
        "MAST: the screened products": n_products * (PRODUCT_BYTES_BOUND + 1),
        "MAST: the panel's curves read again": PANEL_REREADS * (PRODUCT_BYTES_BOUND + 1),
        # the panel run's GitHub read at launch (BF3 round 2, item 1)
        "the panel run's launch": unit_inbound(specs, "s3-panel-run")
        if "s3-panel-run" in specs
        else 0,
        **{
            f"routine units: {p}": sum(n * unit_inbound(specs, u) for u, n in counts.items())
            for p, counts in PHASES.items()
        },
    }
    dl_high = sum(dl.values())
    # amendment 9's one reading: consumed + 1.1 x remaining projection <= ceiling, the CPU
    # reserves inside the remaining projection
    cpu_need = float(charged["cpu_s"]) + MARGIN_FACTOR * (high + RESERVES_CPU_S)
    dl_need = int(charged["download_bytes"]) + MARGIN_FACTOR * dl_high
    largest_dl_reserve = max(unit_inbound(specs, u) for u in specs)
    # the meter reserves a unit's declared estimate before it runs: at the last launch the
    # ceiling must still hold that reserve on top of the high end
    dl_headroom = DOWNLOAD_CAP_BYTES - int(charged["download_bytes"]) - dl_high
    cpu_headroom = cpu_left - (high - panel_high)  # the room when the panel run is launched
    # the meter reserves the run unit's declared CPU, if larger than the projection (BF3 round 2)
    declared = float(((specs.get("s3-panel-run") or {}).get("reserve") or {}).get("cpu_s", 0.0))
    panel_reserve = max(panel_high, declared)
    return {
        "note": "a projection from recorded costs, not a measurement; the high end multiplies "
        "the detrending and the real-curve F1 by 3, takes each routine unit at the highest CPU "
        "of its last 20 runs and at its declared inbound estimate, counts the panel's curves "
        "read again, and checks the meter's reservations; it fits by amendment 9's reading, "
        "consumed + 1.1 x remaining projection (CPU reserves included) <= ceiling",
        "ceilings": {
            "cpu_s": CPU_CAP_S,
            "download_bytes": DOWNLOAD_CAP_BYTES,
            "margin_factor": MARGIN_FACTOR,
            "amendment": "9",
        },  # fmt: skip
        "inputs": {
            "ledger_charged_at_freeze": {
                "cpu_s": charged["cpu_s"],
                "download_bytes": charged["download_bytes"],
            },
            "s2_run_cpu_s": s2_cpu_s,
            "s2_cases": S2_CASES,
            "f1_per_synthetic_case_s": round(f1_s2, 6),
            "f1_scale_vs_cost_probe": round(f1_scale, 4),
            "cost_probe": {k: items[k]["mean_ms"] for k in ("S-F1", "R-F1", "R-detrend")},
            "panel_cases": PANEL_CASES,
            "products_at_most": n_products,
            "product_bytes_bound": PRODUCT_BYTES_BOUND,
            "panel_rereads": PANEL_REREADS,
            "routine_units": PHASES,
            "routine_cpu_s_per_unit_high": per_unit,
            "routine_inbound_bytes_per_unit": {u: unit_inbound(specs, u) for u in names},
            "reserves_cpu_s": RESERVES_CPU_S,
        },
        "cpu_s": {k: [round(v[0], 1), round(v[1], 1)] for k, v in rows.items()},
        "cpu_s_total": [round(low, 1), round(high, 1)],
        "cpu_s_needed_with_margin": round(cpu_need, 1),
        "cpu_fits": cpu_need <= CPU_CAP_S,
        "panel_run_reserve_high": round(panel_reserve, 1),
        "cpu_room_at_panel_launch_high": round(cpu_headroom, 1),
        "cpu_reservation_fits": panel_reserve <= cpu_headroom,
        "download_bytes": dl,
        "download_bytes_high": dl_high,
        "download_bytes_needed_with_margin": int(round(dl_need)),
        "download_fits": dl_need <= DOWNLOAD_CAP_BYTES,
        "largest_download_reserve": largest_dl_reserve,
        "download_reservation_fits": largest_dl_reserve <= dl_headroom,
    }


# --- the activity statistic and the masks --------------------------------------------------------


def apply_masks(t: np.ndarray, masks: list[dict]) -> np.ndarray:
    """True where a cadence is kept (outside every mask window)."""
    keep = np.ones(t.size, dtype=bool)
    for m in masks:
        p, e, hw = m["period_days"], m["epoch_btjd"], m["half_width_days"]
        k = np.floor((t - e) / p + 0.5)
        keep &= np.abs(t - (e + k * p)) > hw
    return keep


def activity(t: np.ndarray, f: np.ndarray, s: np.ndarray) -> dict:
    if t.size == 0:
        return {"A": None, "bins": 0, "class": "unusable"}
    idx = np.floor((t - t[0]) / BIN_DAYS).astype(np.int64)
    w = 1.0 / s**2
    n = np.bincount(idx)
    wb = np.bincount(idx, weights=w)
    fb = np.bincount(idx, weights=w * f)
    ok = n >= MIN_PER_BIN
    if int(ok.sum()) < MIN_BINS:
        return {"A": None, "bins": int(ok.sum()), "class": "unusable"}
    m = fb[ok] / wb[ok]
    a = math.sqrt(float(np.mean((m - m.mean()) ** 2))) / math.sqrt(float(np.mean(1.0 / wb[ok])))
    cls = "quiet" if a < QUIET_BELOW else ("active" if a >= ACTIVE_FROM else "intermediate")
    return {"A": a, "bins": int(ok.sum()), "class": cls}


def walk(order_h: list[int], order_t: list[int], classify) -> dict:
    """The selection walk of amendment 6 rev3; ``classify(pool, tic)`` returns the class (it does
    the read, or none for a skipped or fully masked entry).

    DEV-H is walked first, over its list up to its cap. DEV-T is walked only for a short class,
    over the first 120 entries of its list, and stops at the first position at which both classes
    have 20. Every entry walked consumes its position, whatever its class; nothing is replaced.
    A TIC already selected is not selected twice (the panel counts distinct TICs)."""
    chosen = {"quiet": [], "active": []}
    screened = []
    seen: set[int] = set()

    def full() -> bool:
        return all(len(v) >= GOAL for v in chosen.values())

    def take(pool: str, position: int, tic: int, cls: str) -> None:
        entry = {"pool": pool, "position": position, "tic": tic, "class": cls}
        if cls in chosen and len(chosen[cls]) < GOAL and tic not in seen:
            chosen[cls].append(tic)
            seen.add(tic)
            entry["selected"] = cls
        screened.append(entry)

    for position, tic in enumerate(order_h[: CAPS["DEV-H"]], 1):
        if full():
            break
        take("DEV-H", position, tic, classify("DEV-H", tic))
    if not full():
        for position, tic in enumerate(order_t[: CAPS["DEV-T"]], 1):
            if full():
                break
            take("DEV-T", position, tic, classify("DEV-T", tic))
    return {
        "screened": screened,
        "selected": chosen,
        "shortfall": {k: GOAL - len(v) for k, v in chosen.items() if len(v) < GOAL},
    }


def write_record(path: Path, rec: dict) -> str:
    """Write the record atomically; return its record SHA-256."""
    body = json.dumps(rec, sort_keys=True)
    doc = {"record": rec, "record_sha256": sha_bytes(body.encode("utf-8"))}
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(doc) + "\n", encoding="utf-8", newline="\n")
    os.replace(tmp, path)
    return doc["record_sha256"]


def record_sha(path: Path) -> str | None:
    """A checked record's SHA-256 (None if it does not check)."""
    if read_record(path) is None:
        return None
    return json.loads(path.read_text(encoding="utf-8")).get("record_sha256")


SCREEN_UNIT = "docs/validation/v0.5.13/units/s3-screen-r6.json"
SCREEN_UNIT_NAME = "s3-screen-r6"


def prior_part_records(entries: list[dict], runs: Path) -> dict[str, str]:
    """The star records earlier screening parts wrote, by their hashes, from each successful
    metered part's journaled stdout (BF3 round 3, item 5)."""
    out: dict[str, str] = {}
    for e in entries:
        if not (e.get("event") == "after" and e.get("unit") == SCREEN_UNIT_NAME
                and e.get("exit_code") == 0):  # fmt: skip
            continue
        path = runs / f"{SCREEN_UNIT_NAME}__{str(e.get('attempt_id', ''))[:12]}" / "stdout.txt"
        if not path.is_file() or sha_bytes(path.read_bytes()) != e.get("stdout_sha256"):
            continue
        try:
            said = json.loads(path.read_text(encoding="utf-8").strip().splitlines()[-1])
        except (ValueError, IndexError):
            continue
        if isinstance(said.get("records"), dict):
            out.update(said["records"])
    return out


def screen_launch_problems(entries: list[dict], out: Path, runs: Path, part: str) -> list[str]:
    """The part runs as the live launch of the screening unit by launch_v9.py (BF3 round 3, 4):
    the journal's last entry is this unit's open 'before' entry, with the unit's argv and the
    part, no approval and no retry, in its own run folder; and the process is the meter's child
    (the launcher's lock held, in a job object, stdout the run's stdout.txt)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import m227_sc3_probe_v2 as guard  # noqa: PLC0415

    own = entries[-1] if entries else {}
    unit = json.loads((ROOT / SCREEN_UNIT).read_text(encoding="utf-8"))
    bad = []
    if own.get("event") != "before" or own.get("unit") != SCREEN_UNIT_NAME:
        return [f"this part is not the journal's last, open launch of {SCREEN_UNIT_NAME}"]
    if own.get("launcher") != "launch_v9.py":
        bad.append("the part was not launched by launch_v9.py")
    if own.get("argv") != [*unit["argv"], part]:
        bad.append("the part's launch carried other arguments")
    if own.get("approval_or_trigger") is not None or own.get("retry") is not None:
        bad.append("the part's launch carried an approval or a retry")
    folder = out.resolve().parent
    if (
        out.name != "out"
        or folder.parent != runs.resolve()
        or folder.name != (f"{SCREEN_UNIT_NAME}__{str(own.get('attempt_id', ''))[:12]}")
    ):
        bad.append("this is not the run folder of the part's launch")
    import msvcrt  # noqa: PLC0415 - Windows only

    stdout_path = guard._final_path(msvcrt.get_osfhandle(sys.stdout.fileno()))  # noqa: SLF001
    lock = ROOT / ".cache" / "v0513" / "launcher.lock"
    bad += guard.launcher_problems(out, lock, stdout_path, guard.in_job())
    return bad


def read_record(path: Path) -> dict | None:
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    body = json.dumps(doc.get("record"), sort_keys=True)
    return doc["record"] if sha_bytes(body.encode("utf-8")) == doc.get("record_sha256") else None


# --- the manifest --------------------------------------------------------------------------------


def pools_module():
    """``s3_pools.py`` (the TOI snapshots, the parsers and the mask rule), imported by path."""
    spec = importlib.util.spec_from_file_location(
        "s3_pools", Path(__file__).resolve().parent / "s3_pools.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def toi_union(pl, tics: set[int]) -> dict[int, list[dict]]:
    """Every row of every committed TOI snapshot (``s3_pools.TOI``) for the given TICs, each with
    its snapshot path and line."""
    out: dict[int, list[dict]] = {}
    for rel in pl.TOI:
        with (ROOT / rel).open(encoding="utf-8", newline="") as fh:
            lines = [ln for ln in fh if not ln.startswith("#")]
        for n, row in enumerate(csv.DictReader(lines), 2):
            m = pl.TIC_FIELD.match(row.get("TIC ID") or "")
            if m and int(m.group(1)) in tics:
                out.setdefault(int(m.group(1)), []).append({"source": rel, "line": n, **row})
    return out


def dev_t_masks(pl, rows: list[dict]) -> tuple[list[dict] | None, str, list[dict]]:
    """Every recorded TOI of the TIC (amendment 6 rev3, the rule of non-blocking item 7).

    Rows are grouped by TOI designation. Each distinct complete row (period, epoch, duration) is
    one mask, within one recorded duration either side of each predicted centre. A TOI with no
    complete row in any snapshot makes the star skipped. Returns (masks, skip reason, the
    incomplete rows of TOIs that also have a complete row)."""
    if not rows:
        return None, "no TOI row in any committed TOI snapshot", []
    by_toi: dict[str, list[dict]] = {}
    for r in rows:
        by_toi.setdefault(str(r.get("TOI") or "").strip(), []).append(r)
    masks, notes = [], []
    for toi in sorted(by_toi):
        complete, incomplete = {}, []
        for r in by_toi[toi]:
            period = pl.positive(r.get("Period (days)"))
            epoch = pl.finite(r.get("Epoch (BJD)"))
            dur_h = pl.positive(r.get("Duration (hours)"))
            where = {"source": r["source"], "line": r["line"]}
            if period is None or epoch is None or dur_h is None:
                incomplete.append({"toi": toi, **where})
                continue
            complete.setdefault((period, epoch, dur_h), []).append(where)
        if not complete:
            return None, f"TOI {toi}: no complete ephemeris in any committed snapshot", []
        notes += incomplete
        for (period, epoch, dur_h), sources in sorted(complete.items()):
            masks.append(
                {
                    "toi": toi,
                    "period_days": period,
                    "epoch_btjd": epoch - pl.BJD_OFFSET,
                    "duration_days": dur_h / 24.0,
                    "half_width_days": dur_h / 24.0,
                    "sources": sources,
                }
            )
    return masks, "", notes


def kic_position(result: dict, pl) -> tuple[float, float]:
    """(RA, Dec) in degrees from one recorded MAST KIC response (AQ2): its SHA-256 is checked, its
    third line must name the same KIC, and the sexagesimal fields (space-separated, RA in hours)
    are converted. Fails closed."""
    text = result["response"]
    if sha_bytes(text.encode("utf-8")) != result["sha256"]:
        raise SystemExit(f"KIC {result['kic']}: the response differs from its SHA-256")
    lines = [ln for ln in text.split("\n") if ln.strip()]
    if len(lines) != 3:
        raise SystemExit(f"KIC {result['kic']}: not one data row")
    kic, ra_txt, dec_txt = (x.strip() for x in lines[2].split(","))
    if int(kic) != int(result["kic"]):
        raise SystemExit(f"KIC {result['kic']}: the response names KIC {kic}")
    ra = pl.angle(":".join(ra_txt.split()), hours=True)
    dec = pl.angle(":".join(dec_txt.split()), hours=False)
    if ra is None or dec is None or not (0.0 <= ra < 360.0 and -90.0 <= dec <= 90.0):
        raise SystemExit(f"KIC {result['kic']}: unreadable position")
    return ra, dec


def mask_key(masks: list[dict] | None) -> list | None:
    """Exact comparison key: the TOI (or source) and the exact values (Codex r4-1, item 5)."""
    if masks is None:
        return None
    return sorted(
        (
            str(m.get("toi", m.get("source", ""))),
            m["period_days"],
            m["epoch_btjd"],
            m.get("duration_days"),
            m["half_width_days"],
        )
        for m in masks
    )


def check_kic_pairs(kic_doc: dict) -> None:
    """The 9 KOI/KIC pairs of kic-positions.json must be the census's certified FPs without a TIC
    (``census-rows.json``, AP3), pair for pair (Codex r4-1, item 3). Fails closed."""
    rows = json.loads((ROOT / CENSUS_ROWS).read_text(encoding="utf-8"))["rows"]
    census = {
        (r["id"], int(r["kepid"]))
        for r in rows
        if r.get("arm") == "certified_fp" and r.get("kepid") is not None
    }
    got = {(r["koi"], int(r["kic"])) for r in kic_doc["results"]}
    if len(got) != 9 or got != census:
        raise SystemExit("the KOI/KIC pairs differ from census-rows.json's certified FPs")


def product_tic_sector(file: str) -> tuple[int, int] | None:
    """(TIC, sector) from a SPOC 2-minute light-curve file name, or None."""
    m = PRODUCT.match(file or "")
    return (int(m.group(3)), int(m.group(2))) if m else None


def pre_read_check(row: dict, s_max: int, protected: set[int] | None) -> str | None:
    """The plan's check before each read (section 3, "Before each selection or read"), from the
    pushed manifest and the AO1 census: None to read, else the reason to refuse (Codex r4-1,
    item 2). Missing evidence, a possibly reserved product, or no usable census fails closed."""
    if protected is None:
        return "the AO1 census files are not both usable (fail closed)"
    tic = row["tic"]
    if tic in protected:
        return "the TIC is a protected identifier (AO1 census)"
    prod = row.get("product") or {}
    ts = product_tic_sector(prod.get("file", ""))
    if ts is None:
        return "the product's file name is not a SPOC 2-minute light curve"
    if ts[0] != tic:
        return f"the product names TIC {ts[0]}, not the listed TIC (alias mismatch)"
    if ts[1] != prod.get("sector") or ts[1] > s_max:
        return f"the product's sector {ts[1]} is not recorded as released (s_max {s_max})"
    if not HEX64.match(str(prod.get("sha256") or "")):
        return "the product has no SHA-256"
    if prod not in (row.get("eligible_products") or []):
        return "the product is not among the star's eligible products"
    if not any(
        e.get("revealed") is True and e.get("sha256") == prod["sha256"]
        for e in prod.get("evidence") or []
    ):
        return "no frozen evidence that the product was read and released (fail closed)"
    return None


def manifest() -> int:
    from refute.packs.tess.adapter import _quality_bitmask_value  # noqa: PLC0415

    binding = f1_binding()
    bad = binding_problems(binding) + refute_origin_problems() + amendment9_problems()
    chain = {rel: blob_sha(rel) for rel in CHAIN_CODE}
    bad += chain_code_problems(chain)
    if bad:
        raise SystemExit(f"the binding to the corrected F1 does not check: {bad}")
    pl = pools_module()
    pools_bytes = (ROOT / POOLS).read_bytes()
    if sha_bytes(pools_bytes) != POOLS_SHA256:
        raise SystemExit("pools-r3.json differs from the SHA-256 named in amendment 6 rev3")
    pools = json.loads(pools_bytes.decode("utf-8"))
    by_tic = {r["tic"]: r for r in pools["stars"]}

    def ordered(pool: str) -> list[int]:
        el = [r for r in pools["stars"] if r["pool"] == pool and r["status"] == "eligible"]
        el.sort(key=lambda r: (r["order_sha256"], r["tic"]))
        return [r["tic"] for r in el]

    orders = {}
    for pool in ("DEV-H", "DEV-T"):
        order = ordered(pool)
        if order != pools["order"][pool]:
            raise SystemExit(f"{pool}: the recomputed order differs from pools-r3.json's")
        if pools["screened"][pool] != order[: len(pools["screened"][pool])]:
            raise SystemExit(f"{pool}: pools-r3.json's screened list is not its order's prefix")
        orders[pool] = order[: CAPS[pool]]
    if set(orders["DEV-H"]) & set(orders["DEV-T"]):
        raise SystemExit("a TIC is in both lists")

    kic_doc = json.loads((ROOT / KIC).read_text(encoding="utf-8"))
    check_kic_pairs(kic_doc)
    kic_pos = [
        {"koi": r["koi"], "kic": r["kic"], "position_deg": list(kic_position(r, pl))}
        for r in kic_doc["results"]
    ]
    if len(kic_pos) != 9:
        raise SystemExit("not the 9 Kepler certified FPs of AP3")
    region = pools["census_links"]["kepler_region"]
    for k in kic_pos:
        k["inside_kepler_region"] = pl.in_box(k["position_deg"], region)

    toi = toi_union(pl, set(orders["DEV-T"]))
    lists, differences = {}, []
    for pool in ("DEV-H", "DEV-T"):
        rows = []
        for position, tic in enumerate(orders[pool], 1):
            r = by_tic[tic]
            status, reasons, notes = "listed", [], []
            mask = r["mask"]
            if pool == "DEV-T":
                mask, skip, notes = dev_t_masks(pl, toi.get(tic, []))
                if mask is None:
                    status, reasons = "skipped", [skip]
            pos = r["position_deg"]
            if not pos or None in pos:
                raise SystemExit(f"{tic}: no position to test the 9 Kepler positions")
            near = [
                k["kic"]
                for k in kic_pos
                if pl.separation_arcsec(pos[0], pos[1], *k["position_deg"]) <= MATCH_ARCSEC
            ]
            if near:
                raise SystemExit(f"{tic}: within 60 arcsec of KIC {near} (fail closed)")
            covers = pl.covers_every_phase(mask)
            row = {
                "position": position,
                "tic": tic,
                "status": status,
                "reasons": reasons,
                "order_sha256": r["order_sha256"],
                "product": r["product"],
                "eligible_products": r["eligible_products"],
                "mask": mask,
                "mask_covers_every_phase": covers,
                "position_deg": pos,
                "stage1": r["stage1"],
            }
            if notes:
                row["incomplete_toi_rows_also_complete"] = notes
            rows.append(row)
            diff = []
            if position > len(pools["screened"][pool]):
                diff.append(
                    f"beyond pools-r3.json's screened list of {len(pools['screened'][pool])} "
                    f"(amendment 6 rev3: the DEV-T cap is {CAPS['DEV-T']})"
                )
            if mask_key(mask) != mask_key(r["mask"]):
                diff.append(
                    "masks: every recorded TOI of the TIC from the union of the committed TOI "
                    "snapshots (amendment 6 rev3), against pools-r3.json's single snapshot"
                )
            if covers != r["mask_covers_every_phase"]:
                diff.append("mask_covers_every_phase changed with the masks")
            if status != "listed":
                diff.append(f"skipped: {reasons[0]}")
            if diff:
                differences.append({"pool": pool, "position": position, "tic": tic, "what": diff})
        lists[pool] = rows
    bitmask = _quality_bitmask_value("default")
    if bitmask is None:
        raise SystemExit("the quality bitmask value is unknown")
    readable = sum(
        1
        for p in lists
        for r in lists[p]
        if r["status"] == "listed" and not r["mask_covers_every_phase"]
    )
    journal = (ROOT / JOURNAL).read_text(encoding="utf-8").splitlines()
    specs = {
        p.stem: json.loads(p.read_text(encoding="utf-8"))
        for p in sorted((ROOT / UNITS_DIR).glob("*.json"))
    }
    proj = projection(
        json.loads((ROOT / LEDGER).read_text(encoding="utf-8")),
        [json.loads(x) for x in journal if x.strip()],
        json.loads((ROOT / COST_PROBE).read_text(encoding="utf-8")),
        readable,
        specs,
    )
    fits = ("cpu_fits", "cpu_reservation_fits", "download_fits", "download_reservation_fits")
    if not all(proj[k] for k in fits):
        raise SystemExit(f"the projection does not fit: {json.dumps(proj)}")
    doc = {
        "schema": SCHEMA,
        "labels": ["exploratory", "method_status: not_validated"],
        "decisions": "the approved step 3 plan (AM), AO1 to AO5 (#218); amendment 6, revision 3, "
        "adopted in AT1; rebuilt on paper under AT4; bound to the corrected F1, the approved "
        "manifest S2 and S2's passed result, with the projection to the panel, in BF2; the "
        "transfer rule of BJ2 and a new measurement in BJ4 (#218)",
        "measurement_id": MEASUREMENT_ID,
        "approval_kinds": {"screen": SCREEN_KIND, "chain": CHAIN_KIND},
        "earlier_attempt": {
            **EARLIER_ATTEMPT,
            "selection_log_sha256": blob_sha(EARLIER_ATTEMPT["selection_log"]),
        },  # fmt: skip
        "transfer_rule": {
            "rule": "BJ2: integrity from the frozen SHA-256 and the byte bound, not from the "
            "address (refute.core.reproduce, refute.packs.ml.fetch); a redirect is followed only "
            f"over https, only to the closed host list, at most {MAX_REDIRECTS} times; the bound "
            "applies to the final body; the SHA-256 is checked before any use, and any "
            "difference fails closed; every hop (host and status) is recorded in the star's "
            "record",
            "allowed_hosts": list(ALLOWED_HOSTS),
            "max_redirects": MAX_REDIRECTS,
            "product_bytes_bound": PRODUCT_BYTES_BOUND,
            "diagnostic": bound_record(REDIRECT_DIAGNOSTIC),
        },
        "f1_binding": binding,
        "chain_code_sha256": chain,
        "projection": proj,
        "cost_probe_record": bound_record(COST_PROBE),
        "amendment": AMENDMENT,
        "tool": CODE[0],
        "code_sha256": {rel: sha_file(rel) for rel in CODE},
        "pools_record": {"path": POOLS, "sha256": POOLS_SHA256},
        "kic_positions_record": {"path": KIC, "sha256": sha_file(KIC)},
        "census_rows_record": {"path": CENSUS_ROWS, "sha256": sha_file(CENSUS_ROWS)},
        "s_max": int(pools["s_max"]),
        "pre_read_check": "before each read, from this manifest and the AO1 census files (read "
        "from the paths in 'census' and checked against its SHA-256 before the part's marker; "
        "any problem refuses the part): the TIC is not a protected identifier; "
        "the product's file name names this TIC and its sector; the sector is at most s_max; "
        "the product has its SHA-256, is among the star's eligible products and has frozen "
        "evidence, for that same SHA-256, that it was read and released. A failure is logged "
        "and recorded as 'refused' with no access; it consumes the position",
        "transfer_failure": "an HTTP error, a truncated read, a timeout or any transfer error is "
        "recorded as 'unusable' with the product and the reason; partial bytes are counted in "
        "transfer.json; it consumes the position and the walk goes on. A redirect is followed "
        f"only over https to {list(ALLOWED_HOSTS)}, at most {MAX_REDIRECTS} times, and a "
        f"transfer above {PRODUCT_BYTES_BOUND} bytes (declared or received) is refused, both "
        "as transfer errors (BJ2)",
        "toi_snapshots_sha256": {rel: sha_file(rel) for rel in pl.TOI},
        "kepler_certified_fps": {
            "rule": "no listed star within 60 arcsec of one (fail closed); the Kepler-field "
            "region of pools-r3.json stays the eligibility rule",
            "positions": kic_pos,
        },
        "differences_from_pools_r3": differences,
        "pools_counts": pools["counts"],
        "pools_inputs_sha256": pools["inputs_sha256"],
        "census": pools["census"],
        "unresolved_catalogue_rows": {
            k: pools["unresolved_catalogue_rows"][k]
            for k in ("count", "without_position", "match_arcsec")
        },
        "dev_t_mask_source": {
            "rule": "every recorded TOI of the TIC: the union of the committed TOI snapshots; "
            "each distinct complete row (period, epoch, duration) of each TOI is masked within "
            "one recorded duration either side of each predicted centre; a TOI with no complete "
            "row in any snapshot makes the star skipped (it keeps and consumes its position)",
            "snapshots": list(pl.TOI),
            "pools_r3_source": pools["dev_t_mask_source"],
        },
        "tie_breaker": pools["tie_breaker"],
        "stage1": pools["stage1"],
        "declared_limits": pools["declared_limits"],
        "listed_mask_covers_every_phase": {
            p: sum(1 for r in lists[p] if r["mask_covers_every_phase"]) for p in lists
        },
        "listed_skipped": {p: sum(1 for r in lists[p] if r["status"] == "skipped") for p in lists},
        "ao5": (
            "Adopted by the maintainer in AO5 (#218): the DEV-H stars from the v0.4 funnel have a "
            "periodic signal recorded in their verdict.json ('candidate': period, t0, duration); "
            "it is masked as the plan masks DEV-T transits, within one recorded duration either "
            "side of each predicted centre; a star with an incomplete ephemeris is skipped."
        ),
        "protected_identifiers_ao4": [
            "the TIC in any row of either AO1 census file (both required, fail closed)",
            "a (TIC, sector) not shown to be read by a completed run with no window left hidden",
            f"a sector above {pools['s_max']}, the last sector recorded as available",
        ],
        "order_rule": "SHA-256 of 'v0513-f1-real-20261126/<TIC>' ascending, then numeric TIC",
        "approval_gate": {
            "record": APPROVAL,
            "kinds": {"screen": SCREEN_KIND, "chain": CHAIN_KIND},
            "rule": "s3_gate.check(<the screen kind>, <manifest>, <the SHA-256 loaded>): the "
            "record committed and equal to HEAD, written by s3_approval.py from an unedited #218 "
            "comment by the maintainer holding the approval line with this manifest's SHA-256 "
            "alone on a line; this manifest's order-proof receipt passed, with its evidence "
            "commit an ancestor of HEAD",
        },
        "resumption": "parts run in their frozen order; each part and each star's access is "
        "marked by an exclusive, fsynced start file; a started part or star without its end "
        "or record refuses the run (a rerun needs an approval); a reused record must match "
        "the manifest's SHA-256, the pool and the TIC, and carry the product with its SHA-256 "
        "equal to the manifest's, except a no-access record (a skipped entry or a mask "
        "covering every phase), which must carry no product",
        "outer_limit": "the unit's timeout is 1,800 s; a part starts no star after 1,500 s",
        "parts": PARTS,
        "read": {
            "source": MAST + "<file>",
            "refuse_unless_sha256_equals": "the product's sha256",
            "parse": "from the same bytes that were hashed",
            "reader": "refute.packs.tess.adapter.read_spoc_lightcurve",
            "quality_bitmask_value": bitmask,
            "error_rule": "cadences with a non-positive or non-finite error are dropped",
            "full_phase_mask": "classified unusable with no access; consumes its position",
            "skipped": "classified skipped with no access; consumes its position",
            "downloads": "sequential, one at a time",
        },
        "activity": {
            "bin_days": BIN_DAYS,
            "anchor": "the first remaining cadence after the masks",
            "min_cadences_per_bin": MIN_PER_BIN,
            "min_bins": MIN_BINS,
            "A": "sqrt(mean((m_b - mean(m_b))^2)) / sqrt(mean(1/W_b))",
            "quiet": f"A < {QUIET_BELOW}",
            "active": f"A >= {ACTIVE_FROM}",
        },
        "selection": {
            "goal_per_class": GOAL,
            "caps": CAPS,
            "rule": "amendment 6 rev3: the panel is the first 20 quiet and the first 20 active "
            "distinct TICs in walk order, DEV-H then DEV-T, counted over both pools together. "
            "DEV-H is walked first, over its whole list up to 40. DEV-T is walked only for a "
            "short class, over the first 120 entries of this manifest's DEV-T list, and stops "
            "at the first position at which both classes have 20. An entry that is skipped, "
            "fails its pre-read check, fails to download, or is intermediate or unusable "
            "consumes its position and is not replaced. The selection is computed from the "
            "classification log by position alone. A class shortfall leaves the real-curve "
            "check unmet and the work stops (AN3)",
            "after": "the selection log is pushed with its order proof before manifest R and "
            "before any F1 call on a real curve",
        },
        "lists": lists,
    }
    out = Path(os.environ["REFUTE_RUN_OUT"])
    (out / "s3-screening-manifest.json").write_text(
        json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n"
    )
    print(json.dumps({k: len(v) for k, v in lists.items()}))
    return 0


# --- the screening -------------------------------------------------------------------------------


def journaled_receipt_problems(man_rel: str, man_sha: str) -> list[str]:
    log = (ROOT / JOURNAL).read_text(encoding="utf-8").splitlines()
    entries = [json.loads(x) for x in log if x.strip()]
    return receipt_problems(man_rel, man_sha, entries, ROOT / ".cache" / "v0513" / "runs")


def preflight(
    man: dict,
    man_rel: str,
    part: str,
    man_sha: str,
    gate_check=None,
    binding_check=None,
    receipt_check=None,
) -> str | None:
    """``man_sha`` is the SHA-256 of the manifest bytes actually loaded; the gate checks that
    value, not a second read of the file (Codex screening round 3, finding 3). The binding to
    the corrected F1 is checked again from the manifest's record (BF2), and the order-proof
    receipt is bound to its commit and its metered run (BF3 round 1, item 5)."""
    if man.get("schema") != SCHEMA:
        return "not a screening manifest of this schema"
    for rel in CODE:
        if man["code_sha256"].get(rel) != sha_file(rel):
            return f"{rel} differs from the manifest"
    if part not in man["parts"]:
        return "not a frozen part ID"
    bad = (binding_check or binding_problems)(man.get("f1_binding") or {})
    if bad:
        return f"the binding to the corrected F1: {bad[0]}"
    bad = (receipt_check or journaled_receipt_problems)(man_rel, man_sha)
    if bad:
        return f"the order-proof receipt: {bad[0]}"
    if gate_check is None:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import s3_gate  # noqa: PLC0415

        gate_check = s3_gate.check
    return gate_check(SCREEN_KIND, man_rel, man_sha)


def create_exclusive(path: Path, text: str) -> bool:
    """Create ``path`` durably, only if it does not exist; False if it existed."""
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL)
    except FileExistsError:
        return False
    try:
        os.write(fd, text.encode("utf-8"))
        os.fsync(fd)
    finally:
        os.close(fd)
    return True


def part_may_start(parts_dir: Path, parts: list[str], part: str) -> str | None:
    k = parts.index(part)
    for earlier in parts[:k]:
        if not (parts_dir / f"{earlier}.started").exists():
            return f"{earlier} has not run: parts run in their frozen order"
        if not (parts_dir / f"{earlier}.ended").exists():
            return f"{earlier} started without ending (a rerun needs an approval)"
    for later in parts[k:]:
        if (parts_dir / f"{later}.started").exists():
            return f"{later} already started (a rerun needs an approval)"
    return None


def no_access(row: dict) -> str | None:
    """The class of an entry that is never read, or None for an entry to read."""
    if row.get("status") == "skipped":
        return "skipped"
    if row["mask_covers_every_phase"]:
        return "unusable"
    return None


def record_matches(
    rec: dict | None,
    man_sha: str,
    pool: str,
    tic: int,
    row: dict | None,
    refusal: str | None = None,
) -> bool:
    """A reused record must match the manifest, the pool and the TIC. A record of an entry to
    read must carry the product with the manifest's SHA-256; a no-access record (skipped, fully
    masked, or refused by the pre-read check, ``refusal``) must carry none (Codex screening round
    3, finding 4)."""
    if rec is None or row is None or rec.get("manifest_sha256") != man_sha:
        return False
    if rec.get("pool") != pool or rec.get("tic") != tic:
        return False
    expected = no_access(row) or ("refused" if refusal else None)
    if expected is not None:
        return rec.get("class") == expected and "product" not in rec and rec.get("access") is False
    if rec.get("class") not in ("quiet", "active", "intermediate", "unusable"):
        return False
    prod = rec.get("product")
    return isinstance(prod, dict) and prod.get("sha256") == row["product"]["sha256"]


CHUNK = 1 << 16
TRANSFER_ERRORS = (
    http.client.HTTPException,
    urllib.error.URLError,
    TimeoutError,
    OSError,
    ValueError,
)


MAST_HOST = "mast.stsci.edu"
# BJ2 (#218): the transfer rule follows the principle of refute.core.reproduce and
# refute.packs.ml.fetch: integrity comes from the frozen SHA-256 and the byte bound, not from the
# address. A redirect is followed only over https, only to the exact hosts BJ1's diagnostic
# showed (a closed list, also in the manifest), at most 5 times; every hop is recorded.
ALLOWED_HOSTS = ("mast.stsci.edu", "stpubdata.s3.us-east-1.amazonaws.com")
MAX_REDIRECTS = 5
REDIRECT_DIAGNOSTIC = "docs/validation/v0.5.13/step3/redirect/bj1-redirect-diagnostic.json"


class RedirectRefused(urllib.error.URLError):
    pass


def redirect_problem(url: str, followed: int) -> str | None:
    """None if a redirect to ``url`` may be followed after ``followed`` earlier ones."""
    from urllib.parse import urlsplit  # noqa: PLC0415

    p = urlsplit(url)
    if p.scheme != "https":
        return "a redirect to a URL that is not https"
    if p.hostname not in ALLOWED_HOSTS or p.port not in (None, 443):
        return "a redirect to a host outside the closed list"
    if p.username or p.password:
        return "a redirect to a URL with credentials"
    if followed >= MAX_REDIRECTS:
        return f"more than {MAX_REDIRECTS} redirects"
    return None


REDIRECT_CODES = (301, 302, 303, 307, 308)


class _ChainRecorder(urllib.request.BaseHandler):
    """Record every response (its host and status) before any redirect or error is dispatched,
    so a terminal error or a refused redirect is in the chain too (BJ3 round 1, item 2)."""

    handler_order = 900  # before urllib's HTTPErrorProcessor (1000)

    def __init__(self, chain: list) -> None:
        self.chain = chain

    def http_response(self, req, resp):
        from urllib.parse import urlsplit  # noqa: PLC0415

        self.chain.append({"host": urlsplit(req.full_url).hostname, "status": int(resp.code)})
        return resp

    https_response = http_response


class _ChainRedirects(urllib.request.HTTPRedirectHandler):
    """Follow a redirect only if ``redirect_problem`` allows it (BJ2), and close the intermediate
    response without reading its body, so no byte escapes the inbound count (BJ3 round 1,
    item 3). The recorder has already put the redirect's host and status in ``chain``."""

    max_redirections = MAX_REDIRECTS

    def __init__(self, chain: list) -> None:
        super().__init__()
        self.chain = chain

    def http_error_302(self, req, fp, code, msg, headers):  # noqa: PLR0913
        import string  # noqa: PLC0415
        from urllib.parse import quote, urljoin, urlsplit  # noqa: PLC0415

        location = headers.get("location") or headers.get("uri")
        if not location:
            fp.close()
            raise RedirectRefused("a redirect with no Location")
        newurl = urljoin(req.full_url, quote(location, encoding="iso-8859-1",
                                             safe=string.punctuation))  # fmt: skip
        followed = sum(1 for h in self.chain if h.get("status") in REDIRECT_CODES) - 1
        why = redirect_problem(newurl, followed)
        if why:
            self.chain.append({"host": urlsplit(newurl).hostname, "status": None,
                               "refused": why})  # fmt: skip
            fp.close()
            raise RedirectRefused(why)
        new = self.redirect_request(req, fp, code, msg, headers, newurl)
        fp.close()  # the intermediate body is never read
        if new is None:
            raise RedirectRefused("the redirect could not be followed")
        return self.parent.open(new, timeout=req.timeout)

    http_error_301 = http_error_303 = http_error_307 = http_error_308 = http_error_302


def transfer_handlers(chain: list) -> list:
    """The handlers of a product transfer: the response recorder and the redirect rule."""
    return [_ChainRecorder(chain), _ChainRedirects(chain)]


def _mast_opener(chain: list) -> urllib.request.OpenerDirector:
    return urllib.request.build_opener(*transfer_handlers(chain))


LC_DIR_REL = f".cache/v0513/s3-screen/{MEASUREMENT_ID}/lc"  # this measurement's own cache (BJ3)


def obtain_product(prod: dict, lc_dir: Path, fetcher=None) -> tuple:
    """The product's bytes, or why not (BJ3 round 1, items 1 and 4). Returns (data or None,
    reason or None, inbound bytes, chain, fetched). A cached file is used only if it is within
    the byte bound and has the frozen SHA-256; otherwise the product is fetched and refused
    unless its bytes have the frozen SHA-256. Nothing is written or parsed here: the caller
    records the transfer first, then stores the bytes (``store_product``), then parses (BJ3
    round 2, item 1)."""
    path = lc_dir / f"{prod['sha256']}.fits"
    data = path.read_bytes() if path.is_file() else b""
    if data and len(data) <= PRODUCT_BYTES_BOUND and sha_bytes(data) == prod["sha256"]:
        return data, None, 0, [{"cache": True}], False
    chain: list = []
    data, failed, got = (fetcher or fetch)(MAST + prod["file"], chain=chain)
    if data is None:
        return None, failed, got, chain, True
    if sha_bytes(data) != prod["sha256"]:
        return None, "the file's SHA-256 differs (fail closed)", got, chain, True
    return data, None, got, chain, True


def store_product(prod: dict, lc_dir: Path, data: bytes) -> None:
    """Write checked bytes to this measurement's cache, under their SHA-256."""
    if len(data) > PRODUCT_BYTES_BOUND or sha_bytes(data) != prod["sha256"]:
        raise ValueError("refusing to cache bytes that do not check")
    (lc_dir / f"{prod['sha256']}.fits").write_bytes(data)


def fetch(url: str, opener=None, chain: list | None = None) -> tuple[bytes | None, str | None, int]:
    """(bytes, None, inbound), or (None, reason, partial inbound) on an HTTP error, a truncated
    read, a timeout or any transfer error (Codex r4-1 item 1, r4-2 item 1): the caller records the
    star as unusable and the walk goes on.

    The body is read in chunks (``read1`` when the response has it), so every byte received
    before an error is counted; a declared ``Content-Length`` that differs from the bytes
    received is a failure (Codex r4-3, item 1, applied after the last round, unreviewed).
    BF3 round 1 (Codex, items 3 and 4): a redirect is followed only to ``https://`` on the unit's
    declared host (``mast.stsci.edu``), any other redirect is a transfer failure, before any byte
    of its target is read; a transfer above ``PRODUCT_BYTES_BOUND`` (declared or received) is a
    transfer failure, and reading stops at the bound.
    BJ2: the redirect rule is ``redirect_problem`` (https, the closed host list, at most 5); the
    bound applies to the final body; ``chain`` receives every response (host and status) from
    the opener's recorder, before any redirect or error is dispatched."""
    if chain is None:
        chain = []
    opener = opener or _mast_opener(chain).open
    buf = bytearray()
    try:
        with opener(url, timeout=300) as resp:
            headers = getattr(resp, "headers", None)
            declared = headers.get("Content-Length") if headers is not None else None
            if declared is not None and str(declared).strip().isdigit():
                if int(declared) > PRODUCT_BYTES_BOUND:
                    return None, "transfer refused: Content-Length above the declared bound", 0
            reader = getattr(resp, "read1", None) or resp.read
            while True:
                # never more than one byte past the bound (BJ3 round 2, item 2)
                chunk = reader(min(CHUNK, PRODUCT_BYTES_BOUND + 1 - len(buf)))
                if not chunk:
                    break
                buf += chunk
                if len(buf) > PRODUCT_BYTES_BOUND:
                    return None, "transfer refused: above the declared bound", len(buf)
        if declared is not None and str(declared).strip().isdigit():
            if int(declared) != len(buf):
                return None, "transfer failed: length differs from Content-Length", len(buf)
        return bytes(buf), None, len(buf)
    except http.client.IncompleteRead as exc:
        return None, "transfer failed: IncompleteRead", len(buf) + len(exc.partial or b"")
    except TRANSFER_ERRORS as exc:
        return None, f"transfer failed: {type(exc).__name__}", len(buf)


def load_protected(man: dict) -> set[int]:
    """The AO1 census TICs, read from the paths the pushed manifest records and checked against
    the SHA-256 it records; the same bytes are parsed (Codex r4-2, item 3). Raises ValueError on
    any problem, before the part's marker is written."""
    out: set[int] = set()
    census = man.get("census") or {}
    if set(census) != {"d1", "kepler"}:
        raise ValueError("the manifest does not record both AO1 census files")
    for key in ("d1", "kepler"):
        entry = census[key]
        try:
            data = Path(entry["path"]).read_bytes()
        except (OSError, KeyError) as exc:
            raise ValueError(f"census {key}: unreadable ({type(exc).__name__})") from exc
        if sha_bytes(data) != entry.get("sha256") or entry.get("used") is not True:
            raise ValueError(f"census {key}: SHA-256 differs from the manifest")
        rows = json.loads(data.decode("utf-8"))
        if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
            raise ValueError(f"census {key}: not a list of rows")
        bad = [r for r in rows if not isinstance(r.get("tic"), int) or r["tic"] <= 0]
        if bad:
            raise ValueError(f"census {key}: {len(bad)} rows without a valid TIC")
        out |= {r["tic"] for r in rows}
    return out


def screen(man_rel: str, part: str) -> int:
    from refute.packs.tess.adapter import read_spoc_lightcurve  # noqa: PLC0415

    man_path = ROOT / man_rel
    man_bytes = man_path.read_bytes()
    man_sha = sha_bytes(man_bytes)
    man = json.loads(man_bytes.decode("utf-8"))
    why = preflight(man, man_rel, part, man_sha)
    origin = refute_origin_problems() + amendment9_problems()
    origin += chain_code_problems(man.get("chain_code_sha256") or {})
    if not why and not origin:
        origin += chain_approval_problems(man_rel, man_sha)
    entries = [json.loads(x) for x in (ROOT / JOURNAL).read_text(encoding="utf-8").splitlines()
               if x.strip()]  # fmt: skip
    runs = ROOT / ".cache" / "v0513" / "runs"
    if not why and not origin:
        origin += screen_launch_problems(entries, Path(os.environ["REFUTE_RUN_OUT"]), runs, part)
    if why or origin:
        print(json.dumps({"refused": why or origin[0]}))
        return 2
    prior = prior_part_records(entries, runs)  # the records earlier parts wrote, by their hashes
    written: dict[str, str] = {}
    try:
        protected = load_protected(man)
    except ValueError as exc:
        print(json.dumps({"refused": f"the AO1 census (fail closed): {exc}"}))
        return 2
    folder = ROOT / ".cache" / "v0513" / "s3-screen" / MEASUREMENT_ID / man_sha[:16]
    (folder / "stars").mkdir(parents=True, exist_ok=True)
    (folder / "transfers").mkdir(parents=True, exist_ok=True)  # each transfer's outcome first
    (folder / "parts").mkdir(parents=True, exist_ok=True)
    why = part_may_start(folder / "parts", man["parts"], part)
    if why or not create_exclusive(folder / "parts" / f"{part}.started", now() + "\n"):
        print(json.dumps({"refused": why or f"{part} already started"}))
        return 4
    lc_dir = ROOT / LC_DIR_REL  # this measurement's own cache: nothing of BI2's is reused
    lc_dir.mkdir(parents=True, exist_ok=True)
    log = folder / "log.jsonl"
    rows = {p: {r["tic"]: r for r in man["lists"][p]} for p in ("DEV-H", "DEV-T")}
    s_max = int(man["s_max"])
    t0 = time.monotonic()
    inbound = 0

    def append(entry: dict) -> None:
        with log.open("a", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(entry) + "\n")
            fh.flush()
            os.fsync(fh.fileno())

    class PartTimeError(Exception):
        pass

    class StartedError(Exception):
        pass

    def put(path: Path, rec: dict) -> None:
        written[path.stem] = write_record(path, rec)

    def classify(pool: str, tic: int) -> str:
        nonlocal inbound
        rec_path = folder / "stars" / f"{pool}-{tic}.json"
        started = folder / "stars" / f"{pool}-{tic}.started"
        row = rows[pool].get(tic)
        refusal = None
        if row is not None and no_access(row) is None:
            refusal = pre_read_check(row, s_max, protected)
        if rec_path.is_file():
            rec = read_record(rec_path)
            if not record_matches(rec, man_sha, pool, tic, row, refusal):
                raise StartedError(f"{pool} {tic}: a record that does not check")
            # a reused record must have been written by an earlier metered part that reported
            # its hash (BF3 round 3, item 5)
            if prior.get(rec_path.stem) != record_sha(rec_path):
                raise StartedError(f"{pool} {tic}: a record with no metered part's provenance")
            return rec["class"]
        if started.exists():
            raise StartedError(f"{pool} {tic}")
        if time.monotonic() - t0 > PART_SECONDS:
            raise PartTimeError
        if row is None:
            append({"utc": now(), "part": part, "pool": pool, "tic": tic, "decision": "refused",
                    "reason": "not in the pushed screening manifest"})  # fmt: skip
            return "refused"
        base = {"manifest_sha256": man_sha, "pool": pool, "tic": tic}
        cls_none = no_access(row)
        if cls_none is not None:
            reason = (
                "; ".join(row["reasons"]) if cls_none == "skipped" else "a mask covers every phase"
            )
            append({"utc": now(), "part": part, **base, "decision": "no access",
                    "reason": reason})  # fmt: skip
            put(rec_path,{**base, "class": cls_none, "access": False,
                                    "reason": f"{reason} (no access)"})  # fmt: skip
            return cls_none
        if refusal is not None:
            append({"utc": now(), "part": part, **base, "decision": "refused",
                    "reason": refusal})  # fmt: skip
            why_no = f"pre-read check: {refusal} (no access)"
            put(rec_path,{**base, "class": "refused", "access": False,
                                    "reason": why_no})  # fmt: skip
            return "refused"
        prod = row["product"]
        if not create_exclusive(started, now() + "\n"):
            raise StartedError(f"{pool} {tic}")
        append({"utc": now(), "part": part, **base, "decision": "read",
                "reason": "listed in the pushed screening manifest; the pre-read check passed "
                "(protected identifiers, alias, sector, product, evidence); approval gate and "
                "code hashes checked at the start of the part",
                "product": prod["file"], "sha256": prod["sha256"],
                "eligibility_evidence": prod.get("evidence")})  # fmt: skip
        # BJ2/BJ3: the bound, the frozen SHA-256 and the hop chain, before any parse or cache
        data, failed, got, chain, fetched = obtain_product(prod, lc_dir)
        inbound += got
        if data is None:
            put(rec_path,{**base, "product": prod, "class": "unusable", "access": True,
                          "reason": failed, "transfer_chain": chain})  # fmt: skip
            return "unusable"
        # the transfer's outcome is persisted before the cache write and the parse, so a later
        # failure cannot lose it; such a failure still stops the part (BJ3 round 2, item 1)
        write_record(folder / "transfers" / f"{pool}-{tic}.json",
                     {**base, "product": prod, "transfer_chain": chain, "inbound_bytes": got,
                      "sha256_checked": True})  # fmt: skip
        if fetched:
            store_product(prod, lc_dir, data)
        lc = read_spoc_lightcurve(io.BytesIO(data), int(man["read"]["quality_bitmask_value"]))
        t, f, s = lc["time"], lc["flux"], lc["flux_err"]
        good = np.isfinite(s) & (s > 0) & np.isfinite(f) & np.isfinite(t)
        t, f, s = t[good], f[good], s[good]
        keep = apply_masks(t, row["mask"])
        res = activity(t[keep], f[keep], s[keep])
        put(rec_path,{**base, "product": prod, "access": True,
                                "cadences": int(t.size), "transfer_chain": chain,
                                "masked_out": int((~keep).sum()), **res})  # fmt: skip
        return res["class"]

    order_h = [r["tic"] for r in man["lists"]["DEV-H"]]
    order_t = [r["tic"] for r in man["lists"]["DEV-T"]]
    out = Path(os.environ["REFUTE_RUN_OUT"])
    complete, result, refused = True, None, None
    try:
        result = walk(order_h, order_t, classify)
    except PartTimeError:
        complete = False
    except StartedError as exc:
        complete, refused = False, f"{exc} started without a complete record (needs an approval)"
    except BaseException:
        # a failure after a transfer (the cache write, the parse): the measured inbound bytes
        # are still written for the meter, and the part fails with no end marker, so the next
        # part refuses to start (BJ3 round 3, item 1)
        (out / "transfer.json").write_text(json.dumps({"inbound_bytes": inbound}) + "\n",
                                           encoding="utf-8")  # fmt: skip
        raise
    (out / "transfer.json").write_text(json.dumps({"inbound_bytes": inbound}) + "\n",
                                       encoding="utf-8")  # fmt: skip
    (folder / "parts" / f"{part}.ended").write_text(now() + "\n", encoding="utf-8")
    if complete:
        stars = [read_record(p) for p in sorted((folder / "stars").glob("*.json"))]
        doc = {
            "schema": "refute-v0513-s3-screening-log-1",
            "labels": ["exploratory", "method_status: not_validated"],
            "manifest": man_rel,
            "manifest_sha256": man_sha,
            "log_sha256": sha_bytes(log.read_bytes()) if log.is_file() else None,
            **result,
            "stars": stars,
        }
        (out / "s3-screening-log.json").write_text(
            json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n"
        )
    print(json.dumps({"part": part, "complete": complete, "refused": refused,
                      "inbound_bytes": inbound, "records": written}))  # fmt: skip
    return 4 if refused else 0


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "manifest":
        return manifest()
    if mode == "screen" and len(sys.argv) == 4:
        return screen(sys.argv[2], sys.argv[3])
    sys.stderr.write(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
