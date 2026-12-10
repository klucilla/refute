"""The upload scan (lock-spec, section 8, item 3): a closed schema for every file of the package.

It refuses a file not in ``SCHEMAS``, a file above 1 MB, a JSON object with a key the schema
does not name (so an ID-free data row cannot ride in an extra field), a string that is not a
short token, a float where the schema does not allow one, and an integer of 15 or more digits
other than the four source ids printed in the preprint (Table 2).

    python3 -I -B scan.py RESULTS_DIR

exits 0 when every file passes; otherwise it prints nothing and exits with the code of the
reason (``REASON_CODES``), which the workflow writes to the log as ``scan-refused <code>``.
"""

from __future__ import annotations

import json
import os
import re
import stat
import sys
from pathlib import Path

MAX_FILE = 1_000_000
ALLOWED_IDS = {5448465052078103040, 5448465052078627584, 5448465189517583360, 5448465189517583232}
TOKEN = re.compile(r"[A-Za-z0-9_.:/+\-]{1,120}\Z")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")
HEX40 = re.compile(r"[0-9a-f]{40}\Z")
DIGEST = re.compile(r"sha256:[0-9a-f]{64}\Z")
PAPER_VERDICTS = ["REPRODUCED", "NOT_REPRODUCED", "NOT_REPRODUCIBLE", "INCONCLUSIVE"]


class ScanError(Exception):
    """``args[0]`` is a fixed reason token."""


# schema nodes
INT, NUM, BOOL, TOK, HEX, NULL = "int", "num", "bool", "token", "hex64", "null"
H40, DIG = "hex40", "digest"


def L(node, n):  # noqa: N802 - schema constructors
    return ("list", node, n)


def O(required, optional=None):  # noqa: N802,E743
    return ("obj", required, optional or {})


def M(key, node, n):  # noqa: N802
    return ("map", key, node, n)


def E(*values):  # noqa: N802
    return ("enum", values)


def A(*nodes):  # noqa: N802
    return ("any", nodes)


