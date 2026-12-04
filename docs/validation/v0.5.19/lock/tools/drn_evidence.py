"""v0.5.19 block DI (#218, #224; EVID-V0519, #218 comment 7396910293, item 2): the evidence
that Codex reads to judge whether MAST's data release notes (DRNs) date the public release of a
sector's SPOC 2-minute light curves, on sectors already released and exposed (107 and 108).

Read here, and nothing else (sector metadata, release notes of released sectors, count queries;
no light curve, target list or product): the DRN index; the release note it links for each
sector (``runner19.drn_link``); for a sector with no linked note, the one guessed URL of the
index's file pattern (recorded as a guess); MAST's TESS holdings page (its banner) and, once, its
page history (whether a dated history is readable without an account; its rows whose comment
names Sector 107 or 108, dates as shown, without a time zone); and the two count queries of
each sector (``runner19.caom_query``). Each fetch keeps the URL, the UTC times before and after
(full precision), the status, the bytes' size and SHA-256; the bytes themselves are kept under
``.cache/v0519di/evidence/`` by SHA-256 (not committed). For each captured release note:
``runner19.drn_release`` (the statement the runner would accept), the PDF's own CreationDate,
and every date-like string of its text (``runner19.pdf_text``) with 80 characters around it.
The maintainer's EVID-V0519 comment is stored as an approval record. Labels: ``exploratory``,
``method_status: not_validated``.

    python drn_evidence.py <sources dir> <cache dir>
"""
# ruff: noqa: E501

from __future__ import annotations

import hashlib
import html
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import runner19 as r  # noqa: E402

SECTORS = (107, 108)
GUESS = "https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_108_drn146_v01.pdf"
HOLDINGS = "https://outerspace.stsci.edu/display/TESS/TESS+Holdings+Available+by+MAST+Service"
HISTORY = "https://outerspace.stsci.edu/pages/viewpreviousversions.action?pageId=35094700"
EVID = "https://api.github.com/repos/klucilla/refute/issues/comments/7396910293"
BOUND = 64_000_000
DATE = re.compile(r"(?:" + "|".join(r.MONTHS) + r")\d{1,2},?20\d\d|20\d\d-\d\d-\d\d")
HIST_ROW = re.compile(
    r"(?:CURRENT \()?v\. (\d+)\)? ((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) \d\d, \d{4} "
    r"\d\d:\d\d) (.*?)(?= (?:CURRENT \()?v\. \d+| Restore|$)"
)


def fetch(url: str, keep: Path) -> tuple[bytes | None, dict]:
    """One anonymous GET (at most BOUND bytes); the body is kept for an HTTP 200 only."""
    rec = {"url": url, "requested_utc": r.utc_text(r.utc_now()), "status": None, "why": None,
           "declared": None, "last_modified": None}  # fmt: skip
    data = None
    try:
        req = urllib.request.Request(url, headers=r.UA)
        with urllib.request.urlopen(req, timeout=60) as resp:  # noqa: S310
            rec["status"] = int(resp.status)
            rec["declared"] = resp.headers.get("Content-Length")
            rec["last_modified"] = resp.headers.get("Last-Modified")
            data = resp.read(BOUND + 1)
    except urllib.error.HTTPError as exc:
        rec["status"], rec["why"] = int(exc.code), f"HTTP {exc.code}"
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


def note(pdf: bytes) -> dict:
    text = r.pdf_text(pdf)
    m = re.search(rb"/CreationDate\s*\(([^)]*)\)", pdf)
    dates = [{"match": x.group(0), "context": text[max(0, x.start() - 80):x.end() + 80]}
             for x in DATE.finditer(text)]  # fmt: skip
    return {"drn_release": r.drn_release(pdf), "pdf_creation_date":
            m.group(1).decode("latin-1") if m else None, "text_chars": len(text),
            "dates_in_text": dates}  # fmt: skip


def page_text(page: bytes) -> str:
    t = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", page.decode("utf-8", "replace"))
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", t)).split())


def holdings(page: bytes) -> str | None:
    """The holdings page's banner: from ``Next TESS Data Expected`` to ``Data Ingest to MAST``."""
    m = re.search(r"Next TESS Data Expected.{0,600}?(?=Data Ingest to MAST)", page_text(page))
    return m.group(0) if m else None


def history(page: bytes) -> dict:
    """The page history's rows (version, published as shown, without a time zone, author and
    comment): their count, the oldest, and those whose comment names Sector 107 or 108."""
    rows = HIST_ROW.findall(page_text(page))
    named = [{"version": int(v), "published": d, "comment": c[:200]} for v, d, c in rows
             if re.search(r"(?i)\b(sector ?|s)10[78]\b", c)]  # fmt: skip
    return {"rows": len(rows), "oldest": rows[-1][:2] if rows else None, "sector_107_108": named}


def main() -> int:
    src, keep = Path(sys.argv[1]), Path(sys.argv[2])
    rec = {"schema": "refute-v0519-drn-evidence-1", "labels": r.LABELS,
           "authority": "EVID-V0519 item 2 (#218, comment 7396910293); block DI",
           "started_utc": r.utc_text(r.utc_now()), "sectors": {}}  # fmt: skip
    index, rec["index"] = fetch(r.DRN_INDEX_URL, keep)
    for s in SECTORS:
        url = r.drn_link(index, s) if index is not None else None
        got = {"linked_url": url}
        pdf, got["fetch"] = fetch(url or GUESS, keep) if url or s == 108 else (None, None)
        if url is None and got["fetch"] is not None:
            got["fetch"]["guessed"] = True
        if pdf is not None and pdf.startswith(b"%PDF"):
            got["note"] = note(pdf)
        got["counts"] = [r.caom_query(s, x) for x in ("PUBLIC", None)]
        rec["sectors"][str(s)] = got
    page, rec["holdings"] = fetch(HOLDINGS, keep)
    rec["holdings"]["banner"] = holdings(page) if page is not None else None
    hist, rec["holdings_history"] = fetch(HISTORY, keep)
    rec["holdings_history"]["parsed"] = history(hist) if hist is not None else None
    rec["finished_utc"] = r.utc_text(r.utc_now())
    out = src / "drn-evidence-2026-12-04.json"
    out.write_text(json.dumps(rec, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    c = r.github_json(EVID)
    body = c["body"]
    appr = {"schema": "refute-v0519-approval-record-1", "url": c["html_url"], "api_url": c["url"],
            "id": c["id"], "author": c["user"]["login"], "created_at": c["created_at"],
            "updated_at": c["updated_at"], "issue_url": c["issue_url"],
            "retrieved_utc": r.utc_text(r.utc_now()).split(".")[0] + "Z", "body": body,
            "body_sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
            "first_line": body.splitlines()[0]}  # fmt: skip
    (src / "evid-v0519.json").write_text(json.dumps(appr, indent=1) + "\n", encoding="utf-8",
                                         newline="\n")  # fmt: skip
    for s, got in rec["sectors"].items():
        n = got.get("note") or {}
        print(
            s,
            got["linked_url"],
            (got["fetch"] or {}).get("status"),
            (n.get("drn_release") or {}).get("why"),
            [x["count"] for x in got["counts"]],
        )
    print("holdings", rec["holdings"]["status"], "history", rec["holdings_history"]["status"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
