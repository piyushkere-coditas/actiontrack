# Test cases — models

Module: `models` · Spec: [spec.md](spec.md) · Plan: [plan.md](plan.md) · Today for all cases: 2026-10-15 unless stated
Implements: REQ-7.2, REQ-7.5, REQ-7.6, REQ-3.2

The spec's own Implements line reads "shared types for REQ-1 … REQ-10"; the line above lists the
requirements whose behaviour lives in `models` (M-1 display status, display owner, M-2 OwnerResult
invariants). Other REQ ids are cited where a case checks a shared value (warning codes, enum values).

## Conventions
All cases import from `actiontrack.models` unless stated. Shorthands used in Test data:
- `RES(n)` = `OwnerResult(status=OwnerStatus.RESOLVED, name=n, raw=None, candidates=())`
- `AMB(r, c)` = `OwnerResult(status=OwnerStatus.AMBIGUOUS, name=None, raw=r, candidates=c)`
- `UNA` = `OwnerResult(status=OwnerStatus.UNASSIGNED, name=None, raw=None, candidates=())`
- `MEN(f, l, d)` = `Mention(file=f, line=l, line_text="- [ ] Priya N. to send the revised quote to Acme", meeting_title="Quote portal weekly", meeting_date=d, checked=False)`
- `ITEM(owner, due, status, mentions)` = `Item(id=1, owner=owner, task="send revised quote to Acme", normalized_key="send revised quote to acme", due=due, due_raw=None, status=status, closed_by=None, mentions=mentions)`; `mentions` defaults to `[MEN("2026-09-01-quote-portal.md", 12, 2026-09-01)]`.
- All dates are `datetime.date` values written as ISO.

## Coverage map
| Item | Covered by |
|---|---|
| REQ-7.2 (Status/Owner/Source columns) | TC-MOD-001, TC-MOD-002, TC-MOD-004, TC-MOD-005, TC-MOD-006, TC-MOD-016, TC-MOD-017, TC-MOD-018, TC-MOD-035, TC-MOD-043 |
| REQ-7.5 (overdue = open and due < today) | TC-MOD-001, TC-MOD-003, TC-MOD-006, TC-MOD-007, TC-MOD-008, TC-MOD-009, TC-MOD-011, TC-MOD-014, TC-MOD-015 |
| REQ-7.6 (no due date never selected by date) | TC-MOD-005, TC-MOD-010, TC-MOD-012 |
| REQ-3.2 (OwnerResult statuses, ambiguous candidates, not-in-roster kept as written) | TC-MOD-017, TC-MOD-019, TC-MOD-021 – TC-MOD-030 |
| Rule M-1 | TC-MOD-001 – TC-MOD-015 |
| Rule M-2 | TC-MOD-021 – TC-MOD-030 |
| Rule M-3 | TC-MOD-049, TC-MOD-050 |
| Frozen / slots dataclasses (spec "Purpose") | TC-MOD-031 – TC-MOD-034 |
| `first_mention` / mention ordering | TC-MOD-035 – TC-MOD-039 |
| WarningCode values (REQ-1.8, 2.3, 3.2, 4.5, 10.4) | TC-MOD-040 – TC-MOD-042, TC-MOD-044 |
| Error hierarchy | TC-MOD-045 – TC-MOD-048 |
| §11 fixture rows | None touch `models` directly (models has no I/O); covered by note_parser / ingest / store |

## Summary
| Type | Count |  | Priority | Count |
|---|---|---|---|---|
| Flow | 4 | | P1 | 25 |
| Positive | 18 | | P2 | 15 |
| Negative | 13 | | P3 | 10 |
| Edge | 7 | | | |
| Boundary | 6 | | | |
| State | 1 | | | |
| Idempotency | 1 | | | |
| **Total** | **50** | | **Total** | **50** |

Status: 44 Ready, 6 Blocked – spec gap.

## Area: List row values (business flows)

### TC-MOD-001: An open resolved item past its due date shows as overdue with owner name and first source file
- **REQ:** REQ-7.2, REQ-7.5
- **Rule:** M-1
- **Type:** Flow
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** today = 2026-10-15; item = `ITEM(RES("Priya Nair"), 2026-09-04, ItemStatus.OPEN, [MEN("2026-09-01-quote-portal.md", 12, 2026-09-01), MEN("2026-09-08-quote-portal.md", 9, 2026-09-08)])`
- **Steps:**
  1. Call `item.display_owner()`.
  2. Call `item.display_status(date(2026, 10, 15))`.
  3. Read `item.first_mention.file`.
- **Expected:** `"Priya Nair"`; `DisplayStatus.OVERDUE` (string value `"overdue"`); `"2026-09-01-quote-portal.md"`.
- **Automation:** tests/unit/test_models.py::test_list_row_values_for_overdue_resolved_item
- **Status:** Ready

### TC-MOD-002: Closing an overdue item turns its display status to done
- **REQ:** REQ-7.2, REQ-7.5
- **Rule:** M-1
- **Type:** State
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** today = 2026-10-15; item = `ITEM(RES("Priya Nair"), 2026-09-04, ItemStatus.OPEN, default)`
- **Steps:**
  1. Call `item.display_status(date(2026, 10, 15))`.
  2. Set `item.status = ItemStatus.DONE` and `item.closed_by = ClosedBy.CLI`.
  3. Call `item.display_status(date(2026, 10, 15))` again.
