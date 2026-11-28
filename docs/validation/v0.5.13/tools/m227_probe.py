"""Step 2 (#227), unit ``m227-probe``: the probe, once, and its decision from the JUnit XML (the
approved plan, ``step2/plan-proposed-r2.md``, section 3, unit 8, and section 4).

    m227_probe.py <the #218 approval comment URL>

**The threat model** is the maintainer's (AH1, #218, block AH; recorded in
``docs/validation/v0.5.13/manifests/m227-launch-threat-model.md``): these checks defend against
accidental errors, not against deliberate tampering by the machine's operator.

**When.** Only after the maintainer approves the probe in #218, launched by ``launch_v6.py``, and
only if, with the rule of ``tools/m227_launch_check.py`` (AH2), shared with the launcher:
- its one argument is exactly a #218 comment URL (exact equality: ``fullmatch``, ASCII digits,
  nothing before or after), equal to the launcher's ``--approval`` and to its recorded
  consumption;
- the binding is read once, and that snapshot is its committed blob at ``HEAD``; the manifest's,
  its README's and every identity file's SHA-256 equal the binding's;
- the order-proof receipt is read once, and its SHA-256 (equal to the one the launcher
  recorded), its schema, its ``passed`` and its binding come from those same bytes;
- the whole working tree is clean and ``HEAD`` is the receipt's evidence commit, whose only
  parent is the bound source commit and whose only changes are the three evidence files; only
  the meter's journal (``log.jsonl``, ``caps-ledger.json``) and the untracked receipt may differ;
  no ``assume-unchanged`` or ``skip-worktree`` flag;
- **one approval, one run, per binding:** this is the live run of the launch (the exact folder
  ``.cache/v0513/runs/m227-probe__<attempt id[:12]>/out``; its ``before`` entry is the journal's
  last, with no ``after`` or ``abandoned`` entry), it holds the single-use credential that
  ``launch_v6.py`` gave this attempt (``REFUTE_M227_TOKEN``, whose SHA-256 the journal keeps),
  no other entry consumed this binding or this approval, and the marker
  ``step2/m227-probe-consumed-<binding SHA-256[:16]>.json`` does not exist. The tool creates the
  marker exclusively before pytest starts. A re-probe needs a new binding with a new order proof
  and its own approval (plan r2, section 4); failed and abandoned attempts keep their records.

**What.** ``scripts/run_tests_affinity.ps1`` (threads 8 to 31) runs pytest on
``docs/validation/v0.5.13/step2/probe_m227.py`` alone, with ``--junitxml`` into this run's folder,
``PYTEST_ADDOPTS=-o xfail_strict=true`` and ``PYTHONPYCACHEPREFIX`` (this run's own folder: no
``.pyc`` of the tree is read), both set by this tool for pytest's process. The probe file itself
checks the SHA-256 of the manifest bytes it loads against the binding (AH2, item 4). Then, from
the XML only:
- every frozen test ID occurs exactly once, with the probe module's class name, and no other test
  case occurs;
- every one passed: zero failures, errors, skips and expected failures;
- the suite's own totals agree (tests = frozen; failures, errors and skipped = 0);
- pytest exited 0;
- the binding and the manifest still have the checked bytes after the run.

**After the run (AI2).** The approval comment is read again on GitHub: it must still exist, never
edited (``updated_at`` equal to ``created_at``), with the body SHA-256 that the launcher read. If
not, the result is marked (``marked: true``) and the tool exits 4: the work stops for the
maintainer. The decision itself is not changed by the mark.

**The approval at launch (AI1, item 2).** ``launch_v6.py`` reads the comment on GitHub under its
lock, just before it writes the consumption; this tool checks the snapshot recorded there
(``m227_launch_check.approval_snapshot_ok``). The unit is declared a GitHub network unit for
those two reads; pytest itself runs with ``--disable-socket``.

Writes ``$REFUTE_RUN_OUT/junit.xml`` and ``probe-result.json`` (the counts, the IDs that failed,
the decision: ``pass`` only if all hold, and the mark). Exit 0 on ``pass``, 3 otherwise, 4 if
marked; a refusal before the run exits 2 and runs nothing. Labels: exploratory,
method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import types
import xml.etree.ElementTree as ET  # noqa: N817 - the standard alias
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
V = ROOT / "docs" / "validation" / "v0.5.13"
PROBE = "docs/validation/v0.5.13/step2/probe_m227.py"
CLASSNAME = "docs.validation.v0.5.13.step2.probe_m227"


# The shared check, executed from its source text: no bytecode cache is read (AH3 review,
# round 1, finding 6).
chk = types.ModuleType("m227_launch_check")
chk.__file__ = str(HERE / "m227_launch_check.py")
exec(compile(Path(chk.__file__).read_text(encoding="utf-8"), chk.__file__, "exec"), chk.__dict__)  # noqa: S102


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
    if tag and len(tag) == 12 and folder.name == f"m227-probe__{tag}" and out.name == "out":
        own = next((e for e in entries if e.get("event") == "before"
                    and e.get("unit") == "m227-probe"
                    and e["attempt_id"][:12] == tag), None)  # fmt: skip
    live = bool(
        own
        and entries[-1] is own
        and not any(
            e.get("event") in ("after", "abandoned") and e.get("attempt_id") == own["attempt_id"]
            for e in entries
        )  # fmt: skip
    )
    return entries, own, live


def consumed_marker(binding_sha: str) -> Path:
    return V / "step2" / f"m227-probe-consumed-{binding_sha[:16]}.json"


def refusals(approval: object, out: Path, bdata: bytes, bsha: str) -> list[str]:
    """Every check before the run, on ONE snapshot of the binding's bytes."""
    bad = []
    if not chk.approval_ok(approval):
        bad.append("the argument is not exactly a #218 approval comment URL")
    b = json.loads(bdata)
    files = {
        b["manifest"]["path"]: b["manifest"]["sha256"],
        b["manifest_readme"]["path"]: b["manifest_readme"]["sha256"],
        **b["identity_sha256"],
    }
    for path, want in files.items():
        if hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != want:
            bad.append(f"{path} differs from the binding")
    try:
        rname, rsha, receipt = chk.receipt_snapshot(bsha)
    except (OSError, ValueError) as exc:
        return [*bad, str(exc)]
    bad += chk.tree_problems(b, rname, receipt)
    bad += chk.env_problems()[0]
    entries, own, live = this_attempt(out)
    c = (own or {}).get("consumption") or {}
    # The approval snapshot that launch_v6.py took under its lock (AI1, item 2).
    appr = c.get("approval_check") or {}
    bad += chk.approval_snapshot_ok(appr, approval, bsha, receipt)
    token = os.environ.get("REFUTE_M227_TOKEN", "")
    if not live:
        bad.append("this is not the live run of a launched m227-probe attempt")
    elif own.get("launcher") != "launch_v6.py" or own.get("approval_or_trigger") != approval:
        bad.append("the run was not launched by launch_v6.py with exactly this approval")
    elif c.get("binding_sha256") != bsha or c.get("approval") != approval:
        bad.append("the launcher's consumption names another binding or approval")
    elif c.get("attempt_id") != own["attempt_id"]:
        bad.append("the consumption names another attempt")
    elif not token or hashlib.sha256(token.encode()).hexdigest() != c.get("token_sha256"):
        bad.append("no single-use credential of this attempt from its launcher")
    elif (c.get("receipt"), c.get("receipt_sha256")) != (rname, rsha):
        bad.append("the receipt differs from the one the launcher validated")
    elif c.get("comment_id") != appr.get("comment_id"):
        bad.append("the consumption's comment id differs from its approval snapshot")
    for e in entries:
        oc = e.get("consumption") if e.get("event") == "before" else None
        if (
            oc
            and e is not own
            and (
                oc.get("binding_sha256") == bsha
                or oc.get("approval") == approval
                or (appr and oc.get("comment_id") == appr.get("comment_id"))
            )
        ):
            bad.append("this binding or approval was consumed by an earlier launch")
    if consumed_marker(bsha).exists():
        bad.append("the consumption marker of this binding exists")
    return bad


