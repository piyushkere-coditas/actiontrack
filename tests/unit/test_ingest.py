from __future__ import annotations

from collections.abc import Iterator
from datetime import date
from pathlib import Path

import pytest

from actiontrack import ingest
from actiontrack.ingest import FolderNotFound, _items_for, run_ingest
from actiontrack.models import OwnerStatus, ParsedNote, RawItem, WarningCode
from actiontrack.store import Store

NOTE_A = (
    "# Meeting: A\nDate: 2026-09-01\nAttendees: Sam Okafor, Priya Nair\n\n"
    "- [ ] Sam to x by Friday\n"
)
NOTE_B = "# Meeting: B\nDate: 2026-09-02\n\n- [ ] Sam to y\n"


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    s = Store.open(tmp_path / "db" / "a.db")
    try:
        yield s
    finally:
        s.close()


def _write(folder: Path, name: str, text: str) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_text(text, encoding="utf-8")


@pytest.mark.req("REQ-5.11")
def test_missing_folder_raises(tmp_path: Path, store: Store) -> None:
    with pytest.raises(FolderNotFound):
        run_ingest(tmp_path / "nope", store)


@pytest.mark.req("REQ-5.11", "REQ-2.2")
def test_folder_with_only_bad_notes_exits_1(tmp_path: Path, store: Store) -> None:
    notes = tmp_path / "notes"
    _write(notes, "empty.md", "")
    summary = run_ingest(notes, store)
    assert summary.notes_parsed == 0
    assert summary.exit_code == 1
    assert [(s.file, s.reason) for s in summary.skipped] == [("empty.md", "empty file")]


@pytest.mark.req("REQ-2.4", "REQ-6.1")
def test_non_md_files_and_subfolders_are_ignored(tmp_path: Path, store: Store) -> None:
    notes = tmp_path / "notes"
    _write(notes, "a.md", NOTE_A)
    _write(notes, "b.txt", NOTE_A)
    _write(notes / "sub", "c.md", NOTE_A)
    _write(notes, "D.MD", NOTE_B)
    summary = run_ingest(notes, store)
    assert summary.ignored == 2
    assert summary.notes_parsed == 2
    assert summary.exit_code == 0


@pytest.mark.req("REQ-2.5")
def test_parser_exception_skips_only_that_note(
    tmp_path: Path, store: Store, monkeypatch: pytest.MonkeyPatch
) -> None:
    notes = tmp_path / "notes"
    _write(notes, "a.md", NOTE_A)
    _write(notes, "boom.md", NOTE_B)
    real = ingest.parse_note

    def fake(name: str, data: bytes) -> object:
        if name == "boom.md":
            raise RuntimeError("kaput")
        return real(name, data)

    monkeypatch.setattr(ingest, "parse_note", fake)
    summary = run_ingest(notes, store)
    assert summary.notes_parsed == 1
    assert [(s.file, s.reason) for s in summary.skipped] == [("boom.md", "parse error: kaput")]


@pytest.mark.req("REQ-3.1", "REQ-2.3")
def test_note_without_attendees_resolves_from_later_note_in_batch(
    tmp_path: Path, store: Store
) -> None:
    notes = tmp_path / "notes"
    _write(notes, "0-no-attendees.md", NOTE_B.replace("2026-09-02", "2026-08-30"))
    _write(notes, "1-a.md", NOTE_A)
    summary = run_ingest(notes, store)
    owners = {i.task: i.display_owner() for i in store.all_items()}
    assert owners["y"] == "Sam Okafor"
    assert [w.code for w in summary.warnings] == [WarningCode.MISSING_ATTENDEES]
    assert store.roster() == {"Sam Okafor", "Priya Nair"}


@pytest.mark.req("REQ-3.1")
def test_roster_from_previous_run_is_used(tmp_path: Path, store: Store) -> None:
    _write(tmp_path / "one", "a.md", NOTE_A)
    run_ingest(tmp_path / "one", store)
    _write(tmp_path / "two", "b.md", NOTE_B)
    run_ingest(tmp_path / "two", store)
    assert {i.display_owner() for i in store.all_items()} == {"Sam Okafor"}


def _note(attendees: tuple[str, ...] = ("Anita Desai", "Rahul Mehta")) -> ParsedNote:
    return ParsedNote("n.md", "T", date(2026, 9, 18), attendees, (), ())


@pytest.mark.req("REQ-3.4")
def test_items_for_splits_two_owners_with_suffixed_line_text() -> None:
    raw = RawItem(12, "Anita & Rahul to agree on the API before launch", "- [ ] L", False)
    items, warnings = _items_for(raw, _note(), set())
    assert [i.owner.name for i in items] == ["Anita Desai", "Rahul Mehta"]
    assert [i.mention.line_text for i in items] == ["- [ ] L", "- [ ] L #1"]
    assert [w.code for w in warnings] == [WarningCode.UNPARSED_DUE]  # once per line


@pytest.mark.req("REQ-3.3")
def test_items_for_everyone_is_unassigned() -> None:
    raw = RawItem(3, "Everyone to review the prototype by Friday", "- [ ] x", False)
    items, warnings = _items_for(raw, _note(), set())
    assert [i.owner.status for i in items] == [OwnerStatus.UNASSIGNED]
    assert items[0].due == date(2026, 9, 25)
    assert items[0].task == "review the prototype"
    assert warnings == []


@pytest.mark.req("REQ-3.2")
def test_items_for_warns_ambiguous_and_not_in_roster() -> None:
    note = _note(("Priya Nair", "Priya Shah"))
    _, w1 = _items_for(RawItem(1, "Priya to x", "a", False), note, set())
    assert [(w.code, w.message) for w in w1] == [
        (WarningCode.AMBIGUOUS_OWNER, "'Priya' could be Priya Nair, Priya Shah")
    ]
    items, w2 = _items_for(RawItem(2, "Bob to y", "b", False), note, set())
    assert items[0].owner.name == "Bob"
    assert [(w.code, w.message) for w in w2] == [
        (WarningCode.OWNER_NOT_IN_ROSTER, "'Bob' is not a known attendee")
    ]