- **Expected:** step 1 → `DisplayStatus.OVERDUE`; step 2 raises nothing; step 3 → `DisplayStatus.DONE` (`"done"`).
- **Automation:** tests/unit/test_models.py::test_closing_overdue_item_displays_done
- **Status:** Ready

### TC-MOD-003: An open item becomes overdue only on the day after its due date
- **REQ:** REQ-7.5
- **Rule:** M-1
- **Type:** Flow
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** item = `ITEM(RES("Sam Okafor"), 2026-10-15, ItemStatus.OPEN, default)`; todays 2026-10-14, 2026-10-15, 2026-10-16
- **Steps:**
  1. Call `item.display_status(today)` for each today in order.
- **Expected:** 2026-10-14 → `DisplayStatus.OPEN`; 2026-10-15 → `DisplayStatus.OPEN`; 2026-10-16 → `DisplayStatus.OVERDUE`.
- **Automation:** tests/unit/test_models.py::test_item_turns_overdue_day_after_due
- **Status:** Ready

### TC-MOD-004: An ambiguous overdue item shows the raw name marked ambiguous and status overdue
- **REQ:** REQ-7.2, REQ-7.5, REQ-3.2
- **Rule:** M-1
- **Type:** Flow
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** today = 2026-10-15; item = `ITEM(AMB("Priya", ("Priya Nair", "Priya Shah")), 2026-09-24, ItemStatus.OPEN, default)`
- **Steps:**
  1. Call `item.display_owner()`.
  2. Call `item.display_status(date(2026, 10, 15))`.
- **Expected:** `"Priya (ambiguous)"`; `DisplayStatus.OVERDUE`.
- **Automation:** tests/unit/test_models.py::test_ambiguous_overdue_item_row_values
- **Status:** Ready

### TC-MOD-005: An unassigned item with no due date shows "(unassigned)" and status open
- **REQ:** REQ-7.2, REQ-7.6
- **Rule:** M-1
- **Type:** Flow
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** today = 2026-10-15; item = `ITEM(UNA, None, ItemStatus.OPEN, default)`
- **Steps:**
  1. Call `item.display_owner()`.
  2. Call `item.display_status(date(2026, 10, 15))`.
- **Expected:** `"(unassigned)"`; `DisplayStatus.OPEN`.
- **Automation:** tests/unit/test_models.py::test_unassigned_no_due_item_row_values
- **Status:** Ready

## Area: Display status rule (M-1)

### TC-MOD-006: display_status decision table
- **REQ:** REQ-7.2, REQ-7.5, REQ-7.6
- **Rule:** M-1
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** today = 2026-10-15; owner `RES("Anita Desai")`
  | # | status | due | expected |
  |---|---|---|---|
  | 1 | DONE | 2026-10-01 | DONE |
  | 2 | DONE | 2026-10-15 | DONE |
  | 3 | DONE | 2026-10-30 | DONE |
  | 4 | DONE | None | DONE |
  | 5 | OPEN | 2026-10-01 | OVERDUE |
  | 6 | OPEN | 2026-10-14 | OVERDUE |
  | 7 | OPEN | 2026-10-15 | OPEN |
  | 8 | OPEN | 2026-10-30 | OPEN |
  | 9 | OPEN | None | OPEN |
- **Steps:**
  1. For each row build `ITEM(RES("Anita Desai"), due, ItemStatus.<status>, default)`.
  2. Call `display_status(date(2026, 10, 15))`.
- **Expected:** the `DisplayStatus` member in the expected column for each row.
- **Automation:** tests/unit/test_models.py::test_display_status_decision_table
- **Status:** Ready

### TC-MOD-007: Due date equal to today is not overdue
- **REQ:** REQ-7.5
- **Rule:** M-1
- **Type:** Boundary
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** today = 2026-10-15; item = `ITEM(RES("Karan Singh"), 2026-10-15, ItemStatus.OPEN, default)`
- **Steps:**
  1. Call `item.display_status(date(2026, 10, 15))`.
- **Expected:** `DisplayStatus.OPEN`.
- **Automation:** tests/unit/test_models.py::test_due_today_is_not_overdue
- **Status:** Ready

### TC-MOD-008: Due date one day before today is overdue
- **REQ:** REQ-7.5
- **Rule:** M-1
- **Type:** Boundary
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** today = 2026-10-15; item = `ITEM(RES("Karan Singh"), 2026-10-14, ItemStatus.OPEN, default)`
- **Steps:**
  1. Call `item.display_status(date(2026, 10, 15))`.
- **Expected:** `DisplayStatus.OVERDUE`.
- **Automation:** tests/unit/test_models.py::test_due_yesterday_is_overdue
- **Status:** Ready

### TC-MOD-009: Due date one day after today is open
- **REQ:** REQ-7.5
- **Rule:** M-1
- **Type:** Boundary
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** today = 2026-10-15; item = `ITEM(RES("Karan Singh"), 2026-10-16, ItemStatus.OPEN, default)`
- **Steps:**
  1. Call `item.display_status(date(2026, 10, 15))`.
