"""v0.5.19 blocks DF to DM (#218, #224): writes the lock's draft protocol,
``protocol-draft.md``.

L1 and L2 are copied from the stored freeze review (``answer.md``, section 9) and asserted equal;
the maintainer's LOCKPREP-V0519 and ELIG-V0519 items are copied from the stored approval records
and their bodies' SHA-256 checked; every SHA-256 is computed here from the files; the locked
parameters are read from ``runner19.py`` and Manifest R; the cutoff evidence and the pre-lock zero
count are read from the committed sources records. Nothing is typed from memory. Labels:
``exploratory``, ``method_status: not_validated``. Revisions 2 and 3 applied Codex lock rounds 1
and 2; revision 4 (block DG) applies LOCKPREP-V0519 items 1 to 4 and 6; revision 5 (block DH)
applies ELIG-V0519 items 1 to 4; revision 8 (block DI) applies EVID-V0519 items 1 and 3;
revision 9 (block DJ) applies SOURCE-V0519 items 1 and 3; revision 10 (block DK) applies
AMENDPREP-V0519 item 2 (pool rule amendment 1, revision 2, as then drafted); revision 11
(block DL) applies APPLY-V0519 items 2, 4 and 5 (the blind review's changes, the N6 retry and
Codex lock round 12's two runner findings); revision 12 (block DM) applies ADOPT2-V0519 items 1,
2 and 4 (both amendments adopted and approved; Codex lock round 15's runner findings); revision 13
(block DN) applies PREPLOCK-V0519 item 2 (the content scan's draft, the gap dispositions, the
limits label and the lock-build script).

    python build_protocol.py [<scan draft json>]
"""
# ruff: noqa: E501  (a text generator: its sentences are written as long literals)

from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path

LOCK = Path(__file__).resolve().parents[1]
ROOT = LOCK.parents[3]
sys.path.insert(0, str(ROOT / "docs" / "validation" / "v0.5.19" / "tools"))

import harness19 as h  # noqa: E402
import runner19 as r  # noqa: E402

ANSWER = "docs/plans/v0.5.19-freeze-review/answer.md"
SRC = "docs/validation/v0.5.19/lock/sources"
EVIDENCE = f"{SRC}/cutoff-evidence-2026-12-03.json"
CAOM_CHECK = f"{SRC}/caom-release-check-2026-12-03.json"
CAOM_CHECK2 = f"{SRC}/caom-release-check-2-2026-12-03.json"
CAOM_FIELDS = f"{SRC}/caom-fields-2026-12-03.json"
CAOM_RIGHTS = f"{SRC}/caom-rights-case-2026-12-03.json"
LOCKPREP = f"{SRC}/lockprep-v0519.json"
ELIG = f"{SRC}/elig-v0519.json"
EVID = f"{SRC}/evid-v0519.json"
DRN_EV = f"{SRC}/drn-evidence-2026-12-04.json"  # block DI history, superseded (not hashed)
SOURCE = f"{SRC}/source-v0519.json"
AMENDPREP = f"{SRC}/amendprep-v0519.json"
APPLY = f"{SRC}/apply-v0519.json"
ADOPT2 = f"{SRC}/adopt2-v0519.json"
AM_ANSWER = "docs/plans/v0.5.19-amendment-review/answer.md"
TOBS_EV = f"{SRC}/tobs-evidence-2026-12-04.json"
POOL_AM = "docs/plans/v0.5.19-pool-rule-amendment-1.md"
CHARTER_AM = "docs/plans/v0.5.19-charter-amendment-1.md"
ZERO = r.LOCKED_FILES["zero_count"]
PREPLOCK = f"{SRC}/preplock-v0519.json"
EB_PAGE_REC = f"{SRC}/eb-page-2026-12-04.json"
SCAN_DRAFT = "docs/validation/v0.5.19/lock/draft/scan-draft.json"
TOOLS = "docs/validation/v0.5.19/lock/tools"
# PREPLOCK-V0519 item 2 (c): the one literal label of pool rule amendment 1 §4's six limits.
LIMITS_LABEL = ("pool rule amendment 1 §4, limits 1-6: monotonic visibility assumed; public = the "
                "API's view; dated only to the count bracket")  # fmt: skip
CODEX_R19 = "docs/validation/v0.5.19/codex-lock/answer-r19.md"


def codex_label() -> str:
    """The label Codex lock round 19 proposed, read from its stored answer (never retyped)."""
    text = (ROOT / CODEX_R19).read_text(encoding="utf-8")
    lines = [ln for ln in text.splitlines() if "Replace the §5a label with “" in ln]
    if len(lines) != 1:
        raise SystemExit(f"refused: {CODEX_R19} has {len(lines)} label lines")
    return lines[0].split("“", 1)[1].split("”", 1)[0]


HASHED = [
    "docs/validation/v0.5.19/tools/harness19.py",
    *h.PINNED,
    "docs/validation/v0.5.19/tools/runner19.py",
    f"{TOOLS}/exposed_tics.py",
    f"{TOOLS}/caom_zero_count.py",
    f"{TOOLS}/caom_fields.py",
    f"{TOOLS}/caom_rights_case.py",
    f"{TOOLS}/caom_release_check.py",
    f"{TOOLS}/caom_release_check2.py",
    f"{TOOLS}/tobs_evidence.py",
    f"{TOOLS}/approval_record.py",
    f"{TOOLS}/amendment_package.py",
    f"{TOOLS}/review_apply.py",
    f"{TOOLS}/build_protocol.py",
    f"{TOOLS}/scan_shards.py",
    f"{TOOLS}/gap_superset.py",
    f"{TOOLS}/zenodo_superset.py",
    f"{TOOLS}/draft_inputs.py",
    f"{TOOLS}/eb_page_capture.py",
    f"{TOOLS}/build_lock.py",
    r.MANIFEST_R,
    "docs/plans/v0.5.17-gates-spec.md",
    "docs/plans/v0.5.17-pool-rule.md",
    "docs/plans/v0.5.18-f1-correction-5.md",
    "docs/plans/v0.5.19-charter.md",
    POOL_AM,
    CHARTER_AM,
    ANSWER,
    AM_ANSWER,
    LOCKPREP,
    ELIG,
    EVID,
    SOURCE,
    AMENDPREP,
    APPLY,
    ADOPT2,
    PREPLOCK,
    EB_PAGE_REC,
    SCAN_DRAFT,
    TOBS_EV,
    ZERO,
    EVIDENCE,
    CAOM_CHECK,
    CAOM_CHECK2,
    CAOM_FIELDS,
    CAOM_RIGHTS,
]
TOI_URL = "https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=toi&output=csv"
EB_PAGE = "https://archive.stsci.edu/hlsp/tess-ebs"
EB_FILE = "hlsp_tess-ebs_tess_lcf_s0001-s0026_tess_v1.0_cat.csv"


def sha(rel: str) -> str:
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def verbatim(text: str, label: str) -> str:
    """The quoted text after 'Verbatim:' on the answer's line of ``label`` (L1 or L2)."""
    lines = [ln for ln in text.splitlines() if ln.startswith(f"- **{label}, ")]
    if len(lines) != 1:
        raise SystemExit(f"refused: {label} is not on exactly one line of the answer")
    m = re.search(r'Verbatim: "([^"]+)"', lines[0])
    if not m:
        raise SystemExit(f"refused: no verbatim quote for {label}")
    return m.group(1)


def approval_items(rel: str, first_line: str, n: int) -> tuple[dict, dict[int, str]]:
    """A stored approval record (its body's SHA-256 checked, unedited, by the approver, with the
    expected first line) and its numbered items 1 to ``n``."""
    rec = json.loads((ROOT / rel).read_text(encoding="utf-8"))
    body = rec["body"]
    if hashlib.sha256(body.encode("utf-8")).hexdigest() != rec["body_sha256"]:
        raise SystemExit(f"refused: the {rel} body does not match its SHA-256")
    if (body.splitlines()[0] != rec["first_line"] or rec["first_line"] != first_line
            or rec["created_at"] != rec["updated_at"] or rec["author"] != r.APPROVER):  # fmt: skip
        raise SystemExit(f"refused: {rel} is not the maintainer's unedited comment")
    items = {}
    for ln in body.splitlines():
        m = re.match(r"(\d+)\. (.+)$", ln)
        if m:
            items[int(m.group(1))] = m.group(2)
    if sorted(items) != list(range(1, n + 1)):
        raise SystemExit(f"refused: {rel} does not hold items 1 to {n}")
    return rec, items