def main() -> int:
    out = Path(os.environ["REFUTE_RUN_OUT"])
    approval = sys.argv[1] if len(sys.argv) == 2 else None
    try:
        bdata, bsha = chk.binding_snapshot()  # the one snapshot of the binding
    except (OSError, ValueError) as exc:
        sys.stdout.write(json.dumps({"refused": [str(exc)]}) + "\n")
        return 2
    bad = refusals(approval, out, bdata, bsha)
    if bad:
        sys.stdout.write(json.dumps({"refused": bad}) + "\n")
        return 2
    binding = json.loads(bdata)
    # Consume the lock before anything runs: an exclusive creation.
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
    sums = {
        "manifest": binding["manifest"]["sha256"],
        "recipes": binding["identity_sha256"]["docs/validation/v0.5.13/step2/recipes.json"],
        "binding": bsha,
    }
    env = chk.pytest_env(dict(os.environ), out, sums)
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
        unchanged = (ROOT / chk.BINDING).read_bytes() == bdata and (
            ROOT / binding["manifest"]["path"]
        ).read_bytes() == mdata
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
            "inputs_unchanged_after_run": unchanged,
            "decision": "pass" if ok else "fail",
            "pass": ok,
        })  # fmt: skip
    # AI2: after the run, the approval comment is read again on GitHub; it must still exist,
    # never edited (updated_at equal to created_at), with the body SHA-256 read at the launch.
    # If not, the result is MARKED (exit 4): the work stops for the maintainer.
    snap = (own.get("consumption") or {}).get("approval_check") or {}
    after = chk.approval_after_run(snap)
    doc["approval_after_run"] = after
    doc["marked"] = not after["unchanged"]
    if doc["marked"]:
        doc["mark"] = ("AI2: the approval comment was edited or deleted after the launch's "
                       "check; the result is marked and the work stops")  # fmt: skip
    text = json.dumps(doc, indent=1) + "\n"
    (out / "probe-result.json").write_text(text, encoding="utf-8", newline="\n")
    sys.stdout.write(json.dumps({k: doc[k] for k in ("decision", "pass", "marked")}) + "\n")
    if doc["marked"]:
        return 4
    return 0 if doc["pass"] else 3


if __name__ == "__main__":
    raise SystemExit(main())
