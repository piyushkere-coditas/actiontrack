"""Shared immutable data types, enums and base errors (specs/models/spec.md)."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import StrEnum


class ActionTrackError(Exception):
    """Base for all domain errors; the CLI maps these to exit code 1."""


class ConfigError(ActionTrackError):
    """Invalid configuration (people.yaml, settings)."""


class StoreError(ActionTrackError):
    """Database problem (e.g. unsupported schema version)."""


class OwnerStatus(StrEnum):
    RESOLVED = "resolved"
    AMBIGUOUS = "ambiguous"
    UNASSIGNED = "unassigned"


class ItemStatus(StrEnum):
    OPEN = "open"
    DONE = "done"


class DisplayStatus(StrEnum):
    OPEN = "open"
    DONE = "done"
    OVERDUE = "overdue"


class ClosedBy(StrEnum):
    NOTE = "note"
    CLI = "cli"


class WarningCode(StrEnum):
    MISSING_ATTENDEES = "missing-attendees"  # REQ-2.3
    TABLE_ROW_TASK = "table-row-task"  # REQ-1.8
    ACTION_LINE = "action-line"  # REQ-1.8
    AMBIGUOUS_OWNER = "ambiguous-owner"  # REQ-3.2 step 6
    OWNER_NOT_IN_ROSTER = "owner-not-in-roster"  # REQ-3.2 step 7
    UNPARSED_DUE = "unparsed-due"  # REQ-4.5
    MISSING_EMAIL = "missing-email"  # REQ-10.4


@dataclass(frozen=True, slots=True)
class Warning_:  # named to avoid shadowing builtins.Warning
    file: str
    line: int | None
    code: WarningCode
    message: str


@dataclass(frozen=True, slots=True)
class RawItem:
    line: int
    text: str
    line_text: str
    checked: bool


@dataclass(frozen=True, slots=True)
class ParsedNote:
    file: str
    title: str
    meeting_date: date
    attendees: tuple[str, ...]
    items: tuple[RawItem, ...]
    warnings: tuple[Warning_, ...]


@dataclass(frozen=True, slots=True)
class SkippedNote:
    file: str
    reason: str


@dataclass(frozen=True, slots=True)
class OwnerResult:
    status: OwnerStatus
    name: str | None = None
    raw: str | None = None
    candidates: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if self.status is OwnerStatus.RESOLVED:
            if not self.name:
                raise ValueError("RESOLVED owner requires a name")
            if self.candidates:
                raise ValueError("RESOLVED owner cannot have candidates")
        elif self.status is OwnerStatus.AMBIGUOUS:
            if not self.raw:
                raise ValueError("AMBIGUOUS owner requires raw")
            if len(self.candidates) < 2:
                raise ValueError("AMBIGUOUS owner requires at least two candidates")
        elif self.name is not None or self.candidates:
            raise ValueError("UNASSIGNED owner cannot have a name or candidates")

    @classmethod
    def resolved(cls, name: str, raw: str | None = None) -> OwnerResult:
        return cls(OwnerStatus.RESOLVED, name=name, raw=raw)

    @classmethod
    def ambiguous(cls, raw: str, candidates: tuple[str, ...]) -> OwnerResult:
        return cls(OwnerStatus.AMBIGUOUS, raw=raw, candidates=tuple(sorted(candidates)))

    @classmethod
    def unassigned(cls) -> OwnerResult:
        return cls(OwnerStatus.UNASSIGNED)


@dataclass(frozen=True, slots=True)
class DueResult:
    task: str
    due: date | None
    due_raw: str | None


@dataclass(frozen=True, slots=True)
class Mention:
    file: str
    line: int
    line_text: str
    meeting_title: str
    meeting_date: date
    checked: bool


@dataclass(frozen=True, slots=True)
class ParsedItem:
    owner: OwnerResult
    task: str
    due: date | None
    due_raw: str | None
    mention: Mention


@dataclass(slots=True)
class Item:
    id: int
    owner: OwnerResult
    task: str
    normalized_key: str
    due: date | None
    due_raw: str | None
    status: ItemStatus
    closed_by: ClosedBy | None
    mentions: list[Mention] = field(default_factory=list)

    def display_status(self, today: date) -> DisplayStatus:
        if self.status is ItemStatus.DONE:
            return DisplayStatus.DONE
        if self.due is not None and self.due < today:
            return DisplayStatus.OVERDUE
        return DisplayStatus.OPEN

    def display_owner(self) -> str:
        if self.owner.status is OwnerStatus.RESOLVED:
            assert self.owner.name is not None
            return self.owner.name
        if self.owner.status is OwnerStatus.AMBIGUOUS:
            return f"{self.owner.raw} (ambiguous)"
        return "(unassigned)"

    @property
    def first_mention(self) -> Mention:
        return self.mentions[0]
