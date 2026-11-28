"""Step 2 (#227): the launch check of the probe, shared by ``launch_v6.py`` (before the launcher
loads) and ``m227_probe.py`` (before pytest starts). Standard library only.

The maintainer's decision AH (#218, block AH, 2026-11-28) set its threat model (AH1, recorded in
``docs/validation/v0.5.13/manifests/m227-launch-threat-model.md``) and its rule, the simplest
form (AH2):

1. **The whole working tree, clean and equal to the bound commit.**
   - ``HEAD`` must be the order-proof receipt's evidence commit, whose only parent is the
     binding's source commit and whose only changes are the three files of the evidence
     (``manifests/m227-manifest.json``, ``m227-manifest-README.md``, ``m227-binding.json``).
   - ``git status --porcelain --untracked-files=all`` (ignored paths, such as ``.cache/``, are not
     listed) may show only what the meter itself writes in the meantime: the journal
     ``docs/validation/v0.5.13/log.jsonl`` and ``caps-ledger.json`` modified, and the receipt
     ``docs/validation/v0.5.13/order-proofs/<binding blob SHA-256>.v2.json`` untracked. Anything
     else refuses.
   - No index entry may carry an ``assume-unchanged`` or ``skip-worktree`` flag
     (``git ls-files -v``, whole repository). Any ``git`` failure refuses.
2. **The approval** is compared by exact equality: it must be exactly
   ``https://github.com/klucilla/refute/issues/218#issuecomment-<ASCII digits>``, with nothing
   before or after (no space, no line break).
3. **The receipt** is read once: its SHA-256, its schema (``refute-v0513-order-proof-2``), its
   ``passed``, its ``manifest_sha256`` (the binding's committed blob) and its evidence commit all
   come from those same bytes.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
V = "docs/validation/v0.5.13"
BINDING = f"{V}/manifests/m227-binding.json"
EVIDENCE = {
    f"{V}/manifests/m227-manifest.json",
    f"{V}/manifests/m227-manifest-README.md",
    BINDING,
}
METER = {f"{V}/log.jsonl", f"{V}/caps-ledger.json"}
SCHEMA = "refute-v0513-order-proof-2"
_APPROVAL = re.compile(r"https://github\.com/klucilla/refute/issues/218#issuecomment-[0-9]+")


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=False)  # noqa: S603, S607


def approval_ok(url: object) -> bool:
    return isinstance(url, str) and _APPROVAL.fullmatch(url) is not None


APPROVALS = ROOT / ".cache" / "v0513" / "approvals"
MAINTAINER = "klucilla"


def approval_line(binding_sha: str) -> str:
    """The line the maintainer's approval comment must hold, alone on a line."""
    return f"APPROVE-PROBE m227 {binding_sha}"


APPROVAL_MAX_AGE_S = 900


def _read_comment(cid: str) -> tuple[int, dict]:
    res = subprocess.run(  # noqa: S603
        ["gh", "api", f"repos/klucilla/refute/issues/comments/{cid}"],  # noqa: S607
        cwd=ROOT, capture_output=True, check=False,
    )  # fmt: skip
    try:
        return res.returncode, (json.loads(res.stdout) if res.returncode == 0 else {})
    except ValueError:
        return res.returncode or 1, {}


def approval_query(url: str, binding_sha: str, receipt: dict) -> dict:
    """The approval, read ONCE at its source through the GitHub API (AI1, item 2: the final
    query is made by ``launch_v6.py`` under the launcher's lock, just before the consumption
    is written; the AH3 review's round 3, finding 2). It passes only if:
    - the URL is exactly a #218 comment URL, and the API's ``html_url`` is that URL, on #218;
    - the author is the maintainer's account;
    - the body holds, alone on a line, ``APPROVE-PROBE m227 <binding SHA-256>`` for THIS
      binding;
    - the comment was created after the order proof's CI run;
    - it was never edited (``updated_at`` equal to ``created_at``).
    Returns the snapshot (no body text: its SHA-256), recorded in the consumption."""
    import datetime as dt  # noqa: PLC0415

    if not approval_ok(url):
        raise ValueError("the approval is not exactly a #218 comment URL")
    cid = url.rsplit("-", 1)[1]
    rc, c = _read_comment(cid)
    body = c.get("body") or ""
    lines = [ln.strip() for ln in body.replace("\r\n", "\n").split("\n")]
    checks = {
        "api_read": rc == 0,
        "html_url": c.get("html_url") == url,
        "issue_218": str(c.get("issue_url", "")).endswith("/repos/klucilla/refute/issues/218"),
        "author": (c.get("user") or {}).get("login") == MAINTAINER,
        "approval_line": approval_line(binding_sha) in lines,
        "after_order_proof": str(c.get("created_at", "")) > str(receipt["ci_run_created_at"]),
        "not_edited": bool(c.get("created_at")) and c.get("updated_at") == c.get("created_at"),
    }
    return {
        "checked_at": dt.datetime.now(dt.UTC).isoformat(),
        "url": url,
        "comment_id": cid,
        "author": (c.get("user") or {}).get("login"),
        "created_at": c.get("created_at"),
        "updated_at": c.get("updated_at"),
        "body_sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
        "binding_sha256": binding_sha,
        "order_proof_ci_run_created_at": receipt["ci_run_created_at"],
        "checks": checks,
        "passed": all(checks.values()),
    }