C1_ROW = O(
    {
        "id": TOK,
        "predicate": TOK,
        "value": A(NUM, L(INT, 4), E("true", "false"), NULL),
        "status": E("pass", "fail", "error"),
    },
    {"error_class": TOK},
)
C2_ITEM = O(
    {
        "path": TOK,
        "command": INT,
        "skipped": BOOL,
        "exit_code": A(INT, NULL),
        "regenerated": BOOL,
        "status": E("pass", "fail", "absent", "absent_after_error", "not_run", "reference_missing"),
    },
    {
        "content": E("excluded"),
        "error_class": TOK,
        "compared": INT,
        "outside": INT,
        "locations": L(L(INT, 8), 20),
    },
)
C3_UNIT = O(
    {"unit": TOK, "status": E("pass", "fail", "absent_after_error", "not_run")},
    {"value": A(INT, NULL), "error_class": TOK},
)
C4_STATS = {k: INT for k in ("a", "b", "n7", "c_found", "c_n", "d_found", "d_n")}
C4_SEED = O(
    {"seed": INT, "status": E("reported", "missing")},
    {**C4_STATS, **{f"in_{k}": BOOL for k in "abcd"}},
)
CLAIMS = E("C1", "C2", "C3")
VERDICT = O(
    {
        "verdict": E(*PAPER_VERDICTS),
        "expected": INT,
        "completed": INT,
        "failed": INT,
        "integrity_checked": INT,
        "integrity_total": INT,
    }
)
CMD = O({"index": INT, "skipped": BOOL, "exit_code": A(INT, NULL)})
PROVENANCE = O(
    {
        "case": TOK,
        "run_id": INT,
        "run_attempt": INT,
        "refute_commit": H40,
        "author_commit": H40,
        "author_commit_ok": BOOL,
        "image_digest": DIG,
        "lock_sha256": HEX,
        "workflow_blob": H40,
        "key_fingerprint": H40,
        "gpg_version": TOK,
        "wheels": L(HEX, 20),
        "install": O(
            {
                "status": E("installed", "failed", "skipped"),
                "wheels_verified": INT,
                "wheels_total": INT,
            },
            {"attribution": E("author", "sandbox", "unknown")},
        ),
        "probes": O({"author": INT, "comparator": INT}),
        "preflight": O({"bash": BOOL, "nice": BOOL, "shasum": BOOL, "python": BOOL}),
        "containment": O(
            {
                "bundle_unchanged": BOOL,
                "reference_unchanged": BOOL,
                "results_clean": BOOL,
                "containers_stopped": BOOL,
            }
        ),
        "commands": L(CMD, 20),
        "c4_runs": INT,
        "c4_refused": BOOL,
        "host_stop": E("none", "disk", "cleanup"),
        "reference_files": INT,
        "zenodo": O({"files": INT, "md5_ok": INT, "sha256": L(HEX, 6)}),
        "archive_v1": O({"verified": BOOL, "equal": INT, "differing": INT, "missing": INT}),
        "bytes": O({"author_tree": INT, "zenodo": INT, "wheels": INT, "image": INT}),
        "disk_peak": INT,
    }
)
SCHEMAS = {
    "c1.json": O({"claim": E("C1"), "rows": L(C1_ROW, 60), "files_read": L(TOK, 40)}),
    "c2.json": O({"claim": E("C2"), "items": L(C2_ITEM, 80)}),
    "c3.json": O({"claim": E("C3"), "units": L(C3_UNIT, 6)}),
    "c4.json": O(
        {"diagnostic": E("C4"), "status": E("reported", "not_run"), "seeds": L(C4_SEED, 20)},
        {
            "baseline": O(C4_STATS),
            "band_a": INT,
            "band_b": INT,
            "seeds_inside": O({k: INT for k in "abcd"}),
        },
    ),
    "c5.json": O({"diagnostic": E("C5"), "status": E("not_assessed_artifact_missing")}),
    "attribution.json": M(
        r"[0-9]{1,2}",
        O({"attribution": E("author", "sandbox", "unknown", "none", "not_run"), "exception": TOK}),
        20,
    ),
    "integrity.json": M(
        r"C[1-3]",
        O({"checked": INT, "total": INT, "pin_failures": INT}, {"unlisted": INT}),
        3,
    ),
    "verdicts.json": O(
        {
            # all three claims, always: an empty or partial map is refused
            "verdicts": O({"C1": VERDICT, "C2": VERDICT, "C3": VERDICT}),
            "comparator_errors": M(r"[A-Za-z0-9]{1,20}", TOK, 10),
        }
    ),
    "provenance.json": PROVENANCE,
    "status.json": O({"lines": L(L(TOK, 2), 40)}),
}


def _no_dupes(pairs):
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ScanError("duplicate_key")
    return dict(pairs)


