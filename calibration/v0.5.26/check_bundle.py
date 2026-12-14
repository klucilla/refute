"""The checks before the lock and before each start (charter, sections 4, 5.2, 5.4 and 6).

    python -I -B check_bundle.py evidence --out FILE
    python -I -B check_bundle.py lock --commit K --frozen V --e4 no|yes --out FILE

It needs the project's environment. It opens no input of C1 and evaluates nothing, so it is
verification and may be repeated.

**evidence**, from the working checkout or from a clone: the records that this phase reuses.

- each file of ``evidence.json`` has its SHA-256 at its source commit, and each record in the
  checkout too; the private transcription is checked in its place;
- the list is whole, in both directions: the records of v0.5.25's own list, that list, its run log
  and RERUN-V0525, and as tools every file that the before-entries of E1b, E2b and E3b name;
- the five carried files are byte for byte those of v0.5.25; ``expected_inputs.json`` is E2b's
  output and the before-entries name the other four.

**lock**, from the clean clone of ``K`` at its one place (``bundle.main_of``), adds to it:

- ``K`` is on ``origin/main``, has the one parent ``V``, the frozen commit that the freeze review
  verified, and adds only ``claim.lock.json`` and ``LOCK_HISTORY.md``;
- every file of the bundle has, by its raw bytes, the SHA-256 in the lock (``compare/bundle.py``).
  The receipt names each one that has not, as ``TAMPERED`` or ``UNREADABLE`` (``raw_bundle``),
  beside what ``refute verify`` says, which does not see a change of line ends;
- ``claim.yaml`` is the generated one, in plain YAML (R11; ``gen_claim.claim_problems``);
- ``pyproject.toml`` and ``uv.lock`` are those of ``V``, by raw bytes, in the clone and beside the
  ``refute`` that runs this check, before any ``src/`` is looked at (R12). Those of the clone come
  before ``refute`` is even imported, so they are on record when it cannot be. Then the code of both
  is the one in the lock, file by file, and ``refute verify`` gives PASS;
- the execution that comes next, E4 or with ``--e4 yes`` C1, would be admitted (``admission``). The
  same function decides its start, so what would be refused is seen here, where nothing is spent.

The receipt gives the SHA-256 of the lock: the ``D`` that E4 and the run need.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for _folder in (HERE / "compare", HERE):
    if str(_folder) not in sys.path:
        sys.path.insert(0, str(_folder))

import bundle  # noqa: E402
import inputs  # noqa: E402
import record  # noqa: E402

CARRIED = ("c1_manifest.csv", "compare/c1.py", "expected_inputs.json", "inputs.py", "pins.json")
REUSED = ("E1b", "E2b", "E3b")
E4_OUTPUT = f"{bundle.FOLDER}/inputs.json"
TEMPORARY = "tmp"  # in the clone, for the execution's temporary files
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
    return record.git(top, "cat-file", "blob", f"{commit}:{name}")


def bytes_of(path: Path) -> bytes | None:
    try:
        return path.read_bytes()
    except OSError:
        return None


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
    entries = bundle.log_entries(blob(top, commit, base["run_log"]))
    ran = {e["id"]: e for e in entries if e["kind"] == "before" and e["id"] in REUSED}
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


def admission(which: str, top: Path, commit: str, lock_sha256: str, past: list[dict]) -> dict:
    """Whether E4 or C1 may start now, in the clone ``top`` and after the whole log's entries
    ``past``: ``reason`` is ``None`` if it may. It changes nothing."""
    found: dict = {"reason": None}
    try:
        found["reason"] = _admission(which, top, commit, lock_sha256, past, found)
    except FAILURES as exc:
        found["reason"] = f"the admission cannot be checked ({type(exc).__name__}: {exc.args[:1]})"
    return found


def _admission(which, top, commit, lock_sha256, past, found) -> str | None:
    main = bundle.main_of(top)
    if any(e["id"] == which and e["kind"] != "note" for e in past):
        return f"{which} is in the log already; another start needs its own approval"
    for name, state in record.consumption(past).items():
        if state != "known":
            return f"what {name} used is {state}; that is a stop (C-26), not zero"
    if record.cpu_used(past) + record.SECONDS > record.CPU_HOURS * 3600:
        return "the remaining CPU-h do not cover it"
    if record.git(top, "rev-parse", "HEAD").decode().strip() != commit:
        return "the clone is not at the lock commit"
    if record.git(top, "status", "--porcelain", "--ignored").strip():
        return "the clone is not clean"
    if not record.pushed(main, commit):
        return "the lock commit is not on origin/main"
    snapshot = found["snapshot"] = bundle.load(top, commit, lock_sha256)
    bundle.local_repository(main / record.REPO)
    if which == "E4":
        bundle.local_path(main / record.PDF)
        wrong = evidence_problems(snapshot.files, top, main)
        if wrong:
            return f"the locked evidence does not hold: {wrong[0]}"
    else:
        wrong = bundle.e4_problem(snapshot, past)
        if wrong:
            return wrong
        if record.there(main / record.AFTER) is not False:
            return "an after-record of the run is there already"
    for name in (E4_OUTPUT, record.RUN, TEMPORARY):  # git does not show an empty folder
        if record.there(top / name) is not False:
            return f"it is there already: {name}"
    found["disk"] = {
        "outputs_and_temporary_files": record.FOLDER_BYTES,
        "phase_folder_now": record.folder_bytes(main / record.PHASE_FOLDER),
        "fixed_inputs": record.folder_bytes(main / record.FIXED_INPUTS),
    }
    total = sum(found["disk"].values())
    if total > record.PEAK_DISK_CAP:
        return f"the disk could reach {total} bytes, over its cap"
    return None


def order_problems(top: Path, commit: str, frozen: str) -> list[str]:
    parents = record.git(top, "rev-list", "--parents", "-n", "1", commit).decode().split()[1:]
    if parents != [frozen]:
        return ["K does not have V as its one parent"]
    diff = record.git(top, "diff-tree", "-r", "-z", "--no-renames", "--name-status", frozen, commit)
    fields = [x for x in diff.decode().split("\0") if x]
    changed = sorted(zip(fields[::2], fields[1::2], strict=True))
    if changed != [("A", f"{bundle.FOLDER}/{name}") for name in sorted(bundle.LOCK_FILES)]:
        return ["K changes something else than adding the lock's two files"]
    return []


def compared(place: Path, want: str | None) -> dict:
    """The file at ``place`` by its raw bytes. An absent one is a change; so is one that should not
    be there (``want`` is ``None``)."""
    data = bytes_of(place)
    found = None if data is None else bundle.sha256(data)
    unknown = data is None and record.there(place) is not False
    result = "UNREADABLE" if unknown else "SAME" if found == want else "TAMPERED"
    return {"frozen_sha256": want, "found_sha256": found, "result": result}


def raw_bundle(top: Path, files: dict[str, bytes]) -> dict:
    """The bundle of ``K`` (``files``) and the one on disk against the lock's attachments (C-11).
    ``refute verify`` turns CRLF into LF first; nothing does here. What cannot be read hides no
    change of another file."""
    folder, results = top / bundle.FOLDER, {}
    want = bundle.attachments(bundle.strict_json(files[bundle.LOCK]))
    have = {name: bundle.sha256(data) for name, data in files.items()}
    want |= {name: have[name] for name in bundle.LOCK_FILES if name in have}
    names = set(want) | set(have)
    try:
        names |= {x.partition("/")[2] for x in record.files_under(folder)}
    except OSError:
        results["."] = "UNREADABLE"  # the folder cannot be listed whole
    for name in sorted(names):
        result = compared(folder / name, want.get(name))["result"]
        results[name] = result if have.get(name) == want.get(name) else "TAMPERED"
    wrong = {name: result for name, result in results.items() if result != "SAME"}
    worst = [x for x in ("TAMPERED", "UNREADABLE") if x in wrong.values()] or ["SAME"]
    return {"result": worst[0], "files": wrong}


def code_check(top: Path, frozen: str, receipt: dict) -> list[str]:
    """The problems of the code. ``receipt`` gets the root files first, whatever happens to ``src/``
    or to the ``refute`` that runs here."""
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
        lock = bundle.strict_json((top / bundle.FOLDER / bundle.LOCK).read_bytes())["code"]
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


def check_lock(top: Path, commit: str, frozen: str, e4: bool) -> dict:
    problems: list[str] = []
    receipt: dict = {"lock_commit": commit, "frozen_commit": frozen, "e4_checked": e4}
    receipt["root_files"] = {}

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

    whole(("the code", lambda: code_check(top, frozen, receipt["root_files"])))
    whole(("the order", lambda: order_problems(top, commit, frozen)))
    files = (tried("the bundle", lambda: bundle.committed(top, commit)) or [{}])[0]
    raw = tried("the raw bytes of the bundle", lambda: raw_bundle(top, files))
    receipt["raw_bundle"] = raw or {"result": "UNREADABLE", "files": {}}
    problems += [f"{name} of the bundle: {x}" for name, x in receipt["raw_bundle"]["files"].items()]
    digest = bundle.sha256(files[bundle.LOCK]) if bundle.LOCK in files else None
    snapshot = tried("the bundle", lambda: bundle.load(top, commit, digest))
    if snapshot:
        whole(("the claim", claimed))
        whole(("the evidence", lambda: evidence_problems(snapshot.files, top, bundle.main_of(top))))
    status = tried("the claim", verify)
    if status != "PASS":
        problems.append(f"refute verify: {status}")
    which = "C1" if e4 else "E4"

    def admitted() -> list[str]:
        past = bundle.log_entries((bundle.main_of(top) / record.LOG).read_bytes())
        reason = admission(which, top, commit, digest, past)["reason"]
        return [f"{which} would be refused: {reason}"] if reason else []

    whole(("the run log", admitted))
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


def main(argv=None, top: Path = bundle.TOP) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    names = {"evidence": ("--out",), "lock": ("--commit", "--frozen", "--e4", "--out")}
    opts = inputs.options(argv[1:], names[argv[0]]) if argv and argv[0] in names else None
    if opts is None or opts.get("--e4", "no") not in ("no", "yes"):
        print("usage: check_bundle.py evidence --out FILE")
        print("       check_bundle.py lock --commit K --frozen V --e4 no|yes --out FILE")
        return 2
    if argv[0] == "evidence":
        receipt = check_evidence(top)
    else:
        receipt = check_lock(top, opts["--commit"], opts["--frozen"], opts["--e4"] == "yes")
    text = json.dumps(receipt, sort_keys=True, indent=1) + "\n"
    with open(opts["--out"], "xb") as f:
        f.write(text.encode("utf-8"))
    print(text, end="")
    return 0 if receipt["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
