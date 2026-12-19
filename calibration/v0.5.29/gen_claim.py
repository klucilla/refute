# ruff: noqa: E501
"""Write ``claim.yaml`` from the files of the bundle, before the lock.

    python gen_claim.py [FOLDER]

It needs PyYAML, a dependency of Refute. The folder must hold exactly the files of ``ROLES``, which
become the attachments: after the lock, they are exactly the folder's files (``compare/bundle.py``).

``claim_problems`` is the lock check's question about the file (charter, section 6, R11): a YAML
merge can hide a change from the claim hash, so the claim is plain YAML, and it is the text that this
file writes. Its raw bytes are an attachment too.
"""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
if str(HERE / "compare") not in sys.path:
    sys.path.insert(0, str(HERE / "compare"))

import verdict  # noqa: E402

ROLES = {
    "README.md": "readme",
    "c1_manifest.csv": "c1-manifest",
    "pins.json": "pins",
    "expected_inputs.json": "fixed-inputs",
    "evidence.json": "evidence",
    "inputs.py": "inputs-check",
    "logger.py": "logger",
    "check_bundle.py": "bundle-check",
    "dossier.py": "dossier",
    "compare/bundle.py": "comparator",
    "compare/c1.py": "comparator",
    "compare/package.py": "comparator",
    "compare/run_c1.py": "comparator",
    "compare/verdict.py": "comparator",
    "gen_claim.py": "claim-generator",
    "claim.yaml": "claim",  # its raw bytes too: the lock's claim hash is of its meaning
}
LOCK_FILES = {"claim.lock.json", "LOCK_HISTORY.md"}  # the lock writes them; never attachments
COMMIT = "5c1808b2979a8e8eb5b6e98c7fa8295d675609e2"


def names_of(folder: Path) -> set[str]:
    files = (f for f in folder.rglob("*") if f.is_file() and "__pycache__" not in f.parts)
    return {f.relative_to(folder).as_posix() for f in files}


def attachments(names: set[str]) -> list[dict[str, str]]:
    wrong = sorted(((names | {"claim.yaml"}) - LOCK_FILES) ^ set(ROLES))
    if wrong:
        raise ValueError(f"not exactly the files with a role: {', '.join(wrong)}")
    return [{"path": name, "role": ROLES[name]} for name in sorted(ROLES)]


def claim(names: set[str]) -> dict:
    return {
        "id": "v0.5.29-tyc7188-c1",
        "kind": "replicate",
        "pack": "replicate",
        "title": "TYC 7188-1606-1 in Gaia DR4: the preprint's printed numbers against the "
        "published files (C1)",
        "hypothesis": "Each of the 54 numbers that the author's check_paper_numbers.py checks, as "
        "printed in the preprint, follows from the author's published files at the pinned commit.",
        "created": "2026-12-19",
        "authors": ["refute"],
        "definitions": {
            "scope": "One paper claim, C1, judged by the table of compare/verdict.py with the paper "
            "verdicts REPRODUCED, NOT_REPRODUCED, NOT_REPRODUCIBLE and INCONCLUSIVE. FRAGILE is not "
            "assigned. No code of the author runs.",
            "comparison": "Each printed number is compared with the value that its expression in "
            "c1_manifest.csv gives on the author's files, under the predicate of its row. The rule "
            "that fixed the predicates is that of the v0.5.25 charter, section 4.3.",
            "run": "Local and offline: compare/run_c1.py, once, through logger.py, from a fresh "
            "clean clone of the lock commit, on the pinned commit's objects read once into memory. "
            "Only a complete package has a verdict: the one dossier.py rebuilds from its rows, "
            "sealed at once, then confirmed byte for byte by V1, the one verification rerun, and "
            "recounted. Any other C1 is INCONCLUSIVE.",
            "disclosure": verdict.DISCLOSURE,
            "not_blind": verdict.NOT_BLIND,
            "earlier_attempts": "Six confirmatory attempts (v0.5.22 to v0.5.27), without a lock "
            "and without a verdict for C1, and one exploratory run of this comparison (v0.5.28, "
            "X1); this seventh confirmatory attempt is the last (OPEN-V0529). It may count as a "
            "confirmation after X1 only under the narrow exception of "
            "docs/plans/v0.5.29-eligibility/determination-final.md, with its conditions of "
            "withdrawal. Their labels and the declared limits below go with every result.",
            **{f"limits of {name}": label for name, label in verdict.LIMITS.items()},
            "declared_limits": "; ".join(verdict.DECLARED),
            "evidence": "The audit of the author's 54 checks, the input check and the page check of "
            "v0.5.25 (E1b, E2b, E3b) and the maintainer's two reads are reused, unchanged and by "
            "SHA-256: evidence.json.",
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
        "attachments": attachments(names),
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


def text(names: set[str]) -> str:
    body = yaml.safe_dump(claim(names), sort_keys=False, allow_unicode=False, width=100)
    return "# The claim of v0.5.29, written by gen_claim.py.\n" + body


def yaml_problems(data: bytes) -> list[str]:
    """What could make two texts of the claim mean the same, or one text mean two things."""
    out = []
    try:
        for token in yaml.scan(data):
            if isinstance(token, (yaml.AnchorToken, yaml.AliasToken)):
                out.append("an anchor or an alias")
        stack = [yaml.compose(data)]
        while stack:
            node = stack.pop()
            if isinstance(node, yaml.MappingNode):
                keys = [key.value for key, _ in node.value if isinstance(key, yaml.ScalarNode)]
                if len(keys) != len(node.value) or not all(key.isascii() for key in keys):
                    out.append("a key that is not plain ASCII text")
                if len(set(keys)) != len(keys):
                    out.append("a repeated key")
                if "<<" in keys or any(key.tag.endswith(":merge") for key, _ in node.value):
                    out.append("a merge")
                stack += [value for _, value in node.value]
            elif isinstance(node, yaml.SequenceNode):
                stack += node.value
    except (yaml.YAMLError, RecursionError) as exc:
        out.append(f"not readable ({type(exc).__name__})")
    return sorted(set(out))


def claim_problems(files: dict[str, bytes]) -> list[str]:
    """``files``: the bundle's, the lock's own two included or not."""
    out = [f"claim.yaml has {what}" for what in yaml_problems(files["claim.yaml"])]
    if files["claim.yaml"] != text(set(files)).encode("ascii"):
        out.append("claim.yaml is not the one that gen_claim.py writes")
    return out


if __name__ == "__main__":
    place = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
    (place / "claim.yaml").write_text(text(names_of(place)), encoding="ascii", newline="\n")
