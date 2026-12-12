"""The preprint's pages as glyphs with their places (v0.5.25 charter, section 4.1; C-07).

v0.5.24's ``pdf_pages.py``, extended: it follows the text state of a page's content stream, so that
each glyph has its Unicode value, font, size, baseline and width, and groups the glyphs into lines
in the order of the stream. Standard library only. ``pages(data, wanted)`` returns, for each wanted
page number, its lines; nothing here knows a manifest row.

What cannot be read is never guessed: a glyph with no Unicode value, with no width, or at a height
that is neither the line's baseline nor a super- or subscript is U+FFFD, which no token and no
excerpt holds.
"""

from __future__ import annotations

import re
import zlib
from collections import Counter
from dataclasses import dataclass, field

UNKNOWN = "�"
NAMES = {
    **{chr(c): chr(c) for c in (*range(65, 91), *range(97, 123))},
    "zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6",
    "seven": "7", "eight": "8", "nine": "9",
    "period": ".", "comma": ",", "colon": ":", "semicolon": ";", "hyphen": "-", "minus": "−",
    "plus": "+", "plusminus": "±", "multiply": "×", "equal": "=", "percent": "%",
    "parenleft": "(", "parenright": ")", "bracketleft": "[", "bracketright": "]", "slash": "/",
    "less": "<", "greater": ">", "ampersand": "&", "underscore": "_", "exclam": "!",
    "question": "?",
    "quoteright": "’", "quoteleft": "‘", "quotedblleft": "“", "quotedblright": "”",
    "endash": "–", "emdash": "—", "prime": "′", "degree": "°", "space": " ",
    "openbullet": "◦", "circledot": "⊙", "ff": "ff", "fi": "fi", "fl": "fl", "ffi": "ffi",
    "ffl": "ffl", "sigma": "σ", "pi1": "ϖ", "theta": "θ", "at": "@", "asterisk": "*",
}  # fmt: skip
ASCII_NAMES = {c: chr(c) for c in range(32, 127)} | {39: "’", 96: "‘"}


class PdfError(Exception):
    """The file's structure is not one this reader follows."""


@dataclass(frozen=True)
class Ref:
    n: int


class Name(str):
    pass


TOKEN = re.compile(
    rb"\s*(?:%[^\r\n]*[\r\n]\s*)*"
    rb"(?:(?P<ref>\d+\s+\d+\s+R(?![A-Za-z]))|(?P<num>[-+]?(?:\d+\.?\d*|\.\d+))(?![A-Za-z0-9.])"
    rb"|(?P<name>/[^\s()<>\[\]{}/%]*)|(?P<open><<|\[)|(?P<close>>>|\])|(?P<str>\()"
    rb"|<(?P<hex>[0-9A-Fa-f\s]*)>|(?P<word>[A-Za-z'\"][A-Za-z0-9*'\"]*))"
)
ESCAPES = {0x6E: b"\n", 0x72: b"\r", 0x74: b"\t", 0x62: b"\b", 0x66: b"\f", 0x0A: b"", 0x0D: b""}


def _literal(s: bytes, i: int) -> tuple[bytes, int]:
    out, depth = bytearray(), 1
    while i < len(s):
        c = s[i]
        if c == 0x5C:
            i += 1
            if i >= len(s):
                break
            if 0x30 <= s[i] <= 0x37:
                m = re.compile(rb"[0-7]{1,3}").match(s, i)
                out.append(int(m.group(), 8) & 0xFF)
                i = m.end()
                continue
            out += ESCAPES.get(s[i], s[i : i + 1])
        elif c == 0x28:
            depth += 1
            out.append(c)
        elif c == 0x29:
            depth -= 1
            if not depth:
                return bytes(out), i + 1
            out.append(c)
        else:
            out.append(c)
        i += 1
    raise PdfError("open string")


