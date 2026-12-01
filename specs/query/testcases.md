# Test cases — query

Module: `query` · Spec: [spec.md](spec.md) · Plan: [plan.md](plan.md) · Today for all cases: 2026-10-15 unless stated
Implements: REQ-7.1–7.7, REQ-9.1, REQ-10.1

## Coverage map
| Item | Covered by |
|---|---|
| REQ-7.1 (default list, sort order) | TC-QRY-005, TC-QRY-044, TC-QRY-045, TC-QRY-046, TC-QRY-047, TC-QRY-048 |
| REQ-7.2 (table columns, display owner/status, overdue highlight) | TC-QRY-001, TC-QRY-003, TC-QRY-058, TC-QRY-059, TC-QRY-060, TC-QRY-061, TC-QRY-062, TC-QRY-063, TC-QRY-064, TC-QRY-065, TC-QRY-066 |
| REQ-7.3 (`--json`) | TC-QRY-004, TC-QRY-049, TC-QRY-050, TC-QRY-051, TC-QRY-052, TC-QRY-053, TC-QRY-054, TC-QRY-055, TC-QRY-056, TC-QRY-057 |
| REQ-7.4 (`--owner` matching and filter) | TC-QRY-001, TC-QRY-002, TC-QRY-003, TC-QRY-007, TC-QRY-008 … TC-QRY-026, TC-QRY-027, TC-QRY-028, TC-QRY-029, TC-QRY-030 |
| REQ-7.5 (`--status`) | TC-QRY-001, TC-QRY-004, TC-QRY-031, TC-QRY-032, TC-QRY-033, TC-QRY-034, TC-QRY-043 |
| REQ-7.6 (`--due-before`) | TC-QRY-006, TC-QRY-035, TC-QRY-036, TC-QRY-037 |
| REQ-7.7 (AND; invalid values) | TC-QRY-038, TC-QRY-039, TC-QRY-040, TC-QRY-041, TC-QRY-042. Invalid `--status` / `--due-before` values are rejected in the `cli` module (plan.md), not here |
| REQ-9.1 (owner matching for `assign`) | TC-QRY-019, TC-QRY-020, TC-QRY-024 |
| REQ-10.1 (owner matching for `followup`, no `unassigned`) | TC-QRY-013, TC-QRY-021, TC-QRY-024 |
| Rule Q-1 `match_owner` | TC-QRY-007 … TC-QRY-026 |
| Rule Q-2 `select_items` | TC-QRY-027 … TC-QRY-043 |
| Rule Q-3 `sort_items` | TC-QRY-044 … TC-QRY-048 |
| Rule Q-4 table | TC-QRY-058 … TC-QRY-066 |
| Rule Q-5 JSON | TC-QRY-049 … TC-QRY-057 |
| Models M-1 `display_status` (as used by query) | TC-QRY-032, TC-QRY-033, TC-QRY-043, TC-QRY-055 |
| §11 row: 2026-09-23-standup.md / 2026-10-07-standup.md "Rahul" → ambiguous (Mehta/Verma) | TC-QRY-010, TC-QRY-028 |
| §11 row: 2026-09-17-billing-migration-sync.md "Priya to sign off…" ambiguous | TC-QRY-027, TC-QRY-051 |
| §11 row: 2026-09-01/09-08/09-15 quote-portal "send (the) revised quote to Acme" → one item, Priya Nair, done | TC-QRY-034, TC-QRY-053 |
| §11 row: 2026-09-18-design-review.md `Everyone` / "before the next review" (unassigned, due_raw) | TC-QRY-003, TC-QRY-052, TC-QRY-059 |
| §11 row: 2026-10-01-quote-portal-weekly.md "Team to decide on the launch date" → unassigned | TC-QRY-003, TC-QRY-029 |
| §11 row: 2026-10-02-finance-sync.md "by 10% — proposal by …" (em dash kept in task) | TC-QRY-054, TC-QRY-066 |
| §11 row: 2026-10-14-acme-renewal-wrapup.md "…for November" (no due date) | TC-QRY-060 |

## Summary
| Type | Count |  | Priority | Count |
|---|---|---|---|---|
| Flow | 6 | | P1 | 32 |
| Positive | 30 | | P2 | 27 |
| Negative | 9 | | P3 | 7 |
| Boundary | 7 | | | |
| Edge | 11 | | | |
| Idempotency | 3 | | | |
| **Total** | **66** | | **Total** | **66** |

## Shared test data

All cases build `Item` objects in memory (plan.md: no DB). **Dataset QRY-A** is derived from the fixture
notes in `tests/fixtures/notes/` as `ingest` would store them (ids are fixed test values). Today = 2026-10-15.
Roster **R** = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}.

| id | owner (status, candidates) | task | due | due_raw | stored | display @10-15 | mentions (file:line, meeting title, meeting date, checked) |
|---|---|---|---|---|---|---|---|
| 3 | Priya Nair (resolved) | send the revised quote to Acme | 2026-09-11 | None | done | done | 2026-09-01-quote-portal-kickoff.md:9 "Quote portal kickoff" 2026-09-01 false; 2026-09-08-quote-portal-weekly.md:9 "Quote portal weekly" 2026-09-08 false; 2026-09-15-quote-portal-weekly.md:9 "Quote portal weekly" 2026-09-15 true |
| 12 | raw `Priya` (ambiguous, [Priya Nair, Priya Shah]) | sign off the cutover checklist | 2026-09-21 | None | open | overdue | 2026-09-17-billing-migration-sync.md:9 "Billing migration sync" 2026-09-17 false |
| 16 | (unassigned) | review the prototype before the next review | None | before the next review | open | open | 2026-09-18-design-review.md:14 "Design review (brain dump)" 2026-09-18 false |
| 21 | (unassigned) | decide on the launch date | None | None | open | open | 2026-10-01-quote-portal-weekly.md:12 "Quote portal weekly" 2026-10-01 false |
| 27 | raw `Rahul` (ambiguous, [Rahul Mehta, Rahul Verma]) | review Anita's PR | 2026-10-08 | None | open | overdue | 2026-10-07-standup.md:9 "Team standup" 2026-10-07 false |
| 30 | Sam Okafor (resolved) | cut cloud costs by 10% — proposal | 2026-10-09 | None | open | overdue | 2026-10-02-finance-sync.md:10 "Finance sync" 2026-10-02 false |
| 33 | Priya Nair (resolved) | prepare the renewal one-pager | 2026-10-02 | None | open | overdue | 2026-09-28-acme-renewal-checkin.md:12 "Acme renewal check-in" 2026-09-28 false; 2026-10-14-acme-renewal-wrapup.md:12 "Acme renewal wrap-up" 2026-10-14 false |
| 36 | Sam Okafor (resolved) | decommission the old billing DB | 2026-10-30 | None | open | open | 2026-10-12-billing-post-cutover.md:9 "Billing migration post-cutover" 2026-10-12 false |
| 38 | Priya Shah (resolved) | verify invoice totals for the first 50 invoices | 2026-10-14 | None | open | overdue | 2026-10-12-billing-post-cutover.md:10 "Billing migration post-cutover" 2026-10-12 false |
| 39 | Karan Joshi (resolved) | reconcile September ledger | 2026-10-15 | None | open | open | 2026-10-12-billing-post-cutover.md:11 "Billing migration post-cutover" 2026-10-12 false |
| 40 | Rahul Verma (resolved) | write the migration runbook | None | None | open | open | 2026-10-12-billing-post-cutover.md:12 "Billing migration post-cutover" 2026-10-12 false |
| 41 | Rahul Mehta (resolved) | deploy the beta to staging | 2026-10-07 | None | done | done | 2026-10-01-quote-portal-weekly.md:10 "Quote portal weekly" 2026-10-01 false; 2026-10-06-quote-portal-weekly.md:9 "Quote portal weekly" 2026-10-06 false; 2026-10-13-quote-portal-weekly.md:9 "Quote portal weekly" 2026-10-13 true |
| 42 | Priya Nair (resolved) | collect beta feedback from Acme | 2026-10-20 | None | open | open | 2026-10-13-quote-portal-weekly.md:11 "Quote portal weekly" 2026-10-13 false |
| 44 | Karan Joshi (resolved) | send the final contract to legal | 2026-10-15 | None | open | open | 2026-10-14-acme-renewal-wrapup.md:9 "Acme renewal wrap-up" 2026-10-14 false |

