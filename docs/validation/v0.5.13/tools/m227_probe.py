"""Step 2 (#227), unit ``m227-probe``: the probe, once, and its decision from the JUnit XML (the
approved plan, ``step2/plan-proposed-r2.md``, section 3, unit 8, and section 4).

    m227_probe.py <the #218 approval comment URL>

**When.** Only after the maintainer approves the probe in #218, and only if:
- the launcher's order-proof check passes: the unit names the binding
  ``manifests/m227-binding.json`` in ``order_proof``, so the launcher refuses to start without a
  passing receipt of ``order_proof_v2.py`` for its committed blob (the evidence commit touches
  only ``manifests/``, is on ``origin/main``, carries the trailer ``CI: order-proof``, and its
  push run of ``ci.yml`` was created before now and is record-only);
- its one argument is a #218 comment URL (the approval; the launcher records it with
  ``--approval``);
- the manifest's, its README's and every identity file's SHA-256 equal the binding's;
- ``HEAD`` descends from the bound source commit, and the binding's frozen paths (``src/``,
  ``tests/``, ``scripts/``, ``pyproject.toml``, ``uv.lock``, the phase's tools, the probe file,
  the recipes and the probe unit) have no local change or untracked file and are identical to
  the bound source commit (AG2, finding 4);
- **one approval, one run, per binding** (AG2, finding 5): the unit is launched only by
  ``launch_v6.py``, which consumes the approval under its lock and records the consumption
  (binding SHA-256 and approval) in the ``before`` entry. This tool requires that it is that
  entry's live run (the exact run folder; the entry is the journal's last, with no ``after`` or
  ``abandoned`` entry), with the same approval and binding; that no other entry consumed this
  binding or this approval; and that the marker ``step2/m227-probe-consumed-<binding SHA-256
  [:16]>.json`` does not exist. It creates the marker exclusively before pytest starts. A
  re-probe needs a new binding with a new order proof and its own approval (plan r2, section 4);
  failed and abandoned attempts keep their records.
- the frozen paths have no ignored file but ``__pycache__`` entries and no ``assume-unchanged``
  or ``skip-worktree`` flag, and pytest's process reads and writes bytecode only under this
  run's ``PYTHONPYCACHEPREFIX``;
- the run holds the single-use credential that ``launch_v6.py`` gave this attempt
  (``REFUTE_M227_TOKEN``, whose SHA-256 the journal keeps), and the order-proof receipt has the
  SHA-256 the launcher recorded and passes for this binding;
- every check, the marker and the decision use one snapshot of the binding's bytes; the binding
  and the manifest must still have those bytes after the run, or the decision is ``fail``.

**What.** ``scripts/run_tests_affinity.ps1`` (threads 8 to 31) runs pytest on
``docs/validation/v0.5.13/step2/probe_m227.py`` alone, with ``--junitxml`` into this run's folder
and ``PYTEST_ADDOPTS=-o xfail_strict=true`` set by this tool for pytest's process (the
launcher's allow-list refuses it in the unit; AG2, finding 3). Then, from the XML only:
- every frozen test ID occurs exactly once, with the probe module's class name, and no other test
  case occurs;
- every one passed: zero failures, errors, skips and expected failures (pytest writes an expected
  failure as a skip, and a strict unexpected pass as a failure);
- the suite's own totals agree (tests = frozen; failures, errors and skipped = 0);
- pytest exited 0.

Writes ``$REFUTE_RUN_OUT/junit.xml`` and ``probe-result.json`` (the counts, the IDs that failed and
the decision: ``pass`` only if all hold). Exit 0 on ``pass``, 3 otherwise; a refusal before the
run exits 2 and runs nothing. Failed attempts are kept, as the plan requires.
Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET  # noqa: N817 - the standard alias
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
V = ROOT / "docs" / "validation" / "v0.5.13"
BINDING = V / "manifests" / "m227-binding.json"
PROBE = "docs/validation/v0.5.13/step2/probe_m227.py"
CLASSNAME = "docs.validation.v0.5.13.step2.probe_m227"
APPROVAL = re.compile(r"^https://github\.com/klucilla/refute/issues/218#issuecomment-\d+$")


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=False)  # noqa: S603, S607


def this_attempt(out: Path) -> tuple[list[dict], dict | None, bool]:
    """The journal's entries, this run's own ``before`` entry, and whether it is open and last.

    The launcher names the run folder ``.cache/v0513/runs/m227-probe__<attempt id[:12]>`` and
    appends the ``before`` entry just before it starts the tool, under its lock: while this run
    is live, that entry is the journal's last, with no ``after`` or ``abandoned`` entry."""
    log = V / "log.jsonl"
    entries = [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines() if x.strip()]
    runs = (ROOT / ".cache" / "v0513" / "runs").resolve()
    folder = out.resolve().parent
    tag = folder.name.rsplit("__", 1)[-1] if folder.parent == runs else None
    own = None
    if tag and folder.name == f"m227-probe__{tag}" and out.resolve().name == "out":
        own = next((e for e in entries if e.get("event") == "before"
                    and e.get("unit") == "m227-probe"
                    and len(tag) == 12 and e["attempt_id"][:12] == tag), None)  # fmt: skip
    live = bool(
        own
        and entries[-1] is own
        and not any(
            e.get("event") in ("after", "abandoned") and e.get("attempt_id") == own["attempt_id"]
            for e in entries
        )  # fmt: skip
    )
    return entries, own, live