- **Expected:** `DisplayStatus.OPEN`.
- **Automation:** tests/unit/test_models.py::test_due_tomorrow_is_open
- **Status:** Ready

### TC-MOD-010: An open item with no due date is never overdue, whatever today is
- **REQ:** REQ-7.6, REQ-7.5
- **Rule:** M-1
- **Type:** Edge
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** item = `ITEM(RES("Lena Fischer"), None, ItemStatus.OPEN, default)`; todays 2026-10-15, 2099-12-31, `date.max` (9999-12-31)
- **Steps:**
  1. Call `item.display_status(today)` for each today.
- **Expected:** `DisplayStatus.OPEN` for all three.
- **Automation:** tests/unit/test_models.py::test_no_due_date_is_never_overdue
- **Status:** Ready

### TC-MOD-011: Done takes precedence over a past due date
- **REQ:** REQ-7.5
- **Rule:** M-1
- **Type:** Edge
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** today = 2026-10-15; item = `ITEM(RES("Priya Nair"), 2026-09-04, ItemStatus.DONE, default)` with `closed_by=ClosedBy.NOTE`
- **Steps:**
  1. Call `item.display_status(date(2026, 10, 15))`.
- **Expected:** `DisplayStatus.DONE` (not `OVERDUE`).
- **Automation:** tests/unit/test_models.py::test_done_item_with_past_due_displays_done
- **Status:** Ready

### TC-MOD-012: An item with only an unparsed due phrase (due_raw) is not overdue
- **REQ:** REQ-7.6, REQ-4.5
- **Rule:** M-1
- **Type:** Edge
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** today = 2026-10-15; item = `ITEM(RES("Rahul Mehta"), None, ItemStatus.OPEN, default)` with `due_raw="before the next review"`
- **Steps:**
  1. Call `item.display_status(date(2026, 10, 15))`.
- **Expected:** `DisplayStatus.OPEN`.
- **Automation:** tests/unit/test_models.py::test_due_raw_only_item_is_not_overdue
- **Status:** Ready

### TC-MOD-013: display_status depends only on the today argument, not the system clock
- **REQ:** REQ-7.5, REQ-12.3
- **Rule:** M-1
- **Type:** Idempotency
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** System date is not 2026-10-15 (e.g. 2026-12-01); no clock patching
- **Test data:** item = `ITEM(RES("Priya Shah"), 2026-11-01, ItemStatus.OPEN, default)`; todays 2026-10-15 and 2026-11-02
- **Steps:**
  1. Call `item.display_status(date(2026, 10, 15))` twice.
  2. Call `item.display_status(date(2026, 11, 2))` twice.
- **Expected:** step 1 → `DisplayStatus.OPEN` both times; step 2 → `DisplayStatus.OVERDUE` both times; the item's fields are unchanged after the calls (`status == ItemStatus.OPEN`, `due == 2026-11-01`).
- **Automation:** tests/unit/test_models.py::test_display_status_uses_only_today_argument
- **Status:** Ready

### TC-MOD-014: Overdue comparison works across a year boundary
- **REQ:** REQ-7.5
- **Rule:** M-1
- **Type:** Boundary
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** item = `ITEM(RES("Sam Okafor"), 2026-12-31, ItemStatus.OPEN, default)`; todays 2026-12-31 and 2027-01-01 (case is about the today value itself)
- **Steps:**
  1. Call `item.display_status(today)` for each today.
- **Expected:** 2026-12-31 → `DisplayStatus.OPEN`; 2027-01-01 → `DisplayStatus.OVERDUE`.
- **Automation:** tests/unit/test_models.py::test_overdue_across_year_boundary
- **Status:** Ready

### TC-MOD-015: Unassigned open item with past due is overdue (status independent of owner)
- **REQ:** REQ-7.5
- **Rule:** M-1
- **Type:** Edge
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** today = 2026-10-15; item = `ITEM(UNA, 2026-10-09, ItemStatus.OPEN, default)`
- **Steps:**
  1. Call `item.display_status(date(2026, 10, 15))`.
- **Expected:** `DisplayStatus.OVERDUE`.
- **Automation:** tests/unit/test_models.py::test_unassigned_item_can_be_overdue
- **Status:** Ready

## Area: Display owner

### TC-MOD-016: A resolved owner displays as the full name
- **REQ:** REQ-7.2
- **Rule:** —
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** item = `ITEM(RES("Priya Nair"), None, ItemStatus.OPEN, default)`
- **Steps:**
  1. Call `item.display_owner()`.
- **Expected:** `"Priya Nair"`.
- **Automation:** tests/unit/test_models.py::test_display_owner_resolved_is_full_name
- **Status:** Ready

### TC-MOD-017: An ambiguous owner displays as "<raw> (ambiguous)"
- **REQ:** REQ-7.2, REQ-3.2
- **Rule:** —
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** item = `ITEM(AMB("Rahul", ("Rahul Mehta", "Rahul Verma")), None, ItemStatus.OPEN, default)`
- **Steps:**
  1. Call `item.display_owner()`.
- **Expected:** `"Rahul (ambiguous)"`.
- **Automation:** tests/unit/test_models.py::test_display_owner_ambiguous_is_raw_with_marker
- **Status:** Ready

