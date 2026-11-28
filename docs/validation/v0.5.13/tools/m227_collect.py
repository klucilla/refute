"""Step 2 (#227), unit ``m227-collect``: the collection that executes no case (the approved plan,
``step2/plan-proposed-r2.md``, section 3, unit 4).

    m227_collect.py

1. ``pytest --collect-only`` on the probe file alone: its test IDs must equal the manifest's
   frozen test IDs, each exactly once. Collection imports only the probe module, which reads the
   manifest and the recipes and runs no case.
2. ``pytest --collect-only`` with the project's default collection (``testpaths``, as CI collects
   it): no test ID of the probe may appear.

Both run with ``-p no:cacheprovider`` and ``--disable-socket`` from the project's configuration,
pinned by the launcher. Writes ``$REFUTE_RUN_OUT/collect.json`` (counts, booleans, the SHA-256 of
the sorted probe IDs and of the manifest) and the probe's ID list. Exit 3 on any mismatch.
Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import types
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
STEP2 = ROOT / "docs" / "validation" / "v0.5.13" / "step2"
PROBE = "docs/validation/v0.5.13/step2/probe_m227.py"


def collect(
    args: list[str], env: dict | None = None, log: Path | None = None
) -> tuple[int, list[str]]:
    # The project's addopts already carry one -q, which lists node IDs; a second -q would list
    # only counts per file.
    cmd = [sys.executable, "-m", "pytest", "--collect-only", "-p", "no:cacheprovider", *args]
    res = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False, env=env)  # noqa: S603
    if log is not None:  # collection output only: node IDs and errors, no case runs
        log.write_text(res.stdout[-20000:] + "\n--- stderr ---\n" + res.stderr[-20000:],
                       encoding="utf-8", newline="\n")  # fmt: skip
    ids = [ln.strip() for ln in res.stdout.splitlines() if "::" in ln]
    return res.returncode, ids


def probe_env_check(out: Path, frozen: list[str]) -> dict:
    """The probe's own pytest environment (``m227_launch_check.pytest_env``: no inherited PYTHON*
    or PYTEST* variable, no user site, safe path, no plugin autoload, only pytest_socket and
    pytest_timeout, ``-c`` on the bound pyproject.toml): the probe's collection under it must give
    the frozen IDs, and ``refute``, ``pytest_socket`` and ``pytest_timeout`` must be found
    (``importlib.util.find_spec``: located, not executed). No case runs."""
    path = ROOT / "docs" / "validation" / "v0.5.13" / "tools" / "m227_launch_check.py"
    chk = types.ModuleType("m227_launch_check")
    chk.__file__ = str(path)
    exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), chk.__dict__)  # noqa: S102
    env = chk.pytest_env(dict(os.environ), out, {"manifest": "-", "recipes": "-", "binding": "-"})
    rc, ids = collect([PROBE], env, out / "probe-env-collect.txt")
    code = ("import importlib.util as u, sys; sys.exit(0 if all(u.find_spec(m) for m in "
            "('refute', 'pytest_socket', 'pytest_timeout')) else 1)")  # fmt: skip
    found = subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=env, check=False)  # noqa: S603
    # The effective environment against the checkout and uv.lock, in pytest's own interpreter
    # and environment (m227_launch_check.env_problems; AH3 review, round 2, finding 1).
    ecode = (
        "import json, sys, types; p = sys.argv[1]; m = types.ModuleType('c'); "
        "m.__file__ = p; exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), "
        "m.__dict__); b, i = m.env_problems(); print(json.dumps({'bad': b, 'info': i}))"
    )
    er = subprocess.run(  # noqa: S603
        [sys.executable, "-c", ecode, str(path)], cwd=ROOT, env=env, capture_output=True,
        text=True, check=False,
    )  # fmt: skip
    try:
        envchk = json.loads(er.stdout.strip().splitlines()[-1])
    except (IndexError, ValueError):
        envchk = {"bad": ["the environment check did not run"], "info": {}}
    return {
        "collection_exit": rc,
        "collected": len(ids),
        "ids_equal_frozen": set(ids) == set(frozen) and len(ids) == len(frozen),
        "modules_found": found.returncode == 0,
        "environment_problems": envchk["bad"],
        "environment": envchk["info"],
    }


def main() -> int:
    out = Path(os.environ["REFUTE_RUN_OUT"])
    manifest_bytes = (STEP2.parent / "manifests" / "m227-manifest.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    frozen = [a["test_id"] for c in manifest["cases"] for f in c.get("fields", {}).values()
              for a in f.values() if a.get("assert")]  # fmt: skip
    rc1, probe_ids = collect([PROBE])
    counts = Counter(probe_ids)
    rc2, default_ids = collect([])
    leaked = [i for i in default_ids if "probe_m227" in i or "test_m227[" in i]
    bad = []
    if rc1 != 0:
        bad.append(f"the probe's collection exited {rc1}")
    if rc2 != 0:
        bad.append(f"the default collection exited {rc2}")
    if any(n != 1 for n in counts.values()):
        bad.append("a probe test ID is collected more than once")
    if set(probe_ids) != set(frozen) or len(frozen) != len(set(frozen)):
        bad.append("the probe's test IDs differ from the manifest's frozen test IDs")
    if not default_ids:
        bad.append("the default collection listed no test ID: the leak check examined nothing")
    if leaked:
        bad.append(f"the default collection collects {len(leaked)} probe test IDs")
    penv = probe_env_check(out, frozen)
    if (
        penv["collection_exit"] != 0
        or not penv["ids_equal_frozen"]
        or not penv["modules_found"]
        or penv["environment_problems"]
    ):
        bad.append("the probe's own pytest environment does not collect or locate as bound")
    ids_text = "".join(f"{i}\n" for i in sorted(probe_ids))
    (out / "probe-ids.txt").write_text(ids_text, encoding="utf-8", newline="\n")
    doc = {
        "labels": ["exploratory", "method_status: not_validated"],
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "frozen_test_ids": len(frozen),
        "probe_collected": len(probe_ids),
        "probe_ids_equal_frozen": set(probe_ids) == set(frozen),
        "probe_ids_sha256": hashlib.sha256(ids_text.encode("utf-8")).hexdigest(),
        "default_collection_total": len(default_ids),
        "default_collection_probe_ids": len(leaked),
        "probe_environment": penv,
        "failures": bad,
        "ok": not bad,
    }
    text = json.dumps(doc, indent=1) + "\n"
    (out / "collect.json").write_text(text, encoding="utf-8", newline="\n")
    sys.stdout.write(text)
    return 0 if not bad else 3


if __name__ == "__main__":
    raise SystemExit(main())