def scan(s: bytes, i: int = 0):
    """The objects and operators of ``s``: numbers, names, ``Ref``, bytes, lists, dicts, and an
    operator as ``str``."""
    stack: list[tuple[str, list]] = []
    while True:
        m = TOKEN.match(s, i)
        if not m:
            if s[i:].strip(b"\0 \t\r\n\f"):
                raise PdfError("unreadable token")
            if stack:
                raise PdfError("open container")
            return
        i, kind = m.end(), m.lastgroup
        if kind == "open":
            stack.append((m.group("open").decode(), []))
            continue
        if kind == "close":
            if not stack:
                raise PdfError("unmatched close")
            opened, items = stack.pop()
            if (opened == "[") != (m.group("close") == b"]"):
                raise PdfError("unmatched close")
            value = items
            if opened == "<<":
                if len(items) % 2:
                    raise PdfError("odd dictionary")
                value = dict(zip(items[::2], items[1::2], strict=True))
        elif kind == "ref":
            value = Ref(int(m.group("ref").split()[0]))
        elif kind == "num":
            value = float(m.group("num"))
        elif kind == "name":
            value = Name(
                re.sub(
                    rb"#([0-9A-Fa-f]{2})", lambda h: bytes.fromhex(h[1].decode()), m["name"][1:]
                ).decode("latin-1")
            )
        elif kind == "str":
            value, i = _literal(s, i)
        elif kind == "hex":
            digits = re.sub(rb"\s", b"", m.group("hex")).decode()
            value = bytes.fromhex(digits + "0" * (len(digits) % 2))
        else:
            value = {"true": True, "false": False, "null": None}.get(w := m["word"].decode(), w)
        if stack:
            stack[-1][1].append(value)
        else:
            yield value


class Document:
    def __init__(self, data: bytes):
        self.raw: dict[int, bytes] = {}
        for m in re.finditer(rb"(?<!\d)(\d+) \d+ obj\b(.*?)endobj", data, re.S):
            self.raw[int(m.group(1))] = m.group(2)
        for body in list(self.raw.values()):
            if re.search(rb"/Type\s*/ObjStm", body.split(b"stream", 1)[0]):
                head, text = self._split(body)
                count, first = int(head["N"]), int(head["First"])
                numbers = [int(x) for x in text[:first].split()]
                pairs = list(zip(numbers[: 2 * count : 2], numbers[1 : 2 * count : 2], strict=True))
                for k, (n, at) in enumerate(pairs):
                    end = pairs[k + 1][1] if k + 1 < count else len(text) - first
                    self.raw.setdefault(n, text[first + at : first + end])
        self.cache: dict[int, object] = {}

    def _split(self, body: bytes) -> tuple[dict, bytes]:
        m = re.search(rb"\bstream\r?\n", body)
        if not m:
            raise PdfError("no stream")
        head = next(scan(body[: m.start()]))
        end = body.rfind(b"endstream")
        data = body[m.end() : end]
        filters = self.get(head.get("Filter"))
        filters = filters if isinstance(filters, list) else [filters] if filters else []
        for name in filters:
            if name != "FlateDecode" or head.get("DecodeParms"):
                raise PdfError("stream filter")
            unzip = zlib.decompressobj()
            data = unzip.decompress(data)
            if not unzip.eof:
                raise PdfError("truncated stream")
        return head, data

    def get(self, value):
        seen = 0
        while isinstance(value, Ref):
            seen += 1
            if value.n not in self.raw or seen > 20:
                raise PdfError("missing object")
            if value.n not in self.cache:
                body = self.raw[value.n]
                self.cache[value.n] = (
                    self._split(body)[0]
                    if re.search(rb"\bstream\r?\n", body)
                    else next(scan(body), None)
                )
            value = self.cache[value.n]
        return value

    def stream(self, ref) -> bytes:
        if not isinstance(ref, Ref) or ref.n not in self.raw:
            raise PdfError("missing stream")
        return self._split(self.raw[ref.n])[1]

    def page_list(self) -> list[dict]:
        roots = [
            self.get(Ref(n))
            for n, body in self.raw.items()
            if re.search(rb"/Type\s*/Pages\b", body) and not re.search(rb"/Parent\b", body)
        ]
        if len(roots) != 1:
            raise PdfError("page tree")

        def walk(node, inherited):
            inherited = {**inherited, **{k: node[k] for k in ("Resources",) if k in node}}
            if "Kids" not in node:
                return [{**inherited, **node}]
            return [p for kid in self.get(node["Kids"]) for p in walk(self.get(kid), inherited)]

        return walk(roots[0], {})