### TC-MOD-018: An unassigned owner displays as "(unassigned)"
- **REQ:** REQ-7.2
- **Rule:** —
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** item = `ITEM(UNA, None, ItemStatus.OPEN, default)`
- **Steps:**
  1. Call `item.display_owner()`.
- **Expected:** `"(unassigned)"`.
- **Automation:** tests/unit/test_models.py::test_display_owner_unassigned
- **Status:** Ready

### TC-MOD-019: An owner not in the roster is resolved and displays as written
- **REQ:** REQ-3.2, REQ-7.2
- **Rule:** M-2
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** owner = `OwnerResult(status=OwnerStatus.RESOLVED, name="Dana Lee", raw="Dana Lee", candidates=())` (REQ-3.2 step 7: kept as written, resolved); item = `ITEM(owner, None, ItemStatus.OPEN, default)`
- **Steps:**
  1. Construct the OwnerResult.
  2. Call `item.display_owner()`.
- **Expected:** step 1 raises nothing; step 2 → `"Dana Lee"`.
- **Automation:** tests/unit/test_models.py::test_display_owner_not_in_roster_shows_name_as_written
- **Status:** Ready

### TC-MOD-020: The ambiguous raw name is displayed exactly as written
- **REQ:** REQ-7.2, REQ-3.2
- **Rule:** —
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** item = `ITEM(AMB("rahul", ("Rahul Mehta", "Rahul Verma")), None, ItemStatus.OPEN, default)`
- **Steps:**
  1. Call `item.display_owner()`.
- **Expected:** `"rahul (ambiguous)"` (no case change).
- **Automation:** tests/unit/test_models.py::test_display_owner_ambiguous_keeps_raw_case
- **Status:** Ready

## Area: OwnerResult invariants (M-2)

### TC-MOD-021: A valid OwnerResult can be built for each status
- **REQ:** REQ-3.2
- **Rule:** M-2
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:**
  | # | status | name | raw | candidates |
  |---|---|---|---|---|
  | 1 | RESOLVED | "Priya Nair" | None | () |
  | 2 | AMBIGUOUS | None | "Priya" | ("Priya Nair", "Priya Shah") |
  | 3 | UNASSIGNED | None | None | () |
- **Steps:**
  1. Construct `OwnerResult(status, name, raw, candidates)` for each row.
- **Expected:** no exception for any row; each object's fields equal the input values (e.g. row 2 `candidates == ("Priya Nair", "Priya Shah")`).
- **Automation:** tests/unit/test_models.py::test_owner_result_valid_for_each_status
- **Status:** Ready

### TC-MOD-022: RESOLVED without a name is rejected
- **REQ:** REQ-3.2
- **Rule:** M-2
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `OwnerResult(status=OwnerStatus.RESOLVED, name=None, raw=None, candidates=())`
- **Steps:**
  1. Construct the OwnerResult.
- **Expected:** raises `ValueError`.
- **Automation:** tests/unit/test_models.py::test_resolved_without_name_raises
- **Status:** Ready

### TC-MOD-023: AMBIGUOUS without a raw name is rejected
- **REQ:** REQ-3.2
- **Rule:** M-2
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `OwnerResult(status=OwnerStatus.AMBIGUOUS, name=None, raw=None, candidates=("Priya Nair", "Priya Shah"))`
- **Steps:**
  1. Construct the OwnerResult.
- **Expected:** raises `ValueError`.
- **Automation:** tests/unit/test_models.py::test_ambiguous_without_raw_raises
- **Status:** Ready

### TC-MOD-024: AMBIGUOUS needs at least two candidates
- **REQ:** REQ-3.2
- **Rule:** M-2
- **Type:** Boundary
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** status AMBIGUOUS, name None, raw "Priya"
  | # | candidates | expected |
  |---|---|---|
  | 1 | () | ValueError |
  | 2 | ("Priya Nair",) | ValueError |
  | 3 | ("Priya Nair", "Priya Shah") | constructed |
  | 4 | ("Priya Kapoor", "Priya Nair", "Priya Shah") | constructed |
- **Steps:**
  1. Construct `OwnerResult(OwnerStatus.AMBIGUOUS, None, "Priya", candidates)` for each row.
- **Expected:** the outcome in the expected column for each row.
- **Automation:** tests/unit/test_models.py::test_ambiguous_requires_two_candidates
- **Status:** Ready

### TC-MOD-025: UNASSIGNED with a name is rejected
- **REQ:** REQ-3.2
- **Rule:** M-2
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `OwnerResult(status=OwnerStatus.UNASSIGNED, name="Priya Nair", raw=None, candidates=())`
- **Steps:**
  1. Construct the OwnerResult.
- **Expected:** raises `ValueError`.
- **Automation:** tests/unit/test_models.py::test_unassigned_with_name_raises
- **Status:** Ready

### TC-MOD-026: UNASSIGNED with candidates is rejected
- **REQ:** REQ-3.2
- **Rule:** M-2
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `OwnerResult(status=OwnerStatus.UNASSIGNED, name=None, raw=None, candidates=("Priya Nair", "Priya Shah"))`
- **Steps:**
  1. Construct the OwnerResult.
