r"""E3, the page check: the 54 rows against the printed page (v0.5.25 charter, section 4.1; C-07,
C-08).

    python -I -B revalidation/page_check.py --pins pins.json --pdf F \
        --manifest c1_manifest.csv --out e3

1. The PDF and the manifest must be the pinned bytes; nothing is matched past a mismatch. They,
   the pins and ``tokens.csv`` are read once each, and the SHA-256 recorded is that of the bytes
   used (A04 of ``docs/backlog/audit-2026-12-12-findings.md``).
2. The transcription of pages 1, 2, 3, 6 and 7 is written to ``transcription.jsonl`` and its
   SHA-256 is logged in ``events.jsonl``. The matching reads that file back, never the PDF.
3. Each row's excerpt (``tokens.csv``, whose marked form without its marks is the manifest's
   printed form) is looked for by its context. Each marked token takes the complete token that
   stands there. The row is ``matched`` only if there is exactly one such place, its lines follow
   each other on the page, no token is in doubt, every token is the excerpt's, and the tokens give
   the manifest's value and precision. Anything else is ``unresolved``, with the reason.

A full stop at a line end and a digit on the next line may be one decimal, and stay in doubt. One
case is closed, by a written rule (HL-6 of ``docs/backlog/v0.5.25-round-review-findings.md``):
after a complete exponent, when the next line is a numbered title by the three signs of
``numbered_title``.
The rule was written after E3 left C1-33 unresolved, with its layout known. ``rows.csv`` shows
the signs of each use (``title_after``).

No manifest expression is read. The transcription holds the preprint's text and never enters git.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import sys
from collections import Counter
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import grammar  # noqa: E402
import pdf_pages  # noqa: E402

PAGES = [1, 2, 3, 6, 7]
OUTPUT_CAP = 4 << 20
FIELDS = (
    "id,page,outcome,reason,places,text_line,from_top_percent,tokens_expected,tokens_on_page,"
    "glyphs_on_page,printed_value,predicate,kind,basis,title_after"
).split(",")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def transcribe(data: bytes, wanted: list[int]) -> tuple[bytes, dict]:
    found, notes = pdf_pages.pages(data, wanted)
    rows = []
    for page in wanted:
        for n, line in enumerate(found[page], 1):
            rows.append(
                json.dumps(
                    {
                        "page": page,
                        "line": n,
                        "y": line.y,
                        "size": round(line.size, 2),
                        "x0": round(line.x0, 2),
                        "x1": round(line.x1, 2),
                        "glyphs": line.glyphs,
                    },
                    ensure_ascii=False,
                    separators=(",", ":"),
                )
            )
    return ("\n".join(rows) + "\n").encode("utf-8"), notes


def read_transcription(text: bytes) -> dict[int, list[dict]]:
    out: dict[int, list[dict]] = {}
    for row in text.decode("utf-8").splitlines():
        item = json.loads(row)
        out.setdefault(item["page"], []).append(item)
    return out


def typeface(glyphs: list) -> tuple[str, float] | None:
    """The font and size of most letters; ``None`` with no letter or two that lead alike. The name
    goes without the six letters that mark a subset of one font."""
    seen = Counter(
        (re.sub(r"^[A-Z]{6}\+", "", font), round(size, 1))
        for text, _, _, _, _, size, font in glyphs
        for c in text
        if c.isalpha()
    ).most_common(2)
    if not seen or (len(seen) == 2 and seen[0][1] == seen[1][1]):
        return None
    return seen[0][0]


TITLE_STEP = 1.5  # times the usual step of the page's lines
FEWEST_STEPS = 5


def numbered_title(page_lines: list[dict], k: int) -> dict | None:
    """Whether the line after line ``k`` is a numbered title, with the three signs that show it:

    1. it stands lower by more than 1.5 times the page's usual step (the median of the steps down
       between consecutive lines, those over three times the size left out; at least five);
    2. it starts with groups of one or two digits, each with its full stop, all at the base level,
       then a blank and a capital letter;
    3. most of its letters after the number have another font or size than most of line ``k``'s.

    ``None`` when one of them fails or cannot be known."""
    if k + 1 >= len(page_lines):
        return None
    a, b = page_lines[k], page_lines[k + 1]
    steps = []
    for p, q in zip(page_lines, page_lines[1:], strict=False):
        drop = p["y"] - q["y"]
        if 0 < drop <= 3 * max(p["size"], q["size"]):
            steps.append(drop)
    if len(steps) < FEWEST_STEPS:
        return None
    usual, drop = median(steps), a["y"] - b["y"]
    if drop <= TITLE_STEP * usual:
        return None
    at = 0
    while at < len(b["glyphs"]) and b["glyphs"][at][0] in (*grammar.DIGITS, "."):
        at += 1
    head, rest = b["glyphs"][:at], b["glyphs"][at:]
    name = "".join(g[0] for g in head)
    whole = all(g[1] == "base" for g in head) and all(g[2] == "tight" for g in head[1:])
    if not whole or not re.fullmatch(r"([0-9]{1,2}\.)+", name):
        return None
    if not rest or rest[0][2] != "space" or not rest[0][0][:1].isupper():
        return None
    before, after = typeface(a["glyphs"]), typeface(rest)
    if before is None or after is None or before == after:
        return None
    return {
        "title": name,
        "drop": round(drop, 2),
        "usual_step": round(usual, 2),
        "steps": len(steps),
        "words_before": before,
        "words_after": after,
    }


def chars_of(page_lines: list[dict]) -> list[grammar.Char]:
    out = []
    for k, line in enumerate(page_lines):
        title = k > 0 and numbered_title(page_lines, k - 1) is not None
        for text, level, gap, *_ in line["glyphs"]:
            for c, own in grammar.fold(text):
                if level == "odd":
                    c, level = grammar.UNKNOWN, "base"
                out.append(grammar.Char(c, "sup" if own == "sup" else level, gap, k, title))
                gap, title = "tight", False
    return out


def in_order(page_lines: list[dict], first: int, last: int) -> bool:
    """The lines from ``first`` to ``last`` follow each other down one column."""
    for a, b in zip(page_lines[first:last], page_lines[first + 1 : last + 1], strict=True):
        drop, size = a["y"] - b["y"], max(a["size"], b["size"])
        if not 0 < drop <= 2.5 * size or b["x0"] > a["x1"] or b["x1"] < a["x0"]:
            return False
    return True


def numbers(row: dict, spec: dict, slots: list, others: dict) -> str:
    """Whether the tokens give the manifest's printed value and precision; the reason if not."""
    kind, _, arg = spec["kind"].partition(":")
    values = []
    for slot in slots:
        if slot.kind == "num":
            values.append(Decimal(slot.atom.value))
        elif kind == "word":
            values.append(arg if slot.word == spec["word"] else None)
        else:
            values.append(
                Decimal(grammar.NUMERALS[slot.word]) if slot.word in grammar.NUMERALS else None
            )
    if None in values:
        return "a word that is not the recorded one"
    printed = json.loads(row["printed_value"], parse_float=Decimal, parse_int=Decimal)
    want = printed if isinstance(printed, list) else [printed]
    if kind == "relation":  # one more than another row's printed value
        base = others.get(arg)
        if base is None:
            return f"the printed value of {arg} is not matched"
        values = [base + values[0]]
    if values != want:
        return "the tokens do not give the printed value"
    name, _, limit = row["predicate"].partition(":")
    atoms = [s.atom for s in slots if s.kind == "num"]
    if any(a.percent for a in atoms) != (Decimal(row["scale"]) == 100):
        return "the percent sign and the scale do not agree"
    ok = {
        "exact": lambda: all(a.decimals == 0 and not a.exponent for a in atoms),
        "round": lambda: (
            len(atoms) == 1 and atoms[0].decimals == int(limit) and not atoms[0].exponent
        ),
        "sig": lambda: len(atoms) == 1 and _figures(atoms[0]) == int(limit),
        # the author's own comparison: an integer, or the word of a relation (C1-08)
        "rel": lambda: (
            len(atoms) == 1 and atoms[0].decimals == 0 or not atoms and kind == "relation"
        ),
        "range": lambda: kind == "range" and [Decimal(x) for x in limit.split(":")] == values,
    }.get(name, lambda: False)()
    return "" if ok else "the predicate's precision is not the token's"