Derived due dates (REQ-4.2, REQ-5.6): item 3 "by Friday" at 2026-09-08 (Tue) → 2026-09-11 (latest mention with a due);
12 "by Monday" at 2026-09-17 (Thu) → 2026-09-21; 27 "by tomorrow" at 2026-10-07 → 2026-10-08; 33 "by Friday" at
2026-09-28 (Mon) → 2026-10-02, the 10-14 mention has no due so it stays; 38 "by Wednesday" at 2026-10-12 (Mon) →
2026-10-14; 39 "by 15 Oct" → 2026-10-15; 41 "by tomorrow" at 2026-10-06 → 2026-10-07; 44 "by tomorrow" at 2026-10-14 → 2026-10-15.

Fully sorted QRY-A (Q-3): **3, 12, 33, 41, 27, 30, 38, 39, 44, 42, 36, 16, 21, 40**.

## Area: Business flows

### TC-QRY-001: Team lead lists everything overdue for Priya Nair before the standup
- **REQ:** REQ-7.4, REQ-7.5, REQ-7.2
- **Rule:** Q-1, Q-2, Q-3, Q-4
- **Type:** Flow
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** Dataset QRY-A; known = R
- **Test data:** owner argument `priya nair`; status OVERDUE; today = 2026-10-15; `Console(record=True, width=200)`
- **Steps:**
  1. `name = match_owner("priya nair", R, allow_unassigned=True)`.
  2. `rows = sort_items(select_items(QRY-A, ListFilter(owner=name, status=DisplayStatus.OVERDUE), date(2026,10,15)))`.
  3. `render_table(rows, date(2026,10,15), console)`.
- **Expected:** name = `Priya Nair`; rows ids = [33]; the table has exactly one data row: ID `33`, Owner `Priya Nair`, Task `prepare the renewal one-pager`, Due `2026-10-02`, Status `overdue`, Source `2026-09-28-acme-renewal-checkin.md`, row style `bold red`. Item 3 (done), item 42 (due 2026-10-20, open) and item 12 (ambiguous `Priya`) are not listed.
- **Automation:** tests/unit/test_query.py::test_flow_overdue_items_for_one_person_before_standup
- **Status:** Ready

### TC-QRY-002: Team lead uses a unique first name to see Sam's overdue work
- **REQ:** REQ-7.4, REQ-7.5
- **Rule:** Q-1, Q-2, Q-3
- **Type:** Flow
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** Dataset QRY-A; known = R
- **Test data:** owner argument `Sam`; status OVERDUE; today = 2026-10-15
- **Steps:**
  1. `name = match_owner("Sam", R, allow_unassigned=True)`.
  2. `rows = sort_items(select_items(QRY-A, ListFilter(owner=name, status=DisplayStatus.OVERDUE), date(2026,10,15)))`.
- **Expected:** name = `Sam Okafor`; rows ids = [30] (task `cut cloud costs by 10% — proposal`, due 2026-10-09). Item 36 (due 2026-10-30) is not listed.
- **Automation:** tests/unit/test_query.py::test_flow_unique_first_name_finds_overdue_items
- **Status:** Ready

### TC-QRY-003: Team lead finds all unassigned work to hand out
- **REQ:** REQ-7.4, REQ-7.2
- **Rule:** Q-1, Q-2, Q-3, Q-4
- **Type:** Flow
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** Dataset QRY-A; known = R
- **Test data:** owner argument `Unassigned`; today = 2026-10-15; `Console(record=True, width=200)`
- **Steps:**
  1. `name = match_owner("Unassigned", R, allow_unassigned=True)`.
  2. `rows = sort_items(select_items(QRY-A, ListFilter(owner=name), date(2026,10,15)))`.
  3. `render_table(rows, date(2026,10,15), console)`.
- **Expected:** name = `unassigned` (== `UNASSIGNED`); rows ids = [16, 21]. Row 16: Owner `(unassigned)`, Task `review the prototype before the next review`, Due `before the next review` in dim italics, Status `open`, Source `2026-09-18-design-review.md`. Row 21: Owner `(unassigned)`, Task `decide on the launch date`, Due `—`, Status `open`, Source `2026-10-01-quote-portal-weekly.md`.
- **Automation:** tests/unit/test_query.py::test_flow_find_unassigned_work
- **Status:** Ready

### TC-QRY-004: Export all open work as JSON for a weekly report
- **REQ:** REQ-7.3, REQ-7.5, REQ-7.1
- **Rule:** Q-2, Q-3, Q-5
- **Type:** Flow
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** Dataset QRY-A
- **Test data:** status OPEN; today = 2026-10-15
- **Steps:**
  1. `rows = sort_items(select_items(QRY-A, ListFilter(status=DisplayStatus.OPEN), date(2026,10,15)))`.
  2. `data = json.loads(to_json(rows, date(2026,10,15)))`.
- **Expected:** `[d["id"] for d in data]` = [12, 33, 27, 30, 38, 39, 44, 42, 36, 16, 21, 40]; `[d["status"] for d in data]` = [overdue, overdue, overdue, overdue, overdue, open, open, open, open, open, open, open]; items 3 and 41 (done) are absent.
- **Automation:** tests/unit/test_query.py::test_flow_export_open_items_as_json
- **Status:** Ready

### TC-QRY-005: Default list with no filters shows every item in due order
- **REQ:** REQ-7.1
- **Rule:** Q-2, Q-3
- **Type:** Flow
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** Dataset QRY-A, passed to `select_items` in id-descending order
- **Test data:** `ListFilter()` (all fields None); today = 2026-10-15
- **Steps:**
  1. `rows = sort_items(select_items(reversed(QRY-A), ListFilter(), date(2026,10,15)))`.
- **Expected:** ids = [3, 12, 33, 41, 27, 30, 38, 39, 44, 42, 36, 16, 21, 40] (all 14 items, done ones included).
- **Automation:** tests/unit/test_query.py::test_flow_no_filters_lists_all_items_sorted
- **Status:** Ready

### TC-QRY-006: Team lead checks what is due before next Monday
- **REQ:** REQ-7.6, REQ-7.5, REQ-7.7
- **Rule:** Q-2, Q-3
- **Type:** Flow
- **Priority:** P2
- **Level:** Integration
- **Preconditions:** Dataset QRY-A
- **Test data:** status OPEN; due_before 2026-10-19; today = 2026-10-15
- **Steps:**
  1. `rows = sort_items(select_items(QRY-A, ListFilter(status=DisplayStatus.OPEN, due_before=date(2026,10,19)), date(2026,10,15)))`.
