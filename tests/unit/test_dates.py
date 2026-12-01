from __future__ import annotations

from datetime import date

import pytest

from actiontrack.dates import extract_due, parse_date_expr, parse_meeting_date

# REQ-4.7 acceptance table, verbatim. Phrase is the task tail including the marker.
REQ_4_7 = [
    (date(2026, 9, 1), "by Friday", date(2026, 9, 4)),
    (date(2026, 9, 3), "by Monday", date(2026, 9, 7)),
    (date(2026, 9, 3), "by end of next week", date(2026, 9, 11)),
    (date(2026, 9, 14), "by Wed 16 Sep", date(2026, 9, 16)),
    (date(2026, 9, 18), "by Mon", date(2026, 9, 21)),
    (date(2026, 9, 21), "by EOD tomorrow", date(2026, 9, 22)),
    (date(2026, 9, 30), "by Oct 3rd", date(2026, 10, 3)),
    (date(2026, 9, 30), "by mid-October", date(2026, 10, 15)),
    (date(2026, 9, 30), "results due 15 October", date(2026, 10, 15)),
    (date(2026, 10, 5), "by next Tuesday", date(2026, 10, 6)),
    (date(2026, 10, 8), "by EOD", date(2026, 10, 8)),
    (date(2026, 9, 29), "from 9 Oct", date(2026, 10, 9)),
    (date(2026, 9, 14), "by end of month", date(2026, 9, 30)),
]


@pytest.mark.req("REQ-4.7", "REQ-4.1", "REQ-4.2", "REQ-4.3")
@pytest.mark.parametrize(("meeting", "phrase", "expected"), REQ_4_7)
def test_req_4_7_acceptance_table(meeting: date, phrase: str, expected: date) -> None:
    result = extract_due(f"do the thing {phrase}", meeting)
    assert result.due == expected
    assert result.due_raw is None


@pytest.mark.req("REQ-4.7", "REQ-4.1")
def test_last_marker_wins_and_earlier_by_stays_in_task() -> None:
    result = extract_due("cut cloud costs by 10% — proposal by 2026-10-09", date(2026, 10, 2))
    assert result.due == date(2026, 10, 9)
    assert result.task == "cut cloud costs by 10% — proposal"


@pytest.mark.req("REQ-4.1")
def test_due_phrase_after_em_dash_is_removed_from_task() -> None:
    result = extract_due("send revised quote to Acme — by Friday", date(2026, 9, 8))
    assert result.task == "send revised quote to Acme"
    assert result.due == date(2026, 9, 11)


@pytest.mark.req("REQ-1.4")
@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("2026-09-01", date(2026, 9, 1)),
        ("9 September 2026", date(2026, 9, 9)),
        ("Monday, 14 September 2026", date(2026, 9, 14)),
        ("monday 14 sep 2026", date(2026, 9, 14)),
        ("  14 Sept 2026 ", date(2026, 9, 14)),
        (date(2026, 9, 16), date(2026, 9, 16)),
    ],
)
def test_parse_meeting_date_accepts_supported_forms(value: str | date, expected: date) -> None:
    assert parse_meeting_date(value) == expected


@pytest.mark.req("REQ-1.4", "REQ-2.1")
@pytest.mark.parametrize("value", ["sometime last week", "2026-02-30", "", "31 September 2026"])
def test_parse_meeting_date_rejects_invalid(value: str) -> None:
    assert parse_meeting_date(value) is None


@pytest.mark.req("REQ-4.2")
def test_weekday_on_same_weekday_is_next_week() -> None:
    assert parse_date_expr("Friday", date(2026, 9, 18)) == date(2026, 9, 25)


@pytest.mark.req("REQ-4.2")
@pytest.mark.parametrize(
    ("expr", "expected"),
    [
        ("tomorrow", date(2026, 9, 2)),
        ("eod", date(2026, 9, 1)),
        ("EOD tomorrow", date(2026, 9, 2)),
        ("tues", date(2026, 9, 8)),
        ("thurs", date(2026, 9, 3)),
        ("next sat", date(2026, 9, 5)),
        ("end of the month", date(2026, 9, 30)),
        ("mid october", date(2026, 10, 15)),
        ("end of next week", date(2026, 9, 11)),
    ],
)
def test_relative_forms(expr: str, expected: date) -> None:
    assert parse_date_expr(expr, date(2026, 9, 1)) == expected


