"""The only writer of the job log (lock-spec, section 7, "Log check").

    python3 -I status.py WORD [COUNT | HASH]

A line is a word from ``WORDS``, optionally followed by one integer below 10**6 or one 64-hex
hash. The line is validated before it is written; a line that fails is never written and the
step fails with a fixed message. No word names a verdict, an outcome or a step's success.
"""

from __future__ import annotations

import re
import sys

WORDS = (
    "bundle-fetched",
    "gate-done",
    "author-fetched",
    "zenodo-fetched",
    "reference-files",
    "wheels-fetched",
    "image-pulled",
    "env-step-done",
    "probe-step-done",
    "preflight-step-done",
    "commands-step-done",
    "c4-step-done",
    "containment-step-done",
    "compare-step-done",
    "package-files",
    "scan-step-done",
    "package-bytes",
    "encrypted-sha256",
    "commitment-sha256",
    "upload-ready",
    # fail-closed evidence of the synthetic cases of stop (b2) and of a refused gate or scan;
    # each is followed by its fixed reason code or count (lock-spec, section 7, "Gate codes")
    "gate-refused",
    "planted-refused",
    "taint-done",
    "scan-refused",
)
FORBIDDEN = re.compile(
    r"reproduc|fragile|inconclusive|pass|fail|error|success|ok\b|verdict|refut|surviv|weaken",
    re.I,
)
COUNT = re.compile(r"[0-9]{1,6}\Z")
HEX = re.compile(r"[0-9a-f]{64}\Z")
STOP = "status: refused line"


def valid(args: list[str]) -> bool:
    if not args or len(args) > 2 or args[0] not in WORDS:
        return False
    if len(args) == 2 and not (COUNT.match(args[1]) or HEX.match(args[1])):
        return False
    line = " ".join(args)
    if FORBIDDEN.search(line):
        return False
    return "\n" not in line and "\r" not in line


def main(argv: list[str]) -> int:
    if not valid(argv):
        sys.stderr.write(STOP + "\n")
        return 3
    sys.stdout.write(" ".join(argv) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