- **Expected:** ids = [12, 33, 27, 30, 38, 39, 44]. Excluded: 42 (due 2026-10-20), 36 (2026-10-30), 16/21/40 (no due), 3/41 (done).
- **Automation:** tests/unit/test_query.py::test_flow_open_items_due_before_next_monday
- **Status:** Ready

## Area: Owner argument matching (Q-1)

### TC-QRY-007: Full name matches case-insensitively
- **REQ:** REQ-7.4
- **Rule:** Q-1
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** known = R
- **Test data:** allow_unassigned = True
  | arg | expected |
  |---|---|
  | `Priya Nair` | `Priya Nair` |
  | `priya nair` | `Priya Nair` |
  | `PRIYA SHAH` | `Priya Shah` |
  | `rAhUl VeRmA` | `Rahul Verma` |
- **Steps:**
  1. For each row call `match_owner(arg, R, allow_unassigned=True)`.
- **Expected:** returns the `expected` column (canonical spelling from `known`); no exception.
- **Automation:** tests/unit/test_query.py::test_match_owner_full_name_case_insensitive
- **Status:** Ready

### TC-QRY-008: Unique first name matches that person
- **REQ:** REQ-7.4
- **Rule:** Q-1
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** known = R
- **Test data:** allow_unassigned = True
  | arg | expected |
  |---|---|
  | `Sam` | `Sam Okafor` |
  | `sam` | `Sam Okafor` |
  | `ANITA` | `Anita Desai` |
  | `Karan` | `Karan Joshi` |
  | `lena` | `Lena Fischer` |
- **Steps:**
  1. For each row call `match_owner(arg, R, allow_unassigned=True)`.
- **Expected:** returns the `expected` column.
- **Automation:** tests/unit/test_query.py::test_match_owner_unique_first_name
- **Status:** Ready

### TC-QRY-009: Ambiguous first name "Priya" raises AmbiguousOwnerArg with both candidates
- **REQ:** REQ-7.4
- **Rule:** Q-1
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** known = R
- **Test data:** arg `Priya`; allow_unassigned = True
- **Steps:**
  1. Call `match_owner("Priya", R, allow_unassigned=True)`.
- **Expected:** raises `AmbiguousOwnerArg`; `set(exc.candidates)` = {`Priya Nair`, `Priya Shah`}; `len(exc.candidates)` = 2; `str(exc)` contains `Priya Nair` and `Priya Shah`; `isinstance(exc, ActionTrackError)` is True.
- **Automation:** tests/unit/test_query.py::test_match_owner_ambiguous_priya_lists_candidates
- **Status:** Ready

### TC-QRY-010: Ambiguous first name "rahul" (any case) raises AmbiguousOwnerArg
- **REQ:** REQ-7.4
- **Rule:** Q-1
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** known = R (fixture 2026-10-07-standup.md has both Rahul Mehta and Rahul Verma)
- **Test data:** arg `rahul`; allow_unassigned = True
- **Steps:**
  1. Call `match_owner("rahul", R, allow_unassigned=True)`.
- **Expected:** raises `AmbiguousOwnerArg`; `set(exc.candidates)` = {`Rahul Mehta`, `Rahul Verma`}; `str(exc)` contains both names.
- **Automation:** tests/unit/test_query.py::test_match_owner_ambiguous_rahul_lists_candidates
- **Status:** Ready

### TC-QRY-011: Unknown name raises UnknownOwner with the fixed message
- **REQ:** REQ-7.4
- **Rule:** Q-1
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** known = R
- **Test data:** arg `Zed`; allow_unassigned = True
- **Steps:**
  1. Call `match_owner("Zed", R, allow_unassigned=True)`.
- **Expected:** raises `UnknownOwner`; `str(exc)` = `No owner matches 'Zed'`; `isinstance(exc, ActionTrackError)` is True (CLI maps it to exit 1). It does not return an empty result (spec decision, pending confirmation; see Spec gaps).
- **Automation:** tests/unit/test_query.py::test_match_owner_unknown_name_raises
- **Status:** Ready

### TC-QRY-012: "unassigned" is accepted in any case when allowed
- **REQ:** REQ-7.4
- **Rule:** Q-1
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** known = R
- **Test data:** allow_unassigned = True; args `unassigned`, `Unassigned`, `UNASSIGNED`
- **Steps:**
  1. For each arg call `match_owner(arg, R, allow_unassigned=True)`.
- **Expected:** each returns `UNASSIGNED` (the string `unassigned`).
- **Automation:** tests/unit/test_query.py::test_match_owner_unassigned_allowed
- **Status:** Ready

### TC-QRY-013: "unassigned" is rejected when not allowed (followup / assign)
- **REQ:** REQ-10.1, REQ-7.4
- **Rule:** Q-1
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** known = R
- **Test data:** arg `unassigned`; allow_unassigned = False
- **Steps:**
  1. Call `match_owner("unassigned", R, allow_unassigned=False)`.
- **Expected:** raises `UnknownOwner`; `str(exc)` = `No owner matches 'unassigned'`.
- **Automation:** tests/unit/test_query.py::test_match_owner_unassigned_not_allowed_raises
- **Status:** Ready

### TC-QRY-014: A not-in-roster owner name is matchable by full name
- **REQ:** REQ-7.4
- **Rule:** Q-1
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** known = R ∪ {`Dev Kapoor`} (constructed: a RESOLVED item whose owner was kept as written with warning `owner-not-in-roster`, REQ-3.2 step 7; no fixture contains one)
- **Test data:** arg `dev kapoor`; allow_unassigned = True
- **Steps:**
  1. Call `match_owner("dev kapoor", known, allow_unassigned=True)`.
- **Expected:** returns `Dev Kapoor`.
- **Automation:** tests/unit/test_query.py::test_match_owner_not_in_roster_full_name
- **Status:** Ready

### TC-QRY-015: A not-in-roster owner name is matchable by unique first name
- **REQ:** REQ-7.4
- **Rule:** Q-1
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** known = R ∪ {`Dev Kapoor`}
- **Test data:** arg `Dev`; allow_unassigned = True
- **Steps:**
  1. Call `match_owner("Dev", known, allow_unassigned=True)`.
- **Expected:** returns `Dev Kapoor`.
- **Automation:** tests/unit/test_query.py::test_match_owner_not_in_roster_first_name
- **Status:** Ready

### TC-QRY-016: A not-in-roster name sharing a first name makes that first name ambiguous
- **REQ:** REQ-7.4
- **Rule:** Q-1
- **Type:** Edge
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** known = R ∪ {`Sam Lee`} (constructed not-in-roster RESOLVED owner)
- **Test data:** arg `Sam`; allow_unassigned = True
- **Steps:**
  1. Call `match_owner("Sam", known, allow_unassigned=True)`.
- **Expected:** raises `AmbiguousOwnerArg`; `set(exc.candidates)` = {`Sam Lee`, `Sam Okafor`}. `match_owner("sam okafor", known, True)` still returns `Sam Okafor`.
- **Automation:** tests/unit/test_query.py::test_match_owner_not_in_roster_name_can_make_first_name_ambiguous
- **Status:** Ready

