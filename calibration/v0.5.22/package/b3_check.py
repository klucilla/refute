"""The deterministic check between the lock (b1, b2) and the first run of the author's code (b3).

    python3 -I -B b3_check.py RUNS_JSON EXPECTED_JSON LOCK_COMMIT WORKFLOW_FILE

``RUNS_JSON`` is collected after the synthetic runs of stop (b2) (lock-spec, section 9): from the
GitHub API of the run repository (each run's conclusion, ``head_sha``, ``path`` and ``event``, its
job's step names and conclusions, its artifacts and their sizes), from ``gh run view --log``
(``log_lines``), from the run's summary page (``summary_lines``), from ``run_identity.py`` on the
run repository (``run_repo_head``, the commit it checked, and the blob it found) and, for the two
valid cases only, from their decrypted synthetic packages (verdicts and provenance).
``EXPECTED_JSON`` is ``synthetic/expected.json`` of the locked bundle, ``LOCK_COMMIT`` the full SHA
of the lock commit and ``WORKFLOW_FILE`` the bundle's ``workflow/replicate.yml``, whose git blob id
(LF line endings) the run repository's workflow must have. The check passes only if:

1. the identity is the locked one: ``run_identity.py`` found the locked blob as the only file of the
   run repository at ``run_repo_head``, the tag ``v0522-b2`` (``dispatch_tag``) points there, and
   every case ran exactly once, by ``workflow_dispatch`` on that tag (``head_branch``), from
   ``.github/workflows/replicate.yml`` at that commit, with the locked Refute commit;
2. every run's job has the expected steps in order (``expected["steps"]``; the runner's own steps
   such as "Set up job" are ignored), with a non-empty real log and a list of summary lines;
3. each fail-closed case failed at its own step (``fail_step``): every step before it succeeded, it
   failed, every step after it was skipped; it uploaded no artifact; its log holds each of its
   evidence lines (``evidence``) and no ``upload-ready``, and a case refused by the scan holds no
   ``scan-step-done``;
4. each valid case succeeded with every step, uploaded exactly one artifact named ``sealed`` of a
   positive size, logged ``scan-step-done`` and ``upload-ready``, and its decrypted package shows
   the expected verdicts, both network probes failing as they must, every preflight tool present
   and every containment check true, and no early host stop (``host_stop`` ``none``);
5. the two valid cases have different verdicts, and identical public metadata: the same ordered
   step names and conclusions, the same artifact name and the same artifact size;
6. no planted string of ``EXPECTED_JSON`` appears in any run's real log or summary;
7. every run's token had no permission (``token_permissions``: the lines of the log's
   "GITHUB_TOKEN Permissions" group, an empty list).

It prints one line, ``b3-check: pass`` or ``b3-check: fail <reason>``, and exits 0 or 3. It reads
no real data and runs nothing.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ARTIFACT = "sealed"
WORKFLOW_PATH = ".github/workflows/replicate.yml"
EVENT = "workflow_dispatch"
# the tag the synthetic runs of stop (b2) are dispatched on (``--ref``); run_identity.py checks
# that it points at ``run_repo_head`` before the first dispatch and after the last run
DISPATCH_TAG = "v0522-b2"
HEX40 = re.compile(r"[0-9a-f]{40}\Z")


def git_blob_id(data: bytes) -> str:
    data = data.replace(b"\r\n", b"\n")
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def has_line(lines: list, text: str) -> bool:
    """A log line from ``gh run view --log`` ends with the status line after a space."""
    return any(isinstance(ln, str) and ln.rstrip("\r\n").endswith(" " + text) for ln in lines)


def step_list(run: dict, names: list[str]) -> list[tuple]:
    return [
        (s.get("name"), s.get("conclusion")) for s in run.get("steps", []) if s.get("name") in names
    ]


def check(runs: dict, expected: dict, lock_commit: str, workflow_blob: str) -> str | None:
    commit, blob, head = (
        runs.get("refute_commit"),
        runs.get("workflow_blob"),
        runs.get("run_repo_head"),
    )
    if commit != lock_commit or blob != workflow_blob:
        return "pins"
    if not (isinstance(head, str) and HEX40.match(head)):
        return "identity"
    if runs.get("dispatch_tag") != DISPATCH_TAG:
        return "identity"
    names = list(expected["steps"])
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
        if (
            run.get("head_sha") != head
            or run.get("head_branch") != DISPATCH_TAG
            or run.get("workflow_path") != WORKFLOW_PATH
            or run.get("event") != EVENT
        ):
            return f"run_identity:{case}"
        lines, summary = run.get("log_lines"), run.get("summary_lines")
        if not isinstance(lines, list) or not lines:
            return f"log:{case}"
        if not isinstance(summary, list):
            return f"summary:{case}"
        if [n for n, _ in step_list(run, names)] != names:
            return f"step_names:{case}"
    for case in expected["fail_closed"]:
        run = by_case[case]
        if run.get("conclusion") != "failure":
            return f"not_failed:{case}"
        if run.get("artifacts"):
            return f"artifact:{case}"
        k = names.index(expected["fail_step"][case])
        want = ["success"] * k + ["failure"] + ["skipped"] * (len(names) - k - 1)
        if [c for _, c in step_list(run, names)] != want:
            return f"fail_step:{case}"
        lines = run["log_lines"]
        if not all(has_line(lines, ev) for ev in expected["evidence"][case]):
            return f"evidence:{case}"
        if has_line(lines, "upload-ready"):
            return f"upload_ready:{case}"
        if expected["fail_step"][case] == "package" and has_line(lines, "scan-step-done"):
            return f"scan_passed:{case}"
    public = []
    for case, want in expected["valid"].items():
        run = by_case[case]
        if run.get("conclusion") != "success":
            return f"not_success:{case}"
        arts = run.get("artifacts") or []
        if len(arts) != 1 or arts[0].get("name") != ARTIFACT:
            return f"artifact:{case}"
        size = arts[0].get("size_in_bytes")
        if isinstance(size, bool) or not isinstance(size, int) or size <= 0:
            return f"artifact_size:{case}"
        if not (
            has_line(run["log_lines"], "scan-step-done")
            and has_line(run["log_lines"], "upload-ready")
        ):
            return f"evidence:{case}"
        if run.get("verdicts") != want:
            return f"verdicts:{case}"
        prov = run.get("provenance") or {}
        if prov.get("probes") != {"author": 1, "comparator": 1}:
            return f"probes:{case}"
        if not prov.get("preflight") or not all(prov["preflight"].values()):
            return f"preflight:{case}"
        if not prov.get("containment") or not all(prov["containment"].values()):
            return f"containment:{case}"
        if prov.get("host_stop") != "none":
            return f"host_stop:{case}"
        steps = step_list(run, names)
        if any(c != "success" for _, c in steps):
            return f"steps:{case}"
        public.append((steps, arts[0].get("name"), size))
    if len(public) != 2:
        return "valid_count"
    if list(expected["valid"].values())[0] == list(expected["valid"].values())[1]:
        return "same_verdicts"
    if public[0] != public[1]:
        return "distinguishable"
    for case, run in by_case.items():
        if run.get("token_permissions") != []:
            return f"token:{case}"
        texts = [*run["log_lines"], *run["summary_lines"]]
        if any(not isinstance(t, str) for t in texts):
            return f"log:{case}"
        if any(s in t for t in texts for s in expected["planted"]):
            return f"planted:{case}"
    return None


def main(argv: list[str]) -> int:
    try:
        runs = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
        expected = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
        blob = git_blob_id(Path(argv[3]).read_bytes())
        reason = check(runs, expected, argv[2], blob)
    except (IndexError, OSError, KeyError, TypeError, AttributeError, ValueError):
        reason = "input"
    print("b3-check: pass" if reason is None else f"b3-check: fail {reason}")
    return 0 if reason is None else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
