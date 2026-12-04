"""v0.5.19 block DJ (#218, #224; SOURCE-V0519, #218 comment 7398690642, item 1): the evidence
Codex reads to judge whether MAST's ``t_obs_release`` (said to be the IVOA ObsCore
``obs_release_date``) is the date a product became publicly available at MAST.

Read here, and nothing else (schemas, documentation and aggregate counts; no light curve, target
list, product or per-target row): MAST's CAOM field documentation page; MAST's CAOM TAP service
schema (``TAP_SCHEMA.columns``: every column named ``t_obs_release``, ``obs_release_date``,
``datarights`` or ``data_rights``; the columns of ``ivoa.obscore``; the release and record-time
columns of ``dbo.caomplane``); the IVOA ObsCore 1.1 Recommendation (its paragraphs that name
``obs_release_date`` or ``data_rights``); and, as the control, for the SPOC 2-minute timeseries of
Sectors 107 and 108 (already released and exposed), aggregates only: the distinct
``t_obs_release`` and ``datarights`` values with their row counts, the distinct plane
``datarelease`` and ``metarelease`` values with the first and last ``recordcreated`` ("timestamp of
first load into database"), the runner's own release query (``runner19.tap_release_query``,
fetched by ``runner19.tap_get`` and parsed by ``runner19.tap_release_of``, as the runner would at
the cutoff), and the two locked count queries (``runner19.caom_query``). Each
fetch keeps the URL, the UTC times before and after (full precision), the status, the bytes' size
and SHA-256; the bytes are kept under ``.cache/v0519dj/evidence/`` by SHA-256 (not committed); a
TAP answer (a few hundred bytes of CSV) is also stored as text. The maintainer's SOURCE-V0519
comment is stored as an approval record. Labels: ``exploratory``, ``method_status:
not_validated``.

    python tobs_evidence.py <sources dir> <cache dir>
"""
# ruff: noqa: E501

from __future__ import annotations

import hashlib
import html
import io
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import runner19 as r  # noqa: E402

SECTORS = (107, 108)
FIELDS = "https://mast.stsci.edu/api/v0/_c_a_o_mfields.html"
TAP = "https://mast.stsci.edu/vo-tap/api/v0.1/caom/sync"
OBSCORE = "https://ivoa.net/documents/ObsCore/20170509/REC-ObsCore-v1.1-20170509.docx"
SOURCE = "https://api.github.com/repos/klucilla/refute/issues/comments/7398690642"
BOUND = 64_000_000
SPOC2 = ("o.obs_collection='TESS' AND o.provenance_name='SPOC' AND o.dataproduct_type='timeseries' "
         "AND o.t_exptime BETWEEN 119 AND 121 AND o.sequence_number={s}")  # fmt: skip
QUERIES = {
    "columns_named": "SELECT table_name, column_name, description, ucd, unit, datatype FROM TAP_SCHEMA.columns WHERE column_name IN ('t_obs_release','obs_release_date','datarights','data_rights') ORDER BY table_name, column_name",
    "obscore_columns": "SELECT column_name, description, ucd, unit, datatype FROM TAP_SCHEMA.columns WHERE table_name = 'ivoa.obscore' ORDER BY column_name",
    "plane_release_columns": "SELECT column_name, description, ucd, unit, datatype FROM TAP_SCHEMA.columns WHERE table_name = 'dbo.caomplane' AND column_name IN ('datarelease','metarelease','releasedate','datarights','recordcreated','recordmodified','lastmodified') ORDER BY column_name",
    "tables": "SELECT schema_name, table_name, description FROM TAP_SCHEMA.tables ORDER BY table_name",
}
for _s in SECTORS:
    QUERIES[f"s{_s}_release"] = (
        "SELECT o.t_obs_release, o.datarights, COUNT(*) AS n FROM dbo.obspointing AS o WHERE "
        + SPOC2.format(s=_s)
        + " GROUP BY o.t_obs_release, o.datarights"
    )
    QUERIES[f"s{_s}_planes"] = (
        "SELECT p.datarelease, p.metarelease, p.datarights, COUNT(*) AS n, MIN(p.recordcreated) AS "
        "created_min, MAX(p.recordcreated) AS created_max, MIN(p.releasedate) AS rel_min, "
        "MAX(p.releasedate) AS rel_max FROM dbo.caomplane AS p JOIN dbo.obspointing AS o ON "
        "p.observationtid = o.obsid WHERE "
        + SPOC2.format(s=_s)
        + " GROUP BY p.datarelease, p.metarelease, p.datarights"
    )


def fetch(url: str, keep: Path) -> tuple[bytes | None, dict]:
    """One anonymous GET (at most BOUND bytes); the body is kept for an HTTP 200 only; an HTTP
    error's body is recorded as text (bounded)."""
    rec = {"url": url, "requested_utc": r.utc_text(r.utc_now()), "status": None, "why": None,
           "declared": None, "last_modified": None}  # fmt: skip
    data = None
    try:
        req = urllib.request.Request(url, headers=r.UA)
        with urllib.request.urlopen(req, timeout=300) as resp:  # noqa: S310
            rec["status"] = int(resp.status)
            rec["declared"] = resp.headers.get("Content-Length")
            rec["last_modified"] = resp.headers.get("Last-Modified")
            data = resp.read(BOUND + 1)
    except urllib.error.HTTPError as exc:
        rec["status"], rec["why"] = int(exc.code), f"HTTP {exc.code}"
        rec["error_body"] = exc.read(4000).decode("utf-8", "replace")
    except Exception as exc:  # noqa: BLE001 (recorded)
        rec["why"] = f"{type(exc).__name__}: {exc}"[:200]
    rec["completed_utc"] = r.utc_text(r.utc_now())
    if data is not None and (rec["status"] != 200 or len(data) > BOUND):
        rec["why"], data = rec["why"] or "not a whole HTTP 200 body", None
    rec["bytes"] = len(data) if data is not None else None
    rec["sha256"] = r.sha_bytes(data) if data is not None else None
    if data is not None:
        keep.mkdir(parents=True, exist_ok=True)
        (keep / rec["sha256"]).write_bytes(data)
    return data, rec


