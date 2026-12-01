"""Deterministic date parsing: meeting dates and due phrases (specs/dates/spec.md).

Pure module: no I/O, no clock access, no third-party date library.
"""

from __future__ import annotations

import calendar
import re
from collections.abc import Callable
from datetime import date, timedelta

from actiontrack.models import DueResult

WEEKDAYS: dict[str, int] = {
    "monday": 0,
    "mon": 0,
    "tuesday": 1,
    "tue": 1,
    "tues": 1,
    "wednesday": 2,
    "wed": 2,
    "thursday": 3,
    "thu": 3,
    "thur": 3,
    "thurs": 3,
    "friday": 4,
    "fri": 4,
    "saturday": 5,
    "sat": 5,
    "sunday": 6,
    "sun": 6,
}

MONTHS: dict[str, int] = {}
for _num, _name in enumerate(calendar.month_name):
    if _num:
        MONTHS[_name.lower()] = _num
        MONTHS[_name.lower()[:3]] = _num
MONTHS["sept"] = 9

_WD = "(?:" + "|".join(sorted(WEEKDAYS, key=len, reverse=True)) + ")"
_MON = "(?:" + "|".join(sorted(MONTHS, key=len, reverse=True)) + ")"

MARKER_RE = re.compile(r"\b(by|on|due|before|from)\b", re.IGNORECASE)
_WARN_MARKERS = frozenset({"by", "due", "before"})

_ISO_RE = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
_MEETING_LONG_RE = re.compile(
    rf"(?:{_WD},?\s+)?(\d{{1,2}})(?:st|nd|rd|th)?\s+({_MON})\.?,?\s+(\d{{4}})", re.IGNORECASE
)
_ORDINAL_RE = re.compile(r"\b(\d{1,2})(?:st|nd|rd|th)\b")

_TRAILING_STRIP = " \t.,"
_LEADING_STRIP = " \t—–-,:"
_TASK_TRAIL_STRIP = " \t,—–-:"


def _safe_date(year: int, month: int, day: int) -> date | None:
    try:
        return date(year, month, day)
    except ValueError:
        return None


def _last_day(year: int, month: int) -> date:
    return date(year, month, calendar.monthrange(year, month)[1])


def _next_weekday(anchor: date, weekday: int) -> date:
    return anchor + timedelta(days=((weekday - anchor.weekday() - 1) % 7) + 1)


def _first_on_or_after(anchor: date, month: int, day: int) -> date | None:
    """D-3: year omitted → this year's date if ≥ anchor, else next year's."""
    this_year = _safe_date(anchor.year, month, day)
    if this_year is not None and this_year >= anchor:
        return this_year
    next_year = _safe_date(anchor.year + 1, month, day)
    if this_year is None and next_year is None:
        return None
    return next_year


def _month_on_or_after(anchor: date, month: int) -> int:
    """Year of the first occurrence of `month` on/after the anchor's month."""
    return anchor.year if month >= anchor.month else anchor.year + 1


def parse_meeting_date(value: str | date) -> date | None:
    """D-1: parse a note header date (REQ-1.4)."""
    if isinstance(value, date):
        return value
    text = " ".join(value.split())
    if m := _ISO_RE.fullmatch(text):
        return _safe_date(int(m[1]), int(m[2]), int(m[3]))
    if m := _MEETING_LONG_RE.fullmatch(text):
        return _safe_date(int(m[3]), MONTHS[m[2].lower()], int(m[1]))
    return None


def _normalize_expr(expr: str) -> str:
    text = expr.lower().strip().rstrip(_TRAILING_STRIP)
    text = " ".join(text.split())
    return _ORDINAL_RE.sub(r"\1", text)


_Form = tuple[re.Pattern[str], Callable[[re.Match[str], date], date | None]]


def _abs_day_month(m: re.Match[str], anchor: date) -> date | None:
    day, month, year = int(m["d"]), MONTHS[m["m"]], m["y"]
    if year:
        return _safe_date(int(year), month, day)
    return _first_on_or_after(anchor, month, day)


def _end_of_next_week(_m: re.Match[str], anchor: date) -> date:
    monday = anchor - timedelta(days=anchor.weekday())
    return monday + timedelta(days=7 + 4)


def _end_of_named_month(m: re.Match[str], anchor: date) -> date:
    month = MONTHS[m["m"]]
    return _last_day(_month_on_or_after(anchor, month), month)


# Ordered: `eod tomorrow` before `eod`; specific phrases before generic absolute forms.
_FORMS: list[_Form] = [
    (
        re.compile(r"(\d{4})-(\d{2})-(\d{2})"),
        lambda m, a: _safe_date(int(m[1]), int(m[2]), int(m[3])),
    ),
    (re.compile(r"eod tomorrow"), lambda m, a: a + timedelta(days=1)),
    (re.compile(r"tomorrow"), lambda m, a: a + timedelta(days=1)),
    (re.compile(r"eod"), lambda m, a: a),
    (re.compile(rf"(?:next )?(?P<w>{_WD})"), lambda m, a: _next_weekday(a, WEEKDAYS[m["w"]])),
    (re.compile(r"end of next week"), _end_of_next_week),
    (re.compile(r"end of (?:the )?month"), lambda m, a: _last_day(a.year, a.month)),
    (re.compile(rf"end of (?P<m>{_MON})"), _end_of_named_month),
    (
        re.compile(rf"mid[- ](?P<m>{_MON})"),
        lambda m, a: _first_on_or_after(a, MONTHS[m["m"]], 15),
    ),
    (
        re.compile(rf"(?:{_WD},? )?(?P<d>\d{{1,2}}) (?P<m>{_MON})\.?(?:,? (?P<y>\d{{4}}))?"),
        _abs_day_month,
    ),
    (
        re.compile(rf"(?P<m>{_MON})\.? (?P<d>\d{{1,2}})(?:,? (?P<y>\d{{4}}))?"),
        _abs_day_month,
    ),
]


def parse_date_expr(expr: str, anchor: date) -> date | None:
    """D-2: parse a due expression relative to the meeting date (REQ-4.2–4.4)."""
    text = _normalize_expr(expr)
    if not text:
        return None
    for pattern, build in _FORMS:
        if m := pattern.fullmatch(text):
            return build(m, anchor)
    return None


def extract_due(text: str, anchor: date) -> DueResult:
    """D-4: find the due phrase at the last parseable marker (REQ-4.1, 4.5, 4.6)."""
    markers = list(MARKER_RE.finditer(text))
    for m in reversed(markers):
        remainder = text[m.end() :].lstrip(_LEADING_STRIP).rstrip(" \t.")
        due = parse_date_expr(remainder, anchor)
        if due is not None:
            task = text[: m.start()].rstrip(_TASK_TRAIL_STRIP)
            return DueResult(task=task, due=due, due_raw=None)
    due_raw: str | None = None
    for m in reversed(markers):
        if m[1].lower() in _WARN_MARKERS:
            due_raw = text[m.start() :].strip()
            break
    return DueResult(task=text, due=None, due_raw=due_raw)
