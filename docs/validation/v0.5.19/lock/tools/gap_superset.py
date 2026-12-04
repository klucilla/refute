"""v0.5.19 block DN (#218, #224; PREPLOCK-V0519 item 2 (b)): the evidence of each exposure gap's
disposition, read from the project's own files.

Labels: ``exploratory``, ``method_status: not_validated``. Only TIC numbers, paths, sizes and
SHA-256 are kept; no file is executed (a pickle is read by a restricted unpickler that builds only
containers, numbers, strings and NumPy arrays). Nothing is fetched.

Each file whose content ``exposed_tics.scan_extra`` does not read gets the rules of
``exposed_tics.py`` applied to what it holds, by format (``kind_of``: by its name, else by its
first bytes, so a FITS file, an archive or a pickle under another name is read as such):

- a text file above the size bound: ``exposed_tics.extract``'s rules, streamed (``stream_text``);
  UTF-16 text (a byte-order mark) decoded first;
- a zip, gzip, xz, bzip2 or tar container: each member by its own name, recursively;
- a FITS file: every header of every HDU (``TICID`` and ``OBJECT``, and ``TIC <n>`` tokens) and
  every table column named with a TIC word (the CSV rule); image data holds no TIC under any rule;
- a NumPy ``.npz``/``.npy`` (``allow_pickle=False``) and a pickle: the JSON rules on the arrays and
  keys (``from_json`` on a plain copy), with string arrays read as values;
- a Parquet table: the CSV rule on its columns, and ``TIC <n>`` tokens in its strings;
- a cProfile output (``.prof``, ``prof.out``): the marshalled statistics, read as text;
- a PDF: every run of 1 to 12 digits in its bytes, in every Flate stream and in every hex string
  (a superset of its digits); a PDF with a composite (``Type0``) font, whose glyph codes are not
  digits, is residual;
- a file inside a git directory, a git bundle, a git pack and a loose git object: every blob, each
  read by these rules under its path where a ref names it (else its object ID); a binary blob that
  no rule reads is residual (``<repository>!<path>``). A thin bundle (its prerequisite commits
  outside it) has its pack indexed against this repository's objects, and every object of that
  pack is read. A git directory of this repository itself
  (its worktrees under ``.cache``) is read by the history scan and skipped (``same_repository``);
- anything else: the ``TIC <n>`` tokens and product names of its bytes (Latin-1 and UTF-16).

A file of the last kind, or one whose reader fails, is **residual**: its bytes may hold a TIC that
no rule can read. Each residual file is matched to a declared bound (``BOUNDS``: the reason a TIC
cannot be there, with its evidence); one that matches none is **unbound**, and its gap then has no
disposition (the frame would be unresolved).

A gap of a file that does not parse (a JSON file, JSONL lines) gets a conservative superset: every
run of 1 to 12 digits in its text (``all_integers``), which holds every integer any rule reads.

    python gap_superset.py files <merged.json> <out.json> [--workers W] [--git-tmp <dir>]
"""

from __future__ import annotations

import argparse
import base64
import bz2
import csv
import functools
import gzip
import hashlib
import importlib.util
import io
import json
import lzma
import marshal
import os
import pickle
import re
import shutil
import stat
import subprocess
import tarfile
import time
import zipfile
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
SCHEMA = "refute-v0519-gap-superset-1"
DIGITS = re.compile(rb"(?<![0-9])0*([1-9][0-9]{0,11})(?![0-9])")
CHUNK = 1 << 20
GIT_TMP = ROOT / ".cache" / "gap-superset-git-tmp"  # temporary repositories (one_file sets it)
GIT_OBJECT = re.compile(r"(^|/)objects/[0-9a-f]{2}/[0-9a-f]{38}$")
PDF_STREAM = re.compile(rb"stream\r?\n(.*?)\r?\nendstream", re.S)
PDF_HEX = re.compile(rb"<([0-9A-Fa-f\s]{2,})>")
V03_PAPERS = ("p230212465", "p230519518", "p230915704", "p240711735", "p250216782")
SITE = "/site-packages/"
RECORD_OK = " [record sha256 ok: "  # appended to the residual members of a RECORD-checked file