def to_unicode(text: bytes) -> dict[int, str]:
    out: dict[int, str] = {}

    def uni(b: bytes) -> str:
        return b.decode("utf-16-be", "replace")

    for kind, block in re.findall(rb"beginbf(char|range)(.*?)endbf", text, re.S):
        items = list(scan(block))
        step = 2 if kind == b"char" else 3
        for k in range(0, len(items) - step + 1, step):
            low = int.from_bytes(items[k], "big")
            if step == 2:
                out[low] = uni(items[k + 1])
                continue
            high, target = int.from_bytes(items[k + 1], "big"), items[k + 2]
            for n in range(low, high + 1):
                if isinstance(target, list):
                    out[n] = uni(target[n - low])
                else:
                    value = int.from_bytes(target, "big") + n - low
                    out[n] = uni(value.to_bytes(len(target), "big"))
    return out


@dataclass
class Font:
    name: str
    bytes_per_code: int
    chars: dict[int, str]
    widths: dict[int, float]
    default: float | None

    def glyphs(self, raw: bytes):
        w = self.bytes_per_code
        for k in range(0, len(raw) - w + 1, w):
            code = int.from_bytes(raw[k : k + w], "big")
            char = self.chars.get(code, "")
            if not char or any(ord(c) < 32 for c in char):
                char = UNKNOWN
            yield code, char, self.widths.get(code, self.default)


def load_font(doc: Document, value) -> Font:
    f = doc.get(value)
    name = str(f.get("BaseFont", f.get("Subtype", "?")))
    chars: dict[int, str] = {}
    if f.get("Subtype") == "Type0":
        child = doc.get(doc.get(f["DescendantFonts"])[0])
        widths: dict[int, float] = {}
        table, k = doc.get(child.get("W")) or [], 0
        while k < len(table):
            first, second = int(table[k]), doc.get(table[k + 1])
            if isinstance(second, list):
                widths.update({first + n: w / 1000 for n, w in enumerate(second)})
                k += 2
            else:
                widths.update({n: table[k + 2] / 1000 for n in range(first, int(second) + 1)})
                k += 3
        if "ToUnicode" in f and f.get("Encoding") == "Identity-H":
            chars = to_unicode(doc.stream(f["ToUnicode"]))
        return Font(name, 2, chars, widths, float(child.get("DW", 1000)) / 1000)
    scale = float(doc.get(f["FontMatrix"])[0]) if f.get("Subtype") == "Type3" else 0.001
    first = int(f.get("FirstChar", 0))
    widths = {first + n: doc.get(w) * scale for n, w in enumerate(doc.get(f.get("Widths")) or [])}
    described = doc.get(f.get("FontDescriptor")) or {}
    encoding = doc.get(f.get("Encoding"))
    if "FontFile" in described:  # the font program's own encoding, from its clear-text part
        clear = doc.stream(described["FontFile"]).split(b"eexec", 1)[0]
        for code, glyph in re.findall(rb"dup\s+(\d+)\s*/(\S+)\s+put", clear):
            chars[int(code)] = glyph_name(glyph.decode("latin-1"))
        if b"StandardEncoding def" in clear:
            chars = dict(ASCII_NAMES)
    elif not described or isinstance(encoding, Name) or not int(described.get("Flags", 4)) & 4:
        chars = dict(ASCII_NAMES)
    if isinstance(encoding, dict):
        code = 0
        for item in doc.get(encoding.get("Differences")) or []:
            if isinstance(item, float):
                code = int(item)
            else:
                chars[code] = glyph_name(item)
                code += 1
    if "ToUnicode" in f:
        chars.update(to_unicode(doc.stream(f["ToUnicode"])))
    return Font(name, 1, chars, widths, None)


