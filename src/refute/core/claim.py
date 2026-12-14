"""Claim specification (``claim.yaml``): schema, loading and resolution.

The core schema is domain-agnostic. The domain pack named in ``pack`` validates
its own sections (``test_plan``, ``targets``, ``pass_criteria``) and fills in
every default, so the *resolved* claim contains every threshold explicitly.
The lock hashes the resolved claim: changing a code default later cannot
silently change a locked claim, because the locked value is written out.
"""

from __future__ import annotations

import datetime as dt
import unicodedata
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING, Any, Literal

import yaml
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    field_validator,
    model_validator,
)

from refute.core.canonical import canonical_sha256

if TYPE_CHECKING:
    from refute.core.pack import DomainPack

SCHEMA_VERSION = 1


class ClaimError(Exception):
    """The claim file is unreadable or does not match the schema."""


class StrictModel(BaseModel):
    """Base model that rejects unknown fields, so typos are errors, not silent defaults."""

    model_config = ConfigDict(extra="forbid")


class DataSource(StrictModel):
    name: str
    url: str
    retrieved: str = Field(description="UTC date or timestamp of retrieval (ISO 8601)")
    notes: str | None = None


class Attachment(StrictModel):
    """An external file covered by the lock. ``path`` is relative to the claim's directory."""

    path: str
    role: str | None = None
    sha256: str | None = Field(
        default=None, description="Optional expected hash; the lock records the actual hash."
    )

    @field_validator("path")
    @classmethod
    def _relative_posix(cls, value: str) -> str:
        if "\\" in value:
            raise ValueError("attachment paths must use '/' separators")
        posix = PurePosixPath(value)
        if posix.is_absolute() or ":" in value:
            raise ValueError("attachment paths must be relative to the claim's directory")
        if any(part == ".." for part in posix.parts):
            raise ValueError("attachment paths must not contain '..'")
        return posix.as_posix()


class Claim(StrictModel):
    schema_version: Literal[1] = SCHEMA_VERSION
    id: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
    # "discover" (v0.4): candidates searched in public data, with roles declared per test.
    kind: Literal["replicate", "calibration", "discover"]
    pack: str
    title: str
    hypothesis: str
    created: dt.date
    authors: list[str] = Field(min_length=1)
    definitions: dict[str, str] = Field(default_factory=dict)
    data_sources: list[DataSource] = Field(default_factory=list)
    attachments: list[Attachment] = Field(default_factory=list)
    targets: list[dict[str, Any]] = Field(default_factory=list)
    test_plan: dict[str, Any] = Field(default_factory=dict)
    pass_criteria: dict[str, Any] | None = None

    @model_validator(mode="after")
    def _attachments_once(self) -> Claim:
        """One file is listed once: two attachments whose normalized paths are equal, also by
        case (one file on a case-insensitive file system), are refused (audit of 2026-10-26,
        R4). The paths are already normalized by ``Attachment``; this adds no field and does
        not change the claim's canonical form."""
        seen: dict[str, str] = {}
        for attachment in self.attachments:
            key = attachment.path.casefold()
            if key in seen:
                raise ValueError(
                    f"the attachment {attachment.path!r} is listed twice (as {seen[key]!r})"
                )
            seen[key] = attachment.path
        return self


def format_validation_error(error: ValidationError, prefix: str = "") -> str:
    lines = []
    for item in error.errors():
        location = ".".join(str(part) for part in item["loc"])
        if prefix:
            location = f"{prefix}.{location}" if location else prefix
        lines.append(f"{location or '<root>'}: {item['msg']}")
    return "; ".join(lines)


@dataclass
class LoadedClaim:
    """A claim file after validation and resolution by its domain pack."""

    path: Path
    raw: dict[str, Any]
    claim: Claim
    pack: DomainPack

    @property
    def directory(self) -> Path:
        return self.path.parent

    def canonical(self) -> dict[str, Any]:
        """The resolved claim as plain JSON values (what the lock hashes)."""
        return self.claim.model_dump(mode="json")

    def sha256(self) -> str:
        return canonical_sha256(self.canonical())

    def attachment_path(self, attachment: Attachment) -> Path:
        return self.directory / Path(*PurePosixPath(attachment.path).parts)

    def attachment_by_role(self, role: str) -> Attachment | None:
        matches = [a for a in self.claim.attachments if a.role == role]
        if len(matches) > 1:
            raise ClaimError(f"more than one attachment with role '{role}'")
        return matches[0] if matches else None


_MERGE, _VALUE, _STRING = (f"tag:yaml.org,2002:{kind}" for kind in ("merge", "value", "str"))