# Declared bounds for residual bytes (no rule reads a TIC there). Each names its evidence.
BOUNDS = [
    {"id": "synthetic-population",
     "match": {"suffixes": [".rpc", ".rpc.xz"]},
     "bound": "v0.2.1 synthetic population cases: synthetic light curves generated from a seed "
              "with no TIC input (not opened: bound by name)",
     "evidence": "docs/validation/v0.2.1/population-study.md"},
    {"id": "disk-images",
     "match": {"suffixes": [".iso", ".vhdx", ".vhd", ".qcow2", ".img"]},
     "bound": "disk and installation images (the decommissioned VMs' media, the v0.3 sandbox "
              "tests' fixtures): no Refute record is written in these formats (not opened: "
              "bound by name; a VM seed may hold access configuration)",
     "evidence": None},
    {"id": "third-party-software",
     "match": {"suffixes": [".pyd", ".dll", ".exe", ".lib", ".pyc", ".pyo", ".so", ".dylib",
                            ".whl", ".a", ".o", ".obj", ".exp", ".pdb", ".node", ".wasm",
                            ".msi", ".cab"]},
     "bound": "compiled software of public packages and interpreters (virtual environments, "
              "uv's Python, wheels): no Refute record is written in these formats; their "
              "embedded text was read for tokens",
     "evidence": None},
    {"id": "secrets-not-opened",
     "match": {"suffixes": []},
     "bound": "key material, keyrings, host keys and credential files (``secret``: by name and "
              "folder only): written by ssh-keygen, gpg or the VM tools, never by Refute; under "
              "the maintainer's block DN rule they are never opened, hashed or read",
     "evidence": None},
    {"id": "images-and-fonts",
     "match": {"suffixes": [".png", ".jpg", ".jpeg", ".gif", ".bmp", ".ico", ".webp", ".tif",
                            ".tiff", ".ttf", ".otf", ".woff", ".woff2", ".eot", ".afm",
                            ".pfb", ".pfm"]},
     "bound": "rendered images and fonts: their embedded text (PNG text chunks, metadata) was "
              "read for tokens; a plot's TIC is in its path or in the record that produced it, "
              "both read",
     "evidence": None},
    {"id": "git-metadata",
     "match": {"suffixes": [".idx", ".rev"], "names": ["index"], "within": [".git/"]},
     "bound": "git's own binary metadata inside a git directory: pack indexes and reverse indexes "
              "(object IDs and offsets) and the staging index (paths, read for tokens, and object "
              "IDs); the objects they index are read where they are present",
     "evidence": "https://git-scm.com/docs/gitformat-pack and "
                 "https://git-scm.com/docs/gitformat-index"},
    {"id": "v052-plasmode-shards",
     "match": {"suffixes": [".bin"], "within": ["/v052/s2/plasmode/"]},
     "bound": "v0.5.2 plasmode shard outputs: raw little-endian float64 bootstrap maxima "
              "(shard_q) and int32 failure counts (shard_power), numbers of seeded draws, never "
              "an identifier",
     "evidence": "docs/validation/v0.5.2/stage2/plasmode.py (shard_q, shard_power)"},
    {"id": "v0.3-ml-reproductions",
     "match": {"any": True,
               "within": [*(f"vm-records.tar.gz!papers/{p}/" for p in V03_PAPERS),
                          "vm-records.tar.gz!count/pgc-", "vm-records.tar.gz!measure/pgl",
                          "vm-records.tar.gz!measure/lra", "vm-records.tar.gz!measure/mwe",
                          "vm-records.tar.gz!readers/", "vm-records.tar.gz!tbfix/",
                          "cache-archive-2026-11-24d/tb/", "cache-archive-2026-11-24d/data/",
                          "tests/fixtures/tensorboard/"]},
     "bound": "third-party machine-learning code, data and model weights of the v0.3 paper "
              "reproductions on the VM (arXiv 2302.12465, 2305.19518, 2309.15704, 2407.11735 and "
              "2502.16782, none astronomical; the count/ and measure/ runs clone the same "
              "repositories: packs 83820f3d, 080939fe and 749da426 are the papers' own), the ML "
              "pack's reader probes (CIFAR-10, an Excel table, a DGL graph), the TensorBoard "
              "fixtures, and the archived .cache/tb (v0.3 third-party benchmark clones) and "
              ".cache/data (the UCI files of the 2309 study)",
     "evidence": "calibration/v0.3/main/dossiers/*/dossier/claim_file.json (titles); "
                 "src/refute/packs/ml/readers.py; "
                 "docs/validation/v0.3/wp3-results/tensorboard-vm-fixtures-20261018.json; "
                 "docs/maintenance/cache-archive-2026-11-24/d/README.md"},
    {"id": "installed-package-files",
     "match": {"any": True, "all": ["/site-packages/", RECORD_OK]},
     "bound": "files of public packages installed into a virtual environment (uv, from wheels "
              "pinned by uv.lock): each file is listed, with this same SHA-256, in its "
              "distribution's RECORD (checked file by file, ``package_record``); a package's data "
              "and test files are its published bytes, never a Refute record. A file not listed, "
              "or listed with another hash, stays unbound",
     "evidence": "https://packaging.python.org/en/latest/specifications/"
                 "recording-installed-packages/ (the RECORD file)"},
    {"id": "v0512-demo-random",
     "match": {"names": ["retained.bin"], "within": ["/v0512/runs/demo__"]},
     "bound": "the v0.5.12 step-0 demo's retained file: 30 MiB of os.urandom bytes written by its "
              "'retain' mode to test the runner's output accounting, never an identifier",
     "evidence": "docs/validation/v0.5.12/step0/demo.py (mode 'retain')"},
]  # fmt: skip
BY_NAME = {"synthetic-population", "disk-images"}  # files of these bounds are never opened