def glyph_name(name: str) -> str:
    if m := re.fullmatch(r"uni([0-9A-F]{4})", name):
        return chr(int(m.group(1), 16))
    return NAMES.get(name, "")


@dataclass(frozen=True)
class Glyph:
    c: str
    x0: float
    x1: float
    y: float
    size: float
    font: str


def times(a, b):
    return (
        a[0] * b[0] + a[1] * b[2],
        a[0] * b[1] + a[1] * b[3],
        a[2] * b[0] + a[3] * b[2],
        a[2] * b[1] + a[3] * b[3],
        a[4] * b[0] + a[5] * b[2] + b[4],
        a[4] * b[1] + a[5] * b[3] + b[5],
    )


IDENTITY = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
ARGS = {
    "cm": 6, "Tf": 2, "Td": 2, "TD": 2, "Tm": 6, "TL": 1, "Tc": 1, "Tw": 1, "Tz": 1, "Ts": 1,
    "Tj": 1, "TJ": 1, "'": 1, '"': 3,
}  # fmt: skip


def page_glyphs(doc: Document, page: dict, notes: Counter) -> list[Glyph]:
    """The page's own text in stream order. Text of a form (a figure) or turned text is counted in
    ``notes`` and left out."""
    resources = doc.get(page.get("Resources")) or {}
    table = doc.get(resources.get("Font")) or {}
    contents = page.get("Contents")
    if isinstance(contents, Ref) and isinstance(doc.get(contents), list):
        contents = doc.get(contents)
    parts = contents if isinstance(contents, list) else [contents]
    content = b"\n".join(doc.stream(p) for p in parts)
    if re.search(rb"(?<![A-Za-z0-9/])BI\s.*?\sID\s", content, re.S):
        raise PdfError("inline image")
    fonts: dict[str, Font] = {}
    out: list[Glyph] = []
    ctm = tm = tlm = IDENTITY
    font, size = None, 0.0
    lead = tc = tw = rise = 0.0
    tz = 1.0
    saved, args = [], []

    def show(raw: bytes):
        nonlocal tm
        if font is None:
            raise PdfError("text with no font")
        for code, char, width in font.glyphs(raw):
            m = times(times((size * tz, 0.0, 0.0, size, 0.0, rise), tm), ctm)
            step = (width or 0.0) * size
            if abs(m[1]) > 1e-6 * abs(m[0]) or m[0] <= 0 or m[3] <= 0:
                notes["turned_glyphs"] += 1
            elif char != " ":
                if width is None:
                    notes["glyphs_with_no_width"] += 1
                if char == UNKNOWN:
                    notes["glyphs_with_no_unicode"] += 1
                c = UNKNOWN if width is None else char
                out.append(Glyph(c, m[4], m[4] + (width or 0.0) * m[0], m[5], m[3], font.name))
            space = tw if code == 32 and font.bytes_per_code == 1 else 0.0
            tm = times((1.0, 0.0, 0.0, 1.0, (step + tc + space) * tz, 0.0), tm)

    def line(x: float, y: float):
        nonlocal tm, tlm
        tm = tlm = times((1.0, 0.0, 0.0, 1.0, x, y), tlm)

    for item in scan(content):
        if not isinstance(item, str) or isinstance(item, Name):
            args.append(item)
            continue
        if item in ARGS and len(args) < ARGS[item]:
            raise PdfError("operands")
        a = args[-ARGS[item] :] if item in ARGS else args
        args = []
        if item == "q":
            saved.append((ctm, font, size, lead, tc, tw, tz, rise))
        elif item == "Q":
            if not saved:
                raise PdfError("unmatched restore")
            ctm, font, size, lead, tc, tw, tz, rise = saved.pop()
        elif item == "cm":
            ctm = times(tuple(a), ctm)
        elif item == "BT":
            tm = tlm = IDENTITY
        elif item == "Tf":
            if a[0] not in fonts:
                fonts[a[0]] = load_font(doc, table[a[0]])
            font, size = fonts[a[0]], a[1]
        elif item == "Td":
            line(*a)
        elif item == "TD":
            lead = -a[1]
            line(*a)
        elif item == "Tm":
            tm = tlm = tuple(a)
        elif item == "TL":
            lead = a[0]
        elif item == "T*":
            line(0.0, -lead)
        elif item == "Tc":
            tc = a[0]
        elif item == "Tw":
            tw = a[0]
        elif item == "Tz":
            tz = a[0] / 100
        elif item == "Ts":
            rise = a[0]
        elif item == "Tj":
            show(a[0])
        elif item == "TJ":
            for part in a[0]:
                if isinstance(part, bytes):
                    show(part)
                else:
                    tm = times((1.0, 0.0, 0.0, 1.0, -part / 1000 * size * tz, 0.0), tm)
        elif item in ("'", '"'):
            if item == '"':
                tw, tc = a[0], a[1]
            line(0.0, -lead)
            show(a[-1])
        elif item == "Do":
            notes["forms_or_images_not_read"] += 1
    return out


