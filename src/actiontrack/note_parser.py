"""One note file's bytes → ParsedNote or SkippedNote (specs/note_parser/spec.md).

Pure: takes bytes, never reads disk. Owners and due dates are resolved later by ingest.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Any

import yaml

from actiontrack.dates import parse_meeting_date
from actiontrack.models import ParsedNote, RawItem, SkippedNote, Warning_, WarningCode

CHECKBOX_RE = re.compile(r"^\s*[-*+]\s+\[(?P<m>[ xX])\]\s+(?P<text>\S.*?)\s*$")
FENCE_RE = re.compile(r"^(?P<f>```|~~~)")
ACTION_RE = re.compile(r"^\s*ACTION:\s*\S")
TABLE_SEP_RE = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)*\|?\s*$")
_MEETING_RE = re.compile(r"^#\s+Meeting:\s*(?P<v>.*?)\s*$", re.IGNORECASE)
_H1_RE = re.compile(r"^#\s+(?P<v>.*?)\s*$")
_DATE_RE = re.compile(r"^Date:\s*(?P<v>.*?)\s*$", re.IGNORECASE)
_ATTENDEES_RE = re.compile(r"^Attendees:\s*(?P<v>.*?)\s*$", re.IGNORECASE)
_TASK_HEADERS = frozenset({"owner", "action", "task"})


class _Skip(Exception):
    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


@dataclass
class _Header:
    title: str = ""
    date_value: str | date | None = None
    attendees: list[str] = field(default_factory=list)
    body_start: int = 0  # 0-based index of the first body line


def _decode(data: bytes) -> list[str]:
    if not data.strip():
        raise _Skip("empty file")
    if b"\x00" in data:
        raise _Skip("binary content")
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise _Skip("not valid UTF-8") from exc
    if not text.strip():
        raise _Skip("empty file")
    return text.splitlines()


def _clean_attendees(values: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for raw in values:
        name = " ".join(str(raw).split())
        if name and name.casefold() not in seen:
            seen.add(name.casefold())
            out.append(name)
    return out


def _split_names(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return _clean_attendees([str(v) for v in value if v is not None])
    return _clean_attendees(str(value).split(","))


def _parse_frontmatter(lines: list[str]) -> _Header:
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration as exc:
        raise _Skip("invalid frontmatter") from exc
    try:
        data = yaml.safe_load("\n".join(lines[1:end]))
    except yaml.YAMLError as exc:
        raise _Skip("invalid frontmatter") from exc
    if not isinstance(data, dict):
        raise _Skip("invalid frontmatter")
    fields = {str(k).casefold(): v for k, v in data.items()}
    raw_date = fields.get("date")
    date_value: str | date | None
    if isinstance(raw_date, datetime):
        date_value = raw_date.date()
    elif isinstance(raw_date, date):
        date_value = raw_date
    elif raw_date is None:
        date_value = None
    else:
        date_value = str(raw_date)
    title = fields.get("title")
    return _Header(
        title="" if title is None else str(title).strip(),
        date_value=date_value,
        attendees=_split_names(fields.get("attendees")),
        body_start=end + 1,
    )


def _parse_line_header(lines: list[str]) -> _Header:
    header = _Header()
    meeting_title: str | None = None
    h1_title: str | None = None
    has_date = False
    for idx, line in enumerate(lines):
        if line.startswith("## ") or CHECKBOX_RE.match(line):
            break
        if (m := _MEETING_RE.match(line)) and meeting_title is None:
            meeting_title = m["v"]
        elif (m := _H1_RE.match(line)) and h1_title is None:
            h1_title = m["v"]
        elif (m := _DATE_RE.match(line)) and not has_date:
            has_date = True
            header.date_value = m["v"] or None
        elif m := _ATTENDEES_RE.match(line):
            header.attendees = _split_names(m["v"])
        else:
            continue
        header.body_start = idx + 1  # body starts after the last header field line
    if not has_date:
        raise _Skip("no header")
    header.title = meeting_title if meeting_title is not None else (h1_title or "")
    return header


def _cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _scan_body(
    file_name: str, lines: list[str], start: int
) -> tuple[list[RawItem], list[Warning_]]:
    items: list[RawItem] = []
    warnings: list[Warning_] = []
    fence: str | None = None
    in_comment = False
    table_is_tasks: bool | None = None  # None = not inside a table

    for idx in range(start, len(lines)):
        line = lines[idx]
        lineno = idx + 1
        stripped = line.strip()

        if fence is not None:
            if stripped.startswith(fence):
                fence = None
            continue
        if in_comment:
            if "-->" in line:
                in_comment = False
            continue
        if m := FENCE_RE.match(stripped):
            fence = m["f"]
            table_is_tasks = None
            continue
        if "<!--" in line:
            if "-->" not in line[line.index("<!--") + 4 :]:
                in_comment = True
            continue
        if stripped.startswith(">"):
            table_is_tasks = None
            continue

        if stripped.startswith("|"):
            if table_is_tasks is None:
                nxt = lines[idx + 1] if idx + 1 < len(lines) else ""
                if TABLE_SEP_RE.match(nxt) and "|" in nxt:
                    headers = {c.casefold() for c in _cells(line)}
                    table_is_tasks = bool(headers & _TASK_HEADERS)
                else:
                    table_is_tasks = False
                continue
            if TABLE_SEP_RE.match(line):
                continue
            if table_is_tasks:
                warnings.append(
                    Warning_(
                        file_name,
                        lineno,
                        WarningCode.TABLE_ROW_TASK,
                        "table row looks like a task but is not tracked (use a checkbox)",
                    )
                )
            continue
        table_is_tasks = None

        if m := CHECKBOX_RE.match(line):
            items.append(RawItem(lineno, m["text"], line, m["m"] in "xX"))
        elif ACTION_RE.match(line):
            warnings.append(
                Warning_(
                    file_name,
                    lineno,
                    WarningCode.ACTION_LINE,
                    "ACTION: line looks like a task but is not tracked (use a checkbox)",
                )
            )
    return items, warnings


def _parse(file_name: str, data: bytes) -> ParsedNote:
    lines = _decode(data)
    has_frontmatter = bool(lines) and lines[0].strip() == "---"
    header = _parse_frontmatter(lines) if has_frontmatter else _parse_line_header(lines)
    if header.date_value is None or header.date_value == "":
        raise _Skip("missing meeting date")
    meeting_date = parse_meeting_date(header.date_value)
    if meeting_date is None:
        raise _Skip(f"unparseable meeting date: '{header.date_value}'")

    warnings: list[Warning_] = []
    if not header.attendees:
        warnings.append(
            Warning_(
                file_name,
                None,
                WarningCode.MISSING_ATTENDEES,
                "note has no attendees; owners resolve against the roster only",
            )
        )
    items, body_warnings = _scan_body(file_name, lines, header.body_start)
    return ParsedNote(
        file=file_name,
        title=header.title,
        meeting_date=meeting_date,
        attendees=tuple(header.attendees),
        items=tuple(items),
        warnings=tuple(warnings + body_warnings),
    )


def parse_note(file_name: str, data: bytes) -> ParsedNote | SkippedNote:
    """Parse one note. Content problems yield SkippedNote; other errors propagate (REQ-2.5)."""
    try:
        return _parse(file_name, data)
    except _Skip as skip:
        return SkippedNote(file_name, skip.reason)