def check(node, value, where="$"):
    if node == INT:
        if isinstance(value, bool) or not isinstance(value, int):
            raise ScanError(f"not_int:{where}")
        if len(str(abs(value))) >= 15 and value not in ALLOWED_IDS:
            raise ScanError(f"long_int:{where}")
    elif node == NUM:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ScanError(f"not_num:{where}")
        if isinstance(value, int):
            check(INT, value, where)
    elif node == BOOL:
        if not isinstance(value, bool):
            raise ScanError(f"not_bool:{where}")
    elif node == TOK:
        if not isinstance(value, str) or not TOKEN.match(value):
            raise ScanError(f"not_token:{where}")
        if re.search(r"[0-9]{15,}", value):
            raise ScanError(f"long_int:{where}")
    elif node == HEX:
        if not isinstance(value, str) or not HEX64.match(value):
            raise ScanError(f"not_hex:{where}")
    elif node == H40:
        if not isinstance(value, str) or not HEX40.match(value):
            raise ScanError(f"not_hex40:{where}")
    elif node == DIG:
        if not isinstance(value, str) or not DIGEST.match(value):
            raise ScanError(f"not_digest:{where}")
    elif node == NULL:
        if value is not None:
            raise ScanError(f"not_null:{where}")
    elif node[0] == "list":
        if not isinstance(value, list) or len(value) > node[2]:
            raise ScanError(f"bad_list:{where}")
        for i, v in enumerate(value):
            check(node[1], v, f"{where}[{i}]")
    elif node[0] == "obj":
        if not isinstance(value, dict):
            raise ScanError(f"not_obj:{where}")
        required, optional = node[1], node[2]
        for k in value:
            if k not in required and k not in optional:
                raise ScanError(f"unknown_key:{where}")
        for k, sub in required.items():
            if k not in value:
                raise ScanError(f"missing_key:{where}")
            check(sub, value[k], f"{where}.{k}")
        for k, sub in optional.items():
            if k in value:
                check(sub, value[k], f"{where}.{k}")
    elif node[0] == "map":
        if not isinstance(value, dict) or len(value) > node[3]:
            raise ScanError(f"bad_map:{where}")
        for k, v in value.items():
            if not re.fullmatch(node[1], k):
                raise ScanError(f"bad_map_key:{where}")
            check(node[2], v, f"{where}.*")
    elif node[0] == "enum":
        if value not in node[1] or isinstance(value, bool):
            raise ScanError(f"not_enum:{where}")
    elif node[0] == "any":
        for sub in node[1]:
            try:
                check(sub, value, where)
                return
            except ScanError:
                continue
        raise ScanError(f"no_match:{where}")
    else:
        raise ScanError("bad_schema")


def read_regular(path: Path) -> bytes:
    """The bytes of ``path``, opened without following a link and without blocking (a pipe or
    a device is never read): anything but a regular file is ``not_a_file``."""
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    try:
        fd = os.open(path, flags | getattr(os, "O_BINARY", 0))
    except OSError:
        raise ScanError("not_a_file") from None
    with os.fdopen(fd, "rb") as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
            raise ScanError("not_a_file")
        data = f.read(MAX_FILE + 1)
    if len(data) > MAX_FILE:
        raise ScanError("too_large")
    return data


def scan_file(path: Path) -> None:
    name = path.name
    if name not in SCHEMAS:
        raise ScanError("unknown_file")
    data = read_regular(path)
    try:
        value = json.loads(
            data.decode("utf-8"),
            object_pairs_hook=_no_dupes,
            parse_constant=lambda c: (_ for _ in ()).throw(ScanError("constant")),
        )
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ScanError("bad_json") from None
    check(SCHEMAS[name], value)


def scan_dir(folder: Path) -> int:
    files = sorted(p for p in Path(folder).iterdir())
    for p in files:
        if not p.is_file() or p.is_symlink():
            raise ScanError("not_a_file")
        scan_file(p)
    if {p.name for p in files} != set(SCHEMAS):
        raise ScanError("file_set")
    return len(files)


# the reason of a ScanError is the token before ":"; its exit code is 10 + its index here
REASON_CODES = (
    "unknown_file",
    "too_large",
    "bad_json",
    "constant",
    "duplicate_key",
    "not_a_file",
    "file_set",
    "not_int",
    "long_int",
    "not_num",
    "not_bool",
    "not_token",
    "not_hex",
    "not_hex40",
    "not_digest",
    "not_null",
    "bad_list",
    "not_obj",
    "unknown_key",
    "missing_key",
    "bad_map",
    "bad_map_key",
    "not_enum",
    "no_match",
    "bad_schema",
)


def reason_code(exc: ScanError) -> int:
    token = str(exc.args[0]).split(":", 1)[0] if exc.args else ""
    return 10 + REASON_CODES.index(token) if token in REASON_CODES else 99


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        return 2
    try:
        scan_dir(Path(argv[0]))
    except ScanError as exc:
        return reason_code(exc)
    except OSError:
        return 98
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
