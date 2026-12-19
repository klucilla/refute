"""The checks before the freeze, before the lock and before E4 (charter, sections 4, 5.7 and 6).

    python -I -B check_bundle.py evidence --out FILE
    python -I -B check_bundle.py lock --commit K --frozen V --out FILE

It needs the project's environment. It opens no input of C1, evaluates nothing and reads no run
log of this phase, so it is verification and may be repeated. It admits no execution: that is the
operator's, by the approvals and the log (section 5.2).

**evidence**, from the working checkout or from a clone: the records that this phase reuses.

- each file of ``evidence.json`` has its SHA-256 at its source commit, and each record in the
  checkout too; the private transcription is checked in its place;
- the list is whole, in both directions: the records of v0.5.25's own list, that list, its run log
  and RERUN-V0525, and as tools every file that the before-entries of E1b, E2b and E3b name;
- the five carried files are byte for byte those of v0.5.25; ``expected_inputs.json`` is E2b's
  output and the before-entries name the other four.

**lock**, from the clean clone of ``K`` made for E4 (``bundle.main_of``), adds to it:

- ``K`` is on ``origin/main`` of the working checkout, has the one parent ``V``, the frozen commit
  that the freeze review verified, and adds only ``claim.lock.json`` and ``LOCK_HISTORY.md``;
- every file of the bundle has, by its raw bytes, the SHA-256 in the lock. The receipt names each
  one that has not, as ``TAMPERED`` or ``UNREADABLE`` (``raw_bundle``), beside what ``refute
  verify`` says, which does not see a change of line ends. The folder is listed without following
  anything, and a link or a name the lock does not know is ``TAMPERED`` by its presence alone,
  never opened (D1). This comes first: the lock that the code is checked against is the one of
  ``K``'s objects, and if the folder on disk is not the locked one, nothing else reads it;
- ``claim.yaml`` is the generated one, in plain YAML (R11; ``gen_claim.claim_problems``);
- ``pyproject.toml`` and ``uv.lock`` are those of ``V``, by raw bytes, in the clone and beside the
  ``refute`` that runs this check, before any ``src/`` is looked at (R12). Those of the clone come
  before ``refute`` is even imported, so they are on record when it cannot be. Then the code of both
  is the one in the lock, file by file, and ``refute verify`` gives PASS.

The receipt gives the SHA-256 of the lock: the ``D`` that E4, C1 and V1 need.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for _folder in (HERE / "compare", HERE):
    if str(_folder) not in sys.path:
        sys.path.insert(0, str(_folder))

import bundle  # noqa: E402
import inputs  # noqa: E402

CARRIED = ("c1_manifest.csv", "compare/c1.py", "expected_inputs.json", "inputs.py", "pins.json")
REUSED = ("E1b", "E2b", "E3b")
FAILURES = (
    bundle.BundleError,
    inputs.InputError,
    subprocess.CalledProcessError,
    OSError,
    ValueError,
    KeyError,
    TypeError,
    AttributeError,
)


def blob(top: Path, commit: str, name: str) -> bytes:
    return bundle.git(top, "cat-file", "blob", f"{commit}:{name}")


def bytes_of(path: Path) -> bytes | None:
    """The raw bytes at ``path``, never through a link (D1); ``None`` if it cannot be read so."""
    try:
        bundle.plain(path)
        return path.read_bytes()
    except (inputs.InputError, OSError):
        return None


def entries_of(data: bytes) -> list[dict]:
    """The entries of v0.5.25's closed run log, strictly: a torn or malformed line is an error."""
    if not data.endswith(b"\n"):
        raise ValueError("torn")
    entries = [bundle.strict_json(line) for line in data.split(b"\n")[:-1]]
    if not all(isinstance(e, dict) and isinstance(e.get("id"), str) for e in entries):
        raise ValueError("entry")
    return entries


def evidence_problems(files: dict[str, bytes], top: Path, main: Path) -> list[str]:
    """``files``: the bundle's, as read once. ``top``: the checkout that is checked."""
    try:
        return _evidence_problems(files, top, main)
    except FAILURES as exc:
        return [f"the evidence cannot be read ({type(exc).__name__})"]