SECRET_DIRS = {".ssh", "ssh", ".gnupg", "gnupg", "private-keys-v1.d"}
SECRET_NAME = re.compile(
    r"(^id_(rsa|dsa|ecdsa|ed25519)|_(rsa|dsa|ecdsa|ed25519)(\.pub)?$|known_hosts|authorized_keys|"
    r"^\.env$|^\.env\.|^\.netrc$|^_netrc$|git-credentials|secring|pubring|trustdb|"
    r"^user-data$|^meta-data$|^network-config$|-seed(-[0-9]+)?\.iso$|"
    r"\.(key|pem|pfx|p12|ppk|kdbx|gpg|kbx|asc|jks|keystore)$)",
    re.I,
)


def secret(path: str) -> bool:
    """A file that may hold key material or credentials, by its name and folders only (nothing
    is opened): such a file is never read, hashed or recorded beyond its path and size."""
    parts = path.replace("\\", "/").split("/")
    return any(p.casefold() in SECRET_DIRS for p in parts[:-1]) or bool(
        SECRET_NAME.search(parts[-1])
    )


def tool():
    spec = importlib.util.spec_from_file_location("exposed_tics_v0519", HERE / "exposed_tics.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ET = tool()
TEXT = ET.TEXT


def all_integers(data: bytes) -> set[int]:
    """Every run of 1 to 12 digits (leading zeros dropped), above zero: a superset of every
    integer that any rule of ``exposed_tics`` reads from this text."""
    return {int(m) for m in DIGITS.findall(data)}


def raw_tokens(data: bytes) -> set[int]:
    out = ET.tokens(data.decode("latin-1"))
    if len(data) > 1:
        out |= ET.tokens(data.decode("utf-16-le", "ignore"))
        out |= ET.tokens(data[1:].decode("utf-16-le", "ignore"))
    return out


def stream_text(name: str, fh) -> set[int]:
    """``exposed_tics.extract(name, data)``'s TICs, read line by line (a token never spans a
    line). A JSON file is loaded whole (its rules need the whole document)."""
    low = name.lower()
    found = ET.tokens(name)
    if low.endswith(".json"):
        data = fh.read()
        return ET.extract(name, data)[0]
    tw = io.TextIOWrapper(fh, encoding="utf-8", errors="replace", newline="")
    if low.endswith((".csv", ".tsv")):
        import csv  # noqa: PLC0415

        delim = "\t" if low.endswith(".tsv") else ","
        cols = None
        for line in tw:
            found |= ET.tokens(line)
            for r in csv.reader([line], delimiter=delim):
                if not r or r[0].startswith("#"):
                    continue
                if cols is None:
                    cols = [i for i, c in enumerate(r) if ET.TIC_WORD.search(c.strip())]
                    continue
                for i in cols:
                    if i < len(r):
                        found |= ET.as_tics(r[i].strip())
        return found
    for line in tw:
        found |= ET.tokens(line)
        if low.endswith(".jsonl") and line.strip():
            try:
                found |= ET.from_json(json.loads(line))
            except ValueError:
                pass
    return found


class SafeUnpickler(pickle.Unpickler):
    """Builds only builtins' containers and NumPy arrays; anything else is refused."""

    ALLOWED = {
        ("builtins", "set"),
        ("builtins", "frozenset"),
        ("builtins", "complex"),
        ("collections", "OrderedDict"),
        ("numpy", "dtype"),
        ("numpy", "ndarray"),
        ("numpy.core.multiarray", "_reconstruct"),
        ("numpy._core.multiarray", "_reconstruct"),
        ("numpy.core.multiarray", "scalar"),
        ("numpy._core.multiarray", "scalar"),
        ("numpy.core.numeric", "_frombuffer"),
        ("numpy._core.numeric", "_frombuffer"),
    }

    def find_class(self, module, name):
        if (module, name) in self.ALLOWED:
            return super().find_class(module, name)
        raise pickle.UnpicklingError(f"refused: {module}.{name}")


def plain(obj, depth: int = 0):
    """A JSON-like copy (dicts, lists, ints, strings) of a loaded object, for ``from_json``."""
    import numpy as np  # noqa: PLC0415

    if depth > 50:
        return None
    if isinstance(obj, dict):
        return {str(k): plain(v, depth + 1) for k, v in obj.items()}
    if isinstance(obj, (list, tuple, set, frozenset)):
        return [plain(v, depth + 1) for v in obj]
    if isinstance(obj, np.ndarray):
        if obj.dtype.kind in "iu":
            return [int(x) for x in obj.ravel()]
        if obj.dtype.kind == "f":
            return [int(x) for x in obj.ravel() if np.isfinite(x) and float(x).is_integer()]
        if obj.dtype.kind in "SU":
            return [x.decode("latin-1") if isinstance(x, bytes) else str(x) for x in obj.ravel()]
        return None
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, bytes):
        return obj.decode("latin-1")
    if isinstance(obj, (bool, int, str)):
        return obj
    return None