### TC-QRY-017: known set = roster plus RESOLVED item owners only
- **REQ:** REQ-7.4
- **Rule:** Q-1
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Dataset QRY-A plus item 50: owner `Dev Kapoor` (RESOLVED), task `order the demo laptops`, due None, open
- **Test data:** store roster = R
- **Steps:**
  1. `known = known_owners(R, QRY-A + [item 50])`.
- **Expected:** `known` = R ∪ {`Dev Kapoor`} (10 names). The ambiguous raw names `Priya` and `Rahul` and the string `unassigned` are not in `known`.
- **Automation:** tests/unit/test_query.py::test_known_owners_is_roster_plus_resolved_item_owners
- **Status:** Ready

### TC-QRY-018: Exact full-name match wins over first-name matching
- **REQ:** REQ-7.4
- **Rule:** Q-1
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** known = R ∪ {`Zoe`, `Zoe Adams`} (constructed: `Zoe` is a single-word not-in-roster owner kept as written)
- **Test data:** arg `zoe`; allow_unassigned = True
- **Steps:**
  1. Call `match_owner("zoe", known, allow_unassigned=True)`.
- **Expected:** returns `Zoe` (Q-1 step 2 applies before step 3); no `AmbiguousOwnerArg`.
- **Automation:** tests/unit/test_query.py::test_match_owner_full_name_before_first_name
- **Status:** Ready

### TC-QRY-019: assign matching rejects an ambiguous owner argument
- **REQ:** REQ-9.1
- **Rule:** Q-1
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** known = R
- **Test data:** arg `Rahul`; allow_unassigned = False (as used by `assign`)
- **Steps:**
  1. Call `match_owner("Rahul", R, allow_unassigned=False)`.
- **Expected:** raises `AmbiguousOwnerArg`; `set(exc.candidates)` = {`Rahul Mehta`, `Rahul Verma`}; it is an `ActionTrackError` (CLI exit 1).
- **Automation:** tests/unit/test_query.py::test_match_owner_for_assign_ambiguous_raises
- **Status:** Ready

### TC-QRY-020: assign matching resolves a full name
- **REQ:** REQ-9.1
- **Rule:** Q-1
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** known = R
- **Test data:** arg `rahul verma`; allow_unassigned = False
- **Steps:**
  1. Call `match_owner("rahul verma", R, allow_unassigned=False)`.
- **Expected:** returns `Rahul Verma`.
- **Automation:** tests/unit/test_query.py::test_match_owner_for_assign_full_name
- **Status:** Ready

### TC-QRY-021: followup matching resolves a unique first name
- **REQ:** REQ-10.1
- **Rule:** Q-1
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** known = R
- **Test data:** arg `Meera`; allow_unassigned = False
- **Steps:**
  1. Call `match_owner("Meera", R, allow_unassigned=False)`.
- **Expected:** returns `Meera Iyer`.
- **Automation:** tests/unit/test_query.py::test_match_owner_for_followup_first_name
- **Status:** Ready

### TC-QRY-022: Owner forms outside REQ-7.4 are unknown
- **REQ:** REQ-7.4
- **Rule:** Q-1
- **Type:** Negative
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** known = R
- **Test data:** allow_unassigned = True
  | arg | why | expected |
  |---|---|---|
  | `Priya N.` | initial form is a note-parsing form (REQ-3.2), not an owner-argument form | `UnknownOwner`, message `No owner matches 'Priya N.'` |
  | `Nair` | surname only | `UnknownOwner`, message `No owner matches 'Nair'` |
  | `@sam` | handle form | `UnknownOwner`, message `No owner matches '@sam'` |
  | `` (empty) | no name | `UnknownOwner`, message `No owner matches ''` |
- **Steps:**
  1. For each row call `match_owner(arg, R, allow_unassigned=True)`.
- **Expected:** the `expected` column for each row.
- **Automation:** tests/unit/test_query.py::test_match_owner_unsupported_forms_are_unknown
- **Status:** Ready

### TC-QRY-023: Empty known set makes every name unknown
- **REQ:** REQ-7.4
- **Rule:** Q-1
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** known = {} (empty DB)
- **Test data:** args `Sam`, `unassigned`; allow_unassigned = True
- **Steps:**
  1. Call `match_owner("Sam", set(), allow_unassigned=True)`.
  2. Call `match_owner("unassigned", set(), allow_unassigned=True)`.
- **Expected:** step 1 raises `UnknownOwner` with message `No owner matches 'Sam'`; step 2 returns `unassigned` (rule 1 does not need `known`).
- **Automation:** tests/unit/test_query.py::test_match_owner_empty_known
- **Status:** Ready

### TC-QRY-024: Both owner exceptions are ActionTrackError subclasses
- **REQ:** REQ-7.4, REQ-9.1, REQ-10.1
- **Rule:** Q-1
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** classes `UnknownOwner`, `AmbiguousOwnerArg`
- **Steps:**
  1. Check `issubclass(UnknownOwner, ActionTrackError)` and `issubclass(AmbiguousOwnerArg, ActionTrackError)`.
- **Expected:** both True (models spec: the CLI maps every `ActionTrackError` to exit 1).
- **Automation:** tests/unit/test_query.py::test_owner_errors_are_actiontrack_errors
- **Status:** Ready

### TC-QRY-025: Owner argument with surrounding whitespace
- **REQ:** REQ-7.4
- **Rule:** Q-1
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** known = R
- **Test data:** arg `  Priya Nair ` (leading and trailing spaces); allow_unassigned = True
- **Steps:**
  1. Call `match_owner("  Priya Nair ", R, allow_unassigned=True)`.
- **Expected:** Unspecified. Q-1 compares `casefold` only; the spec does not say whether the argument is stripped (→ `Priya Nair`) or not (→ `UnknownOwner`). See Spec gaps.
- **Automation:** tests/unit/test_query.py::test_match_owner_strips_surrounding_whitespace
- **Status:** Blocked – spec gap

### TC-QRY-026: Exact AmbiguousOwnerArg message text and candidate order
- **REQ:** REQ-7.4
- **Rule:** Q-1
- **Type:** Negative
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** known = R
- **Test data:** arg `Priya`
- **Steps:**
  1. Call `match_owner("Priya", R, allow_unassigned=True)` and capture the exception.
- **Expected:** Unspecified. The spec says only "message lists candidates"; it fixes neither the message text nor the order of `candidates` (OwnerResult candidates are sorted, M-2, but nothing says the same for AmbiguousOwnerArg). See Spec gaps.
- **Automation:** tests/unit/test_query.py::test_ambiguous_owner_arg_message_and_order
- **Status:** Blocked – spec gap

## Area: Filtering (Q-2)

### TC-QRY-027: Owner filter returns that person's resolved items and excludes ambiguous items naming them
- **REQ:** REQ-7.4
- **Rule:** Q-2
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Dataset QRY-A
- **Test data:** `ListFilter(owner="Priya Nair")`; today = 2026-10-15
- **Steps:**
  1. `ids = [i.id for i in sort_items(select_items(QRY-A, ListFilter(owner="Priya Nair"), date(2026,10,15)))]`.
- **Expected:** ids = [3, 33, 42]. Item 12 (ambiguous `Priya`, candidates [Priya Nair, Priya Shah]) is excluded even though Priya Nair is a candidate (spec decision, pending confirmation; see Spec gaps). Item 38 (Priya Shah) is excluded.
- **Automation:** tests/unit/test_query.py::test_select_owner_excludes_ambiguous_items_where_owner_is_candidate
- **Status:** Ready

