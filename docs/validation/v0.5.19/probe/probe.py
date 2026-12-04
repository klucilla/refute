"""v0.5.19 block DP (PROBE-V0519, #218, #224): an exploratory probe of the exposure archive.

One guarded reader over the roots of PROBE-V0519 item 2: this repository's git objects (unpacked),
the Drive archive, ``.cache/`` (which holds the Zenodo records' files already on disk). It reads no
TIC list and compares nothing to any TIC. It reports only counts and sizes: bytes by format and by
container; layers that cannot be decompressed, and why; the distinct integers of 1 to 10
significant digits found in the encodings of ``README.md`` (by digit count: ``M_d``); the size of
the 8-byte set; B4; the projected chance loss; the frozen set's size; time and CPU. The question,
the choices and the decision rule are in ``README.md`` beside this file, committed and pushed
before any run. Labels: ``exploratory``, ``method_status: not_validated``.

    probe.py plan  --state <dir>
    probe.py run   --state <dir>
    probe.py merge --state <dir> --out <json>
"""

from __future__ import annotations

import argparse
import bz2
import concurrent.futures as cf
import datetime
import gzip
import hashlib
import io
import json
import lzma
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import zipfile
import zlib
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
DRIVE = "K:/Meu Drive/Pessoal/Projetos/refute"
DRAFT = ROOT / "docs" / "validation" / "v0.5.19" / "lock" / "draft" / "scan-draft.json"
DIGITS = 10  # the sets hold the integers 1 .. 10**DIGITS - 1 (1 to 10 significant digits)
CHUNK = 32 * 2**20  # a layer is scanned in chunks of 32 MiB
CARRY = 4096  # bytes carried into the next chunk, so a run or window across the boundary is seen
SMALL = 256 * 2**20  # a file up to this size is read whole: hashed first, then scanned
MEMORY = 512 * 2**20  # a member up to this size stays in memory; above it, it is spooled to disk
MEMBER_CAP = 4 * 2**30  # a member is expanded up to 4 GiB
TOTAL_CAP = 32 * 2**30  # one top-level file (or git object) is expanded up to 32 GiB in all
MAX_DEPTH = 8  # a container nested deeper than this is scanned raw, not expanded
UNIT_BYTES, UNIT_FILES = 64 * 2**20, 400  # files are grouped into units of at most this size
GIT_OBJECTS, GIT_BYTES = 2000, 256 * 2**20  # git objects are read in units of at most this size
CONSOLIDATE, PART = 16_000_000, 32_000_000  # a unit's values are deduplicated, then spilled
CPU_CAP, STOP_AT = 3 * 3600.0, 0.8  # PROBE-V0519: at most 3 CPU-h; the run stops at 80 % of it
BATCH_S = 25 * 60  # a batch submits work for at most 25 minutes, then drains
B4_KINDS = ("numpy", "pickle")
B4_BITS = 2**32  # the 4-byte family (B4 layers only) is kept in a bitmap of every uint32
FAMILIES = ("A", "F", "I")  # decimal text; float64; int64 (sorted value parts per unit)
GAP_SCHEMA = "refute-v0519-gap-disposition-1"
B4_MAX, LOSS_MAX = 500_000_000, 0.20  # PROBE-V0519 item 3: 0.5 GB; 20 %
RECORD_MAX = 100 * 2**20 - 2**16  # GitHub blocks a file above 100 MiB; 64 KiB left for a header
REPO_MAX = 10**9  # GitHub: "ideally less than 1 GB"
ENV = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0")
EMPTY = np.zeros(0, np.uint64)
POW10 = np.array([10**k for k in range(DIGITS)], dtype=np.uint64)
LABELS = ["exploratory", "method_status: not_validated"]

# --- the guard: a path or member name that may hold a secret is never opened -------------------

SECRET_PARTS = ("gnupg", "keyring", "credential", "secret", "token", "private-keys", "seguran")
SECRET_DIRS = {".ssh", "ssh"}
SECRET_NAME = re.compile(
    r"(^id_(rsa|dsa|ecdsa|ed25519)|_(rsa|dsa|ecdsa|ed25519)(\.pub)?$|known_hosts|authorized_keys|"
    r"^\.env$|^\.env\.|^\.netrc$|^_netrc$|git-credentials|secring|pubring|trustdb|"
    r"^user-data$|^meta-data$|^network-config$|-seed(-[0-9]+)?\.iso$|"
    r"\.(key|pem|pfx|p12|ppk|kdbx|gpg|kbx|asc|jks|keystore)$)",
    re.I,
)


def guarded(path: str) -> bool:
    """By name only: a folder or name with ``gnupg``, ``keyring``, ``credential``, ``secret``,
    ``token``, ``private-keys`` or ``seguran`` in it, a ``.ssh`` folder, or a key or credential
    file name (``gap_superset.SECRET_NAME``)."""
    parts = [p for p in re.split(r"[\\/]", path) if p]
    for p in parts:
        c = p.casefold()
        if c in SECRET_DIRS or any(s in c for s in SECRET_PARTS):
            return True
    return bool(parts) and bool(SECRET_NAME.search(parts[-1]))


def real(p: str | Path) -> str:
    return os.path.normcase(os.path.realpath(str(p)))


def inside(p: str, roots: list[str]) -> bool:
    r = real(p)
    return any(r == x or r.startswith(x.rstrip(os.sep) + os.sep) for x in roots)


# --- formats, by first bytes -------------------------------------------------------------------

MAGIC = (
    (b"PK\x03\x04", "zip"), (b"PK\x05\x06", "zip"), (b"\x1f\x8b", "gzip"), (b"BZh", "bzip2"),
    (b"\xfd7zXZ\x00", "xz"), (b"%PDF", "pdf"), (b"\x93NUMPY", "numpy"),
    (b"# v2 git bundle\n", "git-bundle"), (b"# v3 git bundle\n", "git-bundle"),
    (b"PACK\x00\x00\x00", "git-pack"), (b"(\xb5/\xfd", "zstd"), (b"7z\xbc\xaf\x27\x1c", "7z"),
    (b"Rar!\x1a\x07", "rar"), (b"\x04\x22\x4d\x18", "lz4"), (b"\xff\x06\x00\x00sNaPpY", "snappy"),
    (b"PAR1", "parquet"), (b"\x89HDF\r\n\x1a\n", "hdf5"), (b"SQLite format 3\x00", "sqlite"),
    (b"SIMPLE  =", "fits"), (b"\x89PNG", "png"), (b"\xff\xd8\xff", "jpeg"), (b"GIF8", "gif"),
    (b"ARROW1", "arrow"), (b"MATLAB 5.0", "matlab"), (b"\x7fELF", "elf"), (b"MZ", "pe"),
)  # fmt: skip
CONTAINERS = ("zip", "gzip", "bzip2", "xz", "tar", "pdf")
NO_READER = ("zstd", "7z", "rar", "lz4", "snappy")
OPENERS = {"gzip": gzip.GzipFile, "bzip2": bz2.BZ2File, "xz": lzma.LZMAFile}


def kind_of(head: bytes) -> str:
    for magic, kind in MAGIC:
        if head.startswith(magic):
            return kind
    if len(head) >= 262 and head[257:262] == b"ustar":
        return "tar"
    if len(head) >= 2 and head[0] == 0x80 and 2 <= head[1] <= 5:
        return "pickle"
    return "binary" if b"\0" in head else "text"


# --- the kernel: integers of 1 .. 10**DIGITS - 1 in one buffer ----------------------------------


