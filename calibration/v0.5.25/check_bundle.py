"""The check between the lock and the run (charter, section 10, (b)), from a clean clone of ``K``.

    python -I -B check_bundle.py --commit K --frozen V --main MAIN --e4 no|yes --out FILE

It needs the project's environment (``refute verify``). It reads no input of C1 and evaluates
nothing, so it is verification and may be repeated. It passes only if:

- the clone is at ``K`` and clean, and ``K`` is on ``origin/main``;
- ``K`` has the one parent ``V``, the frozen commit that the freeze review verified, and adds only
  ``claim.lock.json`` and ``LOCK_HISTORY.md``;
- every file of the bundle has, by its raw bytes, the SHA-256 in the lock (``compare/bundle.py``);
- the code in the lock is that of the clone, and that of the ``refute`` that runs this check: both
  are hashed here and compared with the lock file by file. An installation from another checkout,
  with other code, is refused;
- ``refute verify`` gives PASS for the claim and the code of the clone;
- every record of ``evidence.json`` has its SHA-256, the private transcription in ``MAIN`` included;
- with ``--e4 yes``, the run log of ``MAIN`` holds one E4 under this ``K`` and this lock, which
  completed and gave the locked inputs. Without it the check is not enough for the run.

The receipt gives the SHA-256 of the lock: the ``D`` that E4 and the run need.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for _folder in (HERE / "compare", HERE):
    if str(_folder) not in sys.path:
        sys.path.insert(0, str(_folder))

import bundle  # noqa: E402
import execute  # noqa: E402
import inputs  # noqa: E402
import record  # noqa: E402


def order_problems(top: Path, commit: str, frozen: str) -> list[str]:
    out = []
    if record.git(top, "rev-parse", "HEAD").decode().strip() != commit:
        out.append("the clone is not at K")
    if record.git(top, "status", "--porcelain", "--ignored").strip():
        out.append("the clone is not clean")
    parents = record.git(top, "rev-list", "--parents", "-n", "1", commit).decode().split()[1:]
    if parents != [frozen]:
        return [*out, "K does not have V as its one parent"]
    diff = record.git(top, "diff-tree", "-r", "-z", "--no-renames", "--name-status", frozen, commit)
    fields = [x for x in diff.decode().split("\0") if x]
    changed = sorted(zip(fields[::2], fields[1::2], strict=True))
    if changed != [("A", f"{bundle.FOLDER}/{name}") for name in sorted(bundle.LOCK_FILES)]:
        out.append("K changes something else than adding the lock's two files")
    return out


def evidence_problems(files: dict[str, bytes], top: Path, main: Path) -> list[str]:
    evidence = bundle.strict_json(files["evidence.json"])
    out = []
    for where, listed in ((top, evidence["records"]), (main, evidence["private"])):
        for name, digest in listed.items():
            try:
                found = bundle.sha256((where / name).read_bytes())
            except OSError:
                found = None
            if found != digest:
                out.append(f"not the record of the evidence list: {name}")
    return out


def e4_problems(main: Path, commit: str, lock_sha256: str) -> list[str]:
    try:
        past = bundle.log_entries((main / record.LOG).read_bytes())
    except (OSError, ValueError) as exc:
        return [f"E4: the run log is torn or not readable ({type(exc).__name__})"]
    if any(e.get("id") == "C1" for e in past):
        return ["the run is in the log already"]
    reason = execute.refusal("C1", past, commit, lock_sha256)
    return [f"E4: {reason}"] if reason else []


def code_problems(top: Path, lock: dict) -> list[str]:
    from refute.core import codehash  # the project's environment

    out = []
    for where, root in (("the clone", lambda: top), ("the running refute", codehash.project_root)):
        try:
            found = codehash.compute_code_hash(root()).to_dict()
        except (codehash.CodeHashError, OSError) as exc:
            out.append(f"the code of {where} cannot be read ({type(exc).__name__})")
            continue
        if found != lock.get("code"):
            out.append(f"the code of {where} is not the one in the lock")
    return out


def check(top: Path, commit: str, frozen: str, main: Path, e4: bool) -> dict:
    from refute.core.lock import verify_claim  # the project's environment

    problems = order_problems(top, commit, frozen)
    if not record.pushed(main, commit):
        problems.append("K is not on origin/main")
    digest, status, count = None, None, 0
    try:
        files, _ = bundle.committed(top, commit)
        digest = bundle.sha256(files[bundle.LOCK])
        snapshot = bundle.load(top, commit, digest)
        count = len(snapshot.digests())
        problems += evidence_problems(snapshot.files, top, main)
        problems += code_problems(top, snapshot.lock)
    except (bundle.BundleError, inputs.InputError, KeyError, OSError) as exc:
        problems.append(f"the bundle is not the locked one ({exc.args[0] if exc.args else ''})")
    verified = verify_claim(top / bundle.FOLDER / "claim.yaml", code_root=top)
    status = verified.status.value
    if status != "PASS":
        problems.append(f"refute verify: {status}")
    if e4 and digest:
        problems += e4_problems(main, commit, digest)
    return {
        "lock_commit": commit,
        "frozen_commit": frozen,
        "lock_sha256": digest,
        "files_equal_to_the_lock": count,
        "refute_verify": status,
        "e4_checked": e4,
        "problems": problems,
        "pass": not problems,
    }


def main(argv=None, top: Path = bundle.TOP) -> int:
    names = ("--commit", "--frozen", "--main", "--e4", "--out")
    opts = inputs.options(list(sys.argv[1:] if argv is None else argv), names)
    if opts is None or opts["--e4"] not in ("no", "yes"):
        print("usage: check_bundle.py --commit K --frozen V --main MAIN --e4 no|yes --out FILE")
        return 2
    root = Path(opts["--main"]).resolve()
    receipt = check(top, opts["--commit"], opts["--frozen"], root, opts["--e4"] == "yes")
    text = json.dumps(receipt, sort_keys=True, indent=1) + "\n"
    with open(opts["--out"], "xb") as f:
        f.write(text.encode("utf-8"))
    print(text, end="")
    return 0 if receipt["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