- **Expected:** raises `ValueError`.
- **Automation:** tests/unit/test_models.py::test_unassigned_with_candidates_raises
- **Status:** Ready

### TC-MOD-027: Invariants are also enforced on a copy made with dataclasses.replace
- **REQ:** REQ-3.2
- **Rule:** M-2
- **Type:** Negative
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** valid = `RES("Priya Nair")`
- **Steps:**
  1. Call `dataclasses.replace(valid, name=None)`.
  2. Call `dataclasses.replace(valid, status=OwnerStatus.UNASSIGNED)` (name still "Priya Nair").
- **Expected:** both steps raise `ValueError`; `valid.name` is still `"Priya Nair"`.
- **Automation:** tests/unit/test_models.py::test_owner_result_invariants_checked_on_replace
- **Status:** Ready

### TC-MOD-028: RESOLVED with an empty-string name
- **REQ:** REQ-3.2
- **Rule:** M-2
- **Type:** Negative
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `OwnerResult(status=OwnerStatus.RESOLVED, name="", raw=None, candidates=())`; also `name="   "`
- **Steps:**
  1. Construct the OwnerResult for each name.
- **Expected:** Not specified: M-2 says "RESOLVED ⇒ name set" without saying whether `""` counts as set. See Spec gaps.
- **Automation:** tests/unit/test_models.py::test_resolved_with_empty_name
- **Status:** Blocked – spec gap

### TC-MOD-029: Field combinations described in field comments but not listed in M-2
- **REQ:** REQ-3.2
- **Rule:** M-2
- **Type:** Negative
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:**
  | # | status | name | raw | candidates |
  |---|---|---|---|---|
  | 1 | RESOLVED | "Priya Nair" | None | ("Priya Nair", "Priya Shah") |
  | 2 | AMBIGUOUS | "Priya Nair" | "Priya" | ("Priya Nair", "Priya Shah") |
  | 3 | UNASSIGNED | None | "Everyone" | () |
- **Steps:**
  1. Construct `OwnerResult(status, name, raw, candidates)` for each row.
- **Expected:** Not specified: the field comments say name is None unless RESOLVED, candidates non-empty only when AMBIGUOUS, raw None except ambiguous / not-in-roster, but M-2 does not list these as checked invariants. See Spec gaps.
- **Automation:** tests/unit/test_models.py::test_owner_result_field_comment_combinations
- **Status:** Blocked – spec gap

### TC-MOD-030: AMBIGUOUS with unsorted or duplicate candidates
- **REQ:** REQ-3.2
- **Rule:** M-2
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `AMB("Priya", ("Priya Shah", "Priya Nair"))` (unsorted); `AMB("Priya", ("Priya Nair", "Priya Nair"))` (duplicate)
- **Steps:**
  1. Construct each OwnerResult and read `candidates`.
- **Expected:** Not specified: the spec says candidates are "sorted full names" but not whether OwnerResult sorts them, rejects unsorted input, or trusts the caller; nor whether duplicates count toward len ≥ 2. See Spec gaps.
- **Automation:** tests/unit/test_models.py::test_ambiguous_unsorted_or_duplicate_candidates
- **Status:** Blocked – spec gap

## Area: Immutability and value semantics

### TC-MOD-031: Frozen dataclasses reject attribute assignment
- **REQ:** REQ-5.3, REQ-12.3
- **Rule:** —
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:**
  | # | instance | attribute | new value |
  |---|---|---|---|
  | 1 | `Warning_(file="a.md", line=3, code=WarningCode.ACTION_LINE, message="m")` | line | 4 |
  | 2 | `RawItem(line=5, text="Sam to confirm cloud budget with finance", line_text="- [ ] Sam to confirm cloud budget with finance", checked=False)` | checked | True |
  | 3 | `ParsedNote(file="a.md", title="Sync", meeting_date=2026-09-01, attendees=("Sam Okafor",), items=(), warnings=())` | title | "Other" |
  | 4 | `SkippedNote(file="untitled.md", reason="no header")` | reason | "x" |
  | 5 | `RES("Priya Nair")` | name | "Priya Shah" |
  | 6 | `DueResult(task="share updated wireframes", due=2026-09-24, due_raw=None)` | due | 2026-09-25 |
  | 7 | `MEN("a.md", 1, 2026-09-01)` | checked | True |
  | 8 | `ParsedItem(owner=RES("Anita Desai"), task="share updated wireframes", due=2026-09-24, due_raw=None, mention=MEN("a.md", 1, 2026-09-01))` | task | "x" |
- **Steps:**
  1. For each row, assign the new value to the attribute (`setattr(instance, attribute, value)`).
- **Expected:** every row raises `dataclasses.FrozenInstanceError`; the attribute keeps its original value.
- **Automation:** tests/unit/test_models.py::test_frozen_dataclasses_reject_assignment
- **Status:** Ready

### TC-MOD-032: All dataclasses use slots (no per-instance __dict__)
- **REQ:** REQ-5.3
- **Rule:** —
- **Type:** Positive
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** the eight instances of TC-MOD-031 plus `ITEM(RES("Priya Nair"), None, ItemStatus.OPEN, default)`
- **Steps:**
  1. For each instance evaluate `hasattr(instance, "__dict__")` and `hasattr(type(instance), "__slots__")`.