### TC-QRY-028: Ambiguous "Rahul" item is excluded for both Rahul Mehta and Rahul Verma
- **REQ:** REQ-7.4
- **Rule:** Q-2
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Dataset QRY-A
- **Test data:** today = 2026-10-15
  | owner | expected ids |
  |---|---|
  | `Rahul Mehta` | [41] |
  | `Rahul Verma` | [40] |
  | `Priya Shah` | [38] |
- **Steps:**
  1. For each row call `select_items(QRY-A, ListFilter(owner=owner), date(2026,10,15))` and sort.
- **Expected:** the `expected ids` column; item 27 (ambiguous `Rahul`) and item 12 (ambiguous `Priya`) appear in no row.
- **Automation:** tests/unit/test_query.py::test_select_owner_ambiguous_item_excluded_for_every_candidate
- **Status:** Ready

### TC-QRY-029: Owner UNASSIGNED selects only unassigned items
- **REQ:** REQ-7.4
- **Rule:** Q-2
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Dataset QRY-A
- **Test data:** `ListFilter(owner=UNASSIGNED)`; today = 2026-10-15
- **Steps:**
  1. Call `select_items(QRY-A, ListFilter(owner=UNASSIGNED), date(2026,10,15))` and sort.
- **Expected:** ids = [16, 21]; ambiguous items 12 and 27 are not included.
- **Automation:** tests/unit/test_query.py::test_select_owner_unassigned
- **Status:** Ready

### TC-QRY-030: Owner filter selects a not-in-roster resolved owner
- **REQ:** REQ-7.4
- **Rule:** Q-2
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Dataset QRY-A plus item 50: owner `Dev Kapoor` (RESOLVED), task `order the demo laptops`, due None, open, mention `2026-10-13-quote-portal-weekly.md:99` (constructed)
- **Test data:** `ListFilter(owner="Dev Kapoor")`; today = 2026-10-15
- **Steps:**
  1. Call `select_items(items, ListFilter(owner="Dev Kapoor"), date(2026,10,15))`.
- **Expected:** ids = [50].
- **Automation:** tests/unit/test_query.py::test_select_owner_not_in_roster
- **Status:** Ready

### TC-QRY-031: Status OPEN includes overdue items and excludes done items
- **REQ:** REQ-7.5
- **Rule:** Q-2
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Dataset QRY-A
- **Test data:** `ListFilter(status=DisplayStatus.OPEN)`; today = 2026-10-15
- **Steps:**
  1. Call `select_items(QRY-A, ListFilter(status=DisplayStatus.OPEN), date(2026,10,15))`.
- **Expected:** set of ids = {12, 16, 21, 27, 30, 33, 36, 38, 39, 40, 42, 44} (12 items, including the 5 overdue ones 12, 27, 30, 33, 38); 3 and 41 excluded.
- **Automation:** tests/unit/test_query.py::test_select_status_open_includes_overdue
- **Status:** Ready

### TC-QRY-032: Status OVERDUE selects open items with due strictly before today
- **REQ:** REQ-7.5
- **Rule:** Q-2, M-1
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Dataset QRY-A
- **Test data:** `ListFilter(status=DisplayStatus.OVERDUE)`; today = 2026-10-15
- **Steps:**
  1. Call `select_items(QRY-A, ListFilter(status=DisplayStatus.OVERDUE), date(2026,10,15))` and sort.
- **Expected:** ids = [12, 33, 27, 30, 38]. Not included: 39 and 44 (due 2026-10-15 = today, open), 16/21/40 (no due), 3 and 41 (done, due in the past).
- **Automation:** tests/unit/test_query.py::test_select_status_overdue
- **Status:** Ready

### TC-QRY-033: Overdue boundary — due one day before today vs due today
- **REQ:** REQ-7.5
- **Rule:** Q-2, M-1
- **Type:** Boundary
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Items 38 (due 2026-10-14, open) and 39 (due 2026-10-15, open) from QRY-A
- **Test data:** today = 2026-10-15
  | item | due | in OVERDUE? | in OPEN? |
  |---|---|---|---|
  | 38 | 2026-10-14 | yes | yes |
  | 39 | 2026-10-15 | no | yes |
- **Steps:**
  1. Call `select_items([38, 39], ListFilter(status=OVERDUE), today)` and `select_items([38, 39], ListFilter(status=OPEN), today)`.
- **Expected:** OVERDUE → [38]; OPEN → [38, 39] (per table).
- **Automation:** tests/unit/test_query.py::test_select_overdue_boundary_due_today_is_open
- **Status:** Ready

### TC-QRY-034: Status DONE selects done items, including a done item whose due has passed
- **REQ:** REQ-7.5
- **Rule:** Q-2
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Dataset QRY-A
- **Test data:** `ListFilter(status=DisplayStatus.DONE)`; today = 2026-10-15
- **Steps:**
  1. Call `select_items(QRY-A, ListFilter(status=DisplayStatus.DONE), date(2026,10,15))` and sort.
- **Expected:** ids = [3, 41] (item 3 = the revised Acme quote closed by the `[x]` on 2026-09-15; item 41 has due 2026-10-07 < today but is done, not overdue).
- **Automation:** tests/unit/test_query.py::test_select_status_done
- **Status:** Ready

### TC-QRY-035: due_before is strict — due equal to the date is excluded
- **REQ:** REQ-7.6
- **Rule:** Q-2
- **Type:** Boundary
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Dataset QRY-A
- **Test data:** today = 2026-10-15
  | due_before | expected ids (sorted) |
  |---|---|
  | 2026-10-15 | [3, 12, 33, 41, 27, 30, 38] |
  | 2026-10-16 | [3, 12, 33, 41, 27, 30, 38, 39, 44] |
  | 2026-10-14 | [3, 12, 33, 41, 27, 30] |
- **Steps:**
  1. For each row call `select_items(QRY-A, ListFilter(due_before=d), date(2026,10,15))` and sort.
- **Expected:** the `expected ids` column. With 2026-10-15, items 39 and 44 (due 2026-10-15) are excluded; with 2026-10-14, item 38 (due 2026-10-14) is excluded. Done items with a due date are included (due_before does not filter on status).
- **Automation:** tests/unit/test_query.py::test_select_due_before_is_strict
- **Status:** Ready

### TC-QRY-036: due_before excludes items with no due date (including due_raw only)
- **REQ:** REQ-7.6
- **Rule:** Q-2
- **Type:** Boundary
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Dataset QRY-A
- **Test data:** due_before 2099-12-31; today = 2026-10-15
- **Steps:**
  1. Call `select_items(QRY-A, ListFilter(due_before=date(2099,12,31)), date(2026,10,15))`.
- **Expected:** 11 items, ids = {3, 12, 27, 30, 33, 36, 38, 39, 41, 42, 44}; items 16 (due None, due_raw `before the next review`), 21 and 40 (no due) are excluded.
- **Automation:** tests/unit/test_query.py::test_select_due_before_excludes_no_due_items
- **Status:** Ready

