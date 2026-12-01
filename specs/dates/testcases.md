# Test cases — dates

Module: `dates` · Spec: [spec.md](spec.md) · Plan: [plan.md](plan.md) · Today for all cases: not used (the module never reads the clock; see TC-DAT-043)
Implements: REQ-1.4, REQ-4.1–4.7

## Coverage map
| Item | Covered by |
|---|---|
| REQ-1.4 | TC-DAT-004 – TC-DAT-010 |
| REQ-4.1 | TC-DAT-002, TC-DAT-003, TC-DAT-031 – TC-DAT-035, TC-DAT-040, TC-DAT-041 |
| REQ-4.2 | TC-DAT-011 – TC-DAT-023 |
| REQ-4.3 | TC-DAT-024 – TC-DAT-027, TC-DAT-030 |
| REQ-4.4 | TC-DAT-026, TC-DAT-028, TC-DAT-029 |
| REQ-4.5 | TC-DAT-035 – TC-DAT-037, TC-DAT-042 |
| REQ-4.6 | TC-DAT-038, TC-DAT-039 |
| REQ-4.7 | TC-DAT-001 |
| Rule D-1 | TC-DAT-004 – TC-DAT-010 |
| Rule D-2 | TC-DAT-011 – TC-DAT-030 |
| Rule D-3 | TC-DAT-026, TC-DAT-028, TC-DAT-029 |
| Rule D-4 | TC-DAT-031 – TC-DAT-042 |
| §11 `2026-09-09-qa-standup.md` date form | TC-DAT-005 |
| §11 `2026-09-14-onboarding-flow-design.md` date form | TC-DAT-006 |
| §11 `2026-10-03-sales-pipeline.md` unparseable date | TC-DAT-008 |
| §11 `2026-10-02-finance-sync.md` "by 10% — proposal by …" | TC-DAT-031 |
| §11 `2026-09-29` / `2026-10-08` "from 9 Oct" | TC-DAT-033 |
| §11 `2026-09-18-design-review.md` "before the next review" | TC-DAT-036 |
| §11 `2026-10-14-acme-renewal-wrapup.md` "for November" | TC-DAT-038 |

## Summary
| Type | Count |  | Priority | Count |
|---|---|---|---|---|
| Flow | 3 | | P1 | 25 |
| Positive | 19 | | P2 | 15 |
| Boundary | 8 | | P3 | 3 |
| Negative | 5 | | | |
| Edge | 7 | | | |
| Idempotency | 1 | | | |

## Area: Acceptance and business flows

### TC-DAT-001: Every REQ-4.7 acceptance example resolves to the documented due date
- **REQ:** REQ-4.7, REQ-4.2, REQ-4.3, REQ-4.1
- **Rule:** D-2, D-4
- **Type:** Flow
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** one row per REQ-4.7 example; task text = `do the thing <phrase>`
  | Meeting | Phrase | Expected due |
  |---|---|---|
  | 2026-09-01 | by Friday | 2026-09-04 |
  | 2026-09-03 | by Monday | 2026-09-07 |
  | 2026-09-03 | by end of next week | 2026-09-11 |
  | 2026-09-14 | by Wed 16 Sep | 2026-09-16 |
  | 2026-09-18 | by Mon | 2026-09-21 |
  | 2026-09-21 | by EOD tomorrow | 2026-09-22 |
  | 2026-09-30 | by Oct 3rd | 2026-10-03 |
  | 2026-09-30 | by mid-October | 2026-10-15 |
  | 2026-09-30 | results due 15 October | 2026-10-15 |
  | 2026-10-02 | by 10% — proposal by 2026-10-09 | 2026-10-09 |
  | 2026-10-05 | by next Tuesday | 2026-10-06 |
  | 2026-10-08 | by EOD | 2026-10-08 |
  | 2026-09-29 | from 9 Oct | 2026-10-09 |
  | 2026-09-14 | by end of month | 2026-09-30 |
- **Steps:**
  1. For each row call `extract_due("do the thing <phrase>", <meeting>)`.
- **Expected:** due equals the Expected due column for every row; due_raw is None for every row.
- **Automation:** tests/unit/test_dates.py::test_req_4_7_acceptance_examples
- **Status:** Ready