class _UniqueKeyLoader(yaml.SafeLoader):
    """The safe loader, but a key written twice in one mapping is an error. The plain loader
    keeps the last value and drops the others, so a claim could say what neither its pack nor
    its hash sees. Keys are compared after Unicode NFC, as the canonical form writes them.

    A key is a string or YAML's merge (``<<``); any other tag is an error. The canonical form has
    no other kind of key, and two such keys can be written apart and be one for Python (``1`` and
    ``0x1``, ``true`` and ``yes``). YAML's ``value`` tag (``=``, ``!!value x``) makes a string of a
    key, so it counts as one here."""

    def compose_mapping_node(self, anchor: str | None) -> yaml.MappingNode:
        # on the nodes as written, before YAML's merge (``<<``) adds keys that may be overridden
        node = super().compose_mapping_node(anchor)
        seen = set()
        for key_node, _ in node.value:
            tag = _STRING if key_node.tag == _VALUE else key_node.tag
            if not isinstance(key_node, yaml.ScalarNode) or tag not in (_STRING, _MERGE):
                raise yaml.constructor.ConstructorError(
                    "while reading a mapping",
                    node.start_mark,
                    "a key is not a string (quote it)",
                    key_node.start_mark,
                )
            # two merges are one key, however they are written
            key = (tag, "" if tag == _MERGE else unicodedata.normalize("NFC", key_node.value))
            if key in seen:
                raise yaml.constructor.ConstructorError(
                    "while reading a mapping",
                    node.start_mark,
                    f"the key {key_node.value!r} is written twice",
                    key_node.start_mark,
                )
            seen.add(key)
        return node


# What reading a file and building its YAML values can raise on a bad file. The constructors of
# the safe loader raise plain Python errors for some values (2026-02-30, ``!!bool x``).
_READ_ERRORS = (
    OSError,
    yaml.YAMLError,
    ValueError,
    ArithmeticError,
    AttributeError,
    LookupError,
    TypeError,
    RecursionError,
)


def _invalid(exc: Exception) -> ClaimError:
    if isinstance(exc, ValidationError):
        return ClaimError(f"invalid claim: {format_validation_error(exc)}")
    name = "" if type(exc) is ValueError else f"{type(exc).__name__}: "
    return ClaimError(f"invalid claim: {name}{exc}")


def read_claim_file(path: Path | str) -> dict[str, Any]:
    claim_path = Path(path)
    try:
        if not claim_path.is_file():
            raise ClaimError(f"claim file not found: {claim_path}")
        text = claim_path.read_text(encoding="utf-8")
        data = yaml.load(text, Loader=_UniqueKeyLoader)  # noqa: S506 (a SafeLoader)
    except _READ_ERRORS as exc:
        raise ClaimError(f"cannot read claim file {claim_path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ClaimError(f"claim file {claim_path} must contain a YAML mapping")
    return data


def load_claim(path: Path | str, pack: DomainPack | None = None) -> LoadedClaim:
    """Read, validate and resolve a claim. Raises :class:`ClaimError` on any problem."""
    from refute.core.pack import PackError, load_pack

    claim_path = Path(path).resolve()
    raw = read_claim_file(claim_path)
    try:
        base = Claim.model_validate(raw)
    except ValidationError as exc:
        raise ClaimError(f"invalid claim: {format_validation_error(exc)}") from exc

    if pack is None:
        try:
            pack = load_pack(base.pack)
        except PackError as exc:
            raise ClaimError(str(exc)) from exc
    elif pack.name != base.pack:
        raise ClaimError(f"claim names pack '{base.pack}' but pack '{pack.name}' was given")

    if base.kind == "calibration" and base.pass_criteria is None:
        raise ClaimError("calibration claims must define pass_criteria")

    try:
        resolved = base.model_copy(
            update={
                "test_plan": pack.schema.resolve_test_plan(base.test_plan),
                "targets": pack.schema.resolve_targets(base.targets),
                "pass_criteria": pack.schema.resolve_pass_criteria(base.pass_criteria, base.kind),
            }
        )
    except _READ_ERRORS as exc:
        raise _invalid(exc) from exc

    loaded = LoadedClaim(path=claim_path, raw=raw, claim=resolved, pack=pack)
    try:
        # a pack may read an attachment here (the TESS targets), so a file that cannot be read
        # or parsed is a claim error too, as is a claim that has no canonical form
        pack.schema.validate_claim(loaded)
        loaded.sha256()
    except _READ_ERRORS as exc:
        raise _invalid(exc) from exc
    return loaded
