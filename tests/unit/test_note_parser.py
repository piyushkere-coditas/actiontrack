from __future__ import annotations

from datetime import date

import pytest

from actiontrack.models import ParsedNote, SkippedNote, WarningCode
from actiontrack.note_parser import parse_note
from tests.conftest import FIXTURES


def _fixture(name: str) -> ParsedNote | SkippedNote:
    return parse_note(name, (FIXTURES / name).read_bytes())


def _parsed(name: str) -> ParsedNote:
    note = _fixture(name)
    assert isinstance(note, ParsedNote), note
    return note


def _synthetic(text: str, name: str = "x.md") -> ParsedNote | SkippedNote:
    return parse_note(name, text.encode("utf-8"))


@pytest.mark.req("REQ-2.1")
@pytest.mark.parametrize(
    ("name", "reason"),
    [
        ("2026-09-09-notes-final-v2.md", "empty file"),
        ("scratch.md", "binary content"),
        ("untitled.md", "no header"),
        ("2026-10-03-sales-pipeline.md", "unparseable meeting date: 'sometime last week'"),
    ],
)
def test_fixture_skip_reasons(name: str, reason: str) -> None:
    assert _fixture(name) == SkippedNote(name, reason)


@pytest.mark.req("REQ-2.1")
def test_invalid_utf8_is_skipped() -> None:
    assert parse_note("x.md", b"# Meeting: x\nDate: 2026-09-01\n\xc3\x28") == SkippedNote(
        "x.md", "not valid UTF-8"
    )


@pytest.mark.req("REQ-2.1")
def test_whitespace_only_is_empty() -> None:
    assert parse_note("x.md", b"  \r\n\n ") == SkippedNote("x.md", "empty file")


@pytest.mark.req("REQ-2.1")
def test_missing_date_value() -> None:
    note = _synthetic("# Meeting: x\nDate:\nAttendees: A B\n- [ ] A to do x\n")
    assert note == SkippedNote("x.md", "missing meeting date")


@pytest.mark.req("REQ-2.1")
def test_date_after_first_section_means_no_header() -> None:
    note = _synthetic("# Meeting: x\n## Notes\nDate: 2026-09-01\n")
    assert note == SkippedNote("x.md", "no header")


@pytest.mark.req("REQ-1.1")
def test_line_header_fields() -> None:
    note = _parsed("2026-09-01-quote-portal-kickoff.md")
    assert note.title == "Quote portal kickoff"
    assert note.meeting_date == date(2026, 9, 1)
    assert note.attendees == ("Priya Nair", "Rahul Mehta", "Anita Desai", "Sam Okafor")
    assert len(note.items) == 4
    assert note.items[0].line == 9
    assert note.items[0].text == "Priya to send the revised quote to Acme by Friday"
    assert note.warnings == ()


@pytest.mark.req("REQ-1.1")
def test_first_h1_is_title_fallback_and_attendees_deduplicated() -> None:
    note = _synthetic("# Weekly\nDate: 2026-09-01\nAttendees: A B, , A B, C D\n- [ ] x\n")
    assert isinstance(note, ParsedNote)
    assert note.title == "Weekly"
    assert note.attendees == ("A B", "C D")


@pytest.mark.req("REQ-1.2")
def test_frontmatter_header() -> None:
    note = _parsed("2026-09-16-standup.md")
    assert note.title == "Team standup"
    assert note.meeting_date == date(2026, 9, 16)
    assert note.attendees == ("Anita Desai", "Lena Fischer", "Meera Iyer")
    assert len(note.items) == 2
    assert note.items[0].line == 11


@pytest.mark.req("REQ-1.2")
def test_frontmatter_attendees_as_string_and_case_insensitive_keys() -> None:
    note = _synthetic(
        "---\nTitle: T\nDATE: '9 September 2026'\nattendees: A B, C D\n---\n- [ ] x\n"
    )
    assert isinstance(note, ParsedNote)
    assert (note.title, note.meeting_date, note.attendees) == (
        "T",
        date(2026, 9, 9),
        ("A B", "C D"),
    )


@pytest.mark.req("REQ-1.2", "REQ-2.1")
@pytest.mark.parametrize(
    "text",
    ["---\ntitle: [unclosed\n---\n", "---\n- a\n- b\n---\n", "---\ntitle: x\ndate: 2026-09-01\n"],
)
def test_invalid_frontmatter(text: str) -> None:
    assert _synthetic(text) == SkippedNote("x.md", "invalid frontmatter")


@pytest.mark.req("REQ-1.3", "REQ-1.5", "REQ-1.6")
def test_crlf_upper_x_and_alternate_bullets() -> None:
    note = _parsed("2026-10-02-finance-sync.md")
    assert len(note.items) == 4
    assert note.items[0].checked is True
    assert [i.checked for i in note.items[1:]] == [False, False, False]
    assert all("\r" not in i.text and "\r" not in i.line_text for i in note.items)
    assert note.items[1].text.startswith("Sam to cut cloud costs by 10% — proposal")