### TC-DAT-002: All due dates in a real note resolve against that note's meeting date
- **REQ:** REQ-4.1, REQ-4.2, REQ-4.3, REQ-4.5
- **Rule:** D-4
- **Type:** Flow
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** Fixture `tests/fixtures/notes/2026-09-03-billing-migration-sync.md` (meeting 2026-09-03, Thu)
- **Test data:** task parts after owner split (owners.split_owner), lines 9–12
  | Line | Task part | Expected due | Expected due_raw | Expected task |
  |---|---|---|---|---|
  | 9 | export last quarter invoices by 10 Sep | 2026-09-10 | None | export last quarter invoices |
  | 10 | review the schema mapping doc by Monday | 2026-09-07 | None | review the schema mapping doc |
  | 11 | draft the test plan for invoice rounding by end of next week | 2026-09-11 | None | draft the test plan for invoice rounding |
  | 12 | snapshot the production DB before cutover | None | before cutover | snapshot the production DB before cutover |
- **Steps:**
  1. Read the fixture, take each checkbox line, split the owner with `owners.split_owner`.
  2. Call `extract_due(task_part, date(2026, 9, 3))` for each.
- **Expected:** each row matches the table exactly.
- **Automation:** tests/integration/test_dates_fixtures.py::test_billing_sync_note_due_dates
- **Status:** Ready

### TC-DAT-003: Long multi-section note (Q4 offsite) resolves every due phrase correctly
- **REQ:** REQ-4.1, REQ-4.2, REQ-4.3, REQ-4.6
- **Rule:** D-2, D-4
- **Type:** Flow
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** Fixture `tests/fixtures/notes/2026-09-30-q4-offsite.md` (meeting 2026-09-30, Wed)
- **Test data:**
  | Line | Task part | Expected due | Expected task |
  |---|---|---|---|
  | 9 | finalise the Q4 sales targets by Oct 3rd | 2026-10-03 | finalise the Q4 sales targets |
  | 10 | validate targets against the budget by Oct 5th | 2026-10-05 | validate targets against the budget |
  | 11 | run the customer survey, results due 15 October | 2026-10-15 | run the customer survey, results |
  | 12 | propose the on-call rotation by mid-October | 2026-10-15 | propose the on-call rotation |
  | 16 | own the hiring plan for the two QA roles | None | own the hiring plan for the two QA roles |
  | 17 | prepare the architecture overview by Friday | 2026-10-02 | prepare the architecture overview |
  | 18 | submit their Q4 goals by 7 Oct | 2026-10-07 | submit their Q4 goals |
- **Steps:**
  1. For each line, split the owner, then call `extract_due(task_part, date(2026, 9, 30))`.
- **Expected:** each row matches the table; due_raw is None on every row.
- **Automation:** tests/integration/test_dates_fixtures.py::test_offsite_note_due_dates
- **Status:** Ready

## Area: Meeting date parsing

### TC-DAT-004: ISO meeting date is parsed
- **REQ:** REQ-1.4
- **Rule:** D-1
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `"2026-09-01"`, `"  2026-09-01  "`
- **Steps:**
  1. Call `parse_meeting_date` with each value.
- **Expected:** both return date(2026, 9, 1).
- **Automation:** tests/unit/test_dates.py::test_meeting_date_iso
- **Status:** Ready

### TC-DAT-005: Long-form meeting date "9 September 2026" is parsed
- **REQ:** REQ-1.4
- **Rule:** D-1
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `"9 September 2026"` (header of `2026-09-09-qa-standup.md`)
- **Steps:**
  1. Call `parse_meeting_date("9 September 2026")`.
- **Expected:** date(2026, 9, 9).
- **Automation:** tests/unit/test_dates.py::test_meeting_date_day_month_year
- **Status:** Ready

### TC-DAT-006: Meeting date with weekday prefix is parsed
- **REQ:** REQ-1.4
- **Rule:** D-1
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `"Monday, 14 September 2026"` (header of `2026-09-14-onboarding-flow-design.md`), `"Monday 14 September 2026"`
- **Steps:**
  1. Call `parse_meeting_date` with each value.
- **Expected:** both return date(2026, 9, 14).
- **Automation:** tests/unit/test_dates.py::test_meeting_date_with_weekday_prefix
- **Status:** Ready