def tap(query: str, keep: Path) -> dict:
    url = TAP + "?" + urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": query})  # fmt: skip
    data, rec = fetch(url, keep)
    rec["query"] = query
    rec["csv"] = (
        data.decode("utf-8", "replace") if data is not None and len(data) < 200_000 else None
    )
    return rec


def page_text(page: bytes) -> str:
    t = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", page.decode("utf-8", "replace"))
    t = re.sub(r"(?i)</t[dh]>", " | ", t)
    t = re.sub(r"(?i)</tr>", "\n", t)
    return "\n".join(" ".join(html.unescape(re.sub(r"<[^>]+>", " ", ln)).split())
                     for ln in t.splitlines())  # fmt: skip


def docx_paragraphs(raw: bytes) -> list[str]:
    """The text of each paragraph of a .docx (word/document.xml), tags removed."""
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        xml = z.read("word/document.xml").decode("utf-8")
    out = []
    for p in re.findall(r"(?s)<w:p(?:\s[^>]*)?>.*?</w:p>", xml):
        t = html.unescape("".join(re.findall(r"(?s)<w:t(?:\s[^>]*)?>(.*?)</w:t>", p)))
        if t.strip():
            out.append(" ".join(t.split()))
    return out


def main() -> int:
    src, keep = Path(sys.argv[1]), Path(sys.argv[2])
    rec = {"schema": "refute-v0519-tobs-evidence-1", "labels": r.LABELS,
           "authority": "SOURCE-V0519 item 1 (#218, comment 7398690642); block DJ",
           "started_utc": r.utc_text(r.utc_now())}  # fmt: skip
    page, rec["caom_fields_page"] = fetch(FIELDS, keep)
    if page is not None:
        rows = [ln for ln in page_text(page).splitlines()
                if re.match(r"(t_obs_release|dataRights|t_min|t_max|obs_id)\b", ln)]  # fmt: skip
        rec["caom_fields_page"]["rows"] = rows
    rec["tap"] = {k: tap(q, keep) for k, q in QUERIES.items()}
    doc, rec["obscore_rec_1_1"] = fetch(OBSCORE, keep)
    if doc is not None:
        paras = docx_paragraphs(doc)
        rec["obscore_rec_1_1"]["paragraphs"] = [
            {"index": i, "text": p} for i, p in enumerate(paras)
            if re.search(r"obs_release_date|data_rights|release date|proprietary", p, re.I)
        ]  # fmt: skip
        rec["obscore_rec_1_1"]["paragraph_count"] = len(paras)
    rec["runner_release_query"] = {}
    for s in SECTORS:
        t0 = r.utc_now()
        got = r.tap_get(r.tap_release_url(s), r.time.monotonic() + r.TRANSFER_S)
        data = got.pop("data")
        rec["runner_release_query"][str(s)] = got | {
            "url": r.tap_release_url(s), "query": r.tap_release_query(s),
            "requested_utc": r.utc_text(t0), "completed_utc": r.utc_text(r.utc_now()),
            "sha256": r.sha_bytes(data) if data is not None else None,
            "text": data.decode("utf-8") if data is not None else None,
            "release": r.tap_release_of(data) if data is not None else None,
            "first_release_utc": (r.utc_text(r.mjd_utc(r.tap_release_of(data)["first_mjd"]))
                                  if data is not None and r.tap_release_of(data)["n_dated"]
                                  else None)}  # fmt: skip
    rec["counts"] = {str(s): [r.caom_query(s, x) for x in ("PUBLIC", None)] for s in SECTORS}
    rec["finished_utc"] = r.utc_text(r.utc_now())
    out = src / "tobs-evidence-2026-12-04.json"
    out.write_text(json.dumps(rec, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    c = r.github_json(SOURCE)
    body = c["body"]
    appr = {"schema": "refute-v0519-approval-record-1", "url": c["html_url"], "api_url": c["url"],
            "id": c["id"], "author": c["user"]["login"], "created_at": c["created_at"],
            "updated_at": c["updated_at"], "issue_url": c["issue_url"],
            "retrieved_utc": r.utc_text(r.utc_now()).split(".")[0] + "Z", "body": body,
            "body_sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
            "first_line": body.splitlines()[0]}  # fmt: skip
    (src / "source-v0519.json").write_text(json.dumps(appr, indent=1) + "\n", encoding="utf-8",
                                           newline="\n")  # fmt: skip
    for k, t in rec["tap"].items():
        print(k, t["status"], t["bytes"], (t["csv"] or "")[:300].replace("\n", " / "))
    print("fields", rec["caom_fields_page"]["status"], rec["caom_fields_page"].get("rows"))
    print(
        "obscore",
        rec["obscore_rec_1_1"]["status"],
        len(rec["obscore_rec_1_1"].get("paragraphs", [])),
    )
    print("counts", {s: [x["count"] for x in v] for s, v in rec["counts"].items()})
    for s, q in rec["runner_release_query"].items():
        print(
            "runner_release_query", s, q["status"], q["why"], q["release"], q["first_release_utc"]
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
