# ruff: noqa: E501
"""Write ``claim.yaml`` from the files of the bundle, before the lock.

    python gen_claim.py [FOLDER]

It needs PyYAML, a dependency of Refute. It refuses a file with no role, so that none is left out of
the attachments: after the lock, the attachments are exactly the folder's files
(``compare/bundle.py``).
"""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROLES = {
    "README.md": "readme",
    "c1_manifest.csv": "c1-manifest",
    "pins.json": "pins",
    "expected_inputs.json": "fixed-inputs",
    "evidence.json": "evidence",
    "inputs.py": "inputs-check",
    "record.py": "recorder",
    "execute.py": "recorder",
    "check_bundle.py": "bundle-check",
    "dossier.py": "dossier",
    "gen_claim.py": "claim-generator",
    "claim.yaml": "claim",  # its raw bytes too: the lock's claim hash is of its meaning
}
FOLDERS = {
    "audit": "audit-first-attempt",
    "audit_b": "audit",
    "compare": "comparator",
    "revalidation": "page-check",
}
LOCK_FILES = {"claim.lock.json", "LOCK_HISTORY.md"}  # the lock writes them; never attachments
COMMIT = "5c1808b2979a8e8eb5b6e98c7fa8295d675609e2"
DISCLOSURE = (
    "the author's files were read before the lock (v0.5.22, block GA); "
    "the checks and printed values are the author's"
)


def attachments(folder: Path) -> list[dict[str, str]]:
    names = sorted(
        f.relative_to(folder).as_posix()
        for f in folder.rglob("*")
        if f.is_file() and "__pycache__" not in f.parts
    )
    names = sorted({*names, "claim.yaml"} - LOCK_FILES)
    out = []
    for name in names:
        top, _, rest = name.partition("/")
        role = FOLDERS.get(top) if rest else ROLES.get(name)
        if role is None:
            raise SystemExit(f"gen_claim: no role: {name}")
        out.append({"path": name, "role": role})
    absent = sorted(set(ROLES) - set(names))
    if absent:
        raise SystemExit(f"gen_claim: missing: {', '.join(absent)}")
    return out


def claim(folder: Path) -> dict:
    return {
        "id": "v0.5.25-tyc7188-c1",
        "kind": "replicate",
        "pack": "replicate",
        "title": "TYC 7188-1606-1 in Gaia DR4: the preprint's printed numbers against the "
        "published files (C1)",
        "hypothesis": "Each of the 54 numbers that the author's check_paper_numbers.py checks, as "
        "printed in the preprint, follows from the author's published files at the pinned commit.",
        "created": "2026-12-13",
        "authors": ["refute"],
        "definitions": {
            "scope": "One paper claim, C1, judged by the table of compare/verdict.py with the paper "
            "verdicts REPRODUCED, NOT_REPRODUCED, NOT_REPRODUCIBLE and INCONCLUSIVE. FRAGILE is not "
            "assigned. No code of the author runs.",
            "comparison": "Each printed number is compared with the value that its expression in "
            "c1_manifest.csv gives on the author's files, under the predicate of its row. The rule "
            "that fixed the predicates is the charter's, section 4.3.",
            "run": "Local and offline: compare/run_c1.py, once, from a clean clone of the lock "
            "commit, on the pinned commit's objects read once into memory. The verdict that takes "
            "effect is the one compare/effective.py rebuilds from the records.",
            "disclosure": DISCLOSURE,
            "not_blind": "This is not a blind confirmation. The comparison rule was itself fixed on "
            "2026-12-12, after that reading.",
            "earlier_attempts": "v0.5.22, v0.5.23 and v0.5.24 closed with declared limits, without a "
            "lock and without a verdict for C1. Their labels are in compare/verdict.py (LIMITS) and "
            "go with every result.",
        },
        "data_sources": [
            {
                "name": "Author repository at the pinned commit",
                "url": "https://github.com/ipaulsmith/tyc7188-gaia-dr4-search/tree/" + COMMIT,
                "retrieved": "2026-12-09",
                "notes": "docs/plans/v0.5.22-charter-sources.md at 2081d8fe, section 3",
            },
            {
                "name": "Preprint (Zenodo 10.5281/zenodo.24843857)",
                "url": "https://zenodo.org/records/24843857",
                "retrieved": "2026-12-09",
                "notes": "tyc7188.pdf, SHA-256 "
                "cd8457178bd7e6fc05220e70a590d826c42a20414163771785a53bab71eef8c5",
            },
        ],
        "attachments": attachments(folder),
        "test_plan": {
            "runner": "local",
            "inputs": "inputs.py",
            "comparator": "compare/run_c1.py",
            "pins": "pins.json",
            "author_commit": COMMIT,
        },
        "targets": [
            {
                "key": "C1",
                "statement": "Each of the 54 numbers that check_paper_numbers.py checks, as printed "
                "in the preprint, follows from the published files at the pinned commit under its "
                "manifest predicate.",
                "source": "c1_manifest.csv",
                "units": 54,
                "verdicts": ["REPRODUCED", "NOT_REPRODUCED", "NOT_REPRODUCIBLE", "INCONCLUSIVE"],
            }
        ],
    }


def text(folder: Path) -> str:
    body = yaml.safe_dump(claim(folder), sort_keys=False, allow_unicode=False, width=100)
    return "# The claim of v0.5.25, written by gen_claim.py.\n" + body


if __name__ == "__main__":
    place = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
    (place / "claim.yaml").write_text(text(place), encoding="utf-8", newline="\n")
