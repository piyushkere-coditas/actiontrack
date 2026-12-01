# Spec — models (`src/actiontrack/models.py`)

Status: Draft · Implements: shared types for REQ-1 … REQ-10

## Purpose
Hold the immutable data types passed between modules. No logic other than trivial derived properties.
All dataclasses are `@dataclass(frozen=True, slots=True)` unless noted.

## Enums
```python
class OwnerStatus(StrEnum):
    RESOLVED = "resolved"
    AMBIGUOUS = "ambiguous"
    UNASSIGNED = "unassigned"


class ItemStatus(StrEnum):
    OPEN = "open"
    DONE = "done"  # stored values (REQ-5)


class DisplayStatus(StrEnum):
    OPEN = "open"
    DONE = "done"
    OVERDUE = "overdue"  # derived (REQ-7.2)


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
```

## Dataclasses
```python
class Warning_:           # name avoids shadowing builtins.Warning
    file: str; line: int | None; code: WarningCode; message: str

class RawItem:            # a checkbox line as found by note_parser
    line: int             # 1-based line number in the file
    text: str             # text after the checkbox, stripped
    line_text: str        # full original line (without line ending), used for mention identity
    checked: bool

class ParsedNote:
    file: str             # file name only (not path)
    title: str            # "" if absent
    meeting_date: date
    attendees: tuple[str, ...]   # full names, header order, de-duplicated
    items: tuple[RawItem, ...]
    warnings: tuple[Warning_, ...]

class SkippedNote:
    file: str; reason: str       # reason strings are fixed (see note_parser spec)

class OwnerResult:
    status: OwnerStatus
    name: str | None             # full name when RESOLVED, else None
    raw: str | None              # the phrase as written (ambiguous / not-in-roster), else None
    candidates: tuple[str, ...]  # sorted full names, non-empty only when AMBIGUOUS

class DueResult:
    task: str                    # task text with the due phrase removed, trailing " ,—-" trimmed
    due: date | None
    due_raw: str | None          # set only for an unparsed by/due/before phrase (REQ-4.5)

class Mention:
    file: str; line: int; line_text: str
    meeting_title: str; meeting_date: date; checked: bool

class ParsedItem:                # one owner × one checkbox line, ready for store.upsert
    owner: OwnerResult
    task: str
    due: date | None
    due_raw: str | None
    mention: Mention

@dataclass(slots=True)           # mutable: loaded from / written to DB
class Item:
    id: int
    owner: OwnerResult
    task: str
    normalized_key: str
    due: date | None
    due_raw: str | None
    status: ItemStatus
    closed_by: ClosedBy | None
    mentions: list[Mention]      # ordered by (meeting_date, file, line)

    def display_status(self, today: date) -> DisplayStatus  # DONE if done; OVERDUE if due and due < today; else OPEN
    def display_owner(self) -> str   # name | f"{raw} (ambiguous)" | "(unassigned)"   (REQ-7.2)
    @property first_mention -> Mention
```

## Errors
```python
class ActionTrackError(Exception): ...  # base for all domain errors; cli maps to exit 1


class ConfigError(ActionTrackError): ...


class StoreError(ActionTrackError): ...
```
Module-specific subclasses (FolderNotFound, ItemNotFound, UnknownOwner, AmbiguousOwnerArg) are
defined in their own modules and all inherit from `ActionTrackError`.

## Rules
- M-1 `Item.display_status`: `done` → DONE; `due is not None and due < today` → OVERDUE; otherwise OPEN.
  Items with no due date are never overdue (REQ-7.5, 7.6).
- M-2 `OwnerResult` invariants (checked in `__post_init__`, raise `ValueError`):
  RESOLVED ⇒ name set; AMBIGUOUS ⇒ raw set and len(candidates) ≥ 2; UNASSIGNED ⇒ name is None and candidates empty.
- M-3 Dates are `datetime.date` everywhere; serialized as ISO `YYYY-MM-DD`.

## Tests (`tests/unit/test_models.py`)
- display_status: done item with past due → done; open past due → overdue; open due == today → open; open no due → open.
- display_owner for each OwnerStatus.
- OwnerResult invariant violations raise ValueError.
