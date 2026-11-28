"""The metered launcher of v0.5.13, version 6: launch_v5.py, unchanged, with a consumable approval
and a pre-load launch check for the units that declare ``"consume_approval": true`` (only
``m227-probe``). Every other unit runs exactly as under ``launch_v5.py``.

    .venv/Scripts/python.exe -I -B docs/validation/v0.5.13/tools/launch_v6.py <unit spec> [...]

**The threat model** is the maintainer's (AH1, #218, block AH; recorded in
``docs/validation/v0.5.13/manifests/m227-launch-threat-model.md``). This lock is a defence
against accidental errors, not against deliberate tampering by the machine's operator.

**The rule** (AH2) is ``tools/m227_launch_check.py``'s, shared with ``m227_probe.py``. For such a
unit:

**Before anything of the launcher is loaded** (``launch_v5.py`` to ``launch_v1.py`` and
``docs/validation/v0.5.12/tools/jobrun.py``):
- the unit spec is located with ``launch_v1.py``'s own argument grammar;
- the bytecode cache is redirected to a new, empty folder (``sys.pycache_prefix``), so no
  ``.pyc`` of the tree is read;
- the binding (named in ``order_proof``) is read once and must be committed at ``HEAD`` with
  those bytes;
- the order-proof receipt is read once; its validation and its SHA-256 use those bytes;
- the whole working tree must be clean and ``HEAD`` must be the receipt's evidence commit
  (``m227_launch_check.tree_problems``).

**Under the launcher's lock** (in ``check_retry``, which reads the journal under the lock):
- ``--approval`` must be exactly a #218 comment URL (``fullmatch``, ASCII digits, nothing before
  or after), and the unit's only argument must be equal to it;
- no earlier ``before`` entry may carry a consumption with the same binding SHA-256 or the same
  approval, whatever that attempt's outcome;
- a single-use credential is created for the attempt and given to the unit's process only,
  through its environment (``REFUTE_M227_TOKEN``);
- the ``before`` entry records the consumption: the binding and its SHA-256, the source and
  evidence commits, the approval, the attempt id, the receipt's name and the SHA-256 of the bytes
  that were validated, and the credential's SHA-256 (never the credential). The receipt that the
  version-2 order-proof check names must be that same file. Failed and abandoned attempts keep
  their records.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import secrets
import sys
import time
from pathlib import Path

_HERE = Path(__file__).resolve().parent
ROOT = _HERE.parents[3]

chk = None  # tools/m227_launch_check.py, loaded after the bytecode cache is redirected


def _refuse(why: str) -> None:
    raise SystemExit(f"refused (launch_v6): {why}")


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, _HERE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def precheck(spec: dict) -> dict | None:
    if spec.get("order_proof") != chk.BINDING:
        _refuse("the unit's order_proof is not the m227 binding")
    try:
        bdata, bsha = chk.binding_snapshot()
        name, rsha, receipt = chk.receipt_snapshot(bsha)
    except (OSError, ValueError) as exc:
        _refuse(str(exc))
    binding = json.loads(bdata)
    bad = chk.tree_problems(binding, name, receipt)
    if bad:
        _refuse("; ".join(bad))
    return {"binding": chk.BINDING, "binding_sha256": bsha,
            "source_commit": binding["source_commit"],
            "evidence_commit": receipt["evidence_commit"],
            "receipt": name, "receipt_sha256": rsha}  # fmt: skip


def _spec_from_argv() -> str:
    """The unit spec, located with launch_v1.py's own grammar."""
    import argparse  # noqa: PLC0415 - the standard library only, before the launcher loads

    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--label", default=None)
    ap.add_argument("--approval", default=None)
    ap.add_argument("--retry-of", default=None)
    ap.add_argument("--retry-reason", default=None)
    ap.add_argument("--bootstrap", action="store_true")
    ap.add_argument("extra", nargs="*")
    return ap.parse_args(sys.argv[1:]).spec


def main() -> int:
    global chk
    spec = json.loads((ROOT / _spec_from_argv()).read_text(encoding="utf-8"))
    pre = None
    if spec.get("consume_approval"):
        prefix = ROOT / ".cache" / "v0513" / "pycache" / f"launch-{time.time_ns()}"
        prefix.mkdir(parents=True)
        sys.pycache_prefix = str(prefix)
        chk = _load("m227_launch_check")
        pre = precheck(spec)
    v5 = _load("launch_v5")
    v1 = v5.v1
    me = Path(__file__).resolve().relative_to(v1.ROOT).as_posix()
    my_sha = v1.committed_sha256(me)
    inner_retry = v1.check_retry

    def check_retry(spec: dict, a, entries: list[dict], logical: str):
        if spec.get("consume_approval"):
            if not chk.approval_ok(a.approval) or list(a.extra) != [a.approval]:
                _refuse("--approval must be exactly a #218 comment URL, and the only argument")
            if (
                hashlib.sha256((ROOT / chk.BINDING).read_bytes()).hexdigest()
                != pre["binding_sha256"]
            ):
                _refuse("the binding changed after the launch check")
            for e in entries:
                c = e.get("consumption") if e.get("event") == "before" else None
                if c and c.get("binding_sha256") == pre["binding_sha256"]:
                    _refuse("this binding was consumed by an earlier launch")
                if c and c.get("approval") == a.approval:
                    _refuse("this approval was consumed by an earlier launch")
            pre["approval"] = a.approval
            token = secrets.token_hex(32)
            pre["token_sha256"] = hashlib.sha256(token.encode()).hexdigest()
            os.environ["REFUTE_M227_TOKEN"] = token
        return inner_retry(spec, a, entries, logical)

    v1.check_retry = check_retry
    inner_log = v1.append_log

    def tagged(entry: dict) -> None:
        if entry.get("event") == "before":
            entry = dict(entry)
            entry["launcher"] = "launch_v6.py"
            entry["identity_sha256"] = {me: my_sha, **entry.get("identity_sha256", {})}
            if pre is not None and "approval" in pre:
                proof = entry.get("order_proof") or {}
                if proof.get("receipt") != pre["receipt"]:
                    _refuse("the order-proof check named another receipt")
                entry["consumption"] = {**pre, "attempt_id": entry["attempt_id"]}
        inner_log(entry)

    v1.append_log = tagged
    return v5.main()


if __name__ == "__main__":
    sys.exit(main())