### TC-DAT-007: Month abbreviations and letter case are accepted in meeting dates
- **REQ:** REQ-1.4
- **Rule:** D-1
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:**
  | Input | Expected |
  |---|---|
  | 9 sep 2026 | 2026-09-09 |
  | 9 SEPTEMBER 2026 | 2026-09-09 |
  | 14 Sept 2026 | 2026-09-14 |
  | mon, 14 sep 2026 | 2026-09-14 |
- **Steps:**
  1. Call `parse_meeting_date` with each input.
- **Expected:** each returns the Expected column.
- **Automation:** tests/unit/test_dates.py::test_meeting_date_abbreviations_and_case
- **Status:** Ready

### TC-DAT-008: Free-text meeting date is rejected
- **REQ:** REQ-1.4
- **Rule:** D-1
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `"sometime last week"` (header of `2026-10-03-sales-pipeline.md`), `"last Tuesday"`, `"09/09/2026"`, `"2026-9-1"`
- **Steps:**
  1. Call `parse_meeting_date` with each value.
- **Expected:** every call returns None and none raise.
- **Automation:** tests/unit/test_dates.py::test_meeting_date_free_text_rejected
- **Status:** Ready

### TC-DAT-009: Impossible calendar dates and empty values are rejected
- **REQ:** REQ-1.4
- **Rule:** D-1
- **Type:** Boundary
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `"2026-02-30"`, `"31 September 2026"`, `"2026-13-01"`, `""`, `"   "`
- **Steps:**
  1. Call `parse_meeting_date` with each value.
- **Expected:** every call returns None and none raise.
- **Automation:** tests/unit/test_dates.py::test_meeting_date_impossible_or_empty
- **Status:** Ready

### TC-DAT-010: A date object from YAML frontmatter is returned unchanged; weekday is not cross-checked
- **REQ:** REQ-1.4
- **Rule:** D-1
- **Type:** Edge
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `date(2026, 9, 16)`; `"Tuesday, 14 September 2026"` (14 Sep 2026 is a Monday)
- **Steps:**
  1. Call `parse_meeting_date(date(2026, 9, 16))`.
  2. Call `parse_meeting_date("Tuesday, 14 September 2026")`.
- **Expected:** step 1 returns date(2026, 9, 16); step 2 returns date(2026, 9, 14).
- **Automation:** tests/unit/test_dates.py::test_meeting_date_object_passthrough_and_weekday_ignored
- **Status:** Ready

## Area: Weekday resolution

### TC-DAT-011: A weekday resolves to its first occurrence after the meeting
- **REQ:** REQ-4.2
- **Rule:** D-2
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** anchor 2026-09-01 (Tue)
  | Expr | Expected |
  |---|---|
  | wednesday | 2026-09-02 |
  | thursday | 2026-09-03 |
  | friday | 2026-09-04 |
  | saturday | 2026-09-05 |
  | sunday | 2026-09-06 |
  | monday | 2026-09-07 |
  | tuesday | 2026-09-08 |
- **Steps:**
  1. Call `parse_date_expr(expr, date(2026, 9, 1))` for each row.
- **Expected:** each returns the Expected column.
- **Automation:** tests/unit/test_dates.py::test_weekday_first_occurrence_after_anchor
- **Status:** Ready

### TC-DAT-012: A weekday that equals the meeting's weekday means next week, not the same day
- **REQ:** REQ-4.2
- **Rule:** D-2
- **Type:** Boundary
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** anchor 2026-09-18 (Fri), expr `friday`; anchor 2026-09-01 (Tue), expr `tuesday`
- **Steps:**
  1. Call `parse_date_expr("friday", date(2026, 9, 18))`.
  2. Call `parse_date_expr("tuesday", date(2026, 9, 1))`.
- **Expected:** 2026-09-25 and 2026-09-08 respectively.
- **Automation:** tests/unit/test_dates.py::test_same_weekday_rolls_to_next_week
- **Status:** Ready

### TC-DAT-013: "next <weekday>" resolves exactly like the bare weekday
- **REQ:** REQ-4.2
- **Rule:** D-2
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** anchor 2026-10-05 (Mon): `next tuesday`, `tuesday`; anchor 2026-09-18 (Fri): `next friday`, `friday`
- **Steps:**
  1. Resolve each pair with `parse_date_expr`.