def runs(src: np.ndarray, base: int, keep_start: bool, keep_end: bool, long: Counter,
         lo: int = 0) -> np.ndarray:  # fmt: skip
    """Maximal runs of the digit code units ``base`` .. ``base + 9`` in ``src`` (bytes or UTF-16
    code units), leading zeros stripped: the value of each run with 1 to 10 significant digits. A
    run touching an edge of ``src`` that is not an edge of the layer is left to the neighbouring
    chunk. Runs of more than 10 significant digits that end after ``lo`` (the carried part) are
    counted in ``long`` by length (20 means 20 or more)."""
    if src.size == 0:
        return EMPTY
    isd = (src >= base) & (src <= base + 9)
    if not isd.any():
        return EMPTY
    d = np.diff(isd.view(np.int8), prepend=np.int8(0), append=np.int8(0))
    starts, ends = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    keep = np.ones(starts.size, bool)
    if not keep_start:
        keep &= starts > 0
    if not keep_end:
        keep &= ends < src.size
    starts, ends = starts[keep], ends[keep]
    nz = np.flatnonzero(isd & (src != base))
    k = np.searchsorted(nz, starts)
    first = np.full(starts.size, src.size, np.int64)
    ok = k < nz.size
    first[ok] = nz[k[ok]]
    has = first < ends
    sig = ends - first
    big = has & (sig > DIGITS) & (ends > lo)
    if big.any():
        for length, c in enumerate(np.bincount(np.minimum(sig[big], 20))):
            if c:
                long[int(length)] += int(c)
    sel = has & (sig <= DIGITS)
    s, e = first[sel], ends[sel]
    val = np.zeros(s.size, np.uint64)
    for j in range(DIGITS):
        idx = e - 1 - j
        m = idx >= s
        if not m.any():
            break
        val[m] += (src[idx[m]].astype(np.uint64) - np.uint64(base)) * POW10[j]
    return val


EXP = re.compile(rb"(?<![0-9A-Za-z_.])([0-9]+)(?:\.([0-9]*))?[eE]\+?([0-9]{1,3})(?![0-9])")


def exponents(buf: bytes, keep_start: bool, keep_end: bool) -> np.ndarray:
    """A decimal mantissa with a non-negative exponent (``1.2345e+08``, NumPy's ``savetxt``
    default): its value when it is an integer of 1 .. 10**DIGITS - 1."""
    out = []
    if b"e" not in buf and b"E" not in buf:
        return EMPTY
    for m in EXP.finditer(buf):
        if (not keep_start and m.start() == 0) or (not keep_end and m.end() == len(buf)):
            continue
        ip, fp, ex = m.group(1), m.group(2) or b"", int(m.group(3))
        mant, shift = int(ip + fp), ex - len(fp)
        if mant == 0 or shift >= DIGITS:
            continue
        if shift >= 0:
            v = mant * 10**shift
        else:
            q, r = divmod(mant, 10**-shift)
            if r:
                continue
            v = q
        if 1 <= v < 10**DIGITS:
            out.append(v)
    return np.array(out, dtype=np.uint64)


def f8(b: np.ndarray) -> np.ndarray:
    """Every 8-byte window, both byte orders, any alignment, read as an IEEE float64 whose value
    is an integer of 1 .. 10**DIGITS - 1 (prefiltered: such a value has its two lowest mantissa
    bytes zero and its top byte 0x3F to 0x42)."""
    n, out = b.size, []
    if n < 8:
        return EMPTY
    for order in "<>":
        if order == "<":
            top, z0, z1 = b[7:], b[: n - 7], b[1 : n - 6]
        else:
            top, z0, z1 = b[: n - 7], b[7:], b[6 : n - 1]
        s = np.flatnonzero((z0 == 0) & (z1 == 0) & (top >= 0x3F) & (top <= 0x42))
        if s.size:
            w = np.ascontiguousarray(b[s[:, None] + np.arange(8)])
            v = w.view(order + "f8").ravel()
            m = (v >= 1) & (v < 10**DIGITS) & (v == np.floor(v))
            out.append(v[m].astype(np.uint64))
    return np.concatenate(out) if out else EMPTY


def i8(b: np.ndarray) -> np.ndarray:
    """Every 8-byte window, both byte orders, any alignment, read as an integer of
    1 .. 10**DIGITS - 1 (its three high bytes zero, its fourth at most 2, some low byte not
    zero)."""
    n, out = b.size, []
    if n < 8:
        return EMPTY
    cs = np.concatenate(([0], np.cumsum(b != 0, dtype=np.int64)))
    w = np.uint64(256)
    for order in "<>":
        if order == "<":
            high = (b[5 : n - 2] == 0) & (b[6 : n - 1] == 0) & (b[7:] == 0) & (b[4 : n - 3] <= 2)
            low = (cs[5 : n - 2] - cs[: n - 7]) > 0
            lo_at = [0, 1, 2, 3, 4]
        else:
            high = (
                (b[: n - 7] == 0) & (b[1 : n - 6] == 0) & (b[2 : n - 5] == 0) & (b[3 : n - 4] <= 2)
            )
            low = (cs[8:] - cs[3 : n - 4]) > 0
            lo_at = [7, 6, 5, 4, 3]
        s = np.flatnonzero(high & low)
        if s.size:
            v = np.zeros(s.size, np.uint64)
            for k, at in enumerate(lo_at):
                v += b[s + at].astype(np.uint64) * w ** np.uint64(k)
            out.append(v[(v >= 1) & (v < 10**DIGITS)])
    return np.concatenate(out) if out else EMPTY


def b4_windows(b: np.ndarray) -> np.ndarray:
    """Every 4-byte window, both byte orders, any alignment, as an unsigned integer."""
    n = b.size
    if n < 4:
        return np.zeros(0, np.uint32)
    x = b.astype(np.uint32)
    le = x[: n - 3] | (x[1 : n - 2] << 8) | (x[2 : n - 1] << 16) | (x[3:] << 24)
    be = (x[: n - 3] << 24) | (x[1 : n - 2] << 16) | (x[2 : n - 1] << 8) | x[3:]
    return np.concatenate((le, be))


def b4(b: np.ndarray) -> np.ndarray:
    """The distinct values above 0 of ``b4_windows``."""
    v = np.unique(b4_windows(b))
    return v[v > 0]


_BITMAPS: dict = {}