def frozen_problems(b: dict) -> list[str]:
    """The same freeze check as launch_v6.py's, repeated here (AG2, finding 4)."""
    bad = []
    flags = git("ls-files", "-v", "--", *b["frozen_paths"])
    if flags.returncode != 0:
        return ["git ls-files failed"]
    for line in flags.stdout.splitlines():
        if line and (line[0].islower() or line[0] in "Ss"):
            bad.append(f"an assume-unchanged or skip-worktree flag: {line[2:]}")
    st = git(
        "status", "--porcelain", "--ignored", "--untracked-files=all", "--", *b["frozen_paths"]
    )
    if st.returncode != 0:
        return ["git status failed"]
    for line in st.stdout.splitlines():
        path = line[3:]
        if line.startswith("!! ") and "__pycache__" in Path(path).parts:
            continue
        bad.append(f"a frozen path is changed, untracked or ignored: {path}")
    if git("merge-base", "--is-ancestor", b["source_commit"], "HEAD").returncode != 0:
        bad.append("HEAD does not descend from the bound source commit")
    if git("diff", "--quiet", b["source_commit"], "--", *b["frozen_paths"]).returncode != 0:
        bad.append("the frozen paths differ from the bound source commit (or git diff failed)")
    return bad


def refusals(approval: str | None, out: Path, bdata: bytes) -> list[str]:
    """Every check before the run, on ONE snapshot of the binding's bytes (``bdata``), the same
    snapshot that the marker and the decision use (review round 2, finding 2)."""
    bad = []
    if not approval or not APPROVAL.match(approval):
        bad.append("no #218 approval comment URL")
    b = json.loads(bdata)
    blob = subprocess.run(  # noqa: S603 - bytes, no newline translation
        ["git", "show", f"HEAD:{BINDING.relative_to(ROOT).as_posix()}"],  # noqa: S607
        cwd=ROOT, capture_output=True, check=False,
    )  # fmt: skip
    if blob.returncode != 0 or blob.stdout != bdata:
        bad.append("the binding is not committed at HEAD with these bytes")
    files = {
        b["manifest"]["path"]: b["manifest"]["sha256"],
        b["manifest_readme"]["path"]: b["manifest_readme"]["sha256"],
        **b["identity_sha256"],
    }
    for path, want in files.items():
        if hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != want:
            bad.append(f"{path} differs from the binding")
    # AG2, finding 4: the executable inputs must be clean (no change, untracked or ignored file
    # but __pycache__, which pytest's PYTHONPYCACHEPREFIX makes unread) and identical to the
    # bound source commit.
    bad += frozen_problems(b)
    # AG2, finding 5: one approval, one run, per binding. launch_v6.py consumed it under its
    # lock and recorded the consumption in this run's before entry; this run must be that live
    # entry, with the same binding and approval, and no other entry may consume either.
    entries, own, live = this_attempt(out)
    bsha = hashlib.sha256(bdata).hexdigest()
    c = (own or {}).get("consumption") or {}
    token = os.environ.get("REFUTE_M227_TOKEN", "")
    receipt = V / "order-proofs" / str(c.get("receipt", ""))
    if not live:
        bad.append("this is not the live run of a launched m227-probe attempt")
    elif own.get("launcher") != "launch_v6.py" or own.get("approval_or_trigger") != approval:
        bad.append("the run was not launched by launch_v6.py with this same approval")
    elif c.get("binding_sha256") != bsha or c.get("approval") != approval:
        bad.append("the launcher's consumption names another binding or approval")
    elif c.get("attempt_id") != own["attempt_id"]:
        bad.append("the consumption names another attempt")
    elif not token or hashlib.sha256(token.encode()).hexdigest() != c.get("token_sha256"):
        bad.append("no single-use credential of this attempt from its launcher")
    elif not (c.get("receipt") and receipt.is_file()) or (
        hashlib.sha256(receipt.read_bytes()).hexdigest() != c.get("receipt_sha256")
    ):
        bad.append("the order-proof receipt differs from the one the launcher checked")
    else:
        r = json.loads(receipt.read_text(encoding="utf-8"))
        if not r.get("passed") or r.get("manifest_sha256") != bsha:
            bad.append("the order-proof receipt does not pass for this binding")
    for e in entries:
        oc = e.get("consumption") if e.get("event") == "before" else None
        if (
            oc
            and e is not own
            and (oc.get("binding_sha256") == bsha or oc.get("approval") == approval)
        ):
            bad.append("this binding or approval was consumed by an earlier launch")
    if consumed_marker(bsha).exists():
        bad.append("the consumption marker of this binding exists")
    return bad


def consumed_marker(binding_sha: str) -> Path:
    return V / "step2" / f"m227-probe-consumed-{binding_sha[:16]}.json"


