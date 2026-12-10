"""Per-page text of the preprint, for the revalidation only (v0.5.23 lock-spec, section 3).

    python -I -B pdf_pages.py PDF OUT.txt

Standard library only: it expands the object streams, follows the page tree, inflates each page's
content and maps the glyph codes of every text operator through its font's ToUnicode CMap. The
output is a working file under .cache/ (the preprint's text never enters git)."""

import re
import sys
import zlib

data = open(sys.argv[1], "rb").read()
objs = {}
for m in re.finditer(rb"(\d+) 0 obj(.*?)endobj", data, re.S):
    objs[int(m.group(1))] = m.group(2)


def stream(body):
    m = re.search(rb"stream\r?\n(.*?)\r?\nendstream", body, re.S)
    if not m:
        return b""
    raw = m.group(1)
    if b"FlateDecode" in body:
        try:
            return zlib.decompress(raw)
        except Exception:
            return b""
    return raw


for b in list(objs.values()):
    if re.search(rb"/Type\s*/ObjStm", b):
        s = stream(b)
        N = int(re.search(rb"/N\s+(\d+)", b).group(1))
        F = int(re.search(rb"/First\s+(\d+)", b).group(1))
        hdr = [int(x) for x in s[:F].split()]
        offs = [(hdr[2 * i], hdr[2 * i + 1]) for i in range(N)]
        for i, (on, oo) in enumerate(offs):
            end = offs[i + 1][1] if i + 1 < N else len(s) - F
            objs.setdefault(on, s[F + oo : F + end])


def ref(b, key):
    m = re.search(rb"/" + key + rb"\s*(\d+) 0 R", b)
    return int(m.group(1)) if m else None


def cmap(n):
    s = stream(objs[n])
    mp = {}
    width = 1
    for blk in re.findall(rb"beginbfchar(.*?)endbfchar", s, re.S):
        for a, u in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", blk):
            mp[int(a, 16)] = bytes.fromhex(u.decode()).decode("utf-16-be", "replace")
            width = len(a) // 2
    for blk in re.findall(rb"beginbfrange(.*?)endbfrange", s, re.S):
        for a, z, u in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", blk):
            lo, hi, base = int(a, 16), int(z, 16), int(u, 16)
            width = len(a) // 2
            for k in range(lo, hi + 1):
                mp[k] = chr(base + k - lo)
    return mp, width


def kids(n):
    b = objs[n]
    if re.search(rb"/Type\s*/Pages", b):
        out = []
        for r in re.findall(rb"(\d+) 0 R", re.search(rb"/Kids\s*\[(.*?)\]", b, re.S).group(1)):
            out += kids(int(r))
        return out
    return [n]


root = [
    n for n, b in objs.items() if re.search(rb"/Type\s*/Pages", b) and not re.search(rb"/Parent", b)
][0]


def litstr(s):
    out = bytearray()
    i = 0
    while i < len(s):
        c = s[i]
        if c == 0x5C and i + 1 < len(s):
            i += 1
            c2 = s[i]
            if 0x30 <= c2 <= 0x37:
                j = i
                v = 0
                while j < len(s) and j < i + 3 and 0x30 <= s[j] <= 0x37:
                    v = v * 8 + s[j] - 0x30
                    j += 1
                out.append(v & 0xFF)
                i = j
                continue
            out += {0x6E: b"\n", 0x72: b"", 0x74: b"\t"}.get(c2, bytes([c2]))
        else:
            out.append(c)
        i += 1
    return bytes(out)


out = open(sys.argv[2], "w", encoding="utf-8", newline="\n")
for pi, n in enumerate(kids(root), 1):
    b = objs[n]
    res = objs[ref(b, rb"Resources")] if ref(b, rb"Resources") else b
    fd = re.search(rb"/Font\s*(<<.*?>>|\d+ 0 R)", res, re.S).group(1)
    if fd.endswith(b"R"):
        fd = objs[int(fd.split()[0])]
    fonts = {}
    for name, r in re.findall(rb"/(\w+)\s+(\d+) 0 R", fd):
        fb = objs[int(r)]
        tu = ref(fb, rb"ToUnicode")
        fonts[name] = cmap(tu) if tu else ({}, 1)
    cs = re.search(rb"/Contents\s*(\[.*?\]|\d+ 0 R)", b, re.S).group(1)
    content = b"".join(stream(objs[int(r)]) for r in re.findall(rb"(\d+) 0 R", cs))
    out.write(f"===== PAGE {pi} =====\n")
    cur = ({}, 1)
    line = []

    def dec(raw, cur):
        mp, w = cur
        s = []
        for k in range(0, len(raw) - w + 1, w):
            code = int.from_bytes(raw[k : k + w], "big")
            s.append(mp.get(code, "?" if mp else chr(code)))
        return "".join(s)

    tokre = re.compile(
        rb"/(\w+)\s+[\d.]+\s+Tf|\[((?:[^\]\\]|\\.)*)\]\s*TJ|<([0-9A-Fa-f]*)>\s*Tj|\(((?:[^)\\]|\\.)*)\)\s*Tj|(-?[\d.]+)\s+(-?[\d.]+)\s+(Td|TD)|(T\*|ET)|(-?[\d.]+\s+){5}(-?[\d.]+)\s+Tm",
        re.S,
    )
    for t in tokre.finditer(content):
        if t.group(1):
            cur = fonts.get(t.group(1), ({}, 1))
        elif t.group(2) is not None:
            for p in re.finditer(
                rb"<([0-9A-Fa-f]*)>|\(((?:[^)\\]|\\.)*)\)|(-?[\d.]+)", t.group(2), re.S
            ):
                if p.group(1) is not None:
                    line.append(dec(bytes.fromhex(p.group(1).decode()), cur))
                elif p.group(2) is not None:
                    line.append(dec(litstr(p.group(2)), cur))
                elif p.group(3) and float(p.group(3)) < -200:
                    line.append(" ")
        elif t.group(3) is not None:
            line.append(dec(bytes.fromhex(t.group(3).decode()), cur))
        elif t.group(4) is not None:
            line.append(dec(litstr(t.group(4)), cur))
        elif t.group(7):
            if abs(float(t.group(6))) > 1:
                out.write("".join(line) + "\n")
                line = []
            else:
                line.append(" ")
        else:
            if line:
                out.write("".join(line) + "\n")
                line = []
    if line:
        out.write("".join(line) + "\n")