- **Expected:** 2026-10-06 for both Tuesday forms; 2026-09-25 for both Friday forms.
- **Automation:** tests/unit/test_dates.py::test_next_weekday_equals_bare_weekday
- **Status:** Ready

### TC-DAT-014: Weekday abbreviations are recognised
- **REQ:** REQ-4.2
- **Rule:** D-2
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** anchor 2026-09-01 (Tue)
  | Expr | Expected |
  |---|---|
  | wed | 2026-09-02 |
  | thu | 2026-09-03 |
  | thur | 2026-09-03 |
  | thurs | 2026-09-03 |
  | fri | 2026-09-04 |
  | sat | 2026-09-05 |
  | sun | 2026-09-06 |
  | mon | 2026-09-07 |
  | tue | 2026-09-08 |
  | tues | 2026-09-08 |
- **Steps:**
  1. Call `parse_date_expr(expr, date(2026, 9, 1))` for each row.
- **Expected:** each returns the Expected column.
- **Automation:** tests/unit/test_dates.py::test_weekday_abbreviations
- **Status:** Ready

### TC-DAT-015: Weekday resolution crosses a month boundary
- **REQ:** REQ-4.2
- **Rule:** D-2
- **Type:** Boundary
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `2026-09-30-standup.md` line "Priya to share the Q4 roadmap draft by Friday", meeting 2026-09-30 (Wed); anchor 2026-12-30 (Wed) expr `monday`
- **Steps:**
  1. Call `extract_due("share the Q4 roadmap draft by Friday", date(2026, 9, 30))`.
  2. Call `parse_date_expr("monday", date(2026, 12, 30))`.
- **Expected:** step 1 due 2026-10-02; step 2 returns 2027-01-04.
- **Automation:** tests/unit/test_dates.py::test_weekday_crosses_month_and_year
- **Status:** Ready

## Area: Relative keyword forms

### TC-DAT-016: "tomorrow" is the day after the meeting
- **REQ:** REQ-4.2
- **Rule:** D-2
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `2026-09-10-acme-renewal-prep.md` line 9 task "pull Acme's usage report for the last 6 months by tomorrow" (meeting 2026-09-10); `2026-10-14-acme-renewal-wrapup.md` line 9 "send the final contract to legal by tomorrow" (meeting 2026-10-14)
- **Steps:**
  1. Call `extract_due` for each task with its meeting date.
- **Expected:** due 2026-09-11 with task "pull Acme's usage report for the last 6 months"; due 2026-10-15 with task "send the final contract to legal".
- **Automation:** tests/unit/test_dates.py::test_tomorrow_is_meeting_plus_one
- **Status:** Ready

### TC-DAT-017: "EOD" is the meeting day itself
- **REQ:** REQ-4.2
- **Rule:** D-2
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** task "circulate the go/no-go summary by EOD", meeting 2026-10-08 (`2026-10-08-billing-go-no-go.md`); task "log the three new leads in CRM by EOD", meeting 2026-10-10
- **Steps:**
  1. Call `extract_due` for each.
- **Expected:** due 2026-10-08 and 2026-10-10 respectively.
- **Automation:** tests/unit/test_dates.py::test_eod_is_meeting_day
- **Status:** Ready

### TC-DAT-018: "EOD tomorrow" is the day after the meeting (not the meeting day)
- **REQ:** REQ-4.2
- **Rule:** D-2
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** task "write the postmortem by EOD tomorrow", meeting 2026-09-21 (`2026-09-21-incident-review.md`)
- **Steps:**
  1. Call `extract_due("write the postmortem by EOD tomorrow", date(2026, 9, 21))`.
- **Expected:** due 2026-09-22; task "write the postmortem".
- **Automation:** tests/unit/test_dates.py::test_eod_tomorrow_is_meeting_plus_one
- **Status:** Ready

### TC-DAT-019: "end of next week" is the Friday of the following Mon–Sun week
- **REQ:** REQ-4.2
- **Rule:** D-2
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** anchor 2026-09-03 (Thu)
- **Steps:**
  1. Call `parse_date_expr("end of next week", date(2026, 9, 3))`.
- **Expected:** 2026-09-11.
- **Automation:** tests/unit/test_dates.py::test_end_of_next_week
- **Status:** Ready