def _figures(atom: grammar.Atom) -> int:
    """The printed significant digits; an integer that ends in zeros has no single count (-1)."""
    whole = atom.value.partition("e")[0]
    if not atom.exponent and not atom.decimals and whole.endswith("0"):
        return -1
    return atom.figures


def shown(chars: list[dict]) -> str:
    """The glyphs of a place as plain text, with ``^{}`` and ``_{}`` for the levels."""
    out, level = "", "base"
    for text, lev, gap, *_ in chars:
        if lev != level:
            out += "}" if level != "base" else ""
        if gap in ("space", "line"):
            out += " "
        elif gap == "thin":
            out += "\u2009"
        if lev != level and lev != "base":
            out += "^{" if lev == "sup" else "_{" if lev == "sub" else "?{"
        level = lev
        out += text
    return (out + ("}" if level != "base" else "")).strip()


def match_rows(
    manifest: list[dict], specs: dict[str, dict], pages: dict[int, list[dict]], top: dict
):
    streams = {p: grammar.atoms(chars_of(page_lines)) for p, page_lines in pages.items()}
    results, values = [], {}
    ordered = sorted(manifest, key=lambda r: specs[r["id"]]["kind"].startswith("relation"))
    for row in ordered:
        spec, page = specs[row["id"]], int(row["page"])
        out = dict.fromkeys(FIELDS, "")
        out |= {k: row[k] for k in ("id", "page", "printed_value", "predicate")}
        out |= {"kind": spec["kind"], "basis": spec["basis"], "outcome": "unresolved"}
        results.append(out)
        text, items = grammar.template(spec["marked"], spec["before"])
        if text != row["printed_form"]:
            out["reason"] = "the marked form is not the manifest's printed form"
            continue
        slots = [x for x in items if isinstance(x, grammar.Slot)]
        out["tokens_expected"] = " | ".join(
            s.atom.text if s.kind == "num" else s.word for s in slots
        )
        stream = streams.get(page, [])
        places = grammar.find(items, stream)
        out["places"] = len(places)
        if len(places) != 1:
            out["reason"] = (
                "the context is at no place" if not places else "the context is at several places"
            )
            continue
        *got, (start, end) = places[0]
        tokens = [
            stream[a] if s.kind == "num" else "".join(x.text for x in stream[a:b])
            for s, (a, b) in zip(slots, got, strict=True)
        ]
        out["tokens_on_page"] = " | ".join(
            t.text if isinstance(t, grammar.Atom) else t for t in tokens
        )
        first, last = stream[start].line, max(a.last for a in stream[start:end])
        page_lines = pages[page]
        at = page_lines[stream[got[0][0]].line]
        out["glyphs_on_page"] = " / ".join(shown(x["glyphs"]) for x in page_lines[first : last + 1])
        main = sorted({x["y"] for x in page_lines}, reverse=True)
        out["text_line"] = main.index(at["y"]) + 1
        out["from_top_percent"] = round(100 * (1 - at["y"] / top[page])) if top.get(page) else ""
        out["title_after"] = " ".join(
            json.dumps(numbered_title(page_lines, t.last), ensure_ascii=False)
            for t in tokens
            if isinstance(t, grammar.Atom) and t.before_title
        )
        doubts = [t.doubt for t in tokens if isinstance(t, grammar.Atom) and t.doubt]
        same = all(
            t.text == s.atom.text if isinstance(t, grammar.Atom) else t == s.word
            for t, s in zip(tokens, slots, strict=True)
        )
        if not in_order(page_lines, first, last):
            out["reason"] = "the lines do not follow each other on the page"
        elif doubts:
            out["reason"] = "a token in doubt: " + "; ".join(doubts)
        elif not same:
            out["reason"] = "the page's token is not the excerpt's"
        else:
            out["reason"] = numbers(row, spec, slots, values)
        if not out["reason"]:
            out["outcome"] = "matched"
            if len(slots) == 1 and slots[0].kind == "num":
                values[row["id"]] = Decimal(slots[0].atom.value)
    order = {r["id"]: k for k, r in enumerate(manifest)}
    return sorted(results, key=lambda r: order[r["id"]])