### TC-QRY-037: due_before earlier than every due date gives an empty list
- **REQ:** REQ-7.6
- **Rule:** Q-2
- **Type:** Boundary
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** Dataset QRY-A (earliest due is 2026-09-11, item 3)
- **Test data:** due_before 2026-09-11 and 2026-09-12; today = 2026-10-15
- **Steps:**
  1. Call `select_items(QRY-A, ListFilter(due_before=date(2026,9,11)), today)`.
  2. Call `select_items(QRY-A, ListFilter(due_before=date(2026,9,12)), today)`.
- **Expected:** step 1 → []; step 2 → [3].
- **Automation:** tests/unit/test_query.py::test_select_due_before_earliest_due_boundary
- **Status:** Ready

### TC-QRY-038: Owner AND status combine
- **REQ:** REQ-7.7
- **Rule:** Q-2
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Dataset QRY-A
- **Test data:** today = 2026-10-15
  | filter | expected ids |
  |---|---|
  | owner `Sam Okafor`, status OVERDUE | [30] |
  | owner `Sam Okafor`, status OPEN | [30, 36] |
  | owner `Priya Nair`, status DONE | [3] |
  | owner UNASSIGNED, status OPEN | [16, 21] |
- **Steps:**
  1. For each row call `select_items` with that `ListFilter` and sort.
- **Expected:** the `expected ids` column.
- **Automation:** tests/unit/test_query.py::test_select_owner_and_status_combine
- **Status:** Ready

### TC-QRY-039: Status AND due_before combine
- **REQ:** REQ-7.7
- **Rule:** Q-2
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Dataset QRY-A
- **Test data:** status OPEN, due_before 2026-10-15; today = 2026-10-15
- **Steps:**
  1. Call `select_items(QRY-A, ListFilter(status=OPEN, due_before=date(2026,10,15)), date(2026,10,15))` and sort.
- **Expected:** ids = [12, 33, 27, 30, 38]; done items 3 and 41 (due before 2026-10-15) are excluded by the status filter.
- **Automation:** tests/unit/test_query.py::test_select_status_and_due_before_combine
- **Status:** Ready

### TC-QRY-040: Owner AND status AND due_before combine
- **REQ:** REQ-7.7
- **Rule:** Q-2
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Dataset QRY-A
- **Test data:** owner `Priya Nair`, status OPEN, due_before 2026-10-21; today = 2026-10-15
- **Steps:**
  1. Call `select_items(QRY-A, ListFilter(owner="Priya Nair", status=OPEN, due_before=date(2026,10,21)), date(2026,10,15))` and sort.
- **Expected:** ids = [33, 42]. With due_before 2026-10-20 instead: [33].
- **Automation:** tests/unit/test_query.py::test_select_three_filters_combine
- **Status:** Ready

### TC-QRY-041: Filters that match nothing together give an empty list
- **REQ:** REQ-7.7
- **Rule:** Q-2
- **Type:** Edge
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Dataset QRY-A
- **Test data:** today = 2026-10-15
  | filter | expected |
  |---|---|
  | owner `Rahul Verma`, status DONE | [] |
  | owner UNASSIGNED, due_before 2027-01-01 | [] |
  | owner `Karan Joshi`, status OVERDUE | [] |
- **Steps:**
  1. For each row call `select_items` with that `ListFilter`.
- **Expected:** each returns `[]` (an empty list, no exception).
- **Automation:** tests/unit/test_query.py::test_select_combined_filters_empty_result
- **Status:** Ready

### TC-QRY-042: select_items on an empty item list
- **REQ:** REQ-7.7
- **Rule:** Q-2
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** No items
- **Test data:** `ListFilter()` and `ListFilter(owner="Sam Okafor", status=OPEN, due_before=date(2026,10,20))`; today = 2026-10-15
- **Steps:**
  1. Call `select_items([], f, date(2026,10,15))` for each filter.
- **Expected:** `[]` for both.
- **Automation:** tests/unit/test_query.py::test_select_empty_input
- **Status:** Ready

### TC-QRY-043: Overdue depends on the passed today, not the system clock
- **REQ:** REQ-7.5
- **Rule:** Q-2, M-1
- **Type:** Idempotency
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Dataset QRY-A
- **Test data:** status OVERDUE
  | today | expected ids (sorted) |
  |---|---|
  | 2026-09-21 | [] |
  | 2026-09-22 | [12] |
  | 2026-10-15 | [12, 33, 27, 30, 38] |
  | 2026-10-16 | [12, 33, 27, 30, 38, 39, 44] |
- **Steps:**
  1. For each row call `select_items(QRY-A, ListFilter(status=OVERDUE), today)` twice and sort.
- **Expected:** the `expected ids` column; both calls return the same list. Done items 3 and 41 never appear.
- **Automation:** tests/unit/test_query.py::test_select_overdue_uses_given_today
- **Status:** Ready

## Area: Sorting (Q-3)

### TC-QRY-044: Sort by due ascending, no-due last, then by id
- **REQ:** REQ-7.1
- **Rule:** Q-3
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Dataset QRY-A in id order
- **Test data:** all 14 items
- **Steps:**
  1. `ids = [i.id for i in sort_items(QRY-A)]`.
- **Expected:** ids = [3, 12, 33, 41, 27, 30, 38, 39, 44, 42, 36, 16, 21, 40].
- **Automation:** tests/unit/test_query.py::test_sort_due_ascending_no_due_last
- **Status:** Ready

### TC-QRY-045: Same due date is ordered by id
- **REQ:** REQ-7.1
- **Rule:** Q-3
- **Type:** Boundary
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Items 44 and 39 (both due 2026-10-15)
- **Test data:** input order [44, 39]
- **Steps:**
  1. Call `sort_items([item44, item39])`.
- **Expected:** ids = [39, 44].
- **Automation:** tests/unit/test_query.py::test_sort_ties_by_id
- **Status:** Ready

### TC-QRY-046: Items without due date are ordered by id among themselves
- **REQ:** REQ-7.1
- **Rule:** Q-3
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Items 40, 21, 16 (no due; 16 has due_raw only) and 36 (due 2026-10-30)
- **Test data:** input order [40, 21, 16, 36]
- **Steps:**
  1. Call `sort_items([item40, item21, item16, item36])`.
- **Expected:** ids = [36, 16, 21, 40]; an item with only `due_raw` sorts as no-due.
- **Automation:** tests/unit/test_query.py::test_sort_no_due_items_by_id
- **Status:** Ready

### TC-QRY-047: Sort result is independent of input order
- **REQ:** REQ-7.1
- **Rule:** Q-3
- **Type:** Idempotency
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Dataset QRY-A
- **Test data:** three orders: id ascending, id descending, `random.Random(7).shuffle`
- **Steps:**
  1. Call `sort_items` on each order; call `sort_items` again on the first result.
- **Expected:** all four results have ids [3, 12, 33, 41, 27, 30, 38, 39, 44, 42, 36, 16, 21, 40].
- **Automation:** tests/unit/test_query.py::test_sort_independent_of_input_order
- **Status:** Ready

### TC-QRY-048: Sorting an empty list
- **REQ:** REQ-7.1
- **Rule:** Q-3
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `[]`
- **Steps:**
  1. Call `sort_items([])`.
- **Expected:** returns `[]`.
- **Automation:** tests/unit/test_query.py::test_sort_empty
- **Status:** Ready

## Area: JSON output (Q-5)

