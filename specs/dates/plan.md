# Plan — dates

Spec: [spec.md](spec.md) · Build order: **2 of 9** · Depends on: models · Status: Draft

## Goal
A deterministic, pure date module that reads meeting dates and pulls due phrases out of task text.
It uses no clock and no third-party date library.

## Files
| File | Action |
|---|---|
| `src/actiontrack/dates.py` | create |
| `tests/unit/test_dates.py` | create |

## Internal design
- Module-level lookup tables: `WEEKDAYS: dict[str, int]`, `MONTHS: dict[str, int]`.
- A precompiled regex per form in D-2. `parse_date_expr` tries them in table order and returns the first full match.
- Helper functions:
  - `_next_weekday(anchor, wd)`
  - `_first_on_or_after(anchor, month, day)` (D-3)
  - `_last_day(year, month)`
  - `_month_on_or_after(anchor, month)`
- `MARKER_RE = re.compile(r"\b(by|on|due|before|from)\b", re.I)`. `extract_due` iterates `reversed(list(MARKER_RE.finditer(text)))`.

## Steps (test-first)
1. **D1** Write `test_dates.py` with every REQ-4.7 row and every spec test case, all failing.
2. **D2** Vocabulary tables and `parse_meeting_date` (D-1). Meeting-date tests pass.
3. **D3** `parse_date_expr` absolute forms: ISO, `day month [year]`, `month day [year]`, year inference (D-3).
4. **D4** Relative forms: weekday/next, tomorrow, eod, eod tomorrow, end of next week, end of month, end of `<month>`, mid-`<month>`.
5. **D5** `extract_due` (D-4): last-marker-wins, task trimming, `due_raw` only for by/due/before.
6. **D6** Edge tests: same-weekday anchor, year rollover, invalid day (`31 sep`), ordinal stripping, trailing period.

## REQ coverage
REQ-1.4 (D-1) · REQ-4.1, 4.5, 4.6 (D-4) · REQ-4.2, 4.3 (D-2) · REQ-4.4 (D-3) · REQ-4.7 (the test table).

## Done when
- All REQ-4.7 rows pass verbatim. The spec test list passes.
- The module imports only `re`, `calendar`, `datetime` and models.
- mypy strict and ruff are clean. Branch coverage is ≥ 95% for `dates.py`.

## Risks / notes
- **`on` false positives**: "audit colour contrast on the dashboard by Mon" is fine because the last marker wins and the remainder must parse in full.
- **Short words as weekdays**: `sat` and `sun` could be misread. That only matters if the whole remainder is the bare word, which is acceptable.
- **Ordering**: keep the forms table ordered so `eod tomorrow` is tried before `eod`.