def main() -> int:
    answer = (ROOT / ANSWER).read_text(encoding="utf-8")
    l1, l2 = verbatim(answer, "L1"), verbatim(answer, "L2")
    assert f'"{l1}"' in answer and f'"{l2}"' in answer
    prep, items = approval_items(LOCKPREP, "LOCKPREP-V0519 cfbbc81b", 6)
    elig, eitems = approval_items(ELIG, "ELIG-V0519 2a142b97", 4)
    evid, vitems = approval_items(EVID, "EVID-V0519 86813e1f", 3)
    src, sitems = approval_items(SOURCE, "SOURCE-V0519 3e5155b0", 4)
    amp, aitems = approval_items(AMENDPREP, "AMENDPREP-V0519 9f20bd3b", 5)
    apl, pitems = approval_items(APPLY, "APPLY-V0519 9a5979c5", 6)
    ad2, ditems = approval_items(ADOPT2, "ADOPT2-V0519 975ed56b78afc568e5c507e8c8f4aba41ce995fb", 4)
    pre, qitems = approval_items(
        PREPLOCK, "PREPLOCK-V0519 740fb15d8942afe96d3d1c73ad687d42ceb6d711", 3
    )
    ebp = json.loads((ROOT / EB_PAGE_REC).read_text(encoding="utf-8"))
    for rel in (POOL_AM, CHARTER_AM, "docs/plans/v0.5.19-amendment-review/amendment-blind.md"):
        if sha(rel) not in ad2["body"]:  # the adopted bytes are the ones this draft hashes
            raise SystemExit(f"refused: {rel} is not the text ADOPT2-V0519 adopted")
    tob = json.loads((ROOT / TOBS_EV).read_text(encoding="utf-8"))
    bitmask = r.quality_bitmask()
    if h.pinned_problems():
        raise SystemExit("refused: a pinned file differs")
    ev = json.loads((ROOT / EVIDENCE).read_text(encoding="utf-8"))
    chk = json.loads((ROOT / CAOM_CHECK).read_text(encoding="utf-8"))
    chk2 = json.loads((ROOT / CAOM_CHECK2).read_text(encoding="utf-8"))
    fields = json.loads((ROOT / CAOM_FIELDS).read_text(encoding="utf-8"))
    zero = json.loads((ROOT / ZERO).read_text(encoding="utf-8"))
    exp_path = ROOT / (sys.argv[1] if len(sys.argv) > 1 else SCAN_DRAFT)
    exp = json.loads(exp_path.read_text(encoding="utf-8"))
    tssc = ev["tssc_sector_table"]["rows"]
    heads = ev["bulk_lc_scripts_head"]
    caom = ev["caom_spoc_2min_counts"]
    drn = ev["mast_release_note_index"]
    lags = [x for x in ev["lags"] if x.get("lag_days") is not None]
    lag_max = max(x["lag_days"] for x in lags)
    lag_at = [x["sector"] for x in lags if x["lag_days"] == lag_max]
    zq = {(q["sector"], q["rights"]): q for q in zero["queries"]}
    for s in r.SECTOR_PRIORITY:  # the record must check for every priority sector
        why = r.zero_count_ok(zero, s, "2026-12-03T23:59:59Z")
        if why is not None:
            raise SystemExit(f"refused: the zero count does not check for sector {s}: {why}")

    o: list[str] = []
    w = o.append
    w("# v0.5.19 lock: draft protocol (DRAFT, not a lock)")
    w("")
    w("> **Draft for the lock approval (charter §6.4); no lock hash, no seed, no ranking.** Written "
      "in blocks DF, DG and DH (#218, #224) under ADOPT-V0519; revisions 2 and 3 applied Codex "
      "lock rounds 1 and 2; revision 4 applies the maintainer's LOCKPREP-V0519 (section 1a); "
      "revision 5 applies the maintainer's ELIG-V0519 (section 1b); revisions 6 and 7 apply Codex "
      "lock rounds 5 and 6 (block DH); revision 8 applies the maintainer's EVID-V0519 (section 1c; "
      "block DI); revision 9 applies the maintainer's SOURCE-V0519 (section 1d; block DJ); "
      "revision 10 applies the maintainer's AMENDPREP-V0519 (section 1e; block DK): the "
      "eligibility of section 4 follows pool rule amendment 1, which was then drafted and not "
      "adopted (adopted since, with charter amendment 1 approved: section 1g); revision 11 applies the maintainer's APPLY-V0519 (section 1f; block DL): the blind "
      "review's changes to the amendment, the N6 retry and Codex lock round 12's two runner "
      "findings; revision 12 applies the maintainer's ADOPT2-V0519 (section 1g; block DM): both "
      "amendments are adopted and approved, and Codex lock round 15's runner findings are "
      "applied; revision 13 applies the maintainer's PREPLOCK-V0519 (section 1h; block DN): the "
      "content scan's draft, a disposition for every gap, the limits label and the lock-build "
      "script. Labels: "
      "`exploratory`, `method_status: not_validated` until the lock. Generated by "
      "`lock/tools/build_protocol.py`: L1, L2 and the LOCKPREP-V0519, ELIG-V0519, EVID-V0519, "
      "SOURCE-V0519, AMENDPREP-V0519, APPLY-V0519, ADOPT2-V0519 and PREPLOCK-V0519 items are "
      "copied from their "
      "stored records and checked, every SHA-256 is computed from the file, every parameter is "
      "read from `runner19.py`, Manifest R or the committed sources records. What the lock still "
      "needs is listed in section 10.")  # fmt: skip
    w("")
    w("## 1. The question, the scope and the success rule")
    w("")
    w("The charter (`docs/plans/v0.5.19-charter.md`) §1 and §5, unchanged: one confirmatory "
      "measurement of F1 correction 5 (`refute.packs.tess.screen_d5.f1_c5`) on a prospective pool "
      "of fresh TESS stars, gated by the v0.5.17 gate rule (§5; G = 100, m = 20, N = 2,000, "
      "c_N = 17, D = 2.00, c_R = 61, c_L = 199, restated and never changed). One attempt; round 3 "
      "of 3.")  # fmt: skip
    w("")
    w("## 1a. The maintainer's lock preparation (LOCKPREP-V0519; binding)")
    w("")
    w(f"[#218, comment {prep['id']}]({prep['url']}), by {prep['author']}, {prep['created_at']}, "
      f"unedited; stored in `{LOCKPREP}` (body SHA-256 `{prep['body_sha256']}`). Items 1 to 4 and "
      "6, verbatim:")  # fmt: skip
    w("")
    for n in (1, 2, 3, 4, 6):
        w(f"> {n}. {items[n]}")
        w(">")
    o.pop()
    w("")
    w("Item 5 sets the Codex rounds of block DG (budget rounds 9 to 11) and their blocking "
      "criterion; it is not a rule of the run. Item 2's eligibility evidence (the release-note "
      "index or the bulk script as the upper bound) is replaced by ELIG-V0519 item 1 (section "
      "1b); its pre-lock zero count stays.")  # fmt: skip
    w("")
    w("## 1b. The maintainer's eligibility decision (ELIG-V0519; binding)")
    w("")
    w(f"[#218, comment {elig['id']}]({elig['url']}), by {elig['author']}, {elig['created_at']}, "
      f"unedited; stored in `{ELIG}` (body SHA-256 `{elig['body_sha256']}`). Items 1 to 4, "
      "verbatim:")  # fmt: skip
    w("")
    for n in (1, 2, 3, 4):
        w(f"> {n}. {eitems[n]}")
        w(">")
    o.pop()
    w("")
    w("Item 4's Codex rounds (budget rounds 10 to 12) are not a rule of the run. The findings it "
      "names were applied in `runner19.py` at revision 5 (schema `refute-v0519-runner-5`): 2, a product "
      "validator's unexpected error is a runner defect, never a consumed position; 3, the "
      "transfer deadline is also checked after the body is read; 4, the results decide a started "
      "measurement from the committed history, and a lost start record or journal makes it "
      "interrupted; 5, the panel's stars must equal the replayed walk's admissions with their "
      "position records; 6, no measurement starts at or after the phase deadline; 7, each "
      "exposure gap's excluded TICs are read from its authenticated record, and the required "
      "records are recomputed by `exposed_tics.required_check` on the lock parent's files.")  # fmt: skip
    w("")
    w("## 1c. The maintainer's release evidence (EVID-V0519; binding)")
    w("")
    w(f"[#218, comment {evid['id']}]({evid['url']}), by {evid['author']}, {evid['created_at']}, "
      f"unedited; stored in `{EVID}` (body SHA-256 `{evid['body_sha256']}`). Items 1 to 3, "
      "verbatim:")  # fmt: skip
    w("")
    for n in (1, 2, 3):
        w(f"> {n}. {vitems[n]}")
        w(">")
    o.pop()
    w("")
    w("**Items 1 and 2 are superseded by SOURCE-V0519 (section 1d).** Revision 8 implemented item "
      "1 (the sector's MAST data release note as the evidence that dates the release); Codex lock "
      "round 8 (budget round 13; `docs/validation/v0.5.19/codex-lock/answer-r8.md`) answered item "
      "2's check NO: the Sector 107 release note states no release date of the light curves and "
      "Sector 108 has none. SOURCE-V0519 item 1 dropped that path, and revision 9 removed its code "
      "(`drn_link`, `pdf_text`, `drn_release`, `DRN_STATEMENT`, `DRN_EVIDENCE`). Item 3 stays in "
      "force: `step_results` first checks that the measurement journal's last commit is the one "
      "pushed to `origin/main`, then reads and verifies the pushed journal, and only then looks "
      "up the start record's push run (section 6).")  # fmt: skip
    w("")
    w("## 1d. The maintainer's release evidence by `t_obs_release` (SOURCE-V0519; binding)")
    w("")
    w(f"[#218, comment {src['id']}]({src['url']}), by {src['author']}, {src['created_at']}, "
      f"unedited; stored in `{SOURCE}` (body SHA-256 `{src['body_sha256']}`). Items 1 to 4, "
      "verbatim:")  # fmt: skip
    w("")
    for n in (1, 2, 3, 4):
        w(f"> {n}. {sitems[n]}")
        w(">")
    o.pop()
    w("")
    w("Applied in `runner19.py` at revision 9. Item 1: at the release cutoff, inside its "
      "capture window, the eligibility step queries MAST's CAOM TAP service "
      f"(`{r.TAP_URL}`, a synchronous GET of CSV) with `runner19.tap_release_query`, one "
      "aggregate row per priority sector (the rows, the rows with a `t_obs_release`, the earliest "
      "and the latest `t_obs_release`, MJD; no identifier, no product), records it with URL, UTC "
      "times and SHA-256 (`release_capture`), and checks it (`release_of_record`); "
      "`sector_eligibility` applies the rule (section 4). The condition of item 1, Codex's finding "
      "from MAST's TAP schema or documentation and the IVOA ObsCore standard, was the question of "
      "Codex lock round 9 (budget round 14) on the evidence of section 8; if it is NO, item 2 "
      "applies and no lock is proposed. Item 3: the DRN code is removed; Codex lock round 8's finding 2 (the "
      "consistency uses the `PUBLIC` answer's own completion time) and finding 4 (a working "
      "journal missing or differing from the pushed one makes the measurement `interrupted`) "
      "are applied; findings 1 and 3 are moot. Item 4 is charter §5, unchanged. **Item 1's "
      "dating role is superseded by section 1e:** Codex lock round 9 (budget round 14) answered "
      "item 1 NO, item 2 applied, and `t_obs_release` is now only a required supporting "
      "condition.")  # fmt: skip
    w("")
    w("## 1e. The maintainer's amendment preparation (AMENDPREP-V0519; binding)")
    w("")
    w(f"[#218, comment {amp['id']}]({amp['url']}), by {amp['author']}, {amp['created_at']}, "
      f"unedited; stored in `{AMENDPREP}` (body SHA-256 `{amp['body_sha256']}`). Items 1 to 5, "
      "verbatim:")  # fmt: skip
    w("")
    for n in (1, 2, 3, 4, 5):
        w(f"> {n}. {aitems[n]}")
        w(">")
    o.pop()
    w("")
    w(f"Applied in `runner19.py` revision 10 (schema `refute-v0519-runner-8`) and in this draft, then subject "
      f"to adoption (adopted since: section 1g): item 2's text is pool rule amendment 1, revision 2 (`{POOL_AM}`, SHA-256 "
      f"`{sha(POOL_AM)}`), §3. The witnessed bracket dates the release; the first individually "
      "verified `PUBLIC` count above zero identifies its round whatever its companion "
      "(`sector_eligibility`: a failed companion, timing or witness leaves the sector "
      "unresolved, and no later round replaces it); every count query keeps its exact request, "
      "URL, raw response, UTC times and SHA-256 (`caom_query`); `t_obs_release` is a required "
      "supporting condition, not compared with the counts' times. Codex lock round 9's findings "
      "2 and 3 are applied to the supporting condition's transfer and parse (`tap_get`, "
      "`tap_release_of`); finding 1 is retired. Item 3 is charter amendment 1 "
      f"(`{CHARTER_AM}`, SHA-256 `{sha(CHARTER_AM)}`), then drafted, not approved (approved "
      "since: section 1g). Item 4: Codex lock "
      "rounds 16 and 17 at most, then the adviser's blind review (`docs/plans/v0.5.19-amendment-"
      "review/`). Items 1 and 5 are the maintainer's choices, not rules of the run. The blind "
      "review ran and its changes are applied (section 1f); ADOPT2-V0519 adopted pool rule "
      "amendment 1 and approved charter amendment 1 (section 1g).")  # fmt: skip
    w("")
    w("## 1f. The maintainer's decision on the blind review (APPLY-V0519; binding)")
    w("")
    w(f"[#218, comment {apl['id']}]({apl['url']}), by {apl['author']}, {apl['created_at']}, "
      f"unedited; stored in `{APPLY}` (body SHA-256 `{apl['body_sha256']}`). Items 1 to 6, "
      "verbatim:")  # fmt: skip
    w("")
    for n in (1, 2, 3, 4, 5, 6):
        w(f"> {n}. {pitems[n]}")
        w(">")
    o.pop()
    w("")
    w(f"The review's answer is stored in `{AM_ANSWER}` (SHA-256 `{sha(AM_ANSWER)}`). Items 2 and "
      f"4 are applied to `{POOL_AM}` and its reviewer copy by `{TOOLS}/review_apply.py`, which "
      "derives every old and new text from the stored answer and the N6 sentence from the stored "
      "approval record, and checks that the diff since the reviewed package is exactly those "
      "replacements, that sentence and charter amendment 1's two SHA-256 citations. Items 4 and "
      "5 are applied in `runner19.py` revision 11 (schema `refute-v0519-runner-9`): a count query "
      f"without a complete, verified answer is repeated, at most {r.COUNT_ATTEMPTS} attempts in all, "
      f"{r.COUNT_WAIT_S} s apart, none started at or after the release cutoff, and a verified "
      "answer is final (`count_query`; every earlier attempt is kept whole and checked by "
      "`retries_ok`); the supporting condition's capture already repeats only an attempt "
      "without a whole answer (`capture`, section 4); a count body shorter than its declared "
      "length is a failed read (`read_body`; round 12, finding 1), and an HTTP error's TAP body "
      "is read in bounded chunks that are kept when a later read fails (`tap_get`; round 12, "
      "finding 2). Codex lock round 13 (budget round 18) found the texts exactly APPLY items 2 "
      "and 4 and the two transfer fixes right; its four findings on the retry and the supporting "
      "request are applied (section 4). Codex lock round 14 (budget round 19) found the texts "
      "unchanged and right; its four findings (attempt ledgers for the supporting captures and the "
      "count queries, the capture window and wait checked in `release_of_record`, the pushed "
      "history in the step guards) are applied (section 4). Codex lock round 15 (budget round 20, "
      "the last of the original budget) found the texts sound and the runner not ready; its three "
      "findings are applied in revision 12 (section 1g). Items 1, 3 and 6 are records and the "
      "maintainer's choices, not rules of the run.")  # fmt: skip
    w("")
    w("## 1g. The maintainer's adoption (ADOPT2-V0519; binding)")
    w("")
    w(f"[#218, comment {ad2['id']}]({ad2['url']}), by {ad2['author']}, {ad2['created_at']}, "
      f"unedited; stored in `{ADOPT2}` (body SHA-256 `{ad2['body_sha256']}`). Items 1 to 4, "
      "verbatim:")  # fmt: skip
    w("")
    for n in (1, 2, 3, 4):
        w(f"> {n}. {ditems[n]}")
        w(">")
    o.pop()
    w("")
    w(f"Items 1 and 2: pool rule amendment 1 (`{POOL_AM}`) and charter amendment 1 "
      f"(`{CHARTER_AM}`) are adopted and approved; the SHA-256 that this draft computes for each, "
      "and for the reviewer copy, is the one the record cites (checked by `build_protocol.py`). "
      "Section 4's eligibility is amendment 1's §3, and the Codex budget is 30 rounds. Item 3: "
      "the runner that governs is the one the lock's code hash binds (section 2). Item 4 is "
      f"applied in `runner19.py` revision 12 (schema `{r.SCHEMA}`; section 4): every attempt "
      "record of a count query or a supporting capture is a file in the repository "
      f"(`{r.RUN_DOC_REL}/attempts/`), committed and pushed to origin after each record; origin "
      "is fetched before a step reads it; each attempt is reserved (its start pushed), then the "
      "clock is read, then the request is sent, and a reservation outside its window is closed "
      "as `not sent`; a start with no recorded outcome is closed as `unfinished`, counted as "
      "used, and nothing more is sent; `chain_of` refuses a line that is not a JSON object. Codex "
      "lock rounds 16 to 18 (budget rounds 21 to 23) review it "
      "(`docs/validation/v0.5.19/codex-lock/README.md`); round 16's two findings (the writer's "
      "lock taken before a record is checked or restored; publications serialized against the "
      "fetched `origin/main`) are applied (section 4), and so are round 17's four (a held lock "
      "released once, one publication lock, only the requested paths published, a step created "
      "exclusively). Codex lock round 18 (budget round 23, the last ADOPT2-V0519 allows) "
      "reviewed `a40bec6a` and answered `VERDICT: APPROVABLE`, `TEXTS: SOUND`, `RUNNER: READY`, "
      "with no blocking finding; its one non-blocking wording is applied to section 4, and "
      "`runner19.py` is byte-identical to the reviewed commit's.")  # fmt: skip
    w("")
    w("## 1h. The maintainer's lock-input preparation (PREPLOCK-V0519; binding)")
    w("")
    w(f"[#218, comment {pre['id']}]({pre['url']}), by {pre['author']}, {pre['created_at']}, "
      f"unedited; stored in `{PREPLOCK}` (body SHA-256 `{pre['body_sha256']}`). Items 1 to 3, "
      "verbatim:")  # fmt: skip
    w("")
    for n in (1, 2, 3):
        w(f"> {n}. {qitems[n]}")
        w(">")
    o.pop()
    w("")
    w("Item 2 is applied in block DN, with no lock, seed, ordering, TOI table, TESS-EBs, target "
      "list or light curve: (a) `lock/tools/scan_shards.py` runs `exposed_tics.py`'s own per-file "
      "steps (without `--names-only`; the tool is imported, never edited) over the Drive archive "
      "and `.cache/`, sharded, resumable, pinned to processors 8 to 31 at BelowNormal; its result "
      "equals `exposed_tics.scan_extra`'s (a test checks it), and `scan_shards.inventory` runs "
      "`exposed_tics.main` itself with those answers; a folder whose name contains \"seguran\" "
      "stops the scan, and a file whose name or folder marks key material or credentials is never "
      "opened. (b) `lock/tools/build_lock.dispose` gives every gap one record of schema "
      f"`{r.GAP_SCHEMA}` (rules in section 5), from `lock/tools/gap_superset.py` (each unread file "
      "read by its format) and `lock/tools/zenodo_superset.py` (every file of every version of the "
      "project's Zenodo records); the draft is section 5's. (c) The literal limits label is "
      "section 5a. (d) `lock/tools/build_lock.py` is the lock-build script (section 10, item 4), "
      "tested on synthetic data only (`tests/test_v0519_lock_build.py`). Item 3: Codex lock "
      "rounds 19 and 20 (budget rounds 24 and 25) at most "
      "(`docs/validation/v0.5.19/codex-lock/README.md`).")  # fmt: skip
    w("")
    w("## 2. L1, σ_ref (binding; verbatim from the freeze review)")
    w("")
    w(f"> {l1}")
    w("")
    w("| File | SHA-256 |")
    w("|---|---|")
    for rel in HASHED:
        w(f"| `{rel}` | `{sha(rel)}` |")
    w("")
    w("`build_protocol.py`'s own hash is of the file that wrote this draft; the lock recomputes "
      "every row on the lock commit's tree.")  # fmt: skip
    w("")
    w("## 3. L2, Path 2 (binding; verbatim from the freeze review)")
    w("")
    w(f"> {l2}")
    w("")
    w("It rereads the gate rule's all-six sentence and the pool rule §5's two quota sentences, as "
      "the charter §4 states; `runner19.PATH` is 2 and `harness19.walk` stops at the quiet quota.")  # fmt: skip
    w("")
    w("## 4. L3, the read (the pool rule §§2-5)")
    w("")
    w("| Parameter | Value |")
    w("|---|---|")
    w(f"| Sector priority (ascending numeric; sets the product only) | {list(r.SECTOR_PRIORITY)} |")
    w(f"| Release cutoff (UTC) | `{r.RELEASE_CUTOFF_UTC}` |")
    w(f"| Walk-completion cutoff (UTC) | `{r.WALK_CUTOFF_UTC}` |")
    w(f"| Phase deadline (UTC; recorded by LOCKPREP-V0519 item 6) | `{r.PHASE_DEADLINE_UTC}` |")
    w(
        f'| "Publicly available" (ELIG-V0519 item 1; declared by the lock) | {r.PUBLICLY_AVAILABLE} |'
    )
    w(f"| Count queries (`runner19.caom_query`) | an anonymous POST to `{r.CAOM_URL}` (no token) of "
      "`runner19.caom_request` (CAOM `COUNT_BIG(*)` of TESS SPOC timeseries of the sector with "
      "`t_exptime` 119 to 121 s), once with `dataRights` `PUBLIC` and once with no rights filter; "
      "each stored whole: the request, the URL, the UTC times before the request and after the "
      "body, the HTTP status, every response byte received (as text, or base64 when it is not "
      "UTF-8; an HTTP error's body and a truncated read's bytes included) and its SHA-256; one "
      f"socket operation at most {r.SOCKET_S:g} s; a body shorter than its declared length is a "
      "failed read (`read_body`). A query without a complete, verified answer is repeated "
      f"(`runner19.count_query`; APPLY-V0519 item 4): at most {r.COUNT_ATTEMPTS} attempts in all, "
      f"{r.COUNT_WAIT_S} s apart; no request is sent unless the one clock reading taken right "
      "before its POST, its recorded request time, is before the release cutoff (Codex lock round "
      "13, finding 1): a query whose first attempt is not sent is left out of its round, and a "
      "round with no query sent is refused; a verified answer "
      "is final; every earlier attempt is kept whole with the last one. Each query has its "
      "attempt record (`runner19.open_ledger`, bound to the lock commit, the count step, the "
      "sector, the rights filter and the exact request; Codex lock round 14, finding 4; round 15, "
      f"findings 1 to 3; ADOPT2-V0519 item 4): a chained file `{r.RUN_DOC_REL}/attempts/<step>-"
      "<sector>-<rights>.jsonl` in the repository, committed and pushed to origin after every "
      "record, origin fetched before the step reads it. Each attempt is reserved first (its "
      "numbered start pushed), then the clock is read, then the POST is sent; a reservation at or "
      "after the release cutoff is closed as `not sent` and no POST is made; the whole outcome is "
      "pushed before any wait or return. The pushed history is authoritative: a record never "
      "pushed must hold nothing but its header locally and never have been committed; a pushed "
      "one must be the last local commit touching it and its working file must equal its pushed "
      "blob (a missing file is restored from the blob); a shorter, emptied, diverging or "
      "rolled-back local record, another binding, an out-of-order or torn record, or a writer's "
      "lock left by a crash sends no request: a stop for the maintainer. The writer's lock is "
      "taken before the record is read, checked or restored, and held through every append and "
      "push (Codex lock round 16, finding 1). Every runner publication is one commit of exactly "
      "its paths on the freshly fetched `origin/main`, pushed as a fast-forward "
      "(`git_publish`); a commit not on origin (a failed push) stops every later publication, "
      "and the count and eligibility steps refuse such a checkout before any record is opened "
      "or request sent (`fetched`; round 16, finding 2). A held lock is released once, by its "
      "holder; one checkout-wide publication lock is held from the fetch to the last check; only "
      "the requested paths are committed; a publication with nothing new must find each path's "
      "bytes at the fetched tip with `HEAD` unmoved; a step file is created exclusively and a "
      "step ever committed or pushed is never written again (round 17, findings 1 to 4). "
      "**Operating conditions (declared):** one runner process in one checkout of `main`, equal "
      "to `origin/main` with a clean index at each publication. No other actor pushes to `main` "
      "while the run is active. A foreign push detected during publication stops the run for "
      "the maintainer. If it lands after final verification, the verified reservation remains "
      "valid and the next publication refuses the stale checkout (Codex lock round 18, "
      "non-blocking). A writer's or publication lock left by a crash is never waited on or "
      "recovered (a stop); records are written as LF ASCII and `.gitattributes` "
      "(`* text=auto eol=lf`) keeps each working file equal to its blob. Each of these stops "
      "fails closed: it sends no request and changes no pushed record. A "
      "failed push of a start sends nothing; "
      "a failed push of an outcome stops the run for the maintainer. On restart a verified answer "
      "is reused, recorded failures count against the original retry limit and the wait runs "
      "from the last completion; an attempt started without a recorded outcome is closed as "
      "`unfinished` (explicit, counted as used) and nothing more is sent: the query is recorded "
      "unfinished, with no count, in its round (which keeps its number), its unsent companion is "
      "skipped, later rounds leave the sector out, and the sector is unresolved "
      "(`sector_eligibility`). A count is read only from a `COMPLETE` "
      "response whose `data` is exactly one row of exactly one non-negative integer "
      "(`caom_count_of`, never raising). A count is *checked* only if HTTP 200, its request is "
      "the locked one and it re-derives from the stored text (`count_of_query`); its times are "
      "usable only if its request time is not after its completion time and its earlier attempts "
      f"check (fewer than {r.COUNT_ATTEMPTS}, each of the same locked request and URL, none "
      "verified; every attempt requested before the release cutoff, and each next one requested "
      f"at least {r.COUNT_WAIT_S} s after the completion of the one before: `retries_ok`; Codex "
      "lock round 13, finding 3) (`checked_counts`); an earlier attempt with a verified count "
      "above zero is always seen, with unusable times (finding 2): a "
      "checked count with unusable times is still seen, but times nothing |")  # fmt: skip
    w(f"| Clock tolerance | {r.CLOCK_TOLERANCE_S} s between this machine's UTC and GitHub's push-run "
      "`created_at` (whole seconds), applied against eligibility; the first post-lock count waits "
      "until the lock timestamp plus the tolerance |")  # fmt: skip
    w(f"| Per-star CPU check (ELIG-V0519 item 3) | before each panel star is sized and each star is "
      "scored: the CPU used so far plus the largest per-star cost measured in this run (before the "
      f"first star, the locked bound: {r.SIZE_CPU_RESERVE_S:g} CPU-s for sizing, "
      f"{r.MEASURE_CPU_RESERVE_S:g} CPU-s for scoring) must stay within {r.CAP_STOP_FRACTION:.0%} "
      "of the CPU cap (`runner19.star_cpu_check`); otherwise the work stops (sizing: no panel; "
      "scoring: the journal closes `cap reached`). No launcher-level control |")  # fmt: skip
    w(
        f"| Quality bitmask | {bitmask} (Manifest R's `read.quality_bitmask_value`, read from the file) |"
    )
    w(f"| Capture window and retries | an attempt starts and completes within {r.CAPTURE_WINDOW_S // 3600} h "
      f"after the moment; at most {r.CAPTURE_ATTEMPTS} GETs, {r.CAPTURE_WAIT_S // 60} min apart |")  # fmt: skip
    w(f"| One transfer (`runner19.get`) | one GET; kept only if HTTP 200 with a declared "
      f"Content-Length equal to the bytes received; each socket operation at most {r.SOCKET_S:g} s; "
      f"a total wall-clock deadline of at most {r.TRANSFER_S:g} s, checked before the request and "
      "before every chunk |")  # fmt: skip
    w(f"| Product fetch | {r.FETCH_ATTEMPTS} attempts, waits {list(r.FETCH_WAITS_S)} s; then a "
      "`WalkStop` (nothing consumed) |")  # fmt: skip
    w(f"| Retry limit (LOCKPREP item 1) | after {r.STOPS_PER_TIC} stops at one position the walk "
      "stops for the maintainer |")  # fmt: skip
    w(f"| Lookup validation (the control lookup) | a sector whose lookup lacks more than "
      f"{r.LOOKUP_MISSING_MAX:.0%} of its assigned TICs, or any entry of another TIC or sector, "
      "leaves the frame unresolved |")  # fmt: skip
    w(f"| Failure streak (a diagnostic) | the {r.FAILURE_STREAK_STOP}th consecutive product "
      "failure is a stop, not a consumed position |")  # fmt: skip
    w(f"| Caps (charter §7) | CPU {r.CAPS['cpu_s']:g} s, downloads {r.CAPS['download_bytes']:,} "
      f"bytes, disk {r.CAPS['disk_bytes']:,} bytes; the work stops before a step that could pass "
      f"{r.CAP_STOP_FRACTION:.0%} of a cap; reserved before each step: {r.FETCH_ATTEMPTS} product "
      f"bounds of download and {r.WALK_CPU_RESERVE_S:g} CPU-s per walk position, "
      "and the per-star CPU check above for each panel star and measured star. **No cap raise in "
      "code** (LOCKPREP item 4): reaching a cap stops the work |")  # fmt: skip
    w(f"| Batches | a walk batch pauses after {r.BATCH_SECONDS // 60} min (never a consumed "
      "position); the measurement is **one batch**, attended (LOCKPREP item 3: the registered "
      "exception to the 30-minute batch rule) |")  # fmt: skip
    w(f"| Release-note index completeness | the locked capture must hold its closing `</html>` and "
      f"list every Sector 1 to {r.DRN_COMPLETE_THROUGH} (`runner19.drn_sectors`); otherwise no "
      "sector is resolved |")  # fmt: skip
    w(f"| The maintainer's decisions | issue comments on #{r.ISSUE} by `{r.APPROVER}`, never edited, "
      "read through the GitHub API (`runner19.verify_approval`), whose first line is exactly "
      "`LAUNCH-V0519 <the panel's SHA-256>` (`launch_line`) or `ABANDON-V0519 <the lock commit>` "
      "(`abandon_line`) |")  # fmt: skip
    w(f"| Run places | steps and both journals committed and pushed under `{r.RUN_DOC_REL}/`; "
      f"products, raw captures and writer locks under `{r.RUN_DIR_REL}/` (archived with the run) |")  # fmt: skip
    w("")
    w("**Lock timestamp and lock record.** The lock commit carries the captures of the "
      f"release-note index ({r.DRN_INDEX_URL}) and of the target-lists index "
      f"({r.TARGET_LISTS_INDEX_URL}), each with URL, UTC retrieval time and SHA-256, the pre-lock "
      "zero count, and the three exclusion lists (section 5), at the paths of "
      "`runner19.LOCKED_FILES`. After the lock is pushed, `runner19.py lock-record --lock-commit "
      f"<sha>` writes the lock record: the `created_at` of the one `{r.WORKFLOW}` push run of the "
      f"exact lock commit in `{r.REPOSITORY}` (`runner19.push_record`, read through "
      "`refute.selection.publication.fetch_push_runs`), the lock commit's parent, the SHA-256 of "
      "each locked file, the pins (`runner19.py`, `harness19.py` and `lock/tools/exposed_tics.py`, "
      "which the frame imports, as committed in the lock, and "
      "the `refute-code-1` code hash of the lock commit's tree, `runner19.lock_tree_code_hash`), "
      "and the seed. It is committed and pushed before any TIC is ranked, and the driver then "
      "runs the first post-lock count at once (`lock-record` writes both, before anything "
      "else).")  # fmt: skip
    w("")
    w("**Post-lock counts (ELIG-V0519 item 1 (b) and (c); `runner19.step_count`).** The first "
      "count runs right after the lock record (once the clock tolerance after the lock timestamp "
      "has passed); later ones are run by `runner19.py count` until each priority sector has a "
      "checked public count, never at or after the release cutoff and never after the "
      "eligibility is written. Each is one round of the two count queries for each priority "
      "sector without a checked `PUBLIC` count above zero yet (each query repeated only while it "
      "has no complete, verified answer: `count_query`), written once as the step "
      f"`{r.RUN_DOC_REL}/count-NNN.json` (`count-001`, `count-002`, ...; the first bound to the "
      "lock record, each later one to the one before), with the declared definition, and "
      "committed and pushed like every step: its push run's `created_at` witnesses its time. A "
      "count ever committed or pushed but missing locally is a stop for the maintainer (Codex "
      "lock round 14, finding 3). A round interrupted before its step is written resumes from its "
      "queries' pushed attempt records under the same number (round 14, finding 4; round 15, "
      "finding 1). A round without its own qualifying push witness contributes no eligibility "
      "evidence. An open start retained in the pushed attempt record counts as an unfinished, "
      "used attempt even if that round is never resumed (Codex lock round 16, non-blocking). No "
      "priority sector left to count (each has a checked "
      "public count or an unfinished query) refuses the step.")  # fmt: skip
    w("")
    w("**Eligibility (pool rule §2 as pool rule amendment 1 §3 replaces it, AMENDPREP-V0519 "
      "item 2, adopted by ADOPT2-V0519 item 1; `runner19.zero_count_ok`, `checked_counts`, `observation`, "
      "`tap_release_query`, `tap_get`, `tap_release_of`, `release_capture`, `release_of_record`, "
      "`sector_eligibility`, `step_eligibility`; decided and "
      "committed at the release cutoff, inside its capture window, before any TIC is "
      "extracted).** The evidence is the witnessed bracket; `t_obs_release` is a required "
      "supporting condition only. A count is *checked* as in the table above, and every count "
      "query keeps its exact request, URL, raw response (every byte received, read by "
      "`runner19.read_body`, a failed read's bytes and an HTTP error's body included; Codex lock "
      "round 11, finding 4), UTC times and SHA-256; a failed or "
      "unchecked query is no evidence either way. An *observation* is one round's two counts for "
      "a sector, both checked with usable times: **zero** when both are zero, **public** when the "
      "`PUBLIC` one is above zero and the unfiltered one not below it. The count steps are read in "
      "their committed order; each count commit must descend from, and differ from, its "
      "predecessor's (from the lock record's), or the step is refused; each step's push time is "
      "the `created_at` of its one push run (none: no witness). A sector of the priority is "
      "**eligible** only if (a) the locked release-note index parsed whole and does not list it; "
      "(b) the pre-lock zero count, committed before the lock, is a zero observation completed "
      "before the lock timestamp; (c) the round of its **first** checked `PUBLIC` count above zero, "
      "whatever its companion, decides: that round must be a public observation, completed and "
      "pushed at or before the release cutoff, its push not before its completion, and a zero "
      "observation must precede it that was requested after the lock timestamp (the lock commit's "
      "push run) and pushed, not before its completion, before the public observation was "
      "requested (the clock tolerance applied against eligibility); a failed or untimed companion, "
      "or a missing witness, leaves the sector unresolved and no later round replaces that round; "
      "and (d) the supporting condition holds: inside the eligibility step's capture window, for "
      "each priority sector, the step sends `runner19.tap_release_query` (one aggregate query, no "
      f"rights filter) to MAST's CAOM TAP service (`{r.TAP_URL}`; `tap_release_url`, up to "
      f"{r.CAPTURE_ATTEMPTS} attempts as for every capture; only an attempt without a whole, "
      "parsed answer is repeated, and the first whole answer is final: APPLY-V0519 item 4; the "
      "eligibility step is refused before any request once the eligibility is written, ever "
      "committed or pushed: Codex lock round 13, finding 4, and round 14, finding 3. Each "
      "sector's supporting request has its attempt record (`runner19.open_ledger`, a chained "
      f"file under `{r.RUN_DOC_REL}/attempts/` bound to the lock commit, the sector, the exact TAP "
      "URL and the capture window, committed and pushed to origin after every record, origin "
      "fetched before the step reads it; round 14, finding 1; round 15, findings 1 and 2; "
      "ADOPT2-V0519 item 4): before sending a supporting request, reserve its numbered attempt "
      "(its start pushed), then read the clock; a reservation outside the capture window is "
      "closed as `not sent` and no request is made; the transfer deadline is the time left after "
      "the reservation. Push the complete outcome, including raw bytes, status and timestamps, "
      "before waiting, proceeding to another sector or returning. On restart, reuse a verified "
      "answer. After a recorded failure, resume at the next attempt number with the remaining "
      "budget, original capture window and required wait. If an attempt was started and its "
      "outcome is missing, close it as `unfinished` (counted as used) and leave the sector "
      "unresolved without sending another request. The pushed history decides as for the count "
      "records: a record bound to anything else, out of order, torn, not equal to its pushed "
      "blob, or with a writer's lock left by a crash is never overwritten and never starts a "
      "fresh budget: a stop for the maintainer) and "
      "keeps the answer's raw text with "
      "URL, UTC times, status and SHA-256; every attempt, a failed one included, keeps the bytes "
      "it received as base64 with their SHA-256 (finding 4). `tap_get` reads within the transfer "
      f"deadline. It accepts bodies up to {r.TAP_BYTES_BOUND:,} bytes and retains up to "
      f"{r.TAP_BYTES_BOUND + 1:,} bytes per attempt to record overflow (Codex lock round 12, "
      "non-blocking), and refuses a "
      "declared Content-Length that is not ASCII digits or differs from the bytes received "
      "(Codex lock round 9, finding 2; leading zeros allowed, round 11, finding 5); the "
      f"body is whole only if `tap_release_of` parses it: exactly the header `{r.TAP_HEADER}` and "
      "one row, each ended by CRLF, two non-negative integers of ASCII digits (the rows `n` and "
      "the rows with a `t_obs_release`, `n_dated`, never above `n`) and, when `n_dated` is above "
      "zero, the earliest and latest `t_obs_release` as finite MJD (empty otherwise; a value "
      "that does not convert is no parse: finding 3). `release_of_record` re-derives the parse "
      "from the stored text, its SHA-256 and the locked URL, and checks the attempts (Codex lock "
      f"round 14, finding 2): 1 to {r.CAPTURE_ATTEMPTS}, the accepted one last (HTTP 200, no "
      "failure, its SHA-256 and completion the capture's), every earlier one failed, every start "
      "and completion inside the release cutoff's capture window (cutoff <= start <= completion <= "
      "window end, start before the window end), and each start at least "
      f"{r.CAPTURE_WAIT_S} s after the completion before it; a record that does not check leaves "
      "the sector unresolved. The answer must show rows, every one "
      "dated (`n_dated` equal to `n`), not fewer rows than the first `PUBLIC` count, and its "
      "earliest `t_obs_release` (MJD converted at 1858-11-17T00:00Z plus the days, read as UTC) "
      "strictly after the lock timestamp. That date is not compared with the counts' times (a "
      "nominal date can precede the first load: amendment 1, limit 3). The declared definition "
      f"(`runner19.RELEASE_EVIDENCE`): \"{r.RELEASE_EVIDENCE}\" Listed in the locked index: **not "
      "eligible**. No checked pre-lock zero: **unresolved** (Codex lock round 11, finding 3). "
      "The bracket's zero is the latest qualifying zero observation pushed before the public "
      "request (finding 1). A first public count without a consistent, timed "
      "pair or its witnesses, no qualifying zero before it, any checked count above zero (with or "
      "without the filter) that precedes a zero observation (visibility that is not monotonic), "
      "no public count by the cutoff, no checked release query or a failed supporting condition, "
      "and anything else missing or ambiguous: **unresolved** (not eligible). A zero observation "
      "that is not after the lock or has no push witness is no evidence. A release before the "
      "lock that is withdrawn before the post-lock zero count is not detected: a declared limit "
      "(AMENDPREP-V0519 item 2; amendment 1, limit 1). The eligibility step records each "
      "sector's state, the bracket (the last zero step and the first public step) and each count "
      "step's push time, and each sector's release query and earliest `t_obs_release`. No "
      "eligible sector "
      "leaves the check `INCONCLUSIVE`. A release note, the holdings page and the bulk script's "
      "Last-Modified are not eligibility evidence; the bulk script is captured by the frame step "
      "for the product lookup only.")  # fmt: skip
    w("")
    fx = fields["excerpts"]
    w(f"MAST's CAOM field page ({fields['url']}, read {fields['retrieved_utc']}, SHA-256 "
      f"`{fields['sha256']}`; `{CAOM_FIELDS}`) defines `dataRights`: \"{fx['dataRights']}\". The "
      "filter discriminates: on Sector 109 the zero-count record gives "
      f"{zq[(109, 'PUBLIC')]['count']} rows with `PUBLIC` and {zq[(109, 'any')]['count']} with no "
      "rights filter. Item (b) requires zero in both counts, so a non-public row also makes the "
      "sector not eligible.")  # fmt: skip
    w("")
    w("**Frame (pool rule §3; `step_frame`).** At the release cutoff, inside the capture window, "
      "after the eligibility is pushed: capture the target-lists index; for each eligible sector "
      "take the highest `v<n>` of `all_targets_S<sector>_v<n>.csv` linked (`runner19.list_versions`) "
      "and freeze its bytes (URL, version, UTC times, SHA-256) before any product is opened; read "
      "only its TICID column (`runner19.list_tics`); deduplicate to each TIC's earliest eligible "
      "sector and drop the excluded TICs (`harness19.build_frame`); then capture each eligible "
      "sector's bulk script. A list or a script that cannot be frozen or parsed, or exclusions "
      "that do not check, leave the frame unresolved and the check `INCONCLUSIVE`.")  # fmt: skip
    w("")
    w("**Product lookup and version priority (`runner19.lc_lookup`, `validate_lookup`).** From the "
      f"bulk script the frame step captures and keeps by SHA-256 (`{r.LC_SCRIPT_URL}`): a TIC's product is, "
      "among the 2-minute SPOC light-curve file names (`tess<13 digits>-s<4>-<16>-<4>-s_lc.fits`) "
      "that script lists for its TIC and its assigned sector, the greatest in ASCII order (the "
      "latest processing timestamp, then the greatest pipeline field); no other sector's product "
      "is substituted. The control lookup, before the walk: each sector's lookup names at least "
      f"{1 - r.LOOKUP_MISSING_MAX:.0%} of its assigned TICs, and every entry names its own TIC "
      "and assigned sector; otherwise the frame is unresolved. A TIC with no entry in the "
      "validated lookup is then a missing product (LOCKPREP item 1).")  # fmt: skip
    w("")
    w("## 5. The three exclusion lists (pool rule §4), frozen in the lock commit and hashed")
    w("")
    w("1. *Exposed TICs* (`lock/exclusions/exposed.json`, schema "
      f"`{r.EXPOSED_SCHEMA}`): the union of `lock/tools/exposed_tics.py` run on the lock commit's "
      "parent. Rules: JSON keys whose name contains a TIC word (`tic`, `tics`, `tic_id`, "
      "`exposed_tics`...); every integer of a list held under a pool key (`order`, `pool`, "
      "`DEV-H`, `DEV-T`, `admitted`, `walked`...); CSV columns named with a TIC word; whole "
      "`TIC <n>` tokens; the 16-digit TIC field of product names. Sources: every blob of the "
      "repository's history, and the off-repository areas by `--extra` (the Drive archive and "
      "`.cache/`). The records `exposed_tics.REQUIRED` names (v0.5.6 `exposed_tics`, v0.5.13 "
      "`order.DEV-H` and `order.DEV-T`, Manifest R's stars) must be read with their own fields "
      "and lie in the union, or the run fails. Every source that does not parse, every unread "
      "content, every traversal error, every listed area with no file and every `.fits` name "
      "without a TIC is a gap. **LOCKPREP item 4: each gap carries a disposition `{record: <a "
      "path in the lock commit>, record_sha256}` whose record is the gap's evidence: a JSON "
      f"object of schema `{r.GAP_SCHEMA}` naming the gap (`gap`, equal to the gap's `source`), "
      "its `kind` (`bounded`, the evidence of its bound, or `superset`, a conservative "
      "superset) and the TICs it excludes (`tics`). `step_frame` reads the record at the lock "
      "commit, checks its SHA-256 and excludes the TICs it names (round 4, finding 7: read from "
      "the authenticated record itself); a gap without such a record leaves the frame "
      "unresolved. A gap is never assumed harmless.** The runner checks the inventory's schema, "
      "that it ran on the lock commit's parent, and that its required records equal "
      "`exposed_tics.required_check` recomputed on the lock parent's files against the "
      "inventory's union, all read whole into it (`runner19.exposure_exclusions`); whether a "
      "bound is adequate is judged at the lock approval. Numbers under a pool key are taken "
      "whatever they are: over-inclusion only removes stars from the frame.")  # fmt: skip
    w("   **The disposition rules** (`build_lock.dispose`; any other gap stops the lock build): a "
      "file or blob that does not parse (JSON, JSONL lines): every run of digits in it, of any "
      "length and with JSON's digit escapes (`gap_superset.all_integers`, a superset of every "
      "integer any rule reads); a root's unread files (and the FITS files whose name gives a "
      "TIC, read by content too) and a binary history blob naming a TIC: `gap_superset`'s rules "
      "by format, a byte-order mark first (containers member by member; CSV through one reader "
      "over the whole stream; FITS headers and TIC-named table columns; NumPy arrays; pickles "
      "through a restricted unpickler; the population cases' metadata, their array sizes checked; "
      "PDF digits, Flate streams and hex strings; `.pyc`, git and pack indexes for tokens; PNG "
      "text chunks; git object stores, each read once, bundles and packs blob by blob; other "
      "bytes for `TIC <n>` tokens and product names); the Zenodo records: `zenodo_superset` on "
      "every file of every version; the lock build's own state folder: no TIC (it holds only "
      "this build's outputs). A secret-named file (key material or credentials, by name and "
      "folder) is never opened, hashed, extracted, requested from git or downloaded. Bytes that "
      "no rule reads are **residual** and must fall under a declared bound "
      "(`gap_superset.BOUNDS`, each with its reason and evidence); a bound marked structured "
      "(disk images, native code, images and fonts, installed package files, the v0.5.12 demo) "
      "is attached only by the reader that verified its condition, with that evidence, never from "
      "a name; a residual under no bound stops the lock build. `kind` is `superset` when nothing "
      "residual remains, else `bounded`.")  # fmt: skip
    w("   **Correction to the draft of `08b356c7`** (Codex lock round 19, finding 5): its bound "
      "`synthetic-population` left the v0.2.1 population cases (`.rpc`) unread, as synthetic; "
      "their metadata names the case's target and TIC "
      "(`docs/validation/v0.2.1/population-study.md`, amendment 1 b), so the bound was wrong. "
      "They are read now, and the bounds `synthetic-population` and `git-metadata` are gone. The "
      "earlier draft also read secret-named small text files in the content scan and requested "
      "secret-named git blobs; the names-only report of what it opened is in the stop report of "
      "block DN.")  # fmt: skip
    rt = exp["roots"]
    inv = exp["inventory"]
    dsp = exp["dispositions"]
    req = ", ".join(f"`{x['path'].rsplit('/', 1)[-1]}` {'.'.join(x['keys'])}: {x['tics']}"
                    for x in inv["required"])  # fmt: skip
    w(f"   **Draft** (exploratory; `{SCAN_DRAFT}`, written by `lock/tools/draft_inputs.py` at "
      f"`{exp['repository_head']}`; the lock build regenerates all of it on the lock commit's "
      f"parent): {inv['blobs_read']} history blobs read; required records read ({req}).")  # fmt: skip
    for rd, v in rt.items():
        t = v["totals"]
        excl = (
            f"; excluded (never walked): {', '.join(f'`{x}`' for x in v['excluded'])}"
            if v["excluded"]
            else ""
        )
        w(f"   - `{rd}`: {t['files']} files listed in {t['shards']} shards, {t['read_bytes']:,} "
          f"bytes read by the scan, {v['tics']} distinct TICs, {v['gaps']} gaps; shard wall "
          f"{t['shard_wall_s']} s, CPU {t['shard_cpu_s']} s; unread content read by "
          f"`gap_superset`: {v['superset']['files']} files, {v['superset']['tics']} TICs"
          f"{excl}.")  # fmt: skip
    w(f"   - The Zenodo records: {exp['zenodo']['records']} versions, {exp['zenodo']['files']} "
      f"files, {exp['zenodo']['tics']} TICs, {exp['zenodo']['unbound']} residual files under no "
      "bound.")  # fmt: skip
    w(f"   - Inventory: {inv['tics']} distinct TICs, {inv['gaps']} gaps, {inv['bytes']:,} bytes. "
      f"Dispositions: {dsp['records']} records, {len(dsp['undisposed'])} gaps without one; their "
      f"TICs {dsp['tics']} ({dsp['tics_not_in_inventory']} not in the inventory); the draft "
      f"excludes {exp['excluded_tics_draft']} distinct TICs in all.")  # fmt: skip
    w("")
    w("   | Gap | Gaps | `superset` | `bounded` | TICs |")
    w("   |---|---|---|---|---|")
    for k, v in dsp["by_kind_of_gap"].items():
        w(f"   | {k} | {v['gaps']} | {v['superset']} | {v['bounded']} | {v['tics']} |")
    bounds: dict[str, int] = {}
    for g in dsp["gaps"]:
        for b, n in g["bounds"].items():
            bounds[b] = bounds.get(b, 0) + n
    w("")
    w("   Residual files by declared bound (`gap_superset.BOUNDS`): "
      + "; ".join(f"`{b}` {n}" for b, n in sorted(bounds.items())) + ".")  # fmt: skip
    w("")
    w("   The declared bounds, each with its reason and evidence (whether each is adequate is the "
      "maintainer's judgement at the lock approval):")  # fmt: skip
    w("")
    w("   | Bound | Residual files | Reason | Evidence |")
    w("   |---|---|---|---|")
    for b in exp["bounds_declared"]:
        evd = b["evidence"] or "none beyond the reason (by format)"
        w(f"   | `{b['id']}` | {bounds.get(b['id'], 0)} | {b['bound']} | {evd} |")
    w(f"2. *TOIs* (`lock/exclusions/toi.json`): the full ExoFOP TOI table ({TOI_URL}, the URL the "
      "repository's `refute.packs.tess.discover.pilot.TOI_URL` uses), retrieved at the lock, dated "
      "and hashed, under ExoFOP's data use policy (`docs/sources/third-party-data-2026-11-06.md`). "
      "Every `TIC ID` must pass `harness19.canonical_tic`, or the lock build stops.")  # fmt: skip
    w(f"3. *TESS-EBs v1.0* (`lock/exclusions/ebs.json`): the catalogue of Sectors 1 to 26 that the "
      f"HLSP page ({EB_PAGE}) links, retrieved at the lock and hashed; only TIC numbers (`tess_id`, "
      "each through `harness19.canonical_tic`) are used (licence: "
      "`docs/plans/sources/v0.5.17-tess-ebs-licence-2026-12-02.md`). The page is served without a "
      f"declared length; its capture of {ebp['start_utc'][:10]} (`{EB_PAGE_REC}`, SHA-256 "
      f"`{ebp['sha256']}`) names the file `{EB_FILE}` in its text "
      f"({', '.join(f'`{x}`' for x in ebp['names_in_page'])}) while its one matching link is "
      f"{', '.join(f'`{x}`' for x in ebp['links_matching_eb_href'])}; the lock build takes the "
      "one link that `build_lock.EB_HREF` matches (zero or several stop), which must equal "
      "exactly the link that capture records, and the catalogue must be answered from that URL "
      "itself (no redirect). The TOI and EB tables are read strictly: exactly one identifier "
      "header, every row as wide as the header, every value a TIC; any other table stops the "
      "lock build.")  # fmt: skip
    w("")
    w("Before the lock nothing of the TOI table or TESS-EBs is fetched; the draft above is the "
      "project's own. Every list is taken whole: over-inclusion only removes stars from the frame "
      "(the scan reads the project's earlier frames, target lists and copies of the TOI and EB "
      "tables as exposure).")  # fmt: skip
    w("")
    w("## 5a. The limits label (pool rule amendment 1 §4; PREPLOCK-V0519 item 2 (c))")
    w("")
    w("Every later result that uses a panel admitted under pool rule amendment 1 carries this "
      "label, literally:")  # fmt: skip
    w("")
    w(f"> {LIMITS_LABEL}")
    w("")
    w(f"It names the six limits of `{POOL_AM}` §4 by number: 1, monotonic visibility and true zero "
      "answers are assumed, not shown; 2, \"public\" is the API's view; 3, the counts are not "
      "compared with `t_obs_release`; 4, a release after the lock can be lost; 5, resolution is "
      "the bracket's width; 6, before (b) only the pre-lock zero is known. The label relaxes no "
      "target and changes no verdict.")  # fmt: skip
    w("")
    w("Codex lock round 19 (`docs/validation/v0.5.19/codex-lock/answer-r19.md`, non-blocking, "
      "class (d)) proposed a longer wording instead; the choice is the maintainer's at the lock "
      "approval:")  # fmt: skip
    w("")
    w(f"> {codex_label()}")
    w("")
    w("## 6. L4, the runner (`docs/validation/v0.5.19/tools/runner19.py`, schema "
      f"`{r.SCHEMA}`)")  # fmt: skip
    w("")
    w("- **A position is consumed (class `None`) only on positive evidence that the product itself "
      "is bad (LOCKPREP item 1):** no entry for the TIC in the validated lookup of its sector "
      "(missing product); a complete HTTP 200 response (a declared Content-Length equal to the "
      "bytes received) that starts with the FITS `SIMPLE  =` card, whose bytes are kept under "
      "their SHA-256, and that fails the locked product validation (`runner19.product_failure`: "
      "not a readable FITS file; a `CHECKSUM` or `DATASUM` that does not verify; no light-curve "
      f"table with {', '.join(r.LC_COLUMNS)}; a primary header whose `TICID` and `SECTOR` are "
      "not the assigned TIC and sector) (unreadable product); an unusable curve or an undefined "
      "or nonfinite A (`harness19.classify_curve`). Only the FITS reader's `OSError` and "
      "`VerifyError` name a product defect; any other exception of the validator is a runner "
      "defect (round 4, finding 2).")  # fmt: skip
    w("- **Everything else is a `WalkStop` and consumes nothing:** any status other than 200, a "
      "timeout, a partial body or one without a declared length, a body above the bound, an "
      "error, an HTML page or any complete 200 that does not start as FITS, on every one of the "
      f"{r.FETCH_ATTEMPTS} attempts; a cache integrity failure; any exception of the curve read "
      "or the classification (a runner defect); a cap; the batch end; the walk cutoff, checked "
      "before every transfer and every wait and again after the read with the one clock reading "
      f"that dates the position; and the {r.FAILURE_STREAK_STOP}th consecutive product failure (a "
      "diagnostic). Every stop is journaled with its attempts, bytes, CPU and the SHA-256 of any "
      f"bytes received. After {r.STOPS_PER_TIC} stops at one position the walk stops for the "
      "maintainer (the locked retry limit).")  # fmt: skip
    w(f"- **The walk journal** (`{r.RUN_DOC_REL}/{r.WALK_JOURNAL}`): hash-chained (each record "
      "carries the SHA-256 of the previous line), one exclusive writer (a lock file created "
      "exclusively, never recovered by code), a header binding the seed, the committed order, the "
      "assignment, the lookup, the bitmask and the cutoff. Before each read a `begin` record "
      "carries the reservation; its outcome (`position` or `stop`) the actual use "
      "(`journal_usage`); the transitions are checked whole (`check_walk_journal`). A resumed "
      "walk replays journaled positions without reading again and refuses a journal that is torn, "
      "unchained, of another header, out of order, or with a position at or after the cutoff. "
      "**LOCKPREP item 3:** the journal is committed and pushed after every batch (a pause, a "
      "stop or the finished walk), and before a batch it must be absent and never committed, or "
      "equal to its last pushed record (`Run.journal_state`); lost or rolled-back state is a "
      "`WalkStop` for the maintainer. The finished walk is written once in the journal and as the "
      "`walk` step, and is re-derived from the pushed journal alone before the panel "
      "(`replay_walk`).")  # fmt: skip
    w("- **The panel** (`freeze_panel`, `step_panel`): every admitted TIC, quiet then active in walk "
      "order, with the product bytes the walk classified (by SHA-256; L5) and "
      "`harness19.size_star`'s 20 slots; bound to the replayed walk's admissions and the walk "
      "journal's last SHA-256; each star's sizing CPU checked before it (ELIG-V0519 item 3) and "
      "the total recorded. A sizing stop on the cap is written as the panel step with no panel, "
      "its reason and the CPU spent (round 5, finding 7): a terminal stop, no measurement. A panel "
      "step that exists, was committed or is in `origin/main` refuses any second sizing before "
      "it runs (round 6, finding 4).")  # fmt: skip
    w(f"- **The claim and the launch** (`claim_of`): `{r.RUN_DOC_REL}/claim.yaml`, committed in a "
      "later commit than the panel and descending from it, a YAML mapping with `measurement_id` "
      f"(`{h.MEASUREMENT_ID}`), `lock_commit`, `panel_sha256` (the committed panel's) and "
      "`authorization`: the URL of the maintainer's launch approval, whose first line is exactly "
      "`LAUNCH-V0519 <panel SHA-256>` (verified through the API, LOCKPREP item 4).")  # fmt: skip
    w("- **The measurement: one attempt (LOCKPREP item 3; `step_measure`, `score_panel`).** "
      "Preflight, writing nothing: no start record exists, was ever committed locally or is in "
      "`origin/main`, and no measurement journal exists; the pins; a panel; its stars, in order, "
      "are the replayed walk's admissions with their position records' class, TIC, sector, file, "
      "product SHA-256 and A (`panel_identity`), and the panel is bound to that walk and its "
      "journal (round 4, finding 5); the claim and the launch approval; every product in the "
      "cache by SHA-256; and, last, before the phase deadline (round 4, finding 6; round 5, "
      "finding 5). Then the measurement journal's header (the panel's "
      f"SHA-256 and the lock commit) and the start record `{r.RUN_DOC_REL}/measure-start.json` "
      "(the lock commit, the panel's SHA-256, the claim with its verified approval, the header's "
      "SHA-256) are committed and pushed **before the first scorer call**; the start record's "
      f"push run witnesses the start: it is read (up to {r.WITNESS_ATTEMPTS} times, "
      f"{r.WITNESS_WAIT_S} s apart) and scoring begins only if its `created_at` is before the "
      "phase deadline; otherwise the journal is closed at once, unscored, `start witness "
      "unavailable` (never read) or `start witness late` (at or after the deadline), and that "
      "closure is committed and pushed (round 6, finding 3; `interrupted`). Scoring then runs "
      "once, in one batch, attended, on the "
      "maintainer's machine: quiet stars first; per star the CPU check (ELIG-V0519 item 3), the "
      "product read by "
      "SHA-256, a `start` record, then its `rows` (with `metrics.v` of each F1 call, L7), or a "
      "`refused` or `failed` record. The journal ends with exactly one `closed` record whose "
      f"reason is one of {', '.join(f'`{x}`' for x in r.CLOSE_REASONS)} (LOCKPREP item 4), and "
      "is committed and pushed. A pushed start record forbids any second start; a writer lock "
      "is never recovered by code; no row is ever rescored.")  # fmt: skip
    w("- **The measurement's state** (`measurement_state`; scope: the panel, every admitted star, "
      "locked): `not run` if no start record is in `origin/main` (the pushed history decides, "
      "not the local file; round 4, finding 4; a start committed locally but not pushed is a stop "
      "for the maintainer, round 5, finding 4, and so is a measurement journal committed but not "
      "pushed, such as a closure whose push failed: the journal's last commit must be the one in "
      "`origin/main`, checked first, EVID-V0519 item 3); `complete` if the pushed journal (the "
      "blob of its last pushed commit, not the working file, which is recorded as `same`, "
      "`differs` or `missing`), beginning with the started header, is verified (`verified_records`: each TIC "
      "a panel member started at most once, rows or a refusal only after its start, the 40 "
      "distinct planned rows, one enumerated closure, last), closed `done`, every admitted "
      "star has its rows, and the working journal is `same`; `interrupted` otherwise (the batch "
      "did not complete, another closure, a pushed journal or start record that cannot be read "
      "or verified, or a working journal `missing` or `differs`: lost local state, Codex lock "
      "round 8, finding 4; the results then record the problem, and keep the pushed rows, the "
      "closure and the journal's hash as evidence): the check is then "
      "`INCONCLUSIVE`.")  # fmt: skip
    w("- **The decision** (`final_decision`, `step_results`): every admitted TIC is passed to "
      "`harness19.decide` with empty rows where it has none; no finished walk gives "
      "`decide(None, ...)` with the upstream causes. `step_results` runs only from a terminal "
      "state: a pushed start record (complete or interrupted); no eligible sector or an "
      "unresolved frame; the release cutoff's steps not written by the end of their window; the "
      "panel's sizing stopped on a cap; or, with no "
      "start record, the phase deadline passed or the maintainer's `ABANDON-V0519 <lock commit>` "
      "decision (verified through the API). After a start it checks, in this order (EVID-V0519 "
      "item 3): the measurement journal's last commit is the one pushed (otherwise a stop); the "
      "pushed journal is read and verified; only then is the start record's push run looked up, "
      "and if it cannot be read while the journal holds a scored star the results are refused (run "
      "again; a lasting failure is a stop), otherwise it is recorded as missing with its problem. "
      "It binds the claim, the start record's push run and "
      "both journals' last SHA-256, records the measurement journal's closure reason, and, after "
      "a sizing stop, the panel step's commit, SHA-256 and CPU; once it exists no step runs.")  # fmt: skip
    w("- **The drivers** (`python runner19.py <step>`): `lock-record` (with the first count), "
      "`count`, `eligibility`, `frame`, `order`, `walk`, `panel`, `measure`, `results`, run "
      "attended at the registered stops "
      f"(LOCKPREP item 4). Each step is written once under `{r.RUN_DOC_REL}/`, bound by SHA-256 to "
      "its predecessor, and committed through `scripts/commit_checked.py` with the trailer "
      "`CI: order-proof` and pushed before the next step runs (`git_publish`); each reads only "
      "predecessors committed, unchanged and an ancestor of `origin/main` "
      "(`runner19.git_evidence`); the locked files are read from the lock commit and checked "
      "against the lock record. At launch every step after the lock record checks that "
      "`runner19.py`, `harness19.py` and `exposed_tics.py` are the files pinned at the lock (round "
      "5, finding 6) and that the working "
      "tree's code hash equals the lock tree's (`Run.lock`; otherwise `TAMPERED`). The "
      "measurement's scorer is `screen_d5.f1_c5` at the locked code hash.")  # fmt: skip
    w("")
    w("## 7. The seed (derivation only; not computed)")
    w("")
    w("The seed is the lowercase SHA-256 hex digest of the UTF-8 lowercase lock commit ID "
      "(`harness19.pool_seed`), recorded in the lock record and pushed after the lock commit and "
      "before any TIC is ranked; the order sorts by SHA-256 of `<seed>/<TIC>`, ties by numeric TIC "
      "(`harness19.walk_order`); each slot's PCG64 seed is the first 16 hex digits of "
      f"SHA-256(`<seed>/{h.MEASUREMENT_ID}/<TIC>/<slot>`) (`harness19.slot_seed`).")  # fmt: skip
    w("")
    w("## 8. The cutoffs and their evidence")
    w("")
    w(f"**The pre-lock zero count (LOCKPREP item 2; ELIG-V0519 item 1 (a)).** `{ZERO}` (SHA-256 `{sha(ZERO)}`), written by "
      f"`lock/tools/caom_zero_count.py` ({zero['started_utc']} to {zero['finished_utc']}; one "
      "integer per query, no identifier; the script was reformatted by ruff after the query, "
      "format only). SPOC 2-minute timeseries, `PUBLIC` and with no rights filter: "
      + "; ".join(f"S{s} {zq[(s, 'PUBLIC')]['count']} and {zq[(s, 'any')]['count']} (completed "
                  f"{zq[(s, 'PUBLIC')]['completed_utc']} and {zq[(s, 'any')]['completed_utc']}, "
                  f"HTTP {zq[(s, 'PUBLIC')]['status']} and {zq[(s, 'any')]['status']})"
                  for s in (109, 110, 111))
      + ". `runner19.zero_count_ok` checks the record for Sectors "
      + " and ".join(str(s) for s in r.SECTOR_PRIORITY) + " (its re-derived counts are zero).")  # fmt: skip
    w("")
    w(f"Sources record `{EVIDENCE}` (SHA-256 `{sha(EVIDENCE)}`), read "
      f"{ev['started_utc']} to {ev['finished_utc']}, sector-level metadata only:")  # fmt: skip
    w("")
    w(f"- MAST release-note index ({drn['url']}, SHA-256 `{drn['sha256']}`): latest row "
      f"DRN {drn['rows'][0]['drn']} Sector {drn['rows'][0]['sector']}; "
      f"\"{drn['last_modified_line']}\".")  # fmt: skip
    w(f"- MAST holdings page ({ev['mast_holdings_page']['url']}, SHA-256 "
      f"`{ev['mast_holdings_page']['sha256']}`): "
      + "; ".join(f"\"{s}\"" for s in ev["mast_holdings_page"]["statements"])
      + ". It gives an expected start of non-FFI ingest for Sector 109 and early FFI dates for "
      "Sector 110; it gives no Sector 110 SPOC 2-minute release date.")  # fmt: skip
    w(f"- TSSC sector table ({ev['tssc_sector_table']['url']}, SHA-256 "
      f"`{ev['tssc_sector_table']['sha256']}`; the TSSC's schedule, not MAST's ingest): "
      + "; ".join(f"S{s} {tssc[str(s)][-1]['start']} to {tssc[str(s)][-1]['stop']}"
                  for s in (108, 109, 110, 111, 112) if str(s) in tssc) + ".")  # fmt: skip
    w("- Bulk scripts by HEAD and CAOM counts of public SPOC 2-minute timeseries (context for the "
      "cutoffs only; no eligibility evidence): "
      + "; ".join(f"S{s}: HTTP {heads[str(s)]['status']}"
                  + (f", Last-Modified {heads[str(s)]['last_modified']}"
                     if heads[str(s)].get("last_modified") else "")
                  + (f", CAOM {caom[str(s)]['count']}" if str(s) in caom else "")
                  for s in (107, 108, 109, 110, 111, 112)) + ".")  # fmt: skip
    w(f"- Historical only (revision 3's `t_obs_release` proxy, no longer used): `{CAOM_CHECK}` "
      f"(SHA-256 `{sha(CAOM_CHECK)}`): "
      + "; ".join(f"S{c['sector']} with `t_obs_release` in [{c['mjd_min']:g}, {c['mjd_max']:g}]: "
                  f"{c['count']}" for c in chk["counts"])
      + f"; `{CAOM_CHECK2}` (SHA-256 `{sha(CAOM_CHECK2)}`; lock {chk2['lock_utc']}, cutoff "
      f"{chk2['cutoff_utc']}): "
      + "; ".join(f"S{c['sector']} {c['query']}: {c['count']}" for c in chk2["counts"])
      + ".")  # fmt: skip
    w("")
    dre = json.loads((ROOT / DRN_EV).read_text(encoding="utf-8"))
    hist = dre["holdings_history"]
    hrows = [(x["version"], x["published"], re.search(r"(?i)(?:TICA )?(?:Added |Sector ).*", x["comment"]).group(0))
             for x in hist["parsed"]["sector_107_108"]]  # fmt: skip
    tap, fp, oc = tob["tap"], tob["caom_fields_page"], tob["obscore_rec_1_1"]

    def csv_rows(key: str) -> list[list[str]]:
        lines = tap[key]["csv"].split("\r\n")
        return [ln.split(",") for ln in lines[1:] if ln]

    named = csv_rows("columns_named")
    obs_cols = [x[0] for x in csv_rows("obscore_columns")]
    plane = {x[0]: x[1] for x in csv_rows("plane_release_columns")}
    tobs_desc = sorted({x[2] for x in named if x[1] == "t_obs_release"})
    tobs_tables = sorted(x[0] for x in named if x[1] == "t_obs_release")
    assert "obs_release_date" not in obs_cols and "data_rights" not in obs_cols
    paras = {p["index"]: p["text"] for p in oc["paragraphs"]}
    rel_para = next(
        t for t in paras.values() if t.startswith("It specifies the date of public release")
    )
    rights_para = next(t for t in paras.values() if "Possible values are: public, secure" in t)
    w(f"**MAST's release date `t_obs_release` (SOURCE-V0519 item 1, answered NO by Codex lock "
      f"round 9; now the supporting condition of section 4).** `{TOBS_EV}` (SHA-256 "
      f"`{sha(TOBS_EV)}`), written by "
      f"`lock/tools/tobs_evidence.py` ({tob['started_utc']} to {tob['finished_utc']}; schemas, "
      "documentation and aggregate counts only; each fetch with URL, UTC times, status and "
      "SHA-256):")  # fmt: skip
    w("")
    w(f"- MAST's CAOM TAP schema (`TAP_SCHEMA.columns`, {r.TAP_URL}): `t_obs_release` is a "
      f"column of {', '.join(f'`{t}`' for t in tobs_tables)} only, described "
      + " / ".join(f"\"{d}\"" for d in tobs_desc)
      + f" (UCD `time.release;meta.dataset`, unit `d`). MAST's `ivoa.obscore` table has "
      f"{len(obs_cols)} columns, and **neither `obs_release_date` nor `data_rights`** among them. "
      f"`dbo.caomplane` (the product planes): `datarelease` \"{plane['datarelease']}\", "
      f"`metarelease` \"{plane['metarelease']}\", `recordcreated` \"{plane['recordcreated']}\". "
      f"Answers' SHA-256: `{tap['columns_named']['sha256']}`, `{tap['obscore_columns']['sha256']}`, "
      f"`{tap['plane_release_columns']['sha256']}`.")  # fmt: skip
    w(f"- MAST's CAOM field page ({fp['url']}, HTTP {fp['status']}, SHA-256 `{fp['sha256']}`): "
      + "; ".join(f"\"{x}\"" for x in fp["rows"] if x.startswith(("t_obs_release", "dataRights")))
      + ".")  # fmt: skip
    w(f"- IVOA ObsCore 1.1 Recommendation ({oc['url']}, HTTP {oc['status']}, SHA-256 "
      f"`{oc['sha256']}`, Last-Modified `{oc['last_modified']}`; {oc['paragraph_count']:,} "
      f"paragraphs): on `obs_release_date`, \"{rel_para}\" On `data_rights`, \"{rights_para}\"")  # fmt: skip
    for s in ("107", "108"):
        q = tob["runner_release_query"][s]
        rows_r = csv_rows(f"s{s}_release")
        rows_p = csv_rows(f"s{s}_planes")
        cnt = tob["counts"][s]
        w(f"- Control, Sector {s} (released before this block): the runner's own query "
          f"(`tap_release_query`, by `tap_get`) gave HTTP {q['status']}, SHA-256 `{q['sha256']}`, "
          f"`n` {q['release']['n']}, `n_dated` {q['release']['n_dated']}, earliest "
          f"`t_obs_release` {q['release']['first_mjd']:g} = {q['first_release_utc']}; by value: "
          + "; ".join(f"{x[0]} {x[1]} {x[2]} rows" for x in rows_r)
          + "; the planes: "
          + "; ".join(f"`datarelease` {x[0]}, `metarelease` {x[1]}, {x[3]} planes, "
                      f"`recordcreated` {x[4]} to {x[5]}" for x in rows_p)
          + f" (dates without a time zone). Counts at the capture (`PUBLIC`, no rights filter): "
          f"{cnt[0]['count'] if cnt[0]['count'] is not None else 'failed (' + str(cnt[0]['why']) + ')'}"
          f" and {cnt[1]['count']}.")  # fmt: skip
    w(f"- The holdings history ({hist['url']}, SHA-256 `{hist['sha256']}`; `{DRN_EV}`, block DI): "
      + "; ".join(f"v{v}, {d}, \"{c}\"" for v, d, c in hrows)
      + ". No v0.5.19 record holds a Sector 108 count made before 2026-12-03 (the counts on "
      "record were made on 2026-12-03 and later), so no recorded count brackets its release.")  # fmt: skip
    w("")
    w(f"Block DI's release-note record (`{DRN_EV}`, SHA-256 `{sha(DRN_EV)}`, and "
      f"`lock/tools/drn_evidence.py`, SHA-256 `{sha(TOOLS + '/drn_evidence.py')}`) is history: it "
      "ran against revision 8 of the runner, whose release-note code revision 9 removed "
      "(section 1c), and it is no longer hashed by the lock.")  # fmt: skip
    w("")
    w(f"Release lag (the bulk script's Last-Modified minus the sector's stop, in calendar days) over "
      f"the {len(lags)} sectors selected below; the largest is {lag_max} days (Sector "
      f"{', '.join(str(s) for s in lag_at)}):")  # fmt: skip
    w("")
    w("| Sector | Stop | Script Last-Modified | Lag (days) |")
    w("|---|---|---|---|")
    for x in lags:
        w(f"| {x['sector']} | {x['stop']} | {x['lc_script_last_modified']} | {x['lag_days']} |")
    w("")
    stop = {s: dt.date.fromisoformat(tssc[str(s)][-1]["stop"]) for s in (110, 111)}
    rel = r.parse_utc(r.RELEASE_CUTOFF_UTC).date()
    walk = r.parse_utc(r.WALK_CUTOFF_UTC).date()
    m111, m110 = (rel - stop[111]).days, (rel - stop[110]).days
    assert r.parse_utc(r.PHASE_DEADLINE_UTC).date() - walk == dt.timedelta(days=7)
    assert all(x in eitems[2] for x in (r.RELEASE_CUTOFF_UTC, r.WALK_CUTOFF_UTC,
                                        r.PHASE_DEADLINE_UTC, "S110", "S111"))  # fmt: skip
    w("**The sectors and cutoffs (ELIG-V0519 item 2).** Sector 109 is not in the priority: the "
      f"zero count lists {zq[(109, 'PUBLIC')]['count']} public SPOC 2-minute timeseries for it "
      f"before the lock. Sectors 110 (stop {stop[110]}) and 111 (stop {stop[111]}) both count "
      f"zero. The release cutoff `{r.RELEASE_CUTOFF_UTC}` is Sector 111's stop plus {m111} "
      f"calendar days, above the largest lag of the selected sectors ({lag_max} days), and Sector "
      f"110's stop plus {m110} days; the walk-completion cutoff `{r.WALK_CUTOFF_UTC}` leaves "
      f"{(walk - rel).days} days for the registered captures, frame, order and walk; the phase "
      f"deadline `{r.PHASE_DEADLINE_UTC}` (LOCKPREP item 6) is the walk cutoff plus 7 days. A "
      "sector is eligible only by the post-lock counts (section 4); eligible sectors enter the "
      "frame in ascending priority. Neither date establishes eligibility or a filled quiet "
      "quota.")  # fmt: skip
    w("")
    w("## 9. Pre-registration text (L5 to L8)")
    w("")
    w("- **L5, the scope in use.** \"Quiet\" is a finite A < 1.5 from `s3_screen.activity` on the "
      "same read of the same sector product that F1 scores, with an empty transit mask "
      "(`freeze_panel` and `score_panel` read the walk's bytes by SHA-256).")  # fmt: skip
    w("- **L6, the wording of a pass.** A pass is reported as \"passes the v0.5.17 gates\", never "
      "as \"null rate below 1 %\". The report gives the quiet class's null count over its "
      "**assessed** null rows (the denominator: rejected + accepted, at most 2,000, stated as "
      "counted), its two-sided 95 % Wilson score interval, a two-sided 95 % star-cluster "
      "interval (the ratio estimator p = Σr/Σn over the admitted quiet stars, with the "
      "cluster-robust variance k/(k−1) · Σ(r_i − p·n_i)² / (Σn)², k stars, normal quantile 1.96, "
      "clipped to [0, 1]), and whether the count is at most 11. These are descriptive; the gate "
      "is the count against c_N.")  # fmt: skip
    w("- **L7, limits and descriptive reports.** The claim carries \"red gate weak: at least 61 "
      "of 2,000 at 2 σ_ref; sensitivity to realistic odd–even differences not established\". The "
      "report gives, descriptively, the distribution of σ_ref over sqrt(1/W_odd + 1/W_even) (no "
      "F1 output) and, after the gates are counted, of sqrt(V)/σ_ref, from `metrics.v` saved with "
      "each F1 call and the frozen σ_ref (`runner19.v_ratios`; no rescoring). **`metrics.v` is "
      "saved for completed stars only (a `rows` record); the F1 calls of a star refused or failed "
      "mid-way keep no `v`, and the descriptive distribution covers completed stars only.** "
      "Also: the reading of σ_ref, and b at about twice Manifest R's as-run common depth; a < 1 "
      "as the expected direction wherever σ_r² > 0 (then the red gate's bound against R1 does "
      "not hold); the gates' ideal uses the true variance, correction 5 an estimate; the measured "
      "scope: single-sector SPOC 2-minute products, 2.5-hour box, periods 1 to 6 days, AM2, bands "
      "12.5 and 22.5 only, stars with no TOI and not in TESS-EBs v1.0.")  # fmt: skip
    w("- **L8, the scorer.** `refute.packs.tess.screen_d5.f1_c5` at the locked code hash; rows "
      "whose reason starts with \"self-check:\" are reported apart (`runner19.self_check_rows`).")  # fmt: skip
    w("")
    w("## 10. Still open before the lock")
    w("")
    w("For the maintainer at the lock approval; none is decided here:")
    w("")
    w("The sectors and cutoffs are set by ELIG-V0519 item 2. A qualifying post-lock zero supplies "
      "the bracket's lower boundary (section 4). Using it to rule out earlier visibility assumes "
      "monotonic visibility, as declared in pool rule amendment 1 §4.1; the first post-lock count "
      "alone does not cover the interval from the pre-lock zero to the lock (Codex lock round 7, "
      "Q4).")  # fmt: skip
    w("")
    w("1. **Adoption of pool rule amendment 1 and charter amendment 1 (AMENDPREP-V0519; section "
      "1e).** Section 4's eligibility is amendment 1's §3: the witnessed bracket dates the "
      "release, with `t_obs_release` strictly after the lock push as a required supporting "
      "condition (Codex lock round 9 answered SOURCE-V0519 item 1 NO, so SOURCE-V0519 item 2 "
      "applies). Both are adopted and approved: ADOPT2-V0519 items 1 and 2 (section 1g), citing "
      "the SHA-256 this draft computes. Nothing is left to decide here.")  # fmt: skip
    w("2. **Runner findings of Codex lock round 12 (budget round 17).** (a) `read_body` read count "
      "responses with `read1`, which can reach EOF before a declared length (a regression of the "
      "fix of round 11's finding 4); (b) `tap_get` read an HTTP error's body with one read, so a "
      "read that timed out after a prefix without `.partial` lost it. Both are fixed in revision "
      "11 under APPLY-V0519 item 5 (section 1f), with the N6 retry; Codex lock rounds 13 to 15 "
      "(budget rounds 18 to 20) review them "
      "(`docs/validation/v0.5.19/codex-lock/README.md`).")  # fmt: skip
    w("3. **Exposure gaps (PREPLOCK-V0519 item 2 (a) and (b); section 1h).** The Drive archive and "
      "`.cache/` are now read by content (section 5), and every gap of the draft has a "
      f"disposition record (schema `{r.GAP_SCHEMA}`): {len(dsp['undisposed'])} gaps without one. "
      "At the lock approval the maintainer decides, each on its own: (a) E10 of Codex lock round "
      f"19: the lock inputs ({inv['bytes']:,} bytes of inventory and the disposition records, "
      "section 5) enter git above the 5 MB rule for raw outputs, because `runner19` reads them "
      "from the lock commit (moving them needs a runner change); an explicit exception, or not; "
      "(b) whether the verified bounds are enough: image pixels and native machine code are not "
      "read (their strings and text chunks are); package files rest on the installed RECORD and "
      "a tracked `uv.lock` pin, not on the wheel fetched again; (c) the path bounds of the v0.3 "
      "ML reproductions and the v0.5.2 plasmode shards (by archive path and producer, not by "
      "content); (d) the secret-named files, never opened, so whether one holds a TIC is not "
      "known (Codex lock round 19, E12); (e) the label of section 5a. The lock build applies the "
      "same rules and stops on a gap or a residual they do not cover.")  # fmt: skip
    w("4. **At the lock** (`lock/tools/build_lock.py`, run after the maintainer's approval on the "
      "approved commit, which becomes the lock commit's parent): (1) preflight: `HEAD` is the "
      "approved commit and `origin/main`, the tree is clean, no lock input exists, the state "
      "folder is the build's own (`.cache/v0519-lockbuild*`, new or a resume of this parent); "
      "(2) the content scan of the Drive archive and `.cache/` (its own state folder excluded "
      "and disposed; a resumed shard checked against its folder as it is now) and "
      "`exposed_tics.main` on `HEAD`; (3) one disposition record per gap, under "
      "`lock/dispositions/`, staged; (4) the DRN index, the target-lists index, the ExoFOP TOI "
      "table, the HLSP page and the TESS-EBs v1.0 catalogue (the recorded link, no redirect), "
      "each retrieved twice and byte-identical, HTTP 200, a declared length (when given) equal to "
      "the bytes, a page closed by `</html>`, the tables read strictly; (5) every file staged and "
      "checked (stored by git unchanged, `runner19.drn_sectors`, `runner19.exposure_exclusions` "
      "and the TOI and EB lists on the staged bytes), then `origin/main` fetched and the preflight "
      "repeated, and only then written and read back; a build record lists every SHA-256 and "
      "retrieval; `build_lock.py verify --lock-commit <sha>` checks the lock commit's parent and "
      "bytes. Any difference stops it with nothing written. The limits label is section 5a. Then "
      "`scripts/ci_evidence.py <sha> --level full` on the lock commit's parent, as before.")  # fmt: skip
    w("5. **Right after the lock push:** `runner19.py lock-record --lock-commit <sha>` writes the "
      "lock record and the first post-lock count (`count-001`), each committed and pushed, before "
      "anything else.")  # fmt: skip
    w("6. **Runner findings of Codex lock round 15 (budget round 20), applied in revision 12 "
      "(ADOPT2-V0519 item 4; section 1g).** The round found the three amendment texts sound "
      "(`TEXTS: SOUND`) and the runner not ready (`RUNNER: NOT_READY`): (a) a lost, emptied or "
      "rolled-back local attempt ledger reset N6 finality: the attempt records are now files in "
      "the repository, pushed to origin after every record, and the pushed history decides; "
      "(b) the reservation write sat between the clock check and the dispatch: each attempt is "
      "now reserved, then the clock is read, then the request is sent, and a reservation outside "
      "its window is closed as `not sent`; (c) an unfinished count query could be skipped while a "
      "later round supplied the bracket: it is now closed as `unfinished`, counted as used, its "
      "sector is no longer polled and is unresolved; and, non-blocking, `chain_of` refuses a "
      "JSON scalar line as a `JournalError`. Codex's exact texts are in "
      "`docs/validation/v0.5.19/codex-lock/answer-r15.md`. Codex lock rounds 16 and 17 (budget "
      "rounds 21 and 22) found six more runner findings, all applied (section 1g); round 18 "
      "(budget round 23) answered `APPROVABLE`, `TEXTS: SOUND`, `RUNNER: READY`, with no "
      "blocking finding (`docs/validation/v0.5.19/codex-lock/answer-r18.md`). What remains is "
      "the maintainer's lock approval (charter §6.4) and item 4.")  # fmt: skip
    w("")
    out = "\n".join(o)
    assert l1 in out and l2 in out and all(items[n] in out for n in (1, 2, 3, 4, 6))
    assert all(eitems[n] in out for n in (1, 2, 3, 4))
    assert all(vitems[n] in out for n in (1, 2, 3))
    assert all(aitems[n] in out for n in (1, 2, 3, 4, 5))
    assert all(pitems[n] in out for n in (1, 2, 3, 4, 5, 6))
    assert all(ditems[n] in out for n in (1, 2, 3, 4))
    assert all(qitems[n] in out for n in (1, 2, 3)) and LIMITS_LABEL in out
    path = LOCK / "protocol-draft.md"
    path.write_text(out, encoding="utf-8", newline="\n")
    print("protocol-draft.md", hashlib.sha256(out.encode("utf-8")).hexdigest(), len(out.encode()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