def numpy_tics(name: str, data: bytes) -> set[int]:
    import numpy as np  # noqa: PLC0415

    got = np.load(io.BytesIO(data), allow_pickle=False)
    if isinstance(got, np.ndarray):
        doc = {"value": plain(got) if got.dtype.kind in "SU" else []}
    else:
        doc = {}
        for k in got.files:
            arr = got[k]
            keyed = ET.TIC_WORD.search(k) or k.lower() in ET.POOL_KEYS
            doc[k] = plain(arr) if (keyed or arr.dtype.kind in "SU") else []
    out = ET.from_json(doc)
    for v in doc.values():  # string arrays: whole TIC tokens
        if isinstance(v, list):
            for x in v:
                if isinstance(x, str):
                    out |= ET.as_tics(x) if x.lstrip().upper().startswith("TIC") else set()
                    out |= ET.tokens(x)
    return out


def fits_tics(data_or_path) -> tuple[set[int], bool]:
    """Every header's ``TICID``, ``OBJECT`` and tokens, and every table column named with a TIC
    word (the CSV rule); complete once read (image data holds no TIC under any rule)."""
    from astropy.io import fits  # noqa: PLC0415

    out: set[int] = set()
    with fits.open(data_or_path, memmap=False, lazy_load_hdus=True,
                   ignore_missing_simple=True) as hd:  # fmt: skip
        for hdu in hd:
            h = hdu.header
            for key in ("TICID", "TIC_ID", "TIC"):
                v = h.get(key)
                if isinstance(v, (int, str)) and not isinstance(v, bool):
                    out |= ET.as_tics(v)
            obj = h.get("OBJECT")
            if isinstance(obj, str):
                out |= ET.as_tics(obj)
            out |= ET.tokens(h.tostring(sep="\n"))
            if isinstance(hdu, (fits.BinTableHDU, fits.TableHDU)) and hdu.data is not None:
                for col in hdu.columns.names:
                    if ET.TIC_WORD.search(col.strip()):
                        out |= set().union(*(ET.as_tics(scalar(v)) for v in hdu.data[col]))
    return out, True


def scalar(v):
    """A plain Python value of a table cell (an int, a str or None)."""
    if isinstance(v, bytes):
        return v.decode("latin-1")
    if hasattr(v, "item"):
        v = v.item()
    if isinstance(v, float):
        return int(v) if v.is_integer() else None
    return v


def kind_of(low: str, data: bytes) -> str | None:
    """A member's format: by its name, else by its first bytes."""
    if low.endswith(".zip"):
        return "zip"
    if low.endswith((".tar", ".tgz", ".tar.gz", ".tar.xz", ".tar.bz2")):
        return "tar"
    for ext in ("gz", "xz", "bz2"):
        if low.endswith("." + ext):
            return ext
    by_name = {".bundle": "bundle", ".fits": "fits", ".npz": "numpy", ".npy": "numpy",
               ".pkl": "pickle", ".pickle": "pickle", ".pdf": "pdf",
               ".parquet": "parquet"}  # fmt: skip
    if Path(low).suffix in by_name:
        return by_name[Path(low).suffix]
    if low.endswith((".prof", ".pstats", "prof.out")):
        return "pstats"
    if Path(low).suffix in TEXT:
        return "text"
    if low.endswith(".pack") and "objects/pack/" in low:
        return "pack"
    if GIT_OBJECT.search(low) and data[:1] == b"x":  # zlib's header: not its decompressed body
        return "loose"
    head = data[:16]
    for magic, kind in ((b"PK\x03\x04", "zip"), (b"\x1f\x8b", "gz"), (b"\xfd7zXZ\x00", "xz"),
                        (b"BZh", "bz2"), (b"SIMPLE  =", "fits"), (b"\x93NUMPY", "numpy"),
                        (b"# v2 git bundle", "bundle"), (b"# v3 git bundle", "bundle"),
                        (b"%PDF", "pdf"), (b"PAR1", "parquet"), (b"\xff\xfe", "utf16"),
                        (b"\xfe\xff", "utf16")):  # fmt: skip
        if head.startswith(magic):
            return kind
    if len(data) > 262 and data[257:262] == b"ustar":
        return "tar"
    if len(head) > 1 and head[0] == 0x80 and 2 <= head[1] <= 5:
        return "pickle"
    return None


def text_tics(name: str, data: bytes) -> set[int]:
    """Text of no rule's suffix: the history scan's rule, plus a JSON document or JSON lines."""
    out = ET.extract(name, data)[0] | raw_tokens(data)
    text = data.decode("utf-8", "replace")
    try:
        out |= ET.from_json(json.loads(text))
    except ValueError:
        for line in text.splitlines():
            try:
                out |= ET.from_json(json.loads(line))
            except ValueError:
                pass
    return out


def pdf_tics(name: str, data: bytes) -> tuple[set[int], list[str]]:
    """Every digit run of the file, of its Flate streams and of their hex strings; a composite
    (``Type0``) font's glyph codes are not digits, so such a PDF is residual."""
    out = all_integers(data) | raw_tokens(data)
    cid = b"/Type0" in data
    for m in PDF_STREAM.finditer(data):
        try:
            s = zlib.decompress(m.group(1))
        except zlib.error:
            continue
        out |= all_integers(s) | raw_tokens(s)
        cid = cid or b"/Type0" in s
        for h in PDF_HEX.findall(s):
            hx = re.sub(rb"\s", b"", h)
            if len(hx) % 2 == 0:
                out |= all_integers(bytes.fromhex(hx.decode("ascii")))
    return out | ET.tokens(name), ([name] if cid else [])