def worker_bitmap(bdir: Path) -> np.memmap:
    """This worker's 2**32-bit bitmap of the 4-byte family (a file in ``bdir``, one per process
    and thread, so no two writers share one): value v is byte v >> 3, bit v & 7."""
    key = (os.getpid(), threading.get_ident(), str(bdir))
    bm = _BITMAPS.get(key)
    if bm is None:
        bdir.mkdir(parents=True, exist_ok=True)
        path = bdir / f"{os.getpid()}-{threading.get_ident()}.u8"
        mode = "r+" if path.exists() else "w+"
        bm = _BITMAPS[key] = np.memmap(path, dtype=np.uint8, mode=mode, shape=(B4_BITS // 8,))
    return bm


def close_bitmaps() -> None:
    for bm in _BITMAPS.values():
        bm.flush()
    _BITMAPS.clear()


def set_b4(bm: np.ndarray, v: np.ndarray) -> None:
    """Values into the bitmap without sorting: one pass per bit position, so that repeated
    indices all write the same byte value."""
    v = v[v > 0]
    low = (v & np.uint32(7)).astype(np.uint8)
    idx = (v >> np.uint32(3)).astype(np.int64)
    for k in range(8):
        sel = idx[low == k]
        if sel.size:
            bm[sel] |= np.uint8(1 << k)


class Acc:
    """A unit's values by family, deduplicated and spilled to part files, so that a worker's
    memory stays bounded whatever the data. A part is sorted, delta-encoded and compressed. The
    4-byte family goes to the worker's bitmap in ``bdir`` instead."""

    def __init__(self, units_dir: Path, uid: str, bdir: Path | None = None) -> None:
        self.dir, self.uid = units_dir, uid
        self.bdir = units_dir.parent / "b4map" if bdir is None else bdir
        self.buf = {f: [] for f in FAMILIES}
        self.n = dict.fromkeys(FAMILIES, 0)
        self.parts: list[list[str]] = []
        self.written = dict.fromkeys(FAMILIES, 0)
        self.b4_bytes = 0

    def add_b4(self, b: np.ndarray) -> None:
        set_b4(worker_bitmap(self.bdir), b4_windows(b))
        self.b4_bytes += b.size

    def add(self, f: str, arr: np.ndarray) -> None:
        if not arr.size:
            return
        self.buf[f].append(arr)
        self.n[f] += arr.size
        if self.n[f] > CONSOLIDATE:
            u = np.unique(np.concatenate(self.buf[f]))
            self.buf[f], self.n[f] = [u], u.size
            if u.size > PART:
                self.flush(f)

    def flush(self, f: str) -> None:
        if not self.buf[f]:
            return
        u = np.unique(np.concatenate(self.buf[f]))
        self.buf[f], self.n[f] = [], 0
        if not u.size:
            return
        name = f"{self.uid}.{len(self.parts):04d}.npz"
        self.dir.mkdir(parents=True, exist_ok=True)
        tmp = self.dir / f"{name}.tmp.npz"
        np.savez_compressed(tmp, v=np.diff(u, prepend=u.dtype.type(0)))
        os.replace(tmp, self.dir / name)
        self.parts.append([f, name])
        self.written[f] += int(u.size)

    def close(self) -> list[list[str]]:
        for f in FAMILIES:
            self.flush(f)
        if self.b4_bytes:
            worker_bitmap(self.bdir).flush()
        return self.parts


def load_part(units_dir: Path, name: str) -> np.ndarray:
    with np.load(units_dir / name) as z:
        v = z["v"]
    return np.cumsum(v, dtype=v.dtype)


def scan(buf: bytes, first: bool, last: bool, with_b4: bool, acc: Acc, long: Counter,
         lo: int = 0) -> None:  # fmt: skip
    """One chunk (the carried tail of the previous one, ``lo`` bytes, then new bytes)."""
    b = np.frombuffer(buf, np.uint8)
    acc.add("A", runs(b, 48, first, last, long, lo))
    if (b == 0).any():
        for p in (0, 1):
            m = (b.size - p) // 2
            if m:
                for order in "<>":
                    u2 = b[p : p + 2 * m].view(order + "u2")
                    acc.add("A", runs(u2, 48, first, last, long, max(0, lo - p) // 2))
    acc.add("A", exponents(buf, first, last))
    acc.add("F", f8(b))
    acc.add("I", i8(b))
    if with_b4:
        acc.add_b4(b)


def scan_name(name: str, ctx: Ctx) -> None:
    """A path or member name, as UTF-8 text, in the decimal family."""
    raw = name.encode("utf-8", "surrogateescape")
    ctx.name_bytes += len(raw)
    b = np.frombuffer(raw, np.uint8)
    ctx.acc.add("A", runs(b, 48, True, True, ctx.long))
    ctx.acc.add("A", exponents(raw, True, True))


# --- layers and containers -----------------------------------------------------------------------


class Src:
    """A layer's bytes: in memory, or a file (the original, or a spooled member)."""

    def __init__(self, name: str, data: bytes | None = None, path: str | None = None,
                 size: int = 0, temp: bool = False) -> None:  # fmt: skip
        self.name, self.data, self.path, self.temp = name, data, path, temp
        self.size = len(data) if data is not None else size

    def open(self):
        return io.BytesIO(self.data) if self.data is not None else open(self.path, "rb")  # noqa: SIM115

    def drop(self, tmp: Path) -> None:
        if self.temp and self.path:
            p = Path(self.path).resolve()
            if tmp.resolve() not in p.parents:
                raise SystemExit(f"refused to delete {p}: not inside {tmp}")
            p.unlink()


class Ctx:
    """What one top-level file (or git object) yields: values into the unit's ``Acc``; counts and
    sizes only into the meta."""

    def __init__(self, tmp: Path, acc: Acc) -> None:
        self.tmp, self.acc, self.long = tmp, acc, Counter()
        self.formats, self.containers, self.partial = Counter(), Counter(), {}
        self.guarded, self.b4, self.expanded, self.layers = [0, 0], 0, 0, 0
        self.deferred, self.name_bytes = [], 0

    def part(self, reason: str, size: int) -> None:
        c = self.partial.setdefault(reason, [0, 0])
        c[0], c[1] = c[0] + 1, c[1] + int(size)

    def guard_hit(self, size: int) -> None:
        self.guarded = [self.guarded[0] + 1, self.guarded[1] + int(size)]

    def meta(self) -> dict:
        return {"formats": dict(self.formats), "containers": dict(self.containers),
                "partial": self.partial, "guarded": self.guarded, "b4": self.b4,
                "long": {str(k): v for k, v in sorted(self.long.items())}, "layers": self.layers,
                "deferred": self.deferred, "name_bytes": self.name_bytes}  # fmt: skip


def scan_stream(f, ctx: Ctx, with_b4: bool, hasher=None) -> int:
    """A layer read once, in chunks with a carried tail; returns its size."""
    carry, first, size = b"", True, 0
    cur = f.read(CHUNK)
    while cur:
        if hasher:
            hasher.update(cur)
        size += len(cur)
        nxt = f.read(CHUNK)
        buf = carry + cur
        scan(buf, first, not nxt, with_b4, ctx.acc, ctx.long, len(carry))
        carry, first, cur = buf[-CARRY:], False, nxt
    return size


def materialize(f, name: str, ctx: Ctx) -> tuple[Src, str | None]:
    """A member's decompressed bytes, kept in memory or spooled to ``ctx.tmp``; what was read
    before an error or a cap is kept, and the error is returned."""
    buf, spool, size, err = io.BytesIO(), None, 0, None
    try:
        while True:
            d = f.read(CHUNK)
            if not d:
                break
            if size + len(d) > MEMBER_CAP:
                d, err = d[: MEMBER_CAP - size], "member size cap"
            size += len(d)
            if spool is None and size > MEMORY:
                ctx.tmp.mkdir(parents=True, exist_ok=True)
                fd, spool = tempfile.mkstemp(dir=ctx.tmp)
                os.write(fd, buf.getvalue())
                os.close(fd)
                buf = None
            if spool is None:
                buf.write(d)
            else:
                with open(spool, "ab") as out:
                    out.write(d)
            if err:
                break
    except Exception as exc:  # noqa: BLE001 (what was read is kept; the error is recorded)
        err = type(exc).__name__
    ctx.expanded += size
    if spool is None:
        return Src(name, data=buf.getvalue()), err
    return Src(name, path=spool, size=size, temp=True), err


def layer(src: Src, depth: int, ctx: Ctx, top: bool = False, hasher=None) -> None:
    """One layer: counted by format, scanned raw, then expanded if it is a container."""
    with src.open() as f:
        head = f.read(512)
    kind = kind_of(head)
    ctx.layers += 1
    ctx.formats[kind] += src.size
    with_b4 = kind in B4_KINDS
    if with_b4:
        ctx.b4 += src.size
    with src.open() as f:
        scan_stream(f, ctx, with_b4, hasher)
    if kind in CONTAINERS:
        if depth >= MAX_DEPTH:
            ctx.part(f"depth cap: {kind}", src.size)
        elif ctx.expanded >= TOTAL_CAP:
            ctx.part("total expansion cap", src.size)
        else:
            expand(kind, src, depth, ctx)
    elif kind in NO_READER:
        ctx.part(f"no reader: {kind}", src.size)
    elif kind in ("git-bundle", "git-pack"):
        if top and src.path:
            ctx.deferred.append([kind, src.path])
        else:
            ctx.part(f"{kind} inside a container", src.size)


def child(mem: Src, err: str | None, depth: int, ctx: Ctx, reason: str) -> None:
    if err:
        ctx.part(f"{reason}: {err}", mem.size)
    try:
        layer(mem, depth + 1, ctx)
    finally:
        mem.drop(ctx.tmp)


def expand(kind: str, src: Src, depth: int, ctx: Ctx) -> None:
    try:
        if kind in OPENERS:
            name = re.sub(r"\.(gz|bz2|xz|tgz)$", "", src.name)
            with src.open() as raw, OPENERS[kind](fileobj=raw) as f:
                mem, err = materialize(f, name, ctx)
            ctx.containers[kind] += mem.size
            child(mem, err, depth, ctx, kind)
        elif kind == "zip":
            expand_zip(src, depth, ctx)
        elif kind == "tar":
            with src.open() as raw, tarfile.open(fileobj=raw, mode="r|*") as tf:
                for m in tf:
                    if not m.isfile():
                        continue
                    if guarded(m.name):
                        ctx.guard_hit(m.size)
                        continue
                    scan_name(m.name, ctx)
                    mem, err = materialize(tf.extractfile(m), m.name, ctx)
                    ctx.containers["tar"] += mem.size
                    child(mem, err, depth, ctx, "tar member")
        elif kind == "pdf":
            expand_pdf(src, depth, ctx)
    except Exception as exc:  # noqa: BLE001 (the raw layer was scanned; the rest is partial)
        ctx.part(f"{kind} unreadable: {type(exc).__name__}", src.size)


def expand_zip(src: Src, depth: int, ctx: Ctx) -> None:
    with zipfile.ZipFile(io.BytesIO(src.data) if src.data is not None else src.path) as z:
        for info in z.infolist():
            if info.is_dir():
                continue
            if guarded(info.filename):
                ctx.guard_hit(info.file_size)
                continue
            scan_name(info.filename, ctx)
            if info.flag_bits & 0x1:
                ctx.part("encrypted zip member", info.compress_size)
                continue
            if ctx.expanded >= TOTAL_CAP:
                ctx.part("total expansion cap", info.compress_size)
                continue
            try:
                with z.open(info) as f:
                    mem, err = materialize(f, info.filename, ctx)
            except NotImplementedError:
                ctx.part(f"zip method {info.compress_type}", info.compress_size)
                continue
            ctx.containers["zip"] += mem.size
            child(mem, err, depth, ctx, "zip member")


PDF_FILTER = re.compile(rb"/(FlateDecode|Fl|[A-Za-z0-9]+Decode|DCT|AHx|A85|LZW|RL|CCF)\b")


def expand_pdf(src: Src, depth: int, ctx: Ctx) -> None:
    """Each stream whose first filter is FlateDecode is inflated and read as a layer; a stream
    with another first filter is partial (by filter name)."""
    if src.size > MEMBER_CAP:
        ctx.part("pdf above the member cap", src.size)
        return
    with src.open() as f:
        data = f.read()
    for i, m in enumerate(re.finditer(rb"(?<!end)stream\r?\n", data)):
        end = data.find(b"endstream", m.end())
        if end < 0:
            break
        head = data[max(0, m.start() - 1024) : m.start()]
        o = head.rfind(b"obj")
        filters = PDF_FILTER.findall(head[o:] if o >= 0 else head)
        if not filters:
            continue
        body = data[m.end() : end]
        if filters[0] not in (b"FlateDecode", b"Fl"):
            ctx.part(f"pdf filter {filters[0].decode()}", len(body))
            continue
        try:
            out = zlib.decompressobj().decompress(body, MEMBER_CAP)
        except zlib.error:
            ctx.part("pdf flate error", len(body))
            continue
        if len(filters) > 1:
            ctx.part("pdf filter chain after flate", len(out))
        ctx.expanded += len(out)
        ctx.containers["pdf flate"] += len(out)
        layer(Src(f"{src.name}#stream{i}", data=out), depth + 1, ctx)


# --- git --------------------------------------------------------------------------------------


def proc_cpu(p: subprocess.Popen) -> float:
    """CPU seconds of a finished child process (Windows: GetProcessTimes on its handle)."""
    if os.name != "nt":
        return 0.0
    import ctypes
    from ctypes import wintypes

    t = [wintypes.FILETIME() for _ in range(4)]
    ok = ctypes.windll.kernel32.GetProcessTimes(
        wintypes.HANDLE(int(p._handle)), *(ctypes.byref(x) for x in t)
    )
    if not ok:
        return 0.0
    return sum((x.dwHighDateTime << 32 | x.dwLowDateTime) for x in t[2:]) / 1e7


def git(args: list[str], data: bytes | None = None, stdin_path: str | None = None,
        check: bool = True) -> tuple[bytes, float]:  # fmt: skip
    """A git command (``safe.directory=*``: stores on the Drive) and its CPU seconds."""
    before = os.times()
    fh = open(stdin_path, "rb") if stdin_path else None  # noqa: SIM115
    try:
        p = subprocess.Popen(  # noqa: S603
            ["git", "-c", "safe.directory=*", *args],  # noqa: S607
            stdin=fh or (subprocess.PIPE if data is not None else subprocess.DEVNULL),
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=ENV,
        )  # fmt: skip
        out, err = p.communicate(data if fh is None else None)
    finally:
        if fh:
            fh.close()
    after = os.times()
    cpu = (
        proc_cpu(p)
        if os.name == "nt"
        else (
            after.children_user
            + after.children_system
            - before.children_user
            - before.children_system
        )
    )
    if check and p.returncode:
        raise subprocess.CalledProcessError(p.returncode, args, out, err)
    return out, max(0.0, cpu)


def batch(store: str, oids: list[str]) -> tuple[list[tuple[str, bytes]], float]:
    raw, cpu = git(["--git-dir", store, "cat-file", "--batch"],
                   data="".join(f"{o}\n" for o in oids).encode())  # fmt: skip
    pos, out = 0, []
    for _ in oids:
        nl = raw.index(b"\n", pos)
        oid, _kind, size = raw[pos:nl].decode().split()
        out.append((oid, raw[nl + 1 : nl + 1 + int(size)]))
        pos = nl + 2 + int(size)
    return out, cpu


def tree_entries(body: bytes):
    i = 0
    while i < len(body):
        sp = body.index(b" ", i)
        nul = body.index(b"\0", sp)
        yield (
            body[i:sp],
            body[sp + 1 : nul].decode("utf-8", "replace"),
            body[nul + 1 : nul + 21].hex(),
        )
        i = nul + 21


def common_dir(git_dir: str) -> str | None:
    try:
        out, _ = git(
            ["--git-dir", git_dir, "rev-parse", "--path-format=absolute", "--git-common-dir"]
        )
    except (subprocess.CalledProcessError, OSError):
        return None
    return real(out.decode().strip())


def alternates_ok(store: str, roots: list[str]) -> bool:
    """A store is read only if every alternate object folder it names is inside the roots."""
    f = Path(store) / "objects" / "info" / "alternates"
    if not f.exists():
        return True
    for ln in f.read_text(encoding="utf-8", errors="replace").splitlines():
        ln = ln.strip()
        if ln and not ln.startswith("#"):
            p = ln if os.path.isabs(ln) else os.path.join(store, "objects", ln)
            if not inside(p, roots):
                return False
    return True


def import_store(kind: str, path: str, state: Path) -> str | None:
    """A git bundle or a pack file outside a repository, unpacked into a temporary bare
    repository under ``state/git`` (its bases may be in this repository: alternates)."""
    work = state / "git" / hashlib.sha256(path.encode()).hexdigest()[:16]
    if (work / "imported").exists():
        return str(work)
    if work.exists():
        return None
    git(["init", "-q", "--bare", str(work)])
    (work / "objects" / "info" / "alternates").write_text(str(ROOT / ".git" / "objects") + "\n")
    try:
        if kind == "git-bundle":
            git(["--git-dir", str(work), "bundle", "unbundle", path])
        else:
            git(["--git-dir", str(work), "index-pack", "--stdin", "--fix-thin"], stdin_path=path)
    except (subprocess.CalledProcessError, OSError):
        return None
    (work / "imported").write_text("ok\n")
    return str(work)


def git_plan(state: Path, p: dict) -> dict:
    """Every object of every store, once (by object ID). Trees are parsed for names; a blob named
    by a guarded path anywhere (any tree entry, a guarded folder above it, any index) is never
    requested."""
    gp = state / "git-plan.json"
    if gp.exists():
        return json.loads(gp.read_text(encoding="utf-8"))
    roots = p["allowed"] + [real(state)]
    cpu, stores, failed = 0.0, {}, Counter()
    for d in p["git_dirs"]:
        c = common_dir(d)
        if not c:
            failed["git dir without a store"] += 1
        elif not inside(c, roots) or not alternates_ok(c, roots):
            failed["store outside the roots"] += 1
        else:
            stores.setdefault(c, d)
    for f in sorted((state / "units").glob("f*.json")):
        for rec in json.loads(f.read_text(encoding="utf-8"))["files"]:
            for kind, path in rec.get("deferred", []):
                w = import_store(kind, path, state)
                if w:
                    stores.setdefault(real(w), w)
                else:
                    failed[f"{kind} not unpacked"] += 1
    objs: dict[str, list] = {}
    for c in sorted(stores):
        out, t = git(["--git-dir", c, "cat-file", "--batch-all-objects", "--batch-check"])
        cpu += t
        for ln in out.decode().splitlines():
            oid, typ, size = ln.split()
            objs.setdefault(oid, [typ, int(size), c])
    trees = sorted(o for o, v in objs.items() if v[0] == "tree")
    kids: dict[str, list] = {}
    bad_trees, bad_blobs = set(), set()
    for i in range(0, len(trees), GIT_OBJECTS):
        by: dict[str, list] = {}
        for o in trees[i : i + GIT_OBJECTS]:
            by.setdefault(objs[o][2], []).append(o)
        for c, oids in by.items():
            got, t = batch(c, oids)
            cpu += t
            for oid, body in got:
                kids[oid] = []
                for mode, name, sub in tree_entries(body):
                    if mode == b"160000":
                        continue
                    kids[oid].append(sub)
                    if mode == b"40000" and guarded(name + "/x"):
                        bad_trees.add(sub)
                    elif mode != b"40000" and guarded(name):
                        bad_blobs.add(sub)
    todo = list(bad_trees)
    while todo:
        t = todo.pop()
        for sub in kids.get(t, []):
            kind = objs.get(sub, ["?"])[0]
            if kind == "tree" and sub not in bad_trees:
                bad_trees.add(sub)
                todo.append(sub)
            elif kind == "blob":
                bad_blobs.add(sub)
    empty = state / "empty-worktree"
    empty.mkdir(parents=True, exist_ok=True)
    for c in sorted(stores):
        for idx in [Path(c) / "index", *sorted((Path(c) / "worktrees").glob("*/index"))]:
            if not idx.exists():
                continue
            try:
                out, t = git(
                    [
                        "--git-dir",
                        str(idx.parent),
                        "--work-tree",
                        str(empty),
                        "ls-files",
                        "-s",
                        "-z",
                    ]
                )
            except (subprocess.CalledProcessError, OSError):
                failed["index not read"] += 1
                continue
            cpu += t
            for ent in out.split(b"\0"):
                if b"\t" in ent:
                    info, name = ent.split(b"\t", 1)
                    if guarded(name.decode("utf-8", "replace")):
                        bad_blobs.add(info.split()[1].decode())
    drive = [real(DRIVE)]
    units, by_store = [], {}
    for o in sorted(objs):
        if objs[o][0] == "blob" and o in bad_blobs:
            continue
        by_store.setdefault(objs[o][2], []).append(o)
    for c, oids in sorted(by_store.items()):
        cur, cur_b = [], 0
        for o in oids:
            if cur and (len(cur) >= GIT_OBJECTS or cur_b + objs[o][1] > GIT_BYTES):
                units.append({"store": c, "oids": cur, "drive": inside(c, drive)})
                cur, cur_b = [], 0
            cur.append(o)
            cur_b += objs[o][1]
        if cur:
            units.append({"store": c, "oids": cur, "drive": inside(c, drive)})
    by_type = Counter()
    for typ, size, _c in objs.values():
        by_type[typ + " objects"] += 1
        by_type[typ + " bytes"] += size
    bad = [o for o in bad_blobs if o in objs]
    g = {"stores": len(stores), "failed": dict(failed), "objects": dict(by_type),
         "guarded_blobs": [len(bad), sum(objs[o][1] for o in bad)], "cpu_s": cpu,
         "units": [{"id": f"g{i:06d}", **u} for i, u in enumerate(units)]}  # fmt: skip
    gp.write_text(json.dumps(g) + "\n", encoding="utf-8")
    return g


# --- units ------------------------------------------------------------------------------------


def write_meta(units_dir: Path, uid: str, meta: dict) -> None:
    units_dir.mkdir(parents=True, exist_ok=True)
    tmp = units_dir / f"{uid}.tmp.json"
    tmp.write_text(json.dumps(meta) + "\n", encoding="utf-8")
    os.replace(tmp, units_dir / f"{uid}.json")


def file_unit(unit: dict, state: str) -> dict:
    """Worker: one unit of files. A file is opened only after the guard, hashed (SHA-256 of its
    content), and not scanned again when the same content was already read in this unit."""
    t0, w0, st = time.process_time(), time.time(), Path(state)
    tmp, ud = st / "tmp" / str(os.getpid()), st / "units"
    acc, files, seen = Acc(ud, unit["id"]), [], set()
    for path, size in unit["files"]:
        rec = {"path": path, "size": size}
        if guarded(path) or guarded(os.path.realpath(path)):
            rec["guarded"] = True
            files.append(rec)
            continue
        ctx = Ctx(tmp, acc)
        scan_name(path, ctx)
        try:
            if size <= SMALL:
                with open(path, "rb") as f:
                    data = f.read()
                rec["size"], rec["sha256"] = len(data), hashlib.sha256(data).hexdigest()
                if rec["sha256"] in seen:
                    rec["dup"] = True
                    files.append(rec)
                    continue
                layer(Src(path, data=data, path=path), 0, ctx, top=True)
            else:
                h = hashlib.sha256()
                layer(Src(path, path=path, size=size), 0, ctx, top=True, hasher=h)
                rec["sha256"] = h.hexdigest()
        except OSError as exc:
            rec["error"] = type(exc).__name__
            files.append(rec)
            continue
        seen.add(rec["sha256"])
        rec.update(ctx.meta())
        files.append(rec)
    parts = acc.close()
    meta = {"id": unit["id"], "files": files, "parts": parts, "written": acc.written,
            "cpu_s": time.process_time() - t0, "wall_s": time.time() - w0}  # fmt: skip
    write_meta(ud, unit["id"], meta)
    return meta


def git_unit(unit: dict, state: str) -> dict:
    """Worker: a unit of git objects of one store, each read as a layer of depth 1."""
    t0, w0, st = time.process_time(), time.time(), Path(state)
    ud = st / "units"
    acc = Acc(ud, unit["id"])
    ctx = Ctx(st / "tmp" / str(os.getpid()), acc)
    got, gcpu = batch(unit["store"], unit["oids"])
    for oid, body in got:
        ctx.expanded = 0
        ctx.containers["git object"] += len(body)
        layer(Src(f"git:{oid}", data=body), 1, ctx)
    parts = acc.close()
    meta = {"id": unit["id"], "objects": len(got), "bytes": sum(len(b) for _, b in got),
            **ctx.meta(), "parts": parts, "written": acc.written,
            "cpu_s": time.process_time() - t0 + gcpu, "wall_s": time.time() - w0}  # fmt: skip
    write_meta(ud, unit["id"], meta)
    return meta


# --- plan -------------------------------------------------------------------------------------


def tree_size(d: str) -> tuple[int, int]:
    n = b = 0
    for dp, _dn, fn in os.walk(d):
        for name in fn:
            try:
                b += os.stat(os.path.join(dp, name)).st_size
                n += 1
            except OSError:
                pass
    return n, b


def walk(root: str, label: str, exclude: list[str], out: dict) -> None:
    """Names and sizes only. A guarded path is counted (number and size), never opened; a path
    whose real path leaves the root is counted, never opened; a git store is recorded (read
    later as objects), not walked."""
    rroot = [real(root)]
    excl = [real(e) for e in exclude]
    for dirpath, dirnames, filenames in os.walk(root):
        if not inside(dirpath, rroot) or inside(dirpath, excl):
            out["outside"][label] += 1
            dirnames[:] = []
            continue
        if {"objects", "refs"} <= set(dirnames) and "HEAD" in filenames:
            out["git_dirs"].append(dirpath)
            dirnames[:] = []
            continue
        keep = []
        for d in dirnames:
            if guarded(os.path.join(dirpath, d)):
                n, b = tree_size(os.path.join(dirpath, d))
                out["guarded"][label][0] += n
                out["guarded"][label][1] += b
            else:
                keep.append(d)
        dirnames[:] = sorted(keep)
        for name in sorted(filenames):
            p = os.path.join(dirpath, name)
            try:
                size = os.stat(p).st_size
            except OSError:
                out["unlisted"][label] += 1
                continue
            if guarded(p) or guarded(os.path.realpath(p)):
                out["guarded"][label][0] += 1
                out["guarded"][label][1] += size
            elif not inside(p, rroot):
                out["outside"][label] += 1
            elif name == ".git":
                out["git_dirs"].append(p)  # a worktree or submodule: its store is resolved later
            else:
                out["files"].append([label, p.replace("\\", "/"), size])


def plan(state: Path, roots: list[tuple[str, str]], exclude: list[str],
         git_dirs: list[str] | None = None) -> dict:  # fmt: skip
    """Names and sizes of every file of the roots, grouped into units; the git stores to read
    (this repository's, and every store found in the roots). Only stores inside ``allowed`` (the
    roots and this repository's store) are ever read."""
    git_dirs = [str(ROOT / ".git")] if git_dirs is None else git_dirs
    out = {"files": [], "git_dirs": list(git_dirs),
           "guarded": {lab: [0, 0] for lab, _ in roots}, "unlisted": Counter(),
           "outside": Counter()}  # fmt: skip
    for label, root in roots:
        walk(root, label, exclude, out)
    units = []
    for label, _root in roots:
        files = sorted(
            ([p, s] for lab, p, s in out["files"] if lab == label), key=lambda x: (-x[1], x[0])
        )
        cur, cur_b = [], 0
        for p, s in files:
            if s >= UNIT_BYTES:
                units.append((label, [[p, s]]))
                continue
            if cur and (cur_b + s > UNIT_BYTES or len(cur) >= UNIT_FILES):
                units.append((label, cur))
                cur, cur_b = [], 0
            cur.append([p, s])
            cur_b += s
        if cur:
            units.append((label, cur))
    by_root = {lab: [0, 0] for lab, _ in roots}
    for lab, _p, s in out["files"]:
        by_root[lab][0] += 1
        by_root[lab][1] += s
    pl = {"schema": "refute-v0519-probe-plan-1", "created_utc": utc(), "roots": roots,
          "excluded": exclude, "allowed": [real(r) for _, r in roots] + [real(g) for g in git_dirs],
          "listed": {"files": len(out["files"]), "bytes": sum(s for _, _, s in out["files"])},
          "listed_by_root": by_root, "guarded": out["guarded"], "unlisted": dict(out["unlisted"]),
          "outside": dict(out["outside"]), "git_dirs": sorted(set(out["git_dirs"])),
          "units": [{"id": f"f{i:06d}", "drive": lab == "drive", "files": u}
                    for i, (lab, u) in enumerate(units)]}  # fmt: skip
    state.mkdir(parents=True, exist_ok=True)
    (state / "plan.json").write_text(json.dumps(pl) + "\n", encoding="utf-8")
    return pl


def utc() -> str:
    return datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds")


# --- run --------------------------------------------------------------------------------------


def limits_now() -> tuple[int, int]:
    """PROBE rules: on weekdays 08:00 to 18:00 local time at most 10 workers and 2 downloads
    (Drive units in flight); otherwise 20 and 6."""
    t = datetime.datetime.now()
    return (10, 2) if t.weekday() < 5 and 8 <= t.hour < 18 else (20, 6)


def done_units(state: Path) -> dict:
    out, ud = {}, state / "units"
    for f in ud.glob("*.json"):
        if f.name.endswith(".tmp.json"):
            continue
        m = json.loads(f.read_text(encoding="utf-8"))
        if all((ud / name).exists() for _f, name in m["parts"]):
            out[f.stem] = m
    return out


def rehash_ok(meta: dict) -> bool:
    """Resume by content: a finished file unit stands only if every file it read still has the
    SHA-256 it was read with."""
    for rec in meta.get("files", []):
        if "sha256" not in rec:
            continue
        if guarded(rec["path"]):
            return False
        h = hashlib.sha256()
        try:
            with open(rec["path"], "rb") as f:
                while d := f.read(CHUNK):
                    h.update(d)
        except OSError:
            return False
        if h.hexdigest() != rec["sha256"]:
            return False
    return True


def run(state: Path, cap_s: float = CPU_CAP, pool=cf.ProcessPoolExecutor, limits=limits_now) -> int:
    """Every unit of the plan, then of the git plan, in batches; stops at 80 % of the CPU cap.
    Exit 0 complete, 2 error, 3 stopped at the cap."""
    try:
        return _run(state, cap_s, pool, limits)
    finally:
        close_bitmaps()


def _run(state: Path, cap_s: float, pool, limits) -> int:
    p = json.loads((state / "plan.json").read_text(encoding="utf-8"))
    status = state / "status.json"
    c0, w0 = time.process_time(), time.time()
    old = json.loads(status.read_text(encoding="utf-8")) if status.exists() else {}
    prior, prior_wall = old.get("coordinator_cpu_s", 0.0), old.get("wall_s", 0.0)
    done = done_units(state)
    for uid in sorted(u for u in done if u.startswith("f")):
        if not rehash_ok(done[uid]):
            prior += done.pop(uid).get("cpu_s", 0.0)

    def total_cpu() -> float:
        return prior + (time.process_time() - c0) + sum(m.get("cpu_s", 0.0) for m in done.values())

    def write(st: str, extra: dict | None = None) -> None:
        status.write_text(json.dumps({"status": st, "utc": utc(), "cpu_s": total_cpu(),
                                      "coordinator_cpu_s": prior + time.process_time() - c0,
                                      "wall_s": prior_wall + time.time() - w0,
                                      "units_done": len(done), **(extra or {})}) + "\n",
                          encoding="utf-8")  # fmt: skip

    for phase in ("files", "git"):
        if phase == "files":
            units = [u for u in p["units"] if u["id"] not in done]
        else:
            g = git_plan(state, p)
            if not g.get("cpu_counted"):
                prior += g["cpu_s"]
                g["cpu_counted"] = True
                (state / "git-plan.json").write_text(json.dumps(g) + "\n", encoding="utf-8")
                write("running", {"phase": "git plan"})
            units = [u for u in g["units"] if u["id"] not in done]
        while units:
            (w, dl), t_end = limits(), time.time() + BATCH_S
            with pool(max_workers=w) as ex:
                live, stop = {}, None
                while (units or live) and stop is None:
                    while len(live) < w and time.time() < t_end:
                        busy = sum(1 for u in live.values() if u["drive"])
                        i = next(
                            (k for k, u in enumerate(units) if not u["drive"] or busy < dl), None
                        )
                        if i is None:
                            break
                        u = units.pop(i)
                        fn = file_unit if phase == "files" else git_unit
                        live[ex.submit(fn, u, str(state))] = u
                    if not live:
                        break
                    fin, _ = cf.wait(live, return_when=cf.FIRST_COMPLETED)
                    for fut in fin:
                        u = live.pop(fut)
                        try:
                            m = fut.result()
                        except Exception as exc:  # noqa: BLE001
                            write("error", {"unit": u["id"], "error": repr(exc)[:300]})
                            return 2
                        done[m["id"]] = m
                    if total_cpu() >= STOP_AT * cap_s:
                        stop = "cap"
                    if time.time() >= t_end and not live:
                        break
                for fut in cf.as_completed(list(live)):
                    try:
                        m = fut.result()
                    except Exception as exc:  # noqa: BLE001
                        write("error", {"unit": live[fut]["id"], "error": repr(exc)[:300]})
                        return 2
                    done[m["id"]] = m
            if stop:
                write("stopped at 80 % of the CPU cap", {"cap_s": cap_s, "left": len(units)})
                return 3
            write("running", {"phase": phase, "left": len(units), "workers": w, "downloads": dl})
    write("complete")
    return 0


# --- merge ------------------------------------------------------------------------------------

LUT = np.array([bin(i).count("1") for i in range(256)], dtype=np.uint8)


def set_bits(bm: np.ndarray, v: np.ndarray, limit: int) -> None:
    """Sorted unique values into a little-endian bitmap (value v: byte v >> 3, bit v & 7)."""
    v = v[(v >= 1) & (v < limit)].astype(np.uint64)
    if not v.size:
        return
    idx = (v >> np.uint64(3)).astype(np.int64)
    bits = np.left_shift(np.uint8(1), (v & np.uint64(7)).astype(np.uint8))
    starts = np.flatnonzero(np.diff(idx, prepend=np.int64(-1)))
    bm[idx[starts]] |= np.bitwise_or.reduceat(bits, starts)


def count_digits(bm: np.ndarray, digits: int = DIGITS) -> dict[int, int]:
    """Set bits by digit count d (the range 10**(d-1) .. 10**d - 1)."""
    out = {}
    small = np.unpackbits(bm[:125], bitorder="little")
    for d in range(1, min(3, digits) + 1):
        out[d] = int(small[10 ** (d - 1) : 10**d].sum())
    for d in range(4, digits + 1):
        lo, hi, n = 10 ** (d - 1) // 8, 10**d // 8, 0
        for i in range(lo, hi, 2**26):
            n += int(LUT[bm[i : min(hi, i + 2**26)]].sum(dtype=np.uint64))
        out[d] = n
    return out


def frozen_head() -> bytes:
    return ('{\n "gap": "catch-all",\n "kind": "bounded",\n "schema": "' + GAP_SCHEMA
            + '",\n "tics": [').encode()  # fmt: skip


def plain_size(m: dict[int, int]) -> int:
    """Bytes of the set written as one disposition record's ``tics`` list in ``build_lock.dump``'s
    format (``json.dumps(..., indent=1)``: a line of two spaces, the digits and a comma per value),
    with the header of ``frozen_head``."""
    n = sum(m.values())
    tail = len(b"\n ]\n}\n") if n else len(b"]\n}\n")
    return len(frozen_head()) + sum(c * (d + 4) for d, c in m.items()) - (1 if n else 0) + tail


def frozen_zlib(bm: np.ndarray, limit: int, stop_at: int | None = None) -> tuple[int, int, bool]:
    """Plain and zlib (level 6, git's default) size of the set written as in ``plain_size``; the
    compression stops (third value False) once it passes ``stop_at`` bytes."""
    z, plain, comp, prev = zlib.compressobj(6), 0, 0, None

    def emit(b: bytes) -> None:
        nonlocal plain, comp
        plain += len(b)
        comp += len(z.compress(b))

    emit(frozen_head())
    pw = np.array([10**k for k in range(len(str(limit)))], dtype=np.uint64)
    for i in range(0, bm.size, 2**21):
        if stop_at is not None and comp > stop_at:
            return plain, comp, False
        bits = np.unpackbits(bm[i : i + 2**21], bitorder="little")
        v = np.flatnonzero(bits).astype(np.uint64) + np.uint64(8 * i)
        v = v[(v >= 1) & (v < limit)]
        if not v.size:
            continue
        nd = np.searchsorted(pw, v, side="right")
        for d in np.unique(nd):
            x, d = v[nd == d], int(d)
            mat = np.empty((x.size, d + 4), np.uint8)
            mat[:, 0], mat[:, 1], mat[:, 2], mat[:, -1] = 10, 32, 32, 44
            y = x.copy()
            for j in range(d - 1, -1, -1):
                mat[:, 3 + j] = (y % np.uint64(10)).astype(np.uint8) + 48
                y //= np.uint64(10)
            if prev is not None:
                emit(prev)
            prev = mat.tobytes()
    emit(prev[:-1] + b"\n ]\n}\n" if prev is not None else b"]\n}\n")
    comp += len(z.flush())
    return plain, comp, stop_at is None or comp <= stop_at


def pack_bytes() -> int:
    out, _ = git(["-C", str(ROOT), "count-objects", "-v"])
    kv = dict(ln.split(": ") for ln in out.decode().splitlines() if ": " in ln)
    return (int(kv.get("size-pack", 0)) + int(kv.get("size", 0))) * 1024


def physical_memory() -> int:
    """Bytes of physical memory of this machine."""
    if os.name != "nt":
        return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
    import ctypes

    class MemoryStatus(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong)] + [
            (n, ctypes.c_ulonglong)
            for n in ("total", "avail", "page", "apage", "virt", "avirt", "aext")
        ]

    m = MemoryStatus()
    m.dwLength = ctypes.sizeof(MemoryStatus)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
        raise OSError("GlobalMemoryStatusEx failed")
    return int(m.total)


def runner_bytes_per_value(n: int = 10**6) -> float:
    """Peak bytes per value (``tracemalloc``) for what ``runner19.exposure_exclusions`` does with
    a record: its bytes, ``json.loads`` of them and the set of its ``tics`` (9-digit values)."""
    import tracemalloc

    text = (json.dumps({"tics": list(range(10**8, 10**8 + 2 * n, 2))}, indent=1) + "\n").encode()
    tracemalloc.start()
    try:
        raw = bytes(bytearray(text))
        ev = json.loads(raw)
        s = set(ev["tics"])
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    del raw, ev, s
    return peak / n


def gap_records() -> int:
    """The draft's disposition records (the lock's gaps), read from the committed draft."""
    return int(json.loads(DRAFT.read_text(encoding="utf-8"))["dispositions"]["records"])


def decide(b4_bytes: int, loss_9: float, fits: bool) -> str:
    """PROBE-V0519 item 3, mechanically: CONTINUE only if B4 is at most 0.5 GB, the projected
    chance loss for 9-digit TICs is at most 20 % and the frozen set fits in the lock without a
    change to runner19.py; otherwise STOP."""
    return "CONTINUE" if b4_bytes <= B4_MAX and loss_9 <= LOSS_MAX and fits else "STOP"


def merge(state: Path, out: Path, digits: int = DIGITS, gaps: int | None = None,
          pack: int | None = None, ram: int | None = None) -> dict:  # fmt: skip
    """Every unit of the plan and of the git plan must be finished (else no result). Three
    bitmaps: every form (U, the set the catch-all would freeze), decimal with UTF-16 and float64
    (AF, ``M_d`` as PROBE-V0519 defines it), float64 with int64 (X, the 8-byte set)."""
    c0, w0 = time.process_time(), time.time()
    limit = 10**digits
    st = json.loads((state / "status.json").read_text(encoding="utf-8"))
    if st.get("status") != "complete" or not (state / "git-plan.json").exists():
        raise SystemExit(f"the run is not complete (status {st.get('status')!r}): no result")
    p = json.loads((state / "plan.json").read_text(encoding="utf-8"))
    g = json.loads((state / "git-plan.json").read_text(encoding="utf-8"))
    done = done_units(state)
    want = [u["id"] for u in p["units"]] + [u["id"] for u in g["units"]]
    missing = [u for u in want if u not in done]
    if missing or st.get("status") != "complete":
        raise SystemExit(
            f"{len(missing)} units not finished, status {st.get('status')!r}: no result"
        )
    ud = state / "units"
    bm_u, bm_af, bm_x = (np.zeros(limit // 8 + 1, np.uint8) for _ in range(3))
    for uid in want:
        for f, name in done[uid]["parts"]:
            v = load_part(ud, name)
            set_bits(bm_u, v, limit)
            if f in ("A", "F"):
                set_bits(bm_af, v, limit)
            if f in ("F", "I"):
                set_bits(bm_x, v, limit)
            del v
    bitmaps = sorted((state / "b4map").glob("*.u8")) if (state / "b4map").exists() else []
    for f in bitmaps:
        mm = np.memmap(f, dtype=np.uint8, mode="r")
        n = min(mm.size, bm_u.size)
        for i in range(0, n, 2**26):
            j = min(n, i + 2**26)
            bm_u[i:j] |= mm[i:j]
        del mm
    mu, maf = count_digits(bm_u, digits), count_digits(bm_af, digits)
    mx = count_digits(bm_x, digits)
    del bm_af, bm_x
    gaps = gap_records() if gaps is None else gaps
    pack = pack_bytes() if pack is None else pack
    plain = plain_size(mu)
    records = max(1, -(-plain // RECORD_MAX))
    comp_plain, comp, comp_done = frozen_zlib(bm_u, limit, stop_at=max(0, REPO_MAX - pack))
    ram = physical_memory() if ram is None else ram
    per_value = runner_bytes_per_value()
    runner_bytes = int(sum(mu.values()) * per_value)
    fits = records <= gaps and comp_done and comp + pack <= REPO_MAX and runner_bytes <= ram // 2
    loss = {d: mu[d] / (9 * 10 ** (d - 1)) for d in (7, 8, 9, 10) if d <= digits}
    loss_af = {d: maf[d] / (9 * 10 ** (d - 1)) for d in (7, 8, 9, 10) if d <= digits}
    formats, containers, partial, longs = Counter(), Counter(), {}, Counter()
    seen, gross, distinct, errors, dups, guarded_in = set(), [0, 0], [0, 0], Counter(), 0, [0, 0]
    b4_distinct = b4_gross = name_bytes = 0
    for uid in want:
        m = done[uid]
        recs = m["files"] if uid.startswith("f") else [dict(m, size=m["bytes"])]
        for r in recs:
            if r.get("error"):
                errors[r["error"]] += 1
                continue
            if r.get("dup"):
                dups += 1
                gross[0], gross[1] = gross[0] + 1, gross[1] + r["size"]
                continue
            if "formats" not in r:
                continue
            gross[0], gross[1] = gross[0] + 1, gross[1] + r["size"]
            b4_gross += r["b4"]
            name_bytes += r["name_bytes"]
            guarded_in = [guarded_in[0] + r["guarded"][0], guarded_in[1] + r["guarded"][1]]
            key = r.get("sha256") or uid
            if key in seen:
                continue
            seen.add(key)
            distinct[0], distinct[1] = distinct[0] + 1, distinct[1] + r["size"]
            b4_distinct += r["b4"]
            formats.update(r["formats"])
            containers.update(r["containers"])
            longs.update({int(k): v for k, v in r["long"].items()})
            for k, (n, b) in r["partial"].items():
                c = partial.setdefault(k, [0, 0])
                c[0], c[1] = c[0] + n, c[1] + b
    rule = {"B4_bytes": b4_distinct, "B4_max": B4_MAX, "loss_9": loss.get(9, 0.0),
            "loss_9_max": LOSS_MAX, "fits": fits,
            "result": decide(b4_distinct, loss.get(9, 0.0), fits)}  # fmt: skip
    res = {
        "schema": "refute-v0519-probe-result-1", "labels": LABELS,
        "plan": {k: p[k] for k in ("created_utc", "roots", "excluded", "listed", "listed_by_root",
                                   "guarded", "unlisted", "outside")} | {"units": len(p["units"])},
        "git": {k: g[k] for k in ("stores", "failed", "objects", "guarded_blobs")}
               | {"units": len(g["units"])},
        "read": {"files_or_units_gross": gross, "distinct_content": distinct, "duplicates": dups,
                 "errors": dict(errors), "guarded_members": guarded_in, "name_bytes": name_bytes},
        "formats_bytes": dict(sorted(formats.items())),
        "containers_bytes": dict(sorted(containers.items())),
        "partial": dict(sorted(partial.items())),
        "runs_over_10_digits": {str(k): v for k, v in sorted(longs.items())},
        "M_d_decimal_utf16_float64": {str(d): c for d, c in maf.items()},
        "M_d_all_forms": {str(d): c for d, c in mu.items()},
        "eight_byte_set_by_digits": {str(d): c for d, c in mx.items()},
        "set_size": {"decimal_utf16_float64": sum(maf.values()), "all_forms": sum(mu.values()),
                     "eight_byte": sum(mx.values())},
        "B4": {"distinct_content_bytes": b4_distinct, "gross_bytes": b4_gross,
               "worker_bitmaps": len(bitmaps)},
        "loss_all_forms": {str(d): v for d, v in loss.items()},
        "loss_decimal_utf16_float64": {str(d): v for d, v in loss_af.items()},
        "frozen": {"plain_bytes": plain, "single_record_fits": plain <= RECORD_MAX,
                   "records_needed": records, "gap_records": gaps,
                   "zlib6_bytes": comp, "zlib6_complete": comp_done, "zlib6_plain_read": comp_plain,
                   "repository_pack_bytes": pack, "runner_bytes_per_value": per_value,
                   "runner_bytes": runner_bytes, "physical_memory_bytes": ram, "fits": fits},
        "time": {"run_cpu_s": st.get("cpu_s"), "run_wall_s": st.get("wall_s"),
                 "merge_cpu_s": time.process_time() - c0, "merge_wall_s": time.time() - w0},
        "rule": rule,
    }  # fmt: skip
    out.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    return res


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["plan", "run", "merge"])
    ap.add_argument("--state", required=True)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    state = Path(a.state)
    if a.cmd == "plan":
        roots = [("drive", DRIVE), ("cache", str(ROOT / ".cache"))]
        pl = plan(state, roots, [str(state.parent)])
        print(json.dumps({"listed": pl["listed"], "by_root": pl["listed_by_root"],
                          "units": len(pl["units"]), "guarded": pl["guarded"],
                          "git_dirs": len(pl["git_dirs"])}))  # fmt: skip
        return 0
    if a.cmd == "run":
        return run(state)
    print(json.dumps(merge(state, Path(a.out))["rule"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