- **Expected:** `False` and `True` respectively for all nine.
- **Automation:** tests/unit/test_models.py::test_dataclasses_use_slots
- **Status:** Ready

### TC-MOD-033: Item is mutable
- **REQ:** REQ-5.3
- **Rule:** —
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** item = `ITEM(RES("Sam Okafor"), None, ItemStatus.OPEN, [MEN("2026-09-01-quote-portal.md", 14, 2026-09-01)])`
- **Steps:**
  1. Set `item.due = date(2026, 9, 18)`, `item.status = ItemStatus.DONE`, `item.closed_by = ClosedBy.NOTE`.
  2. Append `MEN("2026-09-22-quote-portal.md", 7, 2026-09-22)` to `item.mentions`.
- **Expected:** no exception; `item.due == 2026-09-18`, `item.status == ItemStatus.DONE`, `item.closed_by == ClosedBy.NOTE`, `len(item.mentions) == 2`.
- **Automation:** tests/unit/test_models.py::test_item_is_mutable
- **Status:** Ready

### TC-MOD-034: Equal frozen values compare equal and hash equal
- **REQ:** REQ-5.5
- **Rule:** —
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** a = `AMB("Priya", ("Priya Nair", "Priya Shah"))`; b = `AMB("Priya", ("Priya Nair", "Priya Shah"))`; c = `RES("Priya Nair")`
- **Steps:**
  1. Evaluate `a == b`, `hash(a) == hash(b)`, `a == c`, `len({a, b, c})`.
- **Expected:** `True`, `True`, `False`, `2`.
- **Automation:** tests/unit/test_models.py::test_frozen_values_equal_and_hashable
- **Status:** Ready

## Area: First mention

### TC-MOD-035: first_mention is the earliest mention and gives the Source file
- **REQ:** REQ-7.2
- **Rule:** —
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** mentions (in stored order) = `[MEN("2026-09-01-quote-portal.md", 12, 2026-09-01), MEN("2026-09-08-quote-portal.md", 9, 2026-09-08), MEN("2026-09-15-quote-portal.md", 11, 2026-09-15)]`; item = `ITEM(RES("Priya Nair"), None, ItemStatus.DONE, mentions)`
- **Steps:**
  1. Read `item.first_mention`.
- **Expected:** the mention with `file == "2026-09-01-quote-portal.md"`, `line == 12`, `meeting_date == 2026-09-01`.
- **Automation:** tests/unit/test_models.py::test_first_mention_is_earliest
- **Status:** Ready

### TC-MOD-036: Mention order ties break by file name, then line number
- **REQ:** REQ-7.2
- **Rule:** —
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** mentions given in (meeting_date, file, line) order
  | # | mentions (stored order) | expected first_mention |
  |---|---|---|
  | 1 | `[MEN("2026-09-29-billing-a.md", 20, 2026-09-29), MEN("2026-09-29-billing-b.md", 3, 2026-09-29)]` | file "2026-09-29-billing-a.md", line 20 |
  | 2 | `[MEN("2026-09-30-q4-offsite.md", 4, 2026-09-30), MEN("2026-09-30-q4-offsite.md", 12, 2026-09-30)]` | file "2026-09-30-q4-offsite.md", line 4 |
- **Steps:**
  1. Build `ITEM(RES("Karan Singh"), None, ItemStatus.OPEN, mentions)` for each row and read `first_mention`.
- **Expected:** the mention in the expected column for each row.
- **Automation:** tests/unit/test_models.py::test_first_mention_tie_breaks
- **Status:** Ready

### TC-MOD-037: An item with a single mention returns it as first_mention
- **REQ:** REQ-7.2
- **Rule:** —
- **Type:** Boundary
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** m = `MEN("2026-10-14-acme-renewal-wrapup.md", 8, 2026-10-14)`; item = `ITEM(RES("Sam Okafor"), None, ItemStatus.OPEN, [m])`
- **Steps:**
  1. Read `item.first_mention`.
- **Expected:** equals `m` (`file == "2026-10-14-acme-renewal-wrapup.md"`, `line == 8`).
- **Automation:** tests/unit/test_models.py::test_first_mention_single
- **Status:** Ready

### TC-MOD-038: first_mention when mentions are not in (meeting_date, file, line) order
- **REQ:** REQ-7.2
- **Rule:** —
- **Type:** Edge
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** mentions = `[MEN("2026-09-15-quote-portal.md", 11, 2026-09-15), MEN("2026-09-01-quote-portal.md", 12, 2026-09-01)]`
- **Steps:**
  1. Build `ITEM(RES("Priya Nair"), None, ItemStatus.OPEN, mentions)` and read `first_mention`.
- **Expected:** Not specified: the spec says mentions are "ordered by (meeting_date, file, line)" but not whether Item sorts them / first_mention computes the minimum, or whether it trusts the order given (in which case it would return the 2026-09-15 mention). See Spec gaps.
- **Automation:** tests/unit/test_models.py::test_first_mention_with_unordered_mentions
- **Status:** Blocked – spec gap