### TC-QRY-049: JSON for the spec example item matches exactly
- **REQ:** REQ-7.3
- **Rule:** Q-5
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** One item (spec example): id 3, owner Priya Nair (RESOLVED), task `send the revised quote to Acme`, due 2026-09-04, due_raw None, stored `done`, one mention `2026-09-01-quote-portal-kickoff.md` line 9, title `Quote portal kickoff`, date 2026-09-01, checked False
- **Test data:** today = 2026-10-15
- **Steps:**
  1. `data = json.loads(to_json([item], date(2026,10,15)))`.
- **Expected:** `data` == `[{"id": 3, "owner": "Priya Nair", "owner_status": "resolved", "candidates": [], "task": "send the revised quote to Acme", "due": "2026-09-04", "due_raw": null, "status": "done", "source": "2026-09-01-quote-portal-kickoff.md", "mentions": [{"file": "2026-09-01-quote-portal-kickoff.md", "line": 9, "meeting_title": "Quote portal kickoff", "meeting_date": "2026-09-01", "checked": false}]}]`.
- **Automation:** tests/unit/test_query.py::test_to_json_spec_example_round_trips
- **Status:** Ready

### TC-QRY-050: JSON keys are exactly the listed ones
- **REQ:** REQ-7.3
- **Rule:** Q-5
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Dataset QRY-A, sorted
- **Test data:** today = 2026-10-15
- **Steps:**
  1. `data = json.loads(to_json(sort_items(QRY-A), date(2026,10,15)))`.
  2. Collect the key set of every item dict and every mention dict.
- **Expected:** every item's keys == {`id`, `owner`, `owner_status`, `candidates`, `task`, `due`, `due_raw`, `status`, `source`, `mentions`}; every mention's keys == {`file`, `line`, `meeting_title`, `meeting_date`, `checked`} (no `line_text`, no `normalized_key`, no `closed_by`). `len(data)` = 14.
- **Automation:** tests/unit/test_query.py::test_to_json_exact_key_set
- **Status:** Ready

### TC-QRY-051: JSON for an ambiguous item uses display owner and lists candidates
- **REQ:** REQ-7.3, REQ-7.2
- **Rule:** Q-5
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Item 12 from QRY-A
- **Test data:** today = 2026-10-15
- **Steps:**
  1. `d = json.loads(to_json([item12], date(2026,10,15)))[0]`.
- **Expected:** `d["owner"]` = `Priya (ambiguous)`; `d["owner_status"]` = `ambiguous`; `d["candidates"]` = [`Priya Nair`, `Priya Shah`]; `d["due"]` = `2026-09-21`; `d["status"]` = `overdue`; `d["source"]` = `2026-09-17-billing-migration-sync.md`.
- **Automation:** tests/unit/test_query.py::test_to_json_ambiguous_item
- **Status:** Ready

### TC-QRY-052: JSON for an unassigned item with due_raw only
- **REQ:** REQ-7.3, REQ-7.2
- **Rule:** Q-5
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Item 16 from QRY-A
- **Test data:** today = 2026-10-15
- **Steps:**
  1. `d = json.loads(to_json([item16], date(2026,10,15)))[0]`.
- **Expected:** `d["owner"]` = `(unassigned)`; `d["owner_status"]` = `unassigned`; `d["candidates"]` = []; `d["task"]` = `review the prototype before the next review`; `d["due"]` = None (JSON `null`); `d["due_raw"]` = `before the next review`; `d["status"]` = `open`.
- **Automation:** tests/unit/test_query.py::test_to_json_unassigned_item_with_due_raw
- **Status:** Ready

### TC-QRY-053: JSON includes all mentions in stored order
- **REQ:** REQ-7.3
- **Rule:** Q-5
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Item 3 from QRY-A (3 mentions)
- **Test data:** today = 2026-10-15
- **Steps:**
  1. `d = json.loads(to_json([item3], date(2026,10,15)))[0]`.
- **Expected:** `d["mentions"]` = [{file `2026-09-01-quote-portal-kickoff.md`, line 9, meeting_title `Quote portal kickoff`, meeting_date `2026-09-01`, checked false}, {file `2026-09-08-quote-portal-weekly.md`, line 9, meeting_title `Quote portal weekly`, meeting_date `2026-09-08`, checked false}, {file `2026-09-15-quote-portal-weekly.md`, line 9, meeting_title `Quote portal weekly`, meeting_date `2026-09-15`, checked true}]; `d["source"]` = `2026-09-01-quote-portal-kickoff.md`; `d["due"]` = `2026-09-11`; `d["status"]` = `done`.
- **Automation:** tests/unit/test_query.py::test_to_json_includes_all_mentions
- **Status:** Ready

### TC-QRY-054: JSON keeps non-ASCII text (em dash) as UTF-8
- **REQ:** REQ-7.3
- **Rule:** Q-5
- **Type:** Edge
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Item 30 from QRY-A (task from 2026-10-02-finance-sync.md line 10)
- **Test data:** task `cut cloud costs by 10% — proposal` (U+2014); today = 2026-10-15
- **Steps:**
  1. `text = to_json([item30], date(2026,10,15))`.
  2. `d = json.loads(text)[0]`.
- **Expected:** `text` contains the literal character `—` and does not contain `—`; `text.encode("utf-8")` succeeds; `d["task"]` = `cut cloud costs by 10% — proposal`; `d["status"]` = `overdue`.
- **Automation:** tests/unit/test_query.py::test_to_json_preserves_em_dash
- **Status:** Ready

### TC-QRY-055: JSON status is the display status (overdue / open / done)
- **REQ:** REQ-7.3
- **Rule:** Q-5, M-1
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Items 33, 39, 41 from QRY-A
- **Test data:** today = 2026-10-15
  | id | due | stored | expected `status` |
  |---|---|---|---|
  | 33 | 2026-10-02 | open | `overdue` |
  | 39 | 2026-10-15 | open | `open` |
  | 41 | 2026-10-07 | done | `done` |
- **Steps:**
  1. `data = json.loads(to_json([item33, item39, item41], date(2026,10,15)))`.
- **Expected:** `[d["status"] for d in data]` = [`overdue`, `open`, `done`].
- **Automation:** tests/unit/test_query.py::test_to_json_status_is_display_status
- **Status:** Ready

### TC-QRY-056: Empty result serialises as []
- **REQ:** REQ-7.3
- **Rule:** Q-5
- **Type:** Edge
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `[]`; today = 2026-10-15
- **Steps:**
  1. `text = to_json([], date(2026,10,15))`.
- **Expected:** `text` = `[]`; `json.loads(text)` = [].
- **Automation:** tests/unit/test_query.py::test_to_json_empty_is_empty_array
- **Status:** Ready

### TC-QRY-057: JSON keeps the input (table) order and uses indent 2
- **REQ:** REQ-7.3
- **Rule:** Q-5
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Items 42, 39, 44 from QRY-A
- **Test data:** `rows = sort_items([item42, item44, item39])`; today = 2026-10-15
- **Steps:**
  1. `text = to_json(rows, date(2026,10,15))`.
- **Expected:** `[d["id"] for d in json.loads(text)]` = [39, 44, 42] (same order as `rows`, which the table also uses); `text.splitlines()[0]` = `[` and `text.splitlines()[1]` = `  {` (2-space indent).
- **Automation:** tests/unit/test_query.py::test_to_json_order_and_indent
- **Status:** Ready

## Area: Table output (Q-4)