### TC-DAT-020: "end of next week" at the edges of a week
- **REQ:** REQ-4.2
- **Rule:** D-2
- **Type:** Boundary
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:**
  | Anchor | Weekday | Expected |
  |---|---|---|
  | 2026-09-06 | Sun (last day of week starting 08-31) | 2026-09-11 |
  | 2026-09-07 | Mon (first day of week starting 09-07) | 2026-09-18 |
  | 2026-09-04 | Fri | 2026-09-11 |
- **Steps:**
  1. Call `parse_date_expr("end of next week", anchor)` for each row.
- **Expected:** each returns the Expected column.
- **Automation:** tests/unit/test_dates.py::test_end_of_next_week_week_edges
- **Status:** Ready

### TC-DAT-021: "end of month" / "end of the month" is the last day of the meeting's month
- **REQ:** REQ-4.2
- **Rule:** D-2
- **Type:** Boundary
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:**
  | Anchor | Expr | Expected |
  |---|---|---|
  | 2026-09-14 | end of month | 2026-09-30 |
  | 2026-09-14 | end of the month | 2026-09-30 |
  | 2026-09-30 | end of month | 2026-09-30 |
  | 2028-02-10 | end of month | 2028-02-29 |
  | 2026-02-10 | end of month | 2026-02-28 |
- **Steps:**
  1. Call `parse_date_expr(expr, anchor)` for each row.
- **Expected:** each returns the Expected column (meeting on the last day → that same day; leap year handled).
- **Automation:** tests/unit/test_dates.py::test_end_of_month
- **Status:** Ready

### TC-DAT-022: "end of <Month>" is the last day of that month's next occurrence
- **REQ:** REQ-4.2, REQ-4.4
- **Rule:** D-2
- **Type:** Boundary
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:**
  | Anchor | Expr | Expected |
  |---|---|---|
  | 2026-09-30 | end of October | 2026-10-31 |
  | 2026-09-14 | end of September | 2026-09-30 |
  | 2026-12-20 | end of January | 2027-01-31 |
  | 2026-10-20 | end of Sep | 2027-09-30 |
- **Steps:**
  1. Call `parse_date_expr(expr, anchor)` for each row.
- **Expected:** each returns the Expected column.
- **Automation:** tests/unit/test_dates.py::test_end_of_named_month
- **Status:** Ready

### TC-DAT-023: "mid-<Month>" is the 15th, with year inference
- **REQ:** REQ-4.2, REQ-4.4
- **Rule:** D-2, D-3
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:**
  | Anchor | Expr | Expected |
  |---|---|---|
  | 2026-09-30 | mid-October | 2026-10-15 |
  | 2026-09-30 | mid october | 2026-10-15 |
  | 2026-10-15 | mid-October | 2026-10-15 |
  | 2026-10-20 | mid-October | 2027-10-15 |
- **Steps:**
  1. Call `parse_date_expr(expr, anchor)` for each row.
- **Expected:** each returns the Expected column (the 15th on the meeting day counts; after it rolls to next year).
- **Automation:** tests/unit/test_dates.py::test_mid_month
- **Status:** Ready

## Area: Absolute dates and year inference

### TC-DAT-024: ISO due date is taken as-is
- **REQ:** REQ-4.3
- **Rule:** D-2
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `2026-09-01-quote-portal-kickoff.md` task "set up the staging environment by 2026-09-08", meeting 2026-09-01
- **Steps:**
  1. Call `extract_due("set up the staging environment by 2026-09-08", date(2026, 9, 1))`.
- **Expected:** due 2026-09-08; task "set up the staging environment".
- **Automation:** tests/unit/test_dates.py::test_iso_due_date
- **Status:** Ready

### TC-DAT-025: Day-month forms with optional weekday prefix
- **REQ:** REQ-4.3
- **Rule:** D-2
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:**
  | Anchor | Expr | Expected |
  |---|---|---|
  | 2026-09-03 | 10 Sep | 2026-09-10 |
  | 2026-09-30 | 15 October | 2026-10-15 |
  | 2026-09-14 | Wed 16 Sep | 2026-09-16 |
  | 2026-09-14 | 18 Sep | 2026-09-18 |
  | 2026-09-29 | Saturday 10 Oct | 2026-10-10 |
  | 2026-09-29 | Saturday, 10 Oct | 2026-10-10 |
  | 2026-10-09 | 23 Oct | 2026-10-23 |