def main() -> int:
    out = Path(os.environ["REFUTE_RUN_OUT"])
    approval = sys.argv[1] if len(sys.argv) > 1 else None
    bdata = BINDING.read_bytes()  # the one snapshot of the binding
    bad = refusals(approval, out, bdata)
    if bad:
        sys.stdout.write(json.dumps({"refused": bad}) + "\n")
        return 2
    binding = json.loads(bdata)
    bsha = hashlib.sha256(bdata).hexdigest()
    # Consume the lock before anything runs: an exclusive creation, so a second use of the
    # credential or the binding is refused even if the journal were not read.
    _, own, _ = this_attempt(out)
    token_sha = hashlib.sha256(os.environ["REFUTE_M227_TOKEN"].encode()).hexdigest()
    with open(consumed_marker(bsha), "x", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps({"approval": approval, "attempt_id": own["attempt_id"],
                             "binding_sha256": bsha, "token_sha256": token_sha},
                            indent=1) + "\n")  # fmt: skip
    mdata = (ROOT / binding["manifest"]["path"]).read_bytes()
    if hashlib.sha256(mdata).hexdigest() != binding["manifest"]["sha256"]:
        sys.stdout.write(json.dumps({"refused": ["the manifest changed after the checks"]}))
        return 2
    manifest = json.loads(mdata)
    frozen = [f"test_m227[{a['id']}]" for a in manifest["assertions"]]
    if [f"{PROBE}::{n}" for n in frozen] != binding["test_ids"]:
        sys.stdout.write(json.dumps({"refused": ["the manifest's IDs differ from the binding"]}))
        return 2
    junit = out / "junit.xml"
    cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
           str(ROOT / "scripts" / "run_tests_affinity.ps1"), "-Junit", str(junit),
           "-Tests", PROBE]  # fmt: skip
    # Finding 3 (AG2): the launcher's env allow-list refuses PYTEST_ADDOPTS in the unit, so this
    # versioned wrapper sets it for pytest's process only.
    # PYTHONPYCACHEPREFIX: pytest's process reads and writes bytecode only in this run's own
    # new folder, never a __pycache__ of the tree (AG2, finding 4).
    env = {**os.environ, "PYTEST_ADDOPTS": "-o xfail_strict=true",
           "PYTHONPYCACHEPREFIX": str(out / "pycache")}  # fmt: skip
    res = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False, env=env)  # noqa: S603
    doc: dict = {
        "labels": ["exploratory", "method_status: not_validated"],
        "approval": approval,
        "manifest_sha256": binding["manifest"]["sha256"],
        "pytest_exit": res.returncode,
        "frozen": len(frozen),
    }
    if not junit.exists():
        doc.update({"decision": "fail: no JUnit XML", "pass": False})
    else:
        root = ET.parse(junit).getroot()
        suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))
        totals = {k: sum(int(s.get(k, 0)) for s in suites)
                  for k in ("tests", "failures", "errors", "skipped")}  # fmt: skip
        cases = list(root.iter("testcase"))
        names = Counter(c.get("name") for c in cases)
        wrong_class = sorted(c.get("name") for c in cases if c.get("classname") != CLASSNAME)
        status = {}
        for c in cases:
            kids = {k.tag for k in c}
            st = ("failure" if "failure" in kids else "error" if "error" in kids
                  else "skipped" if "skipped" in kids else "passed")  # fmt: skip
            status[c.get("name")] = st
        counts = Counter(status.values())
        missing = sorted(set(frozen) - set(names))
        extra = sorted(set(names) - set(frozen))
        twice = sorted(n for n, k in names.items() if k != 1)
        not_passed = sorted(n for n, s in status.items() if s != "passed")
        # The snapshot again: the binding and the manifest the run read must be the bytes that
        # were checked before it (a change during the run fails the decision).
        unchanged = (
            BINDING.read_bytes() == bdata
            and (ROOT / binding["manifest"]["path"]).read_bytes() == mdata
        )
        doc["inputs_unchanged_after_run"] = unchanged
        ok = (
            unchanged
            and not (missing or extra or twice or not_passed or wrong_class)
            and len(cases) == len(frozen)
            and totals == {"tests": len(frozen), "failures": 0, "errors": 0, "skipped": 0}
            and res.returncode == 0
        )
        doc.update({
            "testcases": len(cases),
            "suite_totals": totals,
            "passed": counts.get("passed", 0),
            "failures": counts.get("failure", 0),
            "errors": counts.get("error", 0),
            "skipped_or_xfail": counts.get("skipped", 0),
            "missing": missing,
            "extra": extra,
            "more_than_once": twice,
            "wrong_class": wrong_class,
            "not_passed": not_passed,
            "decision": "pass" if ok else "fail",
            "pass": ok,
        })  # fmt: skip
    text = json.dumps(doc, indent=1) + "\n"
    (out / "probe-result.json").write_text(text, encoding="utf-8", newline="\n")
    sys.stdout.write(json.dumps({k: doc[k] for k in ("decision", "pass")}) + "\n")
    return 0 if doc["pass"] else 3


if __name__ == "__main__":
    raise SystemExit(main())