### TC-QRY-058: Table has the six columns in order and the row values
- **REQ:** REQ-7.2
- **Rule:** Q-4
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Item 42 from QRY-A
- **Test data:** today = 2026-10-15; `Console(record=True, width=200)`
- **Steps:**
  1. `render_table([item42], date(2026,10,15), console)`; `text = console.export_text()`.
- **Expected:** header cells in order: `ID`, `Owner`, `Task`, `Due`, `Status`, `Source`; one data row with `42`, `Priya Nair`, `collect beta feedback from Acme`, `2026-10-20`, `open`, `2026-10-13-quote-portal-weekly.md`.
- **Automation:** tests/unit/test_query.py::test_render_table_columns_and_values
- **Status:** Ready

### TC-QRY-059: Due column shows due_raw in dim italics when there is no parsed date
- **REQ:** REQ-7.2
- **Rule:** Q-4
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Item 16 from QRY-A
- **Test data:** today = 2026-10-15; `Console(record=True, width=200)`
- **Steps:**
  1. `render_table([item16], date(2026,10,15), console)`; inspect the Due cell text and style (e.g. via `console.export_html()` or the Table's cell renderable).
- **Expected:** Due cell text = `before the next review`, style includes `dim` and `italic`; Owner `(unassigned)`; Status `open`.
- **Automation:** tests/unit/test_query.py::test_render_table_due_raw_dim_italic
- **Status:** Ready

### TC-QRY-060: Due column shows "—" when there is no due date and no due_raw
- **REQ:** REQ-7.2
- **Rule:** Q-4
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Item 45: owner Lena Fischer (RESOLVED), task `schedule the quarterly business review for November`, due None, due_raw None, open, mention `2026-10-14-acme-renewal-wrapup.md:10` (fixture: "for November" gives no due date, REQ-4.6)
- **Test data:** today = 2026-10-15; `Console(record=True, width=200)`
- **Steps:**
  1. `render_table([item45], date(2026,10,15), console)`.
- **Expected:** Due cell = `—` (U+2014); Task cell = `schedule the quarterly business review for November`; Status `open`; Source `2026-10-14-acme-renewal-wrapup.md`.
- **Automation:** tests/unit/test_query.py::test_render_table_no_due_shows_dash
- **Status:** Ready

### TC-QRY-061: Overdue rows are styled bold red
- **REQ:** REQ-7.2
- **Rule:** Q-4
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Items 38 (overdue) and 42 (open) from QRY-A
- **Test data:** today = 2026-10-15; `Console(record=True, width=200)`
- **Steps:**
  1. `render_table([item38, item42], date(2026,10,15), console)`; inspect row styles.
- **Expected:** row for 38 (Status `overdue`, Due `2026-10-14`) has style `bold red`; row for 42 (Status `open`) has neither `bold red` nor `dim`.
- **Automation:** tests/unit/test_query.py::test_render_table_overdue_row_bold_red
- **Status:** Ready

### TC-QRY-062: Due today is not highlighted as overdue
- **REQ:** REQ-7.2
- **Rule:** Q-4, M-1
- **Type:** Boundary
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Item 39 from QRY-A (due 2026-10-15)
- **Test data:** today = 2026-10-15; `Console(record=True, width=200)`
- **Steps:**
  1. `render_table([item39], date(2026,10,15), console)`.
- **Expected:** Status cell = `open`; the row style is not `bold red`.
- **Automation:** tests/unit/test_query.py::test_render_table_due_today_not_highlighted
- **Status:** Ready

### TC-QRY-063: Done rows are styled dim, even with a past due date
- **REQ:** REQ-7.2
- **Rule:** Q-4
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Item 41 from QRY-A (done, due 2026-10-07)
- **Test data:** today = 2026-10-15; `Console(record=True, width=200)`
- **Steps:**
  1. `render_table([item41], date(2026,10,15), console)`.
- **Expected:** Status cell = `done`; row style = `dim` (not `bold red`); Owner `Rahul Mehta`; Source `2026-10-01-quote-portal-weekly.md`.
- **Automation:** tests/unit/test_query.py::test_render_table_done_row_dim
- **Status:** Ready

### TC-QRY-064: Owner column shows display owners for ambiguous and unassigned items
- **REQ:** REQ-7.2
- **Rule:** Q-4
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Items 27, 21, 40 from QRY-A
- **Test data:** today = 2026-10-15; `Console(record=True, width=200)`
- **Steps:**
  1. `render_table([item27, item21, item40], date(2026,10,15), console)`.
- **Expected:** Owner cells = `Rahul (ambiguous)`, `(unassigned)`, `Rahul Verma`; Status cells = `overdue`, `open`, `open`.
- **Automation:** tests/unit/test_query.py::test_render_table_display_owner
- **Status:** Ready

### TC-QRY-065: Empty result prints "No items match."
- **REQ:** REQ-7.2
- **Rule:** Q-4
- **Type:** Edge
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `[]`; today = 2026-10-15; `Console(record=True, width=200)`
- **Steps:**
  1. `render_table([], date(2026,10,15), console)`; `text = console.export_text()`.
- **Expected:** `text.strip()` = `No items match.`; no table header (`ID`, `Owner`, …) is printed; no exception (the CLI then exits 0).
- **Automation:** tests/unit/test_query.py::test_render_table_empty_prints_no_items_match
- **Status:** Ready

### TC-QRY-066: Task text wraps and is never truncated; em dash is printed
- **REQ:** REQ-7.2
- **Rule:** Q-4
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** Item 30 from QRY-A
- **Test data:** today = 2026-10-15; narrow `Console(record=True, width=60)`
- **Steps:**
  1. `render_table([item30], date(2026,10,15), console)`; `text = console.export_text()`.
- **Expected:** every word of `cut cloud costs by 10% — proposal` appears in `text` (wrapped lines allowed), the `—` character is present, and `text` contains no ellipsis `…` in the Task column.
- **Automation:** tests/unit/test_query.py::test_render_table_task_wraps_not_truncated
- **Status:** Ready

## Spec gaps
- **Pending confirmation** (spec decision in spec.md Q-1, refines REQ-7.4): an owner argument that matches nobody raises `UnknownOwner` (CLI exit 1) instead of returning an empty list. Affected: TC-QRY-011, TC-QRY-013, TC-QRY-022, TC-QRY-023. Cases are written per the spec and stay Ready; if the product owner chooses "empty list", these change and requirements.md (REQ-7.4 + Decision log) must be updated first.
- **Pending confirmation** (spec decision in spec.md Q-2): `--owner <name>` excludes ambiguous items even when the person is a candidate (consistent with REQ-10.2). Affected: TC-QRY-001, TC-QRY-027, TC-QRY-028, TC-QRY-029. Cases stay Ready per the spec; record the confirmation in the Decision log.
- TC-QRY-025: spec does not say whether `match_owner` strips leading/trailing whitespace from the argument (`"  Priya Nair "` → `Priya Nair` or `UnknownOwner`?) — question for requirements.md / spec Q-1.
- TC-QRY-026: spec says `AmbiguousOwnerArg` "message lists candidates" but fixes neither the message text nor the order of `candidates` (sorted like `OwnerResult.candidates`?) — question for spec Q-1. TC-QRY-009/010/019 assert only the candidate set and that both names appear in the message.
- Observation (no case blocked): REQ-7.4 says first-name matching uses "roster" persons, while spec Q-1 widens `known` to roster ∪ resolved not-in-roster owners. TC-QRY-014/015/016/017 follow the spec; please confirm the widening in the Decision log.