- **Steps:**
  1. Call `parse_date_expr(expr, anchor)` for each row.
- **Expected:** each returns the Expected column.
- **Automation:** tests/unit/test_dates.py::test_day_month_forms
- **Status:** Ready

### TC-DAT-026: Month-day forms with ordinal suffixes
- **REQ:** REQ-4.3, REQ-4.4
- **Rule:** D-2, D-3
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:**
  | Anchor | Expr | Expected |
  |---|---|---|
  | 2026-09-30 | Oct 3rd | 2026-10-03 |
  | 2026-09-30 | Oct 5th | 2026-10-05 |
  | 2026-09-30 | October 1st | 2026-10-01 |
  | 2026-09-30 | Oct 22nd | 2026-10-22 |
  | 2026-09-30 | oct 3, 2027 | 2027-10-03 |
- **Steps:**
  1. Call `parse_date_expr(expr, anchor)` for each row.
- **Expected:** each returns the Expected column.
- **Automation:** tests/unit/test_dates.py::test_month_day_forms_with_ordinals
- **Status:** Ready

### TC-DAT-027: An explicit year in a day-month form is respected even if in the past
- **REQ:** REQ-4.3
- **Rule:** D-2
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** anchor 2026-09-30, expr `10 Sep 2026`
- **Steps:**
  1. Call `parse_date_expr("10 Sep 2026", date(2026, 9, 30))`.
- **Expected:** 2026-09-10 (no year inference when the year is given).
- **Automation:** tests/unit/test_dates.py::test_explicit_year_not_inferred
- **Status:** Ready

### TC-DAT-028: Year omitted and the date is before the meeting → next year
- **REQ:** REQ-4.4
- **Rule:** D-3
- **Type:** Boundary
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:**
  | Anchor | Expr | Expected |
  |---|---|---|
  | 2026-12-20 | 5 Jan | 2027-01-05 |
  | 2026-10-14 | 10 Oct | 2027-10-10 |
  | 2026-12-31 | Jan 1st | 2027-01-01 |
- **Steps:**
  1. Call `parse_date_expr(expr, anchor)` for each row.
- **Expected:** each returns the Expected column.
- **Automation:** tests/unit/test_dates.py::test_year_rolls_forward_when_date_before_meeting
- **Status:** Ready

### TC-DAT-029: Year omitted and the date equals the meeting day → same day
- **REQ:** REQ-4.4
- **Rule:** D-3
- **Type:** Boundary
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `2026-10-08-billing-go-no-go.md` task "freeze invoice edits from 9 Oct", meeting 2026-10-08; synthetic anchor 2026-10-09 expr `9 Oct`
- **Steps:**
  1. Call `extract_due("freeze invoice edits from 9 Oct", date(2026, 10, 8))`.
  2. Call `parse_date_expr("9 Oct", date(2026, 10, 9))`.
- **Expected:** step 1 due 2026-10-09; step 2 returns 2026-10-09 (on or after includes the meeting day).
- **Automation:** tests/unit/test_dates.py::test_year_inference_same_day_counts
- **Status:** Ready

### TC-DAT-030: Impossible absolute dates do not parse
- **REQ:** REQ-4.3, REQ-4.5
- **Rule:** D-2, D-4
- **Type:** Negative
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** anchor 2026-09-01; exprs `31 Sep`, `30 Feb`, `2026-09-31`, `Sep 0`; task "send the slides by 31 Sep"
- **Steps:**
  1. Call `parse_date_expr` for each expr.
  2. Call `extract_due("send the slides by 31 Sep", date(2026, 9, 1))`.
- **Expected:** every expr returns None; step 2 returns due None, due_raw "by 31 Sep", task "send the slides by 31 Sep".
- **Automation:** tests/unit/test_dates.py::test_impossible_absolute_dates
- **Status:** Ready

## Area: Due phrase extraction

### TC-DAT-031: The last parseable marker wins and earlier markers stay in the task
- **REQ:** REQ-4.1
- **Rule:** D-4
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `2026-10-02-finance-sync.md` line "Sam to cut cloud costs by 10% — proposal by 2026-10-09"; task part "cut cloud costs by 10% — proposal by 2026-10-09"; meeting 2026-10-02
- **Steps:**
  1. Call `extract_due(task_part, date(2026, 10, 2))`.