@pytest.mark.req("REQ-1.3")
def test_bom_is_handled() -> None:
    note = parse_note("x.md", b"\xef\xbb\xbf# Meeting: x\nDate: 2026-09-01\n- [ ] A to do it\n")
    assert isinstance(note, ParsedNote)
    assert note.title == "x"


@pytest.mark.req("REQ-1.4")
@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("2026-09-09-qa-standup.md", date(2026, 9, 9)),
        ("2026-09-14-onboarding-flow-design.md", date(2026, 9, 14)),
    ],
)
def test_long_meeting_date_forms(name: str, expected: date) -> None:
    assert _parsed(name).meeting_date == expected


@pytest.mark.req("REQ-2.3")
def test_missing_attendees_warns_but_parses() -> None:
    note = _parsed("2026-09-23-standup.md")
    assert len(note.items) == 2
    assert [w.code for w in note.warnings] == [WarningCode.MISSING_ATTENDEES]
    assert note.warnings[0].line is None


@pytest.mark.req("REQ-1.7")
def test_blockquote_checkbox_ignored() -> None:
    note = _parsed("2026-09-21-incident-review.md")
    assert len(note.items) == 4
    assert not any(i.text.endswith("by Friday") and "Karan" in i.text for i in note.items)


@pytest.mark.req("REQ-1.7")
def test_fence_and_comment_ignored() -> None:
    note = _parsed("2026-10-09-security-review.md")
    assert len(note.items) == 4
    texts = " ".join(i.text for i in note.items)
    assert "remediate" not in texts
    assert "hardware tokens" not in texts
    assert note.items[3].checked is True


@pytest.mark.req("REQ-1.5", "REQ-1.8")
def test_offsite_items_and_non_item_warnings() -> None:
    note = _parsed("2026-09-30-q4-offsite.md")
    assert len(note.items) == 7
    assert any(i.text.startswith("Karan to validate") for i in note.items)
    codes = [(w.code, w.line) for w in note.warnings]
    assert codes == [(WarningCode.TABLE_ROW_TASK, 22), (WarningCode.ACTION_LINE, 24)]


@pytest.mark.req("REQ-1.7")
def test_unclosed_fence_ignores_rest() -> None:
    note = _synthetic(
        "# Meeting: x\nDate: 2026-09-01\n- [ ] A to a\n~~~\n- [ ] B to b\n```\n- [ ] C\n"
    )
    assert isinstance(note, ParsedNote)
    assert [i.text for i in note.items] == ["A to a"]


@pytest.mark.req("REQ-1.7")
def test_fence_closes_with_same_char() -> None:
    text = "# Meeting: x\nDate: 2026-09-01\n```\n- [ ] a\n```\n- [ ] b\n"
    note = _synthetic(text)
    assert isinstance(note, ParsedNote)
    assert [i.text for i in note.items] == ["b"]


@pytest.mark.req("REQ-1.7")
def test_multiline_comment_ignored() -> None:
    text = "# Meeting: x\nDate: 2026-09-01\n<!-- start\n- [ ] a\nend -->\n- [ ] b\n<!-- c --> \n"
    note = _synthetic(text)
    assert isinstance(note, ParsedNote)
    assert [i.text for i in note.items] == ["b"]


@pytest.mark.req("REQ-1.5")
def test_nested_checkbox_is_independent_item() -> None:
    text = "# Meeting: x\nDate: 2026-09-01\n- [ ] A to a\n    + [x] B to b\n"
    note = _synthetic(text)
    assert isinstance(note, ParsedNote)
    assert [(i.text, i.checked, i.line) for i in note.items] == [
        ("A to a", False, 3),
        ("B to b", True, 4),
    ]


@pytest.mark.req("REQ-1.8")
def test_table_without_task_headers_is_silent() -> None:
    text = (
        "# Meeting: x\nDate: 2026-09-01\nAttendees: A B\n"
        "| Metric | Value |\n|---|---|\n| MRR | 1 |\n"
    )
    note = _synthetic(text)
    assert isinstance(note, ParsedNote)
    assert note.items == ()
    assert [w.code for w in note.warnings] == []


@pytest.mark.req("REQ-2.1", "REQ-2.5")
def test_every_fixture_parses_or_skips_without_exception() -> None:
    results = [parse_note(p.name, p.read_bytes()) for p in sorted(FIXTURES.glob("*.md"))]
    assert len(results) == 35
    skipped = [r for r in results if isinstance(r, SkippedNote)]
    assert len(skipped) == 4