def _evidence_problems(files, top, main) -> list[str]:
    listed = bundle.strict_json(files["evidence.json"])
    base, records, tools = listed["baseline"], listed["records"], listed["tools"]
    commit, folder = base["commit"], base["bundle"]
    out = []

    def same(what: str, data: bytes | None, digest) -> None:
        if data is None or bundle.sha256(data) != digest:
            out.append(f"not the one of the evidence list: {what}")

    def at(source: str, name: str) -> bytes | None:
        try:
            return blob(top, source, name)
        except subprocess.CalledProcessError:
            return None

    for name, entry in (records | tools).items():
        same(f"{name} at its commit", at(entry["commit"], name), entry["sha256"])
    for name, entry in records.items():
        same(name, bytes_of(top / name), entry["sha256"])
    for name, digest in listed["private"].items():
        same(name, bytes_of(main / name), digest)
    old = bundle.strict_json(blob(top, commit, base["evidence"]))
    entries = entries_of(blob(top, commit, base["run_log"]))
    ran = {e["id"]: e for e in entries if e.get("kind") == "before" and e["id"] in REUSED}
    used = {
        (e["commit"], f"{folder}/{name}", x)
        for e in ran.values()
        for name, x in e["bundle_sha256"].items()
    }
    added = {base[k] for k in ("evidence", "run_log", "approval")}
    given = {name: entry["sha256"] for name, entry in records.items()}
    for what, got, want in (
        ("records", set(records), set(old["records"]) | added),
        ("old records", {n: x for n, x in given.items() if n not in added}, old["records"]),
        ("private", listed["private"], old["private"]),
        ("outputs_schema", listed["outputs_schema"], old["outputs_schema"]),
        ("executions", set(ran), set(REUSED)),
        ("tools", {(e["commit"], name, e["sha256"]) for name, e in tools.items()}, used),
    ):
        if got != want:
            out.append(f"the evidence list is not the whole one: {what}")
    for name in CARRIED:
        if at(commit, f"{folder}/{name}") != files[name]:
            out.append(f"not the file of v0.5.25: {name}")
    if files["expected_inputs.json"] != at(commit, base["e2b_output"]):
        out.append("expected_inputs.json is not E2b's output")
    for name in sorted(set(CARRIED) - {"expected_inputs.json"}):
        if any(e["bundle_sha256"].get(name) != bundle.sha256(files[name]) for e in ran.values()):
            out.append(f"not the file that E1b, E2b and E3b used: {name}")
    return out


def order_problems(top: Path, commit: str, frozen: str) -> list[str]:
    parents = bundle.git(top, "rev-list", "--parents", "-n", "1", commit).decode().split()[1:]
    if parents != [frozen]:
        return ["K does not have V as its one parent"]
    diff = bundle.git(top, "diff-tree", "-r", "-z", "--no-renames", "--name-status", frozen, commit)
    fields = [x for x in diff.decode().split("\0") if x]
    changed = sorted(zip(fields[::2], fields[1::2], strict=True))
    if changed != [("A", f"{bundle.FOLDER}/{name}") for name in sorted(bundle.LOCK_FILES)]:
        return ["K changes something else than adding the lock's two files"]
    try:
        bundle.git(bundle.main_of(top), "merge-base", "--is-ancestor", commit, "origin/main")
    except subprocess.CalledProcessError:
        return ["K is not on origin/main"]
    return []


def compared(place: Path, want: str | None) -> dict:
    """The file at ``place`` by its raw bytes. An absent one is a change; so is one that should not
    be there (``want`` is ``None``)."""
    data = bytes_of(place)
    found = None if data is None else bundle.sha256(data)
    unknown = data is None and os.path.lexists(place)
    result = "UNREADABLE" if unknown else "SAME" if found == want else "TAMPERED"
    return {"frozen_sha256": want, "found_sha256": found, "result": result}


def raw_bundle(top: Path, files: dict[str, bytes]) -> dict:
    """The bundle of ``K`` (``files``) and the one on disk against the lock's attachments (C-11).
    ``refute verify`` turns CRLF into LF first; nothing does here. The folder is listed first,
    without following anything; only a plain file with a name the lock knows is then opened (D1).
    What cannot be read hides no change of another file."""
    folder, results = top / bundle.FOLDER, {}
    want = bundle.attachments(bundle.strict_json(files[bundle.LOCK]))
    have = {name: bundle.sha256(data) for name, data in files.items()}
    want |= {name: have[name] for name in bundle.LOCK_FILES if name in have}
    try:
        bundle.local_path(folder)  # no folder above it, nor the folder, stands for another place
        found = bundle.listing(folder)
    except (inputs.InputError, OSError):
        found = {".": "unreadable"}
    for name in sorted(set(want) | set(have) | set(found)):
        if "." in found:  # the folder itself is a stand-in, or cannot be listed: nothing is opened
            results[name] = "UNREADABLE" if found["."] == "unreadable" else "TAMPERED"
        elif found.get(name) != "file" or name not in want or have.get(name) != want[name]:
            results[name] = "TAMPERED"  # a link, a missing or an unknown name, by presence alone
        else:
            results[name] = compared(folder / name, want[name])["result"]
    wrong = {name: result for name, result in results.items() if result != "SAME"}
    worst = [x for x in ("TAMPERED", "UNREADABLE") if x in wrong.values()] or ["SAME"]
    return {"result": worst[0], "files": wrong}