- **Expected:** due 2026-10-09; task "cut cloud costs by 10% — proposal"; due_raw None.
- **Automation:** tests/unit/test_dates.py::test_last_parseable_marker_wins
- **Status:** Ready

### TC-DAT-032: Separators before the due phrase are trimmed from the task
- **REQ:** REQ-4.1
- **Rule:** D-4
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:**
  | Meeting | Task part | Expected task | Expected due |
  |---|---|---|---|
  | 2026-09-08 | send revised quote to Acme — by Friday | send revised quote to Acme | 2026-09-11 |
  | 2026-09-08 | send revised quote to Acme - by Friday | send revised quote to Acme | 2026-09-11 |
  | 2026-09-08 | send revised quote to Acme, by Friday | send revised quote to Acme | 2026-09-11 |
- **Steps:**
  1. Call `extract_due(task_part, meeting)` for each row.
- **Expected:** each row matches the table.
- **Automation:** tests/unit/test_dates.py::test_separators_before_due_trimmed
- **Status:** Ready

### TC-DAT-033: Every marker word introduces a due date
- **REQ:** REQ-4.1
- **Rule:** D-4
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:**
  | Marker | Meeting | Task part (fixture) | Expected due | Expected task |
  |---|---|---|---|---|
  | by | 2026-09-22 | fix the pagination bug by Wednesday | 2026-09-23 | fix the pagination bug |
  | on | 2026-10-06 | demo the portal to Acme on 2026-10-14 | 2026-10-14 | demo the portal to Acme |
  | due | 2026-09-30 | run the customer survey, results due 15 October | 2026-10-15 | run the customer survey, results |
  | from | 2026-09-29 | freeze invoice edits from 9 Oct | 2026-10-09 | freeze invoice edits |
  | before | 2026-09-01 | send the deck before Friday | 2026-09-04 | send the deck |
- **Steps:**
  1. Call `extract_due(task_part, meeting)` for each row.
- **Expected:** each row matches the table; due_raw None.
- **Automation:** tests/unit/test_dates.py::test_each_marker_word
- **Status:** Ready

### TC-DAT-034: Marker words and date expressions are case-insensitive
- **REQ:** REQ-4.1
- **Rule:** D-4
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** meeting 2026-09-01; task parts "send quote BY FRIDAY", "send quote By friday", "send quote by EOD"
- **Steps:**
  1. Call `extract_due` for each.
- **Expected:** due 2026-09-04, 2026-09-04, 2026-09-01; task "send quote" in all three.
- **Automation:** tests/unit/test_dates.py::test_markers_case_insensitive
- **Status:** Ready

### TC-DAT-035: An unparseable "before" phrase is kept as due_raw and in the task
- **REQ:** REQ-4.5, REQ-4.1
- **Rule:** D-4
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `2026-09-03-billing-migration-sync.md` task "snapshot the production DB before cutover", meeting 2026-09-03
- **Steps:**
  1. Call `extract_due("snapshot the production DB before cutover", date(2026, 9, 3))`.
- **Expected:** due None; due_raw "before cutover"; task "snapshot the production DB before cutover" (unchanged).
- **Automation:** tests/unit/test_dates.py::test_unparsed_before_phrase_kept_as_due_raw
- **Status:** Ready

### TC-DAT-036: An unparseable multi-word phrase after "before" is captured completely
- **REQ:** REQ-4.5
- **Rule:** D-4
- **Type:** Negative
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `2026-09-18-design-review.md` line 14 task part "review the prototype before the next review", meeting 2026-09-18
- **Steps:**
  1. Call `extract_due("review the prototype before the next review", date(2026, 9, 18))`.
- **Expected:** due None; due_raw "before the next review"; task unchanged.
- **Automation:** tests/unit/test_dates.py::test_unparsed_before_multiword
- **Status:** Ready

### TC-DAT-037: Unparsed "on" / "from" phrases are ordinary task words (no due_raw)
- **REQ:** REQ-4.5
- **Rule:** D-4
- **Type:** Negative
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** meeting 2026-10-13; task parts "collect beta feedback from Acme", "agree on the component API", "audit colour contrast on the dashboard"
- **Steps:**
  1. Call `extract_due` for each.
- **Expected:** due None and due_raw None for all three; task unchanged.
- **Automation:** tests/unit/test_dates.py::test_unparsed_on_from_are_not_due_raw
- **Status:** Ready

