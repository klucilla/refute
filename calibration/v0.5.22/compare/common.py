"""Shared helpers of the v0.5.22 comparator (lock-spec, sections 3 to 6). Standard library only.

Nothing here prints. Every reader has a size cap and fails with ``InputError`` and a fixed
class token, never with the content it read.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
from pathlib import Path

MAX_BYTES = 64 * 1024 * 1024
REL_TOL = 1e-6
ABS_TOL = 1e-12
_NUM = r"[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?"
NUM_RE = re.compile(_NUM)
SPLIT_RE = re.compile(f"({_NUM})")
INT_RE = re.compile(r"[-+]?\d+\Z")
FLOAT_RE = re.compile(_NUM + r"\Z")
TOKEN_RE = re.compile(r"[A-Za-z0-9_.:/+\-]{1,120}\Z")


class InputError(Exception):
    """A file that cannot be read as specified. ``args[0]`` is a fixed class token."""


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_bytes(path: Path, cap: int = MAX_BYTES) -> bytes:
    path = Path(path)
    if not path.is_file():
        raise InputError("absent")
    if path.stat().st_size > cap:
        raise InputError("too_large")
    return path.read_bytes()


def read_text(path: Path) -> str:
    try:
        return read_bytes(path).decode("utf-8")
    except UnicodeDecodeError:
        raise InputError("not_utf8") from None


def read_json(path: Path):
    try:
        return json.loads(read_text(path))
    except json.JSONDecodeError:
        raise InputError("bad_json") from None


def read_csv_rows(path: Path) -> list[list[str]]:
    try:
        return list(csv.reader(io.StringIO(read_text(path), newline="")))
    except csv.Error:
        raise InputError("bad_csv") from None


def floats_close(value: float, reference: float) -> bool:
    """Relative 1e-6 of the reference, or an absolute 1e-12 near zero (lock-spec, section 4)."""
    if value != value or reference != reference:  # NaN equals only NaN
        return value != value and reference != reference
    diff = abs(value - reference)
    return diff <= ABS_TOL or diff <= REL_TOL * abs(reference)


def scalar_equal(value: str, reference: str) -> bool:
    """One text token: integers exact, floats within tolerance, anything else exact."""
    if INT_RE.match(value) and INT_RE.match(reference):
        return int(value) == int(reference)
    if FLOAT_RE.match(value) and FLOAT_RE.match(reference):
        return floats_close(float(value), float(reference))
    return value == reference


def is_token(text: object) -> bool:
    return isinstance(text, str) and bool(TOKEN_RE.match(text))