def code_check(top: Path, frozen: str, receipt: dict, lock_bytes: bytes | None) -> list[str]:
    """The problems of the code against ``lock_bytes``, the lock of ``K``'s objects. ``receipt``
    gets the root files first, whatever happens to ``src/`` or to the ``refute`` that runs here."""
    out: list[str] = []

    def root_files(where: str, root: Path) -> None:
        receipt[where] = {
            name: compared(root / name, bundle.sha256(blob(top, frozen, name)))
            for name in bundle.ROOT_FILES
        }
        for name, entry in receipt[where].items():
            if entry["result"] != "SAME":
                out.append(f"{name} of {where}: {entry['result']}")

    root_files("the clone", top)
    root = Path(sys.prefix).parent  # the checkout whose ``.venv`` runs this check
    try:
        from refute.core import codehash  # the project's environment

        root = Path(codehash.__file__).resolve().parents[3]
        root = codehash.project_root()
    except Exception as exc:  # whatever a damaged installation raises
        root_files("the running refute", root)
        return [*out, f"the running refute cannot be used ({type(exc).__name__})"]
    root_files("the running refute", root)
    roots, lock = {"the clone": top, "the running refute": root}, None
    try:
        lock = bundle.strict_json(lock_bytes)["code"]
    except FAILURES:
        out.append("the lock does not say what its code is")
    for where, root in roots.items():
        try:
            same = codehash.compute_code_hash(root).to_dict() == lock
        except (codehash.CodeHashError, OSError) as exc:
            out.append(f"the code of {where} cannot be read ({type(exc).__name__})")
            continue
        if not same:
            out.append(f"the code of {where} is not the one in the lock")
    return out


def check_lock(top: Path, commit: str, frozen: str) -> dict:
    problems: list[str] = []
    receipt: dict = {"lock_commit": commit, "frozen_commit": frozen, "root_files": {}}

    def tried(what: str, how):
        try:
            return how()
        except Exception as exc:  # whatever fails, there is a receipt of the rest
            problems.append(f"{what} cannot be checked ({type(exc).__name__}: {exc.args[:1]})")
            return None

    def whole(step) -> None:
        problems.extend(tried(step[0], step[1]) or [])

    def claimed() -> list[str]:
        import gen_claim  # it needs PyYAML

        return gen_claim.claim_problems(snapshot.files)

    def verify() -> str:
        from refute.core.lock import verify_claim  # the project's environment

        return verify_claim(top / bundle.FOLDER / "claim.yaml", code_root=top).status.value

    files = (tried("the bundle", lambda: bundle.committed(top, commit)) or [{}])[0]
    raw = tried("the raw bytes of the bundle", lambda: raw_bundle(top, files))
    receipt["raw_bundle"] = raw or {"result": "UNREADABLE", "files": {}}
    problems += [f"{name} of the bundle: {x}" for name, x in receipt["raw_bundle"]["files"].items()]
    lock_bytes = files.get(bundle.LOCK)
    whole(("the code", lambda: code_check(top, frozen, receipt["root_files"], lock_bytes)))
    whole(("the order", lambda: order_problems(top, commit, frozen)))
    digest = bundle.sha256(lock_bytes) if lock_bytes is not None else None
    same = receipt["raw_bundle"]["result"] == "SAME"  # D1: if not, nothing more of it is read
    snapshot = tried("the bundle", lambda: bundle.load(top, commit, digest)) if same else None
    if snapshot:
        whole(("the claim", claimed))
        whole(("the evidence", lambda: evidence_problems(snapshot.files, top, bundle.main_of(top))))
    status = tried("the claim", verify) if same else None
    if status != "PASS":
        problems.append(f"refute verify: {status}")
    return receipt | {
        "lock_sha256": digest,
        "files_equal_to_the_lock": len(snapshot.digests()) if snapshot else 0,
        "refute_verify": status,
        "problems": problems,
        "pass": not problems,
    }


def check_evidence(top: Path) -> dict:
    """Section 4 alone. The private record is in the working checkout: ``top``, or the one whose
    clone ``top`` is."""
    try:
        main = bundle.main_of(top)
    except bundle.BundleError:
        main = top
    files = bundle.on_disk(top / bundle.FOLDER)
    problems = evidence_problems(files, top, main)
    listed = bundle.strict_json(files["evidence.json"])
    return {
        "evidence_sha256": bundle.sha256(files["evidence.json"]),
        "checked": {k: len(listed[k]) for k in ("records", "tools", "private")},
        "carried": {name: bundle.sha256(files[name]) for name in CARRIED},
        "problems": problems,
        "pass": not problems,
    }


def main(argv=None, top: Path = Path(os.path.abspath(__file__)).parents[2]) -> int:  # noqa: B008
    argv = list(sys.argv[1:] if argv is None else argv)
    names = {"evidence": ("--out",), "lock": ("--commit", "--frozen", "--out")}
    opts = inputs.options(argv[1:], names[argv[0]]) if argv and argv[0] in names else None
    if opts is None:
        print("usage: check_bundle.py evidence --out FILE")
        print("       check_bundle.py lock --commit K --frozen V --out FILE")
        return 2
    if argv[0] == "evidence":
        receipt = check_evidence(top)
    else:
        receipt = check_lock(top, opts["--commit"], opts["--frozen"])
    text = json.dumps(receipt, sort_keys=True, indent=1) + "\n"
    with open(opts["--out"], "xb") as f:
        f.write(text.encode("utf-8"))
    print(text, end="")
    return 0 if receipt["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