def parquet_tics(name: str, data: bytes) -> set[int]:
    """The CSV rule on a Parquet table's columns, and ``TIC <n>`` tokens in its strings."""
    import pyarrow.parquet as pq  # noqa: PLC0415

    table = pq.read_table(io.BytesIO(data))
    out = ET.tokens(name)
    for col in table.column_names:
        named = bool(ET.TIC_WORD.search(col.strip()))
        for v in table.column(col).to_pylist():
            if named:
                out |= ET.as_tics(scalar(v))
            if isinstance(v, str):
                out |= ET.tokens(v)
    return out


def loose_tics(name: str, data: bytes) -> tuple[set[int], list[str]]:
    """A loose git object: a blob by these rules, a tree, commit or tag for tokens."""
    raw = zlib.decompress(data)
    head, _, body = raw.partition(b"\0")
    if head.split()[0] == b"blob":
        return member_tics(name, body, 1)
    return raw_tokens(body) | ET.tokens(name), []


def temp_repo(label: str) -> Path:
    work = GIT_TMP / hashlib.sha256(label.encode()).hexdigest()[:16]
    GIT_TMP.mkdir(parents=True, exist_ok=True)
    if work.exists():
        remove_tree(work, GIT_TMP)
    subprocess.run(["git", "init", "-q", "--bare", str(work)], check=True, capture_output=True)  # noqa: S603, S607
    return work


def pack_tics(name: str, data: bytes) -> tuple[set[int], list[str]]:
    """A git pack file (a member of an archive): indexed in a temporary bare repository, then
    every blob read (a thin pack, whose bases are elsewhere, does not index: residual)."""
    work = temp_repo("pack:" + name)
    try:
        pack = work / "objects" / "pack" / "pack-member.pack"
        pack.write_bytes(data)
        subprocess.run(["git", f"--git-dir={work}", "index-pack", str(pack)], check=True,  # noqa: S603, S607
                       capture_output=True)  # fmt: skip
        tics, _n, res = git_repo_tics(str(work), name)
        return tics | ET.tokens(name), res
    except subprocess.CalledProcessError:
        return raw_tokens(data) | ET.tokens(name), [name]
    finally:
        remove_tree(work, GIT_TMP)


def bundle_member_tics(name: str, data: bytes) -> tuple[set[int], list[str]]:
    """A git bundle inside an archive: written to the temporary folder, then ``bundle_tics``."""
    GIT_TMP.mkdir(parents=True, exist_ok=True)
    f = GIT_TMP / (hashlib.sha256(name.encode()).hexdigest()[:16] + ".bundle")
    f.write_bytes(data)
    try:
        return bundle_tics(str(f), GIT_TMP, name)
    finally:
        f.unlink()


def member_tics(name: str, data: bytes, depth: int = 0) -> tuple[set[int], list[str]]:
    """A member of a container, by its format (``kind_of``); returns its TICs and the residual
    members."""
    low = name.lower()
    if depth > 6:
        return raw_tokens(data), [name]
    kind = kind_of(low, data)
    try:
        if kind == "zip":
            out, res = ET.tokens(name), []
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                for info in z.infolist():
                    if not info.is_dir() and secret(info.filename):
                        out |= ET.tokens(info.filename)  # never extracted
                        res.append(f"{name}!{info.filename}")
                    elif not info.is_dir():
                        t, r = member_tics(info.filename, z.read(info), depth + 1)
                        out |= t | ET.tokens(info.filename)
                        res += [f"{name}!{x}" for x in r]
            return out, res
        if kind == "tar":
            out, res = ET.tokens(name), []
            with tarfile.open(fileobj=io.BytesIO(data), mode="r:*") as tf:
                for m in tf:
                    out |= ET.tokens(m.name)
                    if m.isfile() and secret(m.name):
                        res.append(f"{name}!{m.name}")  # never extracted
                    elif m.isfile():
                        t, r = member_tics(m.name, tf.extractfile(m).read(), depth + 1)
                        out |= t
                        res += [f"{name}!{x}" for x in r]
            return out, res
        if kind in ("gz", "xz", "bz2"):
            ext = "." + kind
            if low.endswith(".rpc" + ext):
                return ET.tokens(name), [name]  # a synthetic case: residual, bounded
            opener = {"gz": gzip.decompress, "xz": lzma.decompress, "bz2": bz2.decompress}[kind]
            inner = name[: -len(ext)] if low.endswith(ext) else name
            t, r = member_tics(inner, opener(data), depth + 1)
            return t | ET.tokens(name), r
        if kind == "bundle":
            return bundle_member_tics(name, data)
        if kind == "pack":
            return pack_tics(name, data)
        if kind == "loose":
            return loose_tics(name, data)
        if kind == "text":
            return stream_text(name, io.BytesIO(data)), []
        if kind == "utf16":
            return text_tics(name, data.decode("utf-16").encode("utf-8")) | raw_tokens(data), []
        if kind == "fits":
            t, ok = fits_tics(io.BytesIO(data))
            return t | ET.tokens(name), ([] if ok else [name])
        if kind == "numpy":
            return numpy_tics(name, data) | ET.tokens(name), []
        if kind == "pickle":
            obj = SafeUnpickler(io.BytesIO(data)).load()
            return ET.from_json({"value": plain(obj)}) | ET.tokens(name), []
        if kind == "pdf":
            return pdf_tics(name, data)
        if kind == "parquet":
            return parquet_tics(name, data), []
        if kind == "pstats":  # cProfile's output: a marshalled dict of (file, line, function)
            return text_tics(name, repr(marshal.loads(data)).encode("utf-8")) | raw_tokens(data), []
    except Exception:  # noqa: BLE001  (an unreadable member is residual: its tokens are kept)
        return raw_tokens(data) | ET.tokens(name), [name]
    if b"\0" not in data[:8192]:
        return text_tics(name, data), []
    return raw_tokens(data) | ET.tokens(name), [name]