@pytest.mark.req("REQ-4.4")
def test_year_rollover_for_absolute_date() -> None:
    assert parse_date_expr("5 Jan", date(2026, 12, 20)) == date(2027, 1, 5)


@pytest.mark.req("REQ-4.4")
def test_mid_month_already_past_rolls_to_next_year() -> None:
    assert parse_date_expr("mid-October", date(2026, 10, 20)) == date(2027, 10, 15)


@pytest.mark.req("REQ-4.2")
def test_end_of_named_month() -> None:
    assert parse_date_expr("end of October", date(2026, 9, 30)) == date(2026, 10, 31)
    assert parse_date_expr("end of September", date(2026, 9, 30)) == date(2026, 9, 30)
    assert parse_date_expr("end of Feb", date(2026, 9, 30)) == date(2027, 2, 28)


@pytest.mark.req("REQ-4.3")
@pytest.mark.parametrize(
    ("expr", "expected"),
    [
        ("2026-10-09", date(2026, 10, 9)),
        ("10 Sep", date(2026, 9, 10)),
        ("15 October", date(2026, 10, 15)),
        ("Oct 3rd", date(2026, 10, 3)),
        ("Wed 16 Sep", date(2026, 9, 16)),
        ("Saturday 10 Oct", date(2026, 10, 10)),
        ("Saturday, 10 Oct.", date(2026, 10, 10)),
        ("1st October 2027", date(2027, 10, 1)),
        ("October 2, 2027", date(2027, 10, 2)),
    ],
)
def test_absolute_forms(expr: str, expected: date) -> None:
    assert parse_date_expr(expr, date(2026, 9, 1)) == expected


@pytest.mark.req("REQ-4.3")
@pytest.mark.parametrize("expr", ["31 sep", "2026-13-01", "cutover", "the next review", "10%", ""])
def test_unparseable_expressions_return_none(expr: str) -> None:
    assert parse_date_expr(expr, date(2026, 9, 1)) is None


@pytest.mark.req("REQ-4.5")
def test_unparsed_before_phrase_sets_due_raw_and_keeps_task() -> None:
    result = extract_due("freeze deploys before cutover", date(2026, 9, 29))
    assert result.due is None
    assert result.due_raw == "before cutover"
    assert result.task == "freeze deploys before cutover"


@pytest.mark.req("REQ-4.5")
def test_unparsed_before_the_next_review() -> None:
    result = extract_due("review the prototype before the next review", date(2026, 9, 18))
    assert result.due is None
    assert result.due_raw == "before the next review"


@pytest.mark.req("REQ-4.5")
def test_from_marker_is_not_a_warning_marker() -> None:
    result = extract_due("collect beta feedback from Acme", date(2026, 9, 1))
    assert result == extract_due("collect beta feedback from Acme", date(2026, 9, 1))
    assert result.due is None
    assert result.due_raw is None
    assert result.task == "collect beta feedback from Acme"


@pytest.mark.req("REQ-4.6")
def test_for_month_without_marker_stays_task_text() -> None:
    text = "schedule the quarterly business review for November"
    result = extract_due(text, date(2026, 10, 14))
    assert (result.task, result.due, result.due_raw) == (text, None, None)


@pytest.mark.req("REQ-4.1")
def test_on_marker_inside_task_is_ignored_when_later_marker_parses() -> None:
    result = extract_due("audit colour contrast on the dashboard by Mon", date(2026, 9, 18))
    assert result.due == date(2026, 9, 21)
    assert result.task == "audit colour contrast on the dashboard"


@pytest.mark.req("REQ-4.1")
def test_marker_must_be_whole_word() -> None:
    result = extract_due("update the standby runbook", date(2026, 9, 1))
    assert result.due is None
    assert result.due_raw is None


@pytest.mark.req("REQ-4.1")
def test_trailing_period_and_ordinal_are_tolerated() -> None:
    result = extract_due("ship it by Oct 3rd.", date(2026, 9, 30))
    assert result.due == date(2026, 10, 3)
    assert result.task == "ship it"
