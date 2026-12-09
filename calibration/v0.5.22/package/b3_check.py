"""The deterministic check between the lock (b1, b2) and the first run of the author's code (b3).

    python3 -I b3_check.py RUNS_JSON EXPECTED_JSON LOCK_COMMIT WORKFLOW_FILE

``RUNS_JSON`` is collected after the synthetic runs of stop (b2), from the GitHub API of the run
repository (run conclusion, step names and conclusions, artifacts and their sizes, the inputs)
and, for the two valid cases only, the verdicts read from their decrypted synthetic packages.
``EXPECTED_JSON`` is ``synthetic/expected.json`` of the locked bundle, ``LOCK_COMMIT`` the full SHA
of the lock commit and ``WORKFLOW_FILE`` the bundle's ``workflow/replicate.yml``, whose git blob id
(LF line endings) the run repository's workflow must have. The check passes only if:

1. every case of ``EXPECTED_JSON`` ran exactly once, with the locked Refute commit and the locked
   workflow blob;
2. each fail-closed case ended in failure at its own step (``fail_step``: the first step whose
   conclusion is ``failure``) and uploaded no artifact;
3. each valid case succeeded, uploaded exactly one artifact named ``sealed``, and its decrypted
   package shows the expected verdicts, both network probes failing as they must, every
   preflight tool present and every containment check true;
4. the two valid cases have different verdicts, and identical public metadata: the same ordered
   step names and conclusions, the same artifact name and the same artifact size;
5. no planted string of ``EXPECTED_JSON`` appears in any run's real log (``log_lines``, from
   ``gh run view --log``);
6. every run's token had no permission (``token_permissions``: the lines of the log's
   "GITHUB_TOKEN Permissions" group, an empty list).

It prints one line, ``b3-check: pass`` or ``b3-check: fail <reason>``, and exits 0 or 3. It reads
no real data and runs nothing.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ARTIFACT = "sealed"


def git_blob_id(data: bytes) -> str:
    data = data.replace(b"\r\n", b"\n")
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def check(runs: dict, expected: dict, lock_commit: str, workflow_blob: str) -> str | None:
    commit, blob = runs.get("refute_commit"), runs.get("workflow_blob")
    if commit != lock_commit or blob != workflow_blob:
        return "pins"
    by_case: dict[str, dict] = {}
    for run in runs.get("runs", []):
        case = run.get("case")
        if case in by_case:
            return f"duplicate:{case}"
        by_case[case] = run
    cases = set(expected["fail_closed"]) | set(expected["valid"])
    if set(by_case) != cases:
        return "case_set"
    for case, run in by_case.items():
        if run.get("refute_commit") != commit or run.get("workflow_blob") != blob:
            return f"run_pins:{case}"
    for case in expected["fail_closed"]:
        run = by_case[case]
        if run.get("conclusion") != "failure":
            return f"not_failed:{case}"
        if run.get("artifacts"):
            return f"artifact:{case}"
        failed = [s.get("name") for s in run.get("steps", []) if s.get("conclusion") == "failure"]
        if not failed or failed[0] != expected["fail_step"][case]:
            return f"fail_step:{case}"
    public = []
    for case, want in expected["valid"].items():
        run = by_case[case]
        if run.get("conclusion") != "success":
            return f"not_success:{case}"
        arts = run.get("artifacts") or []
        if len(arts) != 1 or arts[0].get("name") != ARTIFACT:
            return f"artifact:{case}"
        if run.get("verdicts") != want:
            return f"verdicts:{case}"
        prov = run.get("provenance") or {}
        if prov.get("probes") != {"author": 1, "comparator": 1}:
            return f"probes:{case}"
        if not prov.get("preflight") or not all(prov["preflight"].values()):
            return f"preflight:{case}"
        if not prov.get("containment") or not all(prov["containment"].values()):
            return f"containment:{case}"
        steps = [(s.get("name"), s.get("conclusion")) for s in run.get("steps", [])]
        if not steps or any(c != "success" for _, c in steps):
            return f"steps:{case}"
        public.append((steps, arts[0].get("name"), arts[0].get("size_in_bytes")))
    if len(public) != 2:
        return "valid_count"
    if list(expected["valid"].values())[0] == list(expected["valid"].values())[1]:
        return "same_verdicts"
    if public[0] != public[1]:
        return "distinguishable"
    for case, run in by_case.items():
        if run.get("token_permissions") != []:
            return f"token:{case}"
        lines = run.get("log_lines")
        if not isinstance(lines, list):
            return f"log:{case}"
        if any(s in line for line in lines for s in expected["planted"]):
            return f"planted:{case}"
    return None


def main(argv: list[str]) -> int:
    try:
        runs = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
        expected = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
        blob = git_blob_id(Path(argv[3]).read_bytes())
        reason = check(runs, expected, argv[2], blob)
    except (IndexError, OSError, KeyError, TypeError, AttributeError, json.JSONDecodeError):
        reason = "input"
    print("b3-check: pass" if reason is None else f"b3-check: fail {reason}")
    return 0 if reason is None else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