### TC-MOD-039: Item with no mentions
- **REQ:** REQ-7.2
- **Rule:** —
- **Type:** Negative
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** item = `ITEM(RES("Priya Nair"), None, ItemStatus.OPEN, [])`
- **Steps:**
  1. Construct the item.
  2. Read `item.first_mention`.
- **Expected:** Not specified: the spec does not say whether an Item may have zero mentions or what first_mention does then. See Spec gaps.
- **Automation:** tests/unit/test_models.py::test_item_without_mentions
- **Status:** Blocked – spec gap

## Area: Enum and warning code values

### TC-MOD-040: WarningCode members have the fixed string values
- **REQ:** REQ-1.8, REQ-2.3, REQ-3.2, REQ-4.5, REQ-10.4
- **Rule:** —
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:**
  | member | expected value |
  |---|---|
  | MISSING_ATTENDEES | "missing-attendees" |
  | TABLE_ROW_TASK | "table-row-task" |
  | ACTION_LINE | "action-line" |
  | AMBIGUOUS_OWNER | "ambiguous-owner" |
  | OWNER_NOT_IN_ROSTER | "owner-not-in-roster" |
  | UNPARSED_DUE | "unparsed-due" |
  | MISSING_EMAIL | "missing-email" |
- **Steps:**
  1. For each row read `WarningCode.<member>.value`.
  2. Evaluate `len(WarningCode)`.
- **Expected:** each value equals the expected column; `len(WarningCode) == 7`.
- **Automation:** tests/unit/test_models.py::test_warning_code_values
- **Status:** Ready

### TC-MOD-041: WarningCode behaves as a string
- **REQ:** REQ-4.5
- **Rule:** —
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `WarningCode.UNPARSED_DUE`; value `"unparsed-due"`
- **Steps:**
  1. Evaluate `str(WarningCode.UNPARSED_DUE)`, `f"{WarningCode.UNPARSED_DUE}"`, `WarningCode.UNPARSED_DUE == "unparsed-due"`, `isinstance(WarningCode.UNPARSED_DUE, str)`.
  2. Evaluate `WarningCode("unparsed-due")`.
- **Expected:** `"unparsed-due"`, `"unparsed-due"`, `True`, `True`; step 2 returns `WarningCode.UNPARSED_DUE`.
- **Automation:** tests/unit/test_models.py::test_warning_code_is_str_enum
- **Status:** Ready

### TC-MOD-042: An unknown warning code value is rejected
- **REQ:** REQ-4.5
- **Rule:** —
- **Type:** Negative
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `"unparsed_due"` (underscore), `"UNPARSED-DUE"`, `""`
- **Steps:**
  1. Call `WarningCode(value)` for each value.
- **Expected:** each raises `ValueError`.
- **Automation:** tests/unit/test_models.py::test_unknown_warning_code_raises
- **Status:** Ready

### TC-MOD-043: Status and owner enums have the fixed string values
- **REQ:** REQ-7.2, REQ-7.5, REQ-5.3
- **Rule:** —
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:**
  | enum | member → value |
  |---|---|
  | OwnerStatus | RESOLVED → "resolved", AMBIGUOUS → "ambiguous", UNASSIGNED → "unassigned" |
  | ItemStatus | OPEN → "open", DONE → "done" |
  | DisplayStatus | OPEN → "open", DONE → "done", OVERDUE → "overdue" |
  | ClosedBy | NOTE → "note", CLI → "cli" |
- **Steps:**
  1. For each member read `.value` and `str(member)`.
  2. Evaluate `len()` of each enum.
- **Expected:** `.value` and `str()` equal the listed string for every member; lengths 3, 2, 3, 2; `ItemStatus` has no `OVERDUE` member (`hasattr(ItemStatus, "OVERDUE") is False`).
- **Automation:** tests/unit/test_models.py::test_status_enum_values
- **Status:** Ready

### TC-MOD-044: A Warning_ can be file-level (line None) or line-level
- **REQ:** REQ-2.3, REQ-1.8
- **Rule:** —
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** w1 = `Warning_(file="2026-09-23-standup.md", line=None, code=WarningCode.MISSING_ATTENDEES, message="no attendees")`; w2 = `Warning_(file="2026-09-30-q4-offsite.md", line=31, code=WarningCode.TABLE_ROW_TASK, message="table row looks like a task")`
- **Steps:**
  1. Construct w1 and w2 and read their fields.
- **Expected:** no exception; `w1.line is None`, `w1.code == "missing-attendees"`; `w2.line == 31`, `w2.code == "table-row-task"`, `w2.file == "2026-09-30-q4-offsite.md"`.
- **Automation:** tests/unit/test_models.py::test_warning_line_optional
- **Status:** Ready

## Area: Error hierarchy

### TC-MOD-045: ConfigError and StoreError derive from ActionTrackError, which derives from Exception
- **REQ:** REQ-5.11, REQ-11.1
- **Rule:** —
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** classes `ActionTrackError`, `ConfigError`, `StoreError`
- **Steps:**
  1. Evaluate `issubclass(ActionTrackError, Exception)`, `issubclass(ConfigError, ActionTrackError)`, `issubclass(StoreError, ActionTrackError)`.
- **Expected:** `True`, `True`, `True`.
- **Automation:** tests/unit/test_models.py::test_error_classes_derive_from_actiontrack_error
- **Status:** Ready