def approval_snapshot_ok(snap: dict, url: str, binding_sha: str, receipt: dict) -> list[str]:
    """The wrapper's check of the snapshot the launcher recorded in the consumption: it passed,
    for this URL, binding and order proof, and was taken at most 15 minutes ago."""
    import datetime as dt  # noqa: PLC0415

    bad = []
    if not (
        snap.get("passed") is True
        and snap.get("url") == url
        and snap.get("binding_sha256") == binding_sha
        and snap.get("order_proof_ci_run_created_at") == receipt.get("ci_run_created_at")
    ):
        bad.append("the launcher's approval snapshot does not pass for this URL and binding")
    try:
        age = dt.datetime.now(dt.UTC) - dt.datetime.fromisoformat(snap["checked_at"])
        if not 0 <= age.total_seconds() <= APPROVAL_MAX_AGE_S:
            bad.append("the launcher's approval snapshot is older than 15 minutes")
    except (KeyError, TypeError, ValueError):
        bad.append("the launcher's approval snapshot has no valid time")
    return bad


def approval_after_run(snap: dict) -> dict:
    """AI2: after the run, the comment is read again; it must still exist, never edited
    (``updated_at`` equal to ``created_at``), with the body's SHA-256 read at the launch."""
    import datetime as dt  # noqa: PLC0415

    rc, c = _read_comment(snap["comment_id"])
    body = c.get("body") or ""
    checks = {
        "exists": rc == 0 and c.get("html_url") == snap["url"],
        "not_edited": bool(c.get("created_at")) and c.get("updated_at") == c.get("created_at"),
        "same_created_at": c.get("created_at") == snap.get("created_at"),
        "same_body": hashlib.sha256(body.encode("utf-8")).hexdigest() == snap["body_sha256"],
    }
    return {"checked_at": dt.datetime.now(dt.UTC).isoformat(), "checks": checks,
            "unchanged": all(checks.values()), "updated_at": c.get("updated_at")}  # fmt: skip


def _canon(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def env_problems() -> tuple[list[str], dict]:
    """The effective Python environment against the checkout and ``uv.lock`` (AH3 review,
    round 2, finding 1), without importing the project:
    - ``refute`` must resolve (``find_spec``, not executed) to the checkout's
      ``src/refute/__init__.py``; its code is the checkout's, whatever its installed metadata
      says (the editable install's ``dist-info`` version is metadata, reported, not used);
    - ``pytest``, ``pytest_socket`` and ``pytest_timeout`` must resolve inside the project's
      virtual environment, each to a file of its single distribution, at the pinned version;
    - no distribution may have two metadata entries under one normalized name;
    - every installed distribution other than ``refute`` must be pinned in ``uv.lock`` at its
      installed version. Run it in the interpreter whose environment is being checked."""
    import importlib.metadata as md  # noqa: PLC0415
    import importlib.util as iu  # noqa: PLC0415
    import tomllib  # noqa: PLC0415

    bad: list[str] = []
    lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
    pins = {_canon(p["name"]): p.get("version") for p in lock.get("package", [])}
    spec = iu.find_spec("refute")
    origin = Path(spec.origin).resolve() if spec and spec.origin else None
    if origin != (ROOT / "src" / "refute" / "__init__.py").resolve():
        bad.append("refute does not resolve to the checkout's src/refute")
    venv = (ROOT / ".venv").resolve()
    # AI1, item 1 (the AH3 review's round 3, finding 1): no distribution may have two metadata
    # entries under one normalized name, and each module pytest needs must belong to its single
    # distribution, at the pinned version.
    seen: dict[str, list] = {}
    for d in md.distributions():
        seen.setdefault(_canon(d.metadata["Name"] or ""), []).append(d)
    for name, ds in sorted(seen.items()):
        if len(ds) > 1:
            bad.append(f"{len(ds)} metadata entries for one distribution: {name}")
    providers = md.packages_distributions()
    for m in ("pytest", "pytest_socket", "pytest_timeout"):
        s = iu.find_spec(m)
        origin_m = Path(s.origin).resolve() if s and s.origin else None
        if not (origin_m and origin_m.is_relative_to(venv)):
            bad.append(f"{m} does not resolve inside the project's virtual environment")
            continue
        names = {_canon(n) for n in providers.get(m, [])}
        ds = seen.get(next(iter(names)), []) if len(names) == 1 else []
        if len(ds) != 1:
            bad.append(f"{m} does not belong to a single distribution")
            continue
        d = ds[0]
        if pins.get(_canon(d.metadata["Name"])) != d.version:
            bad.append(f"{m}'s distribution is not at the version pinned in uv.lock")
        files = {(Path(d.locate_file(f))).resolve() for f in (d.files or [])}
        if origin_m not in files:
            bad.append(f"{m}'s module file is not one of its distribution's files")
    installed, own = {}, None
    for name, ds in seen.items():
        if name == "refute":
            own = ds[0].version
            continue
        installed[name] = ds[0].version
    for name, ver in sorted(installed.items()):
        if name not in pins:
            bad.append(f"installed but not in uv.lock: {name} {ver}")
        elif pins[name] != ver:
            bad.append(f"{name} {ver} installed, {pins[name]} in uv.lock")
    info = {"distributions_checked": len(installed), "refute_origin_is_checkout": not bad
            or "refute does not resolve to the checkout's src/refute" not in bad,
            "refute_metadata_version": own, "refute_lock_version": pins.get("refute")}  # fmt: skip
    return bad, info


def load_source(name: str, path: Path):
    """A module executed from its source text: no bytecode cache is read (finding 6)."""
    import types  # noqa: PLC0415

    mod = types.ModuleType(name)
    mod.__file__ = str(path)
    exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), mod.__dict__)  # noqa: S102
    return mod