def git_dir_of(path: str) -> str | None:
    parts = path.split("/")
    for i, p in enumerate(parts):
        if p == ".git":
            return "/".join(parts[: i + 1])
    return None


def same_repository(git_dir: str) -> bool:
    """A git directory (or a worktree's ``.git`` file) whose object store is this repository's,
    which the history scan reads whole."""
    try:
        out = subprocess.run(["git", f"--git-dir={git_dir}", "rev-parse", "--path-format=absolute",  # noqa: S603, S607
                              "--git-common-dir"], check=True, capture_output=True,
                             env=dict(os.environ, GIT_OPTIONAL_LOCKS="0")).stdout  # fmt: skip
    except (subprocess.CalledProcessError, OSError):
        return False
    common = Path(out.decode().strip()).resolve()
    return common == (ROOT / ".git").resolve()


def git_repo_tics(git_dir: str, label: str | None = None, objects: list[str] | None = None,
                  revs: list[str] | None = None) -> tuple[set[int], int, list[str]]:  # fmt: skip
    """Every blob of a git directory (reachable or not), each read by ``member_tics`` under its
    path where a ref names it (else its object ID); residual blobs as ``<label>!<path>``. With
    ``objects`` only those objects are read (a thin bundle's own pack), named by ``revs``."""
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0")
    label = label or git_dir

    def g(*args: str, data: bytes | None = None) -> bytes:
        return subprocess.run(["git", f"--git-dir={git_dir}", *args], input=data, check=True,  # noqa: S603, S607
                              capture_output=True, env=env).stdout  # fmt: skip

    names: dict[str, str] = {}
    try:
        listing = g("rev-list", "--objects", *(revs or ["--all"]))
        for line in listing.decode("utf-8", "replace").splitlines():
            oid, _, p = line.partition(" ")
            if p and oid not in names:
                names[oid] = p
    except subprocess.CalledProcessError:
        pass
    if objects is None:
        check = g("cat-file", "--batch-all-objects", "--batch-check").decode().splitlines()
    else:
        check = g("cat-file", "--batch-check", data="".join(f"{o}\n" for o in objects).encode())
        check = check.decode().splitlines()
    blobs = [ln.split()[0] for ln in check if ln.split()[1] == "blob"]
    out: set[int] = set()
    res: list[str] = []
    for i in range(0, len(blobs), 2000):  # in batches: memory stays bounded
        part = blobs[i : i + 2000]
        raw = g("cat-file", "--batch", data="".join(f"{b}\n" for b in part).encode())
        pos = 0
        for _ in part:
            nl = raw.index(b"\n", pos)
            oid, _kind, size = raw[pos:nl].decode().split()
            data = raw[nl + 1 : nl + 1 + int(size)]
            pos = nl + 2 + int(size)
            t, r = member_tics(names.get(oid) or oid, data, 1)
            out |= t
            res += [f"{label}!{x}" for x in r]
    return out, len(blobs), res


def bundle_tics(path: str, tmp: Path, label: str | None = None) -> tuple[set[int], list[str]]:
    """A git bundle fetched into a temporary bare repository under ``tmp`` (inside ``.cache``).
    A thin bundle, whose prerequisite commits are not in it, does not fetch: its pack is indexed
    with ``--fix-thin`` against this repository's objects (as alternates), and every object that
    pack holds is read, wherever else it may also be (``thin_bundle_tics``)."""
    label = label or path
    work = tmp / hashlib.sha256(label.encode()).hexdigest()[:16]
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    if work.exists():
        remove_tree(work, tmp)
    subprocess.run(["git", "init", "-q", "--bare", str(work)], check=True, capture_output=True)  # noqa: S603, S607
    try:
        try:
            subprocess.run(["git", f"--git-dir={work}", "fetch", "-q", path, "refs/*:refs/*"],  # noqa: S603, S607
                           check=True, capture_output=True, env=env)  # fmt: skip
        except subprocess.CalledProcessError:
            return thin_bundle_tics(Path(path).read_bytes(), work, label, env)
        tics, _n, res = git_repo_tics(str(work), label)
        return tics, res
    except subprocess.CalledProcessError:
        return raw_tokens(Path(path).read_bytes()), [label]
    finally:
        remove_tree(work, tmp)


