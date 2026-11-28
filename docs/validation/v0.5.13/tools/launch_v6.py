"""The metered launcher of v0.5.13, version 6: launch_v5.py, unchanged, with a consumable approval
and a pre-load freeze check for the units that declare ``"consume_approval": true`` (only
``m227-probe``). Every other unit runs exactly as under ``launch_v5.py``.

    .venv/Scripts/python.exe -I -B docs/validation/v0.5.13/tools/launch_v6.py <unit spec> [...]

The maintainer's decision AG2 (#218, block AG, 2026-11-28) approved the fixes of the three
launch findings of Codex's round 3 (thread 01a2233b); the fresh review of those fixes (thread
01a2235f, round 1) asked for the freeze check before the launcher loads its runner, and for the
approval's consumption under the launcher's lock. For such a unit:

**Before anything of the launcher is loaded** (``launch_v5.py`` to ``launch_v1.py`` and
``docs/validation/v0.5.12/tools/jobrun.py``):
- the bytecode cache is redirected to a new, empty folder (``sys.pycache_prefix``), so no
  ``.pyc`` in the tree is read;
- the binding named in ``order_proof`` must be committed at ``HEAD`` with the bytes on disk;
- its frozen paths (which include the launcher files, ``jobrun.py``, ``src/`` and the pytest
  configuration and collection points) must have no change, untracked file or ignored file other
  than a ``__pycache__`` entry, and must be identical to the bound source commit, which ``HEAD``
  must descend from. Any ``git`` failure refuses.

**Under the launcher's lock** (in ``check_retry``, which reads the journal under the lock):
- ``--approval`` must be a #218 comment URL, and the unit's only argument must be that same URL;
- no earlier ``before`` entry may carry a consumption with the same binding SHA-256 (one run per
  binding) or the same approval (one run per approval), whatever that attempt's outcome;
- the ``before`` entry records the consumption: the binding, its SHA-256, the source commit and
  the approval. Failed and abandoned attempts keep their records.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

_HERE = Path(__file__).resolve().parent
ROOT = _HERE.parents[3]
APPROVAL = re.compile(r"^https://github\.com/klucilla/refute/issues/218#issuecomment-\d+$")


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=False)  # noqa: S603, S607


def _refuse(why: str) -> None:
    raise SystemExit(f"refused (launch_v6): {why}")


def frozen_problems(binding: dict) -> list[str]:
    """The freeze check shared by launch_v6.py and m227_probe.py's own copy."""
    bad = []
    frozen = binding["frozen_paths"]
    st = _git("status", "--porcelain", "--ignored", "--untracked-files=all", "--", *frozen)
    if st.returncode != 0:
        return ["git status failed"]
    for line in st.stdout.decode("utf-8", "replace").splitlines():
        path = line[3:]
        if line.startswith("!! ") and "__pycache__" in Path(path).parts:
            continue
        bad.append(f"a frozen path is changed, untracked or ignored: {path}")
    anc = _git("merge-base", "--is-ancestor", binding["source_commit"], "HEAD").returncode
    if anc != 0:
        bad.append("HEAD does not descend from the bound source commit")
    diff = _git("diff", "--quiet", binding["source_commit"], "--", *frozen).returncode
    if diff != 0:
        bad.append("the frozen paths differ from the bound source commit (or git diff failed)")
    return bad


def precheck(spec_rel: str) -> dict | None:
    spec = json.loads((ROOT / spec_rel).read_text(encoding="utf-8"))
    if not spec.get("consume_approval"):
        return None
    rel = spec["order_proof"]
    data = (ROOT / rel).read_bytes()
    blob = _git("show", f"HEAD:{rel}")
    if blob.returncode != 0 or blob.stdout != data:
        _refuse(f"{rel} is not committed at HEAD with the bytes on disk")
    binding = json.loads(data)
    bad = frozen_problems(binding)
    if bad:
        _refuse("; ".join(bad))
    return {"binding": rel, "binding_sha256": hashlib.sha256(data).hexdigest(),
            "source_commit": binding["source_commit"]}  # fmt: skip


def main() -> int:
    spec_rel = next((x for x in sys.argv[1:] if not x.startswith("-")), None)
    if spec_rel is None:
        _refuse("no unit spec")
    pre = precheck(spec_rel)
    if pre is not None:
        prefix = ROOT / ".cache" / "v0513" / "pycache" / f"launch-{time.time_ns()}"
        prefix.mkdir(parents=True)
        sys.pycache_prefix = str(prefix)
    import importlib.util  # noqa: PLC0415 - after the freeze check, by design

    spec5 = importlib.util.spec_from_file_location("launch_v5", _HERE / "launch_v5.py")
    v5 = importlib.util.module_from_spec(spec5)
    sys.modules["launch_v5"] = v5
    spec5.loader.exec_module(v5)
    v1 = v5.v1
    me = Path(__file__).resolve().relative_to(v1.ROOT).as_posix()
    my_sha = v1.committed_sha256(me)
    inner_retry = v1.check_retry

    def check_retry(spec: dict, a, entries: list[dict], logical: str):
        if spec.get("consume_approval"):
            if not a.approval or not APPROVAL.match(a.approval) or list(a.extra) != [a.approval]:
                _refuse("--approval must be a #218 comment URL, and the unit's only argument")
            now = hashlib.sha256((ROOT / pre["binding"]).read_bytes()).hexdigest()
            if now != pre["binding_sha256"]:
                _refuse("the binding changed after the freeze check")
            for e in entries:
                c = e.get("consumption") if e.get("event") == "before" else None
                if c and c.get("binding_sha256") == pre["binding_sha256"]:
                    _refuse("this binding was consumed by an earlier launch")
                if c and c.get("approval") == a.approval:
                    _refuse("this approval was consumed by an earlier launch")
            pre["approval"] = a.approval
        return inner_retry(spec, a, entries, logical)

    v1.check_retry = check_retry
    inner_log = v1.append_log

    def tagged(entry: dict) -> None:
        if entry.get("event") == "before":
            entry = dict(entry)
            entry["launcher"] = "launch_v6.py"
            entry["identity_sha256"] = {me: my_sha, **entry.get("identity_sha256", {})}
            if pre is not None and "approval" in pre:
                entry["consumption"] = dict(pre)
        inner_log(entry)

    v1.append_log = tagged
    return v5.main()


if __name__ == "__main__":
    sys.exit(main())