### TC-DAT-038: Text without any marker has no due date ("for November")
- **REQ:** REQ-4.6
- **Rule:** D-4
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `2026-10-14-acme-renewal-wrapup.md` line 10 task "schedule the quarterly business review for November", meeting 2026-10-14
- **Steps:**
  1. Call `extract_due("schedule the quarterly business review for November", date(2026, 10, 14))`.
- **Expected:** due None; due_raw None; task unchanged.
- **Automation:** tests/unit/test_dates.py::test_for_month_is_not_a_due_date
- **Status:** Ready

### TC-DAT-039: "for <date>" is not a marker even when followed by a valid date
- **REQ:** REQ-4.6
- **Rule:** D-4
- **Type:** Edge
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `2026-09-29-billing-cutover-planning.md` line 11 task "schedule cutover for Saturday 10 Oct", meeting 2026-09-29
- **Steps:**
  1. Call `extract_due("schedule cutover for Saturday 10 Oct", date(2026, 9, 29))`.
- **Expected:** due None; due_raw None; task unchanged (see Spec gaps: business observation).
- **Automation:** tests/unit/test_dates.py::test_for_date_is_not_a_marker
- **Status:** Ready

### TC-DAT-040: A marker followed by text that is a date plus extra words does not parse
- **REQ:** REQ-4.1
- **Rule:** D-4
- **Type:** Edge
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** meeting 2026-09-30; task part "prepare the architecture overview by Friday afternoon"
- **Steps:**
  1. Call `extract_due("prepare the architecture overview by Friday afternoon", date(2026, 9, 30))`.
- **Expected:** due None; due_raw "by Friday afternoon"; task unchanged (the remainder must parse in full).
- **Automation:** tests/unit/test_dates.py::test_remainder_must_parse_in_full
- **Status:** Ready

### TC-DAT-041: Marker letters inside another word are not markers
- **REQ:** REQ-4.1
- **Rule:** D-4
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** meeting 2026-09-01; task parts "update the standby Friday rota", "review the ondemand pricing"
- **Steps:**
  1. Call `extract_due` for each.
- **Expected:** due None, due_raw None, task unchanged for both.
- **Automation:** tests/unit/test_dates.py::test_marker_must_be_whole_word
- **Status:** Ready

### TC-DAT-042: When no marker parses, due_raw comes from the last by/due/before marker
- **REQ:** REQ-4.5
- **Rule:** D-4
- **Type:** Edge
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** meeting 2026-09-01; task part "send the report by Friday before cutover"; task part "send the report before cutover on the portal"
- **Steps:**
  1. Call `extract_due` for each.
- **Expected:** first: due None, due_raw "before cutover", task unchanged; second: due None, due_raw "before cutover on the portal", task unchanged.
- **Automation:** tests/unit/test_dates.py::test_due_raw_from_last_warning_marker
- **Status:** Ready

## Area: Determinism

### TC-DAT-043: Results never depend on the system clock
- **REQ:** REQ-4.2, REQ-4.4
- **Rule:** D-2, D-3
- **Type:** Idempotency
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** System date patched to 2030-01-01 (e.g. freezegun or monkeypatching `datetime.date` in the module), and `date.today` made to raise if called
- **Test data:** the 14 rows of TC-DAT-001; plus `parse_date_expr("5 Jan", date(2026, 12, 20))`
- **Steps:**
  1. Run all inputs with the patched clock.
  2. Run them again a second time in reverse order.
- **Expected:** both runs give exactly the TC-DAT-001 values and 2027-01-05; no call to the clock happens.
- **Automation:** tests/unit/test_dates.py::test_no_clock_dependence
- **Status:** Ready

## Spec gaps
- None blocking. All expected values are derivable from requirements.md §7 and the dates spec.
- Business observation (no spec change made): `2026-09-29-billing-cutover-planning.md` "Sam to schedule cutover for Saturday 10 Oct" gets **no due date** because `for` is not a due marker (REQ-4.1, TC-DAT-039). If the product owner wants such items to have a due date, `for` must be added to the markers in requirements.md first.
- Business observation: "by Friday afternoon" (TC-DAT-040) produces no due date plus an `unparsed-due` warning. This is consistent with REQ-4.5; confirm that warning-only is acceptable.
