# Spec — dates (`src/actiontrack/dates.py`)

Status: Draft · Implements: REQ-1.4, REQ-4.1–4.7 · Pure module (no I/O, no clock access)

## Public interface
```python
def parse_meeting_date(value: str | date) -> date | None
def parse_date_expr(expr: str, anchor: date) -> date | None
def extract_due(text: str, anchor: date) -> DueResult        # models.DueResult
```

## Vocabulary (case-insensitive)
- Weekdays: `monday|mon`, `tuesday|tue|tues`, `wednesday|wed`, `thursday|thu|thur|thurs`,
  `friday|fri`, `saturday|sat`, `sunday|sun`.
- Months: full names, 3-letter abbreviations, and `sept`.
- Ordinal suffixes `st|nd|rd|th` are allowed after a day number.
- Markers: `by`, `on`, `due`, `before`, `from` (whole words only).

## D-1 `parse_meeting_date` (REQ-1.4)
- A `date` (from YAML frontmatter) is returned unchanged.
- Strings are stripped, then matched in full against:
  - `YYYY-MM-DD`
  - `[<weekday>[,]] <day>[ord] <month> <yyyy>`, e.g. `9 September 2026`, `Monday, 14 September 2026`
- An invalid calendar date (e.g. `2026-02-30`) or anything else → `None`.
- The weekday, when present, is not cross-checked against the date.

## D-2 `parse_date_expr(expr, anchor=M)` (REQ-4.2–4.4)
The expression is lower-cased, has trailing `.`/`,` removed, whitespace collapsed and ordinal
suffixes stripped. It must match one form **in full**. Otherwise → `None`.

| Form | Result |
|---|---|
| `YYYY-MM-DD` | that date |
| `tomorrow` | M + 1 |
| `eod` | M |
| `eod tomorrow` | M + 1 |
| `<weekday>` / `next <weekday>` | first such weekday strictly after M: `M + ((wd − M.wd − 1) mod 7) + 1` |
| `end of next week` | Friday of the Mon–Sun week after M's week |
| `end of month` / `end of the month` | last day of M's month |
| `end of <month>` | last day of the first occurrence of that month on/after M's month |
| `mid-<month>` / `mid <month>` | the 15th of that month, year per D-3 |
| `[<weekday>[,]] <day> <month> [<yyyy>]` | e.g. `10 sep`, `15 october`, `wed 16 sep`, `saturday 10 oct` |
| `<month> <day>[,] [<yyyy>]` | e.g. `oct 3` (from `Oct 3rd`) |

- D-3 Year omitted → `date(M.year, m, d)` if that is ≥ M, else the same day in `M.year + 1` (REQ-4.4).
- An impossible day (e.g. `31 sep`) → `None`.
- A weekday prefix on an absolute date is ignored (not validated).

## D-4 `extract_due(text, anchor)` (REQ-4.1, 4.5, 4.6)
Input `text` is the task part of an item (owner already removed by `owners`).
1. Find all marker occurrences (whole word, case-insensitive) from the **last** to the first.
2. For each marker, take the remainder after it, strip leading ` —–-,:` and trailing whitespace/`.`,
   and call `parse_date_expr`. The first one that parses wins:
   `task = text[:marker_start]` with trailing ` ,—–-:` trimmed; `due = parsed`; `due_raw = None`.
3. If none parse: `due = None`, `task = text` (unchanged). If a `by`, `due` or `before` marker
   exists, `due_raw` = text from the **last** such marker to the end (e.g. `before cutover`), else `None`.
   The caller (ingest) emits `UNPARSED_DUE` when `due_raw` is set.
4. Text without any marker (e.g. `for November`) → no due, task unchanged.

## Tests (`tests/unit/test_dates.py`)
- Every row of the REQ-4.7 table, verbatim, as a parametrized test (task text asserted where given).
- `parse_meeting_date`: `2026-09-01`, `9 September 2026`, `Monday, 14 September 2026`,
  `date(2026,9,16)` → parsed. `sometime last week`, `2026-02-30`, `""` → None.
- Weekday on the same weekday as M: M = Fri 2026-09-18, `Friday` → 2026-09-25.
- Year rollover: M = 2026-12-20, `5 Jan` → 2027-01-05. `mid-October` with M = 2026-10-20 → 2027-10-15.
- `end of October` with M = 2026-09-30 → 2026-10-31.
- `before cutover` → due None, due_raw `before cutover`, task unchanged.
- `collect beta feedback from Acme` → no due, no due_raw (`from` is not a warning marker).
- `Sam to cut cloud costs by 10% — proposal by 2026-10-09` task part → due 2026-10-09, task `cut cloud costs by 10% — proposal`.
- `send revised quote to Acme — by Friday` → task `send revised quote to Acme`.
- `schedule the quarterly business review for November` → no due, no due_raw.
