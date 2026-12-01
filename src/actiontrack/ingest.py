"""Folder scan, two-pass orchestration and ingest summary (specs/ingest/spec.md)."""

from __future__ import annotations

from collections.abc import Collection
from dataclasses import dataclass, field
from pathlib import Path

from actiontrack import dates, owners
from actiontrack.models import (
    ActionTrackError,
    Mention,
    OwnerResult,
    OwnerStatus,
    ParsedItem,
    ParsedNote,
    RawItem,
    SkippedNote,
    Warning_,
    WarningCode,
)
from actiontrack.note_parser import parse_note
from actiontrack.store import Store, UpsertKind


class FolderNotFound(ActionTrackError):
    def __init__(self, folder: Path) -> None:
        super().__init__(f"Folder not found: {folder}")
        self.folder = folder


@dataclass
class IngestSummary:
    notes_parsed: int = 0
    skipped: list[SkippedNote] = field(default_factory=list)
    ignored: int = 0
    items_new: int = 0
    items_updated: int = 0
    duplicate_mentions: int = 0
    already_seen: int = 0
    warnings: list[Warning_] = field(default_factory=list)

    @property
    def exit_code(self) -> int:
        return 0 if self.notes_parsed >= 1 else 1


def _scan(folder: Path) -> tuple[list[Path], int]:
    """I-1: top-level .md files in name order, plus the count of everything else (REQ-2.4)."""
    if not folder.is_dir():
        raise FolderNotFound(folder)
    notes: list[Path] = []
    ignored = 0
    for entry in folder.iterdir():
        if entry.is_file() and entry.suffix.lower() == ".md":
            notes.append(entry)
        else:
            ignored += 1
    return sorted(notes, key=lambda p: p.name), ignored


def _parse_all(paths: list[Path]) -> tuple[list[ParsedNote], list[SkippedNote]]:
    """I-2: pass 1. One bad note never stops the batch (REQ-2.1, 2.5)."""
    parsed: list[ParsedNote] = []
    skipped: list[SkippedNote] = []
    for path in paths:
        try:
            data = path.read_bytes()
        except OSError as exc:
            skipped.append(SkippedNote(path.name, f"unreadable: {exc.strerror or exc}"))
            continue
        try:
            result = parse_note(path.name, data)
        except Exception as exc:
            skipped.append(SkippedNote(path.name, f"parse error: {exc}"))
            continue
        if isinstance(result, SkippedNote):
            skipped.append(result)
        else:
            parsed.append(result)
    return parsed, skipped


def _items_for(
    raw: RawItem, note: ParsedNote, roster: Collection[str]
) -> tuple[list[ParsedItem], list[Warning_]]:
    """I-4 steps 1–5 for one checkbox line (pure)."""
    split = owners.split_owner(raw.text)
    due = dates.extract_due(split.task, note.meeting_date)
    warnings: list[Warning_] = []
    if due.due_raw is not None:
        warnings.append(
            Warning_(
                note.file,
                raw.line,
                WarningCode.UNPARSED_DUE,
                f"could not read due date '{due.due_raw}'",
            )
        )

    results: list[OwnerResult]
    if not split.phrases:
        results = [OwnerResult.unassigned()]
    else:
        results = [owners.resolve_owner(p, note.attendees, roster) for p in split.phrases]
    for owner in results:
        if owner.status is OwnerStatus.AMBIGUOUS:
            warnings.append(
                Warning_(
                    note.file,
                    raw.line,
                    WarningCode.AMBIGUOUS_OWNER,
                    f"'{owner.raw}' could be {', '.join(owner.candidates)}",
                )
            )
        elif owner.status is OwnerStatus.RESOLVED and owner.raw is not None:
            warnings.append(
                Warning_(
                    note.file,
                    raw.line,
                    WarningCode.OWNER_NOT_IN_ROSTER,
                    f"'{owner.raw}' is not a known attendee",
                )
            )

    items = [
        ParsedItem(
            owner=owner,
            task=due.task,
            due=due.due,
            due_raw=due.due_raw,
            mention=Mention(
                file=note.file,
                line=raw.line,
                line_text=raw.line_text if idx == 0 else f"{raw.line_text} #{idx}",
                meeting_title=note.title,
                meeting_date=note.meeting_date,
                checked=raw.checked,
            ),
        )
        for idx, owner in enumerate(results)
    ]
    return items, warnings


def _warning_key(w: Warning_) -> tuple[str, int, str]:
    return (w.file, w.line or 0, w.code.value)


def run_ingest(folder: Path, store: Store) -> IngestSummary:
    """Ingest every top-level note in `folder` (REQ-6.1, applying REQ-1 to REQ-5)."""
    paths, ignored = _scan(folder)
    parsed, skipped = _parse_all(paths)
    summary = IngestSummary(
        notes_parsed=len(parsed),
        skipped=sorted(skipped, key=lambda s: s.file),
        ignored=ignored,
    )
    warnings: list[Warning_] = [w for note in parsed for w in note.warnings]

    # I-3: roster = stored roster ∪ every attendee in this batch, persisted before pass 2.
    with store.transaction():
        for note in parsed:
            store.add_to_roster(note.attendees, note.file)
        roster = store.roster()

        # I-4: pass 2, notes in (meeting_date, file) order.
        for note in sorted(parsed, key=lambda n: (n.meeting_date, n.file)):
            for raw in note.items:
                items, item_warnings = _items_for(raw, note, roster)
                warnings.extend(item_warnings)
                for item in items:
                    outcome = store.upsert(item)
                    if outcome.kind is UpsertKind.NEW:
                        summary.items_new += 1
                    elif outcome.kind is UpsertKind.MERGED:
                        summary.duplicate_mentions += 1
                        if outcome.changed:
                            summary.items_updated += 1
                    else:
                        summary.already_seen += 1

    summary.warnings = sorted(warnings, key=_warning_key)
    return summary