def thin_bundle_tics(data: bytes, work: Path, label: str, env: dict) -> tuple[set[int], list[str]]:
    """A thin bundle's pack, indexed in ``work`` with this repository's objects as alternates (its
    prerequisites); the objects that pack lists (``show-index``) are read, named by the bundle's
    tips minus its prerequisites. Raises ``CalledProcessError`` when the pack does not index."""
    head, sep, pack = data.partition(b"\n\n")
    if not sep:
        raise subprocess.CalledProcessError(1, "bundle header")
    alt = work / "objects" / "info" / "alternates"
    alt.parent.mkdir(parents=True, exist_ok=True)
    alt.write_bytes((ROOT / ".git" / "objects").resolve().as_posix().encode() + b"\n")

    def g(*args: str, data: bytes | None = None) -> bytes:
        return subprocess.run(["git", f"--git-dir={work}", *args], input=data, check=True,  # noqa: S603, S607
                              capture_output=True, env=env).stdout  # fmt: skip

    h = g("index-pack", "--fix-thin", "--stdin", data=pack).decode().split()[-1]
    idx = (work / "objects" / "pack" / f"pack-{h}.idx").read_bytes()
    oids = [ln.split()[1] for ln in g("show-index", data=idx).decode().splitlines()]
    lines = head.decode("utf-8", "replace").splitlines()[1:]
    tips = [ln.split()[0] for ln in lines if ln and ln[0] not in "-@"]
    pre = [ln[1:].split()[0] for ln in lines if ln.startswith("-")]
    tics, _n, res = git_repo_tics(str(work), label, objects=oids, revs=[*tips, "--not", *pre])
    return tics, res


def _writable(func, path, _exc) -> None:
    os.chmod(path, stat.S_IWRITE)  # git writes its packs read-only
    func(path)


def remove_tree(p: Path, guard: Path) -> None:
    """Deletes a temporary repository only inside the guard folder (a literal path)."""
    rp, rg = p.resolve(), guard.resolve()
    if rg not in rp.parents or ".cache" not in rg.parts:
        raise SystemExit(f"refused to delete {rp}: not inside {rg}")
    shutil.rmtree(rp, onexc=_writable)


def sha_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(CHUNK), b""):
            h.update(b)
    return h.hexdigest()


def one_file(item: tuple[str, str, int, str]) -> dict:
    """One unread file: its TICs, how they were read, and whether residual bytes remain."""
    rel, kind, size, tmp = item
    global GIT_TMP  # noqa: PLW0603  (a worker's temporary folder)
    GIT_TMP = Path(tmp)
    t0 = time.process_time()
    low = rel.lower()
    rec = {"path": rel, "kind": kind, "size": size}
    if secret(rel):  # checked before any open: never read, hashed or recorded
        rec["method"], rec["tics"], rec["residual"] = (
            "secret: not opened",
            sorted(ET.tokens(rel)),
            [rel],
        )
        rec["cpu_s"] = round(time.process_time() - t0, 3)
        return rec
    if bound_of(rel) in BY_NAME:  # bound by name: not opened (no content of these is a record)
        rec["method"], rec["tics"], rec["residual"] = (
            "bound by name: not opened",
            sorted(ET.tokens(rel)),
            [rel],
        )
        rec["cpu_s"] = round(time.process_time() - t0, 3)
        return rec
    try:
        rec["sha256"] = sha_file(rel)
        gd = git_dir_of(rel)
        if gd is not None:
            rec["method"], rec["git_dir"], tics, res = "git directory", gd, set(), []
        elif low.endswith(".bundle"):
            rec["method"] = "git bundle"
            tics, res = bundle_tics(rel, Path(tmp))
        elif Path(low).suffix in TEXT:
            rec["method"] = "text, streamed"
            with open(rel, "rb") as f:
                tics, res = stream_text(rel, f), []
        elif low.endswith(".fits"):
            rec["method"] = "FITS headers and tables"
            tics, ok = fits_tics(rel)
            res = [] if ok else [rel]
        else:
            data = Path(rel).read_bytes()
            rec["method"] = "by format"
            tics, res = member_tics(rel, data)
        tics |= ET.tokens(rel)
    except Exception as exc:  # noqa: BLE001
        rec["error"] = f"{type(exc).__name__}: {exc}"[:200]
        tics, res = ET.tokens(rel), [rel]
    if res and rec.get("sha256") and (dist := package_record(rel, rec["sha256"])):
        rec["package_record"] = dist  # the bound installed-package-files applies (and only then)
        res = [f"{x}{RECORD_OK}{dist}]" for x in res]
    rec["tics"] = sorted(tics)
    rec["residual"] = res
    rec["cpu_s"] = round(time.process_time() - t0, 3)
    return rec