def pytest_env(base: dict, out: Path, sums: dict) -> dict:
    """pytest's environment for the probe (finding 1): no inherited PYTHON* or PYTEST* variable;
    no user site; the current folder not on the path; plugins not autoloaded, only the two the
    bound configuration needs; the bound ``pyproject.toml`` named with ``-c`` and the root fixed;
    strict xfail; bytecode only in this run's own folder; and the bound hashes the tests check."""
    env = {k: v for k, v in base.items()
           if not k.upper().startswith(("PYTHON", "PYTEST"))}  # fmt: skip
    env.update({
        "PYTHONNOUSERSITE": "1",
        "PYTHONSAFEPATH": "1",
        "PYTHONPYCACHEPREFIX": str(out / "pycache"),
        "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
        # PYTEST_ADDOPTS is split POSIX-style: the paths use forward slashes.
        "PYTEST_ADDOPTS": (f"-c {(ROOT / 'pyproject.toml').as_posix()} --rootdir={ROOT.as_posix()} "
                           "--noconftest -p pytest_socket -p pytest_timeout "
                           "-o xfail_strict=true"),
        "REFUTE_M227_MANIFEST_SHA256": sums["manifest"],
        "REFUTE_M227_RECIPES_SHA256": sums["recipes"],
        "REFUTE_M227_BINDING_SHA256": sums["binding"],
    })  # fmt: skip
    return env


def binding_snapshot() -> tuple[bytes, str]:
    """The binding's bytes, read once, which must be its committed blob at HEAD."""
    data = (ROOT / BINDING).read_bytes()
    blob = git("show", f"HEAD:{BINDING}")
    if blob.returncode != 0 or blob.stdout != data:
        raise ValueError("the binding is not committed at HEAD with the bytes on disk")
    return data, hashlib.sha256(data).hexdigest()


def receipt_snapshot(binding_sha: str) -> tuple[str, str, dict]:
    """(name, SHA-256, parsed) of the receipt, from ONE read, validated on those bytes."""
    name = f"{binding_sha}.v2.json"
    data = (ROOT / V / "order-proofs" / name).read_bytes()
    r = json.loads(data)
    if r.get("schema") != SCHEMA or r.get("passed") is not True:
        raise ValueError("the order-proof receipt is not a passing version-2 receipt")
    if r.get("manifest") != BINDING or r.get("manifest_sha256") != binding_sha:
        raise ValueError("the order-proof receipt is not this binding's")
    return name, hashlib.sha256(data).hexdigest(), r


def tree_problems(binding: dict, receipt_name: str, receipt: dict) -> list[str]:
    bad = []
    head = git("rev-parse", "HEAD")
    head = head.stdout.decode().strip() if head.returncode == 0 else ""
    evidence = receipt.get("evidence_commit")
    if not head or head != evidence:
        bad.append("HEAD is not the receipt's evidence commit")
    parents = git("rev-list", "--parents", "-n", "1", "HEAD")
    if parents.returncode != 0 or parents.stdout.decode().split()[1:] != [binding["source_commit"]]:
        bad.append("the evidence commit's only parent is not the bound source commit")
    names = git("diff", "--name-only", binding["source_commit"], "HEAD")
    if names.returncode != 0 or set(names.stdout.decode().split()) != EVIDENCE:
        bad.append("the evidence commit changes more, or other, than the three evidence files")
    flags = git("ls-files", "-v")
    if flags.returncode != 0:
        bad.append("git ls-files failed")
    else:
        for line in flags.stdout.decode("utf-8", "replace").splitlines():
            if line and (line[0].islower() or line[0] in "Ss"):
                bad.append(f"an assume-unchanged or skip-worktree flag: {line[2:]}")
    st = git("status", "--porcelain", "--untracked-files=all")
    if st.returncode != 0:
        bad.append("git status failed")
    else:
        allowed = {f" M {p}" for p in METER} | {f"?? {V}/order-proofs/{receipt_name}"}
        for line in st.stdout.decode("utf-8", "replace").splitlines():
            if line not in allowed:
                bad.append(f"the working tree is not clean: {line}")
    return bad