def page_heights(data: bytes) -> dict[int, float]:
    doc = pdf_pages.Document(data)
    out = {}
    for n, page in enumerate(doc.page_list(), 1):
        box = doc.get(page.get("MediaBox"))
        if isinstance(box, list) and len(box) == 4 and box[1] == 0:
            out[n] = float(box[3])
    return out


def read_csv(data: bytes) -> list[dict]:
    return list(csv.DictReader(io.StringIO(data.decode("utf-8"), newline="")))


def now() -> str:
    return datetime.now(UTC).isoformat(timespec="milliseconds")


def run(pins: dict, pdf: bytes, manifest_path: Path, specs_path: Path, out: Path) -> dict:
    manifest_bytes, specs_bytes = manifest_path.read_bytes(), specs_path.read_bytes()
    log: list[dict] = []

    def event(**kw):
        log.append({"machine_time": now(), **kw})
        text = "".join(json.dumps(x, sort_keys=True) + "\n" for x in log)
        (out / "events.jsonl").write_bytes(text.encode("utf-8"))

    summary: dict = {"complete": False, "error": None, "pages": PAGES}
    pinned = pins["preprint"]
    if len(pdf) != pinned["bytes"] or sha(pdf) != pinned["sha256"]:
        return summary | {"error": "preprint_not_pinned"}
    if sha(manifest_bytes) != pins["c1_manifest"]["sha256"]:
        return summary | {"error": "manifest_not_pinned"}
    manifest, specs = read_csv(manifest_bytes), read_csv(specs_bytes)
    ids = [r["id"] for r in manifest]
    if ids != pins["c1_expected_ids"] or [s["id"] for s in specs] != ids:
        return summary | {"error": "row_ids"}
    event(
        event="inputs_verified",
        pdf_sha256=sha(pdf),
        manifest_sha256=sha(manifest_bytes),
        tokens_sha256=sha(specs_bytes),
    )
    try:
        text, notes = transcribe(pdf, PAGES)
        heights = page_heights(pdf)
    except (pdf_pages.PdfError, KeyError, IndexError, TypeError, ValueError, AttributeError) as exc:
        kind = exc.args[0] if isinstance(exc, pdf_pages.PdfError) else type(exc).__name__
        event(event="transcription_failed", reason=str(kind))
        return summary | {"error": f"transcription: {kind}"}
    if len(text) > OUTPUT_CAP:
        return summary | {"error": "transcription_over_cap"}
    target = out / "transcription.jsonl"
    target.write_bytes(text)
    event(
        event="transcription_fixed",
        file=target.name,
        sha256=sha(text),
        bytes=len(text),
        notes=notes,
    )
    again = target.read_bytes()
    if sha(again) != sha(text):
        return summary | {"error": "transcription_changed"}
    event(event="matching_started", transcription_sha256=sha(again))
    rows = match_rows(manifest, {s["id"]: s for s in specs}, read_transcription(again), heights)
    table = io.StringIO(newline="")
    writer = csv.DictWriter(table, FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    rows_csv = table.getvalue().encode("utf-8")
    (out / "rows.csv").write_bytes(rows_csv)
    bad = [r["id"] for r in rows if r["outcome"] != "matched"]
    summary |= {
        "complete": len(rows) == len(ids),
        "rows": len(rows),
        "matched": len(rows) - len(bad),
        "unresolved": bad,
        "pdf_sha256": sha(pdf),
        "manifest_sha256": sha(manifest_bytes),
        "tokens_sha256": sha(specs_bytes),
        "transcription_sha256": sha(text),
        "transcription_notes": notes,
        "rows_csv_sha256": sha(rows_csv),
    }
    event(event="matching_finished", matched=summary["matched"], unresolved=bad)
    return summary


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    names = ("--pins", "--pdf", "--manifest", "--out")
    opts = dict(zip(argv[::2], argv[1::2], strict=False))
    if len(argv) != 8 or set(opts) != set(names):
        print("usage: page_check.py --pins PINS --pdf FILE --manifest CSV --out FOLDER")
        return 2
    out = Path(opts["--out"])
    out.mkdir()  # a fresh folder: an earlier result is never overwritten
    pins_bytes, pdf = Path(opts["--pins"]).read_bytes(), Path(opts["--pdf"]).read_bytes()
    pins = json.loads(pins_bytes)
    summary = run(pins, pdf, Path(opts["--manifest"]), HERE / "tokens.csv", out)
    summary["pins_sha256"] = sha(pins_bytes)
    text = json.dumps(summary, sort_keys=True, indent=1) + "\n"
    (out / "summary.json").write_bytes(text.encode("utf-8"))
    print(
        f"page check: complete={summary['complete']} matched={summary.get('matched', 0)} "
        f"unresolved={len(summary.get('unresolved', []))} error={summary['error']}"
    )
    return 0 if summary["complete"] and not summary["unresolved"] else 1


if __name__ == "__main__":
    sys.exit(main())
