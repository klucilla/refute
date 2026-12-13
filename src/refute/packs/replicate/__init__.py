"""Replicate pack: a paper claim whose run is a locked, attached script (v0.5.25).

The pack only resolves and validates the claim, so that ``refute lock`` and ``refute verify``
can hash it with its attachments. It has no in-process run: the inputs check, the comparison and
the verdicts are the frozen scripts listed as the claim's attachments, executed outside this
package (v0.5.25: locally and offline, without a launcher). Every run-time component therefore
refuses to run. The attached files are examined by the lock and verify scans, not here, so that a
missing or unreadable file never hides a change (``TAMPERED`` keeps its precedence).
"""

from __future__ import annotations

import re
import unicodedata
from typing import Any

from refute.core.claim import ClaimError, LoadedClaim
from refute.core.pack import DomainPack, duplicate_target_keys

NAME = "replicate"
VERSION = "1"
KEY = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")  # used with fullmatch: no trailing newline
TARGET_FIELDS = {"key", "statement", "source", "units", "verdicts"}
PAPER_VERDICTS = ["REPRODUCED", "FRAGILE", "NOT_REPRODUCED", "NOT_REPRODUCIBLE", "INCONCLUSIVE"]

TEST_PLAN_FIELDS = ("runner", "inputs", "comparator", "pins", "author_commit")
RUNNERS = {"local"}
# the test-plan fields that must name one of the claim's attachments
ATTACHED = ("inputs", "comparator", "pins")
SHA40 = re.compile(r"[0-9a-f]{40}")  # used with fullmatch


def _text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


class _Schema:
    def resolve_test_plan(self, raw: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(raw, dict):
            raise ClaimError("test_plan: a mapping is required")
        extra = set(raw) - set(TEST_PLAN_FIELDS)
        if extra:
            raise ClaimError(f"test_plan: unknown fields {sorted(extra)}")
        # every field is required: the claim names all five, and none has a default
        missing = [field for field in TEST_PLAN_FIELDS if field not in raw]
        if missing:
            raise ClaimError(f"test_plan.{missing[0]}: required (missing {missing})")
        runner = raw["runner"]
        if not isinstance(runner, str) or runner not in RUNNERS:
            raise ClaimError(f"test_plan.runner: one of {sorted(RUNNERS)}")
        for field in TEST_PLAN_FIELDS:
            if not _text(raw[field]):
                raise ClaimError(f"test_plan.{field}: a non-empty string is required")
        if not SHA40.fullmatch(raw["author_commit"]):
            raise ClaimError("test_plan.author_commit: a full 40-hex commit is required")
        return dict(raw)

    def resolve_targets(self, raw: list[dict[str, Any]]) -> list[dict[str, Any]]:
        if not isinstance(raw, list) or not raw:
            raise ClaimError("targets: at least one claim is required")
        out = []
        for i, target in enumerate(raw):
            if not isinstance(target, dict):
                raise ClaimError(f"targets.{i}: not a mapping")
            extra = set(target) - TARGET_FIELDS
            if extra:
                raise ClaimError(f"targets.{i}: unknown fields {sorted(extra)}")
            key = target.get("key")
            if not isinstance(key, str) or not KEY.fullmatch(key):
                raise ClaimError(f"targets.{i}.key: required, letters, digits, '.', '_' or '-'")
            if not _text(target.get("statement")):
                raise ClaimError(f"targets.{i}.statement: required")
            if "source" in target and not _text(target["source"]):
                raise ClaimError(f"targets.{i}.source: a non-empty string")
            if "units" in target:
                units = target["units"]
                if isinstance(units, bool) or not isinstance(units, int) or units <= 0:
                    raise ClaimError(f"targets.{i}.units: a positive integer")
            verdicts = target.get("verdicts", PAPER_VERDICTS)
            if (
                not isinstance(verdicts, list)
                or not verdicts
                or not all(isinstance(v, str) for v in verdicts)
                or not set(verdicts) <= set(PAPER_VERDICTS)
            ):
                raise ClaimError(f"targets.{i}.verdicts: a list drawn from {PAPER_VERDICTS}")
            out.append({**target, "verdicts": list(verdicts)})
        dupes = duplicate_target_keys(t["key"] for t in out)
        if dupes:
            raise ClaimError(f"targets: duplicate keys {dupes}")
        return out

    def resolve_pass_criteria(self, raw: dict[str, Any] | None, kind: str) -> dict[str, Any] | None:
        # the verdict rules are the frozen comparator's, never the claim's
        if raw:
            raise ClaimError("pass_criteria: not allowed; the attached comparator decides")
        return None

    def validate_claim(self, loaded: LoadedClaim) -> None:
        claim = loaded.claim
        if claim.kind != "replicate":
            raise ClaimError("the replicate pack accepts only kind: replicate")
        paths = {a.path for a in claim.attachments}
        for a in claim.attachments:
            if not a.role:
                raise ClaimError(f"attachment {a.path}: a role is required")
            if a.path != unicodedata.normalize("NFC", a.path):
                # the claim hash is taken after NFC, so another spelling of the same name would
                # keep the hash and name a file that the lock never saw
                raise ClaimError(f"attachment {a.path!r}: the path is not in Unicode NFC")
        for field in ATTACHED:
            if claim.test_plan[field] not in paths:
                raise ClaimError(f"test_plan.{field} must be one of the attachments")

    def targets_for_run(self, loaded: LoadedClaim) -> list[dict[str, Any]]:
        return list(loaded.claim.targets)

    def target_key(self, target: dict[str, Any]) -> str:
        return str(target["key"])


class _NoRun:
    """Every run-time component of the pack: the run happens in the locked script."""

    def _refuse(self, *args: Any, **kwargs: Any) -> Any:
        raise RuntimeError(
            "the replicate pack has no in-process run; the locked script attached to the "
            "claim runs it"
        )

    fetch = load = run = export = analyze = error_result = report = _refuse
    evaluate = summary_markdown = _refuse


_NO_RUN = _NoRun()
PACK = DomainPack(
    name=NAME,
    version=VERSION,
    description="Paper claims whose run is a locked, attached script (lock and verify only)",
    schema=_Schema(),
    adapter=_NO_RUN,
    search=_NO_RUN,
    gauntlet=_NO_RUN,
    holdout=_NO_RUN,
    exporter=_NO_RUN,
    analyzer=_NO_RUN,
    calibrator=_NO_RUN,
)