### TC-MOD-046: Catching ActionTrackError catches the domain errors and keeps their message
- **REQ:** REQ-5.11, REQ-11.1
- **Rule:** —
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `ConfigError("invalid people.yaml")`; `StoreError("unsupported database version")`
- **Steps:**
  1. Raise each inside `try: … except ActionTrackError as e:` and record `type(e)` and `str(e)`.
- **Expected:** both are caught; `(ConfigError, "invalid people.yaml")` and `(StoreError, "unsupported database version")`.
- **Automation:** tests/unit/test_models.py::test_actiontrack_error_catches_domain_errors
- **Status:** Ready

### TC-MOD-047: Module-specific errors inherit from models.ActionTrackError
- **REQ:** REQ-5.11, REQ-7.4, REQ-8.2, REQ-9.3
- **Rule:** —
- **Type:** Positive
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** `actiontrack.ingest`, `actiontrack.store` and `actiontrack.query` are importable
- **Test data:** `actiontrack.ingest.FolderNotFound`, `actiontrack.store.ItemNotFound`, `actiontrack.query.UnknownOwner`, `actiontrack.query.AmbiguousOwnerArg`
- **Steps:**
  1. For each class evaluate `issubclass(cls, actiontrack.models.ActionTrackError)`.
- **Expected:** `True` for all four.
- **Automation:** tests/unit/test_models.py::test_module_errors_inherit_actiontrack_error
- **Status:** Ready

### TC-MOD-048: ConfigError and StoreError are distinct siblings
- **REQ:** REQ-11.1
- **Rule:** —
- **Type:** Negative
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** classes `ConfigError`, `StoreError`
- **Steps:**
  1. Evaluate `issubclass(ConfigError, StoreError)` and `issubclass(StoreError, ConfigError)`.
  2. Raise `StoreError("x")` inside `try: … except ConfigError:`.
- **Expected:** `False`, `False`; in step 2 the `StoreError` is not caught by the `except ConfigError` clause.
- **Automation:** tests/unit/test_models.py::test_config_and_store_errors_are_distinct
- **Status:** Ready

## Area: Date values (M-3)

### TC-MOD-049: Date fields hold datetime.date and serialize as ISO YYYY-MM-DD
- **REQ:** REQ-5.3
- **Rule:** M-3
- **Type:** Positive
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** item = `ITEM(RES("Karan Singh"), date(2026, 10, 9), ItemStatus.OPEN, [MEN("2026-09-29-billing-cutover-planning.md", 15, date(2026, 9, 29))])`
- **Steps:**
  1. Evaluate `type(item.due)`, `item.due.isoformat()`, `item.first_mention.meeting_date.isoformat()`.
- **Expected:** `datetime.date`; `"2026-10-09"`; `"2026-09-29"`.
- **Automation:** tests/unit/test_models.py::test_dates_are_date_objects_iso_serialized
- **Status:** Ready

### TC-MOD-050: Non-date values passed for date fields
- **REQ:** REQ-5.3
- **Rule:** M-3
- **Type:** Negative
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `ITEM(RES("Karan Singh"), "2026-10-09", ItemStatus.OPEN, default)` (str due); `ITEM(RES("Karan Singh"), datetime(2026, 10, 9, 12, 0), ItemStatus.OPEN, default)` (datetime due)
- **Steps:**
  1. Construct each item.
  2. Call `display_status(date(2026, 10, 15))`.
- **Expected:** Not specified: M-3 says dates are `datetime.date` everywhere but not whether models validate or coerce other types (str, `datetime.datetime`). See Spec gaps.
- **Automation:** tests/unit/test_models.py::test_non_date_values_in_date_fields
- **Status:** Blocked – spec gap

## Spec gaps
- TC-MOD-028: M-2 says "RESOLVED ⇒ name set". Does an empty or whitespace-only name (`""`, `"   "`) count as set, or must `__post_init__` raise `ValueError`?
- TC-MOD-029: The OwnerResult field comments say `name` is None unless RESOLVED, `candidates` is non-empty only when AMBIGUOUS, and `raw` is None except for ambiguous / not-in-roster owners, but M-2 lists only three invariants. Must `__post_init__` also reject RESOLVED with candidates, AMBIGUOUS with a name, and UNASSIGNED with a raw phrase, or are the comments documentation only?
- TC-MOD-030: `candidates` is described as "sorted full names". Does OwnerResult sort them, reject unsorted input, or trust the caller? Do duplicate candidates (`("Priya Nair", "Priya Nair")`) count toward the "len ≥ 2" rule?
- TC-MOD-038: `Item.mentions` is "ordered by (meeting_date, file, line)". Is this enforced by models (Item sorts on construction, or `first_mention` returns the minimum by that key), or is ordering the store's responsibility and `first_mention` simply returns `mentions[0]`?
- TC-MOD-039: May an Item have an empty `mentions` list? If so, what does `first_mention` do (which exception, or None)?
- TC-MOD-050: M-3 says dates are `datetime.date` everywhere. Do the models validate or coerce other values (an ISO string, or a `datetime.datetime`, which is a `date` subclass) passed to date fields, or is this left to type checking only?