@dataclass
class Line:
    y: float
    size: float
    x0: float
    x1: float
    glyphs: list[tuple[str, str, str, float, float, float, str]] = field(default_factory=list)
    # each glyph: text, level, gap before it, x, baseline, size, font


def lines(glyphs: list[Glyph]) -> list[Line]:
    """Glyphs in stream order, cut into lines by their places, with levels and gaps."""
    rows: list[list[Glyph]] = []
    for g in glyphs:
        if rows:
            p = rows[-1][-1]
            big = max(x.size for x in (*rows[-1], g))
            if abs(g.y - p.y) <= 0.6 * big and g.x0 >= p.x1 - 3 * big:
                rows[-1].append(g)
                continue
        rows.append([g])
    body = Counter(round(g.size, 1) for g in glyphs).most_common(1)[0][0] if glyphs else 0.0
    return [_line(row, body) for row in rows]


def _line(row: list[Glyph], body: float) -> Line:
    big = max(g.size for g in row)
    heights = Counter(round(g.y, 1) for g in row if g.size > 0.85 * big)
    base = heights.most_common(1)[0][0]
    loose = big < 0.85 * body and len(row) < 4  # a script with no base glyph on its line
    out = Line(base, big, row[0].x0, max(g.x1 for g in row))
    for k, g in enumerate(row):
        shift, small = (g.y - base) / big, g.size < 0.9 * big
        if loose:
            level = "sup"
        elif abs(shift) < 0.06:
            level = "base"
        elif small and 0.15 < shift < 0.6:
            level = "sup"
        elif small and -0.5 < shift <= -0.06:
            level = "sub"
        else:
            level = "odd"
        if k == 0:
            gap = "line"
        else:
            space = (g.x0 - row[k - 1].x1) / (big if not loose else body)
            gap = "tight" if space < 0.08 else "thin" if space < 0.2 else "space"
        out.glyphs.append(
            (g.c, level, gap, round(g.x0, 2), round(g.y, 2), round(g.size, 2), g.font)
        )
    return out


def pages(data: bytes, wanted: list[int]) -> tuple[dict[int, list[Line]], dict[int, dict]]:
    doc = Document(data)
    listed = doc.page_list()
    out, notes = {}, {}
    for n in wanted:
        if not 1 <= n <= len(listed):
            raise PdfError("no such page")
        count: Counter = Counter()
        out[n] = lines(page_glyphs(doc, listed[n - 1], count))
        notes[n] = dict(sorted(count.items()))
    return out, notes
