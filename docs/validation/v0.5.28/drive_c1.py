"""v0.5.28, X1: the one exploratory run of C1's comparison (docs/plans/v0.5.28-charter.md).

``python -I -B drive_c1.py --clone CLONE --repo R --out DIR`` (CLONE: a fresh clean clone of V).
It calls ``compare()`` of ``run_c1.py`` at V, unchanged, replacing only ``main()``'s lock check
(``bundle.load``): the folder on disk must equal V's blobs; ``commit = V``, ``lock_sha256 = None``.
``main()``'s other refusals stay (exit 3, nothing written). Exploratory, ``method_status:
not_validated``; the token in ``verdicts.json`` is the code's, not a Refute verdict, never cited.
"""

import os
import sys
from pathlib import Path

V = "6d48396fd5898c5aa0f6ee4aeb39ba52a3b539b1"
REFUSED = 3


def main(argv: list[str]) -> int:
    if len(argv) != 6 or argv[0::2] != ["--clone", "--repo", "--out"]:
        print("usage: drive_c1.py --clone CLONE --repo R --out DIR")
        return 2
    top, repo, out = (Path(os.path.abspath(a)) for a in argv[1::2])
    here = top / "calibration" / "v0.5.27" / "compare"
    sys.path[:0] = [str(here), str(here.parent)]
    import bundle
    import inputs
    import run_c1

    if Path(run_c1.__file__).resolve().parent != here.resolve() or bundle.TOP != top.resolve():
        print("drive: refused; the comparison is not the clone's")
        return REFUSED
    if os.path.lexists(out):
        print("drive: refused; the output folder is there")
        return REFUSED
    try:
        files, _, environment = bundle.committed(top, V)
        changed = bundle.difference(files, bundle.on_disk(top / bundle.FOLDER))
    except (bundle.BundleError, inputs.InputError, OSError, ValueError, IndexError, KeyError) as e:
        print(f"drive: refused; the bundle cannot be read ({type(e).__name__})")
        return REFUSED
    if changed is not None:
        print(f"drive: refused; the bundle on disk is not V ({changed})")
        return REFUSED
    try:
        bundle.local_repository(repo)
    except (inputs.InputError, OSError):
        print("drive: refused; the repository is not a plain local one")
        return REFUSED
    out.mkdir()
    (out / run_c1.PARTIAL).mkdir()
    snapshot = bundle.Snapshot(V, V, None, {}, files, environment)
    run_c1.compare(snapshot, repo, out / run_c1.PARTIAL, top)
    os.replace(out / run_c1.PARTIAL, out / run_c1.RESULTS)  # the last act, as in main()
    print("drive: done")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