def bound_of(member: str) -> str | None:
    """The declared bound a residual member falls under: its suffix or base name, and (when the
    bound says so) a path fragment that the bound's evidence covers."""
    if any(secret(x) for x in member.split(RECORD_OK)[0].split("!")):
        return "secrets-not-opened"
    low = member.lower()
    base = low.rsplit("!", 1)[-1].rsplit("/", 1)[-1]
    for b in BOUNDS:
        m = b["match"]
        hit = (m.get("any", False) or any(low.endswith(s) for s in m.get("suffixes", []))
               or base in m.get("names", []))  # fmt: skip
        if (hit and (not m.get("within") or any(w in low for w in m["within"]))
                and all(w in low for w in m.get("all", []))):  # fmt: skip
            return b["id"]
    return None


@functools.lru_cache(maxsize=32)
def package_records(site: str) -> dict[str, tuple[str, str]]:
    """Every file the ``*.dist-info/RECORD`` files of one ``site-packages`` folder list: its path
    (lower case, ``/``) -> (the recorded urlsafe-base64 SHA-256, the distribution)."""
    out: dict[str, tuple[str, str]] = {}
    for rec in sorted(Path(site).glob("*.dist-info/RECORD")):
        text = rec.read_text(encoding="utf-8", errors="replace")
        for row in csv.reader(io.StringIO(text)):
            if len(row) >= 2 and row[1].startswith("sha256="):
                p = os.path.normpath(os.path.join(site, row[0])).replace("\\", "/").lower()
                out[p] = (row[1][len("sha256=") :], rec.parent.name)
    return out


def package_record(path: str, sha256_hex: str) -> str | None:
    """The distribution whose RECORD lists this file with this SHA-256, if any."""
    p = path.replace("\\", "/")
    i = p.lower().find(SITE)
    if i < 0:
        return None
    got = package_records(p[: i + len(SITE) - 1]).get(
        os.path.normpath(p).replace("\\", "/").lower()
    )
    want = base64.urlsafe_b64encode(bytes.fromhex(sha256_hex)).rstrip(b"=").decode()
    return got[1] if got is not None and got[0] == want else None


def one_repo(item: tuple[str, str]) -> dict:
    """One git directory: skipped when it is this repository's object store, else every blob."""
    gd, tmp = item
    global GIT_TMP  # noqa: PLW0603  (a worker's temporary folder)
    GIT_TMP = Path(tmp)
    if same_repository(gd):
        return {"same_repository": True, "tics": [], "blobs": 0, "residual": []}
    try:
        t, nb, res = git_repo_tics(gd)
        return {"tics": sorted(t), "blobs": nb, "residual": res}
    except (subprocess.CalledProcessError, ValueError, OSError) as exc:
        return {"error": f"{type(exc).__name__}: {exc}"[:200]}


def files(merged: Path, out: Path, workers: int, tmp: Path) -> dict:
    m = json.loads(merged.read_text(encoding="utf-8"))
    tmp.mkdir(parents=True, exist_ok=True)
    items = [(rel, kind, size, str(tmp)) for rel, kind, size in m["unread"]]
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        recs = list(ex.map(one_file, items, chunksize=8))
        git_dirs = sorted({r["git_dir"] for r in recs if "git_dir" in r})
        repos = dict(zip(git_dirs, ex.map(one_repo, [(gd, str(tmp)) for gd in git_dirs]),
                         strict=True))  # fmt: skip
    for gd, v in repos.items():
        if "error" in v:
            for r in recs:
                if r.get("git_dir") == gd:
                    r["residual"] = [r["path"]]
    union: set[int] = set()
    for r in recs:
        union |= set(r["tics"])
    for v in repos.values():
        union |= set(v.get("tics", []))
    residual = [(r["path"], x) for r in recs for x in r["residual"]]
    residual += [(gd, x) for gd, v in repos.items() for x in v.get("residual", [])]
    by_bound: dict[str, list] = {}
    unbound = []
    for _path, member in residual:
        b = bound_of(member)
        if b is None:
            unbound.append(member)
        else:
            by_bound.setdefault(b, []).append(member)
    res = {"schema": SCHEMA, "root": m["root"], "labels": ["exploratory",
           "method_status: not_validated"], "files": recs, "git_dirs": repos,
           "tics": sorted(union), "residual_by_bound": {k: len(v) for k, v in by_bound.items()},
           "unbound": unbound, "wall_s": round(time.time() - t0, 1),
           "cpu_s": round(sum(r["cpu_s"] for r in recs), 1)}  # fmt: skip
    out.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    return res


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("files")
    f.add_argument("merged")
    f.add_argument("out")
    f.add_argument("--workers", type=int, default=2)
    f.add_argument("--git-tmp", default=".cache/v0519dn/git-tmp")
    a = ap.parse_args(argv)
    r = files(Path(a.merged), Path(a.out), a.workers, Path(a.git_tmp))
    print(len(r["files"]), "files", len(r["tics"]), "TICs", r["residual_by_bound"],
          len(r["unbound"]), "unbound", r["wall_s"], "s")  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
